"""Shared helpers for product-opportunity scripts. Python 3.9+, standard library only, any OS."""
import csv, hashlib, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_DIR / "templates"
VERSION = "2.0.0"
UA = f"product-opportunity-skill/{VERSION} (+https://github.com/highstat/product-opportunity)"
DEFAULT_TTL_DAYS = 7
_last_request = [0.0]
_robots = {}

# Print UTF-8 on every console (Windows code pages cannot encode stars or ellipses).
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def data_dir():
    """Personal state lives outside the skill so reinstalling or updating the skill keeps it.
    Override with PRODUCT_OPPORTUNITY_DATA."""
    d = Path(os.environ.get("PRODUCT_OPPORTUNITY_DATA") or (Path.home() / ".product-opportunity")).expanduser()
    d.mkdir(parents=True, exist_ok=True)
    for t in ("founder-profile.md", "deadlines.csv"):
        if not (d / t).exists() and (TEMPLATES / t).exists():
            (d / t).write_text((TEMPLATES / t).read_text(encoding="utf-8"), encoding="utf-8")
    return d


def cache_dir():
    c = data_dir() / "cache"
    c.mkdir(parents=True, exist_ok=True)
    return c


def robots_allowed(url):
    """Honor robots.txt for HTML pages. Documented public APIs are called with robots=False."""
    parts = urllib.parse.urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                rp.parse(r.read().decode("utf-8", errors="replace").splitlines())
        except (urllib.error.URLError, OSError):
            rp.parse([])  # no robots.txt reachable: allowed
        _robots[base] = rp
    return _robots[base].can_fetch(UA, url)


def fetch(url, ttl_days=None, headers=None, delay=1.0, robots=True):
    """GET with an on-disk cache, a polite delay, an identifying User-Agent, and robots.txt checks.
    Set PRODUCT_OPPORTUNITY_FRESH=1 to bypass the cache."""
    if ttl_days is None:
        ttl_days = 0 if os.environ.get("PRODUCT_OPPORTUNITY_FRESH") else DEFAULT_TTL_DAYS
    key = cache_dir() / (hashlib.sha1(url.encode()).hexdigest() + ".cache")
    if ttl_days and key.exists() and time.time() - key.stat().st_mtime < ttl_days * 86400:
        return key.read_text(encoding="utf-8", errors="replace")
    if robots and not robots_allowed(url):
        die(f"robots.txt disallows {url}; use web search or open the page manually instead.")
    wait = delay - (time.time() - _last_request[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        # Some APIs (WordPress.org) answer 404 with a JSON body that carries the real status.
        body = e.read().decode("utf-8", errors="replace")
        if not body.lstrip().startswith("{"):
            raise
    finally:
        _last_request[0] = time.time()
    if ttl_days:
        key.write_text(body, encoding="utf-8")
    return body


def fetch_json(url, **kw):
    kw.setdefault("robots", False)  # JSON endpoints used here are documented public APIs
    return json.loads(fetch(url, **kw))


def q(s):
    return urllib.parse.quote(s)


def strip_tags(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "|", s)
    s = html.unescape(re.sub(r"\s+", " ", s))
    return re.sub(r"\s*\|[\s|]*", "|", s)


def parse_count(s):
    """'1.1K' -> 1100, '200,000' -> 200000, '10,000+' -> 10000."""
    if s is None:
        return None
    s = str(s).strip().replace(",", "").rstrip("+")
    m = re.match(r"^([\d.]+)\s*([KkMm]?)$", s)
    if not m:
        return None
    return int(float(m.group(1)) * {"": 1, "k": 1_000, "m": 1_000_000}[m.group(2).lower()])


def parse_date(s):
    if not s:
        return None
    s = str(s).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%d %I:%M%p GMT", "%Y-%m-%d",
                "%B %d, %Y", "%b %d, %Y", "%a, %d %b %Y %H:%M:%S %z"):
        try:
            d = datetime.strptime(s, fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def days_since(s, now=None):
    d = parse_date(s)
    return None if d is None else ((now or datetime.now(timezone.utc)) - d).days


def short(s, n=48):
    s = (s or "").replace("\n", " ").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _cell(r, c):
    v = r.get(c)
    return "" if v is None else str(v)


def print_table(rows, cols):
    """Compact fixed-width table: cheap to read in an agent's context."""
    if not rows:
        print("(no results)")
        return
    widths = {c: min(max([len(c)] + [len(_cell(r, c)) for r in rows]), 60) for c in cols}
    print("  ".join(c.ljust(widths[c]) for c in cols))
    for r in rows:
        print("  ".join(short(_cell(r, c), widths[c]).ljust(widths[c]) for c in cols))


def emit(rows, cols, as_json=False):
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        print_table(rows, cols)


@contextmanager
def locked(path, timeout=30.0, stale_after=120.0):
    """Cross-platform exclusive lock (a lock file created atomically) so parallel agents can
    write the same CSV safely on macOS, Linux, and Windows."""
    lock = Path(str(path) + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    start = time.time()
    while True:
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except (FileExistsError, PermissionError) as e:
            # On Windows, creating a lock file that another process is still deleting
            # raises PermissionError instead of FileExistsError: treat it as "busy".
            if isinstance(e, PermissionError) and os.name != "nt":
                raise
            try:
                if time.time() - lock.stat().st_mtime > stale_after:
                    lock.unlink()
                    continue
            except FileNotFoundError:
                continue
            except PermissionError:
                pass
            if time.time() - start > timeout:
                die(f"could not lock {path}; delete {lock} if no other agent is running")
            time.sleep(0.05)
    try:
        yield
    finally:
        try:
            lock.unlink()
        except FileNotFoundError:
            pass


def read_csv(path):
    path = Path(path)
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    tmp = Path(str(path) + ".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(str(tmp), str(path))


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)
