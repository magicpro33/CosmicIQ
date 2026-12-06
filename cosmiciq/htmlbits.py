"""Small pieces of gold-on-navy markup. Every traveler-written string is escaped."""

from __future__ import annotations

import base64
import html
import math
from pathlib import Path

HOME_URL = "https://aiupscalellc.netlify.app/donate"
_LOGO_PATH = Path(__file__).resolve().parent / "brand" / "ai-upscale.jpg"
_LOGO_SRC = "data:image/jpeg;base64," + base64.b64encode(_LOGO_PATH.read_bytes()).decode("ascii")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def brand_logo(*, wide: bool = False) -> str:
    """The AI Upscale mark, linked to the homepage."""
    klass = "brand-logo wide" if wide else "brand-logo"
    return (
        f'<a class="brand-link" href="{esc(HOME_URL)}">'
        f'<img class="{klass}" alt="AI Upscale" src="{_LOGO_SRC}">'
        "</a>"
    )


def moon_svg(fraction: float, phase_name: str, uid: str = "moon") -> str:
    """A northern-hemisphere moon. 0 and 1 are new, 0.5 is full."""
    phase = fraction % 1
    radius = 42
    center = 60
    top = center - radius
    bottom = center + radius
    curve = max(0.8, abs(math.cos(2 * math.pi * phase)) * radius)
    if phase < 0.25:
        path = (
            f"M {center} {top} A {curve:.2f} {radius} 0 0 0 {center} {bottom} "
            f"A {radius} {radius} 0 0 1 {center} {top}"
        )
    elif phase < 0.5:
        path = (
            f"M {center} {top} A {curve:.2f} {radius} 0 0 1 {center} {bottom} "
            f"A {radius} {radius} 0 0 1 {center} {top}"
        )
    elif phase < 0.75:
        path = (
            f"M {center} {top} A {radius} {radius} 0 0 0 {center} {bottom} "
            f"A {curve:.2f} {radius} 0 0 0 {center} {top}"
        )
    else:
        path = (
            f"M {center} {top} A {radius} {radius} 0 0 0 {center} {bottom} "
            f"A {curve:.2f} {radius} 0 0 1 {center} {top}"
        )
    label = esc(phase_name)
    return f"""
<svg class="moon-svg floaty" viewBox="0 0 120 120" role="img" aria-label="{label}">
  <defs>
    <radialGradient id="{esc(uid)}" cx="38%" cy="34%">
      <stop offset="0%" stop-color="#fff8df"/>
      <stop offset="55%" stop-color="#f0d48a"/>
      <stop offset="100%" stop-color="#c49a3c"/>
    </radialGradient>
  </defs>
  <circle cx="60" cy="60" r="48" fill="#070b18"/>
  <circle cx="60" cy="60" r="46" fill="none" stroke="rgba(246,227,164,0.35)" stroke-width="1.4"/>
  <path d="{path}" fill="url(#{esc(uid)})"/>
  <circle cx="48" cy="52" r="5" fill="rgba(90,62,18,0.16)"/>
  <circle cx="70" cy="70" r="3.5" fill="rgba(90,62,18,0.14)"/>
  <circle cx="58" cy="40" r="2.2" fill="rgba(255,250,230,0.35)"/>
</svg>
""".strip()


def meter(score: int) -> str:
    safe = max(0, min(100, int(score)))
    return (
        f'<div class="meter" aria-hidden="true"><span style="--w:{safe}%"></span></div>'
    )


def chips(items: list[tuple[str, str]]) -> str:
    blocks = []
    for label, value in items:
        blocks.append(
            "<div class=\"chip\">"
            f"<span>{esc(label)}</span><strong>{esc(value)}</strong></div>"
        )
    return f'<div class="chip-row">{"".join(blocks)}</div>'


