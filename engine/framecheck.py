"""Close-up guard for breakdowns (Boss, 11 Dec: Pudhupettai, the day after Padayappa, was flagged "may not be original").

Both flagged breakdowns opened on, and used as their cover, one lead star's face filling a film frame: Dhanush's crying
close-up from Pudhupettai (2006), Rajini's smirk from Padayappa (1999). Such a frame from a well-known film is posted by
thousands of pages, so Instagram matches it, whatever our voice says over it (AGENT.md 5.10 #14 found the same for the
4 Dec updates; #15 then kept trailer faces off updates and reviews, but not off breakdowns). No AI: the face finder
(engine/faces.py) measures each picture, and the rule is in config picture_originality.

    A "close-up" is a picture whose main faces are one face, at least closeup_h of the picture's height (its crop applied).
    (1) The title screen, which is also the cover, never shows a close-up.
    (2) A close-up shows sharp (image or backdrop; a blurred end background does not count) on at most closeup_screens_max
        screens.

At Make (engine/render.py, the fix-it loop) a broken rule is fixed by putting another picture of the plan that is not a
close-up in its place; what cannot be fixed holds the reel. At post time (engine/post.py) every breakdown about to post,
planned, bank, reserve or made before this guard, has its cover picture judged once more (cover_closeup; Boss, 12 Dec:
the 12:30 Rajini birthday reel, made on 9 Dec, would have posted on a close-up); a close-up cover never posts and a
stand-in takes the slot. Fail soft (rule 4): with no face finder, nothing is judged, the log says why, and Post raises
an alert."""
import json
import os
import pathlib
import re
import sys
import tempfile
import urllib.request

from .settings import ENGINE, ROOT

SHARP = ("image", "backdrop")          # fields that show a picture sharp; "bg" is the blurred end background
FIELDS = SHARP + ("bg",)
PICS = (".jpg", ".jpeg", ".png", ".webp")


def cfg():
    return ENGINE.get("picture_originality") or {}


def applies(plan, rid=None):
    c = cfg()
    rid = str(rid or plan.get("id") or plan.get("reel_id") or "")
    return plan.get("series") in (c.get("series") or []) and rid[:10] >= str(c.get("since", "9999"))


def is_closeup(found, c=None):
    """One main face, at least closeup_h of the picture's height. found: faces as engine/faces.py gives them."""
    from .faces import main_faces
    c = c or cfg()
    m = main_faces(found)
    return len(m) == 1 and m[0][3] >= float(c.get("closeup_h", 0.6))


def closeups(plan, faces_by):
    c = cfg()
    return {k for k, f in (faces_by or {}).items() if k in (plan.get("assets") or {}) and is_closeup(f, c)}


def uses(plan):
    """Every place a screen shows a picture: (screen index, the dict that holds it, field, asset key)."""
    keys = set(plan.get("assets") or {})
    out = []
    for i, s in enumerate(plan.get("screens") or []):
        if not isinstance(s, dict):
            continue
        holders = [s] + [v for v in s.values() if isinstance(v, dict)] + \
                  [x for v in s.values() if isinstance(v, list) for x in v if isinstance(x, dict)]
        for h in holders:
            for f in FIELDS:
                if isinstance(h.get(f), str) and h[f] in keys:
                    out.append((i, h, f, h[f]))
    return out


def _title(plan):
    sc = plan.get("screens") or []
    return next((i for i, s in enumerate(sc) if isinstance(s, dict) and s.get("kind") == "title"), 0 if sc else None)


def _broken(plan, near):
    """(title uses that are close-ups, extra sharp uses of close-ups beyond the allowed number)."""
    most = int(cfg().get("closeup_screens_max", 1))
    t = _title(plan)
    u = uses(plan)
    title = [x for x in u if x[0] == t and x[2] == "image" and x[3] in near]
    extra, seen = [], {}
    for x in u:                               # the title's own use is fixed apart; other screens keep the first `most`
        if x[2] not in SHARP or x[3] not in near or x in title:
            continue
        on = seen.setdefault(x[3], [])
        if x[0] not in on and len(on) < most:
            on.append(x[0])
        if x[0] not in on:
            extra.append(x)
    return title, extra


