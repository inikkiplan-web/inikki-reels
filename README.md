# iNiKKi Reels

A self-running Tamil cinema Instagram page (@inikki_reels).

**Running it day to day: `GUIDE.md`** (every control, loop and ready prompt, in plain language). The Control Room page: in your Claude account (its link is kept out of this public repository).

**Changing it: start with `AGENT.md`.** It is the whole design in one file. Build sessions begin with the `workshop` skill.

- `runs/` — one card per thinking run · `control-room/` — the Control Room's instructions and page
- `config/` — global settings and the safety rules
- `team/` — one card per role
- `brands/inikki-reels/` — brand kit, colours, fonts, image styles
- `niches/tamil-cinema/` — niche profile, series, motion-graphics library, lineups, film bank, recommended-films log, sources, meme index
- `rules/` — the playbook the agent learns into, viral factors, notes for the older looks, change log
- `lab/` — ideas, pitches and pilot results for new series
- `plans/` — one small plan per reel, written by the Brain (the approved reference set is `plans/reference/`)
- `data/` — brief, metrics and feedback (text only)
- `engine/render/` and `templates/` — the reel maker: one plan file in, one finished, checked MP4 out (`templates/README.md`)
- `engine/`, `.github/workflows/` — the Engine (code): make, post, news watch, stats, brief, clean-up, health, dashboard, sync (AGENT.md 4.3)
- `.claude/skills/` — the saver skills the Brain uses
- `tools/` — the voice tool, the trailer helper, the Drive sign-in helper
- `archive/v1/` — the earlier design, kept for reference

## How it works, on one page
```
 Control Room (Harish)          Brain (Claude, scheduled)               Engine (GitHub Actions, engine/)
 Pause, day plan, rules  ──►    reads its run card + data/brief.md  ──►  checks plans, makes the MP4s,
 Drive control/                 writes small text plans (plans/)         posts, measures, writes the brief
```
- **One day:** 05:37 Plan run → morning Make → posts at 08:30, 11:00, 12:30, 15:30, 18:00 → 16:37 light Refresh run (bank,
  feedback, digest) → nightly stats. Sunday: Weekly run; the 1st: Monthly run.
- **What a run reads:** its card in `runs/`, the brief, and only the sections they name. The brief and the cards carry only
  the series that post today; a paused series' rules wait in `niches/tamil-cinema/other-series.md`.
- **What is on, and where to switch it** (11 Dec):

| Thing | Now | Switch |
| --- | --- | --- |
| A series (Breakdowns only since 10 Dec) | others paused | Control Room → Pause (Drive `control/overrides.yaml`), or `status` in its `series.yaml` |
| The Refresh run, the news watch and the Breaking run | Refresh light; news and Breaking paused | `paused_jobs` in `config/agent.yaml` and the same lines in `runs/renew/tasks.json` "paused" (a test keeps them in step) |
| The missed-run check | 5 times a day | `runs/renew/tasks.json` (hourly again when Breaking news is back) |
| Everything | on | the master switch: Drive `control/switch.json` (run, hold posts, sleep) |

- **Changing it:** `CLAUDE.md` (the rules for a build session) → the section of `AGENT.md` you need → the code → a test →
  one line in `BUILD_LOG.md`. Check: `bash tools/check_code.sh`.
