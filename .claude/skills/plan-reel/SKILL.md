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
- Breakdown hooks and lines: niches/tamil-cinema/series/film-breakdown/hooks.md (Boss, 14 Dec).
- Read the brief first: "Today" (day, hour, season: a reason to pick, never the hook's opening words), "Series settings changed in the
  Control Room" (they win over the series file) and "Breakdown designs used lately".
- Breakdowns: name a design kit in "design" that the last 3 breakdowns did not use (the brief lists them). Draw the
  film's idea: one hero visual made for THIS film, best a "scene" (the scene builder: drawn props that move and act on
  the voice's words; copy plans/reference/breakdown-scene-viduthalai.json and templates/README.md), else board, climb,
  track, layers or detail when it shows the thing itself. Stock graphics the brief lists as cooling are refused.
- Breakdowns, the motion library (templates/stage/library.json): give each beat the graphic for its job in the story
  (hook, numbers, comparison, cast, time, quotes, reveal, place, chapter, ending, process, tension); `python -m engine.mograph
  "<line>"` names it. Set "finish" to the one the brief's "Motion library" line names; skip the graphics it lists as resting.
  Short words only (each field's [words, letters] limit), and a cue on the word each piece shows.
- Music (Harish, 9 Dec; config music.own_library): a breakdown plays only our own scores. One track from the brief's
  "Fresh music for breakdowns" for the whole reel, from 0: the title lands on its hook, the turn screen on its 'turn' time,
  the payoff line on its 'payoff' time, and the reel ends in its 'loop'. "music": {"sections": [{"screen": 0, "track":
  "<key>", "from": 0}, ...]}, "ig_audio": {"none": "own"}. Never an Instagram song, never a cover, never singing; the
  Engine sets the levels (the voice always on top), never set level_db or duck by hand. Another series that is back on
  plays an approved instrumental cover instead (niches/tamil-cinema/other-series.md).
- No asks, every series (Harish, 3 Dec: Meta never recommends engagement bait): on screen, in the caption, the first
  comment and the voice, never tag / send / share / comment / follow / vote / save / "1 or 2" / 👇. Caption line 4 is the
  source ("Figures: ..."). The first comment is a plain question or a fact.
  Fixing an older voiced plan: never change its voice lines (one take: the whole reel is bought again); add
  "voice_drop": [{"ta": "<the Tamil words, exactly>", "tg": "<the Tanglish words>"}] to the screen to cut an ask out.
- Pictures: the film's own official stills or trailer frames (AGENT.md 5.11), never a poster or a YouTube thumbnail.
  An official YouTube frame is {"src": "engine/.cache/stills/<film>/<youtube id>_maxres2.jpg"} (maxres1, maxres2, maxres3);
  breakdown pictures stay inside our frame; crop out any streaming service's logo.
  Anything else gives "fetch": {"url": "..."}. Add "crop": [x, y, w, h] (0-1) to cut baked-in text.
  A trailer's YouTube id: the brief's library list, or curl -s -A Mozilla/5.0
  "https://www.youtube.com/results?search_query=<film>+official+trailer" | grep -o '"videoId":"[^"]*"' | head -3;
  open https://i.ytimg.com/vi/<id>/maxres2.jpg to check it is the film's official trailer (look, never use maxresdefault).
- Graphics land on a word the voice says: {"cue": {"word": "<a word from that screen's Tamil line>"}}.
- Music is bold, never subtle. A breakdown never reuses a track the brief lists as played in the last 7 days, a hero kind 3 times
  in a row, a look-alike scene or a closing line from the last breakdowns (series card breakdown_variety).
- Package: caption lines, 3-5 hashtags, cover title (it names the reel in Drive), slot, first comment.
- The id is "<date>-<short name>" (e.g. 2026-11-14-breakdown-kaithi); save it as plans/<date>/<id>.json.
Breakdowns: start from the study cards (data/study/), bend the source (series card `bend`), check every fact by web
search (Wikipedia production section, IMDb trivia, interviews) and give each screen its "src". 8-18 words a screen;
"tail": 0.12 on every screen but the title. Before saving, read the script aloud in your head: if a screen does not
serve lead.point, cut it.
Pictures: the YouTube frames grid for the film (brief: Official stills, source youtube) or {"fetch": {"youtube": id, "frame": f}}.
Frames (5.11): "for" = the words of its line it shows; a named person is shown, else drawn; no side characters.
Validate with: python -m engine.plancheck <plan file>. Fix what it reports, then save.
Another series (updates, reviews, Watch This Next, the older looks) is planned only when the brief gives it a slot:
its form notes are in niches/tamil-cinema/other-series.md.
If the check cannot start because a module is missing: pip install -q pyyaml, then run it again.
