# Install OpenAI-Compatible Imagegen Skill

This package installs a Codex skill that generates or edits images through an OpenAI-compatible Images API endpoint. It wraps Codex's bundled image CLI and defaults to `gpt-image-2`.

## Install

1. Unzip the package.
2. Copy the folder to:

```bash
mkdir -p "$HOME/.codex/skills"
cp -R openai-compatible-imagegen "$HOME/.codex/skills/"
```

3. Make sure Codex has the bundled system imagegen skill at:

```bash
$HOME/.codex/skills/.system/imagegen/scripts/image_gen.py
```

## Configure

Use either environment variables:

```bash
export OPENAI_BASE_URL="https://your-openai-compatible-endpoint/v1"
export OPENAI_API_KEY="your-provider-token"
```

Or configure the selected provider in `$HOME/.codex/config.toml`:

```toml
model_provider = "OpenAI"

[model_providers.OpenAI]
base_url = "https://your-openai-compatible-endpoint/v1"
experimental_bearer_token = "your-provider-token"
```

The wrapper also accepts provider fields named `api_key` or `env_key`.

## Smoke Test

```bash
python "$HOME/.codex/skills/openai-compatible-imagegen/scripts/openai_compatible_imagegen.py" \
  generate \
  --prompt "A tiny watercolor robot holding a paintbrush" \
  --size 1024x1024 \
  --quality low \
  --out /tmp/openai-compatible-imagegen-smoke.png \
  --force
```

Dry-run without a real API call:

```bash
python "$HOME/.codex/skills/openai-compatible-imagegen/scripts/openai_compatible_imagegen.py" \
  generate \
  --prompt "dry run" \
  --out /tmp/openai-compatible-imagegen-dryrun.png \
  --dry-run
```

## Verify

```bash
python "$HOME/.codex/skills/openai-compatible-imagegen/tests/test_openai_compatible_imagegen.py"
```
