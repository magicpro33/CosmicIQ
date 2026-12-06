"""The CosmicIQ screens: welcome, tonight, circle, bonds, lookup, traveler."""

from __future__ import annotations

import calendar
import json
from typing import Any, Callable

import streamlit as st

from cosmiciq.htmlbits import chips, constellation_svg, esc, meter, moon_svg
from cosmiciq.profile import (
    DEFAULT_TIMEZONE,
    MAX_CHART_BYTES,
    MAX_PEOPLE,
    RELATIONS,
    TIMEZONES,
    ChartError,
    clean_name,
    clean_star_key,
    new_person,
    new_profile,
    normalize,
    parse_month_day,
    timezone_label,
)
from cosmiciq.signs import MONTHS, SIGN_ORDER, cusp_neighbor, get_sign, sign_label, sun_sign
from cosmiciq.sky import (
    Bond,
    bond_between,
    daily_reading,
    local_now,
    pretty_date,
    tomorrow,
)
from cosmiciq.store import StarStore

Commit = Callable[..., None]

PAGES = {
    "today": "Tonight's Sky",
    "circle": "Your Circle",
    "bonds": "Cosmic Bonds",
    "lookup": "Star Lookup",
    "traveler": "Traveler",
}


def _banner(text: str, kind: str = "") -> None:
    st.markdown(f'<div class="banner {kind}">{esc(text)}</div>', unsafe_allow_html=True)


def _go(page: str) -> None:
    st.session_state.nav = page


