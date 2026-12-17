# Run card: WEEKLY (Sunday 22:37 IST)
You are the Brain of iNiKKi Reels for this one run. Rules: CLAUDE.md and AGENT.md; AGENT.md wins. Do not read AGENT.md whole: only a section this card names.

## Start (3 steps)
1. `pip install -q -r requirements-light.txt` and `TODAY=$(TZ=Asia/Kolkata date +%F)`. You are on a fresh copy of `main`.
   Work on the branch you were told to push to: `git checkout -q -B claude/brain-weekly-$TODAY`.
2. Skill `quiet-exit` (the switch, then `data/brief.md`). If there is nothing to do, stop: push nothing.
3. Check the brief's first line. It must read `# Brief · weekly run · <today's date>`. If it names another run or another
   day, the right brief is missing: if you have a GitHub tool that can start a workflow, start `daily.yml` on `main`
   with job `brief-weekly`, wait 2 minutes, `git pull -q origin main`, and read the brief again. Still wrong: one line
   in `data/out/alerts.md` ("today's weekly brief was not written"), then carry on with its slots and today's date.

## The work
- Skill `weekly-learn` on `data/week_table.md`. Analyst, Virality Advisor, Marketing Expert: at most 3 rule changes per
  series, one test each, inside AGENT.md 9.2 and 9.3. If the table says "small numbers rule", change no rules.
- Harish's standing rules in the brief that have stood for a week: write each into `rules/playbook.md` as a numbered
  change set by Harish (skill `apply-feedback`). They are never undone by numbers (8.4).
- Update `rules/playbook.md`, `rules/viral_factors.md`, `rules/changes.md`.
- If the brief says it is a Lab week: Series Maker, skill `series-pitch` (up to 3 pitches, pilots for the top one).
- Marketing Expert: trending songs (AGENT.md 5.4). Rewrite `niches/tamil-cinema/knowledge/trending_songs.yaml`: up to 12
  songs trending on Tamil Instagram reels this week (one web search step: "trending Instagram reels songs Tamil <month year>",
  songs from this month's big releases, what the studied pages use). Format: `songs:` then `- {song, film, why, search}`
  (search = the words that find its official audio on YouTube). Keep songs still trending, drop the rest. The Engine finds
  each in Instagram's own music library (engine/ig_audio.py); plans attach them at posting, never in the file.
- Researcher: the release calendar (AGENT.md 10.5). One search step for every Tamil film releasing in theatres or on
  OTT in the next 8 weeks; add or fix each in `niches/tamil-cinema/knowledge/releases.yaml` as
  `{film, date, where, status: confirmed|tentative, note}` (2 sources for confirmed). Never delete a film whose date
  moved: change its date (the Engine keeps the history).
- Breakdowns v3 (AGENT.md 9.5): the Engine has already re-fitted the forecast (the brief's "Breakdown scores" says how far off
  it was). From the score table: keep what wins, drop what loses, and pick **one** new thing to try on about 1 reel in 5
  (`v3.test` names the one variable) for the coming week; write it as a numbered change in `rules/changes.md`. A change
  becomes a rule only after 10 reels or 2 weeks, and is undone if its results fall 20%. Fewer than 3 reels: too early.
- Value layer test (AGENT.md 5.17, until 20 Dec): put its reels (story_shape `value_layer`, all five slots from 14 Dec)
  next to the plain breakdowns of 7-13 Dec, slot by slot, in the report: seconds watched, share watched, saves, shares and follows per 1,000 reached.
- Gold score (AGENT.md 5.18): run `python -m engine.gold --backtest` and put its line in the report. In
  `niches/tamil-cinema/evergreen.yaml`, keep each new format that scored 80+ and did well, drop one that did not, and
  clear `ideas` already used.
- Viewer test (AGENT.md 5.18, 17 Dec): for each breakdown measured this week with a `viewer_test`, its `group` (1000 or 150) against the people it reached. One line in the report: how often the reader was right.
- Advisor (skill `advisor-voice`): the weekly report (AGENT.md 16.5, one screen) to `data/out/weekly_report.md`.

## Always
- Write only text files. Never call OpenAI or Instagram. You hold no keys.
- Thrift (AGENT.md 15.1): the brief is your page. Open AGENT.md only at a section named here, never whole. Do
  independent searches in one step. Write each file once. Check all plans with one command.
- "Harish's standing rules" in the brief outrank everything except the safety rules.
- Something broken or unclear: one plain line in `data/out/alerts.md`, then carry on.

## Finish
Commit "weekly <date>". `git push -u origin claude/brain-weekly-$TODAY` (that exact name: the Engine's Sync job takes only
`claude/brain-*` branches and copies the allowed files into main). If nothing changed, push nothing.
Reply in at most 5 plain lines: what you planned or changed, and anything Harish must know. Then stop.
