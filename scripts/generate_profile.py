import base64
import datetime as dt
import html
import json
import os
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "monsmain")
TOKEN = os.environ.get("GH_TOKEN", "")
OUT_DIR = Path(os.environ.get("OUTPUT_DIR", "metrics-out")) / "assets"

FEATURED_REPOS = [
    "monsmain-cloud",
    "endpoint-scanner",
    "User-Agents-Checker",
    "Refresher-Site",
]

EXTRA_SITES = [
    "https://monsmain.github.io",
    "https://monsmain.github.io/donate/",
]

TECH_PILLS = ["Go", "Python", "JavaScript", "Cloudflare", "Linux", "Security"]

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
FONT_BADGE = "Verdana, Geneva, DejaVu Sans, sans-serif"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "panel": "#161b22",
        "panel2": "#1c2128",
        "border": "#30363d",
        "grid": "#21262d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "accent": "#2dd4bf",
        "accent2": "#0d9488",
        "accent_soft": "#0b2b29",
        "accent_border": "#115e59",
        "bar_bg": "#21262d",
        "glow": "#14b8a6",
        "glow_opacity": "0.16",
    },
    "light": {
        "bg": "#ffffff",
        "panel": "#f6f8fa",
        "panel2": "#eff2f5",
        "border": "#d0d7de",
        "grid": "#eaeef2",
        "text": "#1f2328",
        "muted": "#57606a",
        "subtle": "#6e7781",
        "accent": "#0f766e",
        "accent2": "#14b8a6",
        "accent_soft": "#f0fdfa",
        "accent_border": "#99f6e4",
        "bar_bg": "#eaeef2",
        "glow": "#14b8a6",
        "glow_opacity": "0.10",
    },
}

LANG_COLORS = {
    "Go": "#00ADD8",
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Shell": "#89e051",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Kotlin": "#A97BFF",
    "C": "#555555",
    "C++": "#f34b7d",
    "Rust": "#dea584",
}

FOCUS_RULES = [
    ("Security & Network", ["security", "ethical", "scanner", "port", "endpoint", "proxy", "tor", "audit", "recon", "pentest", "network"]),
    ("Cloud & Web", ["cloud", "cloudflare", "worker", "r2", "web", "site", "html", "css", "portfolio", "github.io", "uploader"]),
    ("Automation & Bots", ["bot", "telegram", "automation", "refresh", "ping", "checker", "http", "script"]),
    ("Android & Mobile", ["android", "kotlin", "apk", "mobile", "flutter"]),
    ("Go & CLI Tools", ["go", "golang", "cli", "terminal", "linux", "bash"]),
]

