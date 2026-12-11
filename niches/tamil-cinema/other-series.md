# Notes for the paused series (updates, reviews, releases, Watch This Next, the older looks)

Since 9 Dec only film-breakdown posts (AGENT.md 5.16). These rules were in runs/plan.md, runs/refresh.md and skill
`plan-reel`; they moved here on 11 Dec so the daily runs read only what is live. The words are the same, except that the song
rules that ended on 8 Dec are left out and the covers rule now names only these series.
**Read the section for a series only when the brief gives it a slot.** A series comes back with the Pause button in
the Control Room; then its rules are here, ready.

## Plan run (from runs/plan.md)
- **Post order (Harish, 20 Nov):** give each reel its slot by urgency, not by series order. The most time-critical news goes
  first: a film out today ("out now") takes the first morning slot (08:30; if missed, the next one), then other same-day
  news. Evergreen reels (breakdowns, recommendations) take the evening slots, when people have time to watch longer
  reels. Reviews go at 17:00 or later, once critics have spoken. A planned reel may move to another series' slot when
  urgency says so; write why in its plan ("slot_reason"). Check the brief's Insights for which hours work best.
- The brief's "Releases and reviews" lines: leave 17:00 for a Quick Review on release day; plan any TRUSTED REVIEW that is
  due (all 3 trusted reviewers in: Baradwaj Rangan, Prashanth Rangaswamy, Sudhir Srinivasan); skip a review the brief says is too late; make a "releases tomorrow" reel; check the next 14 days' dates (2 sources) and fix
  `niches/<niche>/knowledge/releases.yaml`. A release on its own day is never breaking news.
- Movie updates for slots from 17:00 are drafts: the Refresh run rewrites them with the day's fresh news.
- Recommendations: AGENT.md 5.12. Trailer breakdowns: 5.13.
- **Every update is a viral scene (Harish, 2 Dec), reserves too.** A crazy hook with an emoji burst, ONE playful scene that
  fits the story (match, fight, tug, race, rocket, speedo, levelup), different from today's other updates and the last 3,
  our voice on every screen (free Microsoft voice) and our own music, the actor's face only from a free photo (no trailer face, no poster), the title with the film's name in our type
  and our own finding (lead.finding) as the hero (reference plans/reference/update-own.json, Harish 4 Dec), exact numbers with a source line, and no ask anywhere (Harish, 3 Dec: stay green). The build is in
  "Skill plan-reel, for these series" below; the plan check refuses anything less.
- **Updates are what people already like (Harish, 29 Nov).** Pick movie updates (and off-screen industry news, which goes
  in the same slots) from the top of the brief's "News now": hot and important first. A story with no heat and no FIRST
  SOURCE only when nothing hotter fits. Lean on the kinds in "What people like". Facts still need 2 sources (or the official upload).