def problems(plan, faces_by):
    """Plain sentences for what still breaks the rule (the reel is then held)."""
    if not applies(plan):
        return []
    near = closeups(plan, faces_by)
    title, extra = _broken(plan, near)
    P = []
    if title:
        P.append(f"the title screen and cover show one face filling the picture ('{title[0][3]}'): Instagram matches such "
                 "film close-ups as not original")
    for i, _, _, k in extra:
        P.append(f"screen {i + 1} shows the close-up '{k}' again (a close-up may show on {cfg().get('closeup_screens_max', 1)} screen)")
    return P


def fix(plan, faces_by):
    """Put a picture of the plan that is not a close-up in place of a close-up on the title screen, and of a close-up's
    extra uses (a spot or label that points into the picture keeps its picture: that one holds the reel instead).
    Changes plan in place; returns notes for the fix-it loop."""
    if not applies(plan):
        return []
    near = closeups(plan, faces_by)
    if not near:
        return []
    assets = plan.get("assets") or {}
    used = [x[3] for x in uses(plan)]
    others = [k for k in dict.fromkeys(used + list(assets)) if k not in near and str((assets[k] or {}).get("src") or "").lower().endswith(PICS)
              and not re.search(r"poster|first.?look|title.?card", k + str((assets[k] or {}).get("src") or ""), re.I)]
    others.sort(key=lambda k: (k not in faces_by, (assets[k] or {}).get("shows") != "scene"))   # faces known and a scene first
    title, extra = _broken(plan, near)
    notes, n = [], 0
    from .logocheck import no_picture         # 19 Dec: what cannot be swapped is left out, never a held reel
    for i, h, f, k in title + extra:
        if not others or "spot" in h or "label" in h:
            notes.append(no_picture(plan, i, h, f, k, "is a film close-up with no other picture to take its place"))
            continue
        new = others[n % len(others)]
        n += 1
        h[f] = new
        for a in (("fx", "fy") if f == "image" else (f + "_fx", f + "_fy")):
            h.pop(a, None)                    # the old picture's framing: the faces of the new one centre it
        notes.append(f"screen {i + 1}: the close-up '{k}' gave way to '{new}' (close-up guard)")
    return notes


# ---------------------------------------------------------------- every picture shows what its line says (Boss, 14 Dec)
# The 14 Dec pictures were side characters and random moments: the hook "the only film with MGR and Sivaji" opened on a
# couple at a doorway. The plan check now asks three things of every film frame on a breakdown (config picture_originality
# match_since): it names the words of its line it shows ("for"); it is never a side character or a random moment; and when
# the line names a person, the frame shows that person ("shows" names them) or the screen is drawn, with no film frame.

def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", str(t or "").lower()).strip()


def _text(o, skip=("image", "backdrop", "bg", "src", "kind", "in", "fetch", "cue", "slam_cue", "sfx", "acts", "icon", "color")):
    """Every word a screen says or shows: its voice lines and its labels."""
    if isinstance(o, str):
        return o
    if isinstance(o, dict):
        return " ".join(_text(v) for k, v in o.items() if k not in skip)
    if isinstance(o, list):
        return " ".join(_text(v) for v in o)
    return ""


def is_frame(a):
    """A film frame (an official still or video frame), not our own drawing or a free photo."""
    f = a.get("fetch") if isinstance(a.get("fetch"), dict) else {}
    return bool(f.get("youtube") or f.get("clip")) or "stills" in str(a.get("src") or "") or "clip-library" in str(a.get("src") or "")