ICON_REPO = "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8Z"
ICON_STAR = "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"
ICON_FORK = "M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"
ICON_COMMIT = "M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z"
ICON_GLOBE = "M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM5.78 8.75a9.64 9.64 0 0 0 1.363 4.177c.255.426.542.832.857 1.215.245-.296.551-.705.857-1.215A9.64 9.64 0 0 0 10.22 8.75Zm4.44-1.5a9.64 9.64 0 0 0-1.363-4.177c-.307-.51-.612-.919-.857-1.215a9.927 9.927 0 0 0-.857 1.215A9.64 9.64 0 0 0 5.78 7.25Zm-5.944 1.5H1.543a6.507 6.507 0 0 0 4.666 5.5c-.123-.181-.24-.365-.352-.552-.715-1.192-1.437-2.874-1.581-4.948Zm-2.733-1.5h2.733c.144-2.074.866-3.756 1.58-4.948.12-.197.237-.381.353-.552a6.507 6.507 0 0 0-4.666 5.5Zm10.181 1.5c-.144 2.074-.866 3.756-1.58 4.948-.12.197-.237.381-.353.552a6.507 6.507 0 0 0 4.666-5.5Zm2.733-1.5a6.507 6.507 0 0 0-4.666-5.5c.123.181.24.365.353.552.714 1.192 1.436 2.874 1.58 4.948Z"
ICON_LAYERS = "M8.12 1.18a.75.75 0 0 0-.24 0L1.12 4.35a.75.75 0 0 0 0 1.3l6.76 3.17a.75.75 0 0 0 .24 0l6.76-3.17a.75.75 0 0 0 0-1.3ZM1.55 8.5l-.43.2a.75.75 0 0 0 0 1.3l6.76 3.17a.75.75 0 0 0 .24 0l6.76-3.17a.75.75 0 0 0 0-1.3l-.43-.2-6.1 2.86a1.5 1.5 0 0 1-.7 0Zm0 3.2-.43.2a.75.75 0 0 0 0 1.3l6.76 3.17a.75.75 0 0 0 .24 0l6.76-3.17a.75.75 0 0 0 0-1.3l-.43-.2-6.1 2.86a1.5 1.5 0 0 1-.7 0Z"
ICON_ACTIVITY = "M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"
ICON_USERS = "M2 5.5a3.5 3.5 0 1 1 5.898 2.549 5.508 5.508 0 0 1 3.034 4.084.75.75 0 1 1-1.482.235 4 4 0 0 0-7.9 0 .75.75 0 0 1-1.482-.236A5.507 5.507 0 0 1 3.102 8.05 3.493 3.493 0 0 1 2 5.5ZM11 4a3.001 3.001 0 0 1 2.22 5.018 5.01 5.01 0 0 1 2.56 3.012.749.749 0 0 1-.885.954.752.752 0 0 1-.549-.514 3.507 3.507 0 0 0-2.522-2.372.75.75 0 0 1-.574-.73v-.352a.75.75 0 0 1 .416-.672A1.5 1.5 0 0 0 11 5.5.75.75 0 0 1 11 4Zm-5.5-.5a2 2 0 1 0-.001 3.999A2 2 0 0 0 5.5 3.5Z"
ICON_HEART = "M7.655 14.916v-.001h-.002l-.006-.003-.018-.01a22.066 22.066 0 0 1-3.744-2.582c-1.087-.96-2.066-2.123-2.567-3.449-.5-1.326-.438-2.828.567-4.014C2.9 3.662 4.355 3.25 5.656 3.586c.887.229 1.662.742 2.344 1.385.682-.643 1.457-1.156 2.344-1.385 1.3-.336 2.756.076 3.771 1.271 1.005 1.186 1.067 2.688.567 4.014-.5 1.326-1.48 2.489-2.567 3.449a22.066 22.066 0 0 1-3.744 2.582l-.018.01-.006.003h-.002a.739.739 0 0 1-.69 0Z"
ICON_TELEGRAM = "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"
ICON_X = "M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"
ICON_YOUTUBE = "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def fmt_num(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def svg_icon(path_d: str, x: float, y: float, size: float, color: str, vb: int = 16) -> str:
    scale = size / vb
    return f'<g transform="translate({x:.2f},{y:.2f}) scale({scale:.4f})"><path d="{path_d}" fill="{color}"/></g>'


def wrap_text(text: str, max_chars: int = 49, max_lines: int = 2) -> list[str]:
    words = (text or "").split()
    if not words:
        return ["Open-source project on GitHub."]
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines and current:
        lines.append(current)
    elif len(lines) == max_lines and current and lines[-1] != current:
        last = lines[-1]
        lines[-1] = (last[: max_chars - 1].rstrip() + "…") if len(last) >= max_chars else (last + "…")
    return lines[:max_lines]


