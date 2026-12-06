"""Daily sky, moon phase, and the weather between two signs.

Readings are original and deterministic: the same traveler, sign, and local
date always receive the same page, and the page turns after midnight.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from cosmiciq.profile import DEFAULT_TIMEZONE, coerce_timezone
from cosmiciq.signs import SIGN_ORDER, get_sign

SYNODIC = 29.530588853
# New moon on 2000-01-06 18:14 UT.
NEW_MOON_JD = 2451550.1

ELEMENT_SCORE = {
    ("Fire", "Fire"): 86,
    ("Earth", "Earth"): 84,
    ("Air", "Air"): 85,
    ("Water", "Water"): 87,
    ("Fire", "Air"): 88,
    ("Air", "Fire"): 88,
    ("Earth", "Water"): 86,
    ("Water", "Earth"): 86,
    ("Fire", "Earth"): 62,
    ("Earth", "Fire"): 62,
    ("Fire", "Water"): 58,
    ("Water", "Fire"): 58,
    ("Earth", "Air"): 64,
    ("Air", "Earth"): 64,
    ("Air", "Water"): 60,
    ("Water", "Air"): 60,
}

OPPOSITES = {
    frozenset({"aries", "libra"}),
    frozenset({"taurus", "scorpio"}),
    frozenset({"gemini", "sagittarius"}),
    frozenset({"cancer", "capricorn"}),
    frozenset({"leo", "aquarius"}),
    frozenset({"virgo", "pisces"}),
}

YOU_DO = {
    "Cardinal": "start the chapter",
    "Fixed": "keep the chapter open",
    "Mutable": "rewrite the chapter while it is happening",
}
THEY_DO = {
    "Cardinal": "starts the chapter",
    "Fixed": "keeps the chapter open",
    "Mutable": "rewrites the chapter while it is happening",
}

RELATION_POOL = {
    "Partner": "close",
    "Crush": "close",
    "Friend": "friend",
    "Best friend": "friend",
    "Family": "kin",
    "Parent": "kin",
    "Sibling": "kin",
    "Child": "kin",
    "Coworker": "work",
    "Roommate": "friend",
}


def local_now(timezone_name: str) -> datetime:
    zone = ZoneInfo(coerce_timezone(timezone_name or DEFAULT_TIMEZONE))
    return datetime.now(zone)


def julian_day(day: date) -> float:
    year = day.year
    month = day.month
    if month <= 2:
        year -= 1
        month += 12
    century = year // 100
    gregorian = 2 - century + century // 4
    return (
        math.floor(365.25 * (year + 4716))
        + math.floor(30.6001 * (month + 1))
        + day.day
        + gregorian
        - 1524.5
    )


def moon_phase(day: date) -> dict[str, float | str]:
    age = (julian_day(day) - NEW_MOON_JD) % SYNODIC
    fraction = age / SYNODIC
    illumination = (1 - math.cos(2 * math.pi * fraction)) / 2
    if fraction < 0.03 or fraction >= 0.97:
        name = "New Moon"
    elif fraction < 0.22:
        name = "Waxing Crescent"
    elif fraction < 0.28:
        name = "First Quarter"
    elif fraction < 0.47:
        name = "Waxing Gibbous"
    elif fraction < 0.53:
        name = "Full Moon"
    elif fraction < 0.72:
        name = "Waning Gibbous"
    elif fraction < 0.78:
        name = "Last Quarter"
    else:
        name = "Waning Crescent"
    return {
        "age": age,
        "fraction": fraction,
        "illumination": illumination,
        "name": name,
    }


MOON_NOTE = {
    "New Moon": "A quiet sky for planting one honest intention. You do not have to announce it yet.",
    "Waxing Crescent": "The intention has a sprout. Give it one small piece of evidence today.",
    "First Quarter": "A decision wants a side. Choose, then let the other options sit down.",
    "Waxing Gibbous": "You are close. Polish one thing instead of adding a new one.",
    "Full Moon": "What you have been carrying is visible now. Look at it kindly, then decide what stays.",
    "Waning Gibbous": "Share what you learned, or at least put it somewhere you can find it later.",
    "Last Quarter": "A good day for editing. Release one obligation that was only a habit.",
    "Waning Crescent": "The sky is thinning toward rest. Finish softly and leave a little blank space.",
}

ELEMENT_MOON = {
    "Fire": "Let it be brave, and small enough to start.",
    "Earth": "Give it a time, a place, or a tool.",
    "Air": "Write it in one sentence so it cannot wriggle away.",
    "Water": "Check how it feels in the body, not only in the plan.",
}

OPENERS: dict[str, tuple[str, ...]] = {
    "aries": (
        "The day already has a match struck. You do not need a louder plan. You need a cleaner first step.",
        "Courage showed up early. Use it on the door you have been walking past, not on a brand-new battle.",
        "Your honesty is an asset today if you aim it like a lantern and not like a siren.",
        "Something wants to begin. Give it twenty focused minutes before you give it a speech.",
    ),
    "taurus": (
        "The good part of today is tactile: a real meal, a finished corner, a promise you can touch.",
        "Slow is not stuck. Your pace is how the day becomes something you can keep.",
        "Comfort and courage are not opposites. Make the chair nice, then do the hard thing from it.",
        "Loyalty wants a practical shape today. Show up, bring the thing, stay through the ordinary part.",
    ),
    "gemini": (
        "Your mind is a bright hallway with several doors ajar. Pick one door and walk all the way in.",
        "A conversation is the plot today. Ask the second question, the one under the polite one.",
        "Curiosity is your lucky instrument. Point it at a person, not only at a feed.",
        "You can hold two ideas. You do not have to introduce them to everyone before lunch.",
    ),
    "cancer": (
        "The day has a tide in it. Notice who you want to feed, and also where you need a shoreline.",
        "Memory is close to the surface. Use it to be kind, not to reopen a closed kitchen.",
        "Home can be a place, a song, or the person who answers in a real voice. Visit one.",
        "Your softness is not a lack of direction. It knows who needs the lights left on.",
    ),
    "leo": (
        "Warmth is your specialty, and today it works best when somebody else gets to stand in it.",
        "The day likes a little ceremony. Light the good candle, wear the color, mean the compliment.",
        "Pride can be a hearth or a wall. Choose the version that invites people closer.",
        "You do not have to earn the spotlight by carrying the whole show. Shine, then pass a line.",
    ),
    "virgo": (
        "One precise kindness will outperform a perfect system today. Fix the small thing that helps a person.",
        "Your eye for detail is a gift when it serves the living, and a trap when it audits your worth.",
        "Make a list of three. Do the middle one first. Let the day feel orderly without becoming a trial.",
        "Devotion looks like follow-through. Finish the helpful thing and then stop improving it.",
    ),
    "libra": (
        "Beauty and fairness are both in season. Choose the option that lets more than one person breathe.",
        "You can hear every side. The missing note is your own preference, said out loud.",
        "A graceful no will do more for peace than a beautiful maybe.",
        "Partnership is the theme, including the partnership between you and your own taste.",
    ),
    "scorpio": (
        "The day has an undercurrent. You already feel it. Name it once, plainly, and it loses its power to lurk.",
        "Depth is welcome. Performance of mystery is optional. Let one trusted person see the real layer.",
        "Loyalty wants honesty more than intensity. A clear sentence beats a loaded silence.",
        "Something is ready to be composted: an old grudge, a stale secret, a story that no longer fits.",
    ),
    "sagittarius": (
        "The horizon is doing that thing again. You do not have to buy a ticket. You do have to tell the truth.",
        "Humor is a bridge today. Use it to cross toward someone, not away from the point.",
        "Meaning shows up in motion: a walk, a question, a book opened to the middle.",
        "Adventure can be local. Take the long way and let one new thought come home with you.",
    ),
    "capricorn": (
        "The staircase is real, and so is the landing. Climb one flight, then actually pause.",
        "Your reliability is magnetic today. People will lean. Choose what you are willing to hold.",
        "Ambition likes a dry joke and a closed laptop at a decent hour. Both count as discipline.",
        "Build the piece that future-you can find. A note, a folder, a promise with a date on it.",
    ),
    "aquarius": (
        "You are slightly ahead of the room, as usual. Bring one idea back in language the room can use.",
        "Friendship is the innovation today. Include someone without making it a project.",
        "Your principles want a human face. Apply the big value to one small interaction.",
        "Freedom and closeness can share a chair if nobody is guarding the exit.",
    ),
    "pisces": (
        "The dream is useful if you give it a shoreline. Capture one image, then return to the day.",
        "Mercy is your talent. Spend a little on yourself before you spend the rest on the world.",
        "Music, water, or a quiet walk will tune the instrument. Then make one kind choice on purpose.",
        "You are absorbing a lot. Put one feeling into a sentence so it does not have to live in your shoulders.",
    ),
}

BRIDGES = {
    "Fire": (
        "Heat is useful when it meets one log, not the whole forest.",
        "Boldness without a target just warms the air.",
        "The spark likes a witness. Tell one person what you are doing.",
        "Leave a little warmth in the room when you exit it.",
    ),
    "Earth": (
        "What you can touch, you can trust. Start there.",
        "A finished corner changes the whole room more than a new plan.",
        "Steadiness is allowed to include pleasure.",
        "The practical step is the spiritual one today.",
    ),
    "Air": (
        "A thought becomes real when it is said to a person or written where you can find it.",
        "Variety is food. Endless variety is skipping dinner.",
        "The clever route still needs a destination.",
        "Listen for the sentence under the sentence.",
    ),
    "Water": (
        "Feelings are information. They are not always instructions.",
        "The tide does not have to explain itself to be honored.",
        "Closeness grows faster when the door can also close.",
        "Name the feeling in plain words and the weather gets easier to dress for.",
    ),
}

ACTIONS = {
    "Fire": (
        "Send the message you have rewritten in your head. Two honest sentences are a complete spell.",
        "Take the bold small option on the list, then stop hunting for a bigger one.",
        "Walk faster than your worry for ten minutes and let the body vote.",
        "Start the thing in public enough that quitting would require an explanation.",
    ),
    "Earth": (
        "Clear one surface until your hands feel finished.",
        "Cook, mend, or file the thing you keep stepping over.",
        "Eat sitting down, without a second screen bargaining for your attention.",
        "Put a date on the task so it can stop living in your head.",
    ),
    "Air": (
        "Write the tangle in three lines and underline the line that matters.",
        "Change your route, even if it is only which chair you think in.",
        "Ask one sincere question and let the answer finish.",
        "Tell the idea to a person who will neither worship it nor puncture it for sport.",
    ),
    "Water": (
        "Put one feeling into a single plain sentence, out loud or on paper.",
        "Wash your hands slowly, as if the day can rinse off at the edges.",
        "Listen to a song that knows you and do nothing else for the length of it.",
        "Text someone safe a true thing, not a performance of being fine.",
    ),
}

LOVE = {
    "aries": (
        "Say the affectionate thing while you are still in the room. Future-you is a worse messenger.",
        "Chase is fun. Staying for the quiet part is the actual romance.",
        "Ask what pace the other person wants before you plan the whole parade.",
        "A direct compliment, specific and a little brave, will land better than a hint.",
    ),
    "taurus": (
        "Love wants proof you can taste: a shared meal, a repaired thing, an unhurried evening.",
        "Tell someone what about them feels like home. Be concrete.",
        "If you are clinging, loosen one finger. The right people do not require a lock.",
        "Plan a pleasure that does not need an audience.",
    ),
    "gemini": (
        "Flirt with curiosity. Ask something you do not already know the answer to.",
        "Put the phone face down while someone is mid-story. The story is the intimacy.",
        "Say which version of the plan you actually want. Mind-reading is not a love language here.",
        "Send the funny thought and the sincere one. They belong in the same note.",
    ),
    "cancer": (
        "Offer care, and also ask whether care is what is wanted. They are different gifts.",
        "A small domestic ritual with someone you love will refill you.",
        "You may miss a person who is standing in the next room. Close the distance.",
        "Let yourself be looked after for one ordinary thing.",
    ),
    "leo": (
        "Praise someone in detail, where they can hear it, and do not take the compliment back.",
        "Romance likes a little theater. It also likes you laughing at your own entrance.",
        "Ask to be chosen plainly. Hints are too small for your heart today.",
        "Share the good seat. Love looks better on you when it is not a solo.",
    ),
    "virgo": (
        "Care can be a fixed hinge or a packed lunch. Do one, and skip the apology for not doing both.",
        "Tell someone the specific way they make your life easier. They may not know.",
        "Perfection is a cold date. Warm and slightly unfinished is inviting.",
        "Let a loved one help you without correcting their method.",
    ),
    "libra": (
        "Name a preference. It gives the other person something true to meet.",
        "Beauty is a love letter today: a cleared table, a good shirt, a walk at the pretty hour.",
        "If you are keeping score to stay fair, try telling the truth instead.",
        "Partnership thrives when both people are visible. Step into the frame.",
    ),
    "scorpio": (
        "Intimacy wants one honest layer, not the entire ocean. Offer that layer.",
        "Jealousy is a weather report, not a verdict. Say the fear without building a case.",
        "A calm, direct question will get you further than a test.",
        "Let someone be ordinary with you. Depth can wear soft clothes.",
    ),
    "sagittarius": (
        "Invite someone into the idea you are excited about, and leave space for their version.",
        "Honesty is attractive when you stay for the reply.",
        "A shared stroll beats a grand theory of the relationship.",
        "Say what you want next, even if it is simply this weekend.",
    ),
    "capricorn": (
        "Reliability is romantic today. Do the thing you said, at the time you said.",
        "Let a loved one see you off duty. The unfinished you is still good company.",
        "A future plan is caring when it includes their actual life, not only the monument.",
        "Praise effort, including your own, out loud.",
    ),
    "aquarius": (
        "Closeness does not have to feel like a cage. Try ten undistracted minutes and notice.",
        "Tell someone the future you hope for them. Make it specific and kind.",
        "Your cool head is a gift. Add one warm sentence so it can be felt.",
        "Include a person in the weird thought. That is intimacy for you.",
    ),
    "pisces": (
        "Love is not a rescue mission. Sit beside someone instead of swimming them to shore.",
        "A tender message, short and true, is enough. You do not owe a poem unless you want one.",
        "Ask for comfort in a sentence a busy person can answer.",
        "Keep one feeling for yourself. Not everything soft has to be shared to be real.",
    ),
}

CRAFT = {
    "aries": (
        "Begin the project at the messy start. Momentum is your coworker.",
        "Cut the task down until it can be done before your patience leaves.",
        "Lead with the decision, then invite edits. Endless consensus will stall you.",
        "Put the hard call early in the day, while your fire is clean.",
    ),
    "taurus": (
        "Work with materials you respect. Quality will steady the pace.",
        "Protect a block of time as if it were an appointment with someone you love.",
        "Improve one existing thing instead of launching a cousin of it.",
        "Money and effort want a plain budget today: what goes in, what stays out.",
    ),
    "gemini": (
        "Capture ideas in one place before they start a second group chat.",
        "Teach or explain something. Your craft clarifies when it has a listener.",
        "Finish a draft that is allowed to be drafty. Send it to one person.",
        "Switch tasks only after the current one has a visible next step written down.",
    ),
    "cancer": (
        "Work that protects people will feel meaningful. Let that guide the priority.",
        "Make the workspace feel tended. A cup, a cloth, a closed extra tab.",
        "Trust the hunch about timing, then check it against the calendar.",
        "A private hour will produce more than a public performance of busy.",
    ),
    "leo": (
        "Present the work with a little pride. It helps other people see it.",
        "Create the piece only you would make, then stop sanding off the personality.",
        "Credit the collaborators in the light. Your shine gets bigger.",
        "Choose the project that makes you want to dress up for it, even at the desk.",
    ),
    "virgo": (
        "Edit, sort, or repair. Your craft is a kindness when it ships.",
        "Define done before you begin, or done will keep moving.",
        "The useful improvement is the one a person will feel by this evening.",
        "Batch the small tasks. Your mind likes a clean sequence.",
    ),
    "libra": (
        "Design the experience, not only the outcome. How it feels to use matters.",
        "Decide the aesthetic and the ethics, then stop reopening both.",
        "A collaboration needs a named owner. Beauty still needs a captain.",
        "Remove one element. Elegance is often subtraction.",
    ),
    "scorpio": (
        "Research the layer underneath. You will see the real problem faster than most.",
        "Share the finding with the person who can act on it, not with the crowd.",
        "A focused deep hour beats a day of hovering.",
        "Let a strategy die if the evidence has changed. That is power, not loss.",
    ),
    "sagittarius": (
        "Connect the work to a reason you believe in, or the task will feel like a hallway.",
        "Teach, pitch, or explore. Then pin the result to a next action.",
        "Say the bold recommendation. Cushioning it into fog helps no one.",
        "Leave the office of your mind. A change of scene will hand you the missing line.",
    ),
    "capricorn": (
        "Do the unglamorous step that makes next month easier.",
        "Set a boundary around your best hours and keep it like a meeting.",
        "Progress you can point to will calm you more than a mood of productivity.",
        "Ask for the resource you actually need. Stoicism is not a budget.",
    ),
    "aquarius": (
        "Question the usual method once, then commit to a trial.",
        "Your best work today might be connective: introducing the right people or ideas.",
        "Put the principle into a prototype. Ideals like a body.",
        "Work near others even if you stay in your own lane. The room helps.",
    ),
    "pisces": (
        "Start with the imaginative part, then give it a container: a page limit, a time, a form.",
        "Ambient noise or music will help until it starts to blur the edges. Notice the turn.",
        "Make something that comforts. Usefulness and beauty can be the same object.",
        "Stop when the work is tender and true. Overworking will fog it.",
    ),
}

SPIRIT = {
    "aries": (
        "Courage counts even when the brave act is a nap you stop feeling guilty about.",
        "Pray with your feet, if that is your way: move, and let the worry trail behind.",
        "Forgive a false start. The spark is not a contract.",
        "Thank your body for getting you to the starting line.",
    ),
    "taurus": (
        "Bless the ordinary: the cup, the chair, the fact that the day is long enough.",
        "Beauty is a legitimate spiritual practice. Notice one lovely real thing.",
        "Stillness will tell you more than another improvement.",
        "Gratitude lands when it is specific. Name the comfort.",
    ),
    "gemini": (
        "Wonder is holy on you. Follow one question all the way to a quiet answer.",
        "Your mind deserves a window. Look farther than the next notification.",
        "A short journal, even four lines, turns noise into a path.",
        "Laugh. It resets the instrument.",
    ),
    "cancer": (
        "Tend the inner house. A few minutes of true quiet is a kind of prayer.",
        "An ancestor, a memory, or a song can be company. Visit, then come back.",
        "You are allowed to be the person who needs care.",
        "Moonlight, or a lamp in its place, is enough ritual.",
    ),
    "leo": (
        "Joy is not frivolous. Let yourself be delighted without earning it.",
        "Generosity includes keeping a little warmth for your own chest.",
        "Create for the pleasure of making, with nobody to clap yet.",
        "The heart is a sun. It does not have to stare at itself to shine.",
    ),
    "virgo": (
        "Service is sacred when it does not erase the servant.",
        "Order a tiny corner as an offering, then leave the rest of the world unjudged.",
        "Your body keeps the books. Stretch, drink water, unclench the jaw.",
        "Humility is not the same as refusing your own goodness.",
    ),
    "libra": (
        "Peace begins where you stop abandoning your own preference.",
        "Make one thing more beautiful and call that enough devotion.",
        "Fairness to yourself is part of fairness.",
        "Breathe in a count of four. The scales like a rhythm.",
    ),
    "scorpio": (
        "Truth-telling can be a ritual if you do it without a blade.",
        "Release one old story into the imaginary fire. You know which one.",
        "Privacy is a sanctuary. Use it, then open the door on purpose.",
        "Trust is built in layers. You do not owe anyone the whole depth today.",
    ),
    "sagittarius": (
        "Awe is available on a regular street. Look up once.",
        "A belief you cannot laugh with is getting too tight. Loosen it.",
        "Hope is a practice: name one good possibility that is also realistic.",
        "The road is a teacher, even the road between the kettle and the window.",
    ),
    "capricorn": (
        "Endurance is a prayer only when it includes mercy.",
        "Climb down as faithfully as you climb up. Evening counts.",
        "Honor the work by stopping at the hour you chose.",
        "A little solemn joy suits you. Mark the day, even quietly.",
    ),
    "aquarius": (
        "The future is a place you can visit without leaving the people in front of you.",
        "Community is a spiritual technology. Use it kindly.",
        "Let an odd hope stay odd. It does not need to be normal to be true.",
        "Stars are just far suns. You are allowed to feel both science and wonder.",
    ),
    "pisces": (
        "Imagination is a chapel if you give it a door that closes.",
        "Compassion toward one real person beats a fog of saving everyone.",
        "Rest is not emptiness. It is where the music gathers.",
        "A bowl of water on a windowsill is a complete ritual if you mean it.",
    ),
}

AFFIRMATIONS = (
    "I can begin without seeing the whole road.",
    "Soft and steady both count as strong.",
    "My attention is a gift, and I can aim it.",
    "I tell the truth in a voice people can hear.",
    "Rest is part of the work.",
    "I am allowed to want what I want.",
    "Curiosity is a kind of courage.",
    "I keep the people I love in the light with me.",
    "One clear step is enough for today.",
    "I can be deep without being heavy.",
)

POWER_WORDS = (
    "lantern",
    "kindling",
    "harbor",
    "compass",
    "hearth",
    "quill",
    "tide",
    "porch light",
    "ember",
    "meadow",
    "keyhole",
    "north star",
    "open window",
    "salt",
    "comet",
    "garden key",
)

COLORS = {
    "Fire": ("candle gold", "poppy", "warm amber", "copper"),
    "Earth": ("moss", "sand", "olive", "clay"),
    "Air": ("pale gold", "citron", "linen", "sky silver"),
    "Water": ("pearl", "ink blue", "sea glass", "deep teal"),
}

RITUALS = {
    "Fire": (
        "Light a candle or step into a patch of sun and name the one thing you will start.",
        "Put on a song that speeds your walk, and take the long way to the next room.",
        "Roll your shoulders, pick the boldest small option, and do it before you sit back down.",
    ),
    "Earth": (
        "Touch something real for three breaths: a plant, a stone, a sweater, the floor.",
        "Make a drink slowly and finish it sitting down.",
        "Set out tomorrow's first tool tonight, so the morning already has a handle.",
    ),
    "Air": (
        "Open a window or step outside and name three sounds.",
        "Write a question on paper and leave it where you will see it after dark.",
        "Tell the day one sentence about what you are actually thinking.",
    ),
    "Water": (
        "Fill a glass of water and drink it as if it were part of the spell. It is.",
        "Hum a song from before you were busy, just through one chorus.",
        "Put a hand on your chest and say the feeling's real name once.",
    ),
}

ELEMENT_STORY = {
    ("Fire", "Fire"): (
        "You both run warm. Ideas catch fast, and so can tempers. Aim the heat at a "
        "shared project and the day feels like a bonfire instead of two matches in the wind."
    ),
    ("Earth", "Earth"): (
        "You both trust what you can touch. The pace is loyal and a little stubborn. "
        "Name the plan out loud so nobody is quietly building a different barn."
    ),
    ("Air", "Air"): (
        "You both think in drafts. The talk will be good. Pick one thread to finish, "
        "or the day becomes a lovely kite with no string."
    ),
    ("Water", "Water"): (
        "You both feel the weather before it is announced. That is intimate, and sometimes loud. "
        "Say one true sentence early, then let the rest be quiet company."
    ),
    ("Fire", "Air"): (
        "You bring the spark and they bring the wind. A thought can leave the room and become a plan. "
        "Don't let too many options blow the spark out."
    ),
    ("Air", "Fire"): (
        "You bring the wind and they bring the spark. Your ideas find a body when they get excited. "
        "Give the excitement one clear job."
    ),
    ("Earth", "Water"): (
        "You bring the ground and they bring the rain. Practical care meets feeling, which is how gardens happen. "
        "Ask what they need before you fix it."
    ),
    ("Water", "Earth"): (
        "You bring the rain and they bring the ground. Your feelings can land somewhere solid with them. "
        "Tell them the feeling, not only the forecast."
    ),
    ("Fire", "Earth"): (
        "You move like a flare and they move like a hill. Speed meets stamina. "
        "The day goes better if you agree on the pace before you start."
    ),
    ("Earth", "Fire"): (
        "You move like a hill and they move like a flare. You can steady them, and they can warm you. "
        "Don't confuse their hurry with a lack of care."
    ),
    ("Fire", "Water"): (
        "You boil. They deepen. Passion meets feeling, which can steam up a room. "
        "Lower the flame and ask a softer question."
    ),
    ("Water", "Fire"): (
        "You deepen. They boil. Their directness is not always a rejection of your mood. "
        "Translate, and don't disappear."
    ),
    ("Earth", "Air"): (
        "You want the thing built. They want to talk it through. Both are forms of care. "
        "Give the talk a landing place: one decision, then hands to the work."
    ),
    ("Air", "Earth"): (
        "You want to explore the idea. They want to know what happens on Tuesday. "
        "Offer the practical piece and they will meet you in the conversation."
    ),
    ("Air", "Water"): (
        "You think it. They feel it. The gap is not a lack of love. "
        "Check the feeling under their silence, and the thought under your joke."
    ),
    ("Water", "Air"): (
        "You feel it. They think it. Ask what they mean before you decide what they feel. "
        "Then tell them the feeling in one clean line."
    ),
}

OPPOSITE_NOTE = {
    ("aries", "libra"): (
        "Aries and Libra are an axis of me and we. One strikes the match, the other checks the room. "
        "It sings when you take turns at the center."
    ),
    ("aquarius", "leo"): (
        "Leo and Aquarius are an axis of the heart and the future. One shines in person, the other cares from a wider orbit. "
        "The warmth works when the freedom is real."
    ),
    ("cancer", "capricorn"): (
        "Cancer and Capricorn are an axis of home and mountain. One guards the soft interior, the other builds the outer wall. "
        "Care and ambition can sit at the same table."
    ),
    ("gemini", "sagittarius"): (
        "Gemini and Sagittarius are an axis of questions and quests. One opens windows, the other points at the horizon. "
        "Leave room for both the joke and the meaning."
    ),
    ("pisces", "virgo"): (
        "Virgo and Pisces are an axis of detail and dream. One mends the net, the other swims through it. "
        "Be gentle with how differently you notice the world."
    ),
    ("scorpio", "taurus"): (
        "Taurus and Scorpio are an axis of keeping and knowing. One builds the garden, the other feels what is under it. "
        "Trust grows when nobody plays games with the truth."
    ),
}

TODAY_LINES = {
    "close": (
        "Today the air between you and {name} wants a specific kindness more than a grand gesture.",
        "You and {name} can skip the performance. Ten unrushed minutes will do more.",
        "Something small has been unsaid. With {name}, today favors the plain version.",
        "Match {name}'s pace once before you suggest your own.",
    ),
    "kin": (
        "You and {name} do not have to feel the same thing to be on the same side.",
        "History is in the room with {name}. Lead with the present tense.",
        "A practical kindness will land better with {name} today than a speech.",
        "Let {name} finish the thought. The bond likes being listened to.",
    ),
    "friend": (
        "You and {name} can tell the truth today without calling a summit.",
        "Send {name} the joke and the real question underneath it.",
        "Make a tiny plan with {name}: a walk, a call, a shared snack.",
        "You do not need a reason to check on {name}. The day is the reason.",
    ),
    "work": (
        "You and {name} get further if the task is named before the feelings about the task.",
        "Agree on the finish line with {name}, then protect it from extra ideas.",
        "Credit {name} out loud for one concrete thing. It changes the air.",
        "If you disagree with {name}, say the shared goal first.",
    ),
}

GESTURES = {
    "Partner": (
        "Cook or fetch one thing they like and eat it without a screen.",
        "Name a specific thing you saw them do well.",
        "Share the same room on purpose, with nowhere else to be for a little while.",
        "Ask how their body is, and mean the answer.",
    ),
    "Crush": (
        "Send a short note about one real detail you liked. Then put the phone down.",
        "Invite them to a walk, not a performance.",
        "Remember a small thing they said and bring it back kindly.",
        "Be easy to answer. A simple question beats a dazzling monologue.",
    ),
    "Friend": (
        "Send the voice note, the meme, or the 'this made me think of you.'",
        "Ask them how they actually are, then wait.",
        "Offer a concrete help: a ride, a link, a second pair of eyes.",
        "Make a plan with a day on it, even a small one.",
    ),
    "Best friend": (
        "Tell them the unedited version, briefly, and let them be on your side.",
        "Share a private joke and a true update in the same breath.",
        "Ask what they need this week, not only how they are in general.",
        "Protect their confidence if they hand you one.",
    ),
    "Family": (
        "Lead with a practical kindness: a call, a meal, a lifted bag.",
        "Ask about their day before you offer a theory of their life.",
        "Share a memory without using it as a scorecard.",
        "Leave them an easy way to say no.",
    ),
    "Parent": (
        "Ask a question you do not already have a speech prepared for.",
        "Tell them one ordinary good thing from your day.",
        "Help with something visible, then don't invoice them emotionally.",
        "If the old pattern shows up, name the present moment instead.",
    ),
    "Sibling": (
        "Text them the ridiculous thing, the way only you two laugh.",
        "Ask for their actual opinion and let it stand.",
        "Skip the childhood role for one conversation. Talk as the ages you are.",
        "Back them in public, tease them in private, kindly.",
    ),
    "Child": (
        "Give them ten minutes with your phone in another room.",
        "Ask what they are making up inside their head.",
        "Let them teach you one small thing.",
        "Leave a note where they will find it.",
    ),
    "Coworker": (
        "Send the clear note: what is needed, by when, and why it matters.",
        "Thank them for a specific save or a clean handoff.",
        "Ask what would make the task easier before you add to it.",
        "Keep the feedback about the work, and keep it private if it is sharp.",
    ),
    "Roommate": (
        "Handle one shared chore before anyone has to mention it.",
        "Ask before you borrow the quiet, the kitchen, or the last good snack.",
        "Put on a small kindness: a cleaned counter, a note, their mug washed.",
        "Name a house preference out loud instead of sighing at it.",
    ),
}


def _pick(pool: tuple[str, ...] | list[str], day: date, salt: int, turn: int = 0) -> str:
    index = (day.toordinal() + salt + turn * 17) % len(pool)
    return pool[index]


def _salt(sign: str) -> int:
    return SIGN_ORDER.index(sign) * 5


def lucky_time(day: date, salt: int) -> str:
    hour = 7 + (day.toordinal() + salt) % 14
    minute = (0, 10, 20, 30, 40, 50)[(day.toordinal() * 3 + salt) % 6]
    suffix = "AM" if hour < 12 else "PM"
    hour12 = hour % 12 or 12
    return f"{hour12}:{minute:02d} {suffix}"


def natal_title(user_sign: str, other_sign: str) -> str:
    if user_sign == other_sign:
        return "Same star"
    if frozenset({user_sign, other_sign}) in OPPOSITES:
        return "Magnetic axis"
    user = get_sign(user_sign)
    other = get_sign(other_sign)
    if user["element"] == other["element"]:
        return "Kindred element"
    pair = (user["element"], other["element"])
    if pair in {("Fire", "Air"), ("Air", "Fire"), ("Earth", "Water"), ("Water", "Earth")}:
        return "Easy weather"
    return "Different weather"


def natal_score(user_sign: str, other_sign: str) -> int:
    if user_sign == other_sign:
        return 84
    if frozenset({user_sign, other_sign}) in OPPOSITES:
        return 74
    user = get_sign(user_sign)
    other = get_sign(other_sign)
    base = ELEMENT_SCORE[(str(user["element"]), str(other["element"]))]
    if user["modality"] == other["modality"]:
        base -= 10
    return max(40, min(92, base))


def today_word(score: int) -> str:
    if score >= 85:
        return "Radiant"
    if score >= 72:
        return "Flowing"
    if score >= 58:
        return "Lively"
    if score >= 48:
        return "Sparking"
    return "Gentle"


@dataclass(frozen=True)
class DailyReading:
    sign: str
    day: date
    opener: str
    bridge: str
    action: str
    love: str
    craft: str
    spirit: str
    affirmation: str
    power_word: str
    lucky_number: int
    lucky_color: str
    lucky_time: str
    ritual: str
    moon_name: str
    moon_illumination: float
    moon_fraction: float
    moon_note: str

    @property
    def paragraph(self) -> str:
        return " ".join((self.opener, self.bridge, self.action))


def daily_reading(sign: str, day: date) -> DailyReading:
    record = get_sign(sign)
    salt = _salt(sign)
    element = str(record["element"])
    moon = moon_phase(day)
    moon_name = str(moon["name"])
    return DailyReading(
        sign=sign,
        day=day,
        opener=_pick(OPENERS[sign], day, salt, 0),
        bridge=_pick(BRIDGES[element], day, salt, 1),
        action=_pick(ACTIONS[element], day, salt, 2),
        love=_pick(LOVE[sign], day, salt, 3),
        craft=_pick(CRAFT[sign], day, salt, 4),
        spirit=_pick(SPIRIT[sign], day, salt, 5),
        affirmation=_pick(AFFIRMATIONS, day, salt, 6),
        power_word=_pick(POWER_WORDS, day, salt, 7),
        lucky_number=1 + (day.toordinal() * 7 + salt * 3) % 99,
        lucky_color=_pick(COLORS[element], day, salt, 8),
        lucky_time=lucky_time(day, salt),
        ritual=_pick(RITUALS[element], day, salt, 9),
        moon_name=moon_name,
        moon_illumination=float(moon["illumination"]),
        moon_fraction=float(moon["fraction"]),
        moon_note=f"{MOON_NOTE[moon_name]} {ELEMENT_MOON[element]}",
    )


@dataclass(frozen=True)
class Bond:
    other_name: str
    other_sign: str
    relation: str
    natal_score: int
    today_score: int
    natal_title: str
    today_word: str
    element_line: str
    modality_line: str
    axis_line: str
    today_line: str
    gesture: str


def bond_between(
    user_sign: str,
    other_sign: str,
    other_name: str,
    relation: str,
    day: date,
) -> Bond:
    user = get_sign(user_sign)
    other = get_sign(other_sign)
    base = natal_score(user_sign, other_sign)
    salt = _salt(user_sign) + _salt(other_sign) + sum(ord(character) for character in other_name) % 17
    jitter = ((day.toordinal() + salt) % 11) - 5
    today = max(36, min(96, base + jitter))
    if user_sign == other_sign:
        element_line = (
            f"Two {other['name']}s. You recognize each other quickly, which is a gift and a mirror. "
            "Name one difference on purpose today so you do not become an echo."
        )
    else:
        element_line = ELEMENT_STORY[(str(user["element"]), str(other["element"]))]
    if user["modality"] == other["modality"]:
        modality_line = (
            f"You are both {str(user['modality']).lower()} signs, so you tend to press the same pedal. "
            f"You each {YOU_DO[str(user['modality'])]}. Decide who leads the first step."
        )
    else:
        modality_line = (
            f"You {YOU_DO[str(user['modality'])]}, and {other_name} "
            f"{THEY_DO[str(other['modality'])]}. That handoff can be the best part of the pair."
        )
    axis = OPPOSITE_NOTE.get(tuple(sorted((user_sign, other_sign))), "")
    pool = RELATION_POOL.get(relation, "friend")
    today_line = _pick(TODAY_LINES[pool], day, salt, 1).replace("{name}", other_name)
    gesture = _pick(GESTURES.get(relation, GESTURES["Friend"]), day, salt, 2)
    return Bond(
        other_name=other_name,
        other_sign=other_sign,
        relation=relation,
        natal_score=base,
        today_score=today,
        natal_title=natal_title(user_sign, other_sign),
        today_word=today_word(today),
        element_line=element_line,
        modality_line=modality_line,
        axis_line=axis,
        today_line=today_line,
        gesture=gesture,
    )


def pretty_date(day: date) -> str:
    return f"{day.strftime('%A')}, {day.strftime('%B')} {day.day}"


def tomorrow(day: date) -> date:
    return day + timedelta(days=1)
