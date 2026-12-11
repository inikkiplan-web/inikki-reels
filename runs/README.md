# Run cards
One card per thinking run (AGENT.md 4.2, Block D). A scheduled task sends `RUN <name>` to the dispatcher chat; the
dispatcher starts a new session on `main` whose only instruction is "read `runs/<name>.md` and do exactly what it says".
To change what a run does, edit its card here. Rules for a paused series live in
`niches/tamil-cinema/other-series.md`, not in the cards; a card points there when that series has a slot. The Brain may not edit these (the Sync job refuses it).

| Card | When (IST) | In one line |
| --- | --- | --- |
| `plan.md` | 05:37 daily | Plan the day's reels (5 breakdowns while the other series are paused) |
| `refresh.md` | 16:37 daily | Light while only breakdowns post: bank top-up, feedback, cover scout, digest |
| `weekly.md` | Sunday 22:37 | Learn from the week, change rules, weekly report |
| `monthly.md` | 1st, 23:07 | Pace, lineup, costs, monthly review |
| `breaking.md` | When the news watch saved a lead (the catch-up check starts it; paused with Breaking news) | One verified breaking reel |
| `selftest.md` | On demand | Proves the run path works |

## The clock (GitHub metronome) and the dispatcher (made fresh every day)
The timed jobs are started by the GitHub metronome (`tools/metronome.py`), from the "clock" list in `runs/renew/tasks.json`.
No Claude chat is involved. The dispatcher's rules and its scheduled tasks live in `runs/renew/` (`dispatcher.md`,
`tasks.json`). Every day at 03:17 IST the task "iNiKKi · Chat manager" sends `RENEW` to the small chat manager
(`runs/renew/renewer.md`), which follows `runs/renew.md`: a new dispatcher, its tasks moved, the old ones removed. The chat manager itself is one
standing chat made by a Workshop session (`tasks.json` "renewer"); it never makes a successor. Change those files, not the scheduled tasks by hand. The missed-run check (`RUN catchup`) runs 5 times a day while
Breaking news is paused; the hourly one waits in `tasks.json` "paused" (`tests/test_paused.py` keeps this in step). To see what the chats cost: skill `token-audit`.
