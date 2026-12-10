"""Our own music only (Harish, 30 Nov; AGENT.md 5.4). Film songs from the trending list got Instagram's copyright matches
and the "unoriginal content" label, so with config `music.own_only` a reel plays our own background-music library: the
approved tracks (engine/music_index.json) and the Drive library's strongest tracks (data/music/library.json).

A plan that still names a trending song (a bank plan made before the switch, or a slip) is not refused at Make: the song
is swapped for a library track of the same mood, started on its strongest part (`hook_at`), so the music still opens on
its loudest, catchiest moment and the cuts still land on its beats (engine/render/audio.py reads the beats of whatever
plays). The pick is seeded by the reel id: the same plan always gets the same track (CLAUDE.md rule 2)."""
import hashlib
import json

from .settings import ENGINE, ROOT


def own_only():
    return bool((ENGINE.get("music") or {}).get("own_only", False))


def _tracks(name):
    try:
        return json.loads((ROOT / "data" / "music" / name).read_text(encoding="utf-8")).get("tracks", [])
    except (OSError, ValueError):
        return []


def own_cfg():
    return (ENGINE.get("music") or {}).get("own_library") or {}


def own_tracks():
    """Our own scores, made once with ElevenLabs Music (data/music/own.json; Harish, 9 Dec; AGENT.md 5.4)."""
    if not own_cfg().get("enabled", True):
        return []
    return [t for t in _tracks(str(own_cfg().get("list") or "own.json")) if t.get("key") and not t.get("retired")]


# Bank and reserve reels (Harish, 10 Dec: "if we need to use the bank reels or reserved reels, we do not post a song from
# Instagram, we post one from ElevenLabs at the background"). A reel that stands in for a slot plays one of our own
# ElevenLabs scores in its file: at Make (use_own) and, for a reel made before this rule, at Post (engine/own_mix.py).
def bank_reserve_own():
    return bool(own_cfg().get("bank_reserve", True)) and bool(own_tracks())


def own_keys():
    return {t["key"] for t in own_tracks()}


def music_keys(music):
    """The track keys of a made reel's "music" line ("a → b"), or of a plan."""
    if isinstance(music, dict):
        return [s.get("track") for s in (music.get("music") or {}).get("sections") or [] if s.get("track")]
    return [k.strip() for k in str(music or "").split("→") if k.strip() and k.strip() != "none"]


def all_own(music):
    keys = music_keys(music)
    return bool(keys) and all(k in own_keys() for k in keys)


def own_pick(old_key, rid, avoid=()):
    """One of our own scores for a reel that played `old_key` (same mood first), chosen by the reel id (CLAUDE.md rule 2)."""
    tracks = own_tracks()
    pool = [t for t in tracks if t["key"] not in avoid] or tracks
    old = next((t for n in ("library.json", "trending.json", "covers.json") for t in _tracks(n) if t.get("key") == old_key), None) \
        or next((t for t in tracks if t["key"] == old_key), {})
    moods = set(old.get("best") or [])
    same = [t for t in pool if moods & set(t.get("best") or [])]
    for p in (same, pool):
        if p:
            return sorted(p, key=lambda t: hashlib.sha1(f"{rid}|{old_key}|{t['key']}".encode()).hexdigest())[0]
    return None


def use_own(plan):
    """A bank or reserve plan: every track that is not one of our own scores becomes one (in place). Returns [(old, new)]."""
    if not bank_reserve_own():
        return []
    rid = str(plan.get("reel_id") or plan.get("id") or "")
    m = plan.setdefault("music", {})
    secs = m.get("sections") or []
    if not secs:
        t = own_pick("", rid)
        m["sections"] = [{"screen": 0, "track": t["key"], "from": float(t.get("hook_at") or 0), "why": "our own score (bank/reserve)"}]
        out = [("none", t["key"])]
    else:
        out, used = [], {s.get("track") for s in secs}
        for sec in secs:
            old = sec.get("track")
            if old in own_keys():
                continue
            t = own_pick(old, rid, used)
            sec["track"], sec["from"], sec["why"] = t["key"], float(t.get("hook_at") or 0), "our own score (bank/reserve)"
            used.add(t["key"])
            out.append((old or "none", t["key"]))
    if plan.get("ig_audio"):
        plan["ig_audio"] = {"none": "our own ElevenLabs score in the file (Harish, 10 Dec: bank and reserve reels)"}
    return out


def own_series(plan_or_series):
    """True when this reel's series plays only our own scores and the library has some."""
    sid = plan_or_series.get("series") if isinstance(plan_or_series, dict) else plan_or_series
    return bool(sid) and sid in (own_cfg().get("series") or []) and bool(own_tracks())


