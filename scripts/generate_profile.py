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

# نام ریپوهایی که می‌خواهی در گرید کارت‌های بالا (Featured) نمایش داده شوند
FEATURED_REPOS = [
    "monsmain-cloud",
    "endpoint-scanner",
    "User-Agents-Checker",
    "Refresher-Site",
]

TECH_PILLS = ["Go", "Python", "JavaScript", "Cloudflare", "Linux", "Security"]

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "panel": "#161b22",
        "border": "#30363d",
        "grid": "#1f2630",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "accent": "#2dd4bf",
        "accent2": "#38bdf8",
        "accent_soft": "#0d2f2d",
        "accent_border": "#115e59",
        "bar_bg": "#21262d",
        "glow": "#14b8a6",
        "glow_opacity": "0.14",
    },
    "light": {
        "bg": "#ffffff",
        "panel": "#f6f8fa",
        "border": "#d0d7de",
        "grid": "#eaeef2",
        "text": "#1f2328",
        "muted": "#57606a",
        "subtle": "#6e7781",
        "accent": "#0f766e",
        "accent2": "#0284c7",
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


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def fmt_num(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def wrap_text(text: str, max_chars: int = 50, max_lines: int = 2) -> list[str]:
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
            stargazerCount
            forkCount
            pushedAt
            isPrivate
            isArchived
            primaryLanguage { name color }
            repositoryTopics(first: 8) {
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


def compute_streaks(days: list[dict]) -> tuple[int, int]:
    if not days:
        return 0, 0
    best = run = 0
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            best = max(best, run)
        else:
            run = 0
    # اگر امروز هنوز کامیتی ثبت نشده، از دیروز به عقب بشمار
    idx = len(days) - 1
    if days[idx]["contributionCount"] == 0:
        idx -= 1
    current = 0
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1
    return current, best


def render_hero(t: dict, user: dict) -> str:
    handle = user["login"]
    bio = user.get("bio") or "The world is full of bugs; I'm just here to debug it."
    subtitle = "Developer · Go, Python & JavaScript · Automation & Security Tools"

    pills = []
    px = 44
    for skill in TECH_PILLS:
        pw = int(len(skill) * 7.8 + 26)
        pills.append(
            f'<rect x="{px}" y="154" width="{pw}" height="28" rx="14" '
            f'fill="{t["accent_soft"]}" stroke="{t["accent_border"]}" stroke-width="1"/>'
            f'<text x="{px + pw / 2:.1f}" y="172.5" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["accent"]}">{esc(skill)}</text>'
        )
        px += pw + 9

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="212" viewBox="0 0 860 212" role="img" aria-label="{esc(handle)}">
  <defs>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{t["grid"]}" stroke-width="1"/>
    </pattern>
    <radialGradient id="glow" cx="84%" cy="18%" r="45%">
      <stop offset="0%" stop-color="{t["glow"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["glow"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}"/>
      <stop offset="100%" stop-color="{t["accent2"]}"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="0.5" y="0.5" width="859" height="211" rx="16"/>
    </clipPath>
  </defs>
  <g clip-path="url(#cardClip)">
    <rect width="860" height="212" fill="{t["bg"]}"/>
    <rect width="860" height="212" fill="url(#grid)" opacity="0.85"/>
    <rect width="860" height="212" fill="url(#glow)"/>
    <rect x="0" y="0" width="860" height="3.5" fill="url(#accentBar)"/>

    <!-- Decorative terminal dot cluster -->
    <rect x="692" y="28" width="124" height="26" rx="13" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
    <circle cx="710" cy="41" r="4" fill="{t["accent"]}"/>
    <text x="722" y="45" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t["muted"]}">@{esc(handle)}</text>

    <text x="44" y="46" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="1.4" fill="{t["accent"]}">// DEVELOPER PORTFOLIO</text>
    <text x="44" y="92" font-family="{FONT_SANS}" font-size="42" font-weight="800" fill="{t["text"]}" letter-spacing="-0.8">{esc(handle)}</text>
    <text x="44" y="119" font-family="{FONT_SANS}" font-size="15.5" font-weight="600" fill="{t["muted"]}">{esc(bio)}</text>
    <text x="44" y="140" font-family="{FONT_SANS}" font-size="13" fill="{t["subtle"]}">{esc(subtitle)}</text>

    {"".join(pills)}
  </g>
  <rect x="0.5" y="0.5" width="859" height="211" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>'''


def render_badge(t: dict, label: str, value: str | None = None, accent: bool = False) -> str:
    lw = int(len(label) * 7.2 + 22)
    if value is None:
        bg = t["accent_soft"] if accent else t["panel"]
        bd = t["accent_border"] if accent else t["border"]
        fg = t["accent"] if accent else t["text"]
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{lw}" height="30" viewBox="0 0 {lw} 30" role="img" aria-label="{esc(label)}">
  <rect x="0.5" y="0.5" width="{lw - 1}" height="29" rx="8" fill="{bg}" stroke="{bd}" stroke-width="1"/>
  <text x="{lw / 2:.1f}" y="19.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{fg}">{esc(label)}</text>
</svg>'''
    vw = int(len(value) * 7.6 + 18)
    total = lw + vw
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="30" viewBox="0 0 {total} 30" role="img" aria-label="{esc(label)}: {esc(value)}">
  <clipPath id="bc"><rect width="{total}" height="30" rx="8"/></clipPath>
  <g clip-path="url(#bc)">
    <rect width="{lw}" height="30" fill="{t["panel"]}"/>
    <rect x="{lw}" width="{vw}" height="30" fill="{t["accent_soft"]}"/>
    <line x1="{lw}" y1="0" x2="{lw}" y2="30" stroke="{t["border"]}" stroke-width="1"/>
  </g>
  <rect x="0.5" y="0.5" width="{total - 1}" height="29" rx="8" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <text x="{lw / 2:.1f}" y="19.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t["muted"]}">{esc(label)}</text>
  <text x="{lw + vw / 2:.1f}" y="19.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["accent"]}">{esc(value)}</text>
</svg>'''


def render_stats(t: dict, repos: list[dict], followers: int, total_contribs: int, cur_streak: int, best_streak: int) -> str:
    total_stars = sum(r.get("stargazerCount", 0) for r in repos)
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    items = [
        ("REPOSITORIES", fmt_num(len(repos)), "non-fork owned"),
        ("TOTAL STARS", fmt_num(total_stars), "across repos"),
        ("CONTRIBUTIONS", fmt_num(total_contribs), "last 12 months"),
        ("STREAK / BEST", f"{cur_streak}d / {best_streak}d", "daily activity"),
        ("FOLLOWERS", fmt_num(followers), "on GitHub"),
    ]
    tiles = []
    start_x = 24
    tile_w = 154
    gap = 10.5
    for idx, (label, val, sub) in enumerate(items):
        x = start_x + idx * (tile_w + gap)
        tiles.append(
            f'<rect x="{x:.1f}" y="54" width="{tile_w}" height="88" rx="10" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{x + 14:.1f}" y="77" font-family="{FONT_MONO}" font-size="10" font-weight="600" letter-spacing="0.6" fill="{t["muted"]}">{esc(label)}</text>'
            f'<text x="{x + 14:.1f}" y="110" font-family="{FONT_SANS}" font-size="25" font-weight="800" fill="{t["text"]}">{esc(val)}</text>'
            f'<text x="{x + 14:.1f}" y="129" font-family="{FONT_SANS}" font-size="11" fill="{t["subtle"]}">{esc(sub)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="166" viewBox="0 0 860 166" role="img" aria-label="GitHub stats dashboard">
  <rect x="0.5" y="0.5" width="859" height="165" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">GITHUB AT A GLANCE</text>
  <text x="836" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">Updated {esc(updated)}</text>
  {"".join(tiles)}
</svg>'''


def render_languages(t: dict, repos: list[dict], username: str) -> str:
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
            colors[name] = node.get("color") or LANG_COLORS.get(name, t["accent"])

    total = sum(sizes.values()) or 1
    top = sizes.most_common(5)
    other_bytes = total - sum(v for _, v in top)
    if other_bytes > 0 and len(sizes) > 5:
        top.append(("Other", other_bytes))
        colors["Other"] = t["subtle"]
    if not top:
        top = [("No data", 1)]
        colors["No data"] = t["subtle"]

    bar_x, bar_y, bar_w, bar_h = 24, 62, 372, 12
    segments = []
    cx = float(bar_x)
    for name, val in top:
        sw = max(2.0, bar_w * (val / total))
        segments.append(f'<rect x="{cx:.2f}" y="{bar_y}" width="{sw:.2f}" height="{bar_h}" fill="{colors.get(name, t["accent"])}"/>')
        cx += sw

    legend = []
    for i, (name, val) in enumerate(top):
        col = i % 2
        row = i // 2
        lx = 24 + col * 194
        ly = 104 + row * 34
        pct = (val / total) * 100
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{colors.get(name, t["accent"])}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="{lx + 174}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="210" viewBox="0 0 420 210" role="img" aria-label="Language breakdown">
  <defs>
    <clipPath id="langBar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="419" height="209" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">LANGUAGES</text>
  <text x="396" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">by code size</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#langBar)">{"".join(segments)}</g>
  {"".join(legend)}
</svg>'''


def render_focus(t: dict, repos: list[dict], username: str) -> str:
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

    total = sum(counts.values()) or 1
    top = counts.most_common(5)
    rows = []
    for i, (label, cnt) in enumerate(top):
        y = 64 + i * 28
        pct = cnt / total
        bw = max(6.0, 210 * pct)
        rows.append(
            f'<text x="24" y="{y + 11}" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t["text"]}">{esc(label)}</text>'
            f'<rect x="160" y="{y + 2}" width="200" height="8" rx="4" fill="{t["bar_bg"]}"/>'
            f'<rect x="160" y="{y + 2}" width="{min(200.0, bw):.1f}" height="8" rx="4" fill="{t["accent"]}" opacity="{max(0.45, 1.0 - i * 0.14):.2f}"/>'
            f'<text x="396" y="{y + 11}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{cnt}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="210" viewBox="0 0 420 210" role="img" aria-label="Focus areas">
  <rect x="0.5" y="0.5" width="419" height="209" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">FOCUS AREAS</text>
  <text x="396" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">{total} projects</text>
  {"".join(rows)}
</svg>'''


def render_activity(t: dict, days: list[dict]) -> str:
    recent = days[-90:] if len(days) >= 90 else days
    total_90 = sum(d["contributionCount"] for d in recent)
    max_c = max((d["contributionCount"] for d in recent), default=0)
    avg_c = total_90 / len(recent) if recent else 0
    scale_max = max(max_c, 1)

    plot_x, plot_y, plot_w, plot_h = 30, 58, 800, 96
    count = max(len(recent), 1)
    step = plot_w / count
    bar_w = max(2.5, step * 0.64)

    bars = []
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
            fill = t["accent"] if val == max_c else t["accent2"]
            opacity = "1" if val == max_c else "0.78"
            bars.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_w:.2f}" height="{bh:.2f}" rx="2" fill="{fill}" opacity="{opacity}"/>'
            )

    avg_y = plot_y + plot_h - (avg_c / scale_max) * plot_h
    start_lbl = recent[0]["date"] if recent else ""
    mid_lbl = recent[len(recent) // 2]["date"] if recent else ""
    end_lbl = recent[-1]["date"] if recent else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="190" viewBox="0 0 860 190" role="img" aria-label="Daily contribution activity">
  <rect x="0.5" y="0.5" width="859" height="189" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="30" y="34" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{t["accent"]}">ACTIVITY · LAST {len(recent)} DAYS</text>
  <text x="830" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{fmt_num(total_90)} contributions · peak {max_c}/day</text>
  <line x1="{plot_x}" y1="{plot_y}" x2="{plot_x + plot_w}" y2="{plot_y}" stroke="{t["grid"]}" stroke-width="1"/>
  <line x1="{plot_x}" y1="{plot_y + plot_h / 2:.1f}" x2="{plot_x + plot_w}" y2="{plot_y + plot_h / 2:.1f}" stroke="{t["grid"]}" stroke-width="1"/>
  <line x1="{plot_x}" y1="{plot_y + plot_h}" x2="{plot_x + plot_w}" y2="{plot_y + plot_h}" stroke="{t["border"]}" stroke-width="1"/>
  {"".join(bars)}
  <line x1="{plot_x}" y1="{avg_y:.1f}" x2="{plot_x + plot_w}" y2="{avg_y:.1f}" stroke="{t["subtle"]}" stroke-width="1" stroke-dasharray="4 4"/>
  <text x="{plot_x}" y="172" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">{esc(start_lbl)}</text>
  <text x="{plot_x + plot_w / 2:.1f}" y="172" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">{esc(mid_lbl)}</text>
  <text x="{plot_x + plot_w}" y="172" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["subtle"]}">{esc(end_lbl)}</text>
