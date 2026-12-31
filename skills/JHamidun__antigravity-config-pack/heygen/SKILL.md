---
name: "heygen"
description: "HeyGen API v3: AI-аватар видео, digital-twin, lip-sync перевод, Voice Clone. Триггеры: «аватар видео», «видео с аватаром», «говорящая голова»"
full_description: "HeyGen API v3: AI-аватар видео, digital-twin, lip-sync перевод, Voice Clone. Триггеры: «аватар видео», «видео с аватаром», «говорящая голова»"
---


# HeyGen API Skill

## Overview

HeyGen = AI avatar video platform. **v3 is the primary API** (`developers.heygen.com`, `api.heygen.com`). v1/v2 endpoints (`docs.heygen.com`) stay operational **until October 31, 2026** but get no new features. Studio API + Template API remain v1/v2-only (no v3 equivalent yet).

**Rendering engines:**
- **Avatar V** — cross-reference-driven animation, most natural motion + lip-sync. v3 only, opt-in `engine: {"type":"avatar_v"}`. **Same price as Avatar IV since 2026-05-12.**
- **Avatar IV** (default on v3) — natural motion, `motion_prompt` + `expressiveness` (photo avatars only).
- **Avatar III** — legacy v1/v2 only, no new integrations.

**Two prompt-driven video products (new, 2026):**
- **Cinematic Avatar** (`type:"cinematic_avatar"` on `POST /v3/videos`) — Seedance pipeline, prompt + 1–3 avatar looks + reference assets, no script/voice. Flat $7/video, 4–15 s.
- **HyperFrames** (`POST /v3/hyperframes/renders`) — render an HTML composition (.zip project, Remotion-style) into video with data variables.

**Base URL:** `https://api.heygen.com` (no version suffix; paths carry `/v3`, `/v2`, `/v1`)
**Server (OpenAPI):** `https://api.heygen.com` (Production)

**Docs:**
- v3 (current): https://developers.heygen.com
- **OpenAPI spec (authoritative):** https://developers.heygen.com/openapi/external-api.json
- llms.txt: https://developers.heygen.com/llms.txt
- Changelog: https://developers.heygen.com/changelog

## Auth

```
Header: x-api-key: <your-key>          # apiKey auth (case-insensitive header name)
   OR   Authorization: Bearer <token>  # OAuth2 bearer
```

API key → billed against **API wallet**. OAuth bearer → billed against **web plan**. Same key works v1/v2/v3. Get a key at https://app.heygen.com/settings (API tab).

Test:
```bash
curl -s "https://api.heygen.com/v3/users/me" -H "x-api-key: $HEYGEN_API_KEY"
# {"data":{"billing_type":"wallet","email":"...","wallet":{"currency":"usd","remaining_balance":0.0,...}}}
```

### Keys

In `~/.gemini/vault/.credentials.master.env` (or environment variables):
- `HEYGEN_API_KEY` — primary API key
- `HEYGEN_API_KEY_DEV` — optional dev/direct video creation key
- `HEYGEN_API_KEY_AGENT` — optional key for Video Agent / agentic skills

Both keys share the same account wallet if created under the same workspace.

> ⚠️ **Check your API wallet balance before batch runs.** Pay-as-you-go top-up is required before any billable job via the Public API: `GET /v3/users/me` → `wallet.remaining_balance`.

Схемы запросов, карта эндпоинтов, питон-клиент и рецепты вынесены в `references/` — таблица в конце файла.

## Pricing (USD per second, 2026 self-serve)

### Avatar IV & V (same rates since 2026-05-12)
| Avatar Type | 720p/1080p | 4K |
|---|---|---|
| Photo Avatar | $0.05/s | $0.0667/s |
| **Digital Twin** | **$0.0667/s** | $0.0833/s |
| Studio Avatar | $0.0667/s | $0.0833/s |

**Example: `digital_twin` → $2.00 per 30-s short (1080p).** Avatar V costs the same as Avatar IV.

### Other
| Feature | Rate |
|---|---|
| Video Agent (prompt-to-video) | $0.0333/s (~half of Digital Twin direct) |
| **Cinematic Avatar** | **$7.00 flat per video** (4–15 s) |
| HyperFrames 4K | resolution 4k billed **1.5×** vs 1080p |
| Lipsync — speed / precision | $0.0333 / $0.0667 per s |
| Translation — audio-only / lipsync speed / precision | $0.0167 / $0.0333 / $0.0667 per s |
| TTS Starfish | $0.000667/s |
| Avatar creation (digital twin / photo) | $1.00 per call |
| Avatar III legacy (existing v1/v2 only) | $0.0167/s (720p/1080p), $0.02/s (4K) |

