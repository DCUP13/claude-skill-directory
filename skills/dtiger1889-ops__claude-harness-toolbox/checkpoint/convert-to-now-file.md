# Convert a CHECKPOINT.md to the now-format

Used once per project, when the user or the project's instructions ask for the small format. The
converted CHECKPOINT.md is 8,000 bytes or less, so a session can take it in whole when it starts.
The file index and long thread detail move beside it; nothing is deleted.

Copy this checklist and tick each item as it is done:

- [ ] 1. Copy the file to `<project>/archive/CHECKPOINT-pre-now-<YYYY-MM-DD>.md` (create `archive/`
  if missing). It is the answer key for item 8 and is never edited.
- [ ] 2. If `<project>/FILES.md` or `<project>/THREADS.md` exists and does not start with the
  template's first line below, stop: close in the old format and name the clash.
- [ ] 3. Changelog. No `## Harness changelog` section: nothing to do. Section present and no
  `changelog.jsonl`: run `python <skill-dir>/changelog_jsonl.py convert --checkpoint <CHECKPOINT.md>
  --out <project>/changelog.jsonl`, adding `--archive <project>/archive/harness_changelog.md` when
  that file exists. A REFUSED stops the conversion: close in the old format and name it.
- [ ] 4. Write `FILES.md` from the template; replace the body of `## Files that matter` with
  `Index: FILES.md (read on demand; one line per file: path, then why it matters).`
  A file with no such section gets no FILES.md.
- [ ] 5. Each top-level Open-threads bullet over 200 characters: append it and its
  sub-bullets byte-verbatim to `THREADS.md` under `## <title>`, then replace it with one
  line: what it is, one pointer, its tags. The pointer is the thread's own spec or doc when it
  has one, else `THREADS.md "<title>"`. Bullets at or under 200 characters stay as they are.
- [ ] 6. Non-bullet Open-threads lines over 200 characters move under `## Tag legend` in
  THREADS.md and are replaced by: `Tags and sort order: THREADS.md "Tag legend". Long detail
  for any thread: THREADS.md, under the thread's title.`
- [ ] 7. Insert `<!-- checkpoint-format: now -->` directly under the `Last updated:` line (it must
  sit in the first 5 lines). With a changelog, run `python <skill-dir>/changelog_jsonl.py inline
  --checkpoint <CHECKPOINT.md> --jsonl <project>/changelog.jsonl`, which leaves the newest heading
  line and the pointer.
- [ ] 8. Run `python <skill-dir>/convert_check.py --old <the copy> --project <project>`. Exit 1
  names each lost line: put it back and re-run until exit 0.
- [ ] 9. Continue the normal close. If the finisher exits 2 on bytes, shorten the one-line
  forms (their detail is already in THREADS.md); if every line is at or under 200 characters
  and it is still over, ask the user before going past the cap.

## FILES.md template

```
# <project folder name> -- files that matter
Read on demand, not at session start. One line per file or group: path, then why it matters. The checkpoint verifier checks every path here.

<the old "## Files that matter" lines, byte-verbatim, in their old order>
```

## THREADS.md template

```
# <project folder name> -- open thread detail
Read on demand. One block per open thread whose detail does not fit a 200-character line. A block is deleted when its thread closes; the record of closed work is the changelog.

## Tag legend
<the old non-bullet lines of "## Open threads" over 200 characters, byte-verbatim>

## <thread title, at most 60 characters, unique in this file, no double quotes>
<the old bullet and its sub-bullets, byte-verbatim>
```
