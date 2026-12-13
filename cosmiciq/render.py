"""The CosmicIQ screens: welcome, tonight, horizon, circle, bonds, lookup, traveler."""

from __future__ import annotations

import calendar
import json
import uuid
from datetime import date, datetime, time, timedelta
from typing import Any, Callable

import streamlit as st

from cosmiciq.astronomy import (
    PHASE_CYCLE,
    Light,
    NatalLights,
    natal_lights,
    phase_snapshot,
    rare_events,
    upcoming_phases,
)
from cosmiciq.horizon import month_view, year_line, year_tiles
from cosmiciq.htmlbits import (
    brand_logo,
    chips,
    constellation_svg,
    esc,
    event_svg,
    meter,
    moon_svg,
    star_map,
)
from cosmiciq.memory import birthday_bell, sky_latch
from cosmiciq.profile import (
    DEFAULT_TIMEZONE,
    MAX_CHART_BYTES,
    MAX_PEOPLE,
    RELATIONS,
    TIMEZONES,
    REMINDER_DAYS,
    ChartError,
    birthday_watch,
    next_birthday,
    clean_name,
    clean_star_key,
    new_person,
    new_profile,
    normalize,
    parse_month_day,
    timezone_label,
)
from cosmiciq.places import search_places
from cosmiciq.signs import MONTHS, SIGN_ORDER, cusp_neighbor, get_sign, sign_label, sun_sign
from cosmiciq.sky import (
    ELEMENT_MOON,
    Bond,
    bond_between,
    daily_reading,
    local_now,
    natal_score,
    pretty_date,
    tomorrow,
)
from cosmiciq.store import StarStore

Commit = Callable[..., None]

PAGES = {
    "today": "Tonight's Sky",
    "horizon": "Month & Year",
    "moon": "Moon Phase",
    "circle": "Your Circle",
    "bonds": "Cosmic Bonds",
    "lookup": "Star Lookup",
    "traveler": "Traveler",
}


def _banner(text: str, kind: str = "") -> None:
    st.markdown(f'<div class="banner {kind}">{esc(text)}</div>', unsafe_allow_html=True)


def _go(page: str) -> None:
    st.session_state.nav = page


_WANDER_GLYPH = {
    "today": "☾",
    "horizon": "✶",
    "moon": "☽",
    "circle": "✦",
    "bonds": "⚭",
    "lookup": "✧",
    "traveler": "☉",
}


def wander_menu() -> None:
    """The wander choices, pinned to the top of the page."""
    active = st.session_state.get("nav", "today")
    with st.container(
        key="wanderbar",
        horizontal=True,
        wrap=True,
        gap="small",
        vertical_alignment="center",
        horizontal_alignment="center",
    ):
        for key, label in PAGES.items():
            st.button(
                f"{_WANDER_GLYPH[key]}  {label}",
                key=f"wander_{key}",
                on_click=_go,
                args=(key,),
                type="primary" if key == active else "secondary",
                width="content",
            )


def sign_ring(*, sign: str | None = None) -> str:
    """The twelve signs turning in a circle. Pass a sign to mark it in the center."""
    spans = []
    for index, key in enumerate(SIGN_ORDER):
        you = " you" if sign and key == sign else ""
        spans.append(
            f'<span class="sky-sign{you}" style="--i:{index}"><b>{esc(get_sign(key)["glyph"])}</b></span>'
        )
    core = esc(get_sign(sign)["glyph"]) if sign else "✦"
    return (
        '<span class="sky-wheel" aria-hidden="true">'
        f'<span class="sky-ring">{"".join(spans)}</span>'
        f'<span class="sky-core">{core}</span>'
        "</span>"
    )


def sky_wheel(sign: str, *, moon: str = "", rising: str = "", token: str = "") -> str:
    """The traveler's chart, turning until they tap it open."""
    return (
        f'<div class="sky-stage" data-gate="{esc(token)}">'
        '<button type="button" class="sky-gate" aria-label="Open tonight\'s sky">'
        '<span class="sky-shock" aria-hidden="true"></span>'
        f'<span class="sky-chart">{star_map(sign, moon=moon, rising=rising)}</span>'
        '<span class="sky-hint">Tap the sky</span>'
        "</button></div>"
    )


def _month_day(prefix: str, birthdate: str = "") -> tuple[int | None, int | None]:
    preset_month, preset_day = parse_month_day(birthdate)
    month_col, day_col = st.columns(2)
    month_key = f"{prefix}_month"
    month_kwargs: dict[str, Any] = {
        "format_func": lambda month: MONTHS[month - 1],
        "placeholder": "Month",
        "key": month_key,
    }
    if month_key not in st.session_state:
        month_kwargs["index"] = None if preset_month is None else preset_month - 1
    with month_col:
        month = st.selectbox("Month", list(range(1, 13)), **month_kwargs)
    last = calendar.monthrange(2024, month)[1] if month else 31
    days = list(range(1, last + 1))
    day_key = f"{prefix}_day"
    if day_key in st.session_state and st.session_state[day_key] not in days:
        current = st.session_state[day_key]
        if isinstance(current, int) and days:
            st.session_state[day_key] = days[-1]
        else:
            del st.session_state[day_key]
    day_kwargs: dict[str, Any] = {"placeholder": "Day", "key": day_key}
    if day_key not in st.session_state:
        if preset_day and preset_day in days:
            day_kwargs["index"] = preset_day - 1
        else:
            day_kwargs["index"] = None
    with day_col:
        day = st.selectbox("Day", days, **day_kwargs)
    return month, day


def sign_fields(prefix: str, *, birthdate: str = "", sign: str = "", prefer_birthday: bool = True) -> None:
    mode_key = f"{prefix}_mode"
    modes = ("Birthday", "I know my sign")
    mode_kwargs: dict[str, Any] = {"horizontal": True, "key": mode_key}
    if mode_key not in st.session_state:
        mode_kwargs["index"] = 0 if prefer_birthday or birthdate else 1
    mode = st.radio("How should we find the sign?", modes, **mode_kwargs)
    if mode == "Birthday":
        month, day = _month_day(prefix, birthdate)
        if month and day:
            chosen = sun_sign(month, day)
            _preview(chosen, month, day)
        else:
            st.caption("Choose a month and a day. The sign appears as soon as both are set.")
    else:
        sign_key = f"{prefix}_sign"
        sign_kwargs: dict[str, Any] = {
            "format_func": sign_label,
            "placeholder": "Choose a sun sign",
            "key": sign_key,
        }
        if sign_key not in st.session_state:
            sign_kwargs["index"] = None if sign not in SIGN_ORDER else SIGN_ORDER.index(sign)
        chosen = st.selectbox("Sun sign", SIGN_ORDER, **sign_kwargs)
        if chosen:
            _preview(chosen, None, None)


def sign_from_state(prefix: str) -> tuple[str | None, str, str | None]:
    mode = st.session_state.get(f"{prefix}_mode", "Birthday")
    if mode == "Birthday":
        month = st.session_state.get(f"{prefix}_month")
        day = st.session_state.get(f"{prefix}_day")
        if not month or not day:
            return None, "", "Choose a month and a day."
        try:
            chosen = sun_sign(int(month), int(day))
            birth = f"--{int(month):02d}-{int(day):02d}"
        except ValueError as exc:
            return None, "", str(exc)
        return chosen, birth, None
    chosen = st.session_state.get(f"{prefix}_sign")
    if chosen not in SIGN_ORDER:
        return None, "", "Choose a sun sign."
    return str(chosen), "", None


