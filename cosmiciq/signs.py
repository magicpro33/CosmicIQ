"""Tropical sun-sign calendar and portraits.

Dates follow the common tropical boundaries. The Sun can change signs a day
to either side of these edges depending on the year, so cusp days offer the
neighboring sign as a choice.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta

MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

# (month, day, sign) — the morning the sign traditionally begins.
STARTS: tuple[tuple[int, int, str], ...] = (
    (1, 20, "aquarius"),
    (2, 19, "pisces"),
    (3, 21, "aries"),
    (4, 20, "taurus"),
    (5, 21, "gemini"),
    (6, 21, "cancer"),
    (7, 23, "leo"),
    (8, 23, "virgo"),
    (9, 23, "libra"),
    (10, 23, "scorpio"),
    (11, 22, "sagittarius"),
    (12, 22, "capricorn"),
)

SIGN_ORDER: tuple[str, ...] = (
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
)


def shift_month_day(month: int, day: int, delta: int) -> tuple[int, int]:
    moved = date(2024, month, day) + timedelta(days=delta)
    return moved.month, moved.day


def _build_ranges() -> tuple[tuple[tuple[int, int], tuple[int, int], str], ...]:
    ranges: list[tuple[tuple[int, int], tuple[int, int], str]] = []
    for index, (month, day, sign) in enumerate(STARTS):
        next_month, next_day, _ = STARTS[(index + 1) % len(STARTS)]
        end_month, end_day = shift_month_day(next_month, next_day, -1)
        if (end_month, end_day) < (month, day):
            ranges.append(((month, day), (12, 31), sign))
            ranges.append(((1, 1), (end_month, end_day), sign))
        else:
            ranges.append(((month, day), (end_month, end_day), sign))
    return tuple(ranges)


RANGES = _build_ranges()

SIGNS: dict[str, dict[str, object]] = {
    "aries": {
        "name": "Aries",
        "glyph": "♈",
        "element": "Fire",
        "modality": "Cardinal",
        "ruler": "Mars",
        "stone": "ruby",
        "portrait": (
            "Aries strikes the match. You like a clean dare, an honest pace, "
            "and loyalty that shows up with its sleeves already rolled."
        ),
        "traits": ("direct", "brave", "restless", "warm"),
        "strengths": (
            "You start the thing everyone else is still circling.",
            "You tell the truth while it is still useful.",
            "You protect people in the moment, not later in a speech.",
        ),
        "edges": (
            "Patience is a skill, not a personality transplant.",
            "Winning the moment can cost you the aftermath. Stay for that part too.",
        ),
        "love": "You love in forward motion: plans, dares, and showing up on time.",
        "friendship": "You are the friend who says let's go, and means now, and will also carry the bag.",
    },
    "taurus": {
        "name": "Taurus",
        "glyph": "♉",
        "element": "Earth",
        "modality": "Fixed",
        "ruler": "Venus",
        "stone": "emerald",
        "portrait": (
            "Taurus furnishes a life: good food, steady hands, a gate that "
            "opens for the right people and stays shut for the rush."
        ),
        "traits": ("steady", "sensory", "loyal", "devoted"),
        "strengths": (
            "You make ordinary hours feel well made.",
            "You stay when a mood would have been easier.",
            "You know the difference between pretty and nourishing.",
        ),
        "edges": (
            "A closed gate can keep out good news as well as storms.",
            "Updating the plan is not the same as betraying it.",
        ),
        "love": "You love with consistency: a favorite meal, a kept promise, a body that believes in staying.",
        "friendship": "You are the friend with the extra chair, the good blanket, and the long memory.",
    },
    "gemini": {
        "name": "Gemini",
        "glyph": "♊",
        "element": "Air",
        "modality": "Mutable",
        "ruler": "Mercury",
        "stone": "agate",
        "portrait": (
            "Gemini is the open window and the second question. You collect "
            "voices, jokes, and side doors, and a room gets brighter when you get interested."
        ),
        "traits": ("curious", "witty", "quick", "many-minded"),
        "strengths": (
            "You can hold two truths without forcing them to marry.",
            "You make people feel interesting.",
            "You find the side door when the front one is stuck.",
        ),
        "edges": (
            "A dozen open tabs is not the same as a finished thought.",
            "People need the version of you that stays through the second paragraph.",
        ),
        "love": "You love by talking, teasing, and wanting a mind you can wander with.",
        "friendship": "You are the friend who texts the article, the joke, and the real question underneath.",
    },
    "cancer": {
        "name": "Cancer",
        "glyph": "♋",
        "element": "Water",
        "modality": "Cardinal",
        "ruler": "the Moon",
        "stone": "moonstone",
        "portrait": (
            "Cancer keeps the tide under the house: memory, protection, and "
            "feelings that arrive sideways before they arrive in words."
        ),
        "traits": ("tender", "protective", "intuitive", "loyal"),
        "strengths": (
            "You notice who went quiet.",
            "You make a room feel like it has a roof.",
            "You remember the detail that tells someone they matter.",
        ),
        "edges": (
            "A soft no is still care. You are allowed to use it.",
            "Not every mood is a message. Some weather just passes.",
        ),
        "love": "You love by feeding people, remembering them, and letting them into the rooms you keep private.",
        "friendship": "You are the friend who checks the weather and also checks the person.",
    },
    "leo": {
        "name": "Leo",
        "glyph": "♌",
        "element": "Fire",
        "modality": "Fixed",
        "ruler": "the Sun",
        "stone": "sunstone",
        "portrait": (
            "Leo is a hearth with the lights up: generous, proud of the people "
            "you love, and happiest when the warmth reaches the whole table."
        ),
        "traits": ("radiant", "loyal", "dramatic", "big-hearted"),
        "strengths": (
            "You make courage look contagious.",
            "You celebrate people in public, where it counts.",
            "You bring a sense of occasion to an ordinary Tuesday.",
        ),
        "edges": (
            "The stage is big enough to share. You still shine from the side.",
            "Praise is lovely. You do not have to earn the right to rest.",
        ),
        "love": "You love with warmth, loyalty, and a wish to be chosen in the daylight.",
        "friendship": "You are the friend who throws the party and also stays to wash the good glasses.",
    },
    "virgo": {
        "name": "Virgo",
        "glyph": "♍",
        "element": "Earth",
        "modality": "Mutable",
        "ruler": "Mercury",
        "stone": "sapphire",
        "portrait": (
            "Virgo notices the small screw that keeps the bridge standing. "
            "You improve, you devote yourself, and your care often looks like competence."
        ),
        "traits": ("precise", "helpful", "observant", "devoted"),
        "strengths": (
            "You catch the mistake before it becomes a story.",
            "You show love by making life work better.",
            "You can turn a mess into a sequence.",
        ),
        "edges": (
            "Good enough can be an act of kindness, including toward yourself.",
            "Not every flaw is an assignment.",
        ),
        "love": "You love by noticing, mending, and taking someone's real life seriously.",
        "friendship": "You are the friend who brings the practical thing people did not know they needed.",
    },
    "libra": {
        "name": "Libra",
        "glyph": "♎",
        "element": "Air",
        "modality": "Cardinal",
        "ruler": "Venus",
        "stone": "opal",
        "portrait": (
            "Libra listens for fairness and beauty at the same time. You can "
            "hear both sides of a song, and you are learning your own note counts as harmony."
        ),
        "traits": ("gracious", "fair", "artistic", "partnering"),
        "strengths": (
            "You can cool a room without icing anyone out.",
            "You have taste, and you use it to include people.",
            "You look for the arrangement where more than one person can breathe.",
        ),
        "edges": (
            "A clear preference is romantic. It tells the truth about you.",
            "Peace that costs your own voice is just a quieter argument.",
        ),
        "love": "You love by making room, choosing beauty, and wanting a true partnership rather than a role.",
        "friendship": "You are the friend who introduces people and then makes sure nobody is left standing alone.",
    },
    "scorpio": {
        "name": "Scorpio",
        "glyph": "♏",
        "element": "Water",
        "modality": "Fixed",
        "ruler": "Mars and Pluto",
        "stone": "garnet",
        "portrait": (
            "Scorpio keeps the locked drawer and the true key. You feel the "
            "undertow, you stay loyal, and trust works best when it is offered in layers."
        ),
        "traits": ("deep", "loyal", "perceptive", "intense"),
        "strengths": (
            "You can hear what a conversation is actually about.",
            "You do not abandon people when the story gets complicated.",
            "You can transform a hurt into a clearer boundary.",
        ),
        "edges": (
            "Mystery is magnetic. A little daylight will not dilute you.",
            "Not every silence is a secret being kept from you.",
        ),
        "love": "You love with depth, privacy, and a loyalty that wants the real thing or nothing performed.",
        "friendship": "You are the friend who can sit in the hard conversation without flinching or gossiping later.",
    },
    "sagittarius": {
        "name": "Sagittarius",
        "glyph": "♐",
        "element": "Fire",
        "modality": "Mutable",
        "ruler": "Jupiter",
        "stone": "turquoise",
        "portrait": (
            "Sagittarius carries a map with a coffee stain on it: humor, "
            "meaning, and a horizon that refuses to sit still."
        ),
        "traits": ("honest", "adventurous", "hopeful", "blunt"),
        "strengths": (
            "You tell the truth with enough warmth that people can hear it.",
            "You widen a day that was getting too small.",
            "You believe a better question is a kind of freedom.",
        ),
        "edges": (
            "Staying can be its own expedition.",
            "Honesty lands better when someone asked, or when you stay for their answer.",
        ),
        "love": "You love by sharing the road, the joke, and the big question you are actually living.",
        "friendship": "You are the friend who says come with me, and means a walk, a book, or another country.",
    },
    "capricorn": {
        "name": "Capricorn",
        "glyph": "♑",
        "element": "Earth",
        "modality": "Cardinal",
        "ruler": "Saturn",
        "stone": "onyx",
        "portrait": (
            "Capricorn builds the staircase and keeps a dry joke ready at the "
            "landing. You respect effort, and rest belongs in the architecture."
        ),
        "traits": ("steady", "ambitious", "wry", "reliable"),
        "strengths": (
            "You can see the long staircase and still take the next step.",
            "People trust you with things that matter.",
            "Your humor keeps dignity from becoming stiff.",
        ),
        "edges": (
            "Rest is part of the structure, not a crack in it.",
            "You are allowed to be proud before the work is historically significant.",
        ),
        "love": "You love by building a life someone can lean on, and by showing up after the mood has passed.",
        "friendship": "You are the friend who remembers the deadline, the birthday, and the ride home.",
    },
    "aquarius": {
        "name": "Aquarius",
        "glyph": "♒",
        "element": "Air",
        "modality": "Fixed",
        "ruler": "Saturn and Uranus",
        "stone": "amethyst",
        "portrait": (
            "Aquarius leans in from a little way off: friendly, principled, "
            "and allergic to being owned. Closeness works when it is freely chosen."
        ),
        "traits": ("original", "friendly", "principled", "independent"),
        "strengths": (
            "You can care about one person and the wider room at the same time.",
            "You question a rule without losing your manners.",
            "You make odd ideas feel welcome.",
        ),
        "edges": (
            "Distance can look like coolness to someone who wanted warmth.",
            "A principle is stronger when a person can feel it, not only hear it.",
        ),
        "love": "You love by respecting freedom, sharing the future you imagine, and staying because you want to.",
        "friendship": "You are the friend who brings the strange, good idea and the spare seat in the circle.",
    },
    "pisces": {
        "name": "Pisces",
        "glyph": "♓",
        "element": "Water",
        "modality": "Mutable",
        "ruler": "Jupiter and Neptune",
        "stone": "aquamarine",
        "portrait": (
            "Pisces dreams with seawater on the sheets: imagination, mercy, "
            "and edges porous enough to feel a room before anyone speaks."
        ),
        "traits": ("imaginative", "kind", "porous", "artistic"),
        "strengths": (
            "You offer mercy without making a person feel small.",
            "You can turn a feeling into music, color, or a kinder plan.",
            "You sense the mood under the words.",
        ),
        "edges": (
            "A shoreline lets the tide visit without taking the house.",
            "Saving everyone is not the same as loving them.",
        ),
        "love": "You love by feeling with someone, imagining a gentler world, and meaning the soft things you say.",
        "friendship": "You are the friend who understands the sigh and does not demand it become a thesis.",
    },
}


def sun_sign(month: int, day: int) -> str:
    """Return the tropical sun-sign key for a calendar month and day."""
    if month not in range(1, 13):
        raise ValueError("Choose a real month.")
    last_day = calendar.monthrange(2024, month)[1]
    if day not in range(1, last_day + 1):
        raise ValueError("That day does not exist in that month.")
    key = (month, day)
    for start, end, sign in RANGES:
        if start <= key <= end:
            return sign
    raise ValueError("The sky could not place that date.")


def sign_dates(sign: str) -> str:
    index = next(i for i, item in enumerate(STARTS) if item[2] == sign)
    start_month, start_day, _ = STARTS[index]
    next_month, next_day, _ = STARTS[(index + 1) % len(STARTS)]
    end_month, end_day = shift_month_day(next_month, next_day, -1)
    return (
        f"{MONTHS[start_month - 1]} {start_day} – "
        f"{MONTHS[end_month - 1]} {end_day}"
    )


def cusp_neighbor(month: int, day: int) -> str | None:
    """If this date sits on a sign boundary, return the neighboring sign key."""
    for start_month, start_day, starting in STARTS:
        if (month, day) == (start_month, start_day):
            previous_month, previous_day = shift_month_day(month, day, -1)
            return sun_sign(previous_month, previous_day)
        edge_month, edge_day = shift_month_day(start_month, start_day, -1)
        if (month, day) == (edge_month, edge_day):
            return starting
    return None


def get_sign(sign: str) -> dict[str, object]:
    try:
        record = dict(SIGNS[sign])
    except KeyError as exc:
        raise ValueError("That is not one of the twelve sun signs.") from exc
    record["key"] = sign
    record["dates"] = sign_dates(sign)
    # Text presentation, so the glyphs stay gold instead of turning into color emoji.
    record["glyph"] = f"{record['glyph']}\uFE0E"
    return record


def sign_label(sign: str) -> str:
    record = get_sign(sign)
    return f"{record['glyph']}  {record['name']}  ·  {record['dates']}"
