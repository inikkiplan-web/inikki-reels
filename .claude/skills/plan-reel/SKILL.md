---
name: plan-reel
description: Fill the plan form for a reel's look once, validate it, save it.
---
# plan-reel
Approved looks (Stage, Bulletin, Poster Wall, Verdict, Flash): the plan form is templates/README.md. Copy the
series' reference plan (plans/reference/, named under "reference" in its series.yaml) and change only the content.
Work in this order (value first, AGENT.md 5.7): lead (topic, insight, sources) → worth_it answers → script (Tamil
voice lines in short sentences; each also written word for word in Tanglish as voice_tg) → screens and motion
graphics from niches/tamil-cinema/motion_library.md → pictures last → music → package.
- Breakdowns (from 23 Nov, Harish): write "lead.point" FIRST: one sentence of 25 words or fewer, what the viewer knows
  after watching. No fixed structure: the hook (title screen), the point told in the order that lands best for this
  film (2-6 screens), the end. Every screen except the end has "src" (the number of its link in lead.sources, or
  "analysis"); at least 2 sources, checked by web search. No formula phrases ("3 secrets", "secret 1"): the series
  card's avoid_phrases. A named technique only when it makes the point clearer (then name, definition of 6 words or
  fewer, recap on the end card).
- Read the brief first: "Today" (day, hour, season: use it in hooks and titles), "Series settings changed in the
  Control Room" (they win over the series file) and "Breakdown designs used lately".
- Breakdowns: name a design kit in "design" that the last 3 breakdowns did not use (the brief lists them). Draw the
  film's idea: one hero visual made for THIS film, best a "scene" (the scene builder: drawn props that move and act on
  the voice's words; copy plans/reference/breakdown-scene-viduthalai.json and templates/README.md), else board, climb,
  track, layers or detail when it shows the thing itself. Stock graphics the brief lists as cooling are refused.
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
- FROM 8 DEC (Harish, 7 Dec: "no more Instagram songs, the singing is a huge impediment"): every reel, every series, plays
  ONE approved Tamil instrumental cover IN THE FILE, from the brief's Covers list: the reel's own film or star first, else its
  mood, not one another reel has today. "music": {"sections": [{"screen": 0, "track": "<cover key>", "from": <hook_at>}]},
  "ig_audio": {"none": "cover"}. Never an Instagram song, never singing. None listed yet: a free track; the Engine swaps in a
  cover at Make when one fits. The two song rules below apply only to reels dated 7 Dec or earlier.
- The song under the voice (Harish, 6 Dec: "contextually relevant, each carefully picked"): a reel that speaks gets an
  instrumental bed, never singing. Pick it from the brief's bed list: the reel's own film or star first, else a cover whose
  mood fits (romance, nostalgia), else a catchy beat; "ig_audio": {"bed": "<id>", "why": "<one line>"}; not the same bed
  twice a day. Levels are set by the Engine (the voice always on top); never set level_db or duck by hand.
- No asks, every series (Harish, 3 Dec: Meta never recommends engagement bait): on screen, in the caption, the first
  comment and the voice, never tag / send / share / comment / follow / vote / save / "1 or 2" / 👇. Caption line 4 is the
  source ("Figures: ..."). The first comment is a plain question or a fact.
  Fixing an older voiced plan: never change its voice lines (one take: the whole reel is bought again); add
  "voice_drop": [{"ta": "<the Tamil words, exactly>", "tg": "<the Tanglish words>"}] to the screen to cut an ask out.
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
- Pictures: the film's own official stills or trailer frames (AGENT.md 5.11), never a poster or a YouTube thumbnail.
  An official YouTube frame is {"src": "engine/.cache/stills/<film>/<youtube id>_maxres2.jpg"} (maxres1, maxres2, maxres3);
  breakdown pictures stay inside our frame; crop out any streaming service's logo.
  anything else gives "fetch": {"url": "..."}. Add "crop": [x, y, w, h] (0-1) to cut baked-in text.
  A trailer's YouTube id: the brief's library list, or curl -s -A Mozilla/5.0
  "https://www.youtube.com/results?search_query=<film>+official+trailer" | grep -o '"videoId":"[^"]*"' | head -3;
  open https://i.ytimg.com/vi/<id>/maxres2.jpg to check it is the film's official trailer (look, never use maxresdefault).
- Graphics land on a word the voice says: {"cue": {"word": "<a word from that screen's Tamil line>"}}.
- Song, every series (Harish, 2 Dec: never a spoof, only hits that fit): only an approved song from the brief, by id,
  with the reel's mood: "ig_audio": {"id", "song", "mood"}, the mood one the song fits; not twice a day; none fits:
  {"none": "why"} (our own music plays). On a music-only reel the song must be at least as long as the reel (its
  seconds are in the brief; Naa Ready 13 s and Rowdy Baby 11 s only on reels that short). Never a song by its title alone. Never a film song in the file. Among approved
  songs that fit, take one that did not play today or yesterday (Harish, 2 Dec: keep the songs diverse).
- Music in the file (what the cuts follow): 1-3 parts that follow the story; the first starts on screen 0.
  Bold, never subtle. Pick a library track (brief: "Fresh music for breakdowns",
  data/music/library.json: "track" = its key, "from" = its hook_at) or engine/music_index.json. A breakdown never reuses a
  track the brief lists as played in the last 7 days, a hero kind 3 times in a row, a look-alike scene or a closing line
  from the last breakdowns (series card breakdown_variety).
- Package: caption lines, 3-5 hashtags, cover title (it names the reel in Drive), slot, first comment.
- The id is "<date>-<short name>" (e.g. 2026-11-14-breakdown-kaithi); save it as plans/<date>/<id>.json.
Breakdowns: start from the study cards (data/study/), bend the source (series card `bend`), check every fact by web
search (Wikipedia production section, IMDb trivia, interviews) and give each screen its "src". 8-18 words a screen;
"tail": 0.12 on every screen but the title. Before saving, read the script aloud in your head: if a screen does not
serve lead.point, cut it.
Pictures: the YouTube frames grid for the film (brief: Official stills, source youtube) or {"fetch": {"youtube": id, "frame": f}}.
Validate with: python -m engine.plancheck <plan file>. Fix what it reports, then save.
Older looks (Diorama for Guess the Movie, Cinematic for Artwork + Quote): fill templates/<template>/plan_form.json
and validate the same way.
If the check cannot start because a module is missing: pip install -q pyyaml, then run it again.
