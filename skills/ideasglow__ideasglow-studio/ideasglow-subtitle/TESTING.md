# Testing IdeasGlow Subtitle

Last verified: 2026-12-16, macOS arm64, Python 3.9.6 and uv-managed Python 3.14,
`faster-whisper` 1.2.1 with the local `small` model, `jieba` 0.42.1.

Platform coverage so far is macOS arm64 only. Windows and Linux code paths are written but
have not been run on real devices yet; add CI smoke tests before claiming cross-platform
support.

## 1. Automated regression tests

```bash
uv sync --project . --extra dev
uv run --project . --extra dev pytest -q
```

20 tests cover:

- word- and text-based cue building (line wrapping, sentence/timing splits);
- CJK word boundaries: jieba merging, no spaces between Chinese characters, numeric
  units such as `25条`, balanced two-line cues;
- glossary matching (case/whitespace tolerant);
- candidate generation and paging;
- decision validation: unknown ids, duplicates, empty replacements, non-unique
  substrings, Latin-fragment boundaries, `keep`;
- word-level merging of chunks, de-duplication at boundaries, ASCII tokenizer fragments
  (`sk` + `ill` → `skill`, `4.` + `6` → `4.6`);
- the OpenAI-compatible ASR adapter against a local mock HTTP server, including retry
  without `timestamp_granularities[]`;
- job status marks a dead active worker as `stalled` rather than active;
- an export refused by a busy lock or by existing outputs does not turn the job into `failed`.

These tests do not download a Whisper model and do not call a real external API.

## 2. Smoke test on a real, clean video

Use a video that has **no subtitle stream and no burned-in captions**. Check before the run:

```bash
ffmpeg -hide_banner -i "$VIDEO" 2>&1 | grep -E "Stream|Duration"
# Sample a few frames and visually inspect them for existing burned-in captions.
```

If the only source at hand has burned-in captions, derive a clean test clip by cropping
above the caption band (adjust the crop to the source resolution). The clip used in the
2026-12-16 round was made from a 1920×1080 video:

```bash
ffmpeg -ss 0 -t 30 -i source.mp4 \
  -vf "crop=1920:900:0:0,scale=1280:-2" \
  -c:v libx264 -preset veryfast -crf 23 -c:a aac -b:a 96k clean30.mp4
```

Run:

```bash
uv run --project . python scripts/smoke_test.py --video "$VIDEO" --burn
```

The script:

1. runs `doctor`;
2. starts `run --auto --burn --detach`;
3. polls `status` until `complete` or `failed`;
4. validates SRT/VTT parsing, cue ordering/non-overlap, line count, duration;
5. calls `frames` and checks JPEG output;
6. probes the burned MP4 duration against the source.

A successful run ends with `SMOKE TEST PASSED`. Artifacts are kept in a temporary
directory and the path is printed. For very long videos, pass `--timeout`.

The script is intentionally not part of the pytest suite because it needs a real model and
real media.

## 3. Agent review workflow

Exercise the path that the user's agent follows:

```bash
IGS="uv run --project . ideasglow-subtitle"
$IGS run "$VIDEO" --lang auto --detach
$IGS status "$JOB_DIR"
$IGS report "$JOB_DIR" --limit 40
$IGS transcript "$JOB_DIR" --offset 0 --limit 80
$IGS frames "$JOB_DIR" --candidate c0007   # optional visual evidence
# write decisions.json
$IGS apply "$JOB_DIR" decisions.json
$IGS export "$JOB_DIR"
```

Checks:

- the job stops at `review_ready` when `--auto` is not used;
- `report`/`transcript` pagination is stable;
- `apply` rejects non-unique substrings and fragments inside longer Latin tokens;
- `export` refuses to overwrite existing outputs without `--overwrite`;
- after applying more decisions to an already-exported job, `status` becomes `reviewed`
  and a subsequent `export --overwrite` produces the updated files.

## 4. Interruption and resume

The local and API transcribers cache each audio chunk as JSON. To verify resume:

