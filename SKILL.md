---
name: openai-compatible-imagegen
description: Generate or edit bitmap images through an OpenAI-compatible Images API endpoint, bypassing Codex's built-in image_gen auth path. Trigger on Chinese or English requests like "调用image2生成：", "用image2生成", "使用image2生成图片", "第三方API生成图片", "image2 generate:", "use image2 to generate", "generate with gpt-image-2", "third-party image generation", custom OPENAI_BASE_URL, non-official OpenAI auth, or built-in imagegen auth failures.
---

# OpenAI-Compatible Image Generation

Use this skill when image generation should go through a third-party OpenAI-compatible Images API instead of Codex's built-in `image_gen` tool.

Strong trigger phrases:

- Chinese: `调用image2生成：`, `用image2生成`, `使用image2生成图片`, `第三方API生成图片`
- English: `image2 generate:`, `use image2 to generate`, `generate with gpt-image-2`, `third-party image generation`
- When a message uses `调用image2生成：` or `image2 generate:`, treat the text after the colon as the image prompt.

## Contract

- This skill wraps Codex's bundled fallback CLI:
  `$HOME/.codex/skills/.system/imagegen/scripts/image_gen.py`
- It runs against an OpenAI-compatible endpoint, not Codex's built-in official `image_gen` auth path.
- It first reads `OPENAI_API_KEY` and `OPENAI_BASE_URL` from the current environment.
- If those are not set, the wrapper falls back to Codex's local config:
  - Base URL: `$CODEX_HOME/config.toml` or `$HOME/.codex/config.toml`
  - API key/token: selected `model_providers.<name>.experimental_bearer_token`, then `api_key`, then `env_key`; if none exist, `$CODEX_HOME/auth.json` or `$HOME/.codex/auth.json`
- It refuses to run without a base URL from either source, so requests do not silently fall back to the official OpenAI endpoint.
- It does not require manual `export OPENAI_API_KEY=...` when the selected Codex provider already has `experimental_bearer_token`.
- It defaults to `gpt-image-2` through the wrapped CLI.
- It supports the same `generate`, `edit`, and `generate-batch` subcommands as the bundled fallback CLI.

## Quick Start

Default real generation using Codex provider config:

```bash
python "$HOME/.codex/skills/openai-compatible-imagegen/scripts/openai_compatible_imagegen.py" \
  generate \
  --prompt "A vertical 9:16 Dragon Boat Festival poster with zongzi, dragon boat, and clear Chinese title 端午安康" \
  --size 1152x2048 \
  --quality medium \
  --out ./output/imagegen/duanwu-poster-9x16.png \
  --force
```

Dry-run without a real API call:

```bash
python "$HOME/.codex/skills/openai-compatible-imagegen/scripts/openai_compatible_imagegen.py" \
  generate \
  --prompt "A tiny watercolor robot holding a paintbrush" \
  --out /tmp/openai-compatible-imagegen-smoke.png \
  --dry-run
```

Real generation:

```bash
export OPENAI_API_KEY="your-third-party-api-key"
export OPENAI_BASE_URL="https://your-openai-compatible-endpoint/v1"

python "$HOME/.codex/skills/openai-compatible-imagegen/scripts/openai_compatible_imagegen.py" \
  generate \
  --prompt "A tiny watercolor robot holding a paintbrush" \
  --size 1024x1024 \
  --quality low \
  --out /tmp/openai-compatible-imagegen-smoke.png \
  --force
```

## Usage Rules

1. Prefer this skill only when the user explicitly wants third-party OpenAI-compatible image generation or built-in `imagegen` is blocked by official auth.
2. For normal use, call the wrapper directly; do not manually inspect or print credentials. The wrapper maps Codex provider `experimental_bearer_token` to the SDK's expected `OPENAI_API_KEY`.
3. Never print API keys or bearer tokens.
4. Keep generated project assets in the project workspace; use `/tmp` only for smoke tests or disposable previews.
5. If the endpoint rejects a model option, retry only when the dropped option is not required by the user.
6. For transparent backgrounds, remember that `gpt-image-2` does not support model-native transparent output in the bundled CLI path.

## Verification

Run the wrapper regression test after editing this skill:

```bash
python "$HOME/.codex/skills/openai-compatible-imagegen/tests/test_openai_compatible_imagegen.py"
```