def trending_keys():
    return {t["key"] for t in _tracks("trending.json") if t.get("key")}


def _approved():
    try:
        return json.loads((ROOT / "engine" / "music_index.json").read_text(encoding="utf-8"))["tracks"]
    except (OSError, ValueError, KeyError):
        return {}


def stand_in(key, rid, avoid=()):
    """A library track for trending song `key`: same mood first, then any library track; (track key, from second)."""
    song = next((t for t in _tracks("trending.json") if t.get("key") == key), {})
    moods = set(song.get("best") or [])
    lib = [t for t in _tracks("library.json") if t.get("key") and t["key"] not in avoid]
    same = [t for t in lib if moods & set(t.get("best") or [])]
    for pool in (same, lib):
        if pool:
            t = sorted(pool, key=lambda t: hashlib.sha1(f"{rid}|{key}|{t['key']}".encode()).hexdigest())[0]
            return t["key"], float(t.get("hook_at") or 0)
    keys = sorted((k for k in _approved() if k not in avoid), key=lambda k: hashlib.sha1(f"{rid}|{key}|{k}".encode()).hexdigest())
    return (keys[0], 0.0) if keys else (None, 0.0)


def swap(plan, bank=False):
    """Replace every trending song in the plan's music with our own track (in place). Returns [(old, new)].
    From music.covers.from (Harish, 7 Dec) the reel plays one approved instrumental cover instead (use_cover).
    A bank or reserve plan (bank=True, or "reserve" in the plan) plays only our own scores (Harish, 10 Dec; use_own)."""
    if (bank or plan.get("reserve")) and bank_reserve_own():
        return use_own(plan)
    done = use_cover(plan)
    if done:
        return done
    if not own_only():
        return licensed(plan)
    songs = trending_keys()
    secs = (plan.get("music") or {}).get("sections") or []
    rid = plan.get("reel_id") or plan.get("id") or ""
    used = {s.get("track") for s in secs}
    out = []
    first = next((s.get("track") for s in secs if s.get("track") in songs), None)
    if first and not plan.get("ig_audio"):
        try:                                    # the planned song goes on the post from Instagram itself (engine/ig_audio.py)
            from . import ig_audio
            if ig_audio.enabled(plan) and ig_audio.for_series(plan.get("series")):
                t = next(x for x in _tracks("trending.json") if x.get("key") == first)
                name, _, rest = str(t.get("title") or "").partition(" (")
                plan["ig_audio"] = {"song": name, "film": str(t.get("film") or rest.rstrip(")")), "from_plan": first}
        except Exception:
            pass
    for sec in secs:
        old = sec.get("track")
        if old in songs:
            new, frm = stand_in(old, rid, used)
            if new:
                sec["track"], sec["from"] = new, frm
                used.add(new)
                out.append((old, new))
    return out + licensed(plan)


# Licensed music only (Harish, 1 Dec; AGENT.md 5.4). The 30 Nov "own" library turned out to be film background scores
# (file names from a film-music download site), and Instagram matched them ("May contain Sai Abhyankkar · OG Aadhiyaman")
# and flagged the page as not original. With `music.licensed_only` a track plays only when it is marked free to use: a
# file in Drive `music/<free_folder>/` (tagged licence "free" by the music job), or a music_index.json entry with
# `"licence": "free"`. Anything else is never mixed into a reel; the reel gets Instagram's own song at upload instead,
# or no music (a voiced reel) and is held when it would be silent (a music-only reel).
def licensed_only():
    return bool((ENGINE.get("music") or {}).get("licensed_only", False))


def free_keys():
    keys = {t["key"] for t in _tracks("library.json") if t.get("key") and t.get("licence") == "free"}
    keys |= {k for k, t in _approved().items() if isinstance(t, dict) and t.get("licence") == "free"}
    keys |= {t["key"] for t in own_tracks()}             # our own scores (9 Dec) are ours to use
    return keys


def allowed(key):
    """True when this track may be mixed into a reel: free to use, an instrumental cover Harish approved, or a series tune
    he chose (7 Dec)."""
    return bool(key) and (not licensed_only() or key in free_keys() or key in cover_keys() or key in tune_keys())


