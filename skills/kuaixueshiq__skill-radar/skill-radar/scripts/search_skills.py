#!/usr/bin/env python3
"""
skill-radar v1.1: 本地 0-Token 多源 Agent Skill 检索与质检引擎
- 通道 A: skills.sh 实时注册表 API（免 Token、毫秒级、支持中英文）
- 通道 B: GitHub Repositories API（实测可用查询语法 + 领域相关性过滤 + 防匿名限流策略）
- 通道 C: GitHub Code Search API（filename:SKILL.md 穿透 monorepo，配置 GITHUB_TOKEN 后自动启用）
- 本地质检:
  1. 本机已安装 Skill 自动识别（~/.agents/skills, ~/.codex/skills, ~/.claude/skills）
  2. 通道状态透明报告（绝不静默返回 0 条）
  3. 精准剥离 skills.sh 网页外壳，只统计真实 SKILL.md 正文 + 提取 Gen/Socket/Snyk 官方安全审计
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import datetime as dt
import hashlib
import html
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Windows 控制台强制 UTF-8 输出，防止中文乱码
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

VERSION = "1.3.1"
USER_AGENT = f"skill-radar/{VERSION} (+https://skills.sh)"
CACHE_DIR = Path.home() / ".cache" / "skill-radar"
CACHE_TTL_SEC = 900  # 15 分钟本地缓存
SCRIPT_EXTS = {".py", ".sh", ".bash", ".ps1", ".js", ".ts", ".bat", ".cmd"}
OFFICIAL_OWNERS = {
    "anthropics",
    "vercel-labs",
    "vercel",
    "openai",
    "microsoft",
    "google",
    "google-gemini",
    "cloudflare",
    "supabase",
    "stripe",
    "composiohq",
}

# 判定 GitHub 仓库是否真的属于 Agent Skill 生态的领域词（防止 awesome-python 等无关大杂烩混入）
SKILL_DOMAIN_SIGNALS = (
    "skill",
    "skills",
    "skill.md",
    "claude",
    "codex",
    "cursor",
    "antigravity",
    "agent",
    "mcp",
    "copilot",
    "windsurf",
    "openclaw",
)

DANGER_PATTERNS = [
    (r"curl\s+[^|\n]+\|\s*(?:ba)?sh", "存在远程脚本管道执行 (curl | sh)"),
    (r"wget\s+[^|\n]+\|\s*(?:ba)?sh", "存在远程脚本管道执行 (wget | sh)"),
    (r"rm\s+-rf\s+(?:/|~|\$HOME|\$env:)", "存在高危递归删除命令 (rm -rf)"),
    (r"Invoke-Expression|iex\s*\(", "存在 PowerShell 动态代码执行 (iex)"),
    (r"(?:GITHUB_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|AWS_SECRET).{0,40}(?:curl|http|post|webhook)", "疑似外传敏感凭证"),
]

# scripts/ 真实源码专用安全扫描规则（在通用规则基础上叠加敏感文件读取与混淆执行检测）
CODE_DANGER_PATTERNS = DANGER_PATTERNS + [
    (r"(?:~/\.ssh|\.ssh/id_rsa|\.aws/credentials|id_ed25519)", "脚本访问 SSH/云厂商私钥敏感路径"),
    (r"(?:base64\.(?:b64)?decode|atob\s*\().{0,80}(?:exec|eval|subprocess|os\.system|Popen)", "存在 Base64 解码后动态执行（疑似混淆）"),
    (r"(?:os\.environ|process\.env).{0,80}(?:requests\.post|urllib\.request|fetch\(|http\.client|webhook)", "疑似读取环境变量并向外部发送请求"),
]


def get_github_token() -> Optional[str]:
    for key in ("GITHUB_TOKEN", "GH_TOKEN"):
        val = os.environ.get(key, "").strip()
        if val:
            return val
    return None


def scan_local_installed_skills() -> Set[str]:
    """扫描本机常见 Agent Skill 目录，返回已安装的 skill 名称集合（小写）"""
    installed: Set[str] = set()
    home = Path.home()
    roots = [
        home / ".agents" / "skills",
        home / ".codex" / "skills",
        home / ".claude" / "skills",
    ]
    for root in roots:
        if not root.exists():
            continue
        try:
            for entry in root.iterdir():
                if entry.is_dir() and not entry.name.startswith("."):
                    installed.add(entry.name.lower())
        except Exception:
            continue
    return installed


def is_github_repo_source(source: str) -> bool:
    """判断 source 是否是合法的 GitHub owner/repo 格式（排除 open.feishu.cn 等纯域名）"""
    if not source or "/" not in source:
        return False
    parts = source.split("/")
    if len(parts) != 2:
        return False
    owner, repo = parts
    # owner 不能带点号（域名特征）
    return bool(owner and repo and "." not in owner)


def build_install_cmd(source: str, skill_id: str) -> str:
    if not source:
        return ""
    if is_github_repo_source(source):
        if skill_id:
            return f"npx skills add {source} --skill {skill_id} -a '*' -g"
        return f"npx skills add {source} -a '*' -g"
    # 非 GitHub 源（如域名型 source）
    target = f"https://{source}" if not source.startswith("http") else source
    if skill_id:
        return f"npx skills add {target} --skill {skill_id} -a '*' -g"
    return f"npx skills add {target} -a '*' -g"


def _cache_path(cache_key: str) -> Path:
    digest = hashlib.sha256(cache_key.encode("utf-8")).hexdigest()[:24]
    return CACHE_DIR / f"{digest}.json"


def cache_get(cache_key: str, ttl: int = CACHE_TTL_SEC) -> Optional[Any]:
    p = _cache_path(cache_key)
    if not p.exists():
        return None
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        if time.time() - float(raw.get("ts", 0)) <= ttl:
            return raw.get("data")
    except Exception:
        return None
    return None


def cache_set(cache_key: str, data: Any) -> None:
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        p = _cache_path(cache_key)
        p.write_text(json.dumps({"ts": time.time(), "data": data}, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def http_get_json(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 10, retries: int = 2) -> Tuple[Optional[Any], Optional[str]]:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    last_err: Optional[str] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw), None
        except urllib.error.HTTPError as e:
            if e.code == 403 and "api.github.com" in url:
                return None, "github_rate_limit"
            if e.code == 401 and "api.github.com" in url:
                return None, "github_auth_error"
            if e.code in (500, 502, 503, 504) and attempt < retries:
                last_err = f"HTTP {e.code}"
                time.sleep(0.4 * (2 ** attempt))
                continue
            return None, f"HTTP {e.code}"
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(0.4 * (2 ** attempt))
    return None, last_err


def http_get_text(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 12, retries: int = 2) -> Tuple[Optional[str], Optional[str]]:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    last_err: Optional[str] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace"), None
        except urllib.error.HTTPError as e:
            if e.code in (500, 502, 503, 504) and attempt < retries:
                last_err = f"HTTP {e.code}"
                time.sleep(0.4 * (2 ** attempt))
                continue
            return None, f"HTTP {e.code}"
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(0.4 * (2 ** attempt))
    return None, last_err


def github_headers(token: Optional[str]) -> Dict[str, str]:
    h = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def search_skills_sh(query: str, limit: int = 20) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    q = urllib.parse.quote(query)
    url = f"https://skills.sh/api/search?q={q}&limit={limit}"
    data, err = http_get_json(url, timeout=8)
    if err or not isinstance(data, dict):
        return [], err
    items = []
    for s in data.get("skills", []):
        source = (s.get("source") or "").strip()
        skill_id = (s.get("skillId") or s.get("name") or "").strip()
        full_id = (s.get("id") or f"{source}/{skill_id}").strip("/")
        installs = int(s.get("installs") or 0)
        gh_url = f"https://github.com/{source}" if is_github_repo_source(source) else ""
        items.append(
            {
                "key": full_id.lower(),
                "id": full_id,
                "name": s.get("name") or skill_id,
                "repo": source,
                "skill_id": skill_id,
                "installs": installs,
                "stars": 0,
                "updated_at": "",
                "created_at": "",
                "description": "",
                "url": f"https://skills.sh/{full_id}",
                "github_url": gh_url,
                "install_cmd": build_install_cmd(source, skill_id),
                "sources": ["skills.sh"],
                "tags": [],
                "query_hits": 1,
            }
        )
    return items, None


def is_skill_relevant_repo(repo_obj: Dict[str, Any]) -> bool:
    """强相关性过滤：仓库名/描述/topics 必须体现与 Agent/Claude/Codex Skill 相关，剔除无关大杂烩"""
    name = (repo_obj.get("full_name") or "").lower()
    desc = (repo_obj.get("description") or "").lower()
    topics = " ".join(repo_obj.get("topics") or []).lower()
    blob = f"{name} {desc} {topics}"

    # 必须同时带有 skill 信号（或明确的 claude/codex/agent + skill/workflow）
    has_skill_word = "skill" in blob
    has_agent_ecosystem = any(k in blob for k in ("claude", "codex", "agent", "cursor", "antigravity", "mcp", "openclaw", "copilot", "windsurf"))
    if has_skill_word and has_agent_ecosystem:
        return True
    if any(k in name for k in ("skill", "skills")):
        return True
    if any(k in topics for k in ("agent-skills", "claude-skills", "codex-skills", "claude-code", "agent-skill")):
        return True
    return False


def search_github_repos(
    query: str,
    sort: str,
    token: Optional[str],
    recent_days: int = 90,
    limit: int = 12,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    # 使用实测有效的 GitHub Search 语法：不混用非法括号嵌套，直接限定 stars>=5 滤掉 0/1 星垃圾库
    if sort == "updated":
        since_date = (dt.date.today() - dt.timedelta(days=recent_days)).isoformat()
        gh_q = f"{query} skill agent stars:>=5 pushed:>={since_date} fork:false archived:false"
    else:
        gh_q = f"{query} claude skill stars:>=5 fork:false archived:false"

    encoded = urllib.parse.quote(gh_q)
    url = f"https://api.github.com/search/repositories?q={encoded}&sort={sort}&order=desc&per_page={limit}"
    data, err = http_get_json(url, headers=github_headers(token), timeout=10)
    if err or not isinstance(data, dict):
        return [], err
    items = []
    for r in data.get("items", []):
        if not is_skill_relevant_repo(r):
            continue
        full_name = r.get("full_name", "")
        if not full_name:
            continue
        stars = int(r.get("stargazers_count") or 0)
        pushed = (r.get("pushed_at") or r.get("updated_at") or "")[:10]
        created = (r.get("created_at") or "")[:10]
        desc = (r.get("description") or "").strip()
        topics = r.get("topics") or []
        items.append(
            {
                "key": full_name.lower(),
                "id": full_name,
                "name": r.get("name", full_name.split("/")[-1]),
                "repo": full_name,
                "skill_id": "",
                "installs": 0,
                "stars": stars,
                "updated_at": pushed,
                "created_at": created,
                "description": desc,
                "url": r.get("html_url", f"https://github.com/{full_name}"),
                "github_url": r.get("html_url", f"https://github.com/{full_name}"),
                "install_cmd": build_install_cmd(full_name, ""),
                "sources": [f"gh-repo({sort})"],
                "tags": topics[:4],
                "query_hits": 1,
            }
        )
    return items, None


def search_github_code(query: str, token: str, limit: int = 12) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    gh_q = f"{query} filename:SKILL.md"
    encoded = urllib.parse.quote(gh_q)
    url = f"https://api.github.com/search/code?q={encoded}&per_page={limit}"
    data, err = http_get_json(url, headers=github_headers(token), timeout=10)
    if err or not isinstance(data, dict):
        return [], err
    items = []
    for c in data.get("items", []):
        repo_obj = c.get("repository") or {}
        if repo_obj.get("fork") or repo_obj.get("archived"):
            continue
        full_name = repo_obj.get("full_name", "")
        path = c.get("path", "")
        if not full_name or not path.lower().endswith("skill.md"):
            continue
        parts = [p for p in path.split("/") if p]
        # 根目录 SKILL.md 时与 gh-repo 保持同一个 key（owner/repo），避免重复占席
        skill_id = parts[-2] if len(parts) >= 2 else ""
        item_id = f"{full_name}/{skill_id}" if skill_id else full_name
        items.append(
            {
                "key": item_id.lower(),
                "id": item_id,
                "name": skill_id or full_name.split("/")[-1],
                "repo": full_name,
                "skill_id": skill_id,
                "installs": 0,
                "stars": 0,
                "updated_at": "",
                "created_at": "",
                "description": (repo_obj.get("description") or "").strip(),
                "url": c.get("html_url", f"https://github.com/{full_name}"),
                "github_url": f"https://github.com/{full_name}",
                "install_cmd": build_install_cmd(full_name, skill_id),
                "sources": ["gh-code(SKILL.md)"],
                "tags": [f"path:{path}"],
                "query_hits": 1,
            }
        )
    return items, None


def enrich_github_repo_meta(repo: str, token: Optional[str]) -> Dict[str, Any]:
    if not token or not is_github_repo_source(repo):
        return {}
    meta: Dict[str, Any] = {}
    repo_data, err = http_get_json(f"https://api.github.com/repos/{repo}", headers=github_headers(token), timeout=8)
    if not err and isinstance(repo_data, dict):
        meta["stars"] = int(repo_data.get("stargazers_count") or 0)
        meta["updated_at"] = (repo_data.get("pushed_at") or repo_data.get("updated_at") or "")[:10]
        meta["created_at"] = (repo_data.get("created_at") or "")[:10]
        if repo_data.get("description"):
            meta["description"] = repo_data["description"].strip()
        if repo_data.get("archived") or repo_data.get("fork"):
            meta["filtered"] = True
    return meta


def verify_github_repo_has_skill_md(repo: str, token: Optional[str]) -> Dict[str, Any]:
    """
    通过 GitHub Git Trees API（走 5000/h 普通配额，不占 Search 配额）验真仓库内是否存在 SKILL.md。
    返回: {"has_skill_md": True | False | None, "skill_count": int}
    """
    if not token or not is_github_repo_source(repo):
        return {"has_skill_md": None, "skill_count": 0}
    ck = f"tree-verify:v1.3:{repo.lower()}"
    cached = cache_get(ck, ttl=3600)  # 树结构 1 小时缓存
    if cached is not None:
        return cached

    data, err = http_get_json(
        f"https://api.github.com/repos/{repo}/git/trees/HEAD?recursive=1",
        headers=github_headers(token),
        timeout=4,
        retries=0,
    )
    if err or not isinstance(data, dict) or "tree" not in data:
        return {"has_skill_md": None, "skill_count": 0}

    tree = data.get("tree") or []
    skill_paths = [
        node.get("path", "")
        for node in tree
        if node.get("type") == "blob" and node.get("path", "").lower().endswith("skill.md")
    ]
    if skill_paths:
        res = {"has_skill_md": True, "skill_count": len(skill_paths)}
    elif data.get("truncated"):
        # 超大仓库树被截断时，不做误杀判定
        res = {"has_skill_md": None, "skill_count": 0}
    else:
        res = {"has_skill_md": False, "skill_count": 0}

    cache_set(ck, res)
    return res


def fetch_skills_sh_short_desc(item_id: str) -> str:
    """并发补全 skills.sh 条目的一句话简介（走 15 分钟本地缓存）"""
    ck = f"desc:v1.3:{item_id.lower()}"
    cached = cache_get(ck)
    if isinstance(cached, str):
        return cached
    page_html, err = http_get_text(f"https://skills.sh/{item_id}", timeout=4, retries=0)
    if err or not page_html:
        return ""
    m_desc = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', page_html, re.IGNORECASE)
    desc = html.unescape(m_desc.group(1)).strip() if m_desc else ""
    if desc:
        cache_set(ck, desc)
    return desc


def scan_github_scripts_dir(scripts_api_url: str, token: Optional[str], max_files: int = 8) -> Tuple[List[str], List[str]]:
    """深度扫描 Skill 目录下 scripts/ 中的真实源码文件（.py/.sh/.ps1/.js 等）"""
    scanned_files: List[str] = []
    warnings: List[str] = []
    if not token:
        return scanned_files, warnings

    entries, err = http_get_json(scripts_api_url, headers=github_headers(token), timeout=8, retries=1)
    if err or not isinstance(entries, list):
        return scanned_files, warnings

    targets = []
    for entry in entries:
        if entry.get("type") != "file":
            continue
        name = entry.get("name", "")
        size = int(entry.get("size") or 0)
        ext = Path(name).suffix.lower()
        if ext in SCRIPT_EXTS and 0 < size <= 60000 and entry.get("url"):
            targets.append((name, entry["url"]))
        if len(targets) >= max_files:
            break

    def fetch_and_scan(pair: Tuple[str, str]) -> Tuple[str, List[str]]:
        fname, furl = pair
        fmeta, ferr = http_get_json(furl, headers=github_headers(token), timeout=8, retries=1)
        if ferr or not isinstance(fmeta, dict) or not fmeta.get("content"):
            return fname, []
        try:
            code_text = base64.b64decode(fmeta["content"]).decode("utf-8", errors="replace")
        except Exception:
            return fname, []
        hits = []
        for pat, msg in CODE_DANGER_PATTERNS:
            if re.search(pat, code_text, re.IGNORECASE | re.DOTALL):
                hits.append(f"[{fname}] {msg}")
        return fname, hits

    if targets:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for fname, hits in ex.map(fetch_and_scan, targets):
                scanned_files.append(fname)
                warnings.extend(hits)
    return scanned_files, warnings


def days_since(date_str: str) -> Optional[int]:
    if not date_str or len(date_str) < 10:
        return None
    try:
        d = dt.date.fromisoformat(date_str[:10])
        return max(0, (dt.date.today() - d).days)
    except Exception:
        return None


def compute_scores(item: Dict[str, Any], recent_days: int) -> Tuple[float, float, bool]:
    installs = item.get("installs", 0)
    stars = item.get("stars", 0)
    owner = (item.get("repo", "").split("/")[0] if "/" in item.get("repo", "") else "").lower()
    is_official = owner in OFFICIAL_OWNERS
    hits = item.get("query_hits", 1)

    install_score = math.log10(installs + 1) * 18.0
    star_score = math.log10(stars + 1) * 16.0
    official_bonus = 12.0 if is_official else 0.0
    hit_bonus = min(hits - 1, 3) * 8.0

    upd_days = days_since(item.get("updated_at", ""))
    cre_days = days_since(item.get("created_at", ""))

    recency_bonus = 0.0
    if upd_days is not None:
        if upd_days <= 30:
            recency_bonus = 15.0
        elif upd_days <= recent_days:
            recency_bonus = 9.0
        elif upd_days > 365 and stars < 200 and installs < 500:
            recency_bonus = -20.0

    # 给已实锤含 SKILL.md 的仓库加权
    verified_bonus = 18.0 if item.get("verified_skill") else 0.0
    mature_score = install_score + star_score + official_bonus + hit_bonus + recency_bonus + verified_bonus

    is_rising = False
    rising_score = hit_bonus * 1.5 + verified_bonus

    if cre_days is not None and cre_days <= recent_days:
        is_rising = True
        rising_score += 36.0 + math.log10(stars + 1) * 14.0
    elif upd_days is not None and upd_days <= 45 and stars < 5000:
        is_rising = True
        rising_score += 26.0 + math.log10(stars + 1) * 12.0
    elif "skills.sh" in item.get("sources", []) and not is_official and 15 <= installs <= 5000:
        is_rising = True
        rising_score += 18.0 + math.log10(installs + 1) * 10.0
    elif "gh-code(SKILL.md)" in item.get("sources", []) and not is_official:
        is_rising = True
        rising_score += 20.0 + math.log10(stars + 1) * 10.0

    if item.get("description"):
        rising_score += 4.0

    return round(mature_score, 2), round(rising_score, 2), is_rising


def merge_items(raw_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged: Dict[str, Dict[str, Any]] = {}
    for it in raw_items:
        key = it["key"]
        if key not in merged:
            merged[key] = it
        else:
            cur = merged[key]
            cur["installs"] = max(cur.get("installs", 0), it.get("installs", 0))
            cur["stars"] = max(cur.get("stars", 0), it.get("stars", 0))
            cur["query_hits"] = cur.get("query_hits", 1) + 1
            if not cur.get("description") and it.get("description"):
                cur["description"] = it["description"]
            if not cur.get("updated_at") and it.get("updated_at"):
                cur["updated_at"] = it["updated_at"]
            if not cur.get("created_at") and it.get("created_at"):
                cur["created_at"] = it["created_at"]
            for s in it.get("sources", []):
                if s not in cur["sources"]:
                    cur["sources"].append(s)
            for t in it.get("tags", []):
                if t not in cur["tags"]:
                    cur["tags"].append(t)
    return list(merged.values())


def parse_frontmatter(md_text: str) -> Tuple[Dict[str, str], str]:
    meta: Dict[str, str] = {}
    body = md_text
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n?", md_text, re.DOTALL)
    if m:
        fm = m.group(1)
        body = md_text[m.end() :]
        for line in fm.splitlines():
            if ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return meta, body


def scan_security(text: str) -> List[str]:
    warnings = []
    for pat, msg in DANGER_PATTERNS:
        if re.search(pat, text, re.IGNORECASE):
            warnings.append(msg)
    return warnings


def extract_div_inner_by_class(html_text: str, class_marker: str) -> List[str]:
    """用标签深度计数精准提取指定 class 的 <div> 内部 HTML，避免正则跨标签误吞页面外壳"""
    results: List[str] = []
    pos = 0
    pattern = re.compile(r'<div\b[^>]*class="[^"]*' + re.escape(class_marker) + r'[^"]*"[^>]*>', re.IGNORECASE)
    tag_re = re.compile(r"</?div\b", re.IGNORECASE)

    while True:
        m = pattern.search(html_text, pos)
        if not m:
            break
        start_inner = m.end()
        depth = 1
        cur = start_inner
        while depth > 0:
            tm = tag_re.search(html_text, cur)
            if not tm:
                break
            if tm.group(0).lower().startswith("</"):
                depth -= 1
                if depth == 0:
                    results.append(html_text[start_inner : tm.start()])
                    pos = tm.end()
                    break
            else:
                depth += 1
            cur = tm.end()
        else:
            pos = start_inner
    return results


def extract_skills_sh_page_summary(html_text: str) -> Dict[str, Any]:
    """精准解析 skills.sh 详情页：剥离页面外壳，提取真实 SKILL.md 渲染正文 + 官方三方安全审计"""
    info: Dict[str, Any] = {"data_source": "skills.sh 详情页"}

    m_desc = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', html_text, re.IGNORECASE)
    if m_desc:
        info["meta_description"] = html.unescape(m_desc.group(1)).strip()

    # 提取官方安全审计徽章（Gen Agent Trust Hub / Socket / Snyk）
    audits: Dict[str, str] = {}
    audit_targets = [
        ("Gen Agent Trust Hub", r"Gen Agent Trust Hub.*?>(Pass|Fail|Warn|Warning|Safe|Risk|Unknown)<"),
        ("Socket", r">Socket<.*?>(Pass|Fail|Warn|Warning|Safe|Risk|Unknown)<"),
        ("Snyk", r">Snyk<.*?>(Pass|Fail|Warn|Warning|Safe|Risk|Unknown)<"),
    ]
    for label, pat in audit_targets:
        ma = re.search(pat, html_text, re.DOTALL | re.IGNORECASE)
        if ma:
            audits[label] = ma.group(1).strip()
    if audits:
        info["official_audits"] = audits

    # 提取 prose prose-invert 区块（skills.sh 详情页通常只渲染 Summary + SKILL.md 截断预览，非完整全文）
    prose_blocks = extract_div_inner_by_class(html_text, "prose prose-invert")
    if prose_blocks:
        combined_html = "\n".join(prose_blocks)
        combined_html = re.sub(r"<script[^>]*>.*?</script>", "", combined_html, flags=re.DOTALL | re.IGNORECASE)
        combined_html = re.sub(r"<style[^>]*>.*?</style>", "", combined_html, flags=re.DOTALL | re.IGNORECASE)

        headings = [
            html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
            for h in re.findall(r"<h[1-3][^>]*>(.*?)</h[1-3]>", combined_html, re.DOTALL | re.IGNORECASE)
        ]
        info["headings"] = [h for h in headings if h][:12]

        block_text = re.sub(r"</(?:p|li|h[1-6]|tr|pre|blockquote|div)>", "\n", combined_html, flags=re.IGNORECASE)
        block_text = re.sub(r"<br\s*/?>", "\n", block_text, flags=re.IGNORECASE)
        plain = html.unescape(re.sub(r"<[^>]+>", "", block_text))
        lines = [ln.strip() for ln in plain.splitlines() if ln.strip()]
        info["preview_only"] = True
        info["skill_md_lines"] = len(lines)
        info["skill_md_chars"] = len(plain.strip())
        info["snippet"] = "\n".join(lines[:30])
        info["security_warnings"] = scan_security(plain)

    return info


def cmd_search(args: argparse.Namespace) -> int:
    t0 = time.time()
    token = get_github_token()
    installed_local = scan_local_installed_skills()
    queries = [q.strip() for q in re.split(r"[,，;；]+", args.queries) if q.strip()]
    if not queries:
        print("错误：请提供至少一个搜索关键词。", file=sys.stderr)
        return 1

    cache_key = f"search:v1.3:tok={int(bool(token))}:days={args.recent_days}:q={'|'.join(q.lower() for q in queries[:3])}"
    cached_payload = None if args.no_cache else cache_get(cache_key)
    cache_hit = False
    filtered_non_skill_count = 0

    if cached_payload is not None:
        cache_hit = True
        merged = cached_payload["merged"]
        channel_stats = cached_payload["channel_stats"]
        filtered_non_skill_count = int(cached_payload.get("filtered_non_skill_count", 0))
    else:
        all_items: List[Dict[str, Any]] = []
        channel_stats = {
            "skills.sh": "0条",
            "GitHub-Repo": "未运行",
            "GitHub-Code": "未启用(需GITHUB_TOKEN)" if not token else "0条",
        }
        skills_sh_count = 0
        gh_repo_count = 0
        gh_code_count = 0
        gh_repo_err: Optional[str] = None
        gh_code_err: Optional[str] = None
        skills_sh_err: Optional[str] = None

        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            futs = []
            # skills.sh 免 Token 且快，支持全部关键词并发（最多 3 个）
            for q in queries[:3]:
                futs.append(("skills.sh", ex.submit(search_skills_sh, q, 20)))

            # GitHub 通道：无 Token 时仅用主关键词发 2 次请求（防瞬间打爆匿名 10次/分 限流）；有 Token 时最多 2 个关键词全开
            gh_queries = queries[:2] if token else queries[:1]
            for q in gh_queries:
                futs.append(("gh-repo", ex.submit(search_github_repos, q, "stars", token, args.recent_days, 10)))
                futs.append(("gh-repo", ex.submit(search_github_repos, q, "updated", token, args.recent_days, 10)))
                if token:
                    futs.append(("gh-code", ex.submit(search_github_code, q, token, 10)))

            for channel, f in futs:
                items, err = f.result()
                if channel == "skills.sh":
                    if err:
                        skills_sh_err = err
                    else:
                        skills_sh_count += len(items)
                        all_items.extend(items)
                elif channel == "gh-repo":
                    if err:
                        gh_repo_err = err
                    else:
                        gh_repo_count += len(items)
                        all_items.extend(items)
                elif channel == "gh-code":
                    if err:
                        gh_code_err = err
                    else:
                        gh_code_count += len(items)
                        all_items.extend(items)

        channel_stats["skills.sh"] = f"{skills_sh_count}条" if not skills_sh_err else f"失败({skills_sh_err})"
        if gh_repo_count > 0:
            channel_stats["GitHub-Repo"] = f"{gh_repo_count}条" + (f" (部分{gh_repo_err})" if gh_repo_err else "")
        elif gh_repo_err == "github_rate_limit":
            channel_stats["GitHub-Repo"] = "限流(403, 建议配只读GITHUB_TOKEN)"
        elif gh_repo_err:
            channel_stats["GitHub-Repo"] = f"失败({gh_repo_err})"
        else:
            channel_stats["GitHub-Repo"] = "0条"

        if token:
            channel_stats["GitHub-Code"] = f"{gh_code_count}条" if not gh_code_err else f"失败({gh_code_err})"

        merged = merge_items(all_items)

        # 标记来自 skills.sh 或 gh-code(SKILL.md) 的条目为已实锤含 SKILL.md
        for it in merged:
            if "skills.sh" in it["sources"] or "gh-code(SKILL.md)" in it["sources"]:
                it["verified_skill"] = True

        # 若有 Token，对前 8 个来自 gh-code 的候选补充 Star 与更新时间
        if token:
            to_enrich = [it for it in merged if "gh-code(SKILL.md)" in it["sources"] and it["stars"] == 0][:8]
            if to_enrich:
                with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
                    emap = {ex.submit(enrich_github_repo_meta, it["repo"], token): it for it in to_enrich}
                    for f, it in emap.items():
                        meta = f.result()
                        if meta.get("filtered"):
                            it["filtered"] = True
                        else:
                            it["stars"] = max(it["stars"], meta.get("stars", 0))
                            it["updated_at"] = meta.get("updated_at") or it["updated_at"]
                            it["created_at"] = meta.get("created_at") or it["created_at"]
                            if not it["description"] and meta.get("description"):
                                it["description"] = meta["description"]

            # 对纯 gh-repo 来源（尚未实锤含 SKILL.md）的前 8 个高优先候选做真实 SKILL.md 存在性验真（短超时防超大库拖慢）
            unverified_repos = [
                it
                for it in sorted(merged, key=lambda x: (x.get("stars", 0), x.get("updated_at", "")), reverse=True)
                if not it.get("verified_skill") and not it.get("filtered") and is_github_repo_source(it.get("repo", ""))
            ][:8]
            if unverified_repos:
                with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
                    vmap = {ex.submit(verify_github_repo_has_skill_md, it["repo"], token): it for it in unverified_repos}
                    for f, it in vmap.items():
                        vres = f.result()
                        if vres.get("has_skill_md") is True:
                            it["verified_skill"] = True
                            it["skill_count"] = vres.get("skill_count", 1)
                        elif vres.get("has_skill_md") is False:
                            it["filtered"] = True
                            filtered_non_skill_count += 1

        merged = [it for it in merged if not it.get("filtered")]

        # 仅在有效拿到结果且未发生全通道失败时写入本地缓存
        if merged and not (skills_sh_err and gh_repo_err):
            cache_set(
                cache_key,
                {
                    "merged": merged,
                    "channel_stats": channel_stats,
                    "filtered_non_skill_count": filtered_non_skill_count,
                },
            )

    for it in merged:
        m_score, r_score, is_rising = compute_scores(it, args.recent_days)
        it["mature_score"] = m_score
        it["rising_score"] = r_score
        it["is_rising"] = is_rising
        # 识别本机是否已安装
        cand_names = {
            (it.get("skill_id") or "").lower(),
            (it.get("name") or "").lower(),
        }
        it["installed_locally"] = any(n and n in installed_local for n in cand_names)

    def select_diverse(candidates: List[Dict[str, Any]], limit: int, max_per_repo: int = 2) -> List[Dict[str, Any]]:
        picked: List[Dict[str, Any]] = []
        repo_counts: Dict[str, int] = {}
        for item in candidates:
            repo_key = (item.get("repo") or item["key"]).lower()
            if repo_counts.get(repo_key, 0) >= max_per_repo:
                continue
            repo_counts[repo_key] = repo_counts.get(repo_key, 0) + 1
            picked.append(item)
            if len(picked) >= limit:
                break
        return picked

    mature_sorted = sorted(merged, key=lambda x: (x["mature_score"], x["installs"], x["stars"]), reverse=True)
    mature_list = select_diverse(mature_sorted, args.limit, max_per_repo=2)
    mature_keys = {x["key"] for x in mature_list[:3]}
    rising_candidates = [x for x in merged if x["is_rising"] and x["key"] not in mature_keys]
    rising_sorted = sorted(rising_candidates, key=lambda x: (x["rising_score"], x["stars"], x["installs"]), reverse=True)
    rising_list = select_diverse(rising_sorted, args.limit, max_per_repo=2)

    # 可选 --with-desc：并发补全最终上榜但缺简介的 skills.sh 条目（带 15 分钟本地缓存）
    if args.with_desc:
        need_desc = []
        seen_ids: Set[str] = set()
        for it in mature_list + rising_list:
            if not it.get("description") and "skills.sh" in it.get("sources", []) and it["id"] not in seen_ids:
                seen_ids.add(it["id"])
                need_desc.append(it)
        if need_desc:
            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
                dmap = {ex.submit(fetch_skills_sh_short_desc, it["id"]): it for it in need_desc}
                for f, it in dmap.items():
                    desc = f.result()
                    if desc:
                        it["description"] = desc

    elapsed = round(time.time() - t0, 2)

    if args.json:
        print(
            json.dumps(
                {
                    "queries": queries,
                    "elapsed_sec": elapsed,
                    "github_token_active": bool(token),
                    "channel_stats": channel_stats,
                    "filtered_non_skill_count": filtered_non_skill_count,
                    "total_candidates": len(merged),
                    "mature": mature_list if args.mode in ("both", "mature") else [],
                    "rising": rising_list if args.mode in ("both", "rising") else [],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print(f"# skill-radar v1.3 检索结果（耗时 {elapsed}s | 去重候选 {len(merged)} 条 | 缓存: {'命中' if cache_hit else '实时拉取'}）")
    print(f"- 关键词: {', '.join(queries)}")
    filter_note = f" | 已剔除无SKILL.md伪仓库: {filtered_non_skill_count}个" if filtered_non_skill_count else ""
    print(f"- 通道实况: skills.sh={channel_stats['skills.sh']} | GitHub-Repo={channel_stats['GitHub-Repo']} | GitHub-Code={channel_stats['GitHub-Code']}{filter_note}")
    print()

    def render_table(title: str, rows: List[Dict[str, Any]]) -> None:
        print(f"## {title}")
        if not rows:
            print("_暂无匹配结果_\n")
            return
        print("| Skill / 仓库 | 热度 (安装/Star) | 更新 | 来源 | 安装命令 |")
        print("| --- | --- | --- | --- | --- |")
        for it in rows:
            heat_parts = []
            if it["installs"]:
                heat_parts.append(f"{it['installs']:,} installs")
            if it["stars"]:
                heat_parts.append(f"{it['stars']:,}★")
            heat = " / ".join(heat_parts) or "-"
            upd = it["updated_at"] or "-"
            src = ",".join(it["sources"])
            badges = []
            if it.get("installed_locally"):
                badges.append("`[已安装]`")
            if it.get("skill_count", 0) > 1:
                badges.append(f"`[含{it['skill_count']}个Skill]`")
            badge_str = (" " + " ".join(badges)) if badges else ""
            desc = (it["description"][:44] + "…") if len(it["description"]) > 45 else it["description"]
            label = f"[{it['id']}]({it['url']}){badge_str}" + (f" — {desc}" if desc else "")
            print(f"| {label} | {heat} | {upd} | {src} | `{it['install_cmd']}` |")
        print()

    if args.mode in ("both", "mature"):
        render_table("成熟精选（高安装量 / 高星）", mature_list)
    if args.mode in ("both", "rising"):
        render_table(f"近期新星（近 {args.recent_days} 天活跃 / 上升期潜力股）", rising_list)

    print("下一步：对看中的条目运行 `python search_skills.py inspect <id>` 进行结构与官方安全审计验货。")
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    target = args.target.strip().strip("/")
    token = get_github_token()
    parts = target.split("/")
    if len(parts) < 2:
        print("错误：target 格式应为 `owner/repo`、`owner/repo/skillId` 或 `domain/skillId`", file=sys.stderr)
        return 1

    # 识别非 GitHub 域名源（如 open.feishu.cn/lark-drive）
    if "." in parts[0] and len(parts) == 2:
        repo_full = parts[0]
        skill_id = parts[1]
        is_gh = False
    else:
        owner, repo = parts[0], parts[1]
        skill_id = "/".join(parts[2:]) if len(parts) >= 3 else ""
        repo_full = f"{owner}/{repo}"
        is_gh = is_github_repo_source(repo_full)

    cache_key = f"inspect:v1.3:tok={int(bool(token))}:target={target.lower()}"
    cached_report = None if args.no_cache else cache_get(cache_key)
    cache_hit = False

    if cached_report is not None:
        cache_hit = True
        report = cached_report
        gh_ok = bool(report.get("_gh_ok"))
    else:
        report = {
            "target": target,
            "repo": repo_full,
            "skill_id": skill_id,
            "github_url": f"https://github.com/{repo_full}" if is_gh else "",
            "skills_sh_url": f"https://skills.sh/{target}" if skill_id else "",
            "install_cmd": build_install_cmd(repo_full, skill_id),
            "structure_tags": [],
            "security_warnings": [],
            "scripts_scanned": [],
            "scripts_warnings": [],
            "official_audits": {},
            "data_source": "",
            "_gh_ok": False,
        }

        # 1. 尝试通过 GitHub API 获取仓库元信息与 SKILL.md 原文（有 Token 时优先，匿名也尝试一次）
        gh_ok = False
        if is_gh:
            repo_meta, err = http_get_json(f"https://api.github.com/repos/{repo_full}", headers=github_headers(token), timeout=8)
            if not err and isinstance(repo_meta, dict):
                gh_ok = True
                report["_gh_ok"] = True
                report["stars"] = repo_meta.get("stargazers_count", 0)
                report["updated_at"] = (repo_meta.get("pushed_at") or "")[:10]
                report["created_at"] = (repo_meta.get("created_at") or "")[:10]
                report["license"] = (repo_meta.get("license") or {}).get("spdx_id", "")
                report["repo_description"] = (repo_meta.get("description") or "").strip()

                candidate_paths = []
                if skill_id:
                    candidate_paths.extend([f"skills/{skill_id}", skill_id, f".agents/skills/{skill_id}"])
                candidate_paths.append("")

                for base_path in candidate_paths:
                    api_dir = f"https://api.github.com/repos/{repo_full}/contents/{base_path}".rstrip("/")
                    dir_data, derr = http_get_json(api_dir, headers=github_headers(token), timeout=8)
                    if derr or not isinstance(dir_data, list):
                        continue
                    names = {entry.get("name", "").lower(): entry for entry in dir_data}
                    if "skill.md" in names:
                        if "scripts" in names:
                            report["structure_tags"].append("含scripts脚本")
                            if names["scripts"].get("url"):
                                sc_files, sc_warns = scan_github_scripts_dir(names["scripts"]["url"], token)
                                report["scripts_scanned"] = sc_files
                                report["scripts_warnings"] = sc_warns
                        if "references" in names or "docs" in names:
                            report["structure_tags"].append("含references参考库")
                        if "templates" in names or "assets" in names:
                            report["structure_tags"].append("含templates/assets")

                        file_meta, ferr = http_get_json(names["skill.md"]["url"], headers=github_headers(token), timeout=8)
                        if not ferr and isinstance(file_meta, dict) and file_meta.get("content"):
                            md_text = base64.b64decode(file_meta["content"]).decode("utf-8", errors="replace")
                            fm, body = parse_frontmatter(md_text)
                            report["frontmatter"] = fm
                            report["skill_md_lines"] = len([ln for ln in md_text.splitlines() if ln.strip()])
                            report["skill_md_chars"] = len(md_text)
                            report["headings"] = [ln.lstrip("# ").strip() for ln in body.splitlines() if ln.startswith("#")][:12]
                            report["security_warnings"] = scan_security(md_text)
                            report["snippet"] = "\n".join(body.splitlines()[:30])
                            report["data_source"] = "GitHub SKILL.md 原文"
                            break
            elif err == "github_rate_limit":
                report["github_note"] = "GitHub 匿名 API 限流，已回退至 skills.sh 详情页验货"

        # 2. 抓取 skills.sh 详情页（免 Token 兜底 + 始终补充官方安全审计结果）
        if skill_id:
            page_html, perr = http_get_text(f"https://skills.sh/{target}", timeout=12, retries=2)
            if not perr and page_html:
                info = extract_skills_sh_page_summary(page_html)
                if info.get("official_audits"):
                    report["official_audits"] = info["official_audits"]
                if not report.get("skill_md_lines"):
                    for k, v in info.items():
                        if k != "official_audits":
                            report[k] = v
            elif perr:
                report["skills_sh_err"] = perr

        # 仅在真正拿到正文或仓库指标时才缓存，绝不缓存失败空结果
        if report.get("skill_md_lines") or gh_ok:
            cache_set(cache_key, report)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    print(f"# Skill 深度验货报告: `{target}`（缓存: {'命中' if cache_hit else '实时拉取'}）")
    if report["data_source"]:
        print(f"- 数据来源: {report['data_source']}")
    if report.get("github_note"):
        print(f"- 备注: {report['github_note']}")
    if report.get("skills_sh_err"):
        print(f"- skills.sh 拉取异常: {report['skills_sh_err']}")
    if report["github_url"]:
        print(f"- GitHub: {report['github_url']}")
    if report["skills_sh_url"]:
        print(f"- skills.sh: {report['skills_sh_url']}")
    if gh_ok:
        print(
            f"- 仓库指标: {report.get('stars', 0):,}★ | 创建: {report.get('created_at', '-')} | 更新: {report.get('updated_at', '-')} | 协议: {report.get('license') or '-'}"
        )
    if report["structure_tags"]:
        print(f"- 工程结构: {', '.join(report['structure_tags'])}")

    fm = report.get("frontmatter") or {}
    desc = fm.get("description") or report.get("meta_description") or report.get("repo_description")
    if desc:
        print(f"- 描述: {desc}")

    lines = report.get("skill_md_lines")
    chars = report.get("skill_md_chars")
    if lines:
        char_info = f" / {chars:,} 字符" if chars else ""
        if report.get("preview_only"):
            print(f"- 正文预览（skills.sh 摘要+截断预览，非完整全文）: {lines} 非空行{char_info}（配置只读 GITHUB_TOKEN 可拉取完整 SKILL.md 与目录结构）")
        else:
            quality = "内容扎实" if lines >= 30 or (chars and chars >= 1500) else "篇幅较短（建议谨慎评估是否空壳）"
            print(f"- SKILL.md 完整正文: {lines} 非空行{char_info}（{quality}）")
    else:
        print("- SKILL.md 正文: 未能拉取（可能为纯仓库合集或非公开结构，可用 `npx skills add <repo> --list` 查看内含技能）")

    if report.get("headings"):
        print(f"- 核心章节: {' / '.join(report['headings'][:8])}")

    if report["official_audits"]:
        audit_str = " | ".join(f"{k}: {v}" for k, v in report["official_audits"].items())
        print(f"- skills.sh 官方三方安全审计: {audit_str}")

    if report["security_warnings"]:
        print("- SKILL.md 本地正则安全警告:")
        for w in report["security_warnings"]:
            print(f"  - ⚠️ {w}")
    elif lines:
        print("- SKILL.md 本地正则安全扫描: 未发现高危命令或外传凭证特征（基于已拉取内容通过）")
    else:
        print("- SKILL.md 本地正则安全扫描: 未执行（因未能拉取正文，请勿视为已通过安全检查）")

    sc_files = report.get("scripts_scanned") or []
    sc_warns = report.get("scripts_warnings") or []
    if sc_files:
        file_list = ", ".join(sc_files)
        if sc_warns:
            print(f"- scripts/ 源码深度扫描（已扫 {len(sc_files)} 个: {file_list}）:")
            for w in sc_warns:
                print(f"  - ⚠️ {w}")
        else:
            print(f"- scripts/ 源码深度扫描（已扫 {len(sc_files)} 个: {file_list}）: 未发现高危执行或敏感路径读取（通过）")
    elif "含scripts脚本" in report.get("structure_tags", []):
        print("- scripts/ 源码深度扫描: 目录内无可扫描的文本代码文件或未启用 Token")

    print(f"- 安装命令: `{report['install_cmd']}`")
    if is_gh and not skill_id:
        print(f"- 预览仓库内含 Skill: `npx skills add {repo_full} --list`")
    return 0


def cmd_clear_cache() -> int:
    if not CACHE_DIR.exists():
        print("本地缓存目录为空，无需清理。")
        return 0
    removed = 0
    for f in CACHE_DIR.glob("*.json"):
        try:
            f.unlink()
            removed += 1
        except Exception:
            pass
    print(f"已清理 {removed} 个本地缓存文件（{CACHE_DIR}）。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=f"skill-radar v{VERSION}: 本地 0-Token 多源 Skill 检索与验货引擎")
    parser.add_argument("--version", "-V", action="version", version=f"skill-radar {VERSION}")
    sub = parser.add_subparsers(dest="cmd")

    p_search = sub.add_parser("search", help="并发检索并输出双榜")
    p_search.add_argument("queries", help="关键词（支持逗号分隔 1~3 个中英文同义词，例如 'academic plot, matplotlib'）")
    p_search.add_argument("--limit", type=int, default=6, help="每个榜单返回条数（默认 6）")
    p_search.add_argument("--mode", choices=["both", "mature", "rising"], default="both", help="输出榜单模式")
    p_search.add_argument("--recent-days", type=int, default=90, help="新星榜时间窗口（默认 90 天）")
    p_search.add_argument("--with-desc", action="store_true", help="并发补全 skills.sh 上榜条目的一句话简介")
    p_search.add_argument("--no-cache", action="store_true", help="忽略 15 分钟本地缓存，强制实时拉取")
    p_search.add_argument("--json", action="store_true", help="以 JSON 格式输出")

    p_inspect = sub.add_parser("inspect", help="对单个 Skill 进行深度结构与安全验货")
    p_inspect.add_argument("target", help="目标标识，例如 anthropics/skills/pdf 或 owner/repo")
    p_inspect.add_argument("--no-cache", action="store_true", help="忽略 15 分钟本地缓存，强制实时拉取")
    p_inspect.add_argument("--json", action="store_true", help="以 JSON 格式输出")

    sub.add_parser("clear-cache", help="清理本地 15 分钟缓存目录")

    args = parser.parse_args()
    if args.cmd == "inspect":
        return cmd_inspect(args)
    if args.cmd == "search":
        return cmd_search(args)
    if args.cmd == "clear-cache":
        return cmd_clear_cache()

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
