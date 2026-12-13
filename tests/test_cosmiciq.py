"""Sky math, charts, and the little bits of markup that must stay safe."""

from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from cosmiciq.astronomy import natal_lights, rare_events, upcoming_phases
from cosmiciq.htmlbits import HOME_URL, brand_logo, chips, constellation_svg, event_svg, moon_svg
from cosmiciq.profile import (
    REMINDER_DAYS,
    ChartError,
    birthday_watch,
    clean_name,
    make_star_key,
    new_person,
    new_profile,
    next_birthday,
    normalize,
    profile_from_storage,
)
from cosmiciq.places import search_places
from cosmiciq.horizon import month_spans, month_view, year_line, year_tiles
from cosmiciq.signs import SIGN_ORDER, cusp_neighbor, sun_sign
from cosmiciq.sky import (
    bond_between,
    daily_reading,
    moon_phase,
    natal_score,
)
from cosmiciq.store import StarStore


def test_every_day_has_one_sign() -> None:
    for year in (2024, 2025):
        seen = {sign: 0 for sign in SIGN_ORDER}
        day = date(year, 1, 1)
        while day.year == year:
            sign = sun_sign(day.month, day.day)
            assert sign in SIGN_ORDER
            seen[sign] += 1
            day += timedelta(days=1)
        assert all(count >= 29 for count in seen.values())


@pytest.mark.parametrize(
    ("month", "day", "sign"),
    [
        (1, 1, "capricorn"),
        (1, 19, "capricorn"),
        (1, 20, "aquarius"),
        (2, 18, "aquarius"),
        (2, 19, "pisces"),
        (2, 29, "pisces"),
        (3, 20, "pisces"),
        (3, 21, "aries"),
        (4, 19, "aries"),
        (4, 20, "taurus"),
        (5, 20, "taurus"),
        (5, 21, "gemini"),
        (6, 20, "gemini"),
        (6, 21, "cancer"),
        (7, 22, "cancer"),
        (7, 23, "leo"),
        (8, 22, "leo"),
        (8, 23, "virgo"),
        (9, 22, "virgo"),
        (9, 23, "libra"),
        (10, 22, "libra"),
        (10, 23, "scorpio"),
        (11, 21, "scorpio"),
        (11, 22, "sagittarius"),
        (12, 21, "sagittarius"),
        (12, 22, "capricorn"),
        (12, 31, "capricorn"),
    ],
)
def test_sign_boundaries(month: int, day: int, sign: str) -> None:
    assert sun_sign(month, day) == sign


def test_impossible_days_are_refused() -> None:
    with pytest.raises(ValueError):
        sun_sign(2, 30)
    with pytest.raises(ValueError):
        sun_sign(4, 31)
    with pytest.raises(ValueError):
        sun_sign(13, 1)


def test_cusps_name_the_neighbor() -> None:
    assert cusp_neighbor(1, 19) == "aquarius"
    assert cusp_neighbor(1, 20) == "capricorn"
    assert cusp_neighbor(3, 20) == "aries"
    assert cusp_neighbor(3, 21) == "pisces"
    assert cusp_neighbor(7, 4) is None
    assert cusp_neighbor(1, 1) is None


def test_leap_day_is_pisces_and_non_leap_february_still_maps() -> None:
    assert calendar.monthrange(2025, 2)[1] == 28
    assert sun_sign(2, 28) == "pisces"


def test_daily_reading_holds_still_then_turns() -> None:
    today = date(2026, 12, 5)
    for sign in SIGN_ORDER:
        first = daily_reading(sign, today)
        assert first == daily_reading(sign, today)
        assert first.paragraph
        assert 1 <= first.lucky_number <= 99
        nxt = daily_reading(sign, today + timedelta(days=1))
        assert nxt.paragraph != first.paragraph
        assert "{" not in first.paragraph


def test_month_and_year_cover_the_sign() -> None:
    today = date(2026, 12, 5)
    for sign in SIGN_ORDER:
        line = year_line(sign)
        assert line
        assert "{" not in line
        tiles = year_tiles(sign, 2026, today)
        assert [tile.month for tile in tiles] == list(range(1, 13))
        assert sum(tile.current for tile in tiles) == 1
        assert tiles[11].current
        assert tiles[11].word == "Hearth"
        for month in range(1, 13):
            view = month_view(sign, 2026, month, today)
            assert view.name
            assert view.theme and view.lean and view.watch and view.move
            assert view.modality
            assert "{" not in view.theme + view.lean + view.watch + view.move
            spans = month_spans(2026, month)
            assert [(week.start, week.end) for week in view.weeks] == spans
            days = []
            cursor = spans[0][0]
            last = spans[-1][1]
            while cursor <= last:
                days.append(cursor)
                cursor += timedelta(days=1)
            assert days[0].day == 1
            assert days[-1].day == calendar.monthrange(2026, month)[1]
            assert len(days) == days[-1].day
            assert all("{" not in week.line for week in view.weeks)
            assert sum(week.current for week in view.weeks) == (1 if month == 12 else 0)
        december = month_view(sign, 2026, 12, today)
        assert december.weeks[0].current
        assert december.current
        assert not month_view(sign, 2027, 12, today).current


