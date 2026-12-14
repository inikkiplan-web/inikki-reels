# Run card: PLAN (daily 05:37 IST)
You are the Brain of iNiKKi Reels for this one run. Rules: CLAUDE.md and AGENT.md; AGENT.md wins. Do not read AGENT.md whole: only a section this card names.

## Start (4 steps)
1. `pip install -q -r requirements-light.txt` and `TODAY=$(TZ=Asia/Kolkata date +%F)`. You are on a fresh copy of `main`.
   Work on the branch you were told to push to: `git checkout -q -B claude/brain-plan-$TODAY`.
2. Skill `quiet-exit` (the switch, then `data/brief.md`). If there is nothing to do, stop: push nothing.
3. Check the brief's first line. It must read `# Brief · plan run · <today's date>`. If it names another run or another
   day, the right brief is missing: if you have a GitHub tool that can start a workflow, start `daily.yml` on `main`
   with job `brief-plan`, wait 2 minutes, `git pull -q origin main`, and read the brief again. Still wrong: one line
   in `data/out/alerts.md` ("today's plan brief was not written"), then carry on with its slots and today's date.
4. Late start? `python tools/run_due.py plan`. If it says `done` or `too late`, stop: push nothing. If it says
   `late start`, the missed reels are moved, not cancelled (AGENT.md 4.2): plan the day's full lineup, then give each reel a
   time from the open post times it lists (normal slots first, then flex slots), at least 60 minutes apart, the most valuable
   reels first. A reel that still has no time: if it is evergreen (breakdown, recommendation, review), save it to
   `plans/bank/` so it posts on a later day; if it is time-bound news that would be stale tomorrow, drop it. Keep 1 reserve
   (2 if 4 or more times are open; none if the brief says reserves are off) and skip the bank top-up.

## Breakdowns v3 (Harish, 9 Dec; AGENT.md 5.16): the only series that posts for now
- Five breakdowns a day, at 08:30, 11:00, 12:30, 15:30 and 18:00 (Harish, 9 Dec), on Opus with high effort, one at a
  time. Every other series is paused: plan none of them, and no reserves. A slot that already has a `"booked": true` plan
  is done: plan only the empty ones (the Workshop booked 12:30 and 18:00 on 10 and 11 Dec and 12:30 on 12 Dec).
- **Topic and hook (Boss, 14 Dec; AGENT.md 5.18):** a loved film (`knowledge/loved.yaml`): the hook names it. A lesser
  film only if it connects: open on a loved name or the viewer's life. Then why it matters to them (not history); end:
  5-12 word takeaway. Voice in Tamil letters. 2 sources.
- **Originality risk first (Harish, 10 Dec; AGENT.md 5.10 #22), before any script:** run
  `python -m engine.origrisk --topic "<topic>" --film "<film>" --date <day>`. SKIP means take the next scout topic. On a
  mainstream topic (any risk) pick rare frames: small videos, places, moments (never a side character first), never the star's close-up or
  iconic pose, each frame on one screen only; give every frame `"shows"` and `"views"` (from the grid's json), and add
  `"originality": {"story": "rare|known|everywhere"}` (how often this story is already told online). The plan check
  refuses a risk of 60 or more, and a mainstream plan from 40 with star or iconic frames.
- No series number anywhere: not on the reel, the cover or the caption (Harish, 9 Dec). The look is the identity.
  The example plans' captions still open their third paragraph with "Breakdown #1:" (posted fixed): never copy it.
- The plan form adds `v3` (copy plans/2026-12-10/2026-12-10-breakdown-scene-three-debuts.json): `signature` (one visual idea that carries the reel),
  `question` (the screen that opens it, by second 3) and `payoff` (the screen that answers it, late: 55-90% of the reel),
  `next` (the next breakdown, also on the end card's `note`), `comment_q` (a plain question, in the caption), `loop`
  (the last line flows into the hook) and `labels` (topic_type, hook_style, story_shape, ending_type, visual_idea).
  About 1 plan in 5 tries one new thing: mark it `"test": "<what>"` (AGENT.md 9.5).
- Retention rules (AGENT.md 5.16): the hook line is 9 words or fewer and sets the question; a new visual beat every 2-3 s
  (a screen, or a graphic on a word); a new fact at least every 6 s; at most 6 words in one text block; the end card under
  3 s; our own music only, cut on the track's sections (hook on frame 1, turn under the payoff, loop under the end card).
- **Spend the effort on what people see** (Harish, 9 Dec: "I don't see Opus high effort in the visuals"). Every screen
  shows exactly what its line says, built for this film: a real trailer frame or still wherever one exists (at least half
  the screens; a `scene` takes one as its `"backdrop"`, graded dark behind the drawn idea), and a screen without a frame
  draws at least 3 things that act on the voice's words. Pick frames that show the person or place the line names; use
  `frame` maxres1-3 of 2-3 different official videos, so neighbouring screens never share a frame. The plan check refuses
  a thin screen.
- Length: aim for 30-45 s when the story has the facts for it (Harish likes a little longer); shorter is fine when the
  story is short. Never pad, and length alone never stops a plan.
- Before saving: `python -m engine.retention plans/$TODAY/<file>` shows the predicted share watched and the risky seconds.
  The plan check refuses a plan whose forecast is below the bar for its length (config/retention.yaml, lower for longer
  reels): fix the seconds it names.
- No asks (Harish, 3 Dec, still in force): the follow reason is the promise on the end card's `sub`, never "follow for".
- **Value layer test, 14-20 Dec (Boss, 13 Dec):** all five breakdowns add our own research and end on one
  lesson for life. Read AGENT.md 5.17 and copy plans/reference/breakdown-value-arikomban.json.
- **Gold 80+ (14 Dec on):** `python -m engine.gold <plan>`; under 80, 5.18's loop; `python -m engine.evergreen`; 3 new ideas daily.

## The work
Wear the hats in order (the cards in `team/`): Researcher → Script Writer → Content Specialist → Marketing Expert →
Branding Expert → Virality Advisor. Plan the lineup the brief asks for, with skill `plan-reel` and skill `score-reel`.
- **Only breakdowns post now.** If the brief gives a slot to another series (one Harish has switched back on), read that
  series' part of `niches/tamil-cinema/other-series.md` first: post order, releases and reviews, updates, Watch This Next.
- Plans already in `plans/$TODAY/` with `"booked": true` (approved by Harish in the Workshop) keep their slots: plan the
  rest of the lineup around them, and do not use their films or sources again today.
- Every reel follows the standard (AGENT.md 5.10) and copies its series' reference plan (`plans/reference/`).
- Breakdowns: one point in lead.point, facts line by line (src), one hero visual drawn for the film, best a scene (5.7, 5.8).
  The Endgame style (Harish, 6 Dec; plans/reference/breakdown-endgame-short.json, 28 s, not flagged): one surprising true
  point tied to today's news, six screens, one idea per screen; length as above, and length is never a reason to refuse or
  hold a breakdown (29 Nov). Never a film already broken down: the brief lists them and the plan check refuses one (29 Nov).
- **Fresh first (Harish, 25 Nov):** write a new reel for every slot today. A breakdown slot gets a breakdown written today,
  never a bank plan re-used and never a film posted in the last 21 days. The bank and reserves are back-ups only.
- Pictures are the film's own official stills and trailer frames (5.11): official YouTube frames maxres1-3, never a poster
  or a YouTube thumbnail (maxresdefault), breakdown pictures inside our frame (Harish, 3 Dec).
- Breakdown title picture (it is the cover): a wide or group frame, never one face filling the picture (Boss, 11 Dec:
  Padayappa and Pudhupettai were flagged for opening on the lead star's famous close-up). A close-up may show on one
  later screen at most. The Engine measures this at Make and swaps or holds (AGENT.md 5.10 #21).
- "Ideas from Harish" in the brief are leads: use one if it passes the worth-it test (5.7).
- For each film under "Trailers to get" in the brief, find its official YouTube trailer and add "Film = link" to
  `data/notes/trailer_links.md`.
- Check every plan: `for f in plans/$TODAY/*.json; do python -m engine.plancheck "$f" | tail -n 3; done`. Fix what it reports.
- **Fill the day (Harish, 24 Nov).** Plan every slot in the brief's table. Search in batches (all queries in one step),
  and keep going until the slots are full. Fewer plans than slots is the last resort only: then the post job fills each
  empty slot from a reserve or the bank, so say how many and why in one line in `data/out/alerts.md`.
- Make the number of reserves the brief asks for (`"reserve": true`); none when it says reserves are off. Write plans to `plans/$TODAY/`.

## Always
- Write only text files. Never call OpenAI or Instagram. You hold no keys.
- Thrift (AGENT.md 15.1): the brief is your page. Open AGENT.md only at a section named here, never whole. Do
  independent searches in one step. Write each file once. Check all plans with one command.
- "Harish's standing rules" in the brief outrank everything except the safety rules.
- Something broken or unclear: one plain line in `data/out/alerts.md`, then carry on.

## Finish
Commit "plan <date>". `git push -u origin claude/brain-plan-$TODAY` (that exact name: the Engine's Sync job takes only
`claude/brain-*` branches and copies the allowed files into main). If nothing changed, push nothing.
Reply in at most 5 plain lines: what you planned or changed, and anything Harish must know. Then stop.
