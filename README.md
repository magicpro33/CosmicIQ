# CosmicIQ

A pocket planetarium for one sun sign, the people in your circle, and a sky that turns the page at midnight.

Pick a birthday or a sign. CosmicIQ remembers you on this browser, reads tonight's sky for your sign, keeps friends and family on the chart, and shows how your signs meet. You can also look up any sign, or any birthday, without guessing.

Basic is the default: the sun-sign sky you already know. Advanced, on the left with the menu, adds a moon sign and a rising sign from a birth year, time, and city, or from signs you already use. The Moon Phase page is in both modes. It shows the live phase, the phases still to come, and rare moons — supermoons, micromoons, blue moons, black moons, and eclipses — each with its own drawing.

The readings are sun-sign weather, plus an astronomical almanac for the Moon. They are not medical, legal, or financial advice, and they are not a full natal chart. A solar eclipse needs a filter made for the Sun.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## What you can do

- **Wander** stays at the top of every page: Tonight's Sky, Month & Year, Moon Phase, Your Circle, Cosmic Bonds, Star Lookup, and Traveler. The open page glows gold. On a desktop the row is wide enough that every choice is visible. On a phone the choices sit in one row you can swipe.
- **Tonight's Sky** opens on the turning chart. Tap it and the chart bursts, then the daily reading appears: the moon, a lucky number, color, and hour, a one-minute ritual, and a peek at tomorrow. Leave the page and come back, and the chart is waiting again. The reading stays the same until midnight in the timezone on your chart. In Advanced it also shows your sun, moon, and rising.
- **Month & Year** is the longer view of that same sign. The year is twelve months you can tap. The open month shows what to lean into, what to watch, one move, and the weeks. You can also look at last year and next year.
- **Moon Phase** is the almanac: the phase in the sky now, what it holds, the next new moons and quarters and full moons, and rare events with a drawing for each.
- **Basic / Advanced** stays in the sidebar. Basic is the default. Advanced asks for a birth moment on the Traveler page and on each person in the circle, and Star Lookup can open a birth moment too.
- **Your Circle** keeps the invite at the top. People you add sit below it as small stars. Tap a star for the sign breakdown. Tonight's Sky shows a birthday only when it falls within the next five days, and a browser notice can start then too.
- The **AI Upscale** logo in the sidebar opens https://aiupscalellc.netlify.app/donate.
- **Cosmic Bonds** is the weather between you and each person in the circle. The natal tone stays put. The day's number drifts a little after midnight.
- **Star Lookup** opens a sign by name, or by month and day.
- **Traveler** is your name, sign, timezone, star key, and the chart file you can download.

Birthdays use the common tropical calendar (Aries begins March 21, and so on). The Sun can change signs a day to either side of those edges depending on the year. On a cusp day the app says so, and you can choose the sign you actually use.

## How memory works

CosmicIQ keeps the chart in three places:

1. **This browser.** A small private note in local storage recognizes you when you come back, including after the app restarts.
2. **The server archive.** A SQLite file at `data/cosmiciq.db`. On your own computer this lasts. Set `DATA_DIR` if you want that file somewhere else, which is the right move on a host whose disk is replaced when the app redeploys.
3. **A downloaded chart.** The Traveler page saves a JSON file. That file restores the chart on a new browser, or after a host has been rebuilt and the archive is empty.

The **star key** on the Traveler page (it looks like `NOVA-A1B2C3`) finds a chart in the server archive. This browser does not need the key.

Streamlit Community Cloud replaces the server disk when the app redeploys. The browser note and a downloaded chart still last. The star key lasts across redeploys only if `DATA_DIR` points at a disk that stays.

## Tests

```bash
pip install pytest
pytest
```
