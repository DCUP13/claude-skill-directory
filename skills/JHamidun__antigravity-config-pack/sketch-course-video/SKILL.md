---
name: "sketch-course-video"
description: "Скетч-видео на Remotion из записи спикера: урок или сторис, рисунок по контурам. Триггеры: «видеоурок со скетчами». НЕ рилс с нуля→video-montage"
full_description: "Скетч-видео на Remotion из записи спикера: урок или сторис, рисунок по контурам. Триггеры: «видеоурок со скетчами». НЕ рилс с нуля→video-montage"
recommended_model: "claude-opus-5-5"
---


# Sketch Course Video

Turn real recorded lessons into readable, deliberately paced videos. Reuse the approved hand-drawn reveal engine rather than generic template animation. Communicate in Russian; production code and identifiers in English.

> **Локальная среда.** Навык лежит в `~/.gemini/config/skills/sketch-course-video` и при работе только читается: `common.writable()` откажет в записи в системные каталоги конфига и в папку навыка. Джобы складывай в `./video-jobs/<YYYY-MM-DD>-<slug>/` (при нехватке места на системном диске — на отдельный том). Для изоляции Python используй `python -m venv --system-site-packages`, а для временных файлов рендера направляй `TEMP`/`TMP` в `./video-jobs/_tmp`. `raw_edit.py --start` и `pipeline.py --start` дольше 10-минутного потолка шелла: запускай в фоне, отмена — файл `STOP`. JSON-конфиги пиши файловым инструментом, не через heredoc. Официальные навыки Remotion — плагин `remotion@remotion-local` (create, render, best-practices, markup, multimedia и др.).
>
> **Акцент рисунка** задаётся у источника: `"accent": "yellow"` (по умолчанию, урок) или `"coral"` (сторис, #E05A47). Красный/оранжевый жёлтое правило не рисует вовсе. Цвет маркера и подчёркивания заголовка берётся из `palette.accent` сцены.
>
> **Вертикаль 9:16** движок поддерживает: `video` 1080×1920, панели любой чётной геометрии, крупные многострочные заголовки слева через `titleLayout`, сцена-полоса заголовка над живым видео (`arts: []`), `captions.py --width 1080 --height 1920`. Плашка имени, CTA и логотипы — PNG через `branding.logos` с интервалами. Лист скетчей может быть RGBA (маска считается по наложению на фон темы).
>
> **Субтитры как в уроке** — `captions.py --highlight pill`: жёлтая плашка под первым термином реплики; термины со звёздочкой ловят словоформы (`копилк*`).
>
> **Рантайм Remotion общий:** `./video-jobs/_runtime` (ставится один раз, в project.json — `"paths": {"runtime": "./video-jobs/_runtime"}`).

## Когда применять

- «видеоурок со скетчами»
- «собери скетч-урок из записи спикера»

## Start here

0. **Записи нет, есть только тема** («сделай объяснялку про X»): маршрут [explainer-from-prompt.md](references/explainer-from-prompt.md) (сценарий из битов → листы → озвучка → рамки → `scripts/explainer_project.py` собирает `project.json` и бумажную основу), дальше шаги 5–7 ниже.
1. Locate actual source recordings, slide art, transcript/notes and latest approved export. Inspect live files; never assume a previous task completed. Do not select takes by sorted filenames alone.
2. Run `python -B ~/.gemini/config/skills/sketch-course-video/scripts/project.py init ./video-jobs/<YYYY-MM-DD>-<slug>` (new empty directory). All state/logs/assets/outputs belong to that project, not the installed skill. Source recordings stay untouched.
3. For raw inputs, read [production.md](references/production.md) and build an explicit edit map. For a visual revision preserve the approved base's repaired audio.
4. Read [animation.md](references/animation.md) before drawing and [design.md](references/design.md) before changing layout. New style: short proof first. Already approved style + request for whole video: complete it without another approval loop.
5. Configure `project.json` per [config.md](references/config.md). Run `scripts/pipeline.py <config>` for a plan, then `--start`. Run `scripts/raw_edit.py <edit.json> --start` first if no approved base exists.
6. Multiple lessons: `scripts/batch.py <batch.json> --start`; see [batch-qa.md](references/batch-qa.md). No unbounded agent/render swarm.
7. Deliver the actual MP4 by absolute path, plus SRT, cover, manifest and QA. Inspect Preview.jpg and contact-sheet frames with Read; for a timecoded pass use skill `watch-video`. For Russian TTS (ElevenLabs v4) run direct audio QA before render/publish via `read_file` on a compact 48k mono MP3 (`22050 Hz`, `< 500 KB` in `scratch/`). Technical PASS does not prove lip sync, pronunciation or full visual review.

## Visual contract

- Alternate light paper and dark panels by meaning, not a timer. A visible marker is selective, not attached to every stroke.
- Reveal the approved illustration along its contours, then hatching and accent fills. Do not replace detailed sketches with generic boxes or a fade-in.
- Tie beats to spoken words. The final step must finish before the cut. A layout change must not restart a continuous drawing.
- Crisp typeset headings; selective handwritten short labels; readable captions in a dedicated band, not over slides or face.
- Anchor the speaker at a softly rounded panel's bottom. Light/moderate gradient behind dark clothes. No floating torso, doubled borders or stretched face.
- Logos are **optional and brand-agnostic**: `branding.logos: []` by default. Any authentic supplied assets, one or many. No built-in logos, name, portrait, course identity or statistics.
- Use purposeful split/large-slide/speaker-close/concept/real-UI shots. A schematic must not be passed off as an actual interface.

## Reliability invariants

- One integer `[start,end)` frame clock. Normalize source PTS/FPS. No copying old lesson timestamps into a new lesson.
- Speech cuts change camera, illustrations and caption timing together through the edit map. Never time-stretch speech to fit animation.
- For visual revisions copy the approved audio bitstream and verify its hash. Audio identity preserves existing sync; it does not establish that sync was correct.
- Preserve source PNG bytes and hashes. Compute reveal masks/paths locally. For new illustrations or image edits use skill `image-generation` (default `gemini-3.1-flash-image-preview`; dense Cyrillic → `gemini-3-pro-image-preview`; one identity across a series or multi-reference → `gpt-image-2.5-sunburst` via skill `openai-dalle`) unless the user specifies another provider. Save prompt, model id and SHA256 beside the PNG; check the real format with PIL before naming it .png.
- Check input color range/matrix and convert explicitly to BT709 limited. Never apply range conversion twice.
- Missing inputs and failed tests stop the run. Bound retries/timeouts; resume only verified caches; honor STOP. No silent fallback to an old export.
- No raw recordings, private documents, secrets, proprietary fonts or dependency trees bundled inside the skill. No automatic uploads/publishing/provider installation.

## Read only the active-stage reference

- [explainer-from-prompt.md](references/explainer-from-prompt.md): объяснялка по теме без записи спикера: правила сценария, раскадровка, озвучка по битам, рамки значков, сборка проекта.
- [production.md](references/production.md): ingest, sync, edit map, raw assembly, keying, audio/captions.
- [animation.md](references/animation.md): prompts, three treatments, original-art tracing, marker and connected arrows.
- [design.md](references/design.md): layout, palette, optional branding, shot grammar.
- [motion-prompts.md](references/motion-prompts.md): what transfers from 475 Opus 5.5 motion videos — ask for the brand kit first, one style bible per series, graphics over a talking head (density, one uncut audio stretch each), phrase-based choreography, anti-slop list, contact sheet before render. Read before designing a new series or a lesson's graphics.
- [config.md](references/config.md): commands and executable manifest contract.
- [recording-notes.md](references/recording-notes.md): OBS and full spoken notes without hard wraps.
- [batch-qa.md](references/batch-qa.md): batching, proof/full-render checks and delivery gate.
- [provenance.md](references/provenance.md): origin, scripts and automation boundaries.

## Stories from a webinar recording (story-v3)

Five 1080×1920 stories cut from a webinar's highlights (quiz, case, idea, event, invite): the live screen in a panel
with zooms and step spotlights, the speaker's face circle, karaoke captions, graphite-pencil drawings revealed along
their contours, chat/tally/stat/note callouts, a CTA scene with a button. Route (Russian):
[webinar-stories.md](references/webinar-stories.md); project template: `templates/story-v3/` (Remotion `StoryV3`,
`tools/prep_from_recording.py`, `render.py`, `gen_art.py`, `trace_art.py`, `fix_av.py`, `STORYBOARD.md`); new project: `python -B scripts/story_project.py <new dir>` (copies the template outside
the skill, without node_modules, caches and *.bak). Inputs come
from the webinar montage job of skill `video-editor` (`references/webinar-montage.md`) or straight from a Zoom
recording of a class (§7 of the route: clock alignment, what to blur and what not to, edge checks, the 60 s Telegram
limit, several producers in one project). The face is the speaker's live face from the recording, even from a small
Zoom tile (upscale with Real-ESRGAN x4plus). Optional story.json
props: `portrait` + `faceEnv` (studio photo with a voice ring — only when there is no face video at all),
`question` callout (a participant's question as a card),
`cta.lead/sub/tgIcon` (one set per series), sound design — `music` (a bed ducked under the voice by the voice
envelope), `sfx` and `sfxAuto` (whoosh on zooms, pop on steps, riser into the end card). Tools: `face_env.py` (voice
envelope: portrait ring + music ducking), `sfx_synth.py` (code-synthesized SFX kit), `audio_check.py` (is a generated
track music or noise — tonality gate; catches noisy generative music beds), `mix_bed.py` (music bed under a finished
clip, level in dB against the VOICE — default `--gain -5 --duck 5`; prints the measured ratios),
`make_bed_story.py` (seamless beat-matched loop of a short track), `ocr_privacy.py scan|burn` (OCR privacy
blur burned with OpenCV), `edge_check.py` (piece edges by envelope + Deepgram per piece). Always finish a render with `tools/fix_av.py`: Remotion's AAC keeps 2048 priming samples, the soundtrack
plays 42.7 ms late.

**Whole-video route (§8 of the route):** "watch the whole recording with Gemini, find the strong
moments, make stories" = `tools/whole_video/` (`make_chunks.py` → 13-min chunks with the recording clock burned in, `gemini_moments.py` → two Gemini models watch every chunk
and quote hook/payoff verbatim, `anchor_moments.py` → quotes snapped to the Deepgram words, 50 clusters, `sent.py` → sentences with pauses; config `whole_video.example.json`; chunk keys `encoder` (default h264_nvenc, `libx264` on a machine
without NVENC), `workers`, `font_file`; offline test `scripts/tests/test_whole_video.py`),
then one builder agent per story (Workflow: build → independent verify → fix → series critic; brief example `SERIES.example.md`, shared values `series.example.json` +
`tools/apply_series.py`). New tools of that run: `export_slides.py`/`slide_video.py` (CLEAN slides 3840×2160 from the deck as the screen source — no participant strip),
`edges.py` (pause explorer: cut by SOUND, Deepgram times at phrase ends lie by 1–2 s), `words_from_voice.py` (captions from Deepgram on the story's own voice + Whisper diff),
`ctc_align.py` (independent CTC forced alignment of the captions), `face_esr.py` (live face from a small Zoom tile, ESRGAN x4plus, GPU slots), `check_story.py` (static checks
before a 20-minute render), `final_check.py`, `contact_sheet.py`. `StoryV3` got the prop `cta.art` (the end-card drawing; one drawing per series). Whole-slide element
tracing for the long montage lives in `video-editor/scripts/webinar/slides/sketch_slide.py` (same engine,
`order_strokes(..., lettering=True)` for text).

## Bundled executable toolkit

`project.py` creates an isolated project; `media_tools.py` inventories, estimates audio offsets and unwraps notes; `raw_edit.py` assembles explicit A/V cuts and layers; `prepare.py` extracts stroke masks; `pipeline.py` type-checks/builds/tests/renders/composites/verifies; `explainer_project.py` turns a beat storyboard with timed narration and icon boxes into `project.json` plus a paper base video (topic-only explainers); `story_project.py` copies the story-v3 template into a new project folder; `captions.py` formats SRT into measured two-line ASS with optional time-specific positions; `batch.py` runs bounded sequential jobs. `transcribe.py` optionally uses an existing local faster-whisper model (extra dependency, no automatic download; при запуске локального `faster-whisper` на NVIDIA GPU с `--device cuda` оптимальный режим — `--compute-type int8_float16` или `float16`, полная скорость Tensor Cores в CTranslate2), or use skill `deepgram` (nova-3) for a draft. `assets/remotion/SketchPanel.tsx` and `scripts/trace.py` contain the actual drawing engine. Tests ship with the scripts.

Automation removes repetitive rendering work. Editorial cut selection, transcript correction, semantic timing and perceptual A/V review remain explicit work, not invented one-click decisions.

## Known Gotchas (Auto-Learned)

- **При трассировке оригинальных слайдов gpt-image-2.5 боковые стрелки/линейки перекрывали зазор под заголовком (заголовок резался вертикально пополам), а os.replace(.sketch.json) разрывал hardlink внутри бандла bundle_lite.mjs** → **Fix:** Искать горизонтальную долину под заголовком по центральной полосе x=420..1500 после первого пика текста (y_top_ink+68..188); после перезаписи .sketch.json через os.replace перелинковывать public/panels в out/<bundle>/public через linkAll() и размещать круглый PiP 188x188 в чистом поле угла [1704,856,188,188]
- **При автопоиске плитки спикера Zoom на 4K записи (rx0 = 0.78 * vw) YuNet может захватить иллюстрацию лица на самом слайде презентации , а чтение contact-sheet до завершения фонового скрипта калибровки падает с file does not exist** → **Fix:** Ограничивать поиск правой плитки спикера на 4K Zoom полосой rx0 >= int(vw * 0.93) (x >= 3570, y <= 140), а для полноэкранных камер задавать отдельный fullscreen_or_tile ROI; читать contact-sheet только после уведомления о завершении фоновой задачи
- **На Windows в Remotion флаг --gl=swangle вешает <OffthreadVideo> на этапе композитинга, из-за чего финальный qa_gates отчёт не создаётся** → **Fix:** Не передавать --gl=swangle для сцен с <OffthreadVideo> на Windows; оставлять штатный ANGLE и проверять Test-Path перед read_file отчётов гейтов
