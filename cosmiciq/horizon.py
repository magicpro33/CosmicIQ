"""A simple month and year for one sun sign.

The same sign and calendar month always read the same way. Weeks are
seven-day stretches counted from the first of the month, so a short last
stretch can be one to six days.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date

from cosmiciq.signs import MONTHS, get_sign

YEAR_LINE = {
    "aries": "This year rewards a start you finish. Courage opens the door. Staying builds the room.",
    "taurus": "This year wants a life that feels well made. Keep what is good, and loosen one gate.",
    "gemini": "This year is a conversation. Follow the thread that still interests you after the joke.",
    "cancer": "This year is about home, in the wide sense. Protect the room, and leave one window open.",
    "leo": "This year wants your light on something real. Shine, then stay for the work after the applause.",
    "virgo": "This year favors care over hurry. Fix the useful thing. Leave the rest unpolished on purpose.",
    "libra": "This year asks for a fair balance. Choose the peace you can keep, not the peace that erases you.",
    "scorpio": "This year goes deep and then comes back up. Tell the truth once, cleanly, and let it land.",
    "sagittarius": "This year wants a horizon you can walk. Aim far, and pack for the actual road.",
    "capricorn": "This year builds. One sturdy step at a time still reaches the ridge.",
    "aquarius": "This year likes an original idea that other people can use. Share the plan, then help build it.",
    "pisces": "This year moves like water. Trust the feeling, then give it a shape someone else can see.",
}

MODALITY_NOTE = {
    "Cardinal": "You like to open things. Open this month once, then follow through.",
    "Fixed": "You keep what you start. Choose a pace you will still like in the last week.",
    "Mutable": "You can change course. Change it once, then stay with the new road.",
}

# word, theme, then Fire / Earth / Air / Water as (lean, watch, move)
_MONTHS: dict[int, tuple[str, str, dict[str, tuple[str, str, str]]]] = {
    1: (
        "Begin",
        "January is a quiet doorway. Walk through it at a walking pace.",
        {
            "Fire": (
                "Name one start and give it a finish line.",
                "New fires are easy. Tending them is the month.",
                "Do the first step before noon on one chosen day.",
            ),
            "Earth": (
                "Make one daily thing nicer, and keep it there.",
                "Comfort can turn into a locked door.",
                "Open one small plan you have been postponing.",
            ),
            "Air": (
                "Pick the idea that still interests you on day three.",
                "A dozen beginnings will feel like progress and leave you tired.",
                "Write the idea in one sentence and send it to one person.",
            ),
            "Water": (
                "Begin where you feel safe enough to be honest.",
                "Do not disappear into the new year. Stay reachable.",
                "Tell someone one hope for the month.",
            ),
        },
    ),
    2: (
        "Mend",
        "February is short and close. Repair beats reinvention.",
        {
            "Fire": (
                "Fix what you broke with speed, then stay kind.",
                "Pride will try to skip the apology.",
                "Say the simple sorry, or the simple thank you.",
            ),
            "Earth": (
                "Patch what you use every day.",
                "A perfect redo can wait.",
                "Mend one object, one habit, or one plan.",
            ),
            "Air": (
                "Clear up a misunderstanding in plain words.",
                "A joke can hide the sentence that mattered.",
                "Send the message you have rewritten three times.",
            ),
            "Water": (
                "Tend a feeling instead of flooding the room with it.",
                "Old hurt can dress up as a new problem.",
                "Give the feeling a name, then take a walk.",
            ),
        },
    ),
    3: (
        "Open",
        "March opens the windows. Let one fresh thing in.",
        {
            "Fire": (
                "Take the dare that has a real path, not only a spark.",
                "Impatience will call every delay an insult.",
                "Start before you talk yourself out of it.",
            ),
            "Earth": (
                "Plant something you can check on later.",
                "Rushing the thaw will not warm the ground.",
                "Prepare one place for what you want to grow.",
            ),
            "Air": (
                "Learn one new thing and tell it back in your own words.",
                "Novelty is not the same as direction.",
                "Follow one curiosity all the way to a page of notes.",
            ),
            "Water": (
                "Let a new feeling stay small at first.",
                "You do not have to merge with every mood.",
                "Try one gentle ritual and keep it for a week.",
            ),
        },
    ),
    4: (
        "Grow",
        "April is for growing what you already planted.",
        {
            "Fire": (
                "Feed the project that already has a pulse.",
                "Do not demand a harvest from a young start.",
                "Give it three honest work sessions.",
            ),
            "Earth": (
                "Water the habit that is already helping.",
                "More is not always richer.",
                "Keep the routine and add one pleasant detail.",
            ),
            "Air": (
                "Develop the idea that other people can join.",
                "A clever twist can uproot a good plan.",
                "Share a draft before it is perfect.",
            ),
            "Water": (
                "Let trust grow by staying, not by proving.",
                "Testing people every day will wilt the bond.",
                "Keep one promise that is easy to see.",
            ),
        },
    ),
    5: (
        "Bloom",
        "May wants to be seen. Let something you made meet the light.",
        {
            "Fire": (
                "Show your work and enjoy the warmth.",
                "Applause is a visit, not a home.",
                "Put one finished thing where someone else can find it.",
            ),
            "Earth": (
                "Share the beauty you have been saving for later.",
                "Waiting for perfect weather can hide a good life.",
                "Set a table, a page, or a plan, and invite one person.",
            ),
            "Air": (
                "Say the bright idea out loud.",
                "Performing every thought will tire the people who love you.",
                "Choose one conversation and be fully in it.",
            ),
            "Water": (
                "Let joy be uncomplicated for a week.",
                "You may distrust a good mood. Stay with it anyway.",
                "Plan one sweet hour and protect it.",
            ),
        },
    ),
    6: (
        "Steady",
        "June asks you to keep the rhythm once the days grow long.",
        {
            "Fire": (
                "Pace the fire so it lasts.",
                "A winning streak can spend you.",
                "Rest on purpose for one afternoon.",
            ),
            "Earth": (
                "Stay with the work that feeds you.",
                "Duty can crowd out pleasure. Leave room for both.",
                "Keep the schedule and add one delicious pause.",
            ),
            "Air": (
                "Stay with one subject long enough to get good at it.",
                "Summer scatter is still scatter.",
                "Finish a thread before you open a new one.",
            ),
            "Water": (
                "Keep your inner tide on a kind schedule.",
                "Other people's moods are not yours to carry all month.",
                "Check in with yourself before you check on everyone else.",
            ),
        },
    ),
    7: (
        "Shine",
        "July is full light. Use it on what matters, then find the shade.",
        {
            "Fire": (
                "Be visible for a reason you respect.",
                "Heat makes sharp words cheaper. Spend them slowly.",
                "Celebrate one real win, then stop while it is still kind.",
            ),
            "Earth": (
                "Enjoy the body of your life: food, sun, a job well done.",
                "Comfort can slide into stubbornness.",
                "Say yes to one invitation and no to one drain.",
            ),
            "Air": (
                "Think in the open air. A walk will edit you.",
                "Do not argue just because the day is bright.",
                "Take one idea outside and decide it there.",
            ),
            "Water": (
                "Let yourself be happy without a hidden test.",
                "Intensity is not required for a good day.",
                "Share a simple pleasure with someone calm.",
            ),
        },
    ),
    8: (
        "Harvest",
        "August gathers. Notice what grew, and keep the best of it.",
        {
            "Fire": (
                "Claim the result of the work you actually did.",
                "If it did not grow, do not scorch the field.",
                "Name one success and one thing you will not repeat.",
            ),
            "Earth": (
                "Store what is useful and give away what is extra.",
                "Keeping the whole crop will weigh down September.",
                "Finish, label, and set one thing aside for later.",
            ),
            "Air": (
                "Collect what you learned into a few clear lines.",
                "A pile of notes is not a conclusion.",
                "Write the lesson in one paragraph.",
            ),
            "Water": (
                "Keep the feeling that nourished you.",
                "Nostalgia can edit the summer into a myth.",
                "Thank someone who made the season kinder.",
            ),
        },
    ),
    9: (
        "Sort",
        "September is a desk in good light. Sort, then begin cleanly.",
        {
            "Fire": (
                "Aim at a fall goal you can reach by hand.",
                "Do not declare war on your own calendar.",
                "Pick the hill and take the first step this week.",
            ),
            "Earth": (
                "Make the practical life tidy enough to trust.",
                "A perfect system is optional. A working one is not.",
                "Clear one surface and one list.",
            ),
            "Air": (
                "Choose the study, the skill, or the question for the season.",
                "Signing up for everything is a way to avoid choosing.",
                "Commit to one book, class, or practice.",
            ),
            "Water": (
                "Return to a feeling of home as the light changes.",
                "The shift of season can feel like loss. It is also a door.",
                "Make one evening feel like yours.",
            ),
        },
    ),
    10: (
        "Deep",
        "October goes one layer down. Look honestly, then come back up.",
        {
            "Fire": (
                "Use courage for a truth, not for a fight.",
                "Heat can mistake fear for an enemy.",
                "Say one true sentence and let it stand.",
            ),
            "Earth": (
                "Look at what your habits are really building.",
                "Do not shame yourself into a better life.",
                "Change one habit by making it easier.",
            ),
            "Air": (
                "Ask the question under the question.",
                "Analysis can become a hiding place.",
                "Decide one small thing before the month ends.",
            ),
            "Water": (
                "Feel it through, then give it a shore.",
                "Dwelling is not the same as depth.",
                "Write it down, then do something ordinary and kind.",
            ),
        },
    ),
    11: (
        "Thanks",
        "November is for gratitude with details, and for rest that is allowed.",
        {
            "Fire": (
                "Thank people in public and in private.",
                "A restless mind will call rest laziness.",
                "Name three things that actually helped you.",
            ),
            "Earth": (
                "Appreciate the sturdy parts of your life.",
                "Do not spend the month only bracing for next year.",
                "Cook, fix, or offer one concrete thanks.",
            ),
            "Air": (
                "Tell the story of the year without making yourself every scene.",
                "Comparison is a loud guest. You can ask it to leave.",
                "Send one specific note of thanks.",
            ),
            "Water": (
                "Let gratitude be tender, not a performance.",
                "You can be thankful and still be tired.",
                "Rest one evening without earning it first.",
            ),
        },
    ),
    12: (
        "Hearth",
        "December closes the circle. Warm what is already here.",
        {
            "Fire": (
                "Be the light in the room, then sit down and stay.",
                "A dramatic ending is still an ending. Choose a gentle one.",
                "Give one generous thing and keep one night quiet.",
            ),
            "Earth": (
                "Make the house, the meal, or the plan feel held.",
                "Overdoing the holidays will not prove your love.",
                "Prepare one comfort and decline one extra.",
            ),
            "Air": (
                "Close the loops that matter and leave the trivia behind.",
                "You do not owe everyone a perfect message.",
                "Finish one conversation with warmth.",
            ),
            "Water": (
                "Keep a soft place for yourself inside the noise.",
                "Other people's feelings can flood a small month.",
                "Choose one tradition that feels like you, and skip one that does not.",
            ),
        },
    ),
}

WEEKS = {
    "Fire": (
        ("Spark", "Open {month} by choosing one yes and letting the other ideas wait."),
        ("Climb", "Put the hardest hour in the middle of this stretch, while the fire is still warm."),
        ("Share", "Show someone what you started. A flame likes to be seen."),
        ("Bank", "Finish one thing and leave the rest unlit."),
        ("Ember", "These last days are for warmth, not a second project."),
    ),
    "Earth": (
        ("Ground", "Set the table for {month}: one habit, one place, one promise."),
        ("Tend", "Keep the useful rhythm. Small care beats a grand redo."),
        ("Offer", "Share something solid, like a meal, a fix, or a kept plan."),
        ("Keep", "Protect what is working. Do not renovate a room that already holds you."),
        ("Store", "Use the extra days to restock, not to start over."),
    ),
    "Air": (
        ("Ask", "Begin {month} with one real question, and follow it past the first answer."),
        ("Connect", "Have the conversation you have been editing in your head."),
        ("Trade", "Pass an idea to someone who can use it."),
        ("Edit", "Close a tab. Keep the thought that still matters."),
        ("Drift", "Let the last days be light. Not every thread needs a bow."),
    ),
    "Water": (
        ("Feel", "Let {month} start with how you actually feel, before you explain it."),
        ("Shelter", "Make one hour soft: a bath, a walk, or a door that can stay shut."),
        ("Trust", "Tell one true thing to someone who has earned it."),
        ("Release", "Put down a worry that is only loud because it is old."),
        ("Tide", "The last days can recede. You do not have to hold the whole month."),
    ),
}


@dataclass(frozen=True)
class YearTile:
    month: int
    name: str
    short: str
    word: str
    current: bool


@dataclass(frozen=True)
class WeekSlice:
    start: date
    end: date
    word: str
    line: str
    current: bool

    @property
    def label(self) -> str:
        if self.start == self.end:
            return f"{MONTHS[self.start.month - 1]} {self.start.day}"
        if self.start.month == self.end.month:
            return f"{MONTHS[self.start.month - 1]} {self.start.day}–{self.end.day}"
        return (
            f"{MONTHS[self.start.month - 1]} {self.start.day}–"
            f"{MONTHS[self.end.month - 1]} {self.end.day}"
        )


@dataclass(frozen=True)
class MonthView:
    year: int
    month: int
    name: str
    word: str
    theme: str
    modality: str
    lean: str
    watch: str
    move: str
    weeks: tuple[WeekSlice, ...]
    current: bool


def year_line(sign: str) -> str:
    return YEAR_LINE[sign]


def month_spans(year: int, month: int) -> list[tuple[date, date]]:
    last = calendar.monthrange(year, month)[1]
    spans: list[tuple[date, date]] = []
    start = 1
    while start <= last:
        end = min(start + 6, last)
        spans.append((date(year, month, start), date(year, month, end)))
        start = end + 1
    return spans


def year_tiles(sign: str, year: int, today: date) -> list[YearTile]:
    del sign
    tiles: list[YearTile] = []
    for month in range(1, 13):
        word, _theme, _elements = _MONTHS[month]
        tiles.append(
            YearTile(
                month=month,
                name=MONTHS[month - 1],
                short=MONTHS[month - 1][:3].upper(),
                word=word,
                current=today.year == year and today.month == month,
            )
        )
    return tiles


def month_view(sign: str, year: int, month: int, today: date) -> MonthView:
    record = get_sign(sign)
    element = str(record["element"])
    word, theme, elements = _MONTHS[month]
    lean, watch, move = elements[element]
    beats = WEEKS[element]
    weeks: list[WeekSlice] = []
    for index, (start, end) in enumerate(month_spans(year, month)):
        beat_word, beat_line = beats[index]
        weeks.append(
            WeekSlice(
                start=start,
                end=end,
                word=beat_word,
                line=beat_line.format(month=MONTHS[month - 1]),
                current=start <= today <= end,
            )
        )
    return MonthView(
        year=year,
        month=month,
        name=MONTHS[month - 1],
        word=word,
        theme=theme,
        modality=MODALITY_NOTE[str(record["modality"])],
        lean=lean,
        watch=watch,
        move=move,
        weeks=tuple(weeks),
        current=today.year == year and today.month == month,
    )
