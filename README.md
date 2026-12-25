<a href="https://beatapi.io/claude-opus-5-6-api?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api"><img src="./assets/readme-hero.webp" width="100%" alt="Claude Opus 5.6 API starter kit on BeatAPI"></a>

[Claude Opus 5.6 API (LIVE · 65% Off)](https://beatapi.io/claude-opus-5-6-api?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Live Opus 5.6 Gallery](https://beatapi.io/claude-opus-5-6-prompts?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Claude Sonnet 5.6 API (LIVE · 65% Off)](https://beatapi.io/claude-sonnet-5-6-api?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Claude Messages API Docs](https://beatapi.io/docs/api-reference/text-api/claude-messages?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Opus 5.6 Video Gallery](https://github.com/BeatAPI/awesome-opus-5-6-videos) · [API Starter](https://github.com/BeatAPI/claude-opus-5-6-api) · [MCP Server](https://github.com/BeatAPI/claude-opus-5-6-mcp) · [n8n Workflows](https://github.com/BeatAPI/n8n-nodes-claude-opus-5-6) · [YouTube Walkthrough](https://www.youtube.com/watch?v=UwExuYZVuOM) · [Podcast EP08](https://open.spotify.com/episode/1OjXVWVs8wOvpNYVQay7Dy) · [GitBook Guide](https://beatapi.gitbook.io/beatapi/model-guides/claude-opus-5-6-api-preview-guide)

# Claude Opus 5.6 & Sonnet 5.6 API Starter Kit (Python, Node.js, TypeScript & cURL)

Production-ready Anthropic Messages API starter kit, PyPI CLI (`beatapi-claude-opus-5-6`), Prompt Caching (`$0.07/1M` cached reads), and deterministic `window.seek(t)` HTML-to-MP4 pipeline for **LIVE `claude-opus-5-6`** (`$1.40/$7.00`, 65% off) and **LIVE `claude-sonnet-5-6`** (`$0.70/$3.50`, 65% off) on BeatAPI.

> **LIVE Status (2026-12-22):** Both **`claude-opus-5-6`** (1M context) and **`claude-sonnet-5-6`** are officially live on BeatAPI at **65% off Anthropic official rates** via `https://direct.beatapi.io` (fallback `https://api.beatapi.io`). Legacy `claude-opus-5-5` and `claude-sonnet-5-5` remain live in parallel at identical rates.

## Video Walkthrough: Claude Opus 5.6 API, Pricing & Pure-Code Video Loop

<p><a href="https://www.youtube.com/watch?v=UwExuYZVuOM"><img src="https://i.ytimg.com/vi/UwExuYZVuOM/maxresdefault.jpg" width="640" alt="Claude Opus 5.6 API Walkthrough"></a></p>

- **00:00** Claude Opus 5.6 API overview & access path
- **00:40** Pure-code video & WebGPU benchmark breakdown
- **01:15** Live API test: single-file HTML loop
- **02:05** Fixing the loop seam without breaking the scene
- **03:00** Prompt Caching math (`$0.07/1M` cached reads) & model swap

Also available as [Spotify Podcast EP08](https://open.spotify.com/episode/1OjXVWVs8wOvpNYVQay7Dy) and the [BeatAPI GitBook Guide](https://beatapi.gitbook.io/beatapi/model-guides/claude-opus-5-6-api-preview-guide).

## 1. Zero-Cost Live Model Verification (`GET /v1/models`)

Verify active `claude-opus-5-6` and `claude-sonnet-5-6` IDs on `https://direct.beatapi.io/v1/models` without spending tokens:

```sh
python3 python/probe_models.py
# or Node.js (22+ zero dependencies)
node node/probe.mjs
# or cURL
bash curl/examples.sh probe
```

## 2. Quick Start (`POST /v1/messages` + Prompt Caching)

Export `BEATAPI_API_KEY` (get one via [BeatAPI Claude Opus 5.6 API](https://beatapi.io/claude-opus-5-6-api?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api)). Defaults to `claude-opus-5-6`; switch to `claude-sonnet-5-6` (or legacy `claude-opus-5-5` / `claude-sonnet-5-5`) with one environment variable:

```sh
export BEATAPI_BASE_URL="https://direct.beatapi.io" # fallback: https://api.beatapi.io
export BEATAPI_API_KEY="sk-your-beatapi-key"
export CLAUDE_MODEL="claude-opus-5-6"               # or claude-sonnet-5-6

python3 python/client.py "Generate a 3D Three.js scene with deterministic window.seek(t)"
node node/messages.mjs "Refactor this module with minimal diff"
bash curl/examples.sh cache
```

Install the Python package & CLI directly from PyPI:

```sh
pip install beatapi-claude-opus-5-6
beatapi-opus-5-6 probe
beatapi-opus-5-6 cost --model claude-opus-5-6 --input 120000 --cached 800000 --output 48000
```

TypeScript SDK helpers and strict types live in [`typescript/client.ts`](./typescript/client.ts) (`npm ci && npm test`). Full protocol reference: [Claude Messages API Docs](https://beatapi.io/docs/api-reference/text-api/claude-messages?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api).

## 3. Client Switch Snippets (Claude Code, Cursor & Windsurf)

| Client | Base URL | Default Live Model | Config File |
| --- | --- | --- | --- |
| Claude Code | `https://direct.beatapi.io` | `claude-opus-5-6` | [`configs/claude-code.sh`](./configs/claude-code.sh) |
| Cursor | `https://direct.beatapi.io` | `claude-opus-5-6` | [`configs/cursor.txt`](./configs/cursor.txt) |
| Windsurf | `https://direct.beatapi.io` | `claude-opus-5-6` | [`configs/windsurf.txt`](./configs/windsurf.txt) |

## 4. Deterministic `window.seek(t)` HTML-to-MP4 Renderer

Pure-code animation pipelines drop frames if you screen-record `requestAnimationFrame`. Instead, require Claude to expose `window.seek(t)` and render exact 60fps frames through Chromium + FFmpeg (full workflow in our [Pure-Code Video Guide](https://beatapi.io/blog/how-to-make-videos-with-claude-opus-5-5?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api)):

```sh
python3 renderer/render_seek_mp4.py renderer/sample_scene.html output.mp4 --duration 4 --fps 60
```

## 5. LIVE BeatAPI Pricing & Prompt Caching Math (Verified 2026-12-22)

Heavy coding-agent workloads often see Prompt Cache Read account for **66%+ of total token spend**. BeatAPI serves both 5.6 models at **65% off Anthropic official pricing** (USD per 1M tokens):

| Model ID | Input | Cached Input | Cache Write (5m) | Cache Write (1h) | Output | vs. Anthropic Official |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`claude-opus-5-6`** | **`$1.40`** | **`$0.07`** | **`$1.75`** | **`$2.80`** | **`$7.00`** | **65% OFF** (`$4.00 / $20.00`) |
| **`claude-sonnet-5-6`** | **`$0.70`** | **`$0.07`** | **`$0.875`** | **`$1.40`** | **`$3.50`** | **65% OFF** (`$2.00 / $10.00`) |

*(Legacy `claude-opus-5-5` and `claude-sonnet-5-5` remain live in parallel at identical rates.)*

Run the offline calculator for an 8-pass cached build (`120K` uncached input + `800K` cached read + `48K` output):

```sh
python3 python/client.py cost 120000 800000 48000
# -> claude-opus-5-6: BeatAPI $0.56 vs Anthropic standard estimate $1.76 (68.18% savings)
CLAUDE_MODEL=claude-sonnet-5-6 python3 python/client.py cost 120000 800000 48000
# -> claude-sonnet-5-6: BeatAPI $0.308 vs Anthropic standard estimate $0.88 (65.0% savings)
```

## Practical Limits

- Prompt Cache hits require eligible prefix length and TTL timing; inspect `usage.cache_read_input_tokens` in the Messages API response.
- Always enforce client timeouts and per-run token budgets on open-ended 3D/code-generation loops.
- If `https://direct.beatapi.io` is unreachable from your network, set `BEATAPI_BASE_URL=https://api.beatapi.io`.

[Claude Opus 5.6 API (65% Off)](https://beatapi.io/claude-opus-5-6-api?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Claude Sonnet 5.6 API (65% Off)](https://beatapi.io/claude-sonnet-5-6-api?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Claude Opus 5.6 Prompt Gallery](https://beatapi.io/claude-opus-5-6-prompts?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Claude Messages API Docs](https://beatapi.io/docs/api-reference/text-api/claude-messages?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Live Pricing](https://beatapi.io/pricing?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api) · [Pure-Code Video Guide](https://beatapi.io/blog/how-to-make-videos-with-claude-opus-5-5?utm_source=github&utm_medium=referral&utm_campaign=claude-opus-5-6-api)
