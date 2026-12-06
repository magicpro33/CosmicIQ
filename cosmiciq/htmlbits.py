"""Small pieces of gold-on-navy markup. Every traveler-written string is escaped."""

from __future__ import annotations

import html
import math


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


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
