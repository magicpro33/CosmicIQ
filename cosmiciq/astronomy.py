"""Live moon, upcoming phases, rare events, and natal moon and rising.

Phase times and the Moon's place come from PyEphem. The rising sign is the
tropical ascendant: local sidereal time, the obliquity, and the latitude of
the birthplace. A city center is the place we can keep without asking for a
street address.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import ephem

from cosmiciq.places import PLACES
from cosmiciq.profile import coerce_timezone
from cosmiciq.signs import SIGN_ORDER, get_sign

SUPER_KM = 360_000
MICRO_KM = 405_000
# A deep lunar eclipse (the copper blood moon) sits close to the node.
# A wider miss still darkens the full moon, as a partial or penumbral eclipse.
BLOOD_LAT = 0.42
LUNAR_LAT = 1.45
EARTH_RADIUS_KM = 6378.14

PHASE_CYCLE: tuple[str, ...] = (
    "New Moon",
    "Waxing Crescent",
    "First Quarter",
    "Waxing Gibbous",
    "Full Moon",
    "Waning Gibbous",
    "Last Quarter",
    "Waning Crescent",
)

PHASE_STORY: dict[str, str] = {
    "New Moon": (
        "The disk is dark, and the month has a blank first page. This is the sky for one honest intention, "
        "kept small enough to begin. You do not have to announce it. The days just after are for planting, not for proving."
    ),
    "Waxing Crescent": (
        "A thin light is back. The intention from the new moon wants one piece of evidence: a sentence written, "
        "a call made, a tool set out. Growth here is a sprout, not a harvest."
    ),
    "First Quarter": (
        "Half the moon is lit and the other half is a decision. Choose a side, then let the unused options sit down. "
        "The days that follow reward the choice you can actually do."
    ),
    "Waxing Gibbous": (
        "The moon is almost round. You are close to whatever you started. Polish one thing instead of adding a new one. "
        "The light is generous, and it shows the rough edge as kindly as the shine."
    ),
    "Full Moon": (
        "The night is as bright as this month gets. What you have been carrying is visible. Look at it kindly, then decide what stays. "
        "The days after are for sharing the true part and setting the rest down."
    ),
    "Waning Gibbous": (
        "The light is still strong and starting to leave. This is a teaching phase: tell someone what you learned, "
        "or put it somewhere you can find it later. Gratitude fits here better than a new plan."
    ),
    "Last Quarter": (
        "Half the light remains, and the useful work is editing. Release one obligation that was only a habit. "
        "The days after get quieter on purpose."
    ),
    "Waning Crescent": (
        "The moon is a thin farewell. Finish softly, sleep enough, and leave a little blank space before the next new moon. "
        "Rest is part of the cycle, not a delay in it."
    ),
}

PHASE_HOLDS: dict[str, str] = {
    "New Moon": "A dark moon for one small beginning. The crescent that follows asks only for a first proof.",
    "First Quarter": "A half-lit moon for a real decision. The gibbous nights after it are for following through.",
    "Full Moon": "A bright moon for seeing something clearly. The waning nights after it are for keeping the true part.",
    "Last Quarter": "A half-dark moon for letting something go. The thin crescent after it is for rest.",
}

MOON_IN: dict[str, str] = {
    "aries": "The Moon is crossing Aries, so the night has a quick pulse. Courage wants a small door, not a war.",
    "taurus": "The Moon is crossing Taurus. Comfort, food, and a kept promise land better than a rush.",
    "gemini": "The Moon is crossing Gemini. A conversation is the plot. Ask the second question.",
    "cancer": "The Moon is crossing Cancer, its own sign. Home, memory, and someone to feed are close to the surface.",
    "leo": "The Moon is crossing Leo. Warmth works when somebody else gets to stand in it.",
    "virgo": "The Moon is crossing Virgo. One precise kindness will outperform a perfect system.",
    "libra": "The Moon is crossing Libra. Fairness and a little beauty are both in season. Say your own preference out loud.",
    "scorpio": "The Moon is crossing Scorpio. Name the undercurrent once, plainly, and it can stop lurking.",
    "sagittarius": "The Moon is crossing Sagittarius. The horizon is loud. Tell the truth, and let the adventure be local if it needs to be.",
    "capricorn": "The Moon is crossing Capricorn. Climb one flight of the real staircase, then actually pause.",
    "aquarius": "The Moon is crossing Aquarius. An unusual idea wants a friend. Share it before you sand it down.",
    "pisces": "The Moon is crossing Pisces. Dreams and music sit nearer than the schedule. Leave room for both.",
}

_PRINCIPALS: tuple[tuple[str, object, object], ...] = (
    ("New Moon", ephem.previous_new_moon, ephem.next_new_moon),
    ("First Quarter", ephem.previous_first_quarter_moon, ephem.next_first_quarter_moon),
    ("Full Moon", ephem.previous_full_moon, ephem.next_full_moon),
    ("Last Quarter", ephem.previous_last_quarter_moon, ephem.next_last_quarter_moon),
)

_AFTER: dict[str, str] = {
    "New Moon": "Waxing Crescent",
    "First Quarter": "Waxing Gibbous",
    "Full Moon": "Waning Gibbous",
    "Last Quarter": "Waning Crescent",
}


@dataclass(frozen=True)
class MoonNow:
    name: str
    story: str
    illumination: float
    age_days: float
    fraction: float
    distance_km: float
    distance_word: str
    sign: str
    degree: float
    cusp: str | None
    sign_line: str
    previous_name: str
    previous_at: datetime
    next_name: str
    next_at: datetime


@dataclass(frozen=True)
class PhaseMark:
    name: str
    when: datetime
    fraction: float
    holds: str


@dataclass(frozen=True)
class SkyEvent:
    kind: str
    title: str
    when: datetime
    body: str


@dataclass(frozen=True)
class Light:
    signs: tuple[str, ...]
    note: str


@dataclass(frozen=True)
class NatalLights:
    moon: Light
    rising: Light
    sun_sign: str | None
    sun_note: str


def _zone(name: str) -> ZoneInfo:
    return ZoneInfo(coerce_timezone(name))


def _as_utc(when: datetime) -> datetime:
    if when.tzinfo is None:
        return when.replace(tzinfo=timezone.utc)
    return when.astimezone(timezone.utc)


def _ephem_date(when: datetime) -> ephem.Date:
    utc = _as_utc(when)
    return ephem.Date(utc.strftime("%Y/%m/%d %H:%M:%S"))


def _from_ephem(moment: ephem.Date, zone: ZoneInfo) -> datetime:
    naive = ephem.Date(moment).datetime()
    return naive.replace(tzinfo=timezone.utc).astimezone(zone)


def _body(name: str, moment: ephem.Date):
    body = ephem.Moon() if name == "moon" else ephem.Sun()
    body.compute(moment)
    return body


def _moon_angles(moment: ephem.Date) -> tuple[float, float, float, float]:
    """Longitude, latitude, distance km, illumination 0..1."""
    moon = _body("moon", moment)
    ecl = ephem.Ecliptic(moon)
    longitude = math.degrees(float(ecl.lon)) % 360
    latitude = math.degrees(float(ecl.lat))
    distance = float(moon.earth_distance) * ephem.meters_per_au / 1000
    illumination = float(moon.phase) / 100
    return longitude, latitude, distance, illumination


def sign_from_longitude(longitude: float) -> tuple[str, float, str | None]:
    longitude = longitude % 360
    index = int(longitude // 30) % 12
    degree = longitude % 30
    sign = SIGN_ORDER[index]
    cusp = None
    if degree < 1.0:
        cusp = SIGN_ORDER[(index - 1) % 12]
    elif degree > 29.0:
        cusp = SIGN_ORDER[(index + 1) % 12]
    return sign, degree, cusp


def distance_word(kilometers: float) -> str:
    if kilometers < 369_000:
        return "closer than usual, on the near side of its orbit"
    if kilometers > 400_000:
        return "farther than usual, on the far side of its orbit"
    return "a middling distance, neither especially near nor far"


def _principals_around(moment: ephem.Date) -> tuple[tuple[str, ephem.Date], tuple[str, ephem.Date]]:
    previous: list[tuple[str, ephem.Date]] = []
    upcoming: list[tuple[str, ephem.Date]] = []
    for name, before, after in _PRINCIPALS:
        previous.append((name, before(moment)))
        nxt = after(moment)
        if nxt <= moment:
            nxt = after(moment + 0.01)
        upcoming.append((name, nxt))
    previous.sort(key=lambda item: item[1])
    upcoming.sort(key=lambda item: item[1])
    return previous[-1], upcoming[0]


def phase_snapshot(when: datetime) -> MoonNow:
    zone = _zone(getattr(when.tzinfo, "key", "") or "UTC")
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
        zone = _zone("UTC")
    moment = _ephem_date(when)
    (previous_name, previous_at), (next_name, next_at) = _principals_around(moment)
    since_hours = float(moment - previous_at) * 24
    until_hours = float(next_at - moment) * 24
    if since_hours <= 16 and since_hours <= until_hours:
        name = previous_name
    elif until_hours <= 16 and until_hours < since_hours:
        name = next_name
    else:
        name = _AFTER[previous_name]
    new_moon = ephem.previous_new_moon(moment + 0.01)
    age = float(moment - new_moon)
    if age < 0:
        age += 29.530588853
    fraction = (age / 29.530588853) % 1
    longitude, _latitude, distance, illumination = _moon_angles(moment)
    sign, degree, cusp = sign_from_longitude(longitude)
    sign_line = MOON_IN[sign]
    if cusp:
        other = get_sign(cusp)["name"]
        sign_line += f" It is within a degree of {other}, so the edge is close."
    return MoonNow(
        name=name,
        story=PHASE_STORY[name],
        illumination=illumination,
        age_days=age,
        fraction=fraction,
        distance_km=distance,
        distance_word=distance_word(distance),
        sign=sign,
        degree=degree,
        cusp=cusp,
        sign_line=sign_line,
        previous_name=previous_name,
        previous_at=_from_ephem(previous_at, zone),
        next_name=next_name,
        next_at=_from_ephem(next_at, zone),
    )


def upcoming_phases(when: datetime, count: int = 6) -> list[PhaseMark]:
    zone = when.tzinfo or timezone.utc
    if not isinstance(zone, ZoneInfo):
        zone = _zone(getattr(zone, "key", "") or "UTC")
    moment = _ephem_date(when)
    cursors = {name: moment for name, _before, _after in _PRINCIPALS}
    marks: list[PhaseMark] = []
    fractions = {"New Moon": 0.02, "First Quarter": 0.25, "Full Moon": 0.5, "Last Quarter": 0.75}
    while len(marks) < count:
        candidates: list[tuple[ephem.Date, str]] = []
        for name, _before, after in _PRINCIPALS:
            nxt = after(cursors[name])
            if nxt <= cursors[name]:
                nxt = after(cursors[name] + 0.02)
            candidates.append((nxt, name))
        nxt, name = min(candidates, key=lambda item: item[0])
        cursors[name] = nxt + 0.02
        marks.append(
            PhaseMark(
                name=name,
                when=_from_ephem(nxt, zone),
                fraction=fractions[name],
                holds=PHASE_HOLDS[name],
            )
        )
    return marks


def _event(kind: str, title: str, when: datetime, body: str) -> SkyEvent:
    return SkyEvent(kind=kind, title=title, when=when, body=body)


def _second_in_month(moments: list[tuple[ephem.Date, datetime]]) -> set[date]:
    by_month: dict[tuple[int, int], list[date]] = {}
    for _raw, local in moments:
        by_month.setdefault((local.year, local.month), []).append(local.date())
    seconds: set[date] = set()
    for days in by_month.values():
        ordered = sorted(set(days))
        if len(ordered) >= 2:
            seconds.add(ordered[1])
    return seconds


def rare_events(when: datetime, *, days: int = 540) -> list[SkyEvent]:
    """Rare moons from this moment through the next year and a half."""
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    zone = when.tzinfo
    if not isinstance(zone, ZoneInfo):
        zone = _zone(getattr(zone, "key", "") or "UTC")
    start = _ephem_date(when)
    horizon = start + days
    scan_from = start - 40

    fulls: list[tuple[ephem.Date, datetime]] = []
    news: list[tuple[ephem.Date, datetime]] = []
    cursor = scan_from
    while cursor < horizon:
        cursor = ephem.next_full_moon(cursor)
        fulls.append((cursor, _from_ephem(cursor, zone)))
    cursor = scan_from
    while cursor < horizon:
        cursor = ephem.next_new_moon(cursor)
        news.append((cursor, _from_ephem(cursor, zone)))
    blue_days = _second_in_month(fulls)
    black_days = _second_in_month(news)
    begin = when.astimezone(zone)
    end = begin + timedelta(days=days)
    events: list[SkyEvent] = []

    for raw, local in fulls:
        if not begin <= local <= end:
            continue
        _lon, lat, distance, _illum = _moon_angles(raw)
        close = distance < SUPER_KM
        far = distance > MICRO_KM
        eclipse = "blood" if abs(lat) < BLOOD_LAT else "lunar" if abs(lat) < LUNAR_LAT else ""
        when_local = local
        if eclipse == "blood" and close:
            events.append(
                _event(
                    "super-blood",
                    "Super Blood Moon",
                    when_local,
                    "A total lunar eclipse while the Moon is also near perigee. "
                    "The full moon is close, and Earth's shadow turns it copper. "
                    "The two happen together only now and then. Anyone on the night side of Earth can see a lunar eclipse, with no filter.",
                )
            )
        elif eclipse == "lunar" and close:
            events.append(
                _event(
                    "super-eclipse",
                    "Supermoon Eclipse",
                    when_local,
                    "A full moon near perigee that also meets Earth's shadow. "
                    "It looks a little larger than an ordinary full moon, and part of the disk darkens as the shadow arrives.",
                )
            )
        else:
            if close:
                events.append(
                    _event(
                        "supermoon",
                        "Supermoon",
                        when_local,
                        "A full moon near perigee, the close end of the Moon's orbit. "
                        "It looks a little larger and brighter than other full moons. The change is real and modest, about one part in seven across the disk.",
                    )
                )
            if eclipse == "blood":
                events.append(
                    _event(
                        "blood-moon",
                        "Blood Moon",
                        when_local,
                        "A total lunar eclipse. The Moon passes through Earth's shadow, and the atmosphere bends red light onto the disk, so the full moon turns copper. "
                        "It is safe to watch with your eyes.",
                    )
                )
            elif eclipse == "lunar":
                events.append(
                    _event(
                        "lunar-eclipse",
                        "Lunar Eclipse",
                        when_local,
                        "The full moon meets Earth's shadow. Depending on how deep the meeting is, one side of the disk darkens or a soft veil crosses it. "
                        "Penumbral eclipses are the quiet ones. Partial eclipses take a clear bite.",
                    )
                )
            if far:
                events.append(
                    _event(
                        "micromoon",
                        "Micromoon",
                        when_local,
                        "A full moon near apogee, the far end of the Moon's orbit. "
                        "It is the small full moon, a little dimmer and farther away than the bright ones earlier or later in the year.",
                    )
                )
        if local.date() in blue_days:
            events.append(
                _event(
                    "blue-moon",
                    "Blue Moon",
                    when_local,
                    "The second full moon in the same calendar month. The Moon does not turn blue. "
                    "The name is a calendar accident, and it comes around about every two or three years.",
                )
            )

    for raw, local in news:
        if not begin <= local <= end:
            continue
        moon = _body("moon", raw)
        sun = _body("sun", raw)
        latitude = math.degrees(float(ephem.Ecliptic(moon).lat))
        distance = float(moon.earth_distance) * ephem.meters_per_au / 1000
        parallax = math.degrees(math.asin(EARTH_RADIUS_KM / distance))
        gamma = abs(latitude) / parallax if parallax else 99
        moon_radius = float(moon.size) / 2 / 3600
        sun_radius = float(sun.size) / 2 / 3600
        if gamma < 0.997:
            if moon_radius >= sun_radius:
                events.append(
                    _event(
                        "solar-total",
                        "Total Solar Eclipse",
                        local,
                        "The Moon covers the Sun completely along a narrow path, and the corona shows. "
                        "Outside that path the Sun is only partly covered, or not covered at all. "
                        "Look only through a filter made for the Sun, except in the brief minutes of totality on the path itself.",
                    )
                )
            else:
                events.append(
                    _event(
                        "solar-annular",
                        "Annular Solar Eclipse",
                        local,
                        "The Moon is a little too far to cover the Sun, so a ring of sunlight remains along the center path. "
                        "A ring of fire is still sunlight. Keep a solar filter on for the whole event.",
                    )
                )
        elif gamma < 1.55:
            events.append(
                _event(
                    "solar-partial",
                    "Partial Solar Eclipse",
                    local,
                    "The Moon takes a bite from the Sun as seen from part of Earth. The center of the shadow misses the planet. "
                    "Even a thin uncovered crescent of Sun can hurt your eyes. Use a solar filter.",
                )
            )
        if local.date() in black_days:
            events.append(
                _event(
                    "black-moon",
                    "Black Moon",
                    local,
                    "The second new moon in the same calendar month. The sky goes dark twice before the month ends. "
                    "Like a blue moon, it is a calendar rarity, not a change in the Moon's color.",
                )
            )

    events.sort(key=lambda item: item.when)
    return events


def _longitude_at(moment: ephem.Date, which: str) -> float:
    body = ephem.Moon() if which == "moon" else ephem.Sun()
    body.compute(moment)
    return math.degrees(float(ephem.Ecliptic(body).lon)) % 360


def _ascendant(moment: ephem.Date, lat: float, lon: float) -> float:
    observer = ephem.Observer()
    observer.lat = f"{lat:.6f}"
    observer.lon = f"{lon:.6f}"
    observer.date = moment
    observer.pressure = 0
    observer.elevation = 0
    ramc = float(observer.sidereal_time())
    julian = ephem.julian_date(moment)
    centuries = (julian - 2451545.0) / 36525.0
    obliquity = math.radians(
        23.439291111
        - 0.013004167 * centuries
        - 1.64e-7 * centuries * centuries
        + 5.04e-7 * centuries * centuries * centuries
    )
    latitude = math.radians(lat)
    y_coord = math.cos(ramc)
    x_coord = -(math.sin(ramc) * math.cos(obliquity) + math.tan(latitude) * math.sin(obliquity))
    return math.degrees(math.atan2(y_coord, x_coord)) % 360


def _light_from_longitude(longitude: float, where: str) -> Light:
    sign, degree, cusp = sign_from_longitude(longitude)
    name = str(get_sign(sign)["name"])
    note = f"{degree:.0f}° of {name}, {where}."
    if cusp:
        other = str(get_sign(cusp)["name"])
        note = (
            f"{degree:.1f}° of {name}, within a degree of {other}. "
            f"A few minutes can cross that edge. {where}."
        )
    return Light((sign,), note)


def natal_lights(
    *,
    year: str,
    month: int | None,
    day: int | None,
    birth_time: str,
    place_id: str,
    fallback_zone: str,
    placement: str,
    moon_sign: str,
    rising_sign: str,
) -> NatalLights:
    if placement == "known":
        moon = (
            Light((moon_sign,), "You entered this moon sign.")
            if moon_sign in SIGN_ORDER
            else Light((), "Choose the moon sign you already use.")
        )
        rising = (
            Light((rising_sign,), "You entered this rising sign.")
            if rising_sign in SIGN_ORDER
            else Light((), "Choose the rising sign you already use.")
        )
        return NatalLights(moon, rising, None, "")

    missing = Light((), "Add a birthday, a year, and a city. A clock time makes the moon certain and unlocks the rising sign.")
    if placement != "birth":
        return NatalLights(missing, Light((), "The rising sign waits with the birth moment, or with a sign you already know."), None, "")
    if not year or month is None or day is None:
        return NatalLights(missing, missing, None, "")
    try:
        born = date(int(year), int(month), int(day))
    except ValueError:
        bad = Light((), "That year does not have this day. Leap day belongs only to a leap year.")
        return NatalLights(bad, bad, None, "")

    place = PLACES.get(place_id)
    zone_name = place.timezone if place else fallback_zone
    zone = _zone(zone_name)
    hour, minute = 12, 0
    timed = False
    if birth_time and ":" in birth_time:
        hour_text, minute_text = birth_time.split(":", 1)
        hour, minute = int(hour_text), int(minute_text)
        timed = True

    sun_sign = None
    sun_note = ""

    def at(hour_: int, minute_: int) -> ephem.Date:
        local = datetime(born.year, born.month, born.day, hour_, minute_, tzinfo=zone)
        return _ephem_date(local)

    if timed:
        moment = at(hour, minute)
        sun_sign, _degree, sun_cusp = sign_from_longitude(_longitude_at(moment, "sun"))
        sun_name = str(get_sign(sun_sign)["name"])
        sun_note = f"The Sun was in {sun_name} at that moment."
        if sun_cusp:
            sun_note += f" It was within a degree of {get_sign(sun_cusp)['name']}."
        moon = _light_from_longitude(_longitude_at(moment, "moon"), "from the birth clock")
        if place is None:
            rising = Light((), "The rising sign needs a city. The eastern horizon is local to the birthplace.")
        else:
            rising = _light_from_longitude(
                _ascendant(moment, place.lat, place.lon),
                f"from {place.city}",
            )
            if abs(place.lat) > 60:
                rising = Light(rising.signs, rising.note + " Near the poles the rising sign moves unevenly.")
        return NatalLights(moon, rising, sun_sign, sun_note)

    signs: list[str] = []
    for hour_mark in range(0, 24, 3):
        sign, _degree, _cusp = sign_from_longitude(_longitude_at(at(hour_mark, 0), "moon"))
        if sign not in signs:
            signs.append(sign)
    noon = at(12, 0)
    sun_sign, _degree, _cusp = sign_from_longitude(_longitude_at(noon, "sun"))
    sun_note = f"Around midday the Sun was in {get_sign(sun_sign)['name']}."
    if len(signs) == 1:
        moon = Light(tuple(signs), "The Moon stayed in this sign all day. A birth time would still place the degree.")
    else:
        names = " and ".join(str(get_sign(sign)["name"]) for sign in signs)
        moon = Light(
            tuple(signs),
            f"Without a clock time, the Moon travels through {names} on this date. Add the time to choose one.",
        )
    where = place.city if place else "a city on the chart"
    rising = Light((), f"The rising sign changes about every two hours. It needs a birth time in {where}.")
    return NatalLights(moon, rising, sun_sign, sun_note)