def test_bonds_cover_every_pair_and_relation() -> None:
    relations = (
        "Partner",
        "Crush",
        "Friend",
        "Best friend",
        "Family",
        "Parent",
        "Sibling",
        "Child",
        "Coworker",
        "Roommate",
    )
    day = date(2026, 12, 5)
    for left in SIGN_ORDER:
        for right in SIGN_ORDER:
            for relation in relations:
                bond = bond_between(left, right, "Jules {star}", relation, day)
                assert 36 <= bond.today_score <= 96
                assert bond.today_line
                assert bond.gesture
                assert "{name}" not in bond.today_line
                assert "Jules {star}" in bond.today_line or "Jules {star}" in bond.modality_line
                assert "You keeps" not in bond.modality_line
                assert "You starts" not in bond.modality_line
                assert "You rewrites" not in bond.modality_line
                assert "each keeps" not in bond.modality_line
                assert "each starts" not in bond.modality_line
                assert "each rewrites" not in bond.modality_line


def test_familiar_pairs_score_the_way_the_sky_usually_does() -> None:
    assert natal_score("aries", "libra") == 74
    assert natal_score("leo", "aquarius") == 74
    assert natal_score("aries", "leo") > natal_score("aries", "cancer")
    assert natal_score("taurus", "virgo") > natal_score("taurus", "leo")
    same = bond_between("leo", "leo", "Nova", "Friend", date(2026, 1, 1))
    later = bond_between("leo", "leo", "Nova", "Friend", date(2026, 1, 2))
    assert same.natal_score == later.natal_score
    assert abs(same.today_score - same.natal_score) <= 5


def test_reference_moons() -> None:
    new_moon = moon_phase(date(2000, 1, 6))
    full_moon = moon_phase(date(2000, 1, 21))
    assert float(new_moon["illumination"]) < 0.08
    assert float(full_moon["illumination"]) > 0.9
    assert "New" in str(new_moon["name"]) or float(new_moon["fraction"]) < 0.05 or float(new_moon["fraction"]) > 0.95


def test_moon_drawing_changes_with_phase() -> None:
    new = moon_svg(0.0, "New Moon", "a")
    full = moon_svg(0.5, "Full Moon", "b")
    assert new != full
    assert "New Moon" in new
    assert "<script" not in new


def test_names_cannot_break_the_markup() -> None:
    nasty = '<script>alert("sky")</script>'
    rendered = chips([("Name", nasty)]) + constellation_svg("Nova", "♌", [(nasty, "♐")])
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered


def test_chart_roundtrip_keeps_a_cusp_choice() -> None:
    profile = new_profile("Nova", "cancer", "--07-22", "America/New_York")
    # July 22 is the Cancer edge, but the traveler says they are Cancer. Keep it.
    assert sun_sign(7, 22) == "cancer"
    profile["people"].append(new_person("Jules", "Friend", "sagittarius", ""))
    restored = normalize(profile)
    assert restored["sign"] == "cancer"
    assert restored["people"][0]["name"] == "Jules"
    assert restored["star_key"] == make_star_key("Nova", profile["id"])
    again, warning = profile_from_storage(profile)
    assert warning is None
    assert again is not None
    assert again["timezone"] == "America/New_York"


def test_bad_charts_are_refused_politely() -> None:
    with pytest.raises(ChartError):
        clean_name("   ")
    with pytest.raises(ChartError):
        new_profile("Nova", "not-a-sign", "", "America/New_York")
    profile = new_profile("Nova", "leo", "", "Not/AZone")
    assert profile["timezone"] == "America/New_York"
    profile["people"] = [new_person(f"Person {index}", "Friend", "aries") for index in range(25)]
    with pytest.raises(ChartError):
        normalize(profile)
    empty, warning = profile_from_storage("")
    assert empty is None and warning is None
    broken, warning = profile_from_storage("{")
    assert broken is None
    assert warning


def test_archive_roundtrip(tmp_path) -> None:
    store = StarStore(tmp_path / "sky" / "cosmiciq.db")
    assert store.available
    profile = new_profile("Amir", "scorpio", "--11-05", "America/Chicago")
    profile["people"].append(new_person("Sam", "Sibling", "pisces", "--03-01"))
    assert store.upsert(profile)
    found = store.get_by_star_key(profile["star_key"])
    assert found is not None
    assert found["people"][0]["sign"] == "pisces"
    assert store.get_by_star_key("NOPE-ABC123") is None
    assert store.delete(profile["id"])
    assert store.get_by_star_key(profile["star_key"]) is None


