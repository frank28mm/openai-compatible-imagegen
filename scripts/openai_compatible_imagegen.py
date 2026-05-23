#!/usr/bin/env python3
"""Run Codex's bundled image fallback CLI against an OpenAI-compatible endpoint."""

from __future__ import annotations

import os
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11 fallback
    tomllib = None


def _die(message: str, code: int = 2) -> None:
    print(f"Error: {message}", file=sys.stderr)
    raise SystemExit(code)


def _codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()


def _load_codex_api_key(codex_home: Path) -> str | None:
    auth_path = codex_home / "auth.json"
    if not auth_path.exists():
        return None
    try:
        data = json.loads(auth_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    value = data.get("OPENAI_API_KEY")
    return value if isinstance(value, str) and value else None


def _provider_value(data: dict[str, Any], key: str) -> str | None:
    top_level = data.get(key)
    if isinstance(top_level, str) and top_level:
        return top_level

    providers = data.get("model_providers")
    if not isinstance(providers, dict):
        return None

    selected = data.get("model_provider")
    if isinstance(selected, str):
        selected_provider = providers.get(selected)
        if isinstance(selected_provider, dict):
            value = selected_provider.get(key)
            if isinstance(value, str) and value:
                return value

    for provider in providers.values():
        if isinstance(provider, dict):
            value = provider.get(key)
            if isinstance(value, str) and value:
                return value

    return None


def _provider_base_url(data: dict[str, Any]) -> str | None:
    return _provider_value(data, "base_url")


def _provider_bearer_token(data: dict[str, Any]) -> str | None:
    for key in ("experimental_bearer_token", "api_key", "env_key"):
        value = _provider_value(data, key)
        if value:
            return value
    return None


def _load_codex_config(codex_home: Path) -> dict[str, Any] | None:
    config_path = codex_home / "config.toml"
    if not config_path.exists():
        return None
    text = config_path.read_text(encoding="utf-8")
    if tomllib is None:
        return None
    try:
        return tomllib.loads(text)
    except Exception:
        return None


def _load_codex_base_url(codex_home: Path) -> str | None:
    config_path = codex_home / "config.toml"
    if not config_path.exists():
        return None
    text = config_path.read_text(encoding="utf-8")
    if tomllib is not None:
        try:
            return _provider_base_url(tomllib.loads(text))
        except Exception:
            pass

    # Conservative fallback for older Python runtimes: handle the common
    # Codex config shape without needing a third-party TOML dependency.
    selected = None
    providers: dict[str, dict[str, str]] = {}
    current_provider = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("model_provider") and "=" in line:
            selected = line.split("=", 1)[1].strip().strip('"')
            continue
        if line.startswith("[model_providers.") and line.endswith("]"):
            current_provider = line[len("[model_providers.") : -1].strip('"')
            providers.setdefault(current_provider, {})
            continue
        if current_provider and line.startswith("base_url") and "=" in line:
            providers[current_provider]["base_url"] = line.split("=", 1)[1].strip().strip('"')

    if selected and providers.get(selected, {}).get("base_url"):
        return providers[selected]["base_url"]
    for provider in providers.values():
        if provider.get("base_url"):
            return provider["base_url"]
    return None


def _load_codex_provider_token(codex_home: Path) -> str | None:
    data = _load_codex_config(codex_home)
    if data is not None:
        value = _provider_bearer_token(data)
        if value:
            return value

    config_path = codex_home / "config.toml"
    if not config_path.exists():
        return None

    selected = None
    providers: dict[str, dict[str, str]] = {}
    current_provider = None
    for raw in config_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("model_provider") and "=" in line:
            selected = line.split("=", 1)[1].strip().strip('"')
            continue
        if line.startswith("[model_providers.") and line.endswith("]"):
            current_provider = line[len("[model_providers.") : -1].strip('"')
            providers.setdefault(current_provider, {})
            continue
        if current_provider and "=" in line:
            key, raw_value = line.split("=", 1)
            key = key.strip()
            if key in {"experimental_bearer_token", "api_key", "env_key"}:
                providers[current_provider][key] = raw_value.strip().strip('"')

    keys = ("experimental_bearer_token", "api_key", "env_key")
    if selected and selected in providers:
        for key in keys:
            value = providers[selected].get(key)
            if value:
                return value
    for provider in providers.values():
        for key in keys:
            value = provider.get(key)
            if value:
                return value
    return None


def main(argv: list[str]) -> int:
    if not argv:
        _die("missing subcommand; expected generate, edit, or generate-batch")

    codex_home = _codex_home()
    api_key = (
        os.environ.get("OPENAI_API_KEY")
        or _load_codex_provider_token(codex_home)
        or _load_codex_api_key(codex_home)
    )
    base_url = os.environ.get("OPENAI_BASE_URL") or _load_codex_base_url(codex_home)
    if not api_key and "--dry-run" not in argv:
        _die("OPENAI_API_KEY is required for real image generation")
    if not base_url:
        _die(
            "OPENAI_BASE_URL is required; set it in the environment or configure "
            f"{codex_home / 'config.toml'}"
        )

    bundled_cli = codex_home / "skills" / ".system" / "imagegen" / "scripts" / "image_gen.py"
    if not bundled_cli.exists():
        _die(f"bundled image fallback CLI not found: {bundled_cli}")

    env = os.environ.copy()
    env["OPENAI_API_KEY"] = api_key or "dry-run-placeholder"
    env["OPENAI_BASE_URL"] = base_url

    command = [sys.executable, str(bundled_cli), *argv]
    return subprocess.run(command, env=env, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
