# IdeasGlow Subtitle (v0.1)

Local-first, agent-native subtitle generation for video files. Give your AI agent a video
**path**; the skill extracts audio, transcribes it locally, prepares a compact review report
for the agent, and exports SRT/VTT (or burns subtitles into the video). The video itself never
enters the model context.

This is an independent, cross-platform implementation for the IdeasGlow workflow. It is
inspired by the four-layer subtitle-correction approach described by the open-source
[oil-subtitle](https://github.com/oil-oil/oil-subtitle) project, but the code here is written
from scratch and is not tied to macOS or to one API vendor.

## Why it fits large videos

- **The agent never reads the video or audio.** Only file paths, small JSON reports, and
  optional JPEG frames are exposed.
- **Heavy work runs in a local background worker.** `run --detach` returns immediately; poll
  `status`.
- **Long audio is chunked** (local: 20 minutes; API: 10 minutes) with overlapping windows.
  Chunk results are cached, so interrupted runs resume without redoing completed chunks.
- **Transcripts stay paged.** `report` gives a small candidate list; `transcript` serves
  excerpts on demand. The whole transcript is never dumped into one tool call.
- **No server or account.** It runs on the user's machine, inside their own agent. Only
  optional ASR API calls leave the machine (and only the extracted audio chunks).

## Quick start

Requirements: `uv` and Python 3.9+ on macOS, Windows, or Linux. The code is written to be
cross-platform, but the bundled tests and smoke test have been run on macOS arm64 only;
Windows and Linux still need real-device validation. `ffmpeg` is provided by the
`imageio-ffmpeg` Python dependency; for burn-in with styled subtitles, install a system
`ffmpeg` with libass (the bundled ffmpeg may or may not include it) and refresh `doctor`.

From a clone or downloaded copy of this repository:

```bash
git clone <repository-url> ideasglow-subtitle
cd ideasglow-subtitle
uv sync --project .
uv run --project . ideasglow-subtitle doctor
```

If you downloaded a ZIP instead, unzip it and run the same commands from the
`ideasglow-subtitle` directory.

First local transcription downloads a Whisper model (the default is `small`). If you have a
GPU, faster-whisper will use CUDA when available; otherwise it runs on CPU. For higher
accuracy, use `--model medium` or `--model large-v3` (slower and larger download).

## Agent workflow

The agent-facing contract is in [SKILL.md](SKILL.md). In short:

```bash
IGS="uv run --project /path/to/ideasglow-subtitle ideasglow-subtitle"

# 1. Start a background job (no API key needed with local ASR)
$IGS run "/path/to/video.mp4" --lang auto --detach
# output includes job_dir

# 2. Poll
$IGS status /path/to/video.subtitle-work

# 3. Review only small reports
$IGS report /path/to/video.subtitle-work --limit 40
$IGS transcript /path/to/video.subtitle-work --offset 0 --limit 80

# 4. Optional: verify technical terms against frames
$IGS frames /path/to/video.subtitle-work --candidate c0007

# 5. Apply decisions (replacements / keep)
$IGS apply /path/to/video.subtitle-work decisions.json

# 6. Export
$IGS export /path/to/video.subtitle-work --overwrite
# or, for long videos, burn in the background
$IGS export /path/to/video.subtitle-work --burn --detach
```

If no agent review is wanted, `run --auto` exports immediately after transcription:

```bash
$IGS run "/path/to/video.mp4" --lang en --auto --detach
$IGS run "/path/to/video.mp4" --lang en --auto --burn --detach
```

## Choosing the delivery format

Default: **SRT + VTT sidecar files, no burn**.

| User's destination | Deliverable | Notes |
|---|---|---|
| Premiere / Final Cut / DaVinci / 剪映 | SRT | Most editors import SRT |
| Web page / HTML5 player | VTT (WebVTT) | Sidecar caption track |
| Platform upload (YouTube etc.) | SRT or VTT | Keep the source file; platforms accept both |
| Direct social publishing / no editor | Burned MP4 (`--burn`) | Hard-coded subtitles, re-encodes the video; companion SRT/VTT are also written with current defaults |
| Both editing and direct publishing | SRT/VTT and a burned MP4 | `export --burn` writes all three by default; `--overwrite` only if files already exist |

The sidecar format is selected with `--format srt`, `--format vtt`, or
`--format srt,vtt` on `export` (or `run --auto`). `--format` is not part of the ASR/review
pipeline and can be changed at export time. v0.1 supports SRT, VTT and hard burn-in; ASS
styling, soft-subtitle tracks, and burn-only exports (no sidecar files) are not implemented
yet.

## Outputs

By default the job lives at `<video folder>/<video stem>.subtitle-work/` and final files are
written next to the video:

| File | Meaning |
|---|---|
| `<stem>.srt` | SubRip subtitles |
| `<stem>.vtt` | WebVTT subtitles |
| `<stem>.subtitled.mp4` | Burned-in subtitles (only with `--burn`) |
| `job.json` | Job options + state (`stage`, `progress`, `paths`, `error`) |
| `raw_transcript.json` | ASR output with word-level timestamps |
| `transcript.json` | Current transcript (after glossary and decisions) |
| `review.json` | Candidate list with statuses |
| `frames/` | Optional verification JPEGs |
| `decisions-log.json` | Audit log of applied decisions |
| `worker.log` | Background worker output |

Artifacts are written atomically. Derived stages are reused when the job is resumed with the
same input and options. Changing model/language/glossary or output settings requires a new
`--work-dir` (the CLI reports non-matching options instead of silently mixing results).

## Review decisions

```json
{
  "decisions": [
    {"id": "c0003", "action": "replace", "suggested": "Claude"},
    {"id": "c0004", "action": "keep"},
    {"segment_id": 17, "original": "Grok 46", "suggested": "Grok 4.6"}
  ]
}
```

- `replace`: substitute a candidate's `original` (id-based) or a manual substring.
- `keep`: mark a candidate verified without changing the text.
- Manual replacements require `segment_id`, `original`, and `suggested`; `original` must occur
  exactly once in the segment and must not be a fragment inside a longer English token.
- Rejected decisions are returned with a reason; nothing is silently dropped.

## Configuration

Default config directory: `~/.config/ideasglow-subtitle/` (Windows: `%APPDATA%\ideasglow-subtitle`).
Override with `IDEASGLOW_SUBTITLE_HOME`.

- `glossary.json`: `[{"wrong": "Grok 46", "correct": "Grok 4.6"}]`
- `hotwords.json`: `["Claude Code", "Seedance", {"text": "GPT-5"}]`

Place these files in the config directory, or pass `--glossary` / `--hotwords`. Glossary
replacements are deterministic (case-insensitive, whitespace-tolerant) and are applied once
after transcription. A copy of the inputs used by a job is stored under
`<work-dir>/inputs/` so a background worker sees the same data.

## ASR backends

### Local (default)

- Engine: `faster-whisper`
- No API key; audio never leaves the machine.
- Word timestamps enabled; chunks overlap by one second and are merged at word level.
- Chinese display uses jieba word boundaries, removes spaces between Chinese characters, and
  balances two-line cues; numeric units such as `25条` stay together.
- `--device auto|cpu|cuda`, `--compute-type auto|int8|float16|...`, `--chunk-seconds`.
- The default model is `small`. `--model` also accepts a local model directory (for example a
  downloaded CTranslate2 model).

### OpenAI-compatible API (optional)

```bash
export IDEASGLOW_SUBTITLE_ASR_API_KEY="..."   # or OPENAI_API_KEY
$IGS run video.mp4 --asr openai --asr-model whisper-1 --asr-api-base https://api.openai.com/v1
```

- The extracted audio is split into ~10-minute WAV chunks and uploaded to the configured
  `/audio/transcriptions` endpoint. The video itself is not uploaded.
- Use a model/provider that returns timestamped segments (`verbose_json`). Word timestamps are
  requested when supported and fall back to segment timestamps.
- Do not put keys in command lines, reports, or `SKILL.md`; the CLI only reads environment
  variables.

## Burn-in notes

- `--burn` requires an ffmpeg with the `subtitles` filter (libass). `doctor` reports whether
  the selected ffmpeg has it.
- Set `IDEASGLOW_SUBTITLE_FFMPEG=/path/to/ffmpeg` to choose a specific binary. Candidates are
  checked in this order: env var, system `ffmpeg`, bundled `imageio-ffmpeg`.
- v0.1 uses one simple default style (white text, thin dark outline). Caption styling
  templates are not part of this version.
- Burn-in re-encodes video (H.264) and audio (AAC); use `--detach` for long videos.

## Development

```bash
uv sync --project . --extra dev
uv run --project . --extra dev pytest
```

The tests cover cue building (word- and text-based fallback), CJK segmentation and line
breaking, candidate generation, glossary matching, decision validation, chunk merging, and a
mock OpenAI-compatible ASR server. The package is tested on Python 3.9 and 3.14 (uv-managed).
PyAV is pinned below 19 because faster-whisper 1.2.1 uses a decoder API that PyAV 19 removed.

See [TESTING.md](TESTING.md) for the smoke-test procedure, interruption/resume check, negative
cases, and the results of the latest real-video test round. The automated smoke test is:

```bash
uv run --project . python scripts/smoke_test.py --video /path/to/clean.mp4 --burn
```

## Limitations (v0.1)

- No translation, dubbing, styled caption presets, or batch processing yet.
- No automatic vision-model/OCR calls; the agent may inspect the frames produced by `frames`
  only if it supports images.
- Candidate detection is heuristic (technical-looking tokens, versions, low-confidence ASR
  words). The agent should page through the transcript for high-accuracy work.
- Local Whisper quality and speed depend on the model and hardware.
- The skill does not set up `uv` for you; the agent should check/install it.
- Hardcoded (burned-in) captions are not detected. If the source video already has visible
  captions, burning new subtitles will overlap them; verify frames or use a clean source/crop.

## License

MIT. See [LICENSE](LICENSE).

## Attribution

This package is original code written for IdeasGlow. It is inspired by the publicly described
method in oil-subtitle; no source code or license from that repository is included here.
