#!/usr/bin/env python3
"""Generate the Light and Dark pixel RPG HUD assets for this profile."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import TypedDict
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "assets"
AVATAR_SOURCE = OUT_DIR / "avatar-source.jpg"
USERNAME = "thevishessh"
DISPLAY_NAME = "Vishesh Srivastava"
PUBLIC_REPOS = 11
FOLLOWERS = 6
SELECTED_LANGUAGES = 6
FONT_MONO = "monospace"
FONT_SANS = "Arial, Helvetica, sans-serif"


class Project(TypedDict):
    slug: str
    name: str
    tag: str
    description: tuple[str, str]
    stack: str
    stars: int
    forks: int
    icon: str


PALETTES = {
    "light": {
        "bg": "#F6F2E4",
        "surface": "#FFFDF6",
        "ink": "#1B1E2E",
        "sub": "#434963",
        "muted": "#6F7591",
        "border": "#1B1E2E",
        "borderSoft": "#D5CEBA",
        "accent": "#D97706",
        "accentFg": "#FFFFFF",
        "secondary": "#DC2626",
        "tertiary": "#15803D",
        "highlight": "#2563EB",
        "patternBg": "#EAE4D1",
    },
    "dark": {
        "bg": "#121524",
        "surface": "#191E33",
        "ink": "#F6F4EA",
        "sub": "#B8C0DC",
        "muted": "#A0AAC7",
        "border": "#EAB308",
        "borderSoft": "#414B6D",
        "accent": "#FACC15",
        "accentFg": "#121524",
        "secondary": "#F87171",
        "tertiary": "#4ADE80",
        "highlight": "#38BDF8",
        "patternBg": "#1E2540",
    },
}

ICONS = {
    "meetique": [
        "............",
        "..AAAAAAAA..",
        ".ABBBBBBBBA.",
        ".AB.CC.CCBA.",
        ".AB.CC.CCBA.",
        ".ABBBBBBBBA.",
        ".AB.DD.DDBA.",
        ".AB.DD.DDBA.",
        ".ABBBBBBBBA.",
        ".AB.CC.CCBA.",
        "..AAAAAAAA..",
        "............",
    ],
    "dashboard": [
        "............",
        ".AAAAAAAAAA.",
        ".ABBBBBBBBA.",
        ".AB.CC.BBBA.",
        ".AB.CC.BBBA.",
        ".AB.CC.DDBA.",
        ".AB.CC.DDBA.",
        ".AB.DD.DDBA.",
        ".AB.DD.DDBA.",
        ".ABBBBBBBBA.",
        "..AAAAAAAA..",
        "............",
    ],
    "portfolio": [
        "............",
        ".....AA.....",
        "....ABBA....",
        "...ABCCBA...",
        "..ABCCCCBA..",
        ".ABCCCCCCBA.",
        "ABCCCCCCCCBA",
        ".ABCCCCCCBA.",
        "..ABCCCCBA..",
        "...ABCCBA...",
        "....ABBA....",
        ".....AA.....",
    ],
    "inboox": [
        "............",
        ".AAAAAAAAAA.",
        ".ABBBBBBBBA.",
        ".ABACCCCCBA.",
        ".ABBAAAABBA.",
        ".ABBBABBBBA.",
        ".ABBBABBBBA.",
        ".ABBAAAABBA.",
        ".ABACCCCCBA.",
        ".ABBBBBBBBA.",
        ".AAAAAAAAAA.",
        "............",
    ],
}

PROJECTS: list[Project] = [
    {
        "slug": "meetique",
        "name": "Meetique",
        "tag": "CAMPUS MEETINGS",
        "description": ("Campus staff meeting booking", "and QR visitor check-in."),
        "stack": "TypeScript · PostgreSQL",
        "stars": 0,
        "forks": 0,
        "icon": "meetique",
    },
    {
        "slug": "dashboard",
        "name": "DashBoard",
        "tag": "REGISTRAR TOOLS",
        "description": ("Student records and registrar", "workflows in a web dashboard."),
        "stack": "Next.js · TypeScript · SQL",
        "stars": 0,
        "forks": 0,
        "icon": "dashboard",
    },
    {
        "slug": "portfolio",
        "name": "Portfolio",
        "tag": "PERSONAL SITE",
        "description": ("A responsive personal portfolio", "for skills, projects, and experience."),
        "stack": "TypeScript · React · CSS",
        "stars": 0,
        "forks": 0,
        "icon": "portfolio",
    },
    {
        "slug": "inboox",
        "name": "Inboox-AI",
        "tag": "AI EMAIL",
        "description": ("Context-aware email replies", "with tone controls and history."),
        "stack": "Next.js · Spring Boot · Java",
        "stars": 0,
        "forks": 1,
        "icon": "inboox",
    },
]
SELECTED_PROJECTS = len(PROJECTS)
SELECTED_STARS = sum(project["stars"] for project in PROJECTS)
SELECTED_FORKS = sum(project["forks"] for project in PROJECTS)


def pixel_grid(
    rows: list[str], ox: int, oy: int, cell: int, cmap: dict[str, str]
) -> str:
    parts = []
    for row_index, row in enumerate(rows):
        for column_index, character in enumerate(row):
            if character in cmap:
                parts.append(
                    f'<rect x="{ox + column_index * cell}" '
                    f'y="{oy + row_index * cell}" width="{cell}" height="{cell}" '
                    f'fill="{cmap[character]}" shape-rendering="crispEdges"/>'
                )
    return "".join(parts)


def avatar_pixel_art() -> str:
    if not AVATAR_SOURCE.is_file():
        raise FileNotFoundError(f"Required real avatar image is missing: {AVATAR_SOURCE}")
    with Image.open(AVATAR_SOURCE) as source:
        image = ImageOps.fit(
            source.convert("RGB"),
            (24, 24),
            method=Image.Resampling.LANCZOS,
        )
    quantized = image.quantize(colors=12, method=Image.Quantize.FASTOCTREE).convert("RGB")
    pixel_bytes = quantized.tobytes()
    pixels = [
        tuple(pixel_bytes[index : index + 3])
        for index in range(0, len(pixel_bytes), 3)
    ]
    paths: dict[tuple[int, int, int], list[str]] = defaultdict(list)

    for y in range(24):
        x = 0
        while x < 24:
            color = pixels[y * 24 + x]
            end = x + 1
            while end < 24 and pixels[y * 24 + end] == color:
                end += 1
            paths[color].append(f"M{x} {y}h{end - x}v1h-{end - x}z")
            x = end

    rendered = []
    for color, shapes in paths.items():
        hex_color = "#{:02X}{:02X}{:02X}".format(*color)
        rendered.append(
            f'<path d="{"".join(shapes)}" fill="{hex_color}" '
            'shape-rendering="crispEdges"/>'
        )
    return '<g transform="translate(672 66) scale(4)">' + "".join(rendered) + "</g>"


def rpg_frame(width: int, height: int, palette: dict[str, str], fill: str) -> str:
    return (
        f'<rect x="2" y="2" width="{width - 4}" height="{height - 4}" '
        f'fill="{palette[fill]}" stroke="{palette["border"]}" stroke-width="2" '
        'shape-rendering="crispEdges"/>'
        f'<rect x="6" y="6" width="{width - 12}" height="{height - 12}" fill="none" '
        f'stroke="{palette["borderSoft"]}" stroke-width="1" '
        'shape-rendering="crispEdges"/>'
        f'<rect x="0" y="0" width="6" height="6" fill="{palette["border"]}" '
        'shape-rendering="crispEdges"/>'
        f'<rect x="{width - 6}" y="0" width="6" height="6" '
        f'fill="{palette["border"]}" shape-rendering="crispEdges"/>'
        f'<rect x="0" y="{height - 6}" width="6" height="6" '
        f'fill="{palette["border"]}" shape-rendering="crispEdges"/>'
        f'<rect x="{width - 6}" y="{height - 6}" width="6" height="6" '
        f'fill="{palette["border"]}" shape-rendering="crispEdges"/>'
    )


def stat_bar(
    y: int, code: str, label: str, value: int, color: str, palette: dict[str, str]
) -> str:
    pieces = [
        f'<text x="28" y="{y + 9}" font-family="{FONT_MONO}" font-size="10" '
        f'font-weight="700" fill="{palette["ink"]}">{code} // {value:02d} '
        f'{escape(label)}</text>'
    ]
    for index in range(12):
        fill = color if index < min(value, 12) else palette["patternBg"]
        pieces.append(
            f'<rect x="{250 + index * 17}" y="{y}" width="13" height="10" '
            f'fill="{fill}" stroke="{palette["borderSoft"]}" stroke-width="1" '
            'shape-rendering="crispEdges"/>'
        )
    return "".join(pieces)


def build_hero(mode: str, palette: dict[str, str]) -> str:
    uid = f"hud-{mode}"
    metrics = [
        (palette["accent"], f"{SELECTED_PROJECTS:02d}", "SELECTED QUESTS", "featured repositories"),
        (palette["tertiary"], f"{SELECTED_LANGUAGES:02d}", "LANGUAGES", "across selected projects"),
        (palette["highlight"], f"{SELECTED_STARS:02d}", "QUEST STARS", "across selected projects"),
        (palette["secondary"], f"{SELECTED_FORKS:02d}", "QUEST FORKS", "across selected projects"),
    ]
    stats = []
    columns = [6, 216, 426, 636]
    for index, (color, value, label, detail) in enumerate(metrics):
        x = columns[index]
        if index:
            stats.append(
                f'<line x1="{x}" y1="234" x2="{x}" y2="298" '
                f'stroke="{palette["borderSoft"]}" stroke-width="1"/>'
            )
        stats.append(
            f'<rect x="{x + 14}" y="244" width="6" height="6" fill="{color}" '
            'shape-rendering="crispEdges"/>'
            f'<text x="{x + 26}" y="250" font-family="{FONT_MONO}" font-size="8.5" '
            f'font-weight="700" fill="{palette["muted"]}">{label}</text>'
            f'<text x="{x + 14}" y="273" font-family="{FONT_MONO}" font-size="17" '
            f'font-weight="800" fill="{palette["ink"]}">{value}</text>'
            f'<text x="{x + 14}" y="289" font-family="{FONT_SANS}" font-size="9.5" '
            f'fill="{palette["sub"]}">{detail}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="304" viewBox="0 0 846 304" role="img" aria-label="{escape(DISPLAY_NAME)} pixel RPG profile HUD">
  <title>{escape(DISPLAY_NAME)} - Pixel RPG Profile HUD</title>
  <style>
    @keyframes tw_{uid} {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
    .tw-{uid} {{ animation: tw_{uid} 1.8s steps(2, end) infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .tw-{uid} {{ animation: none !important; }} }}
  </style>
  {rpg_frame(846, 304, palette, "bg")}
  <rect x="7" y="7" width="832" height="28" fill="{palette["patternBg"]}"/>
  <line x1="6" y1="35.5" x2="840" y2="35.5" stroke="{palette["border"]}" stroke-width="1.4"/>
  <rect x="18" y="16" width="8" height="8" fill="{palette["accent"]}" shape-rendering="crispEdges"/>
  <text x="34" y="25" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{palette["ink"]}">LV.{PUBLIC_REPOS:02d}  ·  GUILD: @{USERNAME.upper()}</text>
  <text x="828" y="25" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{palette["accent"]}">PROFILE // PUBLIC</text>

  <text x="28" y="62" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{palette["accent"]}">&gt; PLAYER STATUS // WEB BUILDER</text>
  <text x="30" y="109" font-family="{FONT_MONO}" font-size="35" font-weight="800" fill="{palette["borderSoft"]}">{escape(DISPLAY_NAME.upper())}</text>
  <text x="28" y="106" font-family="{FONT_MONO}" font-size="35" font-weight="800" fill="{palette["ink"]}">{escape(DISPLAY_NAME.upper())}</text>
  <text x="28" y="132" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{palette["sub"]}">Web apps · campus workflows · AI-assisted tools</text>

  {stat_bar(153, "HP", "FOLLOWERS", FOLLOWERS, palette["secondary"], palette)}
  {stat_bar(177, "MP", "FEATURED PROJECTS", SELECTED_PROJECTS, palette["highlight"], palette)}
  {stat_bar(201, "XP", "PROJECT STARS", SELECTED_STARS, palette["tertiary"], palette)}

  <rect x="614" y="50" width="212" height="170" fill="{palette["surface"]}" stroke="{palette["border"]}" stroke-width="2" shape-rendering="crispEdges"/>
  <rect x="620" y="56" width="200" height="158" fill="{palette["patternBg"]}" stroke="{palette["borderSoft"]}" stroke-width="1" shape-rendering="crispEdges"/>
  {avatar_pixel_art()}
  <rect class="tw-{uid}" x="642" y="69" width="6" height="6" fill="{palette["accent"]}" shape-rendering="crispEdges"/>
  <rect class="tw-{uid}" x="792" y="145" width="6" height="6" fill="{palette["tertiary"]}" shape-rendering="crispEdges"/>
  <text x="720" y="181" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{palette["ink"]}">PLAYER PORTRAIT // 24 PX</text>
  <text x="720" y="198" text-anchor="middle" font-family="{FONT_MONO}" font-size="8" fill="{palette["muted"]}">AVATAR · PIXEL QUANTIZED</text>

  <line x1="6" y1="233.5" x2="840" y2="233.5" stroke="{palette["border"]}" stroke-width="1.4"/>
  {"".join(stats)}
</svg>"""