def _name_keys(plan):
    """The people a breakdown may name: the loved and mainstream stars and everyone in the plan's own cast lists."""
    import yaml
    from .settings import niche_dir
    names = []
    for f in ("loved.yaml", "mainstream.yaml"):
        try:
            y = yaml.safe_load((niche_dir() / "knowledge" / f).read_text(encoding="utf-8")) or {}
        except Exception:   # noqa: BLE001  fail soft: no list, fewer names
            y = {}
        st = y.get("stars") or []
        names += list(st) if isinstance(st, (list, dict)) else []
    for s in plan.get("screens") or []:
        if isinstance(s, dict) and s.get("kind") == "cast_lineup":
            names += [x["name"] for x in s.get("people") or [] if isinstance(x, dict) and x.get("name")]
    film = _norm(f"{(plan.get('gold') or {}).get('film') or ''} {((plan.get('screens') or [{}])[0] or {}).get('film') or ''}").split()
    common = set(cfg().get("name_skip") or ["kumar", "mani", "ravi", "mohan", "the"]) | set(film)
    return {w for n in names for w in _norm(n).split() if len(w) >= 3 and w not in common}


def _named(text, keys):
    """The name keys a text says (Rajini-yoda says rajinikanth, MGR-um says mgr)."""
    out = set()
    for t in _norm(text).split():
        for k in keys:
            if t == k or (len(t) >= 6 and k.startswith(t)) or (len(k) >= 5 and t.startswith(k)):
                out.add(k)
    return out


def line_match(plan, rid=None):
    """Plan-check errors: a film frame that does not show what its line says (plain sentences)."""
    c = cfg()
    rid = str(rid or plan.get("id") or plan.get("reel_id") or "")
    if plan.get("reference") or plan.get("series") not in (c.get("series") or []) or rid[:10] < str(c.get("match_since", "9999")):
        return []
    assets, screens = plan.get("assets") or {}, plan.get("screens") or []
    side = re.compile(str(c.get("side_words") or r"$^"), re.I)
    keys, E = _name_keys(plan), []
    for i, h, f, k in uses(plan):
        a = assets.get(k) if isinstance(assets.get(k), dict) else {}
        if not is_frame(a):
            continue
        shows, n = str(a.get("shows") or ""), f"Screen {i + 1}"
        if side.search(shows):
            E.append(f"{n}: '{k}' shows a side character or a random moment ({shows[:60]}). Every picture shows what its "
                     "line says: the person, place or moment it names. Pick another frame or draw the screen.")
            continue
        if f == "bg":
            continue                          # the end card's blurred background: no line of its own
        said = _text(screens[i])
        want = _norm(a.get("for"))
        if not shows.strip() or not want:
            E.append(f"{n}: give '{k}' \"shows\" (what is in the frame) and \"for\" (the words of this screen's line it "
                     "shows, copied from voice_tg or a label), so each picture is picked for its line.")
        elif f" {want} " not in f" {_norm(said)} ":
            E.append(f"{n}: '{k}' is \"for\" '{a.get('for')}', which this screen does not say. Pick the frame for this "
                     "line, or one frame per line.")
        who = _named(said, keys)
        if who and not (who & _named(shows, keys)):
            E.append(f"{n} names {', '.join(sorted(who))}, but '{k}' shows {shows[:60] or 'someone else'}. Show the person "
                     "the line names (wide or medium; never a close-up on the title, 5.10 #21), or draw this screen with "
                     "no film frame (on a mainstream topic a drawn screen also keeps the risk low, 5.10 #22).")
    return list(dict.fromkeys(E))


def _fetch_title(plan, dst):
    """The title picture on disk: the plan's own file if here, else its YouTube frame (https, i.ytimg.com only)."""
    t = _title(plan)
    if t is None:
        return None, None
    k = (plan.get("screens") or [])[t].get("image")
    a = (plan.get("assets") or {}).get(k) or {}
    p = pathlib.Path(ROOT) / str(a.get("src") or "")
    if a.get("src") and p.is_file():
        return p, a
    f = a.get("fetch") or {}
    yid, frame = str(f.get("youtube") or ""), str(f.get("frame") or "maxresdefault")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", yid) or not re.fullmatch(r"[a-z0-9]{2,20}", frame):
        return None, None
    req = urllib.request.Request(f"https://i.ytimg.com/vi/{yid}/{frame}.jpg", headers={"User-Agent": "iNiKKi-reels"})
    pathlib.Path(dst).write_bytes(urllib.request.urlopen(req, timeout=30).read()[:26214400])
    return pathlib.Path(dst), a