def constellation_svg(
    user_name: str,
    user_glyph: str,
    people: list[tuple[str, str]],
) -> str:
    """people is a list of (name, glyph), at most eight drawn."""
    shown = people[:8]
    if not shown:
        return ""
    width, height = 680, 300
    cx, cy = 340, 156
    parts = [
        f'<svg class="constellation" viewBox="0 0 {width} {height}" role="img" '
        'aria-label="A constellation of the traveler and their circle">'
    ]
    points: list[tuple[float, float]] = []
    count = len(shown)
    for index in range(count):
        angle = -math.pi / 2 + index * (2 * math.pi / count)
        x = cx + math.cos(angle) * 230
        y = cy + math.sin(angle) * 104
        points.append((x, y))
        parts.append(
            f'<line class="const-line" x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}"/>'
        )
    parts.append(
        f'<circle cx="{cx}" cy="{cy}" r="28" class="star-core"/>'
        f'<text x="{cx}" y="{cy + 8}" text-anchor="middle" class="star-glyph">{esc(user_glyph)}</text>'
    )
    parts.append(
        f'<text x="{cx}" y="{cy + 48}" text-anchor="middle" class="star-name">{esc(user_name)}</text>'
    )
    for (x, y), (name, glyph) in zip(points, shown):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="18" class="star-node"/>')
        parts.append(
            f'<text x="{x:.1f}" y="{y + 6:.1f}" text-anchor="middle" class="star-glyph">{esc(glyph)}</text>'
        )
        parts.append(
            f'<text x="{x:.1f}" y="{y + 36:.1f}" text-anchor="middle" class="star-name">{esc(name)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def event_svg(kind: str, title: str, uid: str = "event") -> str:
    """A small gold-on-navy drawing for one rare sky event."""
    label = esc(title)
    safe = esc(uid)
    gold = f"""
    <radialGradient id="{safe}-g" cx="38%" cy="34%">
      <stop offset="0%" stop-color="#fff8df"/>
      <stop offset="58%" stop-color="#f0d48a"/>
      <stop offset="100%" stop-color="#b8862f"/>
    </radialGradient>
    <radialGradient id="{safe}-c" cx="40%" cy="36%">
      <stop offset="0%" stop-color="#f3c7a0"/>
      <stop offset="55%" stop-color="#c4622d"/>
      <stop offset="100%" stop-color="#6e2a22"/>
    </radialGradient>
    <radialGradient id="{safe}-b" cx="40%" cy="36%">
      <stop offset="0%" stop-color="#f7fbff"/>
      <stop offset="50%" stop-color="#d5e4ff"/>
      <stop offset="100%" stop-color="#8ea2c9"/>
    </radialGradient>
    """
    scenes = {
        "supermoon": f"""
          <circle cx="78" cy="80" r="58" fill="url(#{safe}-g)"/>
          <circle cx="62" cy="68" r="7" fill="rgba(90,62,18,0.16)"/>
          <circle cx="92" cy="96" r="5" fill="rgba(90,62,18,0.14)"/>
          <circle cx="132" cy="34" r="11" fill="none" stroke="#E8C872" stroke-width="1.4" opacity="0.75"/>
        """,
        "micromoon": f"""
          <circle cx="30" cy="28" r="1.2" fill="#FFF1C4"/>
          <circle cx="120" cy="24" r="1.1" fill="#FFF1C4"/>
          <circle cx="24" cy="110" r="1.1" fill="#F6E3A4"/>
          <circle cx="132" cy="120" r="1.3" fill="#FFF1C4"/>
          <circle cx="80" cy="80" r="22" fill="url(#{safe}-g)"/>
          <circle cx="80" cy="80" r="48" fill="none" stroke="rgba(232,200,114,0.35)" stroke-width="1"/>
        """,
        "blue-moon": f"""
          <circle cx="96" cy="86" r="40" fill="url(#{safe}-g)" opacity="0.55"/>
          <circle cx="68" cy="74" r="42" fill="url(#{safe}-b)"/>
          <circle cx="56" cy="64" r="6" fill="rgba(40,60,110,0.18)"/>
          <circle cx="80" cy="88" r="4" fill="rgba(40,60,110,0.16)"/>
        """,
        "black-moon": f"""
          <circle cx="80" cy="80" r="48" fill="#070b18" stroke="#E8C872" stroke-width="2"/>
          <path d="M80 34 A46 46 0 0 0 80 126 A28 46 0 0 1 80 34" fill="none" stroke="#FFF1C4" stroke-width="1.4" opacity="0.8"/>
        """,
        "blood-moon": f"""
          <circle cx="80" cy="80" r="50" fill="url(#{safe}-c)"/>
          <circle cx="64" cy="66" r="7" fill="rgba(70,16,12,0.25)"/>
          <circle cx="98" cy="96" r="5" fill="rgba(70,16,12,0.22)"/>
          <circle cx="80" cy="80" r="50" fill="none" stroke="#f3c7a0" stroke-width="1.2" opacity="0.7"/>
        """,
        "lunar-eclipse": f"""
          <circle cx="80" cy="80" r="46" fill="url(#{safe}-g)"/>
          <circle cx="108" cy="80" r="42" fill="#070b18" opacity="0.88"/>
          <circle cx="80" cy="80" r="46" fill="none" stroke="rgba(246,227,164,0.45)"/>
        """,
        "super-blood": f"""
          <circle cx="80" cy="80" r="60" fill="url(#{safe}-c)"/>
          <circle cx="62" cy="64" r="8" fill="rgba(70,16,12,0.28)"/>
          <circle cx="100" cy="98" r="6" fill="rgba(70,16,12,0.22)"/>
          <circle cx="80" cy="80" r="60" fill="none" stroke="#f3c7a0" stroke-width="1.6"/>
        """,
        "super-eclipse": f"""
          <circle cx="80" cy="80" r="58" fill="url(#{safe}-g)"/>
          <circle cx="112" cy="78" r="48" fill="#070b18" opacity="0.9"/>
          <circle cx="80" cy="80" r="58" fill="none" stroke="#F6E3A4" stroke-width="1.3"/>
        """,
        "solar-total": f"""
          <g stroke="#F6E3A4" stroke-width="2" opacity="0.85">
            <line x1="80" y1="12" x2="80" y2="34"/>
            <line x1="80" y1="126" x2="80" y2="148"/>
            <line x1="12" y1="80" x2="34" y2="80"/>
            <line x1="126" y1="80" x2="148" y2="80"/>
            <line x1="28" y1="28" x2="44" y2="44"/>
            <line x1="116" y1="116" x2="132" y2="132"/>
            <line x1="132" y1="28" x2="116" y2="44"/>
            <line x1="44" y1="116" x2="28" y2="132"/>
          </g>
          <circle cx="80" cy="80" r="36" fill="#070b18" stroke="#FFF1C4" stroke-width="1.4"/>
          <circle cx="80" cy="80" r="44" fill="none" stroke="rgba(246,227,164,0.45)" stroke-width="6"/>
        """,
        "solar-annular": f"""
          <circle cx="80" cy="80" r="48" fill="#F6E3A4"/>
          <circle cx="80" cy="80" r="36" fill="#070b18"/>
          <circle cx="80" cy="80" r="48" fill="none" stroke="#FFF1C4" stroke-width="1"/>
        """,
        "solar-partial": f"""
          <circle cx="74" cy="80" r="46" fill="url(#{safe}-g)"/>
          <circle cx="104" cy="74" r="40" fill="#070b18"/>
          <circle cx="74" cy="80" r="46" fill="none" stroke="rgba(246,227,164,0.5)"/>
        """,
    }
    scene = scenes.get(kind, scenes["supermoon"])
    return (
        f'<svg class="event-svg" viewBox="0 0 160 160" role="img" aria-label="{label}">'
        f"<defs>{gold}</defs>{scene}</svg>"
    )