def build_button(label: str, primary: bool, palette: dict[str, str]) -> str:
    width = max(136, int(len(label) * 7.2) + 34)
    background = palette["accent"] if primary else palette["surface"]
    foreground = palette["accentFg"] if primary else palette["ink"]
    marker = palette["accentFg"] if primary else palette["accent"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="30" viewBox="0 0 {width} 30" role="img" aria-label="{escape(label)}">
  <rect x="1" y="1" width="{width - 2}" height="28" fill="{background}" stroke="{palette["border"]}" stroke-width="2" shape-rendering="crispEdges"/>
  <rect x="9" y="12" width="6" height="6" fill="{marker}" shape-rendering="crispEdges"/>
  <text x="22" y="19" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{foreground}">{escape(label)}</text>
</svg>"""


def build_section(code: str, title: str, right: str, palette: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="846" height="36" viewBox="0 0 846 36" role="img" aria-label="{escape(title)}">
  <rect x="1" y="1" width="844" height="34" fill="{palette["surface"]}" stroke="{palette["border"]}" stroke-width="2" shape-rendering="crispEdges"/>
  <rect x="8" y="7" width="82" height="22" fill="{palette["accent"]}" shape-rendering="crispEdges"/>
  <text x="49" y="21.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{palette["accentFg"]}">{escape(code)}</text>
  <text x="104" y="22.5" font-family="{FONT_MONO}" font-size="12.5" font-weight="800" fill="{palette["ink"]}">{escape(title)}</text>
  <text x="832" y="22" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{palette["muted"]}">{escape(right)}</text>
</svg>"""


def build_card(index: int, project: Project, palette: dict[str, str]) -> str:
    width, height = 417, 196
    color = [
        palette["accent"],
        palette["secondary"],
        palette["tertiary"],
        palette["highlight"],
    ][index % 4]
    icon_svg = pixel_grid(
        ICONS[str(project["icon"])],
        329,
        58,
        5,
        {"A": palette["border"], "B": color, "C": palette["surface"], "D": palette["highlight"]},
    )
    first, second = project["description"]
    name = project["name"]
    slug = project["slug"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(name)} project quest">
  <title>{escape(name)} - Featured Project</title>
  {rpg_frame(width, height, palette, "surface")}
  <rect x="7" y="7" width="403" height="26" fill="{palette["patternBg"]}"/>
  <line x1="6" y1="33.5" x2="411" y2="33.5" stroke="{palette["border"]}" stroke-width="1.2"/>
  <rect x="16" y="15" width="8" height="8" fill="{color}" shape-rendering="crispEdges"/>
  <text x="31" y="23.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{palette["ink"]}">QUEST {index + 1:02d} · {escape(str(project["tag"]))}</text>
  <text x="401" y="23.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{color}">STARS {project["stars"]:02d}</text>

  <text x="18" y="68" font-family="{FONT_MONO}" font-size="20" font-weight="800" fill="{palette["ink"]}">{escape(name)}</text>
  <text x="18" y="96" font-family="{FONT_SANS}" font-size="11.5" fill="{palette["sub"]}">{escape(first)}</text>
  <text x="18" y="116" font-family="{FONT_SANS}" font-size="11.5" fill="{palette["sub"]}">{escape(second)}</text>

  <rect x="318" y="48" width="82" height="82" fill="{palette["patternBg"]}" stroke="{palette["borderSoft"]}" stroke-width="1" shape-rendering="crispEdges"/>
  {icon_svg}

  <line x1="16" y1="150" x2="401" y2="150" stroke="{palette["borderSoft"]}" stroke-width="1"/>
  <text x="18" y="173" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{palette["muted"]}">{escape(project["stack"])}</text>
  <text x="18" y="187" font-family="{FONT_MONO}" font-size="8.5" fill="{palette["sub"]}">GITHUB.COM/{USERNAME}/{escape(slug.upper())} · {project["forks"]} FORKS</text>
</svg>"""


def generate() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    buttons = [
        ("guild", "[GUILD] GitHub", True),
        ("meetique", "[QUEST] Meetique", False),
        ("inboox", "[QUEST] Inboox-AI", False),
        ("portfolio", "[PORTFOLIO] Portfolio", False),
    ]
    files: dict[str, str] = {}
    for mode, palette in PALETTES.items():
        files[f"hero-{mode}.svg"] = build_hero(mode, palette)
        files[f"sec-quests-{mode}.svg"] = build_section(
            "QUEST LOG", "SELECTED PROJECTS", "04 VERIFIED REPOSITORIES", palette
        )
        files[f"sec-data-{mode}.svg"] = build_section(
            "PLAYER DATA", "GITHUB-DERIVED INVENTORY", "COUNTS · NOT SCORES", palette
        )
        for slug, label, primary in buttons:
            files[f"btn-{slug}-{mode}.svg"] = build_button(label, primary, palette)
        for index, project in enumerate(PROJECTS):
            files[f"card-{project['slug']}-{mode}.svg"] = build_card(index, project, palette)

    for filename, svg in files.items():
        ET.fromstring(svg)
        (OUT_DIR / filename).write_text(svg, encoding="utf-8")
    return len(files)


if __name__ == "__main__":
    print(f"[pixel-rpg-hud] Generated and XML-validated {generate()} SVG files")
