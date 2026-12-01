#!/usr/bin/env python3
"""Render a self-contained, locally generated GitHub profile README and SVG cards."""

import html
import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "profile"
CARDS = PROFILE / "cards"
STATIC = os.environ.get("STATIC") == "1"
PALETTE = {
    "bg": "#0F1012",
    "border": "#26292E",
    "text": "#F3EEE6",
    "muted": "#A29C94",
    "orange": "#FF8A3D",
    "butter": "#FFD45C",
    "sage": "#8FD694",
    "blush": "#FF9EB1",
}


def esc(value):
    return html.escape(str(value), quote=True)


def read_data():
    with (PROFILE / "data.json").open(encoding="utf-8") as source:
        data = json.load(source)
    if data["profile"]["username"] != "bhavesh1411-cyber":
        raise ValueError("The cached profile data is for an unexpected account.")
    return data


def read_icons():
    with (PROFILE / "icons.json").open(encoding="utf-8") as source:
        return json.load(source)


def read_contributions():
    with (PROFILE / "cache" / "contributions.json").open(encoding="utf-8") as source:
        calendar = json.load(source)
    days = calendar["days"]
    if sum(day["count"] for day in days.values()) != calendar["total_last_year"]:
        raise ValueError("Contribution daily counts do not match the cached yearly total.")
    if len(days) < 350:
        raise ValueError("The cached contribution calendar is incomplete.")
    return calendar


def contribution_metrics(calendar):
    days = calendar["days"]
    dates = sorted(date.fromisoformat(day) for day in days)
    streak = 0
    longest = 0
    longest_start = longest_end = None
    run_start = None
    previous = None
    for day in dates:
        count = days[day.isoformat()]["count"]
        if count:
            if previous is None or day != previous + timedelta(days=1):
                run_start = day
                streak = 0
            streak += 1
            if streak > longest:
                longest = streak
                longest_start, longest_end = run_start, day
            previous = day
        else:
            streak = 0
            previous = None

    latest = dates[-1]
    current = 0
    cursor = latest
    while days.get(cursor.isoformat(), {}).get("count", 0):
        current += 1
        cursor -= timedelta(days=1)

    recent_start = latest - timedelta(days=59)
    recent = [
        (day, days[day.isoformat()]["count"], days[day.isoformat()]["level"])
        for day in dates
        if recent_start <= day <= latest
    ]
    peak_day, peak_count, _ = max(recent, key=lambda item: (item[1], item[0]))
    return {
        "first_date": dates[0],
        "latest_date": latest,
        "current_streak": current,
        "longest_streak": longest,
        "longest_start": longest_start,
        "longest_end": longest_end,
        "recent": recent,
        "recent_total": sum(item[1] for item in recent),
        "recent_start": recent_start,
        "recent_peak_date": peak_day,
        "recent_peak_count": peak_count,
    }


def animation_styles():
    if STATIC:
        return """
      .pulse,.float,.sweep,.blink,.orbit,.cell,.rise,.tetris-crane { animation: none !important; }
      .cell { opacity: 1 !important; transform: none !important; }
      .rise { opacity: 1 !important; transform: none !important; }
"""
    return """
      @keyframes pulse { 50% { opacity: .48; } }
      @keyframes float { 50% { transform: translateY(-7px); } }
      @keyframes sweep { from { transform: translateX(-220px); } to { transform: translateX(900px); } }
      @keyframes blink { 50% { opacity: 0; } }
      @keyframes orbit { to { transform: rotate(360deg); } }
      @keyframes drop { 0%,5% { opacity: .08; transform: translateY(-28px); } 16% { opacity: 1; transform: translateY(3px); } 19% { transform: translateY(-2px); } 23%,74% { opacity: 1; transform: translateY(0); } 91%,100% { opacity: .08; transform: translateY(-18px); } }
      @keyframes rise { 0%,8% { opacity: .12; transform: scaleY(.06); } 32%,86% { opacity: 1; transform: scaleY(1); } 100% { opacity: .12; transform: scaleY(.06); } }
      @keyframes travel { to { transform: translateX(820px); } }
      .pulse { animation: pulse 2.4s ease-in-out infinite; }
      .float { animation: float 5s ease-in-out infinite; }
      .sweep { animation: sweep 6s ease-in-out infinite; }
      .blink { animation: blink 1s steps(2, start) infinite; }
      .orbit { transform-origin: 178px 190px; animation: orbit 28s linear infinite; }
      .cell { animation: drop 16s cubic-bezier(.2,.8,.2,1) infinite; }
      .rise { transform-box: fill-box; transform-origin: bottom; animation: rise 9s ease-in-out infinite; }
      .tetris-crane { animation: travel 8s ease-in-out infinite alternate; }
      @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation: none !important; transition: none !important; }
      }
"""