def free_stand_in(key, rid, avoid=()):
    """A free track instead of `key` (same mood first), chosen by the reel id; (track key, from second) or (None, 0)."""
    lib = [t for t in _tracks("library.json") if t.get("key") in free_keys() and t["key"] not in avoid]
    own = [t for t in own_tracks() if t["key"] not in avoid]
    lib += [{"key": k, "best": [], "mood": t.get("mood"), "hook_at": 0} for k, t in _approved().items()      # our own tracks (1 Dec)
            if isinstance(t, dict) and t.get("licence") == "free" and k not in avoid]
    if own:                                             # our own scores first, or only (9 Dec)
        lib = own if own_cfg().get("prefer", True) else own + lib
    old = next((t for t in _tracks("library.json") + _tracks("trending.json") if t.get("key") == key), {})
    moods = set(old.get("best") or [])
    same = [t for t in lib if moods & set(t.get("best") or [])]
    for pool in (same, lib):
        if pool:
            t = sorted(pool, key=lambda t: hashlib.sha1(f"{rid}|{key}|{t['key']}".encode()).hexdigest())[0]
            return t["key"], float(t.get("hook_at") or 0)
    return None, 0.0


def licensed(plan):
    """Replace or drop every track that is not free to use (in place). Returns [(old, new or None)]."""
    if not licensed_only():
        return []
    secs = (plan.get("music") or {}).get("sections") or []
    rid = plan.get("reel_id") or plan.get("id") or ""
    used = {s.get("track") for s in secs if allowed(s.get("track"))}
    out = []
    for sec in secs:
        old = sec.get("track")
        if old and not allowed(old):
            new, frm = free_stand_in(old, rid, used)
            sec["track"], sec["from"] = new, frm
            if new:
                used.add(new)
            out.append((old, new))
    return out


# Instrumental covers only (Harish, 7 Dec: "from tomorrow, our YouTube Tamil instrumental cover music only for all the
# reels; no more Instagram songs: their singing is a huge impediment"; AGENT.md 5.4, config `music.covers`). Harish approves
# each cover's YouTube link in niches/<niche>/knowledge/covers.yaml; the nightly fetch puts it in Drive music/covers/ and
# the music job lists it in data/music/covers.json. A reel dated from `music.covers.from` plays one approved cover in its
# file: the plan's pick when it names one, else the best fit by the reel's film (6), star (4) and moods (1 each). The day's
# reels share the covers out in reel-id order, so no cover plays twice a day while another one fits (no state needed:
# every run works out the same answer, CLAUDE.md rule 2). No approved cover in Drive yet: the free tracks play, as before.
import re
from pathlib import Path


def covers_cfg():
    return (ENGINE.get("music") or {}).get("covers") or {}


def day_of(plan_or_id):
    """The reel's date (its id starts with it), else today in India."""
    rid = plan_or_id if isinstance(plan_or_id, str) else str((plan_or_id or {}).get("reel_id") or (plan_or_id or {}).get("id") or "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", rid)
    if m:
        return m.group(1)
    from . import status
    return status.now().strftime("%Y-%m-%d")


def covers_on(plan_or_id=None):
    c = covers_cfg()
    if isinstance(plan_or_id, dict) and (own_series(plan_or_id) or (plan_or_id.get("reserve") and bank_reserve_own())):   # breakdowns: our own scores only, no covers (9 Dec)
        return False
    return bool(c.get("enabled")) and day_of(plan_or_id) >= str(c.get("from") or "0000")


def cover_list():
    """The covers Harish was offered (covers.yaml), as dicts with a key."""
    try:
        from .settings import load_yaml, niche_dir
        p = niche_dir() / "knowledge" / str(covers_cfg().get("list") or "covers.yaml")
        data = load_yaml(p.relative_to(ROOT)) if p.exists() else {}
    except Exception:
        data = {}
    return [c for c in (data or {}).get("covers") or [] if isinstance(c, dict) and re.fullmatch(r"cover_[a-z0-9_]+", str(c.get("key") or ""))]


def cover_keys():
    """Covers that may play: approved by Harish and in Drive (listed by the music job)."""
    ok = {c["key"] for c in cover_list() if c.get("status") == "approved"}
    return {t["key"] for t in _tracks("covers.json") if t.get("key") in ok}


def covers_here():
    """The approved covers in Drive with what the list says about them (song, film, star, moods)."""
    meta = {c["key"]: c for c in cover_list() if c.get("status") == "approved"}
    return [dict(t, **{k: meta[t["key"]].get(k) for k in ("song", "film", "star", "moods")}) for t in _tracks("covers.json") if t.get("key") in meta]


def _norm(t):
    return re.sub(r"[^a-z0-9]", "", str(t or "").lower())


def about(plan):
    """What the reel is about, as one plain string: its lead, first screens, pictures and package."""
    bits = [plan.get("lead"), (plan.get("screens") or [])[:2], plan.get("images"), plan.get("package"), plan.get("ig_audio")]
    return json.dumps(bits, ensure_ascii=False, default=str)