def test_old_charts_stay_basic() -> None:
    profile = new_profile("Nova", "leo", "", "America/New_York")
    assert profile["mode"] == "basic"
    assert profile["placement"] == ""
    restored = normalize({"name": "Nova", "sign": "leo", "id": profile["id"], "star_key": profile["star_key"]})
    assert restored["mode"] == "basic"
    assert restored["moon_sign"] == ""
    assert restored["people"] == []


def test_advanced_chart_roundtrip() -> None:
    profile = new_profile("Nova", "leo", "--08-04", "Pacific/Honolulu")
    profile["mode"] = "advanced"
    profile["placement"] = "birth"
    profile["birth_year"] = "1961"
    profile["birth_time"] = "19:24"
    profile["birth_place"] = "honolulu"
    profile["people"].append(
        new_person(
            "Jules",
            "Friend",
            "gemini",
            "--05-30",
            placement="known",
            moon_sign="cancer",
            rising_sign="libra",
        )
    )
    restored = normalize(profile)
    assert restored["mode"] == "advanced"
    assert restored["birth_place"] == "honolulu"
    assert restored["people"][0]["moon_sign"] == "cancer"
    assert restored["people"][0]["rising_sign"] == "libra"
    junk = dict(profile)
    junk["birth_place"] = "not-a-city"
    junk["moon_sign"] = "centaur"
    cleaned = normalize(junk)
    assert cleaned["birth_place"] == ""
    assert cleaned["moon_sign"] == ""


def test_honolulu_chart_is_leo_gemini_aquarius() -> None:
    lights = natal_lights(
        year="1961",
        month=8,
        day=4,
        birth_time="19:24",
        place_id="honolulu",
        fallback_zone="Pacific/Honolulu",
        placement="birth",
        moon_sign="",
        rising_sign="",
    )
    assert lights.sun_sign == "leo"
    assert lights.moon.signs == ("gemini",)
    assert lights.rising.signs == ("aquarius",)


def test_missing_time_does_not_invent_a_rising_sign() -> None:
    lights = natal_lights(
        year="1990",
        month=3,
        day=21,
        birth_time="",
        place_id="austin",
        fallback_zone="America/Chicago",
        placement="birth",
        moon_sign="",
        rising_sign="",
    )
    assert lights.rising.signs == ()
    assert "time" in lights.rising.note.lower()
    assert lights.moon.signs


def test_known_signs_are_kept_as_entered() -> None:
    lights = natal_lights(
        year="",
        month=None,
        day=None,
        birth_time="",
        place_id="",
        fallback_zone="UTC",
        placement="known",
        moon_sign="pisces",
        rising_sign="capricorn",
    )
    assert lights.moon.signs == ("pisces",)
    assert lights.rising.signs == ("capricorn",)


def test_upcoming_phases_are_in_order() -> None:
    moment = datetime(2026, 12, 5, 21, tzinfo=ZoneInfo("America/New_York"))
    marks = upcoming_phases(moment, 6)
    assert [mark.name for mark in marks] == [
        "New Moon",
        "First Quarter",
        "Full Moon",
        "Last Quarter",
        "New Moon",
        "First Quarter",
    ]
    assert marks[0].when < marks[1].when < marks[2].when
    assert all(mark.holds for mark in marks)


def test_rare_events_include_known_eclipses_and_a_blue_moon() -> None:
    start = datetime(2024, 1, 1, tzinfo=ZoneInfo("UTC"))
    found = {(event.when.date(), event.kind) for event in rare_events(start, days=140)}
    assert (date(2024, 4, 8), "solar-total") in found
    blue = rare_events(datetime(2023, 7, 1, tzinfo=ZoneInfo("UTC")), days=80)
    assert any(event.kind == "blue-moon" and event.when.date() == date(2023, 8, 31) for event in blue)
    blood = rare_events(datetime(2025, 3, 1, tzinfo=ZoneInfo("UTC")), days=20)
    assert any(event.kind == "blood-moon" for event in blood)


def test_event_drawings_are_distinct_and_safe() -> None:
    kinds = ("supermoon", "micromoon", "blue-moon", "black-moon", "blood-moon", "solar-total")
    drawings = [event_svg(kind, kind, kind) for kind in kinds]
    assert len(set(drawings)) == len(drawings)
    nasty = event_svg("supermoon", '<script>alert("moon")</script>', "safe")
    assert "<script>" not in nasty
    assert "&lt;script&gt;" in nasty