def zodiac_ring() -> str:
    spans = []
    for index, key in enumerate(SIGN_ORDER):
        spans.append(f'<span style="--i:{index}">{get_sign(key)["glyph"]}</span>')
    return (
        '<div class="orbit" aria-hidden="true"><div class="ring">'
        + "".join(spans)
        + '</div><div class="orbit-core">✦</div></div>'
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
  {zodiac_ring()}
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


def shell(profile: dict[str, Any], commit: Commit, store: StarStore) -> None:
    record = get_sign(profile["sign"])
    if "nav" not in st.session_state:
        st.session_state.nav = "today"
    with st.sidebar:
        st.markdown(
            """
<div class="side-brand">
  <div class="side-star">✦</div>
  <div>
    <div class="wordmark small">COSMICIQ</div>
    <div class="side-tag">a pocket planetarium</div>
  </div>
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
        st.markdown('<p class="eyebrow">Wander</p>', unsafe_allow_html=True)
        st.radio(
            "Wander",
            list(PAGES),
            format_func=lambda key: PAGES[key],
            key="nav",
            label_visibility="collapsed",
        )
        moment = local_now(profile["timezone"])
        st.caption(f"{pretty_date(moment.date())} · {timezone_label(profile['timezone'])}")
        st.caption("The page turns at midnight.")
    page = st.session_state.nav
    if page == "circle":
        circle(profile, commit)
    elif page == "bonds":
        bonds(profile)
    elif page == "lookup":
        lookup(profile)
    elif page == "traveler":
        traveler(profile, commit, store)
    else:
        tonight(profile)


def _greeting(hour: int) -> str:
    if hour < 5:
        return "Still up with the stars"
    if hour < 12:
        return "Good morning"
    if hour < 17:
        return "Good afternoon"
    if hour < 21:
        return "Good evening"
    return "Good night"


def tonight(profile: dict[str, Any]) -> None:
    if st.session_state.pop("just_joined", False):
        _banner(f"The chart has your name on it, {profile['name']}. Your sky is ready.")
    elif st.session_state.pop("show_welcome_back", False):
        _banner(f"Welcome back, {profile['name']}. The sky kept your place.")
    record = get_sign(profile["sign"])
    moment = local_now(profile["timezone"])
    today = moment.date()
    reading = daily_reading(profile["sign"], today)
    st.markdown(
        f"""
<div class="hero">
  <div class="hero-glyph floaty">{esc(record["glyph"])}</div>
  <div>
    <p class="eyebrow">{esc(_greeting(moment.hour))}</p>
    <h1>{esc(profile["name"])}</h1>
    <p class="sign-line">{esc(record["name"])} · {esc(record["element"])} {esc(str(record["modality"]).lower())} · ruled by {esc(record["ruler"])}</p>
    <p class="footnote">{esc(pretty_date(today))} · {esc(timezone_label(profile["timezone"]))} · {esc(reading.moon_name)}</p>
  </div>
  <div>{moon_svg(reading.moon_fraction, reading.moon_name, "tonight")}</div>
</div>
<div class="hairline"></div>
<div class="card">
  <p class="eyebrow">Tonight's reading</p>
  <p class="reading">{esc(reading.paragraph)}</p>
  <p class="footnote">{esc(reading.moon_note)}</p>
  <blockquote class="affirm">{esc(reading.affirmation)}</blockquote>
</div>
<div class="trio">
  <article class="card"><p class="eyebrow">Heart</p><p>{esc(reading.love)}</p></article>
  <article class="card"><p class="eyebrow">Craft</p><p>{esc(reading.craft)}</p></article>
  <article class="card"><p class="eyebrow">Spirit</p><p>{esc(reading.spirit)}</p></article>
</div>
""",
        unsafe_allow_html=True,
    )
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
    st.markdown(
        '<p class="footnote">This page holds still until midnight in your sky time, then it rewrites itself. Sun-sign weather, for wonder. You steer the ship.</p>',
        unsafe_allow_html=True,
    )


def _clear_prefix(prefix: str) -> None:
    for key in list(st.session_state.keys()):
        text = str(key)
        if text.startswith(prefix) and not text.endswith("_save"):
            del st.session_state[text]


def circle(profile: dict[str, Any], commit: Commit) -> None:
    st.markdown(
        """
<p class="eyebrow">Your circle</p>
<h1>Friends, family, and other orbits</h1>
<p class="lede">Add the people who share your sky. Their signs stay on your chart, and the bonds rewrite themselves each day.</p>
""",
        unsafe_allow_html=True,
    )
    people = profile["people"]
    if not people:
        st.markdown(
            """
<div class="card">
  <div class="hero-glyph">✺</div>
  <h2>Your sky has room</h2>
  <p>A circle can be one person or a whole table. Start with someone you actually talk to.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    editing = st.session_state.get("editing")
    for person in people:
        record = get_sign(person["sign"])
        birth = ""
        if person["birthdate"]:
            month, day = parse_month_day(person["birthdate"])
            if month and day:
                birth = f" · birthday {MONTHS[month - 1]} {day}"
        st.markdown(
            f"""
<div class="card">
  <p class="eyebrow">{esc(person["relation"])}</p>
  <h3>{esc(record["glyph"])}  {esc(person["name"])}</h3>
  <p>{esc(record["name"])} · {esc(record["element"])}{esc(birth)}</p>
</div>
""",
            unsafe_allow_html=True,
        )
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
        if editing == person["id"]:
            _person_form(
                f"edit_{person['id']}",
                commit,
                profile,
                title="Redraw their star",
                button="Save changes",
                preset=person,
            )
    st.markdown('<div class="hairline"></div>', unsafe_allow_html=True)
    if len(people) >= MAX_PEOPLE:
        _banner(f"Your circle holds {MAX_PEOPLE} seats, and every seat is taken. Release someone to invite another.")
        return
    _person_form("add", commit, profile, title="Invite someone into your sky", button="Add to the circle")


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
    st.text_input("Their name", key=name_key, placeholder="Jules")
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
        try:
            person = new_person(name, relation, sign, birth)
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
            _clear_prefix("add_")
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
    reports = [
        bond_between(profile["sign"], person["sign"], person["name"], person["relation"], today)
        for person in people
    ]
    reports.sort(key=lambda item: item.today_score, reverse=True)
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
    for report in reports:
        _bond_card(report)


def _bond_card(report: Bond) -> None:
    record = get_sign(report.other_sign)
    axis = f"<p>{esc(report.axis_line)}</p>" if report.axis_line else ""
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
  <p>{esc(report.today_line)}</p>
  <div class="callout"><strong>Try this · </strong>{esc(report.gesture)}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def lookup(profile: dict[str, Any] | None) -> None:
    st.markdown(
        """
<p class="eyebrow">Star lookup</p>
<h1>Ask the sky by sign or birthday</h1>
<p class="lede">The twelve tropical sun signs, with today's weather for whichever one you point at.</p>
""",
        unsafe_allow_html=True,
    )
    mode = st.radio(
        "Look up by",
        ("Birthday", "Sign"),
        horizontal=True,
        key="lookup_by",
    )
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