def _preview(sign: str, month: int | None, day: int | None) -> None:
    record = get_sign(sign)
    neighbor = cusp_neighbor(month, day) if month and day else None
    note = ""
    if neighbor:
        other = get_sign(neighbor)
        note = (
            f"<p class='footnote'>This date sits on a cusp beside {esc(other['name'])}. "
            "The Sun can change signs within a day of this edge, depending on the year. "
            "If you have always been the other sign, switch to “I know my sign.”</p>"
        )
    st.markdown(
        f"""
<div class="card">
  <p class="eyebrow">The Sun calls this</p>
  <h2>{esc(record["glyph"])}  {esc(record["name"])}</h2>
  <p>{esc(record["dates"])} · {esc(record["element"])} · {esc(record["modality"])} · ruled by {esc(record["ruler"])}</p>
  <p>{esc(record["portrait"])}</p>
  {note}
</div>
""",
        unsafe_allow_html=True,
    )


def _timezone_box(prefix: str, current: str) -> None:
    zones = list(TIMEZONES)
    known = {zone for zone, _label in zones}
    if current not in known:
        zones = [(current, timezone_label(current)), *zones]
    labels = {zone: label for zone, label in zones}
    key = f"{prefix}_tz"
    kwargs: dict[str, Any] = {
        "format_func": lambda zone: labels[zone],
        "key": key,
    }
    if key not in st.session_state:
        kwargs["index"] = [zone for zone, _label in zones].index(current)
    st.selectbox("Sky time", [zone for zone, _label in zones], **kwargs)


