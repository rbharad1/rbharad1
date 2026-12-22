#!/usr/bin/env python3
"""Build the animated SVG cards for the profile README.

    python scripts/build.py            # fetch from GitHub, then render
    python scripts/build.py --offline  # render from data/history.json only

Auth: GH_TOKEN or GITHUB_TOKEN env var, else the logged-in gh CLI.

Privacy: most of the work lives in private org repositories, so only
aggregates are stored in data/history.json: daily contribution counts, and per
pull request its dates, state and line/file counts. PR titles, repository
names and code never leave GitHub. Private data is visible only to a token that
belongs to the profile owner (see .github/workflows/profile.yml).

Everything between <!-- NAME:START --> / <!-- NAME:END --> markers in
README.md is rewritten on every run; edit PROFILE below, not those blocks.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import re
import subprocess
import sys
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
HISTORY = ROOT / "data" / "history.json"
README = ROOT / "README.md"

PROFILE = {
    "login": "rbharad1",
    "name": "Ramendra Bharadwaj",
    "prompt": "~/rbharad1 $ whoami",
    "affiliations": ["intel · graduate intern", "iit patna · m.tech ai"],  # pills on the header's top line
    "lines": [
        "graduate intern @ intel · agentic AI",
        "deep learning for firmware validation",
        "m.tech artificial intelligence · iit patna",
    ],
    "utc_offset_hours": 5.5,          # IST, for the "when I ship" clock
    "intel_start": "2026-05-18",
    "mtech_start": "2025-08-01",      # semesters: aug-dec, jan-may
    "mtech_end": "2027-06-30",
    "about": [  # static bullets appended after the live ones
        "📊 **Before:** 3.5+ years as a **Data Scientist** in BFSI at PwC Acceleration Centers and Trellance, building fraud/AML, attrition and pre-delinquency models.",
        "📝 **Research:** 5+ papers (IEEE, CRC Press, AIP) and 3+ patents in AI and robotics.",
        "💬 **Ask me about:** AI agents and MCP, multimodal deep learning, firmware test automation, ML for banking.",
    ],
    "journey": [  # rows without an end date (or ending in the future) show a live duration
        {"start": "2026-05-18", "where": "🔵 **Intel**, Bengaluru", "what": "Graduate Intern: agentic AI and automated firmware validation for ChromeOS"},
        {"start": "2025-08-01", "end": "2027-06-30", "where": "🎓 **IIT Patna**", "what": "M.Tech, Artificial Intelligence"},
        {"start": "2024-09-01", "end": "2025-07-31", "where": "PwC Acceleration Centers", "what": "Data Scientist L2: feature-selection accelerator, fraud/AML detection (+30% accuracy)"},
        {"start": "2022-02-01", "end": "2024-09-30", "where": "Trellance", "what": "Data Scientist: pre-delinquency and attrition models (attrition cut from 3.5% to 1.8%), BI for 800+ banks"},
        {"start": "2018-08-01", "end": "2022-07-31", "where": "Ramaiah Institute of Technology", "what": "B.Tech, Electronics"},
    ],
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": {
        "card": "#0d1117", "border": "#30363d", "fg": "#e6edf3", "mute": "#8b949e",
        "faint": "#6e7681", "acc": "#00c7fd", "acc2": "#0071c5", "trace": "#1f3348",
        "levels": ["#161b22", "#0a3a5c", "#0062a8", "#0098e0", "#00c7fd"],
        "bark": "#8b6b4f", "ground": "#3d2f24",
        "leaves": {
            "winter": ["#a5d6ff", "#79c0ff", "#cae8ff", "#e6edf3"],
            "spring": ["#7ee787", "#56d364", "#f9a8d4", "#aff5b4"],
            "summer": ["#2ea043", "#3fb950", "#238636", "#56d364"],
            "autumn": ["#f0883e", "#db6d28", "#e3b341", "#f85149"],
        },
    },
    "light": {
        "card": "#ffffff", "border": "#d0d7de", "fg": "#1f2328", "mute": "#59636e",
        "faint": "#818b98", "acc": "#0071c5", "acc2": "#00a3e0", "trace": "#dbe7f3",
        "levels": ["#eff2f5", "#b3dcf7", "#5cb8ec", "#0071c5", "#004a86"],
        "bark": "#6d4c41", "ground": "#d7ccc8",
        "leaves": {
            "winter": ["#64b5f6", "#90caf9", "#42a5f5", "#b0bec5"],
            "spring": ["#4caf50", "#66bb6a", "#f48fb1", "#81c784"],
            "summer": ["#2e7d32", "#388e3c", "#1b5e20", "#43a047"],
            "autumn": ["#e65100", "#ef6c00", "#f9a825", "#d84315"],
        },
    },
}

SEASON_OF_MONTH = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
                   6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"}


# --------------------------------------------------------------------------- data

def gql(query: str, **variables) -> dict:
    """GraphQL via GH_TOKEN/GITHUB_TOKEN when set (CI), else through the gh CLI."""
    payload = json.dumps({"query": query, "variables": variables})
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok:
        req = urllib.request.Request(
            "https://api.github.com/graphql", data=payload.encode(),
            headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json",
                     "User-Agent": "profile-readme-builder"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.load(resp)
    else:
        try:
            out = subprocess.run(["gh", "api", "graphql", "--input", "-"], input=payload,
                                 capture_output=True, text=True, check=True)
        except FileNotFoundError:
            sys.exit("No GitHub access: set GH_TOKEN or install and log in to the gh CLI.")
        except subprocess.CalledProcessError as err:
            sys.exit(f"gh api graphql failed: {err.stderr.strip()}")
        body = json.loads(out.stdout)
    if body.get("errors"):
        raise RuntimeError(body["errors"][0]["message"])
    return body["data"]


USER_Q = """query($login:String!,$reviewed:String!){user(login:$login){createdAt
  repositoriesContributedTo(first:100,includeUserRepositories:true,
    contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,PULL_REQUEST_REVIEW]){totalCount
    nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}
  reviews:search(query:$reviewed,type:ISSUE,first:0){issueCount}}"""

CAL_Q = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
  contributionsCollection(from:$from,to:$to){contributionCalendar{
    weeks{contributionDays{date contributionCount}}}}}}"""

PR_Q = """query($login:String!,$cursor:String){user(login:$login){
  pullRequests(first:100,after:$cursor,orderBy:{field:CREATED_AT,direction:ASC}){
    pageInfo{hasNextPage endCursor}
    nodes{createdAt mergedAt state additions deletions changedFiles}}}}"""