</svg>'''


def render_project_card(t: dict, repo: dict) -> str:
    name = repo["name"]
    display_name = name if len(name) <= 26 else name[:25] + "…"
    desc_lines = wrap_text(repo.get("description") or "Open-source project on GitHub.", max_chars=48, max_lines=2)
    lang_obj = repo.get("primaryLanguage") or {}
    lang_name = lang_obj.get("name") or "Code"
    lang_color = lang_obj.get("color") or LANG_COLORS.get(lang_name, t["accent"])
    stars = repo.get("stargazerCount", 0)
    forks = repo.get("forkCount", 0)
    updated = (repo.get("pushedAt") or "")[:7]

    desc_svg = "".join(
        f'<text x="22" y="{62 + i * 19}" font-family="{FONT_SANS}" font-size="12.5" fill="{t["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="132" viewBox="0 0 420 132" role="img" aria-label="{esc(name)}">
  <rect x="0.5" y="0.5" width="419" height="131" rx="14" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="0.5" y="20" width="3" height="22" rx="1.5" fill="{lang_color}"/>
  <path d="M24 23h7l2 2h7v12H24z" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-linejoin="round"/>
  <text x="48" y="34" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" fill="{t["text"]}">{esc(display_name)}</text>
  <rect x="330" y="20" width="68" height="22" rx="11" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="343" cy="31" r="3.5" fill="{lang_color}"/>
  <text x="351" y="34.5" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}">{esc(lang_name[:7])}</text>
  {desc_svg}
  <circle cx="26" cy="109" r="4" fill="{lang_color}"/>
  <text x="35" y="113" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{esc(lang_name)}</text>
  <text x="152" y="113" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">★ {fmt_num(stars)}</text>
  <text x="218" y="113" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">⑂ {fmt_num(forks)}</text>
  <text x="398" y="113" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t["subtle"]}">{esc(updated)}</text>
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

    cal = (user.get("contributionsCollection") or {}).get("contributionCalendar") or {}
    total_contribs = cal.get("totalContributions", 0)
    days = [
        d
        for w in (cal.get("weeks") or [])
        for d in (w.get("contributionDays") or [])
    ]
    days.sort(key=lambda x: x["date"])
    cur_streak, best_streak = compute_streaks(days)

    repo_map = {r["name"].lower(): r for r in public_repos}
    featured = []
    for name in FEATURED_REPOS:
        if name.lower() in repo_map:
            featured.append(repo_map[name.lower()])

    for mode, theme in THEMES.items():
        save(f"hero-{mode}.svg", render_hero(theme, user))
        save(
            f"stats-{mode}.svg",
            render_stats(theme, repos, followers, total_contribs, cur_streak, best_streak),
        )
        save(f"languages-{mode}.svg", render_languages(theme, repos, USERNAME))
        save(f"focus-{mode}.svg", render_focus(theme, repos, USERNAME))
        save(f"activity-{mode}.svg", render_activity(theme, days))

        save(f"badges/website-{mode}.svg", render_badge(theme, "Website", accent=True))
        save(f"badges/telegram-{mode}.svg", render_badge(theme, "Telegram"))
        save(f"badges/x-{mode}.svg", render_badge(theme, "X / Twitter"))
        save(f"badges/youtube-{mode}.svg", render_badge(theme, "YouTube"))
        save(f"badges/donate-{mode}.svg", render_badge(theme, "Donate ♥"))
        save(f"badges/followers-{mode}.svg", render_badge(theme, "Followers", fmt_num(followers)))

        for repo in featured:
            slug = repo["name"].lower()
            save(f"cards/{slug}-{mode}.svg", render_project_card(theme, repo))

    print(f"Generated SVGs for @{USERNAME} ({len(repos)} repos, {len(featured)} featured cards).")


if __name__ == "__main__":
    main()
