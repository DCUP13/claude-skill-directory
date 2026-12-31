# -*- coding: utf-8 -*-
"""
Generic Perplexity Sonar API batch research template.

Runs official Perplexity Sonar API (`PERPLEXITY_API_KEY`) over a list of entities
in batches of N per request with `## Type N:` headers, parses responses back,
and writes one `.md` file per entity (idempotent).

USAGE:
    # 1. Put entities into queue.json in work_dir:
    #    [{"id": "ent-1", "name": "Example Corp", "context": "fintech"}, ...]
    #
    # 2. Customize build_prompt() and MARKER_TYPE.
    #
    # 3. Run:
    #    PERPLEXITY_API_KEY=... python batch_research_template.py /path/to/work_dir
    #
    # 4. Aggregate results:
    #    python ~/.gemini/config/skills/perplexity/scripts/sync_results.py /path/to/work_dir
"""

import concurrent.futures
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

WORK_DIR = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
QUEUE_FILE = os.path.join(WORK_DIR, "queue.json")
OUT_DIR = WORK_DIR

BATCH = int(os.getenv("BATCH", "5"))
WORKERS = int(os.getenv("WORKERS", "2"))
TIMEOUT = int(os.getenv("TIMEOUT", "180"))
MODEL_PRIMARY = os.getenv("MODEL_PRIMARY", "sonar-pro")
MODEL_FALLBACK = os.getenv("MODEL_FALLBACK", "sonar").strip()
SLEEP = float(os.getenv("SLEEP", "0.5"))

MARKER_TYPE = "Company"  # alternatives: Company | Person | Topic | Site
API_URL = "https://api.perplexity.ai/chat/completions"


def build_prompt(batch):
    """Build batch prompt. Adapt to your use case."""
    items = []
    for idx, p in enumerate(batch, start=1):
        line = f"{idx}. **{p['name']}**"
        if p.get("context"):
            line += f' — {p["context"]}'
        items.append(line)

    items_str = "\n".join(items)
    return f"""Prepare concise briefs (150-200 words each) for these {len(batch)} entities:

{items_str}

For **each** entity use this exact structure:

## {MARKER_TYPE} {{N}}: {{Name}} [{{ID}}]

**Overview:** key facts.
**Recent developments:** notable updates.
**Signals:** actionable takeaways.

Include citation links [1][2]. **Do not skip any item from the list.**"""


_split_pat = re.compile(rf"\n(?=## ?(?:{MARKER_TYPE}|Компания|Company|Person|Topic|Site)\s*\d)")
_match_pat = re.compile(rf"## ?(?:{MARKER_TYPE}|Компания|Company|Person|Topic|Site)\s*(\d+)[:.\s-]+(.+?)(?=\n)")


def parse_response(text, batch):
    """Split response into per-entity chunks by ## Type N: marker."""
    chunks = _split_pat.split(text)
    results = {}
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        m = _match_pat.match(chunk)
        if not m:
            continue
        n = int(m.group(1))
        if 1 <= n <= len(batch):
            results[batch[n - 1]["id"]] = chunk
    return results