def fetch_prs(login: str) -> list[dict]:
    prs, cursor = [], None
    while True:
        page = gql(PR_Q, login=login, cursor=cursor)["user"]["pullRequests"]
        prs += [{"created": p["createdAt"], "merged": p["mergedAt"], "state": p["state"].lower(),
                 "add": p["additions"], "del": p["deletions"], "files": p["changedFiles"]}
                for p in page["nodes"]]
        if not page["pageInfo"]["hasNextPage"]:
            return prs
        cursor = page["pageInfo"]["endCursor"]


def fetch(login: str) -> dict:
    data = gql(USER_Q, login=login, reviewed=f"reviewed-by:{login} -author:{login} is:pr")
    user = data["user"]
    langs: dict[str, list] = {}
    for repo in user["repositoriesContributedTo"]["nodes"]:
        for e in repo["languages"]["edges"]:
            entry = langs.setdefault(e["node"]["name"], [e["node"]["color"] or "#8b949e", 0])
            entry[1] += e["size"]
    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    days: dict[str, int] = {}
    start = created
    while start < now:  # contributionsCollection spans at most one year per call
        end = min(start + timedelta(days=365) - timedelta(seconds=1), now)
        cal = gql(CAL_Q, login=login, **{"from": start.isoformat(), "to": end.isoformat()})
        for week in cal["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        start = end + timedelta(seconds=1)
    first, today = created.date().isoformat(), now.date().isoformat()
    return {
        "login": login,
        "created": first,
        "repos_contributed": user["repositoriesContributedTo"]["totalCount"],
        "reviews": data["reviews"]["issueCount"],
        "languages": sorted(([n, c, b] for n, (c, b) in langs.items()), key=lambda x: -x[2]),
        "prs": fetch_prs(login),
        "days": {d: n for d, n in sorted(days.items()) if first <= d <= today},
    }


def load_history() -> dict:
    return json.loads(HISTORY.read_text()) if HISTORY.exists() else {"days": {}}


def warn(msg: str) -> None:
    prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") else "warning: "
    print(prefix + msg, file=sys.stderr)


def merge(old: dict, new: dict) -> dict:
    """Never let a token with less visibility (e.g. the Actions token without
    private access) erase history: keep the larger count per day, and keep the
    cached PR/language data if the new fetch sees fewer repositories or PRs."""
    days = dict(old.get("days", {}))
    for d, n in new["days"].items():
        days[d] = max(n, days.get(d, 0))
    prs = new["prs"]
    if len(prs) < len(old.get("prs", [])):
        warn(f"token sees {len(prs)} PRs but {len(old['prs'])} are cached; keeping cache "
             "(set the PROFILE_TOKEN secret so private PRs stay up to date)")
        prs = old["prs"]
    sees_less = new["repos_contributed"] < old.get("repos_contributed", 0)
    return {
        "login": new["login"],
        "created": new["created"],
        "repos_contributed": old["repos_contributed"] if sees_less else new["repos_contributed"],
        "languages": old.get("languages", []) if sees_less else new["languages"],
        "reviews": max(new["reviews"], old.get("reviews", 0)),
        "prs": prs,
        "days": dict(sorted(days.items())),
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
    }


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def months_between(a: date, b: date) -> int:
    return (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)


def pr_summary(h: dict, today: date) -> dict:
    prs = h.get("prs", [])
    merged = [p for p in prs if p["merged"]]
    closed = [p for p in prs if p["state"] == "closed"]
    hours_to_merge = sorted((parse_ts(p["merged"]) - parse_ts(p["created"])).total_seconds() / 3600 for p in merged)
    median = hours_to_merge[len(hours_to_merge) // 2] if hours_to_merge else 0
    offset = timedelta(hours=PROFILE["utc_offset_hours"])
    clock = [0] * 24
    for p in prs:
        clock[(parse_ts(p["created"]) + offset).hour] += 1
    per_month: dict[str, int] = defaultdict(int)
    for p in merged:
        per_month[p["merged"][:7]] += 1
    since = (today - timedelta(days=30)).isoformat()
    last = max((p["merged"] or p["created"] for p in prs), default=None)
    return {
        "opened": len(prs), "merged": len(merged), "open": sum(p["state"] == "open" for p in prs),
        "merge_rate": len(merged) / (len(merged) + len(closed)) if merged or closed else 0,
        "add": sum(p["add"] for p in prs), "del": sum(p["del"] for p in prs),
        "files": sum(p["files"] for p in prs), "median_hours": median, "clock": clock,
        "per_month": per_month, "merged_30d": sum(1 for p in merged if p["merged"][:10] >= since),
        "last": parse_ts(last) if last else None, "reviews": h.get("reviews", 0),
    }


def summarize(h: dict) -> dict:
    created = date.fromisoformat(h["created"])
    today = date.fromisoformat(max(h["days"])) if h["days"] else date.today()
    series = []
    d = created
    while d <= today:
        series.append((d, h["days"].get(d.isoformat(), 0)))
        d += timedelta(days=1)
    counts = [n for _, n in series]

    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for i, n in enumerate(reversed(counts)):
        if n:
            current += 1
        elif i == 0:
            continue  # today may simply not have activity yet
        else:
            break

    months: dict[str, int] = defaultdict(int)
    weekday = [0] * 7  # mon..sun
    for d, n in series:
        months[d.strftime("%Y-%m")] += n
        weekday[d.weekday()] += n
    best_day = max(series, key=lambda x: x[1]) if series else (today, 0)
    best_month = max(months.items(), key=lambda kv: kv[1]) if months else ("", 0)
    total = sum(counts)
    active = sum(1 for n in counts if n)

    intel_start = date.fromisoformat(PROFILE["intel_start"])
    m_start, m_end = date.fromisoformat(PROFILE["mtech_start"]), date.fromisoformat(PROFILE["mtech_end"])
    semester = None
    if today <= m_end:  # aug-dec is the odd semester, jan-jul the even one
        semester = 2 * (today.year - m_start.year) + (1 if today.month >= 8 else 0) - (1 if m_start.month < 8 else 0)
        semester = max(1, min(semester, 4))
    langs = h.get("languages", [])
    lang_total = sum(b for _, _, b in langs) or 1
    return {
        "series": series, "today": today, "created": created, "total": total, "active": active,
        "longest": longest, "current": current, "months": dict(sorted(months.items())),
        "weekday": weekday, "best_day": best_day, "best_month": best_month,
        "per_active": total / active if active else 0, "repos": h.get("repos_contributed", 0),
        "last_30d": sum(n for d, n in series if d > today - timedelta(days=30)),
        "intel_days": (today - intel_start).days + 1, "intel_months": months_between(intel_start, today),
        "intel_start": intel_start, "semester": semester,
        "langs": [(n, c, b / lang_total) for n, c, b in langs],
        "pr": pr_summary(h, today),
        "updated": datetime.now(timezone.utc),
    }


def human(n: float) -> str:
    return f"{n / 1000:.1f}k" if n >= 10_000 else f"{n:,.0f}"


def duration(hours: float) -> str:
    if hours < 1:
        return f"{hours * 60:.0f}m"
    return f"{hours:.1f}h" if hours < 48 else f"{hours / 24:.1f}d"


def ago(ts: datetime | None, now: datetime) -> str:
    if not ts:
        return "—"
    s = (now - ts).total_seconds()
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= size:
            return f"{s // size:.0f}{unit} ago"
    return "just now"


# --------------------------------------------------------------------------- svg helpers

def css_base(t: dict) -> str:
    return f"""
text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}
.fg{{fill:{t['fg']}}}.mute{{fill:{t['mute']}}}.faint{{fill:{t['faint']}}}.acc{{fill:{t['acc']}}}
.card{{fill:{t['card']};stroke:{t['border']}}}.sep{{stroke:{t['border']};stroke-width:1}}
.r{{opacity:0;animation:rise .8s cubic-bezier(.2,.7,.2,1) both}}
.f{{opacity:0;animation:fade .8s ease both}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop .55s cubic-bezier(.2,.8,.3,1.3) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes pop{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:scale(1)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.r,.f,.pop,.ty0{{opacity:1!important}}}}
"""


def svg(w: int, h: int, t: dict, title: str, css: str, body: str, card: bool = True) -> str:
    bg = f'<rect class="card" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14"/>' if card else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<style>{css_base(t)}{css}</style>{bg}{body}</svg>')


def delay(s: float) -> str:
    return f'style="animation-delay:{s:.2f}s"'


def level(n: int, peak: int) -> int:
    if n <= 0:
        return 0
    return 1 + min(3, int(4 * math.sqrt(n / max(peak, 1))))


# --------------------------------------------------------------------------- header

def header(t: dict, s: dict) -> str:
    w, h = 900, 230
    pr = s["pr"]
    status = (f"day {s['intel_days']} at intel  ·  {pr['merged']} PRs merged  ·  "
              f"{s['total']:,} contributions  ·  last shipped {ago(pr['last'], s['updated'])}")
    cw = 10.6  # generous monospace advance at 17px so the cover always clears the text
    period = 4.2 * len(PROFILE["lines"])
    css = [f"""
.ty{{opacity:0;animation:show {period}s linear infinite both}}
.cover{{animation:type {period}s infinite both}}
.cursor{{fill:{t['acc']};animation:blink 1s steps(1) infinite}}
.trace{{fill:none;stroke:{t['trace']};stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
.pulse{{fill:none;stroke:{t['acc']};stroke-width:2.4;stroke-linecap:round;stroke-dasharray:18 600;
  stroke-dashoffset:618;animation:flow 3.6s cubic-bezier(.5,0,.5,1) infinite}}
.via{{fill:{t['card']};stroke:{t['acc2']};stroke-width:2}}
.die{{fill:{t['card']};stroke:{t['acc']};stroke-width:2}}
.core{{fill:none;stroke:{t['acc2']};stroke-width:1.2;stroke-dasharray:3 3}}
.pin{{fill:{t['acc2']}}}
.glow{{fill:{t['acc']};opacity:.08;transform-box:fill-box;transform-origin:center;animation:breathe 4s ease-in-out infinite}}
@keyframes flow{{to{{stroke-dashoffset:0}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes breathe{{50%{{opacity:.18;transform:scale(1.08)}}}}
.live{{fill:#3fb950;transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}}
@keyframes ping{{from{{opacity:.6;transform:scale(1)}}to{{opacity:0;transform:scale(2.6)}}}}
@keyframes show{{0%{{opacity:0}}.5%{{opacity:1}}30%{{opacity:1}}32%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.cover{{display:none}}.ty:not(.ty0){{display:none}}}}
"""]
    # typing cover: one keyframe set per line because widths differ
    lines = []
    for i, text in enumerate(PROFILE["lines"]):
        travel = len(text) * cw
        css.append(f"@keyframes type{i}{{0%{{transform:translateX(0);animation-timing-function:steps({len(text)})}}"
                   f"12%,100%{{transform:translateX({travel:.0f}px)}}}}")
        d = i * period / len(PROFILE["lines"])
        lines.append(
            f'<g class="ty ty{i}" style="animation-delay:{d + 1.4:.1f}s">'
            f'<text x="40" y="150" class="mono" font-size="17" fill="{t["acc"]}">{escape(text)}</text>'
            f'<g class="cover" style="animation-name:type{i};animation-delay:{d + 1.4:.1f}s">'
            f'<rect x="38" y="130" width="{travel + 12:.0f}" height="28" fill="{t["card"]}"/>'
            f'<rect class="cursor" x="40" y="135" width="9" height="19"/></g></g>'
        )

    # chip with circuit traces on the right
    cx, cy, half = 742, 112, 44
    pins, traces, pulses, vias = [], [], [], []
    rng = random.Random(7)
    offsets = [-30, -18, -6, 6, 18, 30]
    for side in ("l", "r", "t", "b"):
        for j, o in enumerate(offsets):
            if side == "l":
                px, py, dx, dy = cx - half, cy + o, -1, 0
            elif side == "r":
                px, py, dx, dy = cx + half, cy + o, 1, 0
            elif side == "t":
                px, py, dx, dy = cx + o, cy - half, 0, -1
            else:
                px, py, dx, dy = cx + o, cy + half, 0, 1
            pw, ph = (8, 3) if dx else (3, 8)
            pins.append(f'<rect class="pin" x="{px + dx * 4 - pw / 2:.0f}" y="{py + dy * 4 - ph / 2:.0f}" width="{pw}" height="{ph}" rx="1"/>')
            # trace: straight out, then a 45° jog, then straight again
            if dx:  # plenty of room left/right
                a, jog, c = rng.choice([14, 22, 30]), rng.choice([8, 14, 20]), rng.choice([18, 30, 44])
            else:  # top/bottom: only ~50px between the pins and the card edge
                a, jog, c = rng.choice([4, 8, 12]), rng.choice([6, 10]), rng.choice([6, 10, 14])
            b = rng.choice([-1, 1]) * jog * (1 if j % 2 else -1)
            x1, y1 = px + dx * (8 + a), py + dy * (8 + a)
            x2, y2 = x1 + dx * abs(b) + (b if dy else 0), y1 + dy * abs(b) + (b if dx else 0)
            x3, y3 = x2 + dx * c, y2 + dy * c
            if side == "l" and x3 < 600:
                x3 = 600
            if side == "t" and y3 < 14 or side == "b" and y3 > h - 14:
                continue
            path = f"M{px + dx * 8:.0f},{py + dy * 8:.0f} L{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f} L{x3:.0f},{y3:.0f}"
            traces.append(f'<path class="trace" d="{path}"/>')
            vias.append(f'<circle class="via" cx="{x3:.0f}" cy="{y3:.0f}" r="3.2"/>')
            if rng.random() < .55:
                pulses.append(f'<path class="pulse" d="{path}" style="animation-delay:{rng.uniform(0, 3.6):.2f}s"/>')
    chip = (
        f'<circle class="glow" cx="{cx}" cy="{cy}" r="{half + 26}"/>'
        + "".join(traces) + "".join(pulses) + "".join(vias) + "".join(pins)
        + f'<rect class="die" x="{cx - half}" y="{cy - half}" width="{2 * half}" height="{2 * half}" rx="10"/>'
        + f'<rect class="core" x="{cx - half + 10}" y="{cy - half + 10}" width="{2 * half - 20}" height="{2 * half - 20}" rx="5"/>'
        + f'<text x="{cx}" y="{cy + 2}" class="mono fg" font-size="22" font-weight="700" text-anchor="middle">AI</text>'
        + f'<text x="{cx}" y="{cy + 20}" class="mono faint" font-size="8.5" text-anchor="middle" letter-spacing="1">RB-2026</text>'
    )

    pills, px = "", 40 + len(PROFILE["prompt"]) * 8 + 14  # ~8px per char at 13px mono
    for i, label in enumerate(PROFILE["affiliations"]):
        pw = len(label) * 6.6 + 20
        pills += (f'<g class="r" {delay(.15 + i * .1)}><rect x="{px:.0f}" y="43" width="{pw:.0f}" height="21" rx="10.5" '
                  f'fill="none" stroke="{t["acc2"]}" stroke-width="1.2"/>'
                  f'<text x="{px + pw / 2:.0f}" y="58" class="mono acc" font-size="11" text-anchor="middle">{escape(label)}</text></g>')
        px += pw + 8
    body = (
        f'<text x="40" y="58" class="mono faint r" font-size="13" {delay(.05)}>{escape(PROFILE["prompt"])}</text>{pills}'
        f'<text x="40" y="104" class="fg r" font-size="38" font-weight="700" {delay(.25)}>{escape(PROFILE["name"])}</text>'
        f'<clipPath id="typeclip"><rect x="30" y="126" width="540" height="36"/></clipPath>'
        f'<g clip-path="url(#typeclip)">{"".join(lines)}</g>'
        f'<g class="r" {delay(.6)}><circle class="live" cx="45" cy="189" r="4"/><circle cx="45" cy="189" r="4" fill="#3fb950"/>'
        f'<text x="58" y="194" class="mute" font-size="13">{escape(status)}</text></g>'
        f'<g class="f" {delay(.4)}>{chip}</g>'
    )
    return svg(w, h, t, f"{PROFILE['name']} — {PROFILE['lines'][0]}", "".join(css), body)


# --------------------------------------------------------------------------- commit tree

def bezier(p0, p1, p2, p3, u):
    v = 1 - u
    return (v**3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u**3 * p3[0],
            v**3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u**3 * p3[1])


def ribbon(pts, w0, w1, fill) -> str:
    left, right, n = [], [], len(pts)
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(i - 1, 0)]
        bx, by = pts[min(i + 1, n - 1)]
        dx, dy = bx - ax, by - ay
        dist = math.hypot(dx, dy) or 1
        nx, ny = -dy / dist, dx / dist
        half = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x + nx * half, y + ny * half))
        right.append((x - nx * half, y - ny * half))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in left + right[::-1]) + "Z"
    tip = pts[-1]
    return f'<path d="{d}" fill="{fill}"/><circle cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" r="{w1 / 2:.1f}" fill="{fill}"/>'


