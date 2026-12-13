"""Night-sky styling: navy field, gold dust, and a little motion."""

from __future__ import annotations

import random

import streamlit as st


def _shadows(seed: int, count: int, width: int = 1400, height: int = 900) -> str:
    rng = random.Random(seed)
    colors = ("#FFF8E4", "#F6E3A4", "#FFE7A8", "#F3D48A", "#FFFDF6")
    specks = []
    for _ in range(count):
        x = rng.randint(0, width)
        y = rng.randint(0, height)
        spread = rng.choice((0, 0, 0, 1))
        color = rng.choice(colors)
        specks.append(f"{x}px {y}px 0 {spread}px {color}")
    return ", ".join(specks)


_LAYER_A = _shadows(7, 70)
_LAYER_B = _shadows(19, 40)
_LAYER_C = _shadows(31, 22)


def starfield() -> str:
    return f"""
<div class="cosmos" aria-hidden="true">
  <div class="nebula n1"></div>
  <div class="nebula n2"></div>
  <div class="nebula n3"></div>
  <div class="stars layer-a"></div>
  <div class="stars layer-b"></div>
  <div class="stars layer-c"></div>
  <span class="shoot"></span>
  <span class="shoot two"></span>
</div>
<style>
.layer-a {{ box-shadow: {_LAYER_A}; }}
.layer-b {{ box-shadow: {_LAYER_B}; }}
.layer-c {{ box-shadow: {_LAYER_C}; }}
</style>
"""


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Nunito:wght@400;500;600;700;800&display=swap');

:root {
  --gold: #F6E3A4;
  --gold-bright: #FFF1C4;
  --gold-deep: #C6A15A;
  --ink: #070B18;
  --navy: #10182E;
  --card: rgba(14, 22, 48, 0.78);
}

html, body, [data-testid="stAppViewContainer"], .stApp {
  color: var(--gold);
  font-family: Nunito, "Trebuchet MS", "Segoe UI", sans-serif;
  font-variant-emoji: text;
}

.stApp {
  background: transparent !important;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(900px 520px at 8% -10%, rgba(232, 200, 114, 0.18), transparent 55%),
    radial-gradient(720px 560px at 110% 0%, rgba(56, 82, 160, 0.28), transparent 52%),
    radial-gradient(860px 640px at 80% 120%, rgba(20, 32, 78, 0.9), transparent 60%),
    var(--ink) !important;
  color: var(--gold);
}

[data-testid="stHeader"] {
  background: transparent !important;
}

[data-testid="stToolbar"] {
  color: var(--gold);
}

[data-testid="stSidebar"] {
  background: rgba(7, 11, 24, 0.92) !important;
  border-right: 1px solid rgba(232, 200, 114, 0.28);
  z-index: 3;
}

section.main {
  position: relative;
  z-index: 1;
}

.block-container {
  max-width: 1080px;
  position: relative;
  z-index: auto !important;
}

h1, h2, h3, h4, h5, h6 {
  font-family: Cinzel, Palatino, Georgia, serif !important;
  color: var(--gold-bright) !important;
  letter-spacing: 0.03em;
  font-weight: 700 !important;
}

p, li, label, span, .stMarkdown, .stCaption, [data-testid="stCaptionContainer"] {
  color: var(--gold);
}

a, a:visited {
  color: var(--gold-bright) !important;
}