def try_query(prompt, model):
    """Call official Perplexity Sonar API once. Return (text, err)."""
    api_key = os.getenv("PERPLEXITY_API_KEY", "").strip()
    if not api_key:
        return None, "PERPLEXITY_API_KEY not set"
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        choices = data.get("choices") or []
        text = (choices[0].get("message") or {}).get("content", "").strip() if choices else ""
        if len(text) < 200:
            return None, f"too_short: {text[:200]}"
        citations = data.get("citations") or []
        if citations:
            refs = "\n".join(f"[{i}] {u}" for i, u in enumerate(citations, 1))
            text = f"{text}\n\nSources:\n{refs}"
        return text, None
    except urllib.error.HTTPError as e:
        return None, f"http_{e.code}: {e.reason}"
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def research_batch(batch):
    """Process one batch. Returns (batch, dict_id_to_md, err)."""
    prompt = build_prompt(batch)
    text, err = try_query(prompt, MODEL_PRIMARY)

    if text is None and MODEL_FALLBACK:
        time.sleep(2)
        text, err = try_query(prompt, MODEL_FALLBACK)

    if text is None:
        return batch, None, err

    per_entity = parse_response(text, batch)
    for eid, chunk in per_entity.items():
        path = os.path.join(OUT_DIR, f"{eid}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(chunk)
    return batch, per_entity, None


def load_queue():
    """Load queue.json and filter already-done entities."""
    if not os.path.exists(QUEUE_FILE):
        sys.exit(
            f"ERROR: {QUEUE_FILE} not found. "
            'Create it as [{"id": "...", "name": "...", "context": "..."}, ...]'
        )
    with open(QUEUE_FILE, encoding="utf-8") as f:
        queue = json.load(f)

    remaining = []
    done = 0
    for p in queue:
        if "id" not in p or "name" not in p:
            print(f"WARN: skipping item without id/name: {p}")
            continue
        md_path = os.path.join(OUT_DIR, f"{p['id']}.md")
        if os.path.exists(md_path):
            try:
                content = open(md_path, encoding="utf-8").read()
                if len(content) > 300 and "ERROR" not in content[:50] and "TIMEOUT" not in content[:50]:
                    done += 1
                    continue
            except Exception:
                pass
        remaining.append(p)
    return queue, remaining, done


def main():
    queue, remaining, done = load_queue()

    print(f"Work dir: {WORK_DIR}")
    print(f"Total queue: {len(queue)} | Done: {done} | Remaining: {len(remaining)}")
    print(
        f"Config: BATCH={BATCH} WORKERS={WORKERS} TIMEOUT={TIMEOUT}s "
        f"MODEL={MODEL_PRIMARY}{' -> ' + MODEL_FALLBACK if MODEL_FALLBACK else ''} SLEEP={SLEEP}s"
    )

    if not remaining:
        print("Nothing to do.")
        return

    batches = [remaining[i : i + BATCH] for i in range(0, len(remaining), BATCH)]
    t0 = time.time()
    saved = 0
    failed_batches = 0

    if WORKERS == 1:
        for i, batch in enumerate(batches, start=1):
            _, per_entity, err = research_batch(batch)
            elapsed = time.time() - t0
            names = ", ".join(p["name"][:20] for p in batch)
            if per_entity:
                saved += len(per_entity)
                eta = elapsed / i * (len(batches) - i)
                print(f"[{i}/{len(batches)}] OK {len(per_entity)}/{len(batch)} (saved={saved}, eta={eta:.0f}s) | {names[:90]}")
            else:
                failed_batches += 1
                print(f"[{i}/{len(batches)}] FAIL ({(err or '?')[:60]}) | {names[:90]}")
            if SLEEP > 0:
                time.sleep(SLEEP)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futures = {ex.submit(research_batch, b): b for b in batches}
            for i, fut in enumerate(concurrent.futures.as_completed(futures), start=1):
                batch = futures[fut]
                try:
                    _, per_entity, err = fut.result()
                except Exception as e:
                    err = str(e)
                    per_entity = None
                elapsed = time.time() - t0
                names = ", ".join(p["name"][:20] for p in batch)
                if per_entity:
                    saved += len(per_entity)
                    eta = elapsed / i * (len(batches) - i)
                    print(f"[{i}/{len(batches)}] OK {len(per_entity)}/{len(batch)} (saved={saved}, eta={eta:.0f}s) | {names[:90]}")
                else:
                    failed_batches += 1
                    print(f"[{i}/{len(batches)}] FAIL ({(err or '?')[:60]}) | {names[:90]}")

    elapsed = time.time() - t0
    print(f"\nDone in {elapsed:.0f}s ({elapsed / 60:.1f} min). Saved: {saved}/{len(remaining)}. Failed batches: {failed_batches}/{len(batches)}.")


if __name__ == "__main__":
    main()
