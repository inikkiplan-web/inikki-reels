"""Instrumental covers only, from 8 Dec (Harish, 7 Dec: "no more Instagram songs, the singing is a huge impediment").
Run: python -m tests.test_covers   (no keys, no Drive, no Instagram)"""
import sys

from engine import ig_audio, own_music, laptop, sync
from engine.settings import ENGINE
import datetime as _dt
from engine import status as _status
_status.now = lambda: _dt.datetime(2026, 12, 7, 12, 0, tzinfo=_status.IST)   # songs were still on that day (posting day counts since 10 Dec)

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


M = ENGINE.setdefault("music", {})
keep_cfg = (dict(M.get("covers") or {}), dict(M.get("ig_audio") or {}))
M["covers"] = {"enabled": True, "from": "2026-12-08", "one_per_day": True, "max_fetch": 10}
M.setdefault("ig_audio", {}).update({"enabled": True, "off_from": "2026-12-08"})
LIST = [{"key": "cover_hukum", "song": "Hukum", "film": "Jailer", "star": "Rajinikanth", "moods": ["mass", "hype"], "status": "approved",
         "link": "https://www.youtube.com/watch?v=aaaaaaaaaaa"},
        {"key": "cover_megham", "song": "Megham Karukatha", "film": "Thiruchitrambalam", "star": "Dhanush", "moods": ["soft", "romance"],
         "status": "approved", "link": "https://www.youtube.com/watch?v=bbbbbbbbbbb"},
        {"key": "cover_naa_ready", "song": "Naa Ready", "film": "Leo", "star": "Vijay", "moods": ["mass", "hype"], "status": "approved",
         "link": "https://www.youtube.com/watch?v=ccccccccccc"},
        {"key": "cover_wait", "song": "Kanimaa", "film": "Retro", "moods": ["dance"], "status": "to_hear", "link": "https://youtu.be/ddddddddddd"},
        {"key": "cover_no", "song": "Kaavaalaa", "film": "Jailer", "moods": ["dance"], "status": "blocked", "link": "https://youtu.be/eeeeeeeeeee"}]
DRIVE = [{"key": k, "file": f"cover - {k} - x [id].m4a", "hook_at": h, "seconds": 200}
         for k, h in (("cover_hukum", 12.5), ("cover_megham", 4.0), ("cover_naa_ready", 8.0), ("cover_no", 3.0))]
keep = (own_music.cover_list, own_music._tracks)
own_music.cover_list = lambda: LIST
own_music._tracks = lambda name: DRIVE if name == "covers.json" else []

check(not ig_audio.enabled({"reel_id": "2026-12-08-update-x"}) and ig_audio.enabled({"reel_id": "2026-12-07-update-x"}),
      "Instagram songs: off for reels dated 8 Dec on, still on for 7 Dec reels")
check(ig_audio.choice({"reel_id": "2026-12-08-update-x", "series": "movie-updates", "ig_audio": {"id": "1", "song": "Monica"}}) is None,
      "an 8 Dec reel naming an Instagram song gets none at Post")
check(own_music.cover_keys() == {"cover_hukum", "cover_megham", "cover_naa_ready"}, "only approved covers in Drive may play (never to_hear or blocked)")
own_music.ENGINE["music"]["licensed_only"] = True
check(own_music.allowed("cover_hukum") and not own_music.allowed("cover_no"), "an approved cover may go in the file; a blocked one never")

rajini = {"reel_id": "2026-12-08-update-a", "series": "movie-updates", "lead": {"film": "Jailer 2", "star": "Rajinikanth"},
          "music": {"sections": [{"screen": 0, "track": "lib_free_pulse", "from": 3}]}, "ig_audio": {"id": "1248636753214119", "mood": "fun"}}
soft = {"reel_id": "2026-12-08-update-b", "series": "movie-updates", "lead": {"film": "Some Love Story"}, "mood": "romance",
        "music": {"sections": [{"screen": 0, "track": "lib_free_warm"}]}}
again = {"reel_id": "2026-12-08-update-c", "series": "movie-updates", "lead": {"film": "Coolie", "star": "Rajinikanth"}}
day = [rajini, soft, again]
out = own_music.use_cover(rajini, day)
sec = rajini["music"]["sections"]
check(out and sec == [{"screen": 0, "track": "cover_hukum", "from": 12.5, "why": "instrumental cover: the reel's own film"}],
      "a Jailer reel gets the Jailer cover, from its strongest part, as the only music")
check(rajini["ig_audio"].get("none"), "and no Instagram song")
own_music.use_cover(soft, day)
check(soft["music"]["sections"][0]["track"] == "cover_megham", "a romance reel gets the soft romance cover (mood)")
own_music.use_cover(again, day)
check(again["music"]["sections"][0]["track"] != "cover_hukum", "a second Rajini reel the same day does not repeat the cover")
twice = {"reel_id": "2026-12-08-update-a", "series": "movie-updates", "lead": {"film": "Jailer 2", "star": "Rajinikanth"},
         "music": {"sections": [{"screen": 0, "track": "lib_free_pulse", "from": 3}]}}
