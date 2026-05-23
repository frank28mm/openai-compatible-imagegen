from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "openai_compatible_imagegen.py"


def load_module():
    spec = importlib.util.spec_from_file_location("openai_compatible_imagegen", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class OpenAICompatibleImagegenTests(TestCase):
    def test_uses_codex_provider_bearer_token_when_env_api_key_is_missing(self) -> None:
        module = load_module()

        temp_root = Path(tempfile.mkdtemp(prefix="openai-compatible-imagegen-test-"))
        codex_home = temp_root / ".codex"
        bundled_cli = codex_home / "skills" / ".system" / "imagegen" / "scripts" / "image_gen.py"
        bundled_cli.parent.mkdir(parents=True)
        bundled_cli.write_text("#!/usr/bin/env python3\n", encoding="utf-8")
        (codex_home / "config.toml").write_text(
            """
model_provider = "FineRouter"

[model_providers.FineRouter]
base_url = "https://api.finerouter.test/v1"
experimental_bearer_token = "codex-provider-token"
""".strip()
            + "\n",
            encoding="utf-8",
        )

        captured: dict[str, object] = {}

        def fake_run(command, env, check):
            captured["command"] = command
            captured["env"] = env
            captured["check"] = check
            return SimpleNamespace(returncode=0)

        with patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}, clear=True):
            with patch.object(module.subprocess, "run", fake_run):
                result = module.main(["generate", "--prompt", "zongzi"])

        self.assertEqual(result, 0)
        env = captured["env"]
        self.assertIsInstance(env, dict)
        self.assertEqual(env["OPENAI_BASE_URL"], "https://api.finerouter.test/v1")
        self.assertEqual(env["OPENAI_API_KEY"], "codex-provider-token")


if __name__ == "__main__":
    main()