## Usage limits
| Resource | Limit |
|---|---|
| Concurrent video jobs | 10 (Pay-As-You-Go) → 429 + `Retry-After` |
| Script text | 5000 chars |
| Cinematic prompt / Video Agent prompt | 10,000 chars |
| Cinematic refs | ≤3 videos + ≤9 images (avatars+refs combined); 1–3 avatar looks |
| Cinematic duration | 4–15 s |
| Audio input | 600 s (10 min) |
| Multipart asset upload | 32 MB (use direct-uploads for larger) |
| Video input (lipsync/translate) | 100 MB, <2K, MP4/WebM |
| Image input | 50 MB, <2K, JPG/PNG |
| Audio input file | 50 MB, WAV/MP3 |
| Video Agent attachments | ≤20 (image/video/audio/PDF) |
| Output (avatar videos) | 25 fps, 128–4096 px/axis, ≤50 scenes, ≤30 min |
| Aspect ratio (avatar/image) | 16:9, 9:16, 4:5, 5:4, 1:1, auto (default 16:9) |
| Aspect ratio (cinematic/hyperframes) | 16:9, 9:16, 1:1 |
| TTS | 1–5000 chars, speed 0.5–2.0× |

## Idempotency-Key (all POST mutations)
Header `Idempotency-Key: <1–255 chars [A-Za-z0-9_:.-]>` (UUID = safe default).
- Same key within 24h → replays original response.
- Same key while original in flight → 409 `request_in_progress`.
- Scope: per-endpoint + per-resource.

## Error codes (v3 standard format)
```jsonc
{ "error": { "code": "...", "message": "...", "param": "field", "doc_url": "https://developers.heygen.com/docs/error-codes#..." } }
```
Codes: `invalid_parameter`, `authentication_failed`, `unauthorized`, `rate_limit_exceeded`, `resource_limit_reached`, `request_in_progress`, `not_found`, `internal_error`, `download_failed` (URL fetch failed), `gateway_timeout` (external fetch timed out), `ai_vendor_access_restricted` (workspace AI policy), `unlimited_mode_disabled`, `voice_unavailable` (clone failed/expired), `ephemeral_upload_disabled`, `avatar_group_not_found`, `webhook_not_found`.

| HTTP | Meaning |
|---|---|
| 200 | OK |
| 400 | invalid_parameter / validation / download_failed |
| 401 | unauthorized |
| 404 | not_found / avatar_group_not_found / webhook_not_found |
| 409 | request_in_progress (idempotency in flight) / webhook registration conflict |
| 429 | rate_limit_exceeded (+ Retry-After) |
| 500 | internal_error |

Pagination: cursor-based (`has_more`, `next_token`/`next_cursor`) → `?cursor=...&limit=20`.

## Gotchas (verified 2026-06-05)

- **Auth header `x-api-key`** (case-insensitive). NOT Bearer (unless OAuth). NOT `X-Api-Key` required-case.
- **Wallet $0.00** — top up before billable jobs; check `GET /v3/users/me`.
- **`POST /v3/videos` is a 3-way union** on `type`: `avatar` / `image` / `cinematic_avatar`.
- **Cinematic `avatar_id` is an ARRAY** of 1–3 look IDs; no script/voice; flat $7.
- **Translation: `output_languages` = language NAMES not codes** (`'Spanish (Spain)'`), field is `video` not `video_url`. Get names from `GET /v3/video-translations/languages`.
- **Lipsync uses `video`+`audio` asset unions**, not `video_url`/`audio_url` top-level.
- **TTS field is `text`** (not `input`). **Voice clone fields are `audio`+`voice_name`** (not `audio_url`+`name`). **Voice design is `POST /v3/voices`** with `prompt`.
- **Avatar V opt-in:** `engine: {"type":"avatar_v"}` (object). `motion_prompt`/`expressiveness` rejected with it. Eligibility per **look**. `image` type can't use Avatar V.
- **Avatar V = same price as IV** (since 2026-05-12).
- **aspect_ratio default 16:9** — for Shorts always pass `"9:16"`. Cinematic/HyperFrames support only 16:9/9:16/1:1.
- **`voice_settings.speed` is 0.5–1.5** (TTS endpoint speed is 0.5–2.0).
- **Webhook `signing_secret` shown once**; `PATCH` to change url/events, `rotate-secret` for new secret.
- **`fps_mode` strict enum:** `vfr|cfr|passthrough`.
- **Large assets:** use `direct-uploads` (init → PUT → complete), not 32 MB multipart.
- **Send Video Agent message = `POST /v3/video-agents/{session_id}`** (the session itself), not `/messages`.
- **Output URLs expire** — download or re-poll.
- **Studio API (multi-scene) + Template API** remain v2-only.
- **`callback_id`** echoed verbatim in webhook `event_data.callback_id`.