1. Start a chunked job: `run "$VIDEO" --chunk-seconds 5 --auto --detach`.
2. Wait until at least one `asr-chunks/local/chunk-*.json` exists, then kill the worker.
3. `status` should show `stalled: true` (stage is active, no live worker/lock).
4. Run the same `run ...` command again (through `create_or_resume_job`).
5. The job should complete; the mtime of previously written chunk JSON files must remain
   unchanged while missing chunks are created.

The audio itself is still re-extracted only if `audio.wav` is missing; derivative files
(`raw_transcript.json`, `transcript.json`, `review.json`) are never overwritten when they
already exist.

## 5. Negative cases

| Case | Command / fixture | Expected |
|---|---|---|
| Missing video | `run /tmp/no-such.mp4` | JSON error on stderr, non-zero exit |
| Video without audio | 2 s color MP4 | job `failed` with an ffmpeg "no audio stream" error; no fake transcript |
| Existing outputs | `export "$JOB_DIR"` twice | second call refuses unless `--overwrite` |
| Different run options | change `--model` for the same work dir | error names the differing option |
| Malformed decisions | bad JSON or invalid segments | JSON error; no transcript mutation |
| API provider failure | mock server returns 400 twice | job failure with HTTP code, no key leaked |
| Stale worker | kill worker | `stalled: true`; rerun resumes |

## 6. Findings from the 2026-12-16 test round

A real workspace video (5:16, 1080p, Chinese speech, no subtitle stream) was used:

- default local run (`chunk_seconds=1200`) produced 168 fine-grained segments and reached
  `review_ready`; a 120 s chunked run produced 28 merged segments and also completed;
- frames were used to verify ambiguous product names: the audio said "Flava / Flauer" while
  the screen clearly showed **Flova**; the visual evidence was applied through decisions;
- SRT/VTT export, final-SRT validation, and the review/apply loop all passed;
- the source has **burned-in captions** even though it has no subtitle stream, so burning new
  subtitles onto it would overlap existing captions. A 30 s clip cropped above the burned-in
  area (top 900 of 1080 px, then scaled to 1280×600) was used for auto+burn and the smoke
  test; the burned frame was visually inspected;
- interruption at chunk 1 of 6, followed by a rerun, completed with the first chunk's cache
  file unchanged.

Issues found and fixed in this round:

1. `faster-whisper` 1.2.1 calls a PyAV decoder API removed in PyAV 19 → pinned `av<19`.
2. Whisper tokenized Chinese into single characters and split words across cue/line
   boundaries (`内/容`, `提/供`, `学/习`) → added jieba-based word boundaries; segment
   generation now also merges CJK words before rebuilding multi-chunk segments.
3. Chinese output carried ASR-inserted spaces between Chinese characters and showed orphan
   second lines → removed CJK–CJK spaces in display text and balanced two-line cues
   (preserving strict improvement so already-good splits are not made worse).
4. Numeric units (`25条`, `61000位`) could be split across lines → merged digit tokens with
   a following CJK unit for CJK display.
5. A killed detached worker left `active: true` with `worker_alive: false` and no clear
   signal → added `stalled`; reruns resume.
6. The OpenAI-compatible backend previously had no automated coverage → added local mock
   server tests for request shape, parsing, and the word-timestamp fallback.
7. A busy lock or an export preflight refusal (existing output files) could overwrite the job
   state with `failed` → exempted these refusals from failure handling and added regression
   tests. Detached export still reports genuine worker failures.

## 7. Pre-release checks

- [ ] `pytest` passes under `uv run --project . --extra dev pytest -q`
- [ ] `doctor` reports `ok: true`; libass availability is known before promising `--burn`
- [ ] smoke test passes on a clean no-subtitle video (with `--burn`)
- [ ] no burned-in captions in the source, or crop/clean source chosen deliberately
- [ ] outputs validated: cue order, no overlaps, duration, line count, VTT header/count
- [ ] a long job interrupted mid-transcription resumes and finishes
- [ ] no API keys or personal glossary data in the repository or SKILL.md