- **Fill the day, update slots (Harish, 24 Nov).** For an update slot with no new story in 2 sources, use in this order
  (1) a lower-ranked story from the news watch, (2) an update built from the brief's "Releases and reviews" calendar
  (this week's releases, a moved date; the calendar is already checked), (3) another live series' evergreen reel (a
  breakdown or Watch This Next, written today) with "slot_reason".

## Refresh run (from runs/refresh.md)
- Researcher: breaking check, then a fresh news scan since the morning (the brief's news watch, then web search).
- Script Writer: the brief's "Releases and reviews" lines come first: REVIEWS DUE (a Quick Review on release day from the
  earliest credible reviews, it must post today; a Trusted Review once all 3 trusted reviewers are in; AGENT.md 10.5) and a "releases tomorrow" reel. Researcher: check the
  next 14 days' dates and any "News that may move a date" (2 sources); fix `niches/<niche>/knowledge/releases.yaml`.
- Script Writer: when the brief says "Fresh evening updates", rewrite tonight's movie-updates plans with today's news
  (crazy hook and burst, its own playful scene, the actor's face only from a free photo, never a poster, our voice on every screen (free Microsoft voice), our own finding (lead.finding) as the hero, no asks; the variety rule, 2 sources each); keep a morning plan only if it is still the strongest story.
  Strongest = highest in the brief's "News now" (importance + heat: what people are already liking, Harish 29 Nov); industry news competes for the same slots.

## Skill plan-reel, for these series (from .claude/skills/plan-reel/SKILL.md)
- Watch This Next, from 15 Nov: the title screen has a "kicker" (2-4 words tying the list to today, from the brief's
  Today lines) and 2 lines that fit the day; each film has "plot" (one sentence, 16 words or fewer, no spoilers) and
  "plot_beats" (2-3 beats, 6 words or fewer each); title 3.2 s, film 7.4 s (card, then plot), recap 5 s at most.
- Watch This Next: every film screen has rating (Letterboxd), proof (one award, festival or famous fact), watch
  (where to watch in India, checked on JustWatch today) and a reason of 6 words or fewer. Add each film to
  niches/tamil-cinema/knowledge/recommended_log.csv.
- Movie updates, reserves too (Harish, 2 Dec; the plan check refuses less): a viral scene each, like the tennis match.
  Copy plans/reference/update-poster-clean.json (Harish, 6 Dec: the clean look, the film's poster, our voice, our finding).
  title ("image": the poster asset {"fetch": {"wiki_poster": "<the film's English Wikipedia page>"}, "credit": "Poster: <studio>",
  "fallback": "<the actor's free photo asset>"}) → ONE playful scene → at most one `number` → end, about 22-32 s. The Engine
  draws the clean look from 7 Dec (no "burst" needed, no crop on a poster). Every screen speaks: Tamil
  "voice" + Tanglish "voice_tg" (same word count), our take in 6-12 words, never reading the screen; "voice": {"on": true,
  "provider": "microsoft", "voice": "ta-IN-ValluvarNeural"} (Harish's own voice speaks it; add "tone": "deeper" for an important topic, "higher" for a light one, or leave it out). lead.finding: our own number that no source states. The
  title: "film_name" typed by us, 2 short lines in capitals with a hype word and one emoji, "burst",
  and "number" {value, unit, money, decimals}: our own number is the hero. A versus angle: title.vs (left and right names, no images).
  Scene (templates/README.md, bulletin) by the story: head to head → match, fight or tug (1-3 rounds, names ≤10,
  labels ≤16); 3-4 rivals → race; a climb over time → rocket; one big number vs a record → speedo; a milestone →
  levelup. Never the scene of another update today or of the last 3 (the brief lists them). Views and likes: money: false.
  Numbers exact (6.8 stays 6.8: "decimals"), each with its unit; "source_line": "SOURCE: <WHO> · <DATE>".
  End: a question that asks nothing back, "note" a fact ("IN CINEMAS TOMORROW · 4 DEC"), no "cta".
  The title picture: the film's poster from its Wikipedia page (updates only, Harish 6 Dec), else the actor's face from a free
  photo (below). Never a trailer frame or still of a lead, never maxresdefault/hqdefault. Other series: never a poster.
- Every reel speaks (Harish, 4 Dec, AGENT.md 5.10 #15): updates, reviews, breaking news, recommendations. "voice": {"on":
  true, "provider": "microsoft", "voice": "ta-IN-ValluvarNeural"}; every screen, the end too, has Tamil "voice" + Tanglish
  "voice_tg" (same word count), our take in 6-12 words. Updates: lead.finding = our own number no source states.
  Breaking: no spoilers, 2 trusted sources in lead.sources.
- Faces, not posters (Harish, 4 Dec, AGENT.md 5.10 #15), updates and reviews: the actor's face is one asset
  {"src": "engine/.cache/stills/commons/<actor>.jpg", "fetch": {"commons": "person:<the actor's English Wikipedia page>"},
  "credit": "Photo: Wikimedia Commons", "fallback": "none" on an update, a scene frame of the plan on a review}; the credit is also the last caption
  line (the Engine writes in the real author and licence). Every other picture is a trailer frame (maxres1-3) or clip with
  no lead actor in it: download it, look, then mark it "shows": "scene". A poster only as an update's title picture (6 Dec).
- Reviews (from 23 Nov): Quick Review (movie-review, release day) or Trusted Review (trusted-review, only reviewers from
  niches/tamil-cinema/knowledge/critics.yaml, at least 3). Copy plans/reference/review-quick.json or review-trusted.json.
  List every review in "rating" (stars as the critic gave them, else a verbal word), run the plan check: it prints the
  score and the answer (GO / WAIT / SKIP) to put in "rating" and on the stars screen. Never guess a score.
- Music, FROM 8 DEC (Harish, 7 Dec: "no more Instagram songs, the singing is a huge impediment"): every reel of these series plays
  ONE approved Tamil instrumental cover IN THE FILE, from the brief's Covers list: the reel's own film or star first, else its
  mood, not one another reel has today. "music": {"sections": [{"screen": 0, "track": "<cover key>", "from": <hook_at>}]},
  "ig_audio": {"none": "cover"}. Never an Instagram song, never singing. None listed yet: a free track; the Engine swaps in a
  cover at Make when one fits.
  (Breakdowns play only our own scores, 9 Dec: skill plan-reel. The older song rules, Instagram songs (2 Dec) and beds
  under the voice (6 Dec), ended on 8 Dec with music.ig_audio.off_from; AGENT.md 5.4 keeps their history.)
- Older looks (Diorama for Guess the Movie, Cinematic for Artwork + Quote): fill templates/<template>/plan_form.json
  and validate the same way (python -m engine.plancheck).