## Custom avatar setup reference
Example config:
```yaml
avatar_id: YOUR_AVATAR_ID    # verify v3 look_id via GET /v3/avatars/looks/{id}
voice_id: YOUR_VOICE_ID
dimension: {width: 720, height: 1280}          # → aspect_ratio "9:16" in v3
```
Verify look compatibility via `GET /v3/avatars/looks/<YOUR_AVATAR_ID>`: check `status: completed`, `supported_api_engines` (`["avatar_v","avatar_iv","avatar_iii"]`), and `default_voice_id`.

## MCP server (no API key)
HeyGen Remote MCP — Claude Web/Code, Cursor, Gemini CLI, OpenAI, Manus, Superhuman. OAuth, no local server. https://developers.heygen.com/mcp/overview. Tools: `create_video_from_avatar`, `create_video_from_image`, `list_videos`, `get_video`, `delete_video`, `create_digital_twin`, `create_photo_avatar`, `create_prompt_avatar`, `create_avatar_consent`, `list_avatar_looks`, `get_avatar_look`, `update_avatar_look`, `create_lipsync`, `create_video_translation`, `design_voice`.

## CLI (heygen) — статус в реестрах

Вендорский пакет `heygen` в npm **unpublished** (`@heygen/cli` и `heygen-cli` — 404, на PyPI дистрибутива нет).
Не тратить ход на вызовы `heygen video create …` и аналогичные команды вендорского CLI.
Рабочие входы: прямые вызовы Public API из `references/` (curl / Python по `x-api-key`) и HeyGen Remote MCP.

## Справочники (читай ТОЛЬКО нужный)

| Файл | Когда читать |
|---|---|
| `references/endpoints-v3.md` | ищешь эндпоинт или проверяешь, есть ли он в v3 |
| `references/api-payloads.md` | формируешь тело запроса: видео, HyperFrames, аватары, голоса, липсинк, перевод, ассеты, вебхуки |
| `references/python-client-and-recipes.md` | пишешь код под HeyGen, нужен клиент с поллингом и рецепты |
| `references/liveavatar.md` | реалтайм-аватар (отдельный сервис, отдельная тарификация) |

## Local references
- Creds: `~/.gemini/vault/.credentials.master.env` → `HEYGEN_API_KEY` / `_DEV` / `_AGENT`
- Changelog: https://developers.heygen.com/changelog · OpenAPI online: https://developers.heygen.com/openapi/external-api.json

## Use cases → endpoints
| Goal | Endpoint(s) |
|---|---|
| Highest-quality talking head | check look eligibility → `POST /v3/videos` + `engine:{"type":"avatar_v"}` |
| Default avatar video | `POST /v3/videos` type=avatar (omit engine) |
| Cinematic prompt video (Seedance) | `POST /v3/videos` type=cinematic_avatar |
| Animate arbitrary image | `POST /v3/videos` type=image |
| Render HTML motion graphics | `POST /v3/hyperframes/renders` |
| Lip-sync ElevenLabs audio | upload asset → `POST /v3/videos` audio_asset_id |
| Dub existing video | `POST /v3/lipsyncs` (precision) |
| Multilingual webinar | `POST /v3/video-translations` (output_languages names) |
| Edit subtitles before render | proofreads → srt PUT → generate |
| Prompt-to-video AI | `POST /v3/video-agents` |
| Voice from description | `POST /v3/voices` (design) |
| Clone a voice | `POST /v3/voices/clone` |
| TTS only | `POST /v3/voices/speech` (Starfish) |
| Background music | `GET /v3/audio/sounds` |
| Brand-consistent video | `POST /v3/video-agents` + brand_kit_id |
| Custom term translation | brand_glossary_id (`GET /v3/brand-glossaries`) |
| Large file upload | `/v3/assets/direct-uploads` → complete |
| Transparent BG video | output_format=webm + remove_background=true |
| Safe POST retries | Idempotency-Key header |
| Async tracking | callback_url + callback_id OR managed webhook |
| Multi-scene / templates | v2 Studio API / Template API only |

## Web-Session Client (optional, uses your own browser session)
- `scripts/heygen_web_client.py` — client for HeyGen Web endpoints (supply your own `HEYGEN_WEB_TOKEN` / session env var).
- `references/web-session.md` — endpoints and auth notes.