def test_birthday_watch_starts_five_days_out_and_wraps_the_year() -> None:
    today = date(2026, 12, 5)
    soon, days = next_birthday(12, 10, today)
    assert soon == date(2026, 12, 10)
    assert days == REMINDER_DAYS
    later, later_days = next_birthday(12, 11, today)
    assert later_days == 6
    new_year, new_days = next_birthday(1, 2, today)
    assert new_year == date(2027, 1, 2)
    assert new_days == 28
    assert next_birthday(12, 5, today)[1] == 0
    # 2025 is not a leap year, so a Feb 29 birthday is kept on Feb 28.
    assert next_birthday(2, 29, date(2025, 2, 27)) == (date(2025, 2, 28), 1)
    assert next_birthday(2, 29, date(2024, 2, 28)) == (date(2024, 2, 29), 1)
    jules = new_person("Jules", "Friend", "gemini", "--12-08")
    sam = new_person("Sam", "Sibling", "pisces", "")
    ami = new_person("Ami", "Partner", "leo", "--01-02")
    rows = birthday_watch([sam, ami, jules], today)
    assert [row["name"] for row in rows] == ["Jules", "Ami"]
    assert rows[0]["days"] == 3
    assert rows[0]["days"] <= REMINDER_DAYS
    assert rows[1]["days"] > REMINDER_DAYS


def test_sky_wheel_holds_every_sign() -> None:
    from cosmiciq.render import sign_ring, sky_wheel
    from cosmiciq.signs import get_sign

    welcome = sign_ring()
    assert welcome.count("sky-sign") == 12
    assert "sky-sign you" not in welcome
    assert "<button" not in welcome
    markup = sky_wheel("leo")
    assert 'class="sky-chart"' in markup
    assert 'data-sign="leo"' in markup
    assert "Tap the sky" in markup
    assert "<script" not in markup
    assert "<button" in markup
    assert "star-map-back" not in markup
    for key in SIGN_ORDER:
        assert get_sign(key)["glyph"] in markup


def test_star_map_follows_the_chart() -> None:
    from cosmiciq.htmlbits import star_map
    from cosmiciq.signs import get_sign

    leo = star_map("leo")
    aries = star_map("aries")
    assert 'class="star-map"' in leo
    assert "star-map-back" not in leo
    assert 'data-sign="leo"' in leo
    assert "<script" not in leo
    assert get_sign("leo")["glyph"] in leo
    assert leo != aries
    marked = star_map("leo", moon="cancer", rising="sagittarius")
    assert "star-map-moon" in marked
    assert "star-map-sun" in marked
    assert marked != leo


def test_logo_links_home() -> None:
    markup = brand_logo()
    assert f'href="{HOME_URL}"' in markup
    assert "AI Upscale" in markup
    assert "<script" not in markup
    assert markup.startswith("<a ") and markup.endswith("</a>")


def test_sky_tap_replaces_a_stuck_listener() -> None:
    from pathlib import Path

    text = Path("cosmiciq/skyfront/index.html").read_text(encoding="utf-8")
    assert "removeEventListener" in text
    assert "cosmiciq-sky-tap" in text
    assert "__cosmiciqSkyTapToken" in text
    assert "if (sent)" not in text
    front = Path("cosmiciq/frontend/index.html").read_text(encoding="utf-8")
    assert "star-dust" in front
    assert "__cosmiciqSkyClick" in front
    assert "sky-gate" in front
    assert 'flex-wrap", "nowrap"' in front
    assert 'flex-wrap", "wrap"' not in front
    assert "box.width - edge" in front
    memory = Path("cosmiciq/memory.py").read_text(encoding="utf-8")
    assert "sky_latch_{token}" in memory
    render = Path("cosmiciq/render.py").read_text(encoding="utf-8")
    assert 'pop("sky_gate"' in render
    theme = Path("cosmiciq/theme.py").read_text(encoding="utf-8")
    assert "stSelectboxVirtualDropdown" in theme
    assert "dust-burst" in theme
    assert "overscroll-behavior-x: contain" in theme


def test_wander_menu_lists_every_page() -> None:
    from pathlib import Path

    from cosmiciq.render import PAGES

    source = Path("cosmiciq/render.py").read_text(encoding="utf-8")
    assert "def wander_menu" in source
    assert 'key="wanderbar"' in source
    assert 'key=f"wander_{key}"' in source
    assert 'st.radio(\n            "Wander"' not in source
    assert set(PAGES) == {"today", "horizon", "moon", "circle", "bonds", "lookup", "traveler"}
    theme = Path("cosmiciq/theme.py").read_text(encoding="utf-8")
    assert "st-key-wanderbar" in theme
    assert "position: fixed" in theme
    front = Path("cosmiciq/frontend/index.html").read_text(encoding="utf-8")
    assert "pinWander" in front
    assert "st-key-wanderbar" in front
    assert 'shelf.id = "cosmiciq-wander-shelf"' in front
    assert "#cosmiciq-wander-shelf" in theme


def test_city_search_finds_austin() -> None:
    found = search_places("aust")
    assert found
    assert found[0].id == "austin"