def shell(width, height, title, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">{esc(title)}</title>
  <desc id="desc">Bhavesh Gupta's GitHub profile card.</desc>
  <defs>
    <linearGradient id="wash" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{PALETTE['orange']}" stop-opacity=".18"/>
      <stop offset=".52" stop-color="{PALETTE['sage']}" stop-opacity=".08"/>
      <stop offset="1" stop-color="{PALETTE['bg']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
      <stop stop-color="{PALETTE['orange']}"/><stop offset="1" stop-color="{PALETTE['butter']}"/>
    </linearGradient>
    <clipPath id="card"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="22"/></clipPath>
  </defs>
  <style>
    text {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
    .title {{ fill: {PALETTE['text']}; font-size: 32px; font-weight: 750; letter-spacing: -.7px; }}
    .body {{ fill: {PALETTE['text']}; font-size: 19px; }}
    .small {{ fill: {PALETTE['muted']}; font-size: 15px; }}
    .label {{ fill: {PALETTE['muted']}; font-size: 12px; font-weight: 650; letter-spacing: 1.7px; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }}
    .accent {{ fill: {PALETTE['orange']}; }}
    .line {{ stroke: {PALETTE['border']}; }}
    {animation_styles()}
  </style>
  <g clip-path="url(#card)">
    <rect width="{width}" height="{height}" fill="{PALETTE['bg']}"/>
    <rect width="{width}" height="{height}" fill="url(#wash)"/>
    {body}
  </g>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="22" fill="none" stroke="{PALETTE['border']}" stroke-width="2"/>
</svg>
"""


def header(data, calendar):
    profile = data["profile"]
    stats = [
        ("PUBLIC REPOS", str(profile["public_repositories"])),
        ("FOLLOWERS", str(profile["followers"])),
        ("STARS", str(sum(project["stars"] for project in data["projects"]))),
        ("YEAR CONTRIBUTIONS", str(calendar["total_last_year"])),
    ]
    stat_svg = "".join(
        f'<g transform="translate({x} 310)"><text y="0" class="label">{label}</text><text y="39" class="title">{value}</text></g>'
        for x, (label, value) in zip((368, 520, 665, 815), stats)
    )
    body = f"""
    <circle cx="181" cy="190" r="118" fill="none" stroke="{PALETTE['border']}" stroke-width="2"/>
    <circle cx="181" cy="190" r="106" fill="none" stroke="url(#bar)" stroke-width="4" stroke-dasharray="485 181" class="orbit"/>
    <circle cx="181" cy="190" r="88" fill="#202226" stroke="{PALETTE['border']}" stroke-width="1"/>
    <text x="181" y="207" text-anchor="middle" fill="{PALETTE['text']}" font-size="54" font-weight="800" letter-spacing="-5">BG</text>
    <circle cx="247" cy="258" r="8" fill="{PALETTE['sage']}" stroke="{PALETTE['bg']}" stroke-width="4" class="pulse"/>
    <text x="368" y="64" class="label mono">~/github $ whoami</text>
    <text x="368" y="122" fill="{PALETTE['text']}" font-size="49" font-weight="800" letter-spacing="-1.7">Bhavesh Gupta</text>
    <text x="368" y="161" class="body">B.Tech CSE Student · Learning C</text>
    <text x="368" y="191" class="body">Building for the Web with AI</text>
    <rect x="368" y="222" width="9" height="23" rx="2" fill="{PALETTE['orange']}" class="blink"/>
    <text x="393" y="240" class="small">UPES  ·  2026–2030  ·  currently learning C</text>
    <line x1="368" y1="281" x2="1172" y2="281" class="line"/>
    {stat_svg}
    <text x="1000" y="296" class="label">LANGUAGES</text>
    <rect x="1000" y="316" width="172" height="7" rx="4" fill="{PALETTE['border']}"/>
    <rect x="1000" y="316" width="123" height="7" rx="4" fill="{PALETTE['orange']}"/>
    <text x="1000" y="349" class="small">C  ·  HTML</text>
    <text x="368" y="391" class="small mono">learning · building · shipping</text>
"""
    return shell(1280, 420, "Bhavesh Gupta — GitHub profile", body)


def about():
    rows = [
        ("Who are you?", "I’m Bhavesh — a B.Tech CSE student at UPES."),
        ("What are you learning?", "C programming, one concept and exercise at a time."),
        ("What do you like building?", "Web experiences with thoughtful details and AI-assisted workflows."),
        ("What’s in your GitHub?", "C practice repositories and an interactive café concept."),
        ("How can I reach you?", "GitHub, LinkedIn, LeetCode, or email — links below."),
    ]
    bits = ['<text x="48" y="58" class="label mono">A LITTLE ABOUT ME  /  CHAT.LOG</text>']
    y = 110
    for index, (question, answer) in enumerate(rows):
        bits.append(f'<rect x="48" y="{y}" width="390" height="45" rx="15" fill="#202226"/>')
        bits.append(f'<text x="68" y="{y + 29}" class="body" font-size="17">{esc(question)}</text>')
        bits.append(f'<rect x="440" y="{y + 54}" width="790" height="50" rx="15" fill="{PALETTE["orange"]}"/>')
        bits.append(f'<text x="462" y="{y + 86}" fill="{PALETTE["bg"]}" font-size="17" font-weight="600">{esc(answer)}</text>')
        y += 118
    bits.append(f'<circle cx="70" cy="696" r="4" fill="{PALETTE["muted"]}"/><circle cx="86" cy="696" r="4" fill="{PALETTE["muted"]}"/><circle cx="102" cy="696" r="4" fill="{PALETTE["muted"]}" class="pulse"/>')
    return shell(1280, 730, "About Bhavesh — a chat", "".join(bits))


def tech_stack(data, icons):
    languages = sorted({language for project in data["projects"] for language in project["languages"]})
    nodes = []
    palette = [PALETTE["sage"], PALETTE["orange"], PALETTE["butter"], PALETTE["blush"]]
    center_x, center_y = 640, 280
    positions = [(390, 240), (640, 205), (890, 240), (515, 360), (765, 360)]
    for index, language in enumerate(languages):
        x, y = positions[index % len(positions)]
        icon = icons.get(language, {})
        color = icon.get("color", palette[index % len(palette)])
        glyph = icon.get("glyph", language)
        nodes.append(f'<g class="float" style="animation-delay:{index * -0.7}s"><circle cx="{x}" cy="{y}" r="55" fill="#24262A" stroke="{color}" stroke-width="2"/><circle cx="{x - 13}" cy="{y - 14}" r="8" fill="white" opacity=".32"/><text x="{x}" y="{y + 7}" text-anchor="middle" fill="{color}" font-size="25" font-weight="800">{esc(glyph)}</text><text x="{x}" y="{y + 83}" text-anchor="middle" class="small">{esc(language)}</text></g>')
    body = f"""
    <text x="48" y="58" class="label mono">TECH DETECTED FROM PUBLIC REPOSITORIES</text>
    <ellipse cx="{center_x}" cy="{center_y}" rx="420" ry="155" fill="none" stroke="{PALETTE['border']}" stroke-width="2" stroke-dasharray="9 10"/>
    {''.join(nodes)}
    <text x="640" y="500" text-anchor="middle" class="small">Only repository language data is shown here.</text>
    <text x="640" y="530" text-anchor="middle" class="label">C  ·  HTML</text>
"""
    return shell(1280, 570, "Technologies detected from public repositories", body)


def stats(data, calendar):
    profile = data["profile"]
    metrics = [
        ("PUBLIC REPOSITORIES", str(profile["public_repositories"]), PALETTE["orange"]),
        ("FOLLOWERS", str(profile["followers"]), PALETTE["sage"]),
        ("STARS ON FEATURED PROJECTS", str(sum(p["stars"] for p in data["projects"])), PALETTE["butter"]),
        ("CONTRIBUTIONS · LAST YEAR", f'{calendar["total_last_year"]:,}', PALETTE["blush"]),
    ]
    cells = []
    for index, (label, value, color) in enumerate(metrics):
        x = 56 + (index % 2) * 584
        y = 104 + (index // 2) * 150
        cells.append(f'<rect x="{x}" y="{y}" width="540" height="122" rx="18" fill="#17191C" stroke="{PALETTE["border"]}"/><rect x="{x}" y="{y}" width="6" height="122" rx="3" fill="{color}"/><text x="{x + 28}" y="{y + 41}" class="label">{label}</text><text x="{x + 28}" y="{y + 87}" fill="{PALETTE["text"]}" font-size="34" font-weight="750">{esc(value)}</text>')
    latest = max(calendar["days"])
    snapshot = date.fromisoformat(latest).strftime("%b %d, %Y").upper()
    body = f'<text x="56" y="58" class="label mono">PUBLIC PROFILE SNAPSHOT  /  AS OF {snapshot}</text>' + "".join(cells)
    return shell(1232, 420, "Public GitHub profile statistics", body)


def languages(data):
    totals = {}
    for project in data["projects"]:
        for language, size in project["languages"].items():
            totals[language] = totals.get(language, 0) + size
    colors = {"C": PALETTE["sage"], "HTML": PALETTE["orange"]}
    total = sum(totals.values())
    x = 92
    bar_width = 1096
    body = ['<text x="48" y="58" class="label mono">GITHUB LANGUAGE BYTE TOTALS  /  FEATURED NON-FORK REPOSITORIES</text>']
    body.append(f'<rect x="{x}" y="119" width="{bar_width}" height="28" rx="14" fill="{PALETTE["border"]}"/>')
    offset = 0
    for language, value in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        width = bar_width * value / total
        body.append(f'<rect x="{x + offset:.2f}" y="119" width="{width:.2f}" height="28" rx="14" fill="{colors.get(language, PALETTE["butter"])}"/>')
        percentage = value * 100 / total
        body.append(f'<circle cx="104" cy="{220 + offset}" r="7" fill="{colors.get(language, PALETTE["butter"])}"/><text x="126" y="{226 + offset}" class="body">{esc(language)}</text><text x="1190" y="{226 + offset}" text-anchor="end" fill="{PALETTE["text"]}" font-size="19" font-weight="700">{percentage:.1f}%</text><text x="126" y="{250 + offset}" class="small">{value:,} language bytes</text>')
        offset += 86
    body.append(f'<text x="48" y="403" class="small">Calculated from GitHub language byte totals; not contribution or activity statistics.</text>')
    return shell(1280, 440, "Language distribution in featured repositories", "".join(body))


def contribution_tetris(calendar, metrics):
    days = calendar["days"]
    left = 216
    top = 202
    step = 16
    colors = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C"]
    dates = sorted(date.fromisoformat(day) for day in days)
    start = dates[0]
    cells = []
    for index, day in enumerate(dates):
        item = days[day.isoformat()]
        column = (day - start).days // 7
        row = (day.weekday() + 1) % 7
        x, y = left + column * step, top + row * step
        level = item["level"]
        color = PALETTE["orange"] if level == 4 and item["count"] >= 30 else colors[level]
        today = day == metrics["latest_date"]
        stroke = PALETTE["butter"] if today else "none"
        title = f'{day.isoformat()} — {item["count"]} contributions'
        cells.append(
            f'<rect class="cell" style="animation-delay:{index * 0.007:.3f}s" x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}" stroke="{stroke}" stroke-width="2"><title>{title}</title></rect>'
        )

    month_labels = []
    seen_months = set()
    for day in dates:
        key = (day.year, day.month)
        if day.day == 1 and key not in seen_months:
            column = (day - start).days // 7
            month_labels.append(
                f'<text x="{left + column * step}" y="185" class="small">{day.strftime("%b")}</text>'
            )
            seen_months.add(key)
    weekdays = "".join(
        f'<text x="{left - 15}" y="{top + row * step + 11}" text-anchor="end" class="small">{label}</text>'
        for row, label in ((1, "M"), (3, "W"), (5, "F"))
    )
    latest_label = metrics["latest_date"].strftime("%b %d, %Y")
    body = f"""
    <text x="48" y="58" class="label mono">CONTRIBUTION TETRIS  /  PUBLIC GITHUB CALENDAR</text>
    <text x="48" y="94" class="title">{calendar["total_last_year"]:,} contributions in the last year</text>
    <text x="48" y="125" class="small">Daily counts from GitHub · snapshot through {latest_label}</text>
    <line x1="{left}" y1="174" x2="{left + 848}" y2="174" stroke="{PALETTE['border']}" stroke-width="5" stroke-linecap="round"/>
    <g class="tetris-crane"><rect x="{left}" y="166" width="38" height="15" rx="4" fill="{PALETTE['orange']}"/><line x1="{left + 19}" y1="181" x2="{left + 19}" y2="198" stroke="{PALETTE['butter']}" stroke-width="2"/><path d="M {left + 12} 198 q 7 11 14 0" fill="none" stroke="{PALETTE['butter']}" stroke-width="2"/></g>
    {''.join(month_labels)}
    {weekdays}
    {''.join(cells)}
    <rect x="{left}" y="{top}" width="848" height="112" fill="url(#bar)" opacity=".07" class="sweep"/>
    <text x="48" y="365" class="small">Less</text>
    <rect x="92" y="353" width="14" height="14" rx="3" fill="#1C1E22"/><rect x="112" y="353" width="14" height="14" rx="3" fill="#2E4429"/><rect x="132" y="353" width="14" height="14" rx="3" fill="#4C7A38"/><rect x="152" y="353" width="14" height="14" rx="3" fill="#8FD694"/><rect x="172" y="353" width="14" height="14" rx="3" fill="#FFD45C"/><rect x="192" y="353" width="14" height="14" rx="3" fill="{PALETTE['orange']}"/>
    <text x="214" y="365" class="small">More</text>
    <circle cx="921" cy="360" r="6" fill="{PALETTE['butter']}"/><text x="936" y="365" class="small">Today · {latest_label}</text>
    <text x="48" y="415" class="label">REAL DAILY CONTRIBUTIONS · NO ESTIMATES</text>
"""
    return shell(1280, 450, "Contribution Tetris using the public GitHub calendar", body)


def streak_card(calendar, metrics):
    longest_dates = ""
    if metrics["longest_start"] and metrics["longest_end"]:
        longest_dates = (
            f'{metrics["longest_start"].strftime("%b %d")} – '
            f'{metrics["longest_end"].strftime("%b %d, %Y")}'
        )
    cards = [
        ("CURRENT STREAK", f'{metrics["current_streak"]} days', "as of " + metrics["latest_date"].strftime("%b %d, %Y"), PALETTE["orange"]),
        ("LONGEST STREAK", f'{metrics["longest_streak"]} days', longest_dates, PALETTE["butter"]),
        ("TOTAL · LAST YEAR", f'{calendar["total_last_year"]:,}', "public GitHub calendar", PALETTE["sage"]),
    ]
    items = []
    for index, (label, value, detail, color) in enumerate(cards):
        x = 56 + index * 392
        items.append(f'<rect x="{x}" y="105" width="360" height="135" rx="18" fill="#17191C" stroke="{PALETTE["border"]}"/><text x="{x + 24}" y="140" class="label">{label}</text><text x="{x + 24}" y="190" fill="{color}" font-size="32" font-weight="760">{esc(value)}</text><text x="{x + 24}" y="220" class="small">{esc(detail)}</text>')
    body = '<text x="48" y="58" class="label mono">STREAKS CALCULATED FROM DAILY CONTRIBUTIONS</text>' + "".join(items)
    return shell(1280, 285, "Contribution streaks calculated from the public GitHub calendar", body)


def activity_card(metrics):
    recent = metrics["recent"]
    left = 100
    baseline = 330
    step = 18
    max_count = max((item[1] for item in recent), default=0) or 1
    bars = []
    for index, (day, count, level) in enumerate(recent):
        height = 5 if count == 0 else 8 + int(84 * (count / max_count) ** 0.5)
        x = left + index * step
        y = baseline - height
        color = "#2E4429" if count == 0 else (
            PALETTE["orange"] if count >= 30 else
            PALETTE["butter"] if count >= 10 else
            PALETTE["sage"] if count >= 4 else "#4C7A38"
        )
        bars.append(f'<g class="rise" style="animation-delay:{index * 0.035:.3f}s"><rect x="{x}" y="{y}" width="12" height="{height}" rx="4" fill="{color}"><title>{day.isoformat()} — {count} contributions</title></rect><path d="M{x} {y} l5 -4 h12 l-5 4z" fill="{PALETTE["text"]}" opacity=".28"/></g>')
    start_label = metrics["recent_start"].strftime("%b %d")
    end_label = metrics["latest_date"].strftime("%b %d, %Y")
    peak_label = metrics["recent_peak_date"].strftime("%b %d")
    peak_x = left + (metrics["recent_peak_date"] - metrics["recent_start"]).days * step + 6
    body = f"""
    <text x="48" y="58" class="label mono">RECENT CONTRIBUTION ACTIVITY  /  LAST 60 DAYS</text>
    <text x="48" y="105" class="title">{metrics["recent_total"]:,} contributions</text>
    <text x="1168" y="100" text-anchor="end" class="small">{start_label} — {end_label}</text>
    <line x1="84" y1="{baseline}" x2="1190" y2="{baseline}" stroke="{PALETTE['border']}" stroke-width="2"/>
    {''.join(bars)}
    <line x1="{peak_x}" y1="152" x2="{peak_x}" y2="{baseline + 6}" stroke="{PALETTE['orange']}" stroke-width="1" stroke-dasharray="4 5" opacity=".8"/>
    <rect x="{max(84, min(1000, peak_x - 8))}" y="132" width="185" height="35" rx="12" fill="{PALETTE['orange']}"/>
    <text x="{max(94, min(1010, peak_x + 2))}" y="155" fill="{PALETTE['bg']}" font-size="14" font-weight="750">PEAK {metrics["recent_peak_count"]} · {peak_label}</text>
    <text x="48" y="392" class="small">Bar height reflects daily contribution count; tooltips show exact dates and counts.</text>
"""
    return shell(1280, 430, "Recent GitHub contribution activity", body)


def project_card(project, index):
    accents = [PALETTE["orange"], PALETTE["blush"], PALETTE["sage"], PALETTE["butter"]]
    color = accents[index % len(accents)]
    language = esc(project["language"] or "Repository")
    stars = project["stars"]
    forks = project["forks"]
    description = []
    current_line = ""
    for word in project["description"].split():
        candidate = (current_line + " " + word).strip()
        if len(candidate) > 58 and current_line:
            description.append(current_line)
            current_line = word
        else:
            current_line = candidate
    if current_line:
        description.append(current_line)
    description_svg = "".join(
        f'<tspan x="30" dy="{0 if line_index == 0 else 23}">{esc(line)}</tspan>'
        for line_index, line in enumerate(description)
    )
    body = f"""
    <rect x="30" y="28" width="82" height="28" rx="14" fill="{color}"/>
    <text x="71" y="47" text-anchor="middle" fill="{PALETTE['bg']}" font-size="12" font-weight="750">PUBLIC</text>
    <text x="30" y="105" fill="{PALETTE['text']}" font-size="30" font-weight="750">{esc(project['name'])}</text>
    <text x="30" y="143" class="body" font-size="15">{description_svg}</text>
    <rect x="30" y="216" width="86" height="31" rx="15" fill="#202226"/>
    <text x="73" y="237" text-anchor="middle" fill="{color}" font-size="13" font-weight="650">{language}</text>
    <text x="136" y="237" class="small">{stars} stars  ·  {forks} forks</text>
    <text x="30" y="282" class="label mono">OPEN REPOSITORY ↗</text>
"""
    return shell(620, 310, project["name"], body)


def leetcode(data):
    user = data["leetcode"]["username"]
    body = f"""
    <circle cx="1040" cy="200" r="155" fill="{PALETTE['butter']}" opacity=".07"/>
    <circle cx="1040" cy="200" r="108" fill="none" stroke="{PALETTE['butter']}" stroke-opacity=".22" stroke-width="2"/>
    <text x="56" y="58" class="label mono">PRACTICE  /  LEETCODE</text>
    <text x="56" y="145" fill="{PALETTE['text']}" font-size="44" font-weight="780">Bhavesh_Gupta14</text>
    <text x="56" y="190" class="body">Username and profile link only.</text>
    <text x="56" y="225" class="small">No solved counts or ranking displayed.</text>
    <text x="56" y="280" fill="{PALETTE['butter']}" font-size="16" font-weight="650">leetcode.com/u/{esc(user)}</text>
"""
    return shell(1280, 340, "LeetCode profile link", body)


def links(data, icons):
    entries = [
        ("GitHub", data["profile"]["url"]),
        ("LinkedIn", data["links"]["linkedin"]),
        ("LeetCode", data["leetcode"]["url"]),
        ("Email", "mailto:" + data["links"]["email"]),
    ]
    bits = ['<text x="48" y="58" class="label mono">FIND ME AROUND THE WEB</text>']
    for index, (label, url) in enumerate(entries):
        icon = icons[label]
        color = icon["color"]
        x = 48 + index * 300
        bits.append(f'<rect x="{x}" y="105" width="270" height="100" rx="18" fill="#17191C" stroke="{PALETTE["border"]}"/><circle cx="{x + 39}" cy="155" r="20" fill="{color}" opacity=".17"/><text x="{x + 39}" y="161" text-anchor="middle" fill="{color}" font-size="13" font-weight="750">{esc(icon["glyph"])}</text><text x="{x + 70}" y="160" fill="{PALETTE["text"]}" font-size="18" font-weight="650">{esc(label)}</text><text x="{x + 20}" y="235" fill="{PALETTE["muted"]}" font-size="12">{esc(url.replace("https://", "").replace("mailto:", ""))}</text>')
    return shell(1280, 280, "Verified contact and profile links", "".join(bits))


def footer():
    body = f"""
    <text x="640" y="66" text-anchor="middle" fill="{PALETTE['text']}" font-size="23" font-weight="600">Thanks for stopping by — let's build something that scales.</text>
    <rect x="1137" y="46" width="10" height="24" rx="2" fill="{PALETTE['orange']}" class="blink"/>
"""
    return shell(1280, 110, "Thanks for stopping by", body)


def readme(data):
    project_rows = []
    for start in range(0, len(data["projects"]), 2):
        pair = data["projects"][start:start + 2]
        imgs = [
            f'<td width="50%" align="center"><a href="{esc(p["url"])}"><img src="./profile/cards/project-{start + offset + 1}.svg" width="100%" alt="Open {esc(p["name"])} repository"></a></td>'
            for offset, p in enumerate(pair)
        ]
        if len(imgs) == 1:
            imgs.append('<td width="50%"></td>')
        project_rows.append("<tr>" + "".join(imgs) + "</tr>")
    contact_links = " · ".join(
        f'<a href="{esc(url)}">{esc(label)}</a>'
        for label, url in (
            ("GitHub", data["profile"]["url"]),
            ("LinkedIn", data["links"]["linkedin"]),
            ("LeetCode", data["leetcode"]["url"]),
            ("Email", "mailto:" + data["links"]["email"]),
        )
    )
    return f"""<div align="center">
  <img src="./profile/cards/header.svg" width="100%" alt="Bhavesh Gupta — B.Tech CSE student, learning C and building for the Web with AI">
</div>

<div align="center">
  <img src="./profile/cards/about.svg" width="100%" alt="A chat-style introduction to Bhavesh's studies, learning goals and projects">
</div>

<div align="center">
  <img src="./profile/cards/tech-stack.svg" width="100%" alt="C and HTML detected in public repositories">
</div>

<table>
  <tr>
    <td width="50%"><img src="./profile/cards/stats.svg" width="100%" alt="Public GitHub profile: {data["profile"]["public_repositories"]} repositories, {data["profile"]["followers"]} followers, and verified contributions"></td>
    <td width="50%"><img src="./profile/cards/languages.svg" width="100%" alt="Language byte distribution across featured repositories: C and HTML"></td>
  </tr>
</table>

<div align="center">
  <img src="./profile/cards/contribution-tetris.svg" width="100%" alt="Animated calendar built from real GitHub contribution counts over the last year">
  <img src="./profile/cards/streak.svg" width="100%" alt="Current and longest contribution streaks calculated from the public GitHub calendar">
  <img src="./profile/cards/activity.svg" width="100%" alt="Daily GitHub contributions across the latest 60 days, with exact date and count tooltips">
</div>

<div align="center">
  <h2>Selected work</h2>
</div>

<table>
  {''.join(project_rows)}
</table>

<div align="center">
  <a href="{esc(data["leetcode"]["url"])}"><img src="./profile/cards/leetcode.svg" width="100%" alt="LeetCode profile for Bhavesh Gupta, username Bhavesh_Gupta14; no unverified statistics shown"></a>
  <img src="./profile/cards/links.svg" width="100%" alt="GitHub, LinkedIn, LeetCode, and email links">
  <p>{contact_links}</p>
  <img src="./profile/cards/footer.svg" width="100%" alt="Thanks for stopping by — let's build something that scales">
</div>
"""


def main():
    data = read_data()
    icons = read_icons()
    calendar = read_contributions()
    metrics = contribution_metrics(calendar)
    CARDS.mkdir(parents=True, exist_ok=True)
    outputs = {
        "header.svg": header(data, calendar),
        "about.svg": about(),
        "tech-stack.svg": tech_stack(data, icons),
        "stats.svg": stats(data, calendar),
        "languages.svg": languages(data),
        "contribution-tetris.svg": contribution_tetris(calendar, metrics),
        "streak.svg": streak_card(calendar, metrics),
        "activity.svg": activity_card(metrics),
        "leetcode.svg": leetcode(data),
        "links.svg": links(data, icons),
        "footer.svg": footer(),
    }
    for index, project in enumerate(data["projects"], start=1):
        outputs[f"project-{index}.svg"] = project_card(project, index - 1)
    for filename, content in outputs.items():
        (CARDS / filename).write_text(content, encoding="utf-8", newline="\n")
    (ROOT / "README.md").write_text(readme(data), encoding="utf-8", newline="\n")
    mode = "STATIC" if STATIC else "animated"
    print(f"Rendered {len(outputs)} SVG cards and README.md ({mode} mode).")


if __name__ == "__main__":
    main()
