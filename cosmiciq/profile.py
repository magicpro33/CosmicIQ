"""Traveler charts: names, signs, circles, and the checks that keep them kind."""

from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime, timezone
from typing import Any
from zoneinfo import ZoneInfo

from cosmiciq.places import PLACES
from cosmiciq.signs import SIGNS, sun_sign

MAX_PEOPLE = 24
MAX_NAME = 40
MAX_CHART_BYTES = 200_000

RELATIONS: tuple[str, ...] = (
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

TIMEZONES: tuple[tuple[str, str], ...] = (
    ("America/New_York", "Eastern Time"),
    ("America/Chicago", "Central Time"),
    ("America/Denver", "Mountain Time"),
    ("America/Phoenix", "Arizona Time"),
    ("America/Los_Angeles", "Pacific Time"),
    ("America/Anchorage", "Alaska Time"),
    ("Pacific/Honolulu", "Hawaii Time"),
    ("UTC", "UTC"),
    ("Europe/London", "London"),
    ("Europe/Paris", "Central Europe"),
    ("Asia/Kolkata", "India"),
    ("Asia/Tokyo", "Japan"),
    ("Australia/Sydney", "Sydney"),
)

DEFAULT_TIMEZONE = "America/New_York"
_STAR_KEY = re.compile(r"^[A-Z0-9]{2,8}-[A-F0-9]{6}$")
_BIRTH = re.compile(r"^(?:\d{4}-|--)\d{2}-\d{2}$")
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
_YEAR = re.compile(r"^(19|20)\d{2}$")


class ChartError(ValueError):
    """A chart the sky cannot keep, with a message safe to show a traveler."""


def clean_name(value: object) -> str:
    if not isinstance(value, str):
        raise ChartError("A name needs to be words.")
    name = " ".join(value.split())
    if not name or len(name) > MAX_NAME:
        raise ChartError(f"Use a name between 1 and {MAX_NAME} characters.")
    if not any(character.isalnum() for character in name):
        raise ChartError("Give the stars at least one letter or number to hold onto.")
    return name


def make_star_key(name: str, profile_id: str) -> str:
    letters = "".join(
        character for character in name.upper() if character.isascii() and character.isalnum()
    )
    prefix = letters[:4]
    if len(prefix) < 2:
        prefix = "STAR"
    suffix = profile_id.replace("-", "")[:6].upper()
    return f"{prefix}-{suffix}"


def clean_star_key(value: object) -> str:
    if not isinstance(value, str):
        raise ChartError("A star key looks like NOVA-A1B2C3.")
    key = value.strip().upper().replace(" ", "")
    if not _STAR_KEY.match(key):
        raise ChartError("A star key looks like NOVA-A1B2C3.")
    return key


def coerce_timezone(value: object) -> str:
    if isinstance(value, str):
        try:
            ZoneInfo(value)
            return value
        except Exception:
            return DEFAULT_TIMEZONE
    return DEFAULT_TIMEZONE


def timezone_label(value: str) -> str:
    for zone, label in TIMEZONES:
        if zone == value:
            return label
    return value.replace("_", " ")


def parse_month_day(birthdate: str) -> tuple[int | None, int | None]:
    if not birthdate:
        return None, None
    try:
        if birthdate.startswith("--"):
            month_text, day_text = birthdate[2:].split("-")
        else:
            _year, month_text, day_text = birthdate.split("-")
        return int(month_text), int(day_text)
    except ValueError:
        return None, None


REMINDER_DAYS = 5


def next_birthday(month: int, day: int, today: date) -> tuple[date, int]:
    """The next celebration of a month and day, and how many days away it is.

    A February 29 birthday is kept on February 28 in a year that is not a leap year.
    """

    def on(year: int) -> date:
        try:
            return date(year, month, day)
        except ValueError:
            return date(year, 2, 28)

    coming = on(today.year)
    if coming < today:
        coming = on(today.year + 1)
    return coming, (coming - today).days


def birthday_watch(people: list[dict[str, Any]], today: date) -> list[dict[str, Any]]:
    """Circle members who have a month and day, soonest birthday first."""
    rows: list[dict[str, Any]] = []
    for person in people:
        if not isinstance(person, dict):
            continue
        month, day = parse_month_day(str(person.get("birthdate") or ""))
        if month is None or day is None:
            continue
        when, days = next_birthday(month, day, today)
        rows.append(
            {
                "id": str(person.get("id") or ""),
                "name": str(person.get("name") or ""),
                "relation": str(person.get("relation") or "Friend"),
                "sign": str(person.get("sign") or ""),
                "month": month,
                "day": day,
                "when": when,
                "days": days,
            }
        )
    rows.sort(key=lambda row: (row["days"], row["name"]))
    return rows


def birthdate_string(month: int, day: int) -> str:
    sun_sign(month, day)
    return f"--{month:02d}-{day:02d}"


def _clean_birthdate(value: object, sign: str) -> str:
    if value in (None, ""):
        return ""
    if not isinstance(value, str) or not _BIRTH.match(value):
        raise ChartError("A birthday needs a real month and day.")
    month, day = parse_month_day(value)
    if month is None or day is None:
        raise ChartError("A birthday needs a real month and day.")
    try:
        sun_sign(month, day)
    except ValueError as exc:
        raise ChartError(str(exc)) from exc
    # The chosen sign wins. Cusp days, and people who know their sign, stay as written.
    _ = sign
    return value


def clean_mode(value: object) -> str:
    return "advanced" if value == "advanced" else "basic"


def clean_advanced(data: object) -> dict[str, str]:
    source = data if isinstance(data, dict) else {}
    placement = source.get("placement")
    if placement not in ("birth", "known"):
        placement = ""
    year = source.get("birth_year")
    year_text = str(year).strip() if year not in (None, "") else ""
    if not _YEAR.match(year_text) or not 1900 <= int(year_text) <= 2100:
        year_text = ""
    birth_time = source.get("birth_time")
    if not isinstance(birth_time, str) or not _TIME.match(birth_time):
        birth_time = ""
    place = source.get("birth_place")
    if not isinstance(place, str) or place not in PLACES:
        place = ""
    moon = source.get("moon_sign")
    if not isinstance(moon, str) or moon not in SIGNS:
        moon = ""
    rising = source.get("rising_sign")
    if not isinstance(rising, str) or rising not in SIGNS:
        rising = ""
    return {
        "placement": placement,
        "birth_year": year_text,
        "birth_time": birth_time,
        "birth_place": place,
        "moon_sign": moon,
        "rising_sign": rising,
    }


def new_person(
    name: str,
    relation: str,
    sign: str,
    birthdate: str = "",
    **extra: object,
) -> dict[str, str]:
    if relation not in RELATIONS:
        raise ChartError("Choose a relationship from the list.")
    if sign not in SIGNS:
        raise ChartError("Choose one of the twelve sun signs.")
    person = {
        "id": str(uuid.uuid4()),
        "name": clean_name(name),
        "relation": relation,
        "sign": sign,
        "birthdate": _clean_birthdate(birthdate, sign),
    }
    person.update(clean_advanced(extra))
    return person


def new_profile(name: str, sign: str, birthdate: str, timezone_name: str) -> dict[str, Any]:
    if sign not in SIGNS:
        raise ChartError("Choose one of the twelve sun signs.")
    cleaned = clean_name(name)
    profile_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    return {
        "v": 1,
        "id": profile_id,
        "star_key": make_star_key(cleaned, profile_id),
        "name": cleaned,
        "sign": sign,
        "birthdate": _clean_birthdate(birthdate, sign),
        "timezone": coerce_timezone(timezone_name),
        "mode": "basic",
        **clean_advanced({}),
        "people": [],
        "created_at": now,
        "updated_at": now,
    }


def normalize(data: object) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ChartError("That file is not a CosmicIQ chart.")
    sign = data.get("sign")
    if not isinstance(sign, str) or sign not in SIGNS:
        raise ChartError("The chart needs one of the twelve sun signs.")
    name = clean_name(data.get("name"))
    profile_id = data.get("id")
    if not isinstance(profile_id, str) or len(profile_id) < 8 or len(profile_id) > 80:
        profile_id = str(uuid.uuid4())
    star_key = data.get("star_key")
    try:
        star_key = clean_star_key(star_key)
    except ChartError:
        star_key = make_star_key(name, profile_id)
    people_raw = data.get("people") or []
    if not isinstance(people_raw, list):
        raise ChartError("The circle in that chart could not be read.")
    if len(people_raw) > MAX_PEOPLE:
        raise ChartError(f"A circle can hold up to {MAX_PEOPLE} people.")
    people: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in people_raw:
        if not isinstance(item, dict):
            raise ChartError("Someone in the circle was not written clearly.")
        person_sign = item.get("sign")
        if not isinstance(person_sign, str) or person_sign not in SIGNS:
            raise ChartError("Everyone in the circle needs a sun sign.")
        relation = item.get("relation")
        if relation not in RELATIONS:
            relation = "Friend"
        person_id = item.get("id")
        if not isinstance(person_id, str) or person_id in seen or len(person_id) > 80:
            person_id = str(uuid.uuid4())
        seen.add(person_id)
        person = {
            "id": person_id,
            "name": clean_name(item.get("name")),
            "relation": relation,
            "sign": person_sign,
            "birthdate": _clean_birthdate(item.get("birthdate") or "", person_sign),
        }
        person.update(clean_advanced(item))
        people.append(person)
    created = data.get("created_at")
    if not isinstance(created, str) or len(created) > 40:
        created = datetime.now(timezone.utc).isoformat()
    updated = data.get("updated_at")
    if not isinstance(updated, str) or len(updated) > 40:
        updated = created
    return {
        "v": 1,
        "id": profile_id,
        "star_key": star_key,
        "name": name,
        "sign": sign,
        "birthdate": _clean_birthdate(data.get("birthdate") or "", sign),
        "timezone": coerce_timezone(data.get("timezone")),
        "mode": clean_mode(data.get("mode")),
        **clean_advanced(data),
        "people": people,
        "created_at": created,
        "updated_at": updated,
    }


def dumps_profile(profile: dict[str, Any]) -> str:
    encoded = json.dumps(profile, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-8")) > MAX_CHART_BYTES:
        raise ChartError("That chart is too large to keep.")
    return encoded


def profile_from_storage(raw: object) -> tuple[dict[str, Any] | None, str | None]:
    """Read a browser or file payload. Empty storage returns no profile and no warning."""
    if raw is None:
        return None, None
    if raw == "":
        return None, None
    try:
        if isinstance(raw, str):
            if len(raw.encode("utf-8")) > MAX_CHART_BYTES:
                raise ChartError("The saved chart was too large, so this is a fresh start.")
            data = json.loads(raw)
        elif isinstance(raw, dict):
            data = raw
        else:
            raise ChartError("The saved chart could not be read, so this is a fresh start.")
        return normalize(data), None
    except (ChartError, json.JSONDecodeError, UnicodeError) as exc:
        message = str(exc) if isinstance(exc, ChartError) else (
            "The saved chart could not be read, so this is a fresh start."
        )
        return None, message