def moods_of(plan):
    a = plan.get("ig_audio") if isinstance(plan.get("ig_audio"), dict) else {}
    m = [plan.get("mood"), a.get("mood"), (plan.get("lead") or {}).get("mood")] + list(plan.get("moods") or []) + list(a.get("moods") or [])
    m += [s.get("mood") for s in (plan.get("music") or {}).get("sections") or []]
    return {str(x).lower() for x in m if x}


def fit(c, text, moods):
    """Film 6, star 4 (the first 5 letters: "Rajini" finds Rajinikanth), each shared mood 1."""
    score = 0
    film, star = _norm(c.get("film")), _norm(c.get("star"))
    if len(film) >= 3 and film in text:
        score += 6
    if len(star) >= 4 and star[:5] in text:
        score += 4
    return score + len(set(c.get("moods") or []) & moods)


def _day_plans(day):
    out = []
    for f in sorted((ROOT / "plans" / day).glob("*.json")) if (ROOT / "plans" / day).is_dir() else []:
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return out


def cover_pick(plan, day_plans=None):
    """(cover key, from second, why) for this reel, or (None, 0, why)."""
    here = covers_here()
    if not here:
        return None, 0.0, "no approved cover in Drive yet"
    by = {c["key"]: c for c in here}
    rid = str(plan.get("reel_id") or plan.get("id") or "")
    named = [s.get("track") for s in (plan.get("music") or {}).get("sections") or [] if s.get("track") in by]
    if named:
        return named[0], float(by[named[0]].get("hook_at") or 0), "the plan's pick"
    day = day_of(plan)
    plans = day_plans if day_plans is not None else _day_plans(day)
    others = {str(p.get("reel_id") or p.get("id") or ""): p for p in plans}
    others[rid] = plan
    taken, mine = set(), None
    for prid in sorted(others):                      # reel-id order: every run shares the day's covers out the same way
        p = others[prid]
        own = [s.get("track") for s in (p.get("music") or {}).get("sections") or [] if s.get("track") in by]
        if own:
            taken.add(own[0])
            continue
        text, moods = _norm(about(p)), moods_of(p)
        h = lambda c: hashlib.sha1(f"{prid}|{c['key']}".encode()).hexdigest()
        pool = [c for c in here if c["key"] not in taken] if covers_cfg().get("one_per_day", True) else list(here)
        pool = sorted(pool or here, key=lambda c: (-fit(c, text, moods), h(c)))
        pick = pool[0]
        taken.add(pick["key"])
        if prid == rid:
            mine = pick
            break
    s = fit(mine, _norm(about(plan)), moods_of(plan))
    why = ("the reel's own film" if s >= 6 else f"{mine.get('star')}'s song" if s >= 4 else "the reel's mood" if s else "fresh today")
    return mine["key"], float(mine.get("hook_at") or 0), why


def tune_keys():
    return {str(v) for v in (covers_cfg().get("series_tune") or {}).values() if v}


def series_tune(plan):
    """The one track Harish chose for this reel's series (music.covers.series_tune), when the Engine can fetch it."""
    key = str((covers_cfg().get("series_tune") or {}).get(plan.get("series") or "") or "")
    if not key:
        return None
    try:
        from .drive import music_index
        known = music_index()
    except Exception:
        known = {}
    if key not in known:
        return None
    hook = next((float(t.get("hook_at") or 0) for n in ("library.json", "covers.json") for t in _tracks(n) if t.get("key") == key), 0.0)
    return key, hook


def use_cover(plan, day_plans=None):
    """From music.covers.from: the reel's music becomes one approved cover from its strongest part (in place).
    Returns [(old tracks, cover)] or []. No cover in Drive: nothing changes (the free tracks play)."""
    if not covers_on(plan):
        return []
    tune = series_tune(plan)
    if tune:                                         # Harish, 7 Dec: updates always play their one regular tune
        key, frm, why = tune[0], tune[1], "the series' regular tune (Harish, 7 Dec)"
    else:
        key, frm, why = cover_pick(plan, [p for p in (day_plans if day_plans is not None else _day_plans(day_of(plan)))
                                          if not series_tune(p)])
    if not key:
        return []
    m = plan.setdefault("music", {})
    secs = m.get("sections") or []
    old = ", ".join(str(s.get("track")) for s in secs if s.get("track")) or "none"
    if len(secs) == 1 and secs[0].get("track") == key:
        return []
    m["sections"] = [{"screen": 0, "track": key, "from": frm, "why": ("" if tune else "instrumental cover: ") + why}]
    if isinstance(plan.get("ig_audio"), dict) or plan.get("ig_audio"):
        plan["ig_audio"] = {"none": "instrumental cover in the file (Harish, 7 Dec)"}
    return [(old, key)]