def tree_units(s: dict) -> tuple[str, list[dict]]:
    """Limbs are months (twigs = weeks of that month). Long histories switch to
    quarters (twigs = months) so the crown stays readable."""
    by_day = dict(s["series"])
    months = list(s["months"])
    if len(months) <= 20:
        units = []
        for m in months:
            y, mo = map(int, m.split("-"))
            first = date(y, mo, 1)
            nxt = date(y + mo // 12, mo % 12 + 1, 1)
            twigs = []
            for k in range(0, (nxt - first).days, 7):
                chunk = [first + timedelta(days=k + j) for j in range(7) if k + j < (nxt - first).days]
                twigs.append(sum(by_day.get(d, 0) for d in chunk))
            units.append({"key": m, "label": first.strftime("%b").lower(), "total": s["months"][m],
                          "twigs": twigs, "season": SEASON_OF_MONTH[mo]})
        return "month", units
    quarters: dict[str, list[str]] = defaultdict(list)
    for m in months:
        y, mo = map(int, m.split("-"))
        quarters[f"{y}-Q{(mo - 1) // 3 + 1}"].append(m)
    units = []
    for q, ms in quarters.items():
        mid = int(ms[len(ms) // 2].split("-")[1])
        units.append({"key": q, "label": f"{q[2:4]}·{q[-2:].lower()}", "total": sum(s["months"][m] for m in ms),
                      "twigs": [s["months"][m] for m in ms], "season": SEASON_OF_MONTH[mid]})
    return "quarter", units


def tree(t: dict, s: dict) -> str:
    w, h = 900, 600
    ground, top, cx = 520, 120, w / 2
    unit, units = tree_units(s)
    n = max(len(units), 1)
    cmax = max([u["total"] for u in units] + [1])
    twig_max = max([x for u in units for x in u["twigs"]] + [1])

    def trunk_x(y):
        return cx + 9 * math.sin((ground - y) / 85)

    limbs, twigs, leaves, labels = [], [], [], []
    for i, u in enumerate(units):
        pos = i / (n - 1) if n > 1 else 0.5
        y0 = ground - 85 - pos * (ground - 85 - top - 40)
        side = -1 if i % 2 == 0 else 1
        r = math.log1p(u["total"]) / math.log1p(cmax)
        length = (48 + 170 * r) * (1.08 - 0.32 * pos) if u["total"] else 44
        rise = math.radians(22 + 22 * pos)
        p0 = (trunk_x(y0), y0)
        p3 = (p0[0] + side * length * math.cos(rise), p0[1] - length * math.sin(rise))
        p1 = (p0[0] + side * length * .38, p0[1] - length * .04)
        p2 = (p0[0] + side * length * .72, p3[1] + length * .18)
        pts = [bezier(p0, p1, p2, p3, k / 23) for k in range(24)]
        grow = 0.15 + i * 0.13
        origin = f"transform-origin:{p0[0]:.0f}px {p0[1]:.0f}px;animation-delay:{grow:.2f}s"

        parts = [ribbon(pts, 4 + 8 * r, 1.6, t["bark"])]
        rng = random.Random(u["key"])
        pal = t["leaves"][u["season"]]
        clusters = []
        nt = len(u["twigs"])
        for k, c in enumerate(u["twigs"]):
            uu = 0.38 + 0.5 * (k / max(nt - 1, 1))
            bx, by = bezier(p0, p1, p2, p3, uu)
            up = -1 if k % 2 == 0 else 1  # alternate above / below the limb
            ang = math.radians(rng.uniform(55, 80))
            tl = 14 + 12 * math.sqrt(c / twig_max) if c else 9
            ex, ey = bx + side * tl * math.cos(ang) * .55, by - up * tl * math.sin(ang) - (6 if up < 0 else 0)
            parts.append(f'<path d="M{bx:.1f},{by:.1f} Q{bx + side * 3:.1f},{(by + ey) / 2:.1f} {ex:.1f},{ey:.1f}" '
                         f'stroke="{t["bark"]}" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
            if c:
                clusters.append((ex, ey, c, grow + .45 + k * .07))
            else:
                parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="1.9" fill="{t["bark"]}"/>')
        if u["total"]:
            clusters.append((p3[0] + side * 4, p3[1] - 2, max(u["twigs"]) * 1.25, grow + .45 + nt * .07))
        limbs.append(f'<g class="limb" style="{origin}">{"".join(parts)}</g>')

        for ex, ey, c, dl in clusters:
            k = math.sqrt(min(c, twig_max * 1.25) / twig_max)
            count, spread = 6 + int(15 * k), 6 + 11 * k
            el = []
            for _ in range(count):
                a, rad = rng.uniform(0, 2 * math.pi), spread * math.sqrt(rng.random())
                lx, ly = ex + rad * math.cos(a), ey + rad * math.sin(a) * .8
                el.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{rng.uniform(3.6, 5.2):.1f}" ry="{rng.uniform(2.1, 2.9):.1f}" '
                          f'transform="rotate({rng.uniform(0, 180):.0f} {lx:.1f} {ly:.1f})" fill="{rng.choice(pal)}" opacity="{rng.uniform(.78, .97):.2f}"/>')
            sway = f"transform-origin:{ex:.0f}px {ey + spread:.0f}px;animation-delay:{rng.uniform(0, 4):.2f}s;animation-duration:{rng.uniform(5, 8):.1f}s"
            leaves.append(f'<g class="sway" style="{sway}"><g class="pop" {delay(dl)}>{"".join(el)}</g></g>')

        tx = p3[0] + side * 22  # clear of the tip's leaf cluster
        anchor = "start" if side > 0 else "end"
        labels.append(f'<g class="f" {delay(grow + .8)}><text x="{tx:.0f}" y="{p3[1] - 2:.0f}" class="mono mute" font-size="11" text-anchor="{anchor}">{u["label"]}</text>'
                      f'<text x="{tx:.0f}" y="{p3[1] + 11:.0f}" class="mono faint" font-size="10" text-anchor="{anchor}">{u["total"]}</text></g>')
        if i == n - 1:  # the newest limb is still growing
            labels.append(f'<circle class="bud" cx="{p3[0]:.1f}" cy="{p3[1]:.1f}" r="4"/><circle cx="{p3[0]:.1f}" cy="{p3[1]:.1f}" r="2.6" fill="{t["acc"]}"/>')

    trunk_pts = [(trunk_x(y), y) for y in [ground + 4 - k * (ground + 4 - top) / 29 for k in range(30)]]
    trunk = ribbon(trunk_pts, 30, 5, t["bark"])
    roots = []
    rr = random.Random(3)
    for dx in (-70, -40, -14, 18, 46, 78):
        ex = cx + dx + rr.uniform(-8, 8)
        roots.append(f'<path d="M{cx + dx * .12:.0f},{ground - 4} Q{cx + dx * .6:.0f},{ground + 2} {ex:.0f},{ground + 9}" '
                     f'stroke="{t["bark"]}" stroke-width="{3.5 - abs(dx) / 40:.1f}" fill="none" stroke-linecap="round"/>')

    leg_x = 210
    legend = []
    for season in ("winter", "spring", "summer", "autumn"):
        legend.append(f'<circle cx="{leg_x}" cy="{h - 28}" r="5" fill="{t["leaves"][season][0]}"/>'
                      f'<text x="{leg_x + 10}" y="{h - 24}" class="faint" font-size="11">{season}</text>')
        leg_x += 72
    legend.append(f'<circle cx="{leg_x + 4}" cy="{h - 28}" r="2" fill="{t["bark"]}"/>'
                  f'<text x="{leg_x + 12}" y="{h - 24}" class="faint" font-size="11">bare twig = quiet {"week" if unit == "month" else "month"}</text>')

    span = f'{s["created"].strftime("%b %Y").lower()} → {s["today"].strftime("%b %Y").lower()}'
    css = f"""
.limb{{transform-box:view-box;animation:grow 1s cubic-bezier(.2,.7,.2,1) both}}
.sway{{transform-box:view-box;animation:sway 6s ease-in-out infinite}}
.bud{{fill:{t['acc']};transform-box:fill-box;transform-origin:center;animation:bud 2.4s ease-out infinite}}
@keyframes grow{{from{{opacity:0;transform:scale(.15)}}to{{opacity:1;transform:scale(1)}}}}
@keyframes sway{{0%,100%{{transform:rotate(-1.6deg)}}50%{{transform:rotate(1.6deg)}}}}
@keyframes bud{{from{{opacity:.7;transform:scale(1)}}to{{opacity:0;transform:scale(3.2)}}}}
"""
    body = (
        f'<text x="28" y="40" class="fg r" font-size="16" font-weight="600">commit tree</text>'
        f'<text x="28" y="60" class="mute r" font-size="12" {delay(.1)}>one limb per {unit} · one leaf cluster per {"week" if unit == "month" else "month"} · newest at the crown</text>'
        f'<text x="{w - 28}" y="40" class="fg mono r" font-size="16" font-weight="600" text-anchor="end">{s["total"]:,}</text>'
        f'<text x="{w - 28}" y="60" class="mute r" font-size="12" text-anchor="end" {delay(.1)}>contributions · {span}</text>'
        f'<ellipse cx="{cx}" cy="{ground + 8}" rx="250" ry="13" fill="{t["ground"]}" opacity=".55"/>'
        f'<line x1="{cx - 300}" y1="{ground + 8}" x2="{cx + 300}" y2="{ground + 8}" class="sep"/>'
        + "".join(limbs) + "".join(roots) + trunk + "".join(leaves) + "".join(labels)
        + f'<g class="f" {delay(1.6)}>{"".join(legend)}</g>'
    )
    return svg(w, h, t, f"Commit tree: {s['total']} contributions, one limb per {unit}", css, body)


# --------------------------------------------------------------------------- activity heatmap

def activity(t: dict, s: dict) -> str:
    w, h = 900, 290
    today, created = s["today"], s["created"]
    by_day = dict(s["series"])
    start = today - timedelta(days=52 * 7 + (today.weekday() + 1) % 7)  # a Sunday, 53 columns
    days = [(start + timedelta(days=k)) for k in range((today - start).days + 1)]
    peak = max([by_day.get(d, 0) for d in days] + [1])
    size, gap = 12, 3
    x0, y0 = (w - (53 * (size + gap) - gap)) / 2, 138

    best_m, best_n = s["best_month"]
    best_label = datetime.strptime(best_m, "%Y-%m").strftime("%b").lower() if best_m else "—"
    items = [
        (f"{s['total']:,}", "contributions"),
        (f"{s['active']}", "active days"),
        (f"{s['longest']}d", "longest streak"),
        (f"{s['current']}d", "current streak"),
        (f"{best_label} · {best_n}", "busiest month"),
    ]
    cols = []
    colw = (w - 56) / len(items)
    for i, (v, label) in enumerate(items):
        x = 28 + i * colw
        cols.append(f'<g class="r" {delay(.1 + i * .08)}><text x="{x:.0f}" y="62" class="fg mono" font-size="26" font-weight="600">{escape(v)}</text>'
                    f'<text x="{x:.0f}" y="84" class="mute" font-size="12">{label}</text></g>')

    cells, months = [], []
    last_month = None
    for d in days:
        k = (d - start).days
        col, row = divmod(k, 7)
        x, y = x0 + col * (size + gap), y0 + row * (size + gap)
        n = by_day.get(d, 0)
        if d < created:
            cells.append(f'<rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="none" stroke="{t["levels"][0]}" stroke-width="1"/>')
        else:
            tip = f"<title>{d.isoformat()}: {n} contribution{'s' if n != 1 else ''}</title>"
            cells.append(f'<rect class="pop" x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="2.5" '
                         f'fill="{t["levels"][level(n, peak)]}" {delay(.4 + col * .02 + row * .015)}>{tip}</rect>')
        if d.day <= 7 and d.month != last_month and row == 0:
            last_month = d.month
            months.append(f'<text x="{x:.1f}" y="{y0 - 10}" class="faint f" font-size="10" {delay(.4)}>{d.strftime("%b").lower()}</text>')
    for r, lab in ((1, "mon"), (3, "wed"), (5, "fri")):
        months.append(f'<text x="{x0 - 8:.0f}" y="{y0 + r * (size + gap) + 9}" class="faint f" font-size="9" text-anchor="end" {delay(.4)}>{lab}</text>')

    lx = w - 28 - 5 * 15 - 62
    legend = [f'<text x="{lx}" y="{h - 20}" class="faint" font-size="10">less</text>']
    for i in range(5):
        legend.append(f'<rect x="{lx + 28 + i * 15}" y="{h - 30}" width="11" height="11" rx="2.5" fill="{t["levels"][i]}"/>')
    legend.append(f'<text x="{lx + 28 + 5 * 15 + 4}" y="{h - 20}" class="faint" font-size="10">more</text>')
    updated = datetime.now(timezone.utc).strftime("%b %d, %Y").lower()
    body = (
        "".join(cols)
        + f'<line class="sep f" x1="28" y1="104" x2="{w - 28}" y2="104" {delay(.3)}/>'
        + "".join(months) + "".join(cells)
        + f'<g class="f" {delay(1.4)}><text x="28" y="{h - 20}" class="faint" font-size="10">last 12 months · public + private work, counts only · updated {updated}</text>{"".join(legend)}</g>'
    )
    return svg(w, h, t, f"Activity: {s['total']} contributions, longest streak {s['longest']} days", "", body)


# --------------------------------------------------------------------------- stats

def stats(t: dict, s: dict) -> str:
    w, h = 900, 260
    css = f"""
.bar{{transform-box:fill-box;transform-origin:bottom;animation:up .9s cubic-bezier(.5,0,.2,1) both}}
@keyframes up{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
.dot{{fill:{t['acc']}}}
"""
    bd, bn = s["best_day"]
    this_month = s["months"].get(s["today"].strftime("%Y-%m"), 0)
    rows = [
        ("repos contributed to", f"{s['repos']}"),
        ("avg per active day", f"{s['per_active']:.1f}"),
        ("best day", f"{bn} · {bd.strftime('%b %d').lower()}"),
        ("this month", f"{this_month}"),
        ("member since", s["created"].strftime("%b %Y").lower()),
    ]
    left = [f'<text x="28" y="40" class="fg r" font-size="14" font-weight="600">at a glance</text>']
    for i, (label, v) in enumerate(rows):
        y = 78 + i * 34
        left.append(f'<g class="r" {delay(.15 + i * .07)}><circle class="dot" cx="33" cy="{y - 4}" r="3"/>'
                    f'<text x="46" y="{y}" class="mute" font-size="13">{label}</text>'
                    f'<text x="292" y="{y}" class="fg mono" font-size="13" font-weight="600" text-anchor="end">{escape(v)}</text></g>')

    # weekday rhythm
    wx0, wx1, base, topy = 340, 500, 206, 78
    wpeak = max(s["weekday"] + [1])
    names = "mtwtfss"
    bw = (wx1 - wx0) / 7
    mid = [f'<text x="{wx0}" y="40" class="fg r" font-size="14" font-weight="600">weekly rhythm</text>']
    for i, n in enumerate(s["weekday"]):
        bh = max(2, (base - topy) * n / wpeak)
        x = wx0 + i * bw + 3
        fill = t["levels"][4 if n == wpeak else 3 if i < 5 else 2]
        mid.append(f'<rect class="bar" x="{x:.1f}" y="{base - bh:.1f}" width="{bw - 6:.1f}" height="{bh:.1f}" rx="3" fill="{fill}" {delay(.3 + i * .06)}>'
                   f'<title>{n} contributions</title></rect>'
                   f'<text x="{x + (bw - 6) / 2:.1f}" y="{base + 18}" class="faint f" font-size="10" text-anchor="middle" {delay(.9)}>{names[i]}</text>')

    # contributions by month (up to the last 12)
    mx0, mx1 = 552, 872
    months = list(s["months"].items())[-12:]
    mpeak = max([n for _, n in months] + [1])
    mbw = (mx1 - mx0) / max(len(months), 1)
    right = [f'<text x="{mx0}" y="40" class="fg r" font-size="14" font-weight="600">by month</text>']
    for i, (m, n) in enumerate(months):
        bh = max(2, (base - topy) * n / mpeak)
        x = mx0 + i * mbw + 4
        bwid = mbw - 8
        fill = t["levels"][4 if n == mpeak else 3]
        right.append(f'<rect class="bar" x="{x:.1f}" y="{base - bh:.1f}" width="{bwid:.1f}" height="{bh:.1f}" rx="3" fill="{fill}" {delay(.4 + i * .06)}/>'
                     f'<text x="{x + bwid / 2:.1f}" y="{base - bh - 7:.1f}" class="mono mute f" font-size="10" text-anchor="middle" {delay(1.1)}>{n}</text>'
                     f'<text x="{x + bwid / 2:.1f}" y="{base + 18}" class="faint f" font-size="10" text-anchor="middle" {delay(.9)}>'
                     f'{datetime.strptime(m, "%Y-%m").strftime("%b").lower()}</text>')

    body = (
        "".join(left)
        + f'<line class="sep f" x1="316" y1="26" x2="316" y2="{h - 26}" {delay(.2)}/>'
        + f'<line class="sep f" x1="526" y1="26" x2="526" y2="{h - 26}" {delay(.2)}/>'
        + "".join(mid) + "".join(right)
    )
    return svg(w, h, t, f"GitHub stats: {s['total']} contributions across {s['repos']} repositories", css, body)


# --------------------------------------------------------------------------- shipping (pull requests)

def shipping(t: dict, s: dict) -> str:
    w, h = 900, 300
    pr = s["pr"]
    css = f"""
.bar{{transform-box:fill-box;transform-origin:bottom;animation:up .9s cubic-bezier(.5,0,.2,1) both}}
@keyframes up{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
"""
    items = [
        (f"{pr['merged']}", "PRs merged"),
        (f"{pr['merge_rate']:.0%}", "merge rate"),
        (f"+{human(pr['add'])}", f"lines added · −{human(pr['del'])}"),
        (duration(pr["median_hours"]), "median time to merge"),
        (f"{pr['reviews']}", "reviews given"),
    ]
    cols = []
    colw = (w - 56) / len(items)
    for i, (v, label) in enumerate(items):
        x = 28 + i * colw
        cols.append(f'<g class="r" {delay(.1 + i * .08)}><text x="{x:.0f}" y="62" class="fg mono" font-size="26" font-weight="600">{escape(v)}</text>'
                    f'<text x="{x:.0f}" y="84" class="mute" font-size="12">{escape(label)}</text></g>')

    base, topy = 238, 150
    # merged per month since joining
    lx0, lx1 = 28, 420
    months, d = [], s["intel_start"].replace(day=1)
    while d <= s["today"]:
        months.append(d.strftime("%Y-%m"))
        d = date(d.year + d.month // 12, d.month % 12 + 1, 1)
    months = months[-12:]
    peak = max([pr["per_month"].get(m, 0) for m in months] + [1])
    bw = (lx1 - lx0) / max(len(months), 1)
    left = [f'<text x="{lx0}" y="132" class="fg r" font-size="14" font-weight="600" {delay(.3)}>merged per month</text>']
    for i, m in enumerate(months):
        n = pr["per_month"].get(m, 0)
        bh = max(2, (base - topy) * n / peak)
        x = lx0 + i * bw + 4
        left.append(f'<rect class="bar" x="{x:.1f}" y="{base - bh:.1f}" width="{bw - 8:.1f}" height="{bh:.1f}" rx="3" fill="{t["levels"][4 if n == peak else 3]}" {delay(.5 + i * .06)}/>'
                    f'<text x="{x + (bw - 8) / 2:.1f}" y="{base - bh - 6:.1f}" class="mono mute f" font-size="10" text-anchor="middle" {delay(1.1)}>{n}</text>'
                    f'<text x="{x + (bw - 8) / 2:.1f}" y="{base + 16}" class="faint f" font-size="10" text-anchor="middle" {delay(.9)}>'
                    f'{datetime.strptime(m, "%Y-%m").strftime("%b").lower()}</text>')

    # PR open times on a 24h clock (local time)
    rx0, rx1 = 470, 872
    clock = pr["clock"]
    cpeak = max(clock + [1])
    peak_hour = clock.index(cpeak)
    cw = (rx1 - rx0) / 24
    sign = "+" if PROFILE["utc_offset_hours"] >= 0 else "−"
    tz = f"utc{sign}{abs(PROFILE['utc_offset_hours']):g}"
    right = [f'<text x="{rx0}" y="132" class="fg r" font-size="14" font-weight="600" {delay(.3)}>when I open PRs</text>'
             f'<text x="{rx1}" y="132" class="faint r" font-size="11" text-anchor="end" {delay(.3)}>peak {peak_hour:02d}:00 · {tz}</text>']
    for hr, n in enumerate(clock):
        bh = max(2, (base - topy) * n / cpeak)
        x = rx0 + hr * cw + 1.5
        right.append(f'<rect class="bar" x="{x:.1f}" y="{base - bh:.1f}" width="{cw - 3:.1f}" height="{bh:.1f}" rx="2" '
                     f'fill="{t["levels"][4 if hr == peak_hour else 3 if n else 0]}" {delay(.5 + hr * .03)}><title>{hr:02d}:00 · {n} PRs</title></rect>')
        if hr % 6 == 0 or hr == 23:
            right.append(f'<text x="{x + (cw - 3) / 2:.1f}" y="{base + 16}" class="faint f" font-size="10" text-anchor="middle" {delay(.9)}>{hr:02d}</text>')

    foot = (f"{pr['opened']} opened · {pr['open']} open now · {pr['files']:,} files touched · "
            f"{pr['merged_30d']} merged in the last 30 days · private repos, aggregates only")
    body = (
        "".join(cols)
        + f'<line class="sep f" x1="28" y1="104" x2="{w - 28}" y2="104" {delay(.3)}/>'
        + f'<line class="sep f" x1="445" y1="118" x2="445" y2="{base + 18}" {delay(.3)}/>'
        + "".join(left) + "".join(right)
        + f'<text x="28" y="{h - 18}" class="faint f" font-size="10" {delay(1.4)}>{escape(foot)}</text>'
    )
    return svg(w, h, t, f"Pull requests: {pr['merged']} merged, {pr['merge_rate']:.0%} merge rate", css, body)


# --------------------------------------------------------------------------- languages

def languages(t: dict, s: dict) -> str:
    w, h = 900, 130
    top = list(s["langs"][:6])
    rest = sum(share for _, _, share in s["langs"][6:])
    if rest > 0.001:
        top.append(("other", t["faint"], rest))
    css = """
.seg{transform-box:fill-box;transform-origin:left;animation:grow 1s cubic-bezier(.6,0,.2,1) both}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
"""
    bx, bw = 28, w - 56
    segs, legend, x, lx = [], [], bx, bx
    for i, (name, color, share) in enumerate(top):
        sw = bw * share
        segs.append(f'<rect class="seg" x="{x:.2f}" y="52" width="{max(sw - 2, 1):.2f}" height="10" fill="{color}" {delay(.1 + i * .1)}/>')
        x += sw
        label = f"{name.lower()}  {share * 100:.1f}%"
        legend.append(f'<g class="r" {delay(.5 + i * .07)}><circle cx="{lx + 5}" cy="92" r="5" fill="{color}"/>'
                      f'<text x="{lx + 16}" y="96" class="mute" font-size="12">{escape(label)}</text></g>')
        lx += len(label) * 6.6 + 34
    body = (
        f'<text x="28" y="36" class="fg r" font-size="14" font-weight="600">languages</text>'
        f'<text x="{w - 28}" y="36" class="faint r" font-size="11" text-anchor="end">by code size across the {s["repos"]} repos I contribute to</text>'
        f'<clipPath id="lc"><rect x="{bx}" y="52" width="{bw}" height="10" rx="5"/></clipPath>'
        f'<g clip-path="url(#lc)">{"".join(segs)}</g>' + "".join(legend)
    )
    return svg(w, h, t, "Languages: " + ", ".join(n for n, _, _ in top), css, body)


# --------------------------------------------------------------------------- readme

def readme_blocks(s: dict) -> dict[str, str]:
    pr, today = s["pr"], s["today"]
    sem = f"semester {s['semester']} of 4" if s["semester"] else "graduated"
    about = [
        f"- 🔭 **Now:** Graduate Intern at **Intel**, Bengaluru · **day {s['intel_days']}** "
        f"({s['intel_months']} months in). I build agentic AI tooling and automated validation for ChromeOS firmware.",
        f"- 🎓 **Studying:** M.Tech in **Artificial Intelligence** at **IIT Patna** · {sem}.",
        f"- 🔥 **Last 30 days:** {s['last_30d']} contributions · {pr['merged_30d']} PRs merged · "
        f"current streak {s['current']} day{'s' if s['current'] != 1 else ''}.",
    ] + [f"- {line}" for line in PROFILE["about"]]
    numbers = (f"<b>{pr['merged']} pull requests merged</b> ({pr['opened']} opened, {pr['merge_rate']:.0%} merge rate) "
               f"across <b>{s['repos']} repositories</b> in {s['intel_months']} months.<br>"
               f"<b>+{pr['add']:,} / −{pr['del']:,}</b> lines over {pr['files']:,} files · "
               f"<b>{pr['reviews']}</b> code reviews given · median merge in {duration(pr['median_hours'])}.")
    journey = ["| When | Where | What |", "|---|---|---|"]
    for row in PROFILE["journey"]:
        start = date.fromisoformat(row["start"])
        end = date.fromisoformat(row["end"]) if row.get("end") else None
        if end and end < today:
            when = f"{start:%b %Y} – {end:%b %Y}"
        else:
            span = months_between(start, today)
            when = f"**{start:%b %Y} – now** · {span // 12}y {span % 12}m" if span >= 12 else f"**{start:%b %Y} – now** · {span}m"
        journey.append(f"| {when} | {row['where']} | {row['what']} |")
    return {
        "ABOUT": "\n".join(about),
        "NUMBERS": numbers,
        "TREE:SUMMARY": (f"<strong>{s['total']:,} contributions</strong> · {len(s['months'])} months · "
                         f"{s['active']} active days · longest streak {s['longest']} days<br>"
                         f"<sub>regrown daily by GitHub Actions from my contribution calendar</sub>"),
        "JOURNEY": "\n".join(journey),
        "UPDATED": f"last refreshed {s['updated']:%b %d, %Y · %H:%M} UTC",
    }


MARKDOWN_BLOCKS = {"ABOUT", "JOURNEY"}


def update_readme(s: dict) -> None:
    if not README.exists():
        return
    text = README.read_text()
    for key, content in readme_blocks(s).items():
        pattern = rf"(<!-- {re.escape(key)}:START -->).*?(<!-- {re.escape(key)}:END -->)"
        if not re.search(pattern, text, flags=re.S):
            warn(f"README has no {key} marker block; skipped")
            continue
        pad = "\n\n" if key in MARKDOWN_BLOCKS else "\n"  # blank lines keep lists/tables intact
        text = re.sub(pattern, lambda m: f"{m.group(1)}{pad}{content}{pad}{m.group(2)}", text, flags=re.S)
    README.write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--offline", action="store_true", help="render from data/history.json without fetching")
    args = ap.parse_args()

    history = load_history()
    if not args.offline:
        history = merge(history, fetch(PROFILE["login"]))
        HISTORY.parent.mkdir(parents=True, exist_ok=True)
        HISTORY.write_text(json.dumps(history, indent=1) + "\n")
    if not history.get("days"):
        sys.exit("No history yet: run without --offline first.")

    s = summarize(history)
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, render in (("header", header), ("tree", tree), ("activity", activity), ("stats", stats),
                         ("shipping", shipping), ("languages", languages)):
        for theme, t in THEMES.items():
            (ASSETS / f"{name}-{theme}.svg").write_text(render(t, s))
    update_readme(s)
    print(f"{s['total']} contributions · {s['pr']['merged']} PRs merged · day {s['intel_days']} at Intel → {ASSETS}")


if __name__ == "__main__":
    main()