def welcome(commit: Commit, store: StarStore) -> None:
    st.markdown('<style>.block-container{max-width:740px !important;}</style>', unsafe_allow_html=True)
    warning = st.session_state.get("chart_warning")
    if warning:
        _banner(str(warning), "warn")
    if st.session_state.get("memory_failed"):
        _banner(
            "This browser could not open its memory. You can still travel, and a downloaded chart will bring you back.",
            "warn",
        )
    st.markdown(
        f"""
<div class="welcome-hero">
  <div class="welcome-sky">{sign_ring()}</div>
  <h1 class="wordmark">COSMICIQ</h1>
  <p class="lede">Your sign, your people, and a sky that turns the page at midnight.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown('<div class="hairline"></div>', unsafe_allow_html=True)
    st.markdown("##### What should the stars call you?")
    st.text_input(
        "Cosmic name",
        placeholder="Nova, Amir, June…",
        key="welcome_name",
        label_visibility="collapsed",
    )
    sign_fields("welcome", prefer_birthday=True)
    _timezone_box("welcome", DEFAULT_TIMEZONE)
    if st.session_state.get("welcome_error"):
        _banner(str(st.session_state.welcome_error), "warn")

    def join() -> None:
        try:
            name = clean_name(st.session_state.get("welcome_name", ""))
        except ChartError as exc:
            st.session_state.welcome_error = str(exc)
            return
        sign, birth, error = sign_from_state("welcome")
        if error or not sign:
            st.session_state.welcome_error = error or "Choose your sign."
            return
        zone = st.session_state.get("welcome_tz") or DEFAULT_TIMEZONE
        st.session_state.welcome_error = None
        st.session_state.chart_warning = None
        commit(new_profile(name, sign, birth, zone))

    st.button("Step into the sky", type="primary", on_click=join, key="join", width="stretch")
    st.caption("CosmicIQ keeps your chart on this browser, and in a star archive on the server when the disk lasts.")

    with st.expander("The stars already know me"):
        st.text_input("Star key", placeholder="NOVA-A1B2C3", key="restore_key")
        st.caption("Your star key lives on the Traveler page. It finds a chart saved in this server's archive.")

        def restore() -> None:
            if not store.available:
                st.session_state.restore_error = (
                    "The server archive is resting. Restore a downloaded chart instead."
                )
                return
            try:
                key = clean_star_key(st.session_state.get("restore_key", ""))
            except ChartError as exc:
                st.session_state.restore_error = str(exc)
                return
            found = store.get_by_star_key(key)
            if not found:
                st.session_state.restore_error = (
                    "No chart by that key is in this archive. If the host was rebuilt, "
                    "the archive may have been cleared. Restore a downloaded chart, or step in anew."
                )
                return
            st.session_state.restore_error = None
            commit(found)

        if st.session_state.get("restore_error"):
            _banner(str(st.session_state.restore_error), "warn")
        st.button("Find my chart", on_click=restore, key="restore_button")

    with st.expander("Just looking up a sign?"):
        st.caption("Nothing here is saved. Peek, then come back and put your name on the chart.")
        lookup(None)

    with st.expander("Restore a downloaded chart"):
        _upload(commit, replacing=False)


def _upload(commit: Commit, *, replacing: bool) -> None:
    upload = st.file_uploader(
        "CosmicIQ chart file",
        type=["json"],
        key="chart_upload" if not replacing else "chart_replace",
    )
    if replacing:
        st.checkbox("Replace the chart on this browser with this file", key="confirm_replace")
    label = "Restore this chart" if not replacing else "Replace my chart"

    def apply_upload() -> None:
        file_key = "chart_replace" if replacing else "chart_upload"
        chosen = st.session_state.get(file_key)
        if chosen is None:
            st.session_state.upload_error = "Choose a chart file first."
            return
        if replacing and not st.session_state.get("confirm_replace"):
            st.session_state.upload_error = "Tick the box so a restore cannot happen by accident."
            return
        raw = chosen.getvalue()
        if len(raw) > MAX_CHART_BYTES:
            st.session_state.upload_error = "That file is too large to be a CosmicIQ chart."
            return
        try:
            profile = normalize(json.loads(raw.decode("utf-8")))
        except (ChartError, json.JSONDecodeError, UnicodeError):
            st.session_state.upload_error = "That file is not a CosmicIQ chart."
            return
        st.session_state.upload_error = None
        commit(profile)

    if st.session_state.get("upload_error"):
        _banner(str(st.session_state.upload_error), "warn")
    st.button(label, on_click=apply_upload, key="apply_upload" if not replacing else "apply_replace")


def _advanced(profile: dict[str, Any]) -> bool:
    return profile.get("mode") == "advanced"


def _pretty_moment(when: datetime) -> str:
    hour = when.hour % 12 or 12
    suffix = "am" if when.hour < 12 else "pm"
    return f"{pretty_date(when.date())} · {hour}:{when.minute:02d} {suffix}"


def _birth_fields(prefix: str, preset: dict[str, Any] | None, *, allow_known: bool = True) -> None:
    preset = preset or {}
    mode_key = f"{prefix}_placement"
    if allow_known:
        if mode_key not in st.session_state:
            st.session_state[mode_key] = preset.get("placement") or "birth"
        choice = st.radio(
            "Moon and rising",
            ("birth", "known"),
            format_func=lambda item: (
                "Calculate from a birth moment" if item == "birth" else "I already know them"
            ),
            key=mode_key,
        )
    else:
        st.session_state[mode_key] = "birth"
        choice = "birth"
    if choice == "known":
        for label, field in (("Moon sign", "moon_sign"), ("Rising sign", "rising_sign")):
            key = f"{prefix}_{field}"
            kwargs: dict[str, Any] = {
                "format_func": sign_label,
                "placeholder": f"Choose a {label.lower()}",
                "key": key,
            }
            if key not in st.session_state:
                current = preset.get(field) or ""
                kwargs["index"] = None if current not in SIGN_ORDER else SIGN_ORDER.index(current)
            st.selectbox(label, list(SIGN_ORDER), **kwargs)
        return
    year_key = f"{prefix}_year"
    year_kwargs: dict[str, Any] = {
        "min_value": 1900,
        "max_value": 2100,
        "step": 1,
        "key": year_key,
        "placeholder": "Year",
    }
    if year_key not in st.session_state:
        raw_year = str(preset.get("birth_year") or "")
        year_kwargs["value"] = int(raw_year) if raw_year.isdigit() else None
    st.number_input("Birth year", **year_kwargs)
    unknown_key = f"{prefix}_unknown_time"
    if unknown_key not in st.session_state:
        st.session_state[unknown_key] = not bool(preset.get("birth_time"))
    st.checkbox("I don't know the birth time", key=unknown_key)
    if not st.session_state.get(unknown_key):
        time_key = f"{prefix}_time"
        if time_key not in st.session_state:
            raw_time = str(preset.get("birth_time") or "")
            if ":" in raw_time:
                hour_text, minute_text = raw_time.split(":", 1)
                st.session_state[time_key] = time(int(hour_text), int(minute_text))
            else:
                st.session_state[time_key] = time(12, 0)
        st.time_input("Birth time", key=time_key, step=timedelta(minutes=1))
    st.text_input("City", key=f"{prefix}_city_q", placeholder="Austin, Tokyo, Nairobi…")
    include = str(preset.get("birth_place") or "")
    matches = search_places(str(st.session_state.get(f"{prefix}_city_q") or ""), include=include)
    ids = [place.id for place in matches]
    labels = {place.id: place.label for place in matches}
    place_key = f"{prefix}_place"
    if place_key in st.session_state and st.session_state[place_key] not in ids:
        st.session_state[place_key] = None
    place_kwargs: dict[str, Any] = {
        "format_func": lambda place_id: labels.get(place_id, place_id),
        "key": place_key,
        "placeholder": "Choose a city",
    }
    if place_key not in st.session_state:
        place_kwargs["index"] = ids.index(include) if include in ids else None
    if ids:
        st.selectbox("Birthplace", ids, **place_kwargs)
    else:
        st.caption("No city matches yet. Try the city name, or a country.")
    st.caption("A city center is close enough, except on a rising cusp, where a few minutes or a few miles can tip the sign.")


def _advanced_from_state(prefix: str) -> dict[str, str]:
    placement = st.session_state.get(f"{prefix}_placement") or "birth"
    if placement not in ("birth", "known"):
        placement = "birth"
    year = st.session_state.get(f"{prefix}_year")
    year_text = str(int(year)) if isinstance(year, int) else ""
    clock = st.session_state.get(f"{prefix}_time")
    birth_time = ""
    if not st.session_state.get(f"{prefix}_unknown_time") and clock is not None:
        birth_time = clock.strftime("%H:%M")
    place = st.session_state.get(f"{prefix}_place") or ""
    moon = st.session_state.get(f"{prefix}_moon_sign") or ""
    rising = st.session_state.get(f"{prefix}_rising_sign") or ""
    return {
        "placement": placement,
        "birth_year": year_text,
        "birth_time": birth_time,
        "birth_place": place if isinstance(place, str) else "",
        "moon_sign": moon if placement == "known" and moon in SIGN_ORDER else "",
        "rising_sign": rising if placement == "known" and rising in SIGN_ORDER else "",
    }


def _lights_for(record: dict[str, Any], zone: str) -> NatalLights:
    month, day = parse_month_day(str(record.get("birthdate") or ""))
    return natal_lights(
        year=str(record.get("birth_year") or ""),
        month=month,
        day=day,
        birth_time=str(record.get("birth_time") or ""),
        place_id=str(record.get("birth_place") or ""),
        fallback_zone=zone,
        placement=str(record.get("placement") or ""),
        moon_sign=str(record.get("moon_sign") or ""),
        rising_sign=str(record.get("rising_sign") or ""),
    )


def _light_card(title: str, light: Light) -> str:
    if not light.signs:
        return f'<article class="card"><p class="eyebrow">{esc(title)}</p><p>{esc(light.note)}</p></article>'
    names = []
    for sign in light.signs:
        record = get_sign(sign)
        names.append(f"{record['glyph']}  {record['name']}")
    portrait = ""
    if len(light.signs) == 1:
        portrait = f"<p>{esc(get_sign(light.signs[0])['portrait'])}</p>"
    return (
        f'<article class="card"><p class="eyebrow">{esc(title)}</p>'
        f"<h3>{esc('  ·  '.join(names))}</h3>"
        f"<p>{esc(light.note)}</p>{portrait}</article>"
    )


def _show_lights(sun: str, lights: NatalLights) -> None:
    record = get_sign(sun)
    sun_note = str(record["portrait"])
    if lights.sun_sign and lights.sun_sign != sun:
        calculated = get_sign(lights.sun_sign)
        sun_note = (
            f"Your chart keeps {record['name']}. At that birth moment the Sun was in {calculated['name']}. "
            "Cusp years can land a day to either side of the calendar."
        )
    elif lights.sun_note:
        sun_note = lights.sun_note
    sun_card = (
        f'<article class="card"><p class="eyebrow">Sun</p>'
        f"<h3>{esc(record['glyph'])}  {esc(record['name'])}</h3><p>{esc(sun_note)}</p></article>"
    )
    st.markdown(
        '<div class="trio">'
        + sun_card
        + _light_card("Moon", lights.moon)
        + _light_card("Rising", lights.rising)
        + "</div>",
        unsafe_allow_html=True,
    )


def _meeting(kind: str, left: str | None, right: str | None, name: str) -> str:
    if not left or not right:
        return ""
    yours = get_sign(left)
    theirs = get_sign(right)
    score = natal_score(left, right)
    if yours["element"] == theirs["element"]:
        return (
            f"Your {kind} and {name}'s {kind} are both {yours['element']}, "
            "so that layer already knows the steps."
        )
    if score >= 80:
        return (
            f"Your {kind} in {yours['name']} and {name}'s {kind} in {theirs['name']} "
            "catch an easy current."
        )
    if score <= 64:
        return (
            f"Your {kind} in {yours['name']} and {name}'s {kind} in {theirs['name']} "
            "ask for a translation. Different weather, still one sky."
        )
    return (
        f"Your {kind} in {yours['name']} meets {name}'s {kind} in {theirs['name']} "
        "in the middle of the weather."
    )


def shell(profile: dict[str, Any], commit: Commit, store: StarStore) -> None:
    record = get_sign(profile["sign"])
    if "nav" not in st.session_state:
        st.session_state.nav = "today"
    with st.sidebar:
        st.markdown(
            f"""
<div class="side-brand">
  {brand_logo()}
  <div class="wordmark small">COSMICIQ</div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
<div class="mini-traveler">
  <div class="mini-glyph">{esc(record["glyph"])}</div>
  <div>
    <strong>{esc(profile["name"])}</strong>
    <div class="footnote">{esc(record["name"])}</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown('<p class="eyebrow">Chart</p>', unsafe_allow_html=True)
        if st.session_state.get("mode_for") != profile["id"]:
            st.session_state.chart_mode = profile.get("mode") or "basic"
            st.session_state.mode_for = profile["id"]

        def change_mode() -> None:
            chosen = st.session_state.get("chart_mode") or "basic"
            if chosen == (profile.get("mode") or "basic"):
                return
            updated = dict(profile)
            updated["mode"] = chosen
            updated["people"] = [dict(person) for person in profile["people"]]
            commit(updated)

        st.radio(
            "Chart mode",
            ("basic", "advanced"),
            format_func=lambda key: "Basic" if key == "basic" else "Advanced",
            key="chart_mode",
            on_change=change_mode,
            label_visibility="collapsed",
        )
        if _advanced(profile):
            st.caption("Moon and rising are on.")
        else:
            st.caption("Basic is the default. Advanced adds moon and rising.")
        moment = local_now(profile["timezone"])
        st.caption(f"{pretty_date(moment.date())} · {timezone_label(profile['timezone'])}")
        st.caption("The page turns at midnight.")
    wander_menu()
    page = st.session_state.nav
    if page != "today":
        st.session_state.pop("sky_open", None)
        st.session_state.pop("sky_gate", None)
    if page == "horizon":
        horizon_page(profile)
    elif page == "moon":
        moon_page(profile)
    elif page == "circle":
        circle(profile, commit)
    elif page == "bonds":
        bonds(profile)
    elif page == "lookup":
        lookup(profile)
    elif page == "traveler":
        traveler(profile, commit, store)
    else:
        tonight(profile)


def _set_horizon_month(month: int) -> None:
    st.session_state.horizon_month = month


def _set_horizon_year(year: int) -> None:
    st.session_state.horizon_year = year


def horizon_page(profile: dict[str, Any]) -> None:
    record = get_sign(profile["sign"])
    today = local_now(profile["timezone"]).date()
    anchor = today.year
    year = int(st.session_state.get("horizon_year") or anchor)
    year = max(anchor - 1, min(anchor + 1, year))
    month = int(st.session_state.get("horizon_month") or today.month)
    if month < 1 or month > 12:
        month = today.month
    view = month_view(profile["sign"], year, month, today)
    when = " · this month" if view.current else ""
    st.markdown(
        f"""
<div class="hero">
  <div class="hero-glyph floaty">{esc(record["glyph"])}</div>
  <div>
    <p class="eyebrow">{esc(record["name"])}</p>
    <h1>{view.year}</h1>
    <p class="lede">{esc(year_line(profile["sign"]))}</p>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    with st.container(horizontal=True, gap="small", key="horizonyears"):
        st.button(
            str(year - 1),
            key="horizon_prev",
            disabled=year <= anchor - 1,
            on_click=_set_horizon_year,
            args=(year - 1,),
            width=120,
        )
        st.button(
            str(year + 1),
            key="horizon_next",
            disabled=year >= anchor + 1,
            on_click=_set_horizon_year,
            args=(year + 1,),
            width=120,
        )
    st.markdown(
        '<p class="eyebrow">The year</p><p>Tap a month. The gold month is the one open below.</p>',
        unsafe_allow_html=True,
    )
    tiles = year_tiles(profile["sign"], year, today)
    with st.container(key="horizonyear"):
        for start in range(0, len(tiles), 3):
            columns = st.columns(3, gap="small", wrap=False)
            for column, tile in zip(columns, tiles[start : start + 3]):
                label = f"{tile.short} now" if tile.current else f"{tile.short}  {tile.word}"
                with column:
                    st.button(
                        label,
                        key=f"horizon_{year}_{tile.month}",
                        type="primary" if tile.month == month else "secondary",
                        help=f"Open {tile.name}" + (" · this month" if tile.current else ""),
                        on_click=_set_horizon_month,
                        args=(tile.month,),
                        width="stretch",
                    )
    st.markdown(
        f"""
<div class="card">
  <p class="eyebrow">{esc(view.word)}{esc(when)}</p>
  <h2>{esc(view.name)}</h2>
  <p class="reading">{esc(view.theme)}</p>
  <p>{esc(view.modality)}</p>
</div>
<div class="trio">
  <article class="card"><p class="eyebrow">Lean into</p><p>{esc(view.lean)}</p></article>
  <article class="card"><p class="eyebrow">Watch for</p><p>{esc(view.watch)}</p></article>
  <article class="card"><p class="eyebrow">One move</p><p>{esc(view.move)}</p></article>
</div>
<p class="eyebrow">The weeks</p>
<div class="weeks">
{"".join(
    f'<article class="week{" on" if week.current else ""}">'
    f'<div><p class="week-word">{esc(week.word)}</p><p class="footnote">{esc(week.label)}</p></div>'
    f"<p>{esc(week.line)}</p></article>"
    for week in view.weeks
)}
</div>
""",
        unsafe_allow_html=True,
    )


def _chart_marks(record: dict[str, Any], zone: str) -> tuple[str, str]:
    moon = str(record.get("moon_sign") or "")
    rising = str(record.get("rising_sign") or "")
    lights = _lights_for(record, zone)
    if not moon and lights.moon.signs:
        moon = str(lights.moon.signs[0])
    if not rising and lights.rising.signs:
        rising = str(lights.rising.signs[0])
    return moon, rising


def tonight(profile: dict[str, Any]) -> None:
    if st.session_state.pop("just_joined", False):
        _banner(f"The chart has your name on it, {profile['name']}. Your sky is ready.")
    record = get_sign(profile["sign"])
    moment = local_now(profile["timezone"])
    today = moment.date()
    reading = daily_reading(profile["sign"], today)
    if st.session_state.get("sky_open") is not True:
        moon, rising = _chart_marks(profile, profile["timezone"])
        token = st.session_state.setdefault("sky_gate", uuid.uuid4().hex[:8])
        st.markdown(
            sky_wheel(profile["sign"], moon=moon, rising=rising, token=str(token)),
            unsafe_allow_html=True,
        )
        if sky_latch(str(token)):
            st.session_state.sky_open = True
            st.rerun()
        return
    st.markdown(
        f"""
<div class="hero sky-arrive">
  <div class="hero-glyph floaty">{esc(record["glyph"])}</div>
  <div>
    <h1>{esc(profile["name"])}</h1>
    <p class="sign-line">{esc(record["name"])} · {esc(record["element"])} {esc(str(record["modality"]).lower())} · ruled by {esc(record["ruler"])}</p>
    <p class="footnote">{esc(pretty_date(today))} · {esc(timezone_label(profile["timezone"]))} · {esc(reading.moon_name)}</p>
  </div>
  <div>{moon_svg(reading.moon_fraction, reading.moon_name, "tonight")}</div>
</div>
<div class="hairline"></div>
<div class="card sky-arrive">
  <p class="eyebrow">Tonight's reading</p>
  <p class="reading">{esc(reading.paragraph)}</p>
  <p class="footnote">{esc(reading.moon_note)}</p>
  <blockquote class="affirm">{esc(reading.affirmation)}</blockquote>
</div>
<div class="trio sky-arrive">
  <article class="card"><p class="eyebrow">Heart</p><p>{esc(reading.love)}</p></article>
  <article class="card"><p class="eyebrow">Craft</p><p>{esc(reading.craft)}</p></article>
  <article class="card"><p class="eyebrow">Spirit</p><p>{esc(reading.spirit)}</p></article>
</div>
""",
        unsafe_allow_html=True,
    )
    _birthdays_on_home(profile, today)
    if _advanced(profile):
        st.markdown('<p class="eyebrow">Your three lights</p>', unsafe_allow_html=True)
        _show_lights(profile["sign"], _lights_for(profile, profile["timezone"]))
        st.caption("A birth moment, or signs you already know, can be saved on the Traveler page.")
    st.button("Open the moon almanac", on_click=_go, args=("moon",), key="goto_moon")
    st.markdown(
        chips(
            [
                ("Lucky number", str(reading.lucky_number)),
                ("Lucky color", reading.lucky_color),
                ("Bright minute", reading.lucky_time),
                ("Power word", reading.power_word),
                ("Pocket charm", str(record["stone"])),
            ]
        ),
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="card"><p class="eyebrow">One-minute ritual</p><p>{esc(reading.ritual)}</p></div>',
        unsafe_allow_html=True,
    )
    people = profile["people"]
    if people:
        reports = [
            bond_between(profile["sign"], person["sign"], person["name"], person["relation"], today)
            for person in people
        ]
        reports.sort(key=lambda item: item.today_score, reverse=True)
        closest = reports[0]
        their = get_sign(closest.other_sign)
        st.markdown(
            f"""
<div class="card">
  <p class="eyebrow">Closest weather in your circle</p>
  <h3>{esc(their["glyph"])}  {esc(closest.other_name)}</h3>
  <p>{esc(closest.today_line)}</p>
  <p class="footnote">{esc(closest.today_word)} · {closest.today_score} · {esc(closest.natal_title)}</p>
</div>
""",
            unsafe_allow_html=True,
        )
        st.button("See every bond", on_click=_go, args=("bonds",), key="goto_bonds")
    else:
        st.markdown(
            """
<div class="card">
  <p class="eyebrow">Your circle</p>
  <h3>The sky has empty chairs</h3>
  <p>Add a friend, a parent, a crush, the coworker who steals the good snacks. CosmicIQ will read how your signs keep company.</p>
</div>
""",
            unsafe_allow_html=True,
        )
        st.button("Invite someone in", type="primary", on_click=_go, args=("circle",), key="goto_circle")
    with st.expander("Peek at tomorrow's sky"):
        ahead = daily_reading(profile["sign"], tomorrow(today))
        st.markdown(
            f"""
<div class="card">
  <p class="eyebrow">{esc(pretty_date(ahead.day))}</p>
  <p class="reading">{esc(ahead.paragraph)}</p>
  <p class="footnote">{esc(ahead.moon_name)} · power word {esc(ahead.power_word)}</p>
</div>
""",
            unsafe_allow_html=True,
        )


def _birthday_phrase(name: str, relation: str, days: int) -> str:
    who = f"{name}, your {relation.lower()},"
    if days == 0:
        return f"{who} has a birthday today."
    if days == 1:
        return f"{who} has a birthday tomorrow."
    return f"{who} has a birthday in {days} days."


def _birthdays_on_home(profile: dict[str, Any], today: date) -> None:
    people = profile["people"]
    if not people:
        return
    rows = birthday_watch(people, today)
    if not rows:
        st.markdown(
            """
<div class="card">
  <p class="eyebrow">Birthdays</p>
  <p>Add a month and a day for someone in your circle. CosmicIQ will keep the date here, and start a reminder five days before.</p>
</div>
""",
            unsafe_allow_html=True,
        )
        return
    soon = [row for row in rows if row["days"] <= REMINDER_DAYS]
    if soon:
        notices = []
        blocks = []
        for row in soon:
            sign_name = str(get_sign(row["sign"])["name"]) if row["sign"] in SIGN_ORDER else ""
            phrase = _birthday_phrase(row["name"], row["relation"], row["days"])
            when = f"{MONTHS[row['month'] - 1]} {row['day']}"
            blocks.append(
                f"<p><strong>{esc(phrase)}</strong> {esc(when)}"
                + (f" · {esc(sign_name)}." if sign_name else ".")
                + "</p>"
            )
            if row["days"] == 0:
                title = f"{row['name']}'s birthday is today"
            elif row["days"] == 1:
                title = f"{row['name']}'s birthday is tomorrow"
            else:
                title = f"{row['name']}'s birthday is in {row['days']} days"
            notices.append(
                {
                    "id": f"{row['id']}:{today.isoformat()}",
                    "title": title,
                    "body": f"{phrase} {when}. {sign_name}".strip(),
                }
            )
        st.markdown(
            '<div class="banner"><p class="eyebrow">Birthday watch</p>'
            + "".join(blocks)
            + "</div>",
            unsafe_allow_html=True,
        )
        birthday_bell(notices)


def _toggle_seat(person_id: str) -> None:
    if st.session_state.get("circle_open") == person_id:
        st.session_state.circle_open = None
    else:
        st.session_state.circle_open = person_id
    st.session_state.editing = None
    st.session_state.confirm_release = None


def _member_breakdown(profile: dict[str, Any], person: dict[str, Any], commit: Commit) -> None:
    record = get_sign(person["sign"])
    month, day = parse_month_day(person.get("birthdate") or "")
    birthday = ""
    if month and day:
        when, days = next_birthday(month, day, local_now(profile["timezone"]).date())
        birthday = _birthday_phrase(person["name"], person["relation"], days)
        birthday = f"{MONTHS[month - 1]} {day}. {birthday}"
    else:
        birthday = "No birthday on the chart yet. Edit them to add a month and a day."
    lights = ""
    if _advanced(profile):
        found = _lights_for(person, profile["timezone"])
        bits = []
        if found.moon.signs:
            bits.append("Moon " + ", ".join(str(get_sign(sign)["name"]) for sign in found.moon.signs))
        if found.rising.signs:
            bits.append("Rising " + ", ".join(str(get_sign(sign)["name"]) for sign in found.rising.signs))
        if bits:
            lights = f"<p>{esc(' · '.join(bits))}</p>"
    st.markdown(
        f"""
<div class="card">
  <p class="eyebrow">{esc(person["relation"])}</p>
  <h2>{esc(record["glyph"])}  {esc(person["name"])}</h2>
  <p>{esc(birthday)}</p>
  {lights}
</div>
""",
        unsafe_allow_html=True,
    )
    _dossier(person["sign"], profile)
    left, right = st.columns(2)
    with left:
        st.button(
            "Edit",
            key=f"editbtn_{person['id']}",
            on_click=lambda pid=person["id"]: st.session_state.update(editing=pid),
            width="stretch",
        )
    with right:
        st.button(
            "Let them drift",
            key=f"drift_{person['id']}",
            on_click=lambda pid=person["id"]: st.session_state.update(confirm_release=pid),
            width="stretch",
        )
    if st.session_state.get("confirm_release") == person["id"]:
        st.caption(f"Release {person['name']} from your circle?")

        def release(pid: str = person["id"]) -> None:
            updated = dict(profile)
            updated["people"] = [item for item in profile["people"] if item["id"] != pid]
            st.session_state.confirm_release = None
            st.session_state.editing = None
            st.session_state.circle_open = None
            commit(updated)

        stay_l, stay_r = st.columns(2)
        with stay_l:
            st.button("Yes, release", key=f"yes_{person['id']}", on_click=release, type="primary")
        with stay_r:
            st.button(
                "Keep them",
                key=f"keep_{person['id']}",
                on_click=lambda: st.session_state.update(confirm_release=None),
            )
    if st.session_state.get("editing") == person["id"]:
        _person_form(
            f"edit_{person['id']}",
            commit,
            profile,
            title="Redraw their star",
            button="Save changes",
            preset=person,
        )


def circle(profile: dict[str, Any], commit: Commit) -> None:
    st.markdown(
        """
<p class="eyebrow">Your circle</p>
<h1>Friends, family, and other orbits</h1>
<p class="lede">Add the people who share your sky. Their signs stay on your chart, and the bonds rewrite themselves each day.</p>
""",
        unsafe_allow_html=True,
    )
    if _advanced(profile):
        st.caption("Advanced can also keep a moon sign and a rising sign for each person.")
    people = profile["people"]
    if len(people) >= MAX_PEOPLE:
        _banner(f"Your circle holds {MAX_PEOPLE} seats, and every seat is taken. Release someone to invite another.")
    else:
        generation = int(st.session_state.get("add_generation", 0))
        _person_form(
            f"add{generation}",
            commit,
            profile,
            title="Invite someone into your sky",
            button="Add to the circle",
        )
    st.markdown('<div class="hairline"></div>', unsafe_allow_html=True)
    if not people:
        st.markdown(
            """
<div class="card">
  <p class="eyebrow">The circle</p>
  <h2>Your sky has room</h2>
  <p>A circle can be one person or a whole table. The invite stays up here. People you add appear below, as small stars.</p>
</div>
""",
            unsafe_allow_html=True,
        )
        return
    st.markdown('<p class="eyebrow">The circle</p>', unsafe_allow_html=True)
    open_id = st.session_state.get("circle_open")
    if open_id and all(person["id"] != open_id for person in people):
        open_id = None
        st.session_state.circle_open = None
    per_row = 4
    for start in range(0, len(people), per_row):
        columns = st.columns(per_row)
        for column, person in zip(columns, people[start : start + per_row]):
            record = get_sign(person["sign"])
            short = person["name"] if len(person["name"]) <= 14 else person["name"][:13] + "…"
            label = f"{record['glyph']}  {short}"
            month, day = parse_month_day(person.get("birthdate") or "")
            if month and day:
                _when, days = next_birthday(month, day, local_now(profile["timezone"]).date())
                if days <= REMINDER_DAYS:
                    label = f"✦ {label}"
            with column:
                st.button(
                    label,
                    key=f"seat_{person['id']}",
                    help=f"{person['name']} · {record['name']} · {person['relation']}",
                    type="primary" if person["id"] == open_id else "secondary",
                    on_click=_toggle_seat,
                    args=(person["id"],),
                    width="stretch",
                )
    chosen = next((person for person in people if person["id"] == st.session_state.get("circle_open")), None)
    if chosen is None:
        return
    _member_breakdown(profile, chosen, commit)


def _person_form(
    prefix: str,
    commit: Commit,
    profile: dict[str, Any],
    *,
    title: str,
    button: str,
    preset: dict[str, str] | None = None,
) -> None:
    st.markdown(f"<h3>{esc(title)}</h3>", unsafe_allow_html=True)
    name_key = f"{prefix}_name"
    if preset and name_key not in st.session_state:
        st.session_state[name_key] = preset["name"]
    st.text_input("Their name", key=name_key, placeholder="A name")
    relation_key = f"{prefix}_relation"
    relation_kwargs: dict[str, Any] = {"key": relation_key}
    if relation_key not in st.session_state:
        current = preset["relation"] if preset else "Friend"
        relation_kwargs["index"] = RELATIONS.index(current) if current in RELATIONS else 0
    st.selectbox("They are your…", RELATIONS, **relation_kwargs)
    sign_fields(
        prefix,
        birthdate=preset["birthdate"] if preset else "",
        sign=preset["sign"] if preset else "",
        prefer_birthday=bool(preset and preset.get("birthdate")) or preset is None,
    )
    if _advanced(profile):
        st.markdown('<p class="eyebrow">Moon and rising</p>', unsafe_allow_html=True)
        _birth_fields(prefix, preset)
    error_key = f"{prefix}_error"
    if st.session_state.get(error_key):
        _banner(str(st.session_state[error_key]), "warn")

    def save() -> None:
        try:
            name = clean_name(st.session_state.get(name_key, ""))
        except ChartError as exc:
            st.session_state[error_key] = str(exc)
            return
        sign, birth, error = sign_from_state(prefix)
        if error or not sign:
            st.session_state[error_key] = error or "Choose a sign."
            return
        relation = st.session_state.get(relation_key) or "Friend"
        extra: dict[str, str] = {}
        if _advanced(profile):
            extra = _advanced_from_state(prefix)
        elif preset:
            extra = {
                "placement": preset.get("placement", ""),
                "birth_year": preset.get("birth_year", ""),
                "birth_time": preset.get("birth_time", ""),
                "birth_place": preset.get("birth_place", ""),
                "moon_sign": preset.get("moon_sign", ""),
                "rising_sign": preset.get("rising_sign", ""),
            }
        try:
            person = new_person(name, relation, sign, birth, **extra)
        except ChartError as exc:
            st.session_state[error_key] = str(exc)
            return
        updated = dict(profile)
        people = [dict(item) for item in profile["people"]]
        if preset:
            person["id"] = preset["id"]
            people = [person if item["id"] == preset["id"] else item for item in people]
            st.session_state.editing = None
        else:
            if len(people) >= MAX_PEOPLE:
                st.session_state[error_key] = f"Your circle already holds {MAX_PEOPLE}."
                return
            people.append(person)
            st.session_state.add_generation = int(st.session_state.get("add_generation", 0)) + 1
        updated["people"] = people
        st.session_state[error_key] = None
        commit(updated)

    st.button(button, type="primary", on_click=save, key=f"{prefix}_save")


def bonds(profile: dict[str, Any]) -> None:
    st.markdown(
        """
<p class="eyebrow">Cosmic bonds</p>
<h1>How your sky meets theirs</h1>
<p class="lede">A sun-sign reading of temperament, plus today's weather between you. It is a conversation starter, not a verdict.</p>
""",
        unsafe_allow_html=True,
    )
    people = profile["people"]
    if not people:
        st.markdown(
            """
<div class="card">
  <h2>No orbits yet</h2>
  <p>Add someone to your circle and the lines between your stars will draw themselves.</p>
</div>
""",
            unsafe_allow_html=True,
        )
        st.button("Open your circle", type="primary", on_click=_go, args=("circle",), key="bonds_to_circle")
        return
    today = local_now(profile["timezone"]).date()
    user = get_sign(profile["sign"])
    paired = [
        (
            person,
            bond_between(profile["sign"], person["sign"], person["name"], person["relation"], today),
        )
        for person in people
    ]
    paired.sort(key=lambda item: item[1].today_score, reverse=True)
    reports = [report for _person, report in paired]
    drawn = [
        (person["name"], str(get_sign(person["sign"])["glyph"]))
        for person in people[:8]
    ]
    st.markdown(
        constellation_svg(profile["name"], str(user["glyph"]), drawn),
        unsafe_allow_html=True,
    )
    words: dict[str, int] = {}
    for report in reports:
        words[report.today_word] = words.get(report.today_word, 0) + 1
    summary = ", ".join(f"{count} {word.lower()}" for word, count in words.items())
    st.caption(f"Today in the circle: {summary}.")
    user_lights = _lights_for(profile, profile["timezone"]) if _advanced(profile) else None
    for person, report in paired:
        _bond_card(report, person, user_lights, profile["timezone"] if _advanced(profile) else "")


def _bond_card(
    report: Bond,
    person: dict[str, Any] | None = None,
    user_lights: NatalLights | None = None,
    zone: str = "",
) -> None:
    record = get_sign(report.other_sign)
    axis = f"<p>{esc(report.axis_line)}</p>" if report.axis_line else ""
    meetings = ""
    if user_lights is not None and person is not None:
        theirs = _lights_for(person, zone)
        lines = [
            _meeting(
                "moon",
                user_lights.moon.signs[0] if len(user_lights.moon.signs) == 1 else None,
                theirs.moon.signs[0] if len(theirs.moon.signs) == 1 else None,
                person["name"],
            ),
            _meeting(
                "rising",
                user_lights.rising.signs[0] if len(user_lights.rising.signs) == 1 else None,
                theirs.rising.signs[0] if len(theirs.rising.signs) == 1 else None,
                person["name"],
            ),
        ]
        meetings = "".join(f"<p>{esc(line)}</p>" for line in lines if line)
    st.markdown(
        f"""
<div class="card">
  <p class="eyebrow">{esc(report.relation)} · {esc(report.natal_title)}</p>
  <h3>{esc(record["glyph"])}  {esc(report.other_name)} · {esc(record["name"])}</h3>
  <p class="score-line"><strong>{report.today_score}</strong> · {esc(report.today_word)} today</p>
  {meter(report.today_score)}
  <p class="footnote">Natal bond {report.natal_score} · {esc(report.natal_title)}. Today's number drifts a little after midnight and stays in the same sky.</p>
  <p>{esc(report.element_line)}</p>
  <p>{esc(report.modality_line)}</p>
  {axis}
  {meetings}
  <p>{esc(report.today_line)}</p>
  <div class="callout"><strong>Try this · </strong>{esc(report.gesture)}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def moon_page(profile: dict[str, Any]) -> None:
    moment = local_now(profile["timezone"])
    sky = phase_snapshot(moment)
    record = get_sign(sky.sign)
    age_days = int(sky.age_days)
    age_hours = int(round((sky.age_days - age_days) * 24))
    lit = int(round(sky.illumination * 100))
    distance = f"{sky.distance_km:,.0f} km"
    pills = "".join(
        f'<span class="{"on" if name == sky.name else ""}">{esc(name)}</span>'
        for name in PHASE_CYCLE
    )
    element = str(get_sign(profile["sign"])["element"])
    st.markdown(
        f"""
<p class="eyebrow">Moon phase</p>
<div class="hero">
  <div class="moon-large">{moon_svg(sky.fraction, sky.name, "phase-now")}</div>
  <div>
    <p class="eyebrow">{esc(_pretty_moment(moment))}</p>
    <h1>{esc(sky.name)}</h1>
    <p class="sign-line">{lit}% lit · {age_days} days {age_hours} hours old · {esc(distance)}</p>
    <p>{esc(record["glyph"])}  The Moon is in {esc(record["name"])}, {sky.degree:.0f}° along.</p>
  </div>
</div>
<div class="phase-path">{pills}</div>
<div class="card">
  <p class="eyebrow">What this phase holds</p>
  <p class="reading">{esc(sky.story)}</p>
  <p>{esc(sky.sign_line)}</p>
  <p>{esc(ELEMENT_MOON[element])} With your {esc(get_sign(profile["sign"])["name"])} sun, that is the useful piece.</p>
  <p class="footnote">The Moon is {esc(sky.distance_word)}. This phase began near {esc(_pretty_moment(sky.previous_at))} and gives way to {esc(sky.next_name)} around {esc(_pretty_moment(sky.next_at))}.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown(
        """
<p class="eyebrow">What the future phases hold</p>
<h2>The next turns of the moon</h2>
<p>These are the coming new moons, quarters, and full moons in your sky time. The sentence under each one is the weather of that phase and the nights that follow it.</p>
""",
        unsafe_allow_html=True,
    )
    for index, mark in enumerate(upcoming_phases(moment, 6)):
        st.markdown(
            f"""
<div class="card phase-card">
  <div>{moon_svg(mark.fraction, mark.name, "ahead" + str(index))}</div>
  <div>
    <p class="eyebrow">{esc(_pretty_moment(mark.when))}</p>
    <p class="event-title">{esc(mark.name)}</p>
    <p>{esc(mark.holds)}</p>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
    events = rare_events(moment, days=540)
    st.markdown(
        """
<div class="hairline"></div>
<p class="eyebrow">Rare upcoming events</p>
<h2>Uncommon moons</h2>
<p>Supermoons, micromoons, blue moons, black moons, and eclipses through the next year and a half. Times are the moment of the full moon, the new moon, or the greatest eclipse, in your sky time. A solar eclipse is only dramatic on its path, and it needs a filter made for the Sun.</p>
""",
        unsafe_allow_html=True,
    )
    if not events:
        st.markdown(
            '<div class="card"><p>The next year and a half is quiet. Ordinary moons are still worth looking up for.</p></div>',
            unsafe_allow_html=True,
        )
        return
    for index, event in enumerate(events):
        st.markdown(
            f"""
<div class="card event">
  <div>{event_svg(event.kind, event.title, "rare" + str(index))}</div>
  <div>
    <p class="eyebrow">{esc(_pretty_moment(event.when))}</p>
    <p class="event-title">{esc(event.title)}</p>
    <p>{esc(event.body)}</p>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )


def lookup(profile: dict[str, Any] | None) -> None:
    st.markdown(
        """
<p class="eyebrow">Star lookup</p>
<h1>Ask the sky by sign or birthday</h1>
""",
        unsafe_allow_html=True,
    )
    advanced = bool(profile and _advanced(profile))
    options = ("Birthday", "Sign", "Birth moment") if advanced else ("Birthday", "Sign")
    if st.session_state.get("lookup_by") not in options:
        st.session_state.lookup_by = "Birthday"
    mode = st.radio(
        "Look up by",
        options,
        horizontal=True,
        key="lookup_by",
    )
    if mode == "Birth moment":
        st.caption("A year, a clock time, and a city open the moon sign and the rising sign. The sun sign here is the Sun's real place that moment.")
        month, day = _month_day("born")
        _birth_fields("born", None, allow_known=False)
        fields = _advanced_from_state("born")
        if not (month and day and fields["birth_year"]):
            st.caption("Choose a year, a month, and a day.")
            return
        lights = natal_lights(
            year=fields["birth_year"],
            month=month,
            day=day,
            birth_time=fields["birth_time"],
            place_id=fields["birth_place"],
            fallback_zone=profile["timezone"] if profile else "America/New_York",
            placement="birth",
            moon_sign="",
            rising_sign="",
        )
        if lights.sun_sign:
            _show_lights(lights.sun_sign, lights)
            _dossier(lights.sun_sign, profile)
        else:
            st.markdown(
                f'<div class="card"><p>{esc(lights.moon.note)}</p><p>{esc(lights.rising.note)}</p></div>',
                unsafe_allow_html=True,
            )
        return
    if mode == "Birthday":
        month, day = _month_day("lookup")
        if month and day:
            birthday_sign = sun_sign(month, day)
            neighbor = cusp_neighbor(month, day)
            if neighbor:
                other = get_sign(neighbor)
                st.caption(
                    f"Cusp day. The calendar says {get_sign(birthday_sign)['name']}, "
                    f"and {other['name']} is the neighbor if your year placed the Sun a day over."
                )
            _dossier(birthday_sign, profile)
        else:
            st.caption("Choose a month and a day.")
        return
    if "spotlight" not in st.session_state and profile:
        st.session_state.spotlight = profile["sign"]
    st.markdown("##### By sign")
    for row in range(4):
        columns = st.columns(3)
        for column, key in zip(columns, SIGN_ORDER[row * 3 : (row + 1) * 3]):
            record = get_sign(key)
            with column:
                st.button(
                    f"{record['glyph']}  {record['name']}",
                    key=f"spot_{key}",
                    on_click=lambda chosen=key: st.session_state.update(spotlight=chosen),
                    width="stretch",
                )
    spotlight = st.session_state.get("spotlight")
    if not spotlight:
        st.markdown(
            '<div class="card"><p>Choose a sign and the dossier opens.</p></div>',
            unsafe_allow_html=True,
        )
        return
    if profile and spotlight != profile["sign"]:
        st.button("Back to my sign", on_click=lambda: st.session_state.update(spotlight=profile["sign"]), key="back_sign")
    _dossier(spotlight, profile)


def _dossier(sign: str, profile: dict[str, Any] | None) -> None:
    record = get_sign(sign)
    day = local_now(profile["timezone"] if profile else DEFAULT_TIMEZONE).date()
    reading = daily_reading(sign, day)
    traits = "".join(f'<span class="trait">{esc(trait)}</span>' for trait in record["traits"])
    strengths = "".join(f"<li>{esc(item)}</li>" for item in record["strengths"])
    edges = "".join(f"<li>{esc(item)}</li>" for item in record["edges"])
    mine = ""
    if profile and profile["sign"] == sign:
        mine = "<p class='footnote'>This is your sign.</p>"
    elif profile:
        report = bond_between(profile["sign"], sign, str(record["name"]), "Friend", day)
        mine = (
            f"<p><strong>How this meets you · </strong>{esc(report.natal_title)}. {esc(report.element_line)}</p>"
        )
    st.markdown(
        f"""
<div class="hairline"></div>
<div class="hero">
  <div class="hero-glyph floaty">{esc(record["glyph"])}</div>
  <div>
    <p class="eyebrow">{esc(record["dates"])}</p>
    <h1>{esc(record["name"])}</h1>
    <p class="sign-line">{esc(record["element"])} · {esc(record["modality"])} · ruled by {esc(record["ruler"])}</p>
    {mine}
  </div>
  <div>{moon_svg(reading.moon_fraction, reading.moon_name, "lookup" + sign)}</div>
</div>
<div class="trait-row">{traits}</div>
<div class="card"><p>{esc(record["portrait"])}</p></div>
<div class="trio">
  <article class="card"><p class="eyebrow">Gifts</p><ul>{strengths}</ul></article>
  <article class="card"><p class="eyebrow">Growing edges</p><ul>{edges}</ul></article>
  <article class="card"><p class="eyebrow">Pocket charm</p><p>{esc(str(record["stone"]).title())}, just for fun. A small object to keep in a pocket, not a prescription.</p></article>
</div>
<div class="card">
  <p class="eyebrow">In love and in friendship</p>
  <p>{esc(record["love"])}</p>
  <p>{esc(record["friendship"])}</p>
</div>
<div class="card">
  <p class="eyebrow">Today for {esc(record["name"])}</p>
  <p class="reading">{esc(reading.paragraph)}</p>
  <p class="footnote">{esc(reading.moon_name)}, {int(round(reading.moon_illumination * 100))}% lit · {esc(reading.moon_note)}</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown(
        chips(
            [
                ("Lucky number", str(reading.lucky_number)),
                ("Lucky color", reading.lucky_color),
                ("Power word", reading.power_word),
            ]
        ),
        unsafe_allow_html=True,
    )


def traveler(profile: dict[str, Any], commit: Commit, store: StarStore) -> None:
    record = get_sign(profile["sign"])
    st.markdown(
        f"""
<p class="eyebrow">Traveler</p>
<h1>{esc(profile["name"])}</h1>
<p class="lede">{esc(record["glyph"])} {esc(record["name"])} · chart {esc(profile["star_key"])}</p>
""",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
<div class="card">
  <p class="eyebrow">Star key</p>
  <h2>{esc(profile["star_key"])}</h2>
  <p>Write this down if you want another browser to find you in this server's archive. This browser already recognizes you without it.</p>
  <p class="footnote">A downloaded chart is the copy that survives a cleared browser and a rebuilt server.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    if not store.available:
        st.caption("The server archive is resting. This browser still remembers you.")
    st.markdown("##### Redraw your chart")
    name_key = "traveler_name"
    if name_key not in st.session_state:
        st.session_state[name_key] = profile["name"]
    st.text_input("Cosmic name", key=name_key)
    sign_fields("traveler", birthdate=profile.get("birthdate") or "", sign=profile["sign"], prefer_birthday=bool(profile.get("birthdate")))
    _timezone_box("traveler", profile["timezone"])
    if _advanced(profile):
        st.markdown('<p class="eyebrow">Moon and rising</p>', unsafe_allow_html=True)
        _birth_fields("traveler", profile)
        chosen, birth, _error = sign_from_state("traveler")
        month, day = parse_month_day(birth) if birth else (None, None)
        fields = _advanced_from_state("traveler")
        preview = natal_lights(
            year=fields["birth_year"],
            month=month,
            day=day,
            birth_time=fields["birth_time"],
            place_id=fields["birth_place"],
            fallback_zone=str(st.session_state.get("traveler_tz") or profile["timezone"]),
            placement=fields["placement"],
            moon_sign=fields["moon_sign"],
            rising_sign=fields["rising_sign"],
        )
        _show_lights(chosen or profile["sign"], preview)
    if st.session_state.get("traveler_error"):
        _banner(str(st.session_state.traveler_error), "warn")

    def save_traveler() -> None:
        try:
            name = clean_name(st.session_state.get(name_key, ""))
        except ChartError as exc:
            st.session_state.traveler_error = str(exc)
            return
        sign, birth, error = sign_from_state("traveler")
        if error or not sign:
            st.session_state.traveler_error = error or "Choose your sign."
            return
        updated = dict(profile)
        updated["name"] = name
        updated["sign"] = sign
        updated["birthdate"] = birth
        updated["timezone"] = st.session_state.get("traveler_tz") or profile["timezone"]
        updated["people"] = list(profile["people"])
        if _advanced(profile):
            updated.update(_advanced_from_state("traveler"))
        st.session_state.traveler_error = None
        commit(updated)

    st.button("Save my sky", type="primary", on_click=save_traveler, key="save_traveler")
    payload = json.dumps(profile, ensure_ascii=False, indent=2)
    st.download_button(
        "Download my chart",
        data=payload,
        file_name=f"cosmiciq-{profile['star_key']}.json",
        mime="application/json",
        key="download_chart",
    )
    st.markdown("##### Restore a file")
    _upload(commit, replacing=True)
    st.markdown('<div class="hairline"></div>', unsafe_allow_html=True)
    st.markdown("##### Leave")
    st.caption("Leaving forgets you on this browser. The server archive keeps the star key unless you erase it.")
    st.checkbox("I want this browser to forget me", key="confirm_leave")

    def leave() -> None:
        if not st.session_state.get("confirm_leave"):
            st.session_state.leave_error = "Tick the box first, so a slip of the hand cannot close the chart."
            return
        st.session_state.leave_error = None
        st.session_state.nav = "today"
        commit(None)

    if st.session_state.get("leave_error"):
        _banner(str(st.session_state.leave_error), "warn")
    st.button("Forget me on this browser", on_click=leave, key="leave_browser")
    st.checkbox("Also erase the server archive for this star key", key="confirm_erase")

    def erase() -> None:
        if not st.session_state.get("confirm_erase") or not st.session_state.get("confirm_leave"):
            st.session_state.leave_error = "Tick both boxes to erase the archive and this browser."
            return
        st.session_state.leave_error = None
        commit(None, erase_id=profile["id"])

    st.button("Erase the archive too", on_click=erase, key="erase_archive")
