"""Small pieces of gold-on-navy markup. Every traveler-written string is escaped."""

from __future__ import annotations

import base64
import html
import math
import random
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


def star_map(sign: str, *, moon: str = "", rising: str = "") -> str:
    """The traveler's chart: a gold wheel the size of the tap-the-sky ring."""
    from cosmiciq.signs import SIGN_ORDER, get_sign

    if sign not in SIGN_ORDER:
        sign = SIGN_ORDER[0]
    sun_index = SIGN_ORDER.index(sign)
    anchor = rising if rising in SIGN_ORDER else sign
    anchor_index = SIGN_ORDER.index(anchor)
    moon_index = SIGN_ORDER.index(moon) if moon in SIGN_ORDER else None

    def place(index: int) -> float:
        """Degrees clockwise from east. The anchor sign rests on the left."""
        return 180 + (index - anchor_index) * 30

    def point(degrees: float, radius: float) -> tuple[float, float]:
        radians = math.radians(degrees)
        return 320 + math.cos(radians) * radius, 320 + math.sin(radians) * radius

    spin = [
        '<g class="map-spin">',
        '<circle cx="320" cy="320" r="292" fill="none" stroke="#E8C872" stroke-opacity="0.7"/>',
        '<circle cx="320" cy="320" r="248" fill="none" stroke="#E8C872" stroke-opacity="0.45"/>',
        '<circle cx="320" cy="320" r="168" fill="none" stroke="#E8C872" stroke-opacity="0.4"/>',
        '<circle cx="320" cy="320" r="52" fill="none" stroke="#FFF1C4" stroke-opacity="0.8"/>',
    ]
    for degree in range(0, 360, 6):
        outer = 292 if degree % 30 == 0 else 286
        inner = 248 if degree % 30 == 0 else 276
        x1, y1 = point(degree, inner)
        x2, y2 = point(degree, outer)
        weight = "1.6" if degree % 30 == 0 else "0.7"
        spin.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#E8C872" stroke-width="{weight}" stroke-opacity="0.75"/>'
        )
    for index, key in enumerate(SIGN_ORDER):
        start = place(index)
        x0, y0 = point(start, 248)
        x1, y1 = point(start + 30, 248)
        fill = "rgba(246, 227, 164, 0.28)" if key == sign else "rgba(246, 227, 164, 0.05)"
        if index % 2 and key != sign:
            fill = "rgba(246, 227, 164, 0.1)"
        spin.append(
            f'<path d="M 320 320 L {x0:.1f} {y0:.1f} A 248 248 0 0 1 {x1:.1f} {y1:.1f} Z" '
            f'fill="{fill}" stroke="rgba(232, 200, 114, 0.35)" stroke-width="1"/>'
        )
    horizon_x, horizon_y = point(180, 292)
    spin.append(
        f'<line x1="{horizon_x:.1f}" y1="{horizon_y:.1f}" x2="320" y2="320" '
        'stroke="#FFF1C4" stroke-width="1.8" stroke-opacity="0.9"/>'
    )
    sun_x, sun_y = point(place(sun_index) + 15, 208)
    spin.append(
        f'<circle class="star-map-sun" cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="8" '
        'fill="#FFF1C4" stroke="#C6A15A" stroke-width="1"/>'
    )
    if moon_index is not None:
        moon_x, moon_y = point(place(moon_index) + 15, 188)
        spin.append(
            f'<circle class="star-map-moon" cx="{moon_x:.1f}" cy="{moon_y:.1f}" r="6" '
            'fill="none" stroke="#F3D48A" stroke-width="1.6"/>'
        )
    spin.append("</g>")

    glyphs = ['<g class="map-glyphs">']
    for index, key in enumerate(SIGN_ORDER):
        gx, gy = point(place(index) + 15, 270)
        glyph = esc(get_sign(key)["glyph"])
        weight = "700" if key == sign else "500"
        size = "40" if key == sign else "30"
        glyphs.append(
            f'<text x="{gx:.1f}" y="{gy:.1f}" text-anchor="middle" dominant-baseline="middle" '
            f'fill="#FFF6D4" font-size="{size}" font-weight="{weight}" '
            f'font-family="Cinzel, Palatino, serif">{glyph}</text>'
        )
    glyphs.append("</g>")

    rng = random.Random(f"{sign}|{moon}|{rising}")
    stars: list[tuple[float, float]] = []
    field = ['<g class="map-stars" fill="none" stroke="#F6E3A4" stroke-width="0.8" stroke-opacity="0.55">']
    for _ in range(16):
        angle = rng.random() * math.tau
        distance = 28 + rng.random() * 118
        stars.append((320 + math.cos(angle) * distance, 320 + math.sin(angle) * distance))
    for start, end in zip(stars, stars[1:]):
        field.append(
            f'<line x1="{start[0]:.1f}" y1="{start[1]:.1f}" x2="{end[0]:.1f}" y2="{end[1]:.1f}"/>'
        )
    field.append("</g>")
    for x, y in stars:
        field.append(f'<circle class="map-stars" cx="{x:.1f}" cy="{y:.1f}" r="1.7" fill="#FFF8E4"/>')

    core = esc(get_sign(sign)["glyph"])
    return (
        f'<svg class="star-map" viewBox="0 0 640 640" data-sign="{esc(sign)}" aria-hidden="true">'
        + "".join(spin)
        + "".join(glyphs)
        + "".join(field)
        + f'<text class="map-core" x="320" y="332" text-anchor="middle" fill="#FFF6D4" font-size="54" '
        f'font-family="Cinzel, Palatino, serif">{core}</text></svg>'
    )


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