def graphql_fetch(username: str, token: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        name
        login
        bio
        avatarUrl(size: 200)
        followers { totalCount }
        repositories(
          first: 100
          ownerAffiliations: OWNER
          isFork: false
          orderBy: { field: STARGAZERS, direction: DESC }
        ) {
          nodes {
            name
            description
            url
            homepageUrl
            stargazerCount
            forkCount
            pushedAt
            isPrivate
            isArchived
            primaryLanguage { name color }
            defaultBranchRef {
              target {
                ... on Commit {
                  history {
                    totalCount
                  }
                }
              }
            }
            repositoryTopics(first: 6) {
              nodes { topic { name } }
            }
            languages(first: 8, orderBy: { field: SIZE, direction: DESC }) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{username}-profile-metrics",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"GitHub API HTTP {exc.code}: {body}") from exc
    if "errors" in data and not data.get("data", {}).get("user"):
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def fetch_avatar_data_uri(url: str) -> str:
    if not url:
        return ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{USERNAME}-profile-metrics"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            ctype = resp.headers.get("Content-Type", "image/png").split(";")[0].strip()
            if not ctype.startswith("image/"):
                return ""
            raw = resp.read()
            return f"data:{ctype};base64,{base64.b64encode(raw).decode('ascii')}"
    except Exception:
        return ""


def probe_url(url: str) -> bool:
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(
                url,
                method=method,
                headers={"User-Agent": f"{USERNAME}-profile-metrics"},
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                if 200 <= resp.status < 400:
                    return True
        except urllib.error.HTTPError as exc:
            if exc.code == 405 and method == "HEAD":
                continue
            if 200 <= exc.code < 400:
                return True
            return False
        except Exception:
            if method == "HEAD":
                continue
            return False
    return False


def collect_sites(repos: list[dict]) -> tuple[int, int]:
    seen = set()
    urls = []
    for raw in EXTRA_SITES + [r.get("homepageUrl") or "" for r in repos]:
        u = raw.strip()
        if not u or not u.startswith(("http://", "https://")):
            continue
        low = u.lower()
        if "t.me/" in low or "telegram.me/" in low or "github.com/" in low:
            continue
        key = low.rstrip("/")
        if key not in seen:
            seen.add(key)
            urls.append(u)
    if not urls:
        return 0, 0
    up = sum(1 for u in urls[:12] if probe_url(u))
    return up, len(urls[:12])


def repo_commits(repo: dict) -> int:
    ref = repo.get("defaultBranchRef") or {}
    target = ref.get("target") or {}
    history = target.get("history") or {}
    return int(history.get("totalCount") or 0)


def compute_streaks(days: list[dict]) -> tuple[int, int, int, int]:
    if not days:
        return 0, 0, 0, 0
    best = run = active = peak = 0
    for d in days:
        c = d["contributionCount"]
        if c > peak:
            peak = c
        if c > 0:
            active += 1
            run += 1
            best = max(best, run)
        else:
            run = 0
    idx = len(days) - 1
    if days[idx]["contributionCount"] == 0:
        idx -= 1
    current = 0
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1
    return current, best, active, peak


def aggregate_languages(repos: list[dict], username: str) -> list[tuple[str, int, str]]:
    sizes: Counter = Counter()
    colors: dict[str, str] = {}
    for repo in repos:
        if repo["name"].lower() == username.lower() or repo.get("isArchived"):
            continue
        for edge in (repo.get("languages") or {}).get("edges") or []:
            node = edge.get("node") or {}
            name = node.get("name")
            if not name:
                continue
            sizes[name] += edge.get("size", 0)
            colors[name] = node.get("color") or LANG_COLORS.get(name, "#0f766e")
    if not sizes:
        return [("No data", 1, "#6e7681")]
    top = sizes.most_common(5)
    other = sum(sizes.values()) - sum(v for _, v in top)
    result = [(name, val, colors[name]) for name, val in top]
    if other > 0 and len(sizes) > 5:
        result.append(("Other", other, "#6e7681"))
    return result


def aggregate_focus(repos: list[dict], username: str) -> list[tuple[str, int]]:
    counts: Counter = Counter()
    for repo in repos:
        if repo["name"].lower() == username.lower():
            continue
        topics = " ".join(
            n["topic"]["name"] for n in ((repo.get("repositoryTopics") or {}).get("nodes") or [])
        )
        lang = (repo.get("primaryLanguage") or {}).get("name") or ""
        blob = f"{repo['name']} {repo.get('description') or ''} {topics} {lang}".lower()
        matched = "Other"
        for category, keywords in FOCUS_RULES:
            if any(kw in blob for kw in keywords):
                matched = category
                break
        counts[matched] += 1
    return counts.most_common(5)


def render_hero(t: dict, user: dict, repo_count: int, followers: int, avatar_uri: str) -> str:
    handle = user["login"]
    bio = user.get("bio") or "The world is full of bugs; I'm just here to debug it."
    subtitle = "Developer · Go, Python & JavaScript · Automation & Security Tools"

    pills = []
    px = 42
    for skill in TECH_PILLS:
        pw = int(len(skill) * 7.6 + 26)
        pills.append(
            f'<rect x="{px}" y="178" width="{pw}" height="28" rx="14" '
            f'fill="{t["accent_soft"]}" stroke="{t["accent_border"]}" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="196.5" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["accent"]}">{esc(skill)}</text>'
        )
        px += pw + 9

    if avatar_uri:
        avatar_svg = (
            f'<image href="{avatar_uri}" x="688" y="50" width="84" height="84" '
            f'clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        avatar_svg = (
            f'<circle cx="730" cy="92" r="42" fill="{t["accent_soft"]}"/>'
            f'<text x="730" y="106" text-anchor="middle" font-family="{FONT_SANS}" '
            f'font-size="40" font-weight="800" fill="{t["accent"]}">{esc(handle[0].upper())}</text>'
        )

    status_text = f"OPEN TO COLLAB · @{handle}"
    status_w = int(len(status_text) * 6.8 + 34)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="240" viewBox="0 0 860 240" role="img" aria-label="{esc(handle)}">
  <defs>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t["grid"]}" stroke-width="1"/>
    </pattern>
    <radialGradient id="glow" cx="84%" cy="32%" r="48%">
      <stop offset="0%" stop-color="{t["glow"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent2"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <clipPath id="cardClip"><rect x="0.5" y="0.5" width="859" height="239" rx="16"/></clipPath>
    <clipPath id="avatarClip"><circle cx="730" cy="92" r="42"/></clipPath>
  </defs>
  <g clip-path="url(#cardClip)">
    <rect width="860" height="240" fill="{t["bg"]}"/>
    <rect width="860" height="240" fill="url(#grid)" opacity="0.85"/>
    <rect width="860" height="240" fill="url(#glow)"/>
    <rect x="0" y="0" width="860" height="3.5" fill="url(#accentBar)"/>

    <rect x="42" y="32" width="{status_w}" height="24" rx="12" fill="{t["accent_soft"]}" stroke="{t["accent_border"]}" stroke-width="1"/>
    <circle cx="57" cy="44" r="3.5" fill="{t["accent"]}"/>
    <text x="68" y="47.8" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" letter-spacing="0.6" fill="{t["accent"]}">{esc(status_text)}</text>

    <text x="42" y="106" font-family="{FONT_SANS}" font-size="44" font-weight="800" fill="{t["text"]}" letter-spacing="-1">{esc(handle)}</text>
    <text x="42" y="133" font-family="{FONT_SANS}" font-size="15" font-weight="600" fill="{t["muted"]}">{esc(subtitle)}</text>
    <text x="42" y="157" font-family="{FONT_SANS}" font-size="13" fill="{t["subtle"]}">{esc(bio)}</text>
    {"".join(pills)}

    <rect x="642" y="30" width="176" height="180" rx="16" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
    <circle cx="730" cy="92" r="46" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0.65"/>
    {avatar_svg}
    <text x="730" y="158" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["text"]}">@{esc(handle)}</text>
    <text x="730" y="177" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" fill="{t["muted"]}">{repo_count} repos · {fmt_num(followers)} followers</text>
    <text x="730" y="195" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{t["accent"]}">monsmain.github.io</text>
  </g>
  <rect x="0.5" y="0.5" width="859" height="239" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>'''


def render_for_the_badge(label: str, bg: str, icon_d: str, icon_vb: int = 16, value: str | None = None, val_bg: str = "#0f766e") -> str:
    txt = label.upper()
    lw = int(len(txt) * 7.8 + 44)
    icon_svg = svg_icon(icon_d, 11, 7, 14, "#ffffff", icon_vb)
    if value is None:
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{lw}" height="28" viewBox="0 0 {lw} 28" role="img" aria-label="{esc(label)}">
  <rect width="{lw}" height="28" fill="{bg}"/>
  {icon_svg}
  <text x="{31 + (lw - 37) / 2:.1f}" y="17.8" text-anchor="middle" font-family="{FONT_BADGE}" font-size="10" font-weight="700" letter-spacing="1" fill="#ffffff">{esc(txt)}</text>
</svg>'''
    vtxt = value.upper()
    vw = int(len(vtxt) * 8.2 + 22)
    total = lw + vw
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="28" viewBox="0 0 {total} 28" role="img" aria-label="{esc(label)}: {esc(value)}">
  <rect width="{lw}" height="28" fill="{bg}"/>
  <rect x="{lw}" width="{vw}" height="28" fill="{val_bg}"/>
  {icon_svg}
  <text x="{31 + (lw - 37) / 2:.1f}" y="17.8" text-anchor="middle" font-family="{FONT_BADGE}" font-size="10" font-weight="700" letter-spacing="1" fill="#ffffff">{esc(txt)}</text>
  <text x="{lw + vw / 2:.1f}" y="17.8" text-anchor="middle" font-family="{FONT_BADGE}" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="#ffffff">{esc(vtxt)}</text>
</svg>'''


def render_stats(
    t: dict,
    repos: list[dict],
    total_repo_commits: int,
    contrib_total: int,
    commit_c: int,
    pr_c: int,
    issue_c: int,
    focus_count: int,
    sites_up: int,
    sites_total: int,
    langs: list[tuple[str, int, str]],
    cur_streak: int,
    best_streak: int,
    active_days: int,
    peak_day: int,
) -> str:
    pub_count = sum(1 for r in repos if not r.get("isPrivate"))
    priv_count = len(repos) - pub_count
    repo_sub = f"{pub_count} pub · {priv_count} priv" if priv_count else "public non-fork"
    sites_val = f"{sites_up}/{sites_total}" if sites_total else "—"
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    kpis = [
        ("REPOSITORIES", fmt_num(len(repos)), repo_sub, ICON_REPO),
        ("REPO COMMITS", fmt_num(total_repo_commits), "default branches", ICON_COMMIT),
        ("CONTRIBUTIONS", fmt_num(contrib_total), f"{fmt_num(commit_c)}c · {pr_c}pr · {issue_c}i", ICON_ACTIVITY),
        ("PROJECT GROUPS", str(focus_count), "active domains", ICON_LAYERS),
        ("SITES LIVE", sites_val, "HTTP responding", ICON_GLOBE),
    ]

    tiles = []
    start_x = 24
    tile_w = 154
    gap = 10.5
    for idx, (label, val, sub, icon_d) in enumerate(kpis):
        x = start_x + idx * (tile_w + gap)
        tiles.append(
            f'<rect x="{x:.1f}" y="62" width="{tile_w}" height="92" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>'
            + svg_icon(icon_d, x + 13, 74, 12, t["accent"])
            + f'<text x="{x + 30:.1f}" y="84" font-family="{FONT_MONO}" font-size="9.6" font-weight="700" letter-spacing="0.5" fill="{t["muted"]}">{esc(label)}</text>'
            + f'<text x="{x + 14:.1f}" y="121" font-family="{FONT_SANS}" font-size="27" font-weight="800" fill="{t["text"]}">{esc(val)}</text>'
            + f'<text x="{x + 14:.1f}" y="141" font-family="{FONT_SANS}" font-size="10.8" fill="{t["subtle"]}">{esc(sub)}</text>'
        )

    total_bytes = sum(v for _, v, _ in langs) or 1
    bar_x, bar_y, bar_w, bar_h = 42, 200, 365, 10
    cx = float(bar_x)
    segs = []
    for _, val, color in langs:
        sw = max(2.0, bar_w * (val / total_bytes))
        segs.append(f'<rect x="{cx:.2f}" y="{bar_y}" width="{sw:.2f}" height="{bar_h}" fill="{color}"/>')
        cx += sw

    lang_chips = []
    for i, (name, val, color) in enumerate(langs[:4]):
        col = i % 2
        row = i // 2
        lx = 42 + col * 186
        ly = 232 + row * 20
        pct = (val / total_bytes) * 100
        lang_chips.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.8" fill="{color}"/>'
            f'<text x="{lx + 13}" y="{ly}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="{lx + 174}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    streak_items = [
        ("Current", f"{cur_streak}d"),
        ("Longest", f"{best_streak}d"),
        ("Active 1Y", f"{active_days}d"),
        ("Peak Day", str(peak_day)),
    ]
    streak_svg = []
    for i, (sl, sv) in enumerate(streak_items):
        sx = 453 + i * 94
        streak_svg.append(
            f'<text x="{sx}" y="216" font-family="{FONT_MONO}" font-size="10" fill="{t["subtle"]}">{esc(sl)}</text>'
            f'<text x="{sx}" y="244" font-family="{FONT_SANS}" font-size="22" font-weight="800" fill="{t["text"]}">{esc(sv)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="284" viewBox="0 0 860 284" role="img" aria-label="GitHub at a glance">
  <defs>
    <linearGradient id="topStrip" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent2"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <clipPath id="miniBar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/></clipPath>
    <clipPath id="outerStats"><rect x="0.5" y="0.5" width="859" height="283" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#outerStats)">
    <rect width="860" height="284" fill="{t["bg"]}"/>
    <rect x="0" y="0" width="860" height="3" fill="url(#topStrip)"/>
    <circle cx="28" cy="29" r="4" fill="{t["accent"]}"/>
    <text x="40" y="33" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["text"]}">GITHUB AT A GLANCE</text>
    <text x="836" y="33" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">Updated {esc(updated)}</text>
    <line x1="24" y1="48" x2="836" y2="48" stroke="{t["grid"]}" stroke-width="1"/>
    {"".join(tiles)}

    <rect x="24" y="168" width="401" height="96" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="42" y="189" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="{t["accent"]}">TOP LANGUAGES</text>
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t["bar_bg"]}"/>
    <g clip-path="url(#miniBar)">{"".join(segs)}</g>
    {"".join(lang_chips)}

    <rect x="435" y="168" width="401" height="96" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="453" y="189" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="{t["accent"]}">STREAKS &amp; CADENCE</text>
    {"".join(streak_svg)}
  </g>
  <rect x="0.5" y="0.5" width="859" height="283" rx="14" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>'''


def render_languages(t: dict, langs: list[tuple[str, int, str]]) -> str:
    total = sum(v for _, v, _ in langs) or 1
    bar_x, bar_y, bar_w, bar_h = 24, 64, 372, 12
    cx = float(bar_x)
    segs = []
    for _, val, color in langs:
        sw = max(2.0, bar_w * (val / total))
        segs.append(f'<rect x="{cx:.2f}" y="{bar_y}" width="{sw:.2f}" height="{bar_h}" fill="{color}"/>')
        cx += sw

    rows = []
    for i, (name, val, color) in enumerate(langs[:6]):
        y = 104 + i * 21
        pct = (val / total) * 100
        bw = max(4.0, 178 * (val / total))
        rows.append(
            f'<circle cx="29" cy="{y - 4}" r="4" fill="{color}"/>'
            f'<text x="40" y="{y}" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t["text"]}">{esc(name)}</text>'
            f'<rect x="148" y="{y - 7.5}" width="184" height="7" rx="3.5" fill="{t["bar_bg"]}"/>'
            f'<rect x="148" y="{y - 7.5}" width="{min(184.0, bw):.1f}" height="7" rx="3.5" fill="{color}"/>'
            f'<text x="396" y="{y}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="236" viewBox="0 0 420 236" role="img" aria-label="Language breakdown">
  <defs>
    <clipPath id="langBar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="419" height="235" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="32" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">LANGUAGES</text>
  <text x="396" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">by code bytes</text>
  <line x1="24" y1="46" x2="396" y2="46" stroke="{t["grid"]}" stroke-width="1"/>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#langBar)">{"".join(segs)}</g>
  {"".join(rows)}
</svg>'''


def render_focus(t: dict, groups: list[tuple[str, int]]) -> str:
    total = sum(v for _, v in groups) or 1
    rows = []
    for i, (label, cnt) in enumerate(groups[:5]):
        y = 76 + i * 31
        pct = cnt / total
        bw = max(6.0, 152 * pct)
        rows.append(
            f'<text x="24" y="{y + 4}" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t["text"]}">{esc(label)}</text>'
            f'<rect x="168" y="{y - 4}" width="156" height="8" rx="4" fill="{t["bar_bg"]}"/>'
            f'<rect x="168" y="{y - 4}" width="{min(156.0, bw):.1f}" height="8" rx="4" fill="{t["accent"]}" opacity="{max(0.45, 1.0 - i * 0.14):.2f}"/>'
            f'<text x="396" y="{y + 4}" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{cnt} · {int(round(pct * 100))}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="236" viewBox="0 0 420 236" role="img" aria-label="Focus areas">
  <rect x="0.5" y="0.5" width="419" height="235" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="32" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">FOCUS AREAS</text>
  <text x="396" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">{total} projects</text>
  <line x1="24" y1="46" x2="396" y2="46" stroke="{t["grid"]}" stroke-width="1"/>
  {"".join(rows)}
</svg>'''


def render_activity(t: dict, days: list[dict]) -> str:
    recent = days[-90:] if len(days) >= 90 else days
    total_90 = sum(d["contributionCount"] for d in recent)
    active_90 = sum(1 for d in recent if d["contributionCount"] > 0)
    max_c = max((d["contributionCount"] for d in recent), default=0)
    avg_c = total_90 / len(recent) if recent else 0
    scale_max = max(max_c, 1)

    plot_x, plot_y, plot_w, plot_h = 42, 66, 788, 92
    count = max(len(recent), 1)
    step = plot_w / count
    bar_w = max(2.8, step * 0.66)

    bars = []
    month_labels = []
    last_month = ""
    last_lbl_idx = -10
    for i, d in enumerate(recent):
        val = d["contributionCount"]
        x = plot_x + i * step
        if val == 0:
            bars.append(
                f'<rect x="{x:.2f}" y="{plot_y + plot_h - 2}" width="{bar_w:.2f}" height="2" rx="1" fill="{t["bar_bg"]}"/>'
            )
        else:
            bh = max(4.0, (val / scale_max) * plot_h)
            y = plot_y + plot_h - bh
            fill = t["accent"] if val == max_c else "url(#actGrad)"
            bars.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_w:.2f}" height="{bh:.2f}" rx="2" fill="{fill}"/>'
            )
        mkey = d["date"][:7]
        if mkey != last_month and (i - last_lbl_idx) >= 8:
            try:
                mlbl = dt.date.fromisoformat(d["date"]).strftime("%b")
            except ValueError:
                mlbl = mkey
            month_labels.append(
                f'<text x="{x:.2f}" y="174" font-family="{FONT_MONO}" font-size="10" fill="{t["subtle"]}">{esc(mlbl)}</text>'
            )
            last_month = mkey
            last_lbl_idx = i

    avg_y = plot_y + plot_h - (avg_c / scale_max) * plot_h
    mid_val = int(round(scale_max / 2))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="212" viewBox="0 0 860 212" role="img" aria-label="Daily contribution activity chart">
  <defs>
    <linearGradient id="actGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="{t["accent2"]}" stop-opacity="0.55"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="859" height="211" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="32" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">DAILY ACTIVITY · LAST {len(recent)} DAYS</text>
  <text x="836" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" fill="{t["muted"]}">{fmt_num(total_90)} contributions · avg {avg_c:.1f}/d · peak {max_c}/d</text>
  <line x1="24" y1="46" x2="836" y2="46" stroke="{t["grid"]}" stroke-width="1"/>

  <text x="34" y="{plot_y + 4}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{t["subtle"]}">{scale_max}</text>
  <text x="34" y="{plot_y + plot_h / 2 + 3:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{t["subtle"]}">{mid_val}</text>
  <text x="34" y="{plot_y + plot_h + 3}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{t["subtle"]}">0</text>

  <line x1="{plot_x}" y1="{plot_y}" x2="{plot_x + plot_w}" y2="{plot_y}" stroke="{t["grid"]}" stroke-width="1"/>
  <line x1="{plot_x}" y1="{plot_y + plot_h / 2:.1f}" x2="{plot_x + plot_w}" y2="{plot_y + plot_h / 2:.1f}" stroke="{t["grid"]}" stroke-width="1"/>
  <line x1="{plot_x}" y1="{plot_y + plot_h}" x2="{plot_x + plot_w}" y2="{plot_y + plot_h}" stroke="{t["border"]}" stroke-width="1"/>
  {"".join(bars)}
  <line x1="{plot_x}" y1="{avg_y:.1f}" x2="{plot_x + plot_w}" y2="{avg_y:.1f}" stroke="{t["subtle"]}" stroke-width="1" stroke-dasharray="4 4"/>
  {"".join(month_labels)}

  <circle cx="48" cy="193" r="3.5" fill="{t["accent"]}"/>
  <text x="58" y="196.5" font-family="{FONT_SANS}" font-size="10.5" fill="{t["subtle"]}">Daily contributions</text>
  <line x1="176" y1="193" x2="196" y2="193" stroke="{t["subtle"]}" stroke-width="1" stroke-dasharray="3 3"/>
  <text x="203" y="196.5" font-family="{FONT_SANS}" font-size="10.5" fill="{t["subtle"]}">Average ({avg_c:.1f}/day)</text>
  <text x="830" y="196.5" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">Active days: {active_90}/{len(recent)}</text>
</svg>'''


def render_project_card(t: dict, repo: dict) -> str:
    name = repo["name"]
    display_name = name if len(name) <= 25 else name[:24] + "…"
    desc_lines = wrap_text(repo.get("description") or "Open-source project on GitHub.", max_chars=49, max_lines=2)
    lang_obj = repo.get("primaryLanguage") or {}
    lang_name = lang_obj.get("name") or "Code"
    lang_color = lang_obj.get("color") or LANG_COLORS.get(lang_name, t["accent"])
    stars = repo.get("stargazerCount", 0)
    forks = repo.get("forkCount", 0)
    commits = repo_commits(repo)
    updated = (repo.get("pushedAt") or "")[:7]
    has_live = bool((repo.get("homepageUrl") or "").strip())

    badge_lbl = "LIVE" if has_live else "PUBLIC"
    badge_w = 50 if has_live else 58
    badge_bg = t["accent_soft"] if has_live else t["panel"]
    badge_bd = t["accent_border"] if has_live else t["border"]
    badge_fg = t["accent"] if has_live else t["muted"]

    raw_topics = [n["topic"]["name"] for n in ((repo.get("repositoryTopics") or {}).get("nodes") or [])]
    topic_list = raw_topics[:3] if raw_topics else [lang_name.lower()]
    topic_svg = []
    tx = 20
    for tp in topic_list:
        label = tp[:14]
        tw = int(len(label) * 6.4 + 16)
        if tx + tw > 400:
            break
        topic_svg.append(
            f'<rect x="{tx}" y="91" width="{tw}" height="19" rx="9.5" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{tx + tw / 2:.1f}" y="103.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" fill="{t["muted"]}">{esc(label)}</text>'
        )
        tx += tw + 6

    desc_svg = "".join(
        f'<text x="20" y="{60 + i * 18}" font-family="{FONT_SANS}" font-size="12.2" fill="{t["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )

    meta_right = f"{fmt_num(commits)} commits · {updated}" if commits else updated

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="148" viewBox="0 0 420 148" role="img" aria-label="{esc(name)}">
  <rect x="0.5" y="0.5" width="419" height="147" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="0.5" y="18" width="3" height="24" rx="1.5" fill="{lang_color}"/>
  {svg_icon(ICON_REPO, 20, 21, 14, t["accent"])}
  <text x="41" y="33" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="{t["text"]}">{esc(display_name)}</text>
  <rect x="{400 - badge_w}" y="18" width="{badge_w}" height="20" rx="10" fill="{badge_bg}" stroke="{badge_bd}" stroke-width="1"/>
  <text x="{400 - badge_w / 2:.1f}" y="31.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.5" fill="{badge_fg}">{badge_lbl}</text>
  {desc_svg}
  {"".join(topic_svg)}
  <line x1="20" y1="119" x2="400" y2="119" stroke="{t["grid"]}" stroke-width="1"/>
  <circle cx="24" cy="133" r="4" fill="{lang_color}"/>
  <text x="33" y="136.5" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{esc(lang_name)}</text>
  {svg_icon(ICON_STAR, 134, 127, 12, t["muted"])}
  <text x="150" y="136.5" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{fmt_num(stars)}</text>
  {svg_icon(ICON_FORK, 186, 127, 12, t["muted"])}
  <text x="202" y="136.5" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{fmt_num(forks)}</text>
  <text x="400" y="136.5" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">{esc(meta_right)}</text>
</svg>'''


def save(rel_path: str, content: str) -> None:
    target = OUT_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def main() -> None:
    if not TOKEN:
        raise SystemExit("GH_TOKEN environment variable is required.")

    user = graphql_fetch(USERNAME, TOKEN)
    repos = (user.get("repositories") or {}).get("nodes") or []
    public_repos = [r for r in repos if not r.get("isPrivate")]
    followers = (user.get("followers") or {}).get("totalCount", 0)
    avatar_uri = fetch_avatar_data_uri(user.get("avatarUrl") or "")

    cc = user.get("contributionsCollection") or {}
    cal = cc.get("contributionCalendar") or {}
    contrib_total = cal.get("totalContributions", 0)
    commit_c = cc.get("totalCommitContributions", 0) + cc.get("restrictedContributionsCount", 0)
    pr_c = cc.get("totalPullRequestContributions", 0)
    issue_c = cc.get("totalIssueContributions", 0)
    total_repo_commits = sum(repo_commits(r) for r in repos)

    days = [
        d
        for w in (cal.get("weeks") or [])
        for d in (w.get("contributionDays") or [])
    ]
    days.sort(key=lambda x: x["date"])
    cur_streak, best_streak, active_days, peak_day = compute_streaks(days)

    langs = aggregate_languages(repos, USERNAME)
    focus = aggregate_focus(repos, USERNAME)
    sites_up, sites_total = collect_sites(repos)

    save("badges/website.svg", render_for_the_badge("Website", "#0f766e", ICON_GLOBE, 16))
    save("badges/telegram.svg", render_for_the_badge("Telegram", "#229ED9", ICON_TELEGRAM, 24))
    save("badges/x.svg", render_for_the_badge("Twitter / X", "#18181b", ICON_X, 24))
    save("badges/youtube.svg", render_for_the_badge("YouTube", "#dc2626", ICON_YOUTUBE, 24))
    save("badges/donate.svg", render_for_the_badge("Donate", "#0d9488", ICON_HEART, 16))
    save("badges/followers.svg", render_for_the_badge("Followers", "#1f2937", ICON_USERS, 16, fmt_num(followers), "#0f766e"))

    repo_map = {r["name"].lower(): r for r in public_repos}
    featured = [repo_map[name.lower()] for name in FEATURED_REPOS if name.lower() in repo_map]

    for mode, theme in THEMES.items():
        save(f"hero-{mode}.svg", render_hero(theme, user, len(repos), followers, avatar_uri))
        save(
            f"stats-{mode}.svg",
            render_stats(
                theme,
                repos,
                total_repo_commits,
                contrib_total,
                commit_c,
                pr_c,
                issue_c,
                len(focus),
                sites_up,
                sites_total,
                langs,
                cur_streak,
                best_streak,
                active_days,
                peak_day,
            ),
        )
        save(f"languages-{mode}.svg", render_languages(theme, langs))
        save(f"focus-{mode}.svg", render_focus(theme, focus))
        save(f"activity-{mode}.svg", render_activity(theme, days))
        for repo in featured:
            slug = repo["name"].lower()
            save(f"cards/{slug}-{mode}.svg", render_project_card(theme, repo))

    print(f"Generated assets for @{USERNAME}: {len(repos)} repos, {total_repo_commits} commits, {len(featured)} cards.")


if __name__ == "__main__":
    main()