def title_closeup(plan, rid=None):
    """True when a made plan's title picture (its cover) is a close-up. rid: the id it would post under (a bank reel is
    judged as if made on its posting day). Fail soft: False when it cannot be judged."""
    return judge_title(plan, rid) is True


def judge_title(plan, rid=None):
    """True: the title picture is a close-up. False: it is not, or the rule does not apply. None: it could not be judged
    (no face finder, no picture)."""
    if not applies(plan, rid):
        return False
    t = _title(plan)
    k = json.dumps([plan.get("id"), ((plan.get("assets") or {}).get((plan.get("screens") or [{}])[t or 0].get("image")) or {})], sort_keys=True)
    if k not in _seen:
        _seen[k] = _judge(plan)
    return _seen[k]


_seen = {}


def _judge(plan):
    try:
        from . import faces
        if faces.detector() is None:
            print("close-up guard: no face finder, title not judged", file=sys.stderr)
            return None
        with tempfile.TemporaryDirectory() as d:
            p, a = _fetch_title(plan, os.path.join(d, "title.jpg"))
            if not p:
                print(f"close-up guard: {plan.get('id')}: no title picture to judge", file=sys.stderr)
                return None
            found = faces.find(p, a.get("crop"))
            m = faces.main_faces(found)
            near = is_closeup(found)
            print(f"close-up guard: {plan.get('id')}: title '{(plan.get('screens') or [{}])[_title(plan) or 0].get('image')}' "
                  f"{len(m)} main face(s), biggest {max((f[3] for f in m), default=0):.2f} of the height: "
                  + ("CLOSE-UP" if near else "ok"))
            return near
    except Exception as e:
        print("close-up guard: title not judged:", str(e)[:120], file=sys.stderr)
        return None


SWAP = re.compile(r"screen (\d+): the close-up '([^']+)' gave way to '([^']+)'")


def plan_of(rid):
    """A made reel's plan file: the bank's, or its day's. None when neither is here."""
    rid = str(rid or "")
    for f in (pathlib.Path(ROOT) / "plans" / "bank" / f"{rid}.json", pathlib.Path(ROOT) / "plans" / rid[:10] / f"{rid}.json"):
        if f.is_file():
            return json.loads(f.read_text(encoding="utf-8"))
    return None


def as_made(plan, fixed):
    """The plan with the swaps the fix-it loop made at Make (the reel record's `fixed` notes), so the title judged is the
    picture the made reel really shows."""
    plan = json.loads(json.dumps(plan))
    sc = plan.get("screens") or []
    for n in fixed or []:
        for i, old, new in SWAP.findall(str(n)):
            i = int(i) - 1
            if 0 <= i < len(sc) and isinstance(sc[i], dict) and sc[i].get("image") == old and new in (plan.get("assets") or {}):
                sc[i]["image"] = new
    return plan


def cover_closeup(rec, date):
    """The last look before a reel posts (Boss, 12 Dec: "make sure any reel that gets posted doesn't have this issue,
    including bank reels"). rec: its record in the day or bank file; date: the day it would post. True: its cover is a film
    close-up, so it must not post. False: fine, or not a series this rule covers, or no plan file here. None: it could
    not be judged."""
    rid = str(rec.get("reel_id") or "")
    plan = plan_of(rid)
    if plan is None:
        return False
    plan = as_made(plan, rec.get("fixed"))
    return judge_title(plan, str(date) + rid[10:])


if __name__ == "__main__":                    # python -m engine.framecheck <plan.json> [...]: is each title a close-up?
    import datetime
    for a in sys.argv[1:]:
        pl = json.loads(pathlib.Path(a).read_text(encoding="utf-8"))
        print(a, "title close-up:", title_closeup(pl, datetime.date.today().isoformat() + str(pl.get("id") or "")[10:]))
