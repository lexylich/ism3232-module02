# design.py
# Author: Lexy Lichtenstein
# The look of the app. This file holds only fixed markup that I wrote.
# It never contains text typed by a client.

import math
from itertools import pairwise

ART_WIDTH = 760
ART_HEIGHT = 320
CENTER = (470, 160)
LINE_COUNT = 46
INK = "#111111"
ACCENT = "#e4572e"


def line_points(index):
    """Return the points of one hairline. Lines part around the center point."""
    base = 14 + index * (ART_HEIGHT - 28) / (LINE_COUNT - 1)
    side = 1 if base >= CENTER[1] else -1
    points = []
    for step in range(121):
        x = step * ART_WIDTH / 120
        across = (x - CENTER[0]) / 150
        down = (base - CENTER[1]) / 62
        push = 40 * math.exp(-(across * across) - (down * down))
        ripple = 2.2 * math.sin(x / 70 + index * 0.35)
        points.append((x, base + side * push + ripple))
    return points


def line_length(points):
    """Return how long a polyline is, so it can be drawn in."""
    total = 0.0
    for first, second in pairwise(points):
        total += math.dist(first, second)
    return total


def art_svg():
    """Return the hairline artwork as an svg string."""
    opening = (
        f'<svg class="ns-art" viewBox="0 0 {ART_WIDTH} {ART_HEIGHT}" '
        'xmlns="http://www.w3.org/2000/svg" role="img" '
        'aria-label="Fine lines opening around a single point">'
    )
    fade = (
        '<defs><linearGradient id="ns-fade" gradientUnits="userSpaceOnUse" '
        f'x1="0" y1="0" x2="{ART_WIDTH}" y2="0">'
        f'<stop offset="0" stop-color="{INK}" stop-opacity="0"/>'
        f'<stop offset="0.35" stop-color="{INK}" stop-opacity="0.28"/>'
        f'<stop offset="1" stop-color="{INK}" stop-opacity="0.85"/>'
        "</linearGradient></defs>"
    )
    parts = [opening, fade]
    for index in range(LINE_COUNT):
        points = line_points(index)
        path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        length = line_length(points) + 4
        parts.append(
            f'<path class="ns-line" d="{path}" fill="none" '
            'stroke="url(#ns-fade)" stroke-width="0.8" '
            f'style="--l:{length:.0f};--i:{index}"/>'
        )
    for tick in range(39):
        x = 20 + tick * 19.5
        parts.append(
            f'<line x1="{x:.1f}" y1="{ART_HEIGHT - 8}" x2="{x:.1f}" '
            f'y2="{ART_HEIGHT - 3}" stroke="{INK}" stroke-opacity="0.22" '
            'stroke-width="0.8"/>'
        )
    cx, cy = CENTER
    for radius in (16, 34, 58):
        parts.append(
            f'<circle class="ns-ring" cx="{cx}" cy="{cy}" r="{radius}" '
            f'fill="none" stroke="{ACCENT}" stroke-width="0.8" '
            'stroke-opacity="0.55"/>'
        )
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{ACCENT}"/>')
    parts.append("</svg>")
    return "".join(parts)


STAGES = ["Exploring", "Narrowing", "Planning", "Launching"]


def hero_html():
    """Return the top of the page: the artwork, the headline, and the four stages."""
    stages = "".join(
        f"<span><b>0{number}</b>{name}</span>"
        for number, name in enumerate(STAGES, start=1)
    )
    return (
        '<div class="ns-hero">'
        + art_svg()
        + '<div class="ns-copy">'
        + '<div class="ns-label">Next Step Studio</div>'
        + '<h1 class="ns-title">Find your next step.</h1>'
        + '<p class="ns-sub">A calm, low pressure place to work out what you want '
        + "to do, one small step at a time.</p>"
        + f'<div class="ns-stages">{stages}</div>'
        + "</div></div>"
    )


STYLE = """
<style>
:root { --ink:#111111; --paper:#fbfaf7; --stone:#f1efe8; --line:#e2e0d8; --accent:#e4572e; }
.stApp { background: var(--paper); color: var(--ink); }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { visibility: hidden; }
.block-container { max-width: 1040px; padding-top: 2.4rem; }
[data-testid="stSidebar"] { background: var(--stone); border-right: 1px solid var(--line); }
h2, h3 { font-family: "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif; font-weight: 500; letter-spacing: -0.01em; }
.stTabs [data-baseweb="tab-list"] { gap: 28px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { background: transparent; padding: 12px 2px; font-size: 0.78rem; letter-spacing: 0.18em; text-transform: uppercase; }
[data-testid="stChatMessage"] { background: #ffffff; border: 1px solid var(--line); border-radius: 14px; padding: 14px 18px; }
[data-testid="stChatInput"] { border-radius: 14px; }
.stButton > button { background: transparent; color: var(--ink); border: 1px solid var(--ink); border-radius: 10px; padding: 6px 22px; font-weight: 500; }
.stButton > button:hover { background: var(--ink); color: #ffffff; border-color: var(--ink); }
.ns-hero { position: relative; overflow: hidden; border: 1px solid var(--line); border-radius: 22px; background: #ffffff; margin-bottom: 1.6rem; min-height: 320px; }
.ns-art { position: absolute; right: 0; top: 0; height: 100%; width: 66%; }
.ns-copy { position: relative; max-width: 470px; padding: 46px 0 44px 48px; }
.ns-label { font-size: 0.72rem; letter-spacing: 0.24em; text-transform: uppercase; color: #5f5f59; }
.ns-title { font-family: "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif; font-weight: 500; font-size: clamp(2.2rem, 4.2vw, 3.5rem); line-height: 1.04; letter-spacing: -0.025em; margin: 16px 0 14px; padding: 0; color: var(--ink); }
.ns-sub { font-size: 1rem; line-height: 1.6; color: #44443f; margin: 0 0 28px; }
.ns-stages { display: flex; flex-wrap: wrap; gap: 0; }
.ns-stages span { font-size: 0.8rem; color: var(--ink); padding: 0 14px; border-left: 1px solid var(--line); }
.ns-stages span:first-child { padding-left: 0; border-left: none; }
.ns-stages b { font-family: ui-monospace, Menlo, monospace; font-weight: 500; color: var(--accent); margin-right: 8px; }
.ns-line { stroke-dasharray: var(--l); animation: ns-draw 1.8s cubic-bezier(.3,.6,.2,1) backwards; animation-delay: calc(var(--i) * 28ms); }
.ns-ring { transform-box: fill-box; transform-origin: center; animation: ns-ring 3.4s ease-out infinite; }
.ns-ring:nth-of-type(2) { animation-delay: 0.5s; }
.ns-ring:nth-of-type(3) { animation-delay: 1s; }
@keyframes ns-draw { from { stroke-dashoffset: var(--l); } to { stroke-dashoffset: 0; } }
@keyframes ns-ring { 0% { transform: scale(0.35); opacity: 0.9; } 100% { transform: scale(1.5); opacity: 0; } }
@media (max-width: 760px) { .ns-art { width: 100%; opacity: 0.3; } .ns-copy { padding: 34px 26px; } .ns-stages span { border-left: none; padding: 0 18px 8px 0; } }
@media (prefers-reduced-motion: reduce) { .ns-line, .ns-ring { animation: none; } }
</style>
"""