.cosmos {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

[data-testid="stMarkdown"]:has(.cosmos) {
  margin: 0;
  height: 0;
}

.stars {
  position: absolute;
  width: 1px;
  height: 1px;
  border-radius: 50%;
  background: transparent;
}

.layer-a { animation: twinkle 5.8s ease-in-out infinite; opacity: 0.85; }
.layer-b { animation: twinkle 8s ease-in-out infinite reverse; opacity: 0.7; }
.layer-c { animation: twinkle 4.6s ease-in-out infinite 0.8s; opacity: 0.95; }

.nebula {
  position: absolute;
  border-radius: 50%;
  filter: blur(36px);
  opacity: 0.7;
  animation: drift 26s ease-in-out infinite;
}
.n1 { width: 420px; height: 280px; background: rgba(232, 200, 114, 0.18); top: -70px; left: -80px; }
.n2 { width: 480px; height: 340px; background: rgba(48, 72, 150, 0.32); right: -100px; bottom: -90px; animation-delay: -9s; }
.n3 { width: 260px; height: 180px; background: rgba(246, 227, 164, 0.1); top: 42%; left: 48%; animation-delay: -4s; }

.shoot {
  position: absolute;
  top: 14%;
  left: -12%;
  width: 130px;
  height: 2px;
  background: linear-gradient(90deg, transparent, #fff6d2);
  border-radius: 999px;
  opacity: 0;
  animation: shoot 12s linear infinite;
}
.shoot.two { top: 46%; animation-delay: 6s; width: 90px; }

.wordmark {
  font-family: Cinzel, Palatino, Georgia, serif !important;
  background: linear-gradient(100deg, #a07d2c, #fff6d0, #e8c872, #fff8df, #8c6a22);
  background-size: 220% auto;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent !important;
  -webkit-text-fill-color: transparent;
  animation: shimmer 8s linear infinite;
  letter-spacing: 0.14em;
  line-height: 1.05;
  margin: 0;
}
.wordmark.small {
  font-size: 1.35rem;
  letter-spacing: 0.16em;
}

.eyebrow {
  letter-spacing: 0.18em;
  text-transform: uppercase;
  font-size: 0.78rem;
  color: #E7D7A1 !important;
  margin: 0 0 0.35rem;
  font-weight: 700;
}
.lede {
  color: #F8E7B0;
  font-size: 1.08rem;
  line-height: 1.55;
}
.side-brand {
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  align-items: flex-start;
  margin: 0.2rem 0 1rem;
}
.brand-link { display: block; line-height: 0; }
.brand-logo,
[data-testid="stSidebar"] img.brand-logo {
  width: 135px !important;
  max-width: 135px !important;
  height: auto !important;
  display: block;
  border-radius: 8px;
}
.welcome-sky {
  display: grid;
  place-items: center;
  margin: 0 auto 0.2rem;
}
.welcome-sky .sky-wheel { margin: 0 auto; }
.side-star {
  font-size: 1.6rem;
  color: var(--gold-bright);
  text-shadow: 0 0 16px rgba(246, 227, 164, 0.75);
  animation: pulse 3.4s ease-in-out infinite;
}
.mini-traveler {
  display: flex;
  gap: 0.7rem;
  align-items: center;
  padding: 0.7rem 0.2rem 0.9rem;
}
.mini-glyph {
  font-size: 1.8rem;
  color: var(--gold-bright);
  text-shadow: 0 0 12px rgba(246, 227, 164, 0.55);
}

.welcome-hero { text-align: center; margin-bottom: 0.4rem; }
.orbit {
  width: 280px;
  height: 280px;
  margin: 0.2rem auto 0.4rem;
  position: relative;
}
.orbit::before,
.orbit::after {
  content: "";
  position: absolute;
  border-radius: 50%;
}
.orbit::before {
  inset: 16px;
  border: 1px dashed rgba(232, 200, 114, 0.55);
  animation: spin 80s linear infinite;
}
.orbit::after {
  inset: 48px;
  border: 1px solid rgba(232, 200, 114, 0.25);
  border-top-color: #FFF1C4;
  animation: spin 22s linear infinite;
}
.ring { position: absolute; inset: 0; }
.ring span {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 2rem;
  height: 2rem;
  margin: -1rem 0 0 -1rem;
  display: grid;
  place-items: center;
  font-size: 1.35rem;
  color: #F8E7B0;
  text-shadow: 0 0 12px rgba(246, 227, 164, 0.55);
  transform: rotate(calc(var(--i) * 30deg)) translateY(-118px) rotate(calc(var(--i) * -30deg));
}
.orbit-core {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  font-size: 2rem;
  color: #FFF6D4;
  text-shadow: 0 0 18px rgba(246, 227, 164, 0.85);
  animation: pulse 3.6s ease-in-out infinite;
}

.sky-stage {
  display: grid;
  place-items: center;
  min-height: 420px;
  margin: 0.4rem auto 1rem;
}
button.sky-gate {
  appearance: none;
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  color: #F8E7B0 !important;
  width: min(100%, 420px);
  padding: 0.2rem 0 0.4rem;
  cursor: pointer;
  border-radius: 0 !important;
  font-family: Nunito, "Trebuchet MS", sans-serif;
}
button.sky-gate:focus-visible {
  outline: 2px solid #E8C872;
  outline-offset: 6px;
  border-radius: 24px !important;
}
.sky-wheel {
  width: 320px;
  height: 320px;
  margin: 0 auto;
  position: relative;
  display: block;
}
.sky-wheel::before,
.sky-wheel::after {
  content: "";
  position: absolute;
  border-radius: 50%;
}
.sky-wheel::before {
  inset: 18px;
  border: 1px dashed rgba(232, 200, 114, 0.6);
  animation: spin 28s linear infinite;
}
.sky-wheel::after {
  inset: 54px;
  border: 1px solid rgba(232, 200, 114, 0.28);
  border-top-color: #FFF1C4;
  animation: spin 14s linear infinite;
}
.sky-ring { position: absolute; inset: 0; animation: spin 22s linear infinite; }
.sky-sign {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 2.2rem;
  height: 2.2rem;
  margin: -1.1rem 0 0 -1.1rem;
  display: grid;
  place-items: center;
  font-size: 1.55rem;
  color: #F8E7B0;
  text-shadow: 0 0 12px rgba(246, 227, 164, 0.45);
  transform: rotate(calc(var(--i) * 30deg)) translateY(-132px) rotate(calc(var(--i) * -30deg));
}
.sky-sign b {
  display: block;
  font-weight: 500;
  animation: spin 22s linear infinite reverse;
}
.sky-sign.you {
  color: #FFF6D4;
  font-size: 1.9rem;
  text-shadow: 0 0 16px rgba(246, 227, 164, 0.95);
}
.sky-core {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  font-size: 2.4rem;
  color: #FFF6D4;
  text-shadow: 0 0 18px rgba(246, 227, 164, 0.85);
  animation: pulse 3.6s ease-in-out infinite;
}
.sky-chart {
  display: block;
  width: 320px;
  height: 320px;
  margin: 0 auto;
}
.sky-chart .star-map {
  width: 100%;
  height: 100%;
  overflow: visible;
  display: block;
}
.map-spin,
.map-stars,
.map-glyphs,
.map-core {
  transform-box: view-box;
  transform-origin: center;
}
.map-spin { animation: spin 36s linear infinite; }
.map-stars { animation: spin 54s linear infinite reverse; }
.map-core { animation: pulse 3.6s ease-in-out infinite; }
.sky-hint {
  display: block;
  margin-top: 0.85rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  font-size: 0.78rem;
  font-weight: 700;
  color: #E7D7A1;
}
.sky-shock,
.sky-burst { pointer-events: none; }
.sky-shock {
  position: absolute;
  width: 36px;
  height: 36px;
  left: 50%;
  top: 42%;
  margin: -18px 0 0 -18px;
  border-radius: 50%;
  border: 2px solid rgba(255, 241, 196, 0.95);
  box-shadow: 0 0 24px rgba(246, 227, 164, 0.45);
  opacity: 0;
}
.sky-burst {
  position: absolute;
  left: 50%;
  top: 42%;
  width: 0;
  height: 0;
}
.sky-burst i {
  position: absolute;
  left: 0;
  top: 0;
  width: 3px;
  height: 78px;
  margin-left: -1.5px;
  border-radius: 999px;
  background: linear-gradient(to top, rgba(255, 241, 196, 0), #fff6d4 45%, #fff);
  opacity: 0;
  transform-origin: 50% 100%;
  transform: rotate(calc(var(--r) * 22.5deg));
}
.sky-stage.burst .sky-burst i {
  animation: ray 0.9s ease-out forwards;
  animation-delay: calc(var(--r) * 14ms);
}
.sky-stage.burst .sky-shock { animation: shock 0.95s ease-out forwards; }
.sky-stage.burst .map-spin { animation: map-unwind 0.95s cubic-bezier(0.4, 0, 0.2, 1) forwards; }
.sky-stage.burst .map-stars { animation: map-unwind-stars 0.95s cubic-bezier(0.4, 0, 0.2, 1) forwards; }
.sky-stage.burst .map-glyphs { animation: map-glyphs-open 0.85s ease-in forwards; }
.sky-stage.burst .map-core { animation: map-glyphs-open 0.7s ease-in forwards; }
.sky-stage.burst .sky-hint { opacity: 0; transition: opacity 0.25s ease; }
@keyframes ray {
  0% { opacity: 0; transform: rotate(calc(var(--r) * 22.5deg)) scaleY(0.2); }
  20% { opacity: 1; }
  100% { opacity: 0; transform: rotate(calc(var(--r) * 22.5deg)) translateY(-170px) scaleY(1.35); }
}
@keyframes shock {
  0% { opacity: 1; transform: scale(0.25); }
  100% { opacity: 0; transform: scale(9); }
}
@keyframes sky-fold {
  to { transform: scale(1.4) rotate(18deg); opacity: 0; filter: blur(1px); }
}
@keyframes map-unwind {
  0% { transform: rotate(0deg) scale(1); opacity: 1; }
  55% { transform: rotate(70deg) scale(1.12); opacity: 1; }
  100% { transform: rotate(210deg) scale(1.85); opacity: 0; }
}
@keyframes map-unwind-stars {
  0% { transform: rotate(0deg) scale(1); opacity: 1; }
  100% { transform: rotate(-240deg) scale(2.15); opacity: 0; }
}
@keyframes map-glyphs-open {
  0% { transform: scale(1); opacity: 1; }
  100% { transform: scale(1.8) rotate(24deg); opacity: 0; }
}
.sky-arrive { animation: sky-in 0.75s ease both; }
.trio.sky-arrive { animation-delay: 0.12s; }
@keyframes sky-in {
  from { opacity: 0; transform: translateY(18px); }
  to { opacity: 1; transform: none; }
}

.hero {
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 1.2rem;
  align-items: center;
  margin-bottom: 0.4rem;
}
.hero-glyph {
  font-size: 4.4rem;
  line-height: 1;
  color: var(--gold-bright);
  text-shadow: 0 0 22px rgba(246, 227, 164, 0.45);
}
.hero h1 { margin: 0 0 0.2rem; font-size: 2.4rem; }
.hero .sign-line { margin: 0; color: #F3D48A; }

.card {
  background: linear-gradient(180deg, rgba(20, 30, 62, 0.86), rgba(10, 16, 36, 0.8));
  border: 1px solid rgba(232, 200, 114, 0.32);
  border-radius: 22px;
  padding: 1.15rem 1.25rem 1.05rem;
  margin: 0 0 0.9rem;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 236, 190, 0.12);
  backdrop-filter: blur(8px);
  transition: border-color 0.3s ease, box-shadow 0.3s ease;
}
.card:hover {
  border-color: rgba(246, 227, 164, 0.62);
  box-shadow: 0 18px 46px rgba(0, 0, 0, 0.34), 0 0 24px rgba(232, 200, 114, 0.12);
}
.card h2, .card h3 { margin-top: 0; }
[class*="st-key-seatgrid"] [data-testid="stVerticalBlock"] {
  display: grid !important;
  grid-template-columns: repeat(auto-fill, minmax(108px, 1fr));
  gap: 0.45rem;
}
[class*="st-key-seatgrid"] [data-testid="stElementContainer"] {
  margin: 0 !important;
  width: auto !important;
}
[class*="st-key-seatgrid"] button {
  min-height: 4.1rem;
  padding: 0.35rem 0.3rem;
  border-radius: 16px;
  white-space: normal;
  line-height: 1.2;
  font-size: 0.92rem;
}
[class*="st-key-horizonyear"] button[data-testid="stBaseButton-primary"],
[class*="st-key-horizonyear"] button[data-testid="stBaseButton-secondary"] {
  width: 100% !important;
  min-height: 4.6rem;
  padding: 0.45rem 0.35rem !important;
  border-radius: 18px !important;
  white-space: pre-line !important;
  line-height: 1.2 !important;
  font-size: 0.98rem !important;
}
[class*="st-key-horizonyears"] {
  margin: 0.2rem 0 0.8rem;
}
#cosmiciq-wander-shelf {
  position: fixed;
  z-index: 180;
  pointer-events: none;
  background: #070B18;
  box-shadow: inset 0 -1px 0 rgba(232, 200, 114, 0.42);
}
[class*="st-key-wanderbar"] {
  position: fixed;
  top: 3.85rem;
  left: 50%;
  transform: translateX(-50%);
  z-index: 220;
  width: max-content;
  max-width: calc(100vw - 1.3rem);
  margin: 0;
  padding: 0.42rem 0.55rem 0.38rem 2.15rem;
  box-sizing: border-box;
  border-radius: 18px;
  background: linear-gradient(#141c36, #0c1228);
  border: 1px solid rgba(232, 200, 114, 0.8);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 236, 190, 0.16);
}
[data-testid="stMain"]:has([class*="st-key-wanderbar"]) .block-container {
  padding-top: var(--wander-pad, 12rem) !important;
}
@media (min-width: 781px) {
  [class*="st-key-wanderbar"] {
    left: calc(50% + 9.375rem);
    max-width: min(736px, calc(100vw - 18.75rem - 2rem));
  }
}
[class*="st-key-wanderbar"]::before {
  content: "✦";
  position: absolute;
  left: 0.55rem;
  top: 0.48rem;
  width: 1.35rem;
  height: 1.35rem;
  display: grid;
  place-items: center;
  color: #FFF6D4;
  font-size: 1rem;
  text-shadow: 0 0 10px rgba(246, 227, 164, 0.85);
  animation: wander-turn 8s linear infinite;
  pointer-events: none;
}
[class*="st-key-wanderbar"],
[class*="st-key-wanderbar"] [data-testid="stHorizontalBlock"] {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: wrap !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 0.35rem !important;
}
[class*="st-key-wanderbar"] [data-testid="stHorizontalBlock"] {
  width: 100% !important;
}
[class*="st-key-wanderbar"] > div,
[class*="st-key-wanderbar"] [data-testid="stHorizontalBlock"] > div {
  width: auto !important;
  flex: 0 0 auto !important;
  min-width: 0 !important;
}
[class*="st-key-wanderbar"] button[data-testid="stBaseButton-primary"],
[class*="st-key-wanderbar"] button[data-testid="stBaseButton-secondary"] {
  min-height: 2rem !important;
  height: auto !important;
  padding: 0.2rem 0.68rem !important;
  font-size: 0.8rem !important;
  line-height: 1.15 !important;
  white-space: nowrap !important;
  width: auto !important;
  border-radius: 999px !important;
}
[class*="st-key-wanderbar"] button[data-testid="stBaseButton-primary"] {
  animation: wander-glow 2.6s ease-in-out infinite;
}
@keyframes wander-turn {
  0% { transform: rotate(0deg) scale(1); }
  50% { transform: rotate(180deg) scale(1.16); }
  100% { transform: rotate(360deg) scale(1); }
}
@keyframes wander-glow {
  0%, 100% { box-shadow: 0 0 0 rgba(232, 200, 114, 0.2); }
  50% { box-shadow: 0 0 14px rgba(255, 241, 196, 0.7); }
}
.weeks { display: flex; flex-direction: column; gap: 0.55rem; margin: 0.2rem 0 1rem; }
.week {
  display: grid;
  grid-template-columns: 9.5rem 1fr;
  gap: 0.75rem;
  align-items: center;
  border: 1px solid rgba(232, 200, 114, 0.28);
  border-radius: 18px;
  padding: 0.8rem 0.95rem;
  background: rgba(12, 18, 40, 0.55);
}
.week.on {
  border-color: #E8C872;
  background: rgba(232, 200, 114, 0.12);
  box-shadow: 0 0 18px rgba(232, 200, 114, 0.12);
}
.week p { margin: 0; }
.week-word {
  font-family: Cinzel, Palatino, Georgia, serif;
  color: #FFF1C4;
  letter-spacing: 0.06em;
  font-size: 1.05rem;
}
.event-title {
  font-family: "Cinzel", serif;
  font-size: 1.55rem;
  letter-spacing: 0.04em;
  margin: 0.15rem 0 0.45rem;
  color: #F8E7B0;
}
.card p:last-child { margin-bottom: 0; }
.reading { font-size: 1.12rem; line-height: 1.65; }

.trio {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.8rem;
  margin-bottom: 0.9rem;
}
.chip-row { display: flex; flex-wrap: wrap; gap: 0.7rem; margin: 0.3rem 0 1rem; }
.chip {
  background: rgba(16, 24, 48, 0.78);
  border: 1px solid rgba(232, 200, 114, 0.38);
  border-radius: 16px;
  padding: 0.7rem 0.95rem 0.75rem;
  min-width: 132px;
  box-shadow: inset 0 1px 0 rgba(255, 236, 190, 0.08);
}
.chip span {
  display: block;
  font-size: 0.72rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #E7D7A1;
}
.chip strong {
  display: block;
  margin-top: 0.15rem;
  font-family: Cinzel, Palatino, Georgia, serif;
  font-size: 1.15rem;
  color: #FFF1C4;
  font-weight: 700;
}
.trait-row { display: flex; flex-wrap: wrap; gap: 0.45rem; margin: 0.4rem 0 0.8rem; }
.trait {
  border: 1px solid rgba(232, 200, 114, 0.4);
  border-radius: 999px;
  padding: 0.2rem 0.7rem;
  color: #FFF1C4;
  background: rgba(232, 200, 114, 0.08);
  font-size: 0.92rem;
}
.affirm {
  margin: 0.8rem 0 0;
  padding: 0.2rem 0 0.2rem 0.9rem;
  border-left: 2px solid #E8C872;
  color: #FFF6D4;
  font-size: 1.15rem;
  font-family: Cinzel, Palatino, Georgia, serif;
}
.hairline {
  height: 1px;
  border: 0;
  background: linear-gradient(90deg, transparent, rgba(232, 200, 114, 0.85), transparent);
  margin: 0.8rem 0 1.1rem;
}
.banner {
  border: 1px solid #E8C872 !important;
  background: #141C36 !important;
  color: #FFF1C4 !important;
  border-radius: 16px;
  padding: 0.8rem 1rem;
  margin: 0 0 0.9rem;
}
.banner.warn { border-color: #E8C872 !important; }
.callout {
  margin-top: 0.7rem;
  padding: 0.7rem 0.85rem;
  border-radius: 14px;
  background: #182240 !important;
  border: 1px solid rgba(232, 200, 114, 0.55);
  color: #FFF1C4;
}
.score-line { margin: 0.15rem 0 0.45rem; }
.score-line strong {
  font-family: Cinzel, Palatino, Georgia, serif;
  font-size: 1.55rem;
  color: #FFF1C4;
}
.meter {
  height: 10px;
  border-radius: 999px;
  background: rgba(255, 236, 190, 0.12);
  overflow: hidden;
  border: 1px solid rgba(232, 200, 114, 0.28);
  margin: 0.2rem 0 0.7rem;
}
.meter > span {
  display: block;
  height: 100%;
  width: var(--w);
  border-radius: inherit;
  background-color: #E8C872;
  background-image: linear-gradient(100deg, #C6A15A, #FFF6D4, #E8C872, #FFF1C4, #C6A15A);
  background-size: 220% 100%;
  animation: shimmer 5s linear infinite;
}
.moon-svg { width: 108px; height: 108px; filter: drop-shadow(0 0 16px rgba(246, 227, 164, 0.35)); }
.constellation { width: 100%; height: auto; margin: 0.2rem 0 0.6rem; }
.const-line {
  stroke: rgba(246, 227, 164, 0.75);
  stroke-width: 1.3;
  stroke-dasharray: 7 8;
  animation: dash 22s linear infinite;
}
.star-core, .star-node { fill: rgba(16, 24, 48, 0.2); stroke: rgba(246, 227, 164, 0.85); stroke-width: 1.2; }
.star-glyph { fill: #FFF1C4; font-size: 16px; }
.star-name { fill: #F6E3A4; font-size: 13px; font-family: Nunito, "Trebuchet MS", sans-serif; }
.footnote { color: #E7D7A1; font-size: 0.92rem; }

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
textarea {
  background: #121A33 !important;
  color: #FFF1C4 !important;
  border: 1px solid rgba(232, 200, 114, 0.45) !important;
  caret-color: #F6E3A4;
}
div[data-testid="stTextInput"] input::placeholder { color: #C6B07A !important; }
[data-baseweb="select"] > div {
  background: #121A33 !important;
  border-color: rgba(232, 200, 114, 0.45) !important;
  color: #FFF1C4 !important;
}
[data-baseweb="select"] * { color: #FFF1C4; }
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="menu"] {
  background: #141C36 !important;
}
[data-testid="stSelectboxVirtualDropdown"],
[data-baseweb="popover"],
[data-baseweb="menu"] {
  z-index: 4000 !important;
}
.star-dust {
  position: fixed;
  z-index: 4500;
  width: 0;
  height: 0;
  pointer-events: none;
}
.star-dust i {
  position: absolute;
  left: 0;
  top: 0;
  width: 7px;
  height: 7px;
  margin: -3px 0 0 -3px;
  border-radius: 50%;
  background: #FFF8E4;
  box-shadow: 0 0 10px 2px #FFF1C4;
  opacity: 0;
  animation: dust-burst 0.78s ease-out forwards;
}
.star-dust i.glyph {
  width: auto;
  height: auto;
  margin: 0;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
  color: #FFF6D4;
  font-style: normal;
  font-size: 1.2rem;
  line-height: 1;
  text-shadow: 0 0 12px rgba(255, 241, 196, 1);
}
.star-dust i.ring {
  width: 14px;
  height: 14px;
  margin: -7px 0 0 -7px;
  border-radius: 50%;
  background: transparent;
  border: 2px solid #FFF6D4;
  box-shadow: 0 0 18px #FFF1C4;
  animation: dust-ring 0.7s ease-out forwards;
}
@keyframes dust-burst {
  0% { transform: translate(0, 0) scale(0.4); opacity: 1; }
  70% { opacity: 1; }
  100% { transform: translate(var(--dx), var(--dy)) scale(1.15); opacity: 0; }
}
@keyframes dust-ring {
  0% { transform: scale(0.3); opacity: 1; }
  100% { transform: scale(7); opacity: 0; }
}
button[data-testid="stBaseButton-primary"],
button[kind="primary"] {
  background: linear-gradient(180deg, #f3d78c, #c6a04a) !important;
  color: #1A1408 !important;
  border: 1px solid #ffe7a8 !important;
  border-radius: 999px !important;
  font-weight: 800 !important;
}
button[data-testid="stBaseButton-primary"] *,
button[kind="primary"] * { color: #1A1408 !important; }
button[data-testid="stBaseButton-secondary"],
button[kind="secondary"] {
  background: transparent !important;
  color: #F6E3A4 !important;
  border: 1px solid rgba(232, 200, 114, 0.55) !important;
  border-radius: 999px !important;
}
button[data-testid="stBaseButton-secondary"] *,
button[kind="secondary"] * { color: #F6E3A4 !important; }
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label { color: #F8E7B0; }

iframe[title*="cosmiciq_memory"] {
  height: 0 !important;
  min-height: 0 !important;
  border: 0 !important;
  overflow: hidden !important;
  display: block;
}
div:has(> iframe[title*="cosmiciq_memory"]) {
  height: 0 !important;
  min-height: 0 !important;
  margin: 0 !important;
  overflow: hidden !important;
}

footer, footer a { color: #C6B07A !important; }

@keyframes twinkle {
  0%, 100% { opacity: 0.35; }
  50% { opacity: 1; }
}
@keyframes shimmer {
  0% { background-position: 0% 50%; }
  100% { background-position: 200% 50%; }
}
@keyframes floaty {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}
@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 0.82; }
  50% { transform: scale(1.12); opacity: 1; }
}
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes drift {
  0%, 100% { transform: translate3d(0, 0, 0); }
  50% { transform: translate3d(18px, 12px, 0); }
}
@keyframes shoot {
  0% { transform: translate3d(0, 0, 0) rotate(18deg); opacity: 0; }
  7% { opacity: 1; }
  18% { transform: translate3d(78vw, 30vh, 0) rotate(18deg); opacity: 0; }
  100% { opacity: 0; }
}
@keyframes dash { to { stroke-dashoffset: -280; } }
.floaty { animation: floaty 5.5s ease-in-out infinite; }

.phase-path { display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0.2rem 0 1rem; }
.phase-path span {
  border: 1px solid rgba(232, 200, 114, 0.35);
  border-radius: 999px;
  padding: 0.28rem 0.7rem;
  color: #E7D7A1;
  font-size: 0.82rem;
}
.phase-path span.on {
  background: rgba(232, 200, 114, 0.18);
  color: #FFF1C4;
  border-color: #E8C872;
}
.moon-large .moon-svg { width: 168px; height: 168px; }
.event {
  display: grid;
  grid-template-columns: 132px 1fr;
  gap: 0.8rem 1rem;
  align-items: center;
}
.event-svg { width: 120px; height: 120px; filter: drop-shadow(0 0 14px rgba(246, 227, 164, 0.28)); }
.phase-card {
  display: grid;
  grid-template-columns: 88px 1fr;
  gap: 0.8rem;
  align-items: center;
}

@media (max-width: 780px) {
  .hero, .trio, .event, .phase-card, .week { grid-template-columns: 1fr; }
  [class*="st-key-horizonyear"] [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
  }
  [class*="st-key-horizonyear"] [data-testid="stColumn"] {
    width: 33.33% !important;
    min-width: 0 !important;
    flex: 1 1 33.33% !important;
  }
  [class*="st-key-horizonyear"] button[data-testid="stBaseButton-primary"],
  [class*="st-key-horizonyear"] button[data-testid="stBaseButton-secondary"] {
    font-size: 0.78rem !important;
    min-height: 3.5rem;
    padding: 0.3rem 0.2rem !important;
    white-space: pre-line !important;
    line-height: 1.15 !important;
  }
  .event, .phase-card { justify-items: stretch; text-align: center; }
  .event h3, .phase-card h3, .event p, .phase-card p, .event .eyebrow, .phase-card .eyebrow { text-align: center; }
  .event > div:first-child, .phase-card > div:first-child { display: flex; justify-content: center; }
  .hero { justify-items: center; text-align: center; }
  .hero-glyph { font-size: 3.4rem; }
  .orbit { width: 230px; height: 230px; }
  .sky-wheel { width: 250px; height: 250px; }
  .sky-chart { width: 250px; height: 250px; }
  .sky-sign {
    font-size: 1.25rem;
    transform: rotate(calc(var(--i) * 30deg)) translateY(-102px) rotate(calc(var(--i) * -30deg));
  }
  .sky-stage { min-height: 340px; }
  [data-testid="stMain"]:has([class*="st-key-wanderbar"]) .block-container {
    padding-top: var(--wander-pad, 8.5rem) !important;
  }
  [class*="st-key-wanderbar"] {
    top: 3.4rem;
    left: 50%;
    width: calc(100vw - 1.1rem);
    max-width: calc(100vw - 1.1rem);
    padding: 0.28rem 0.4rem;
    border-radius: 16px;
    overflow-x: auto;
    overflow-y: hidden;
    flex-wrap: nowrap !important;
    justify-content: flex-start !important;
    overscroll-behavior-x: contain;
    scrollbar-width: none;
  }
  [class*="st-key-wanderbar"]::-webkit-scrollbar { display: none; }
  [class*="st-key-wanderbar"]::before { content: none; }
  [class*="st-key-wanderbar"],
  [class*="st-key-wanderbar"] [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    justify-content: flex-start !important;
  }
  [class*="st-key-wanderbar"] button[data-testid="stBaseButton-primary"],
  [class*="st-key-wanderbar"] button[data-testid="stBaseButton-secondary"] {
    font-size: 0.72rem !important;
    padding: 0.16rem 0.46rem !important;
    min-height: 1.8rem !important;
  }
  .ring span { transform: rotate(calc(var(--i) * 30deg)) translateY(-96px) rotate(calc(var(--i) * -30deg)); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
  }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(starfield(), unsafe_allow_html=True)


def loader() -> None:
    st.markdown(
        """
<div class="welcome-hero">
  <div class="orbit-core" style="position:relative;height:4.5rem;">✦</div>
  <h1 class="wordmark">CosmicIQ</h1>
  <p class="lede">Unfolding your star chart…</p>
</div>
""",
        unsafe_allow_html=True,
    )
