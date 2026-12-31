---
name: recording-to-minutes
description: Turn a meeting, class, interview or call recording (video or audio) into a transcript, SRT subtitles and written minutes, with speech recognition running locally. Use whenever the user has a recording and wants a transcript, subtitles, a summary, minutes or action items from it — "transcribe this meeting", "make minutes from this recording", "generate subtitles", "轉逐字稿", "生成逐字稿", "出字幕檔", "幫我出會議記錄", "整理這次上課錄影" — even if they ask for only one of the three. Defaults to Traditional Chinese (Taiwan); other languages work too. Does not edit, merge or redact video.
---

# Recording to minutes

From one or more recordings, produce:

| File | Content |
|---|---|
| `<name>.srt` | Subtitles, one file per recording (`<name>_part1.srt`, … when there are several) |
| `<name>_transcript.txt` | Timestamped paragraphs of about 45 seconds |
| Minutes (`.md`) | Outcomes, decisions, action items, checked against the screen |

If the user asked for only some of these, stop there. The minutes always need the transcript first.

## Setup

- **ffmpeg** (`brew install ffmpeg`, or the system package manager)
- **[uv](https://docs.astral.sh/uv/)** (`brew install uv`)

Nothing else to install: `uv run` fetches the Python packages declared inside the script into its own cache. The first run also downloads the Whisper large-v3-turbo model (about 1.6 GB).

| Step | Tool |
|---|---|
| Audio extraction | ffmpeg, 16 kHz mono |
| Speech recognition | Whisper large-v3-turbo: `mlx-whisper` on Apple Silicon, `faster-whisper` elsewhere |
| Taiwan Traditional Chinese | OpenCC `s2twp` |
| Misheard terms | a glossary file written for this recording |

Recognition runs on this machine and the recording is not uploaded. The transcript text and any frames you open do enter this conversation; say so if the user treats the meeting as confidential.

## Steps

`<skill>` is the folder containing this file.

### 1. Decide names and places

Look where the user keeps earlier transcripts and minutes, and follow that folder, file naming and section structure. Read the latest minutes in full: they also supply people's names, project terms and open action items. With no precedent, write next to the recording and use `assets/minutes-template.zh-TW.md` (translate it for other languages).

### 2. Transcribe

```bash
uv run <skill>/scripts/transcribe.py REC1 [REC2 ...] --out DIR --name "20260105 Weekly"
```

Give several files in chronological order; they become parts of one transcript, and timecodes restart in each part so that they match each video. Use `--lang en` (or `auto`) for other languages and `--zh none` to skip Chinese conversion. Run it in the background for long recordings.

Read the console output. A near-silence warning or a missing voice usually means the wrong audio track: screen recorders often store microphone and system sound separately, so try `--track 1` or `--track mix`. Check that the dropped lines really are Whisper inventions ("請不吝點贊訂閱…") and that the end time is close to the recording's length. Whisper can also invent a stray line over silence, most often at the very start or end; compare those lines with the context and drop them with a glossary rule (`wrong =>` with nothing after the arrow).

### 3. Correct misheard terms

Skim the transcript and collect names, products and jargon that came out wrong. Mixed Chinese and English speech does this a lot. Put them in a glossary file (format: `assets/glossary.example.txt`) and run the same command again with `--glossary FILE --force`. Recognition is cached, so this takes seconds.

Search for each wrong form in context before adding it: a blanket `Cloud => Claude` also rewrites "Google Cloud". Leave a term alone when you cannot tell what was said. The glossary changes the subtitles and the transcript together, so do not hand-edit only one of them.

When satisfied, rename the outputs if the user's convention differs, and delete `DIR/.transcribe-cache`, which holds the full uncorrected text.

### 4. Read the whole transcript

Read all of it, in pages if needed, not only searches or the opening. Decisions get reversed, and next steps are usually settled in the last few minutes. Note the timecodes where a fact depends on what was on screen: "看這邊", an error message, a number, a status, who is present.

### 5. Check against the screen (video only)

Speech recognition garbles exactly the things minutes need to get right: figures, error text, file names, whether something was really finished. Look at those moments:

```bash
python3 <skill>/scripts/frames.py REC --out TMPDIR 0:12:40 0:37:40 1:03:05
```

Add `--crop W:H:X:Y` to keep only the shared screen when text is too small, and `--sheet` to tile four frames per image. Start with 10–20 moments, then look again around whatever is still unclear. When someone says "done", look for the evidence on screen.

Screens also show passwords, API keys and private chats. Never copy those into the minutes; tell the user the timecode so they can deal with the recording. Delete the frames afterwards.

### 6. Write the minutes

Write in the meeting's language, for someone who was not there. What separates useful minutes from a summary:

- **Outcome first.** What got done, what is blocked, what comes next.
- **Keep statuses apart.** Discussed, decided, started, finished and verified are different. "Deployed to preview" is not "live". If the recording ends before a result appears, say that.
- **Decisions are what people agreed to.** A suggestion or one person's opinion stays in the discussion, attributed.
- **Every action item has an owner and a finish condition.** Follow up the open items from the previous minutes: done, still open, or not mentioned.
- **Do not guess speakers.** The transcript has no speaker labels. Attribute only when context makes it clear, otherwise describe what was said.
- **Mark your own additions.** Advice that nobody raised goes under 會後補充, not under decisions.
- **Leave out private small talk** and mention to the user that the transcript still contains it.
- Put time ranges on discussion headings so that readers can find the passage. With several recordings, include the part number.

### 7. Verify and report

- Every number, name, date and status in the minutes traces back to a timecode or a frame.
- Links to the transcript and subtitles open.
- No key, password or token in any output.
- Temporary frames and the cache are gone.

Tell the user where the files are, the main outcomes in a few lines, and what needs their confirmation: unclear dates, inferred owners, anything you added. State that the transcript has no speaker labels and was not proofread line by line. Do not commit, upload or send anything unless asked.