own_music.use_cover(twice, day)
check(twice["music"]["sections"] == sec, "the same plan always gets the same cover (CLAUDE.md rule 2)")
named = {"reel_id": "2026-12-08-update-d", "music": {"sections": [{"screen": 0, "track": "cover_naa_ready", "from": 8.0}]}}
check(own_music.cover_pick(named, [named])[0] == "cover_naa_ready", "a plan's own cover pick is kept")
old = {"reel_id": "2026-12-07-update-a", "music": {"sections": [{"screen": 0, "track": "lib_free_pulse"}]}}
check(own_music.use_cover(old, [old]) == [] and old["music"]["sections"][0]["track"] == "lib_free_pulse", "a 7 Dec reel keeps its music")
own_music._tracks = lambda name: []
fresh = {"reel_id": "2026-12-08-update-e", "music": {"sections": [{"screen": 0, "track": "lib_free_pulse"}]}}
check(own_music.use_cover(fresh, [fresh]) == [] and fresh["music"]["sections"][0]["track"] == "lib_free_pulse",
      "no approved cover in Drive yet: the free track plays (fail soft)")

own_music._tracks = lambda name: [t for t in DRIVE if t["key"] == "cover_hukum"] if name == "covers.json" else []
from engine.settings import AGENT as _AGENT
_AGENT.setdefault("paused_jobs", {})["covers_fetch"] = True
check(laptop.covers_wanted() == [], "cover downloads paused (Breakdowns v3, 9 Dec): the fetch list is empty")
_AGENT["paused_jobs"]["covers_fetch"] = False
want = laptop.covers_wanted()
check([w["key"] for w in want] == ["cover_megham", "cover_naa_ready"] and all(w["kind"] == "cover" for w in want),
      "the fetch list: approved covers with a YouTube link not in Drive yet (never to_hear or blocked)")
check(laptop.where("cover - cover_megham - Megham Karukatha instrumental cover [x].m4a") == "music/covers", "a fetched cover is sorted into music/covers")
from engine.music_index import COVER
check(COVER.match("cover - cover_megham - Megham Karukatha instrumental cover (Thiruchitrambalam) [abc].m4a").group(1) == "cover_megham",
      "the music job reads the cover's key from its file name")

y = lambda cs: "covers:\n" + "".join(f"  - {{key: {k}, status: {s}}}\n" for k, s in cs)
P = "niches/tamil-cinema/knowledge/covers.yaml"
check(sync.verdict(P, y([("cover_a", "approved"), ("cover_b", "to_hear")]), y([("cover_a", "approved")])) is None,
      "the Brain may suggest a cover (to_hear)")
check(sync.verdict(P, y([("cover_a", "approved"), ("cover_b", "approved")]), y([("cover_a", "approved")])) is not None,
      "the Brain may not add an approved cover")
check(sync.verdict(P, y([("cover_b", "approved")]), y([("cover_b", "to_hear")])) is not None, "the Brain may not approve a cover")
check(sync.verdict(P, y([]), y([("cover_a", "approved")])) is not None, "the Brain may not remove a cover")

own_music._tracks = lambda name: DRIVE if name == "covers.json" else []
import engine.drive as D
keep_mi = D.music_index
D.music_index = lambda: {"vintage_arjun": {"file": "x.mp3"}, **{t["key"]: {} for t in DRIVE}}
M["covers"]["series_tune"] = {"movie-updates": "vintage_arjun"}
upd = {"reel_id": "2026-12-08-update-z", "series": "movie-updates", "lead": {"film": "Jailer 2"}, "music": {"sections": [{"screen": 0, "track": "lib_x"}]}}
bd = {"reel_id": "2026-12-08-breakdown-y", "series": "breakdowns", "lead": {"film": "Jailer"}}
own_music.use_cover(upd, [upd, bd])
check(upd["music"]["sections"][0]["track"] == "vintage_arjun", "updates play their one regular tune (series_tune)")
check(own_music.allowed("vintage_arjun"), "the tune Harish chose may go in the file")
own_music.use_cover(bd, [upd, bd])
check(bd["music"]["sections"][0]["track"] == "cover_hukum", "a breakdown still gets the cover that fits it")
D.music_index = lambda: {}
upd2 = {"reel_id": "2026-12-08-update-z2", "series": "movie-updates", "music": {"sections": [{"screen": 0, "track": "lib_x"}]}}
own_music.use_cover(upd2, [upd2])
check(upd2["music"]["sections"][0]["track"].startswith("cover_"), "the tune not in Drive: a cover plays instead (never held)")
D.music_index = keep_mi

own_music.cover_list, own_music._tracks = keep
M["covers"], M["ig_audio"] = keep_cfg
print("all passed" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
