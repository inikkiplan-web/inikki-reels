"""Watermark guard (Boss, 12-13 Dec: no watermarked covers; "make sure there are guardrails to using trailer clips with
watermarks"). No AI.

Every picture a breakdown uses is a frame of a YouTube video (maxres1-3 at a quarter, half and three quarters of the
video, maxresdefault its thumbnail). A channel's or studio's logo (Sun TV, Think Music, a fan page's name, a streaming
tag) sits in the same place in every frame while the film moves under it. So three frames of the video are laid over
each other: an outline present in all three at the same pixels is printed on top of the film, not part of it.

    What is done with a picture that carries one (config picture_originality, `watermark`):
    (1) crop: the logo is cut off by trimming the side (else the top or bottom) it sits on, keeping at least logo_keep_w
        of the width and logo_keep_h of the height (the tall reel shows about a third of a wide frame's width) and every
        main face. A trimmed frame is a clean frame: nothing is smeared.
    (2) swap: when no such cut exists (a logo in the middle, a branded border), another clean picture of the plan takes
        its place.
    (3) hold: when there is none, the reel is held, never posted with the logo.
    Blurring is not used: a blurred patch looks cheap on the page and leaves the rest of someone else's frame as it was.

A few channels (config `stamped_channels`: Ayngaran, Sun Music, AP International, Eros) print a mark that moves about
the frame or is too faint for three frames to show; a picture of theirs is treated as marked all over, so it is swapped
or the reel held (Boss, 16 Dec: the Vettaiyaadu Vilaiyaadu cover carried Ayngaran's moving name). The channel comes
from YouTube's oEmbed; when it cannot be told, the pixels decide.

At Make (engine/render.py, before drawing) the plan is fixed in place. At post time (engine/post.py) every picture of
every reel about to post, bank reels made before this guard included, is judged once more (cover_logo). Fail soft (rule 4):
a picture that cannot be judged (frames missing, the three frames nearly the same) is used as planned and logged."""
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

from .settings import ENGINE, ROOT
from . import framecheck as FC

CACHE = pathlib.Path(ROOT) / "engine" / ".cache" / "logos"
W, H, CELL = 1280, 720, 20                # frames are compared at full size, in 20 px cells (64 x 36)
EDGE = 6                                  # an outline at least this strong, the same way round, in every frame (0-255 a pixel)
CELL_SHARE = 0.08                         # a cell is printed on when this part of its pixels is such an outline
MOVE = 10                                 # the frames must differ by this much on average, or nothing can be told apart
STATIC_MAX = 0.25                         # more of the frame than this standing still: a still camera, not a logo
YT = re.compile(r"(?:^|/)([A-Za-z0-9_-]{11})_(maxresdefault|maxres[123]|sddefault|sd[123]|hqdefault|hq[123])\.jpg$")
_seen = {}


def cfg():
    return FC.cfg()


def video_of(a):
    """(YouTube id, frame name) of an asset, or (None, None) for a picture that is not a YouTube frame."""
    f = (a or {}).get("fetch") or {}
    yid, frame = f.get("youtube"), f.get("frame")
    if not yid:
        m = YT.search(str((a or {}).get("src") or ""))
        yid, frame = (m.group(1), m.group(2)) if m else (None, None)
    frame = str(frame or "maxresdefault")
    if (a or {}).get("prep") or not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(yid or "")) or not YT.search(f"{yid}_{frame}.jpg"):
        return None, None
    return yid, frame


def _frame(yid, name):
    p = CACHE / f"{yid}_{name}.jpg"
    if not p.is_file():
        req = urllib.request.Request(f"https://i.ytimg.com/vi/{yid}/{name}.jpg", headers={"User-Agent": "iNiKKi-reels"})
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(urllib.request.urlopen(req, timeout=30).read()[:8388608])
    return p


def find(frames):
    """Logo boxes [x, y, w, h] (0..1) printed on every frame (PIL images of one video), [] for none, None when the frames
    cannot tell (fewer than three, or nearly the same picture). An outline counts when it runs the same way in all three
    frames: a see-through mark ("SUN MUSIC", "EROS") is faint but never moves, while the film under it does (Boss, 16 Dec)."""
    import numpy as np
    if len(frames) < 3:
        return None
    g = [np.asarray(f.convert("L").resize((W, H)), dtype=np.float32) for f in frames]
    if min(np.abs(a - b).mean() for i, a in enumerate(g) for b in g[i + 1:]) < MOVE:
        return None
    d = [(np.gradient(a, axis=1), np.gradient(a, axis=0)) for a in g]
    mx, my = sum(x for x, _ in d) / 3, sum(y for _, y in d) / 3
    mag = np.hypot(mx, my) + 1e-6
    on = (np.min([(x * mx + y * my) / mag for x, y in d], axis=0) > EDGE) & \
         (np.max([np.hypot(x - mx, y - my) for x, y in d], axis=0) < mag / 2)
    for ax in (1, 0):                          # the edge of a black bar stays put too: it is the film's frame, not a logo
        bar = np.all([(a.mean(axis=ax) < 45) & (a.std(axis=ax) < 12) for a in g], axis=0)
        for e in np.nonzero(bar[1:] != bar[:-1])[0]:
            near = slice(max(e - 5, 0), e + 6)
            if ax:
                on[near, :] = False
            else:
                on[:, near] = False
    cells = on.reshape(H // CELL, CELL, W // CELL, CELL).mean(axis=(1, 3)) >= CELL_SHARE
    if cells.mean() > STATIC_MAX:
        return None
    boxes, todo = [], {(r, c) for r, c in zip(*np.nonzero(cells))}
    while todo:                               # touching cells are one logo
        group, edge = set(), [todo.pop()]
        while edge:
            r, c = edge.pop()
            group.add((r, c))
            for n in [(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if n in todo:
                    todo.discard(n)
                    edge.append(n)
        rs, cs = [x[0] for x in group], [x[1] for x in group]
        r0, r1, c0, c1 = max(min(rs) - 2, 0), min(max(rs) + 3, H // CELL), max(min(cs) - 2, 0), min(max(cs) + 3, W // CELL)
        boxes.append([round(float(v), 4) for v in (c0 * CELL / W, r0 * CELL / H, (c1 - c0) * CELL / W, (r1 - r0) * CELL / H)])
    return sorted(boxes)


def stamped_name(channel):
    """True for a channel whose uploads carry a mark three frames cannot show: one that moves about the frame (Ayngaran's
    name, on the 16 Dec Vettaiyaadu Vilaiyaadu cover) or one too faint to see on a bright film (config `stamped_channels`)."""
    ch = re.sub(r"[^a-z0-9]+", " ", str(channel or "").lower())
    return any(re.search(r"(?:^| )" + re.escape(str(n).lower()), ch) for n in cfg().get("stamped_channels") or [])


_channels, _unknown = {}, set()
_stamp_off = False   # set while Post replays the guard of a reel made (made_at) before `stamp_since`


def channel(yid):
    """The channel that uploaded a video (YouTube's oEmbed, no key), kept on disk; '' when it cannot be told."""
    p = CACHE / "channels.json"
    if not _channels and p.is_file():
        _channels.update(json.loads(p.read_text(encoding="utf-8")))
    if yid in _unknown:
        return ""
    if yid not in _channels:
        try:
            u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/watch?v={yid}")
            req = urllib.request.Request(u, headers={"User-Agent": "iNiKKi-reels"})
            _channels[yid] = str(json.loads(urllib.request.urlopen(req, timeout=20).read()).get("author_name") or "")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(_channels), encoding="utf-8")
        except Exception as e:
            print(f"watermark guard: {yid}: channel not known: {str(e)[:100]}", file=sys.stderr)
            _unknown.add(yid)
            return ""
    return _channels[yid]


def logos(a):
    """Logo boxes on an asset's video, [] for none, None when not judged. Same video, same answer (rule 2). A video from
    a stamped channel is marked all over: no trim can leave its mark out, so another picture takes its place, else hold."""
    yid, frame = video_of(a)
    if not yid:
        return None
    if not _stamp_off and stamped_name(channel(yid)):
        return [[0.0, 0.0, 1.0, 1.0]]
    fam = re.match(r"maxres|sd|hq", frame).group(0)       # the thumbnail (…default) is judged by its video's frames
    if (yid, fam) not in _seen:
        try:
            from PIL import Image
            frames = [Image.open(io.BytesIO(_frame(yid, f"{fam}{n}").read_bytes())) for n in (1, 2, 3)]
            _seen[(yid, fam)] = find(frames)
        except Exception as e:
            print(f"watermark guard: {yid}: not judged: {str(e)[:100]}", file=sys.stderr)
            _seen[(yid, fam)] = None
    return _seen[(yid, fam)]


def _faces(a):
    """The main faces' box on the whole picture, or None (no face finder, no faces)."""
    try:
        from . import faces
        return faces.box(faces.find(_frame(*video_of(a))))
    except Exception:
        return None


def _inside(b, c):
    return b[0] >= c[0] - 1e-6 and b[1] >= c[1] - 1e-6 and b[0] + b[2] <= c[0] + c[2] + 1e-6 and b[1] + b[3] <= c[1] + c[3] + 1e-6


def hits(crop, boxes):
    """The logo boxes that show inside the picture's crop."""
    x, y, w, h = crop or [0, 0, 1, 1]
    return [b for b in boxes or [] if b[0] < x + w and b[0] + b[2] > x and b[1] < y + h and b[1] + b[3] > y]


def cut(crop, boxes, face=None, c=None):
    """The crop [x, y, w, h] that leaves out every logo box, trimming a side before the top or bottom (the reel is tall,
    so its height is what keeps it sharp). None when no cut keeps enough of the picture and every main face."""
    c = c or cfg()
    kw, kh = float(c.get("logo_keep_w", 0.4)), float(c.get("logo_keep_h", 0.6))
    x, y, w, h = crop or [0, 0, 1, 1]
    for b in boxes:
        if not hits([x, y, w, h], [b]):
            continue                          # already outside the picture's crop
        bx1, by1 = b[0] + b[2], b[1] + b[3]
        tries = [[bx1, y, x + w - bx1, h], [x, y, b[0] - x, h], [x, by1, w, y + h - by1], [x, y, w, b[1] - y]]
        ok = [t for t in tries if t[2] >= min(kw, w) and t[3] >= min(kh, h) and (face is None or _inside(face, t))]
        if not ok:
            return None
        x, y, w, h = max(ok, key=lambda t: (t[3] >= h - 1e-6, t[2] * t[3]))
    return [round(v, 4) for v in (x, y, w, h)]


def _on(plan):
    return FC.applies(plan) and str(plan.get("id") or plan.get("reel_id") or "")[:10] >= str(cfg().get("logo_since", "9999")) \
        and cfg().get("watermark", "crop") != "off"


def guard(plan):
    """Fix the plan in place. Returns (notes for the reel, problems that hold it)."""
    if not _on(plan):
        return [], []
    assets = plan.get("assets") or {}
    notes, bad = [], []
    for k, a in assets.items():
        found = logos(a)
        if not found:
            continue
        new = cut(a.get("crop"), found, _faces(a))
        if new is None:
            bad.append(k)
        elif new != (a.get("crop") or [0, 0, 1, 1]):
            notes.append(f"'{k}' was trimmed to leave out a channel or studio logo (watermark guard)")
            old = a.get("crop") or [0, 0, 1, 1]
            for _, h, f, kk in FC.uses(plan):     # keep each screen's framing on the same spot of the film
                for ax, i in ((("fx" if f == "image" else f + "_fx"), 0), (("fy" if f == "image" else f + "_fy"), 1)):
                    if kk == k and isinstance(h.get(ax), (int, float)):
                        h[ax] = round(min(1, max(0, (old[i] + h[ax] * old[i + 2] - new[i]) / new[i + 2])), 4)
            a["crop"] = new
    problems = []
    if bad:
        notes, problems = _swap_logos(plan, assets, bad, notes)
    more, held = empties(plan, bad)
    return notes + more, problems + held


def at_plan(plan):
    """Boss, 18 Dec: four of five reels were held at Make (every picture from AP International or Ayngaran, or a logo no
    trim leaves out) and their slots stayed empty. The plan check asks Make's picture questions (logo, card or blind lens
    frame, close-up cover) while the planner can still pick other frames: a picture Make would swap or hold is refused
    now. Returns (problems, notes)."""
    if not _on(plan):
        return [], []
    bad, unjudged = [], []
    for k, a in (plan.get("assets") or {}).items():
        yid = video_of(a)[0]
        found = logos(a) if yid else []
        if found is None:
            unjudged.append(k)
        elif found and cut(a.get("crop"), found, _faces(a)) is None:
            bad.append(f"'{k}' ({yid}{', ' + channel(yid) if channel(yid) else ''})")
    E = [f"Picture {b} carries a channel or studio logo no trim can leave out: pick a frame from another official upload "
         "(never Ayngaran, Sun Music, AP International or Eros), else take the next topic" for b in bad]
    swaps, held = empties(json.loads(json.dumps(plan)))   # Boss, 18 Dec (11:24 PM): nothing found only after the reel is made
    E += [f"{x.split(';')[0].replace(' (empty-frame guard)', '')}: pick a frame that shows a face" for x in swaps] + held
    if FC.judge_title(plan) is True:
        E.append("The title picture, the cover, is one face filling the frame: open on a wide or group frame (5.10 #21)")
    return E, ([f"Pictures {', '.join(unjudged)} could not be judged for logos here: Make judges them"] if unjudged else [])


def _swap_logos(plan, assets, bad, notes):
    clean = [k for k in assets if k not in bad and str((assets[k] or {}).get("src") or "").lower().endswith(FC.PICS)
             and not re.search(r"poster|first.?look|title.?card", k + str((assets[k] or {}).get("src") or ""), re.I)]
    problems = []
    for n, (i, h, f, k) in enumerate(x for x in FC.uses(plan) if x[3] in bad):
        if clean and not ("spot" in h or "label" in h):
            h[f] = clean[n % len(clean)]
            for ax in (("fx", "fy") if f == "image" else (f + "_fx", f + "_fy")):
                h.pop(ax, None)
            notes.append(f"screen {i + 1}: '{k}' carries a logo that cannot be trimmed off; '{h[f]}' took its place (watermark guard)")
        else:                                 # 19 Dec: leave the picture out; the reel is never held for it
            notes.append(no_picture(plan, i, h, f, k, "carries a logo that cannot be trimmed off"))
    return notes, problems


# NO PICTURE RATHER THAN A HELD REEL (Boss, 19 Dec: "it should not be produced in the first place ... not use images in
# the first place so that it doesn't get flagged or held in the end"). On 18 Dec four of five reels were drawn in full and
# then held for one stamped picture each. Now a picture that cannot be trimmed clean and has no clean picture to take
# its place is simply left out before anything is drawn: an optional picture (a backdrop, a node's or a card's still,
# the title's framed still, a quote's portrait) is dropped and the screen keeps its words; a screen built on its picture
# (a lens on a detail, pins on a still) becomes a `keyword` screen with the same line, cue and voice. Same plan, same
# reel (rule 2): the choice depends only on the plan.
KEEP = ("in", "cue", "voice", "voice_tg", "src", "sfx", "dur", "lead", "tail", "finish")
OPTIONAL = ("title", "quote", "board", "web", "cards", "versus")


def _word(s):
    """The one big word a keyword screen shows (2-12 letters): the screen's label, else its heading's strongest word."""
    for t in (s.get("label"), s.get("slam_text"), s.get("heading"), s.get("name"), s.get("type")):
        t = str(t or "").strip()
        if 2 <= len(t) <= 12:
            return t
        words = sorted((w for w in re.split(r"[\s·:,!?]+", t) if 2 <= len(w) <= 12), key=len, reverse=True)
        if words:
            return words[0]
    return "WATCH"


def no_picture(plan, i, h, f, k, why):
    """Leave picture `k` out of screen i (in place); returns the note."""
    sc = plan["screens"]
    s = sc[i]
    if h is not s or f != "image" or s.get("kind") in OPTIONAL:
        h.pop(f, None)
        for ax in (("fx", "fy", "zoom") if f == "image" else (f + "_fx", f + "_fy")):
            h.pop(ax, None)
        s["no_picture"] = True                # the frame checks count it as planned with a frame (engine/retention.py)
        return f"screen {i + 1}: '{k}' {why}; the screen goes on without it (no-picture rule)"
    head = str(s.get("heading") or "").strip()
    new = {"kind": "keyword", "word": _word(s).upper(), "no_picture": True}
    if head and head.upper() != new["word"]:
        new["kicker"] = head[:38]
    new.update({x: s[x] for x in KEEP if x in s})
    if not isinstance(new.get("cue"), dict) and isinstance(s.get("label_cue"), dict):
        new["cue"] = s["label_cue"]
    sc[i] = new
    return f"screen {i + 1}: '{k}' {why}; the screen became a word screen ('{new['word']}') with no picture (no-picture rule)"


# Empty-frame guard (Boss, 15 Dec: "the Thiran Adhikaram then now frame had a music logo on it which felt random"; "the
# magnifying glass ... does not stop at the face"). A frame picked by its place in the video can land on a card: the
# studio's "presents", a music label's end card, a song's title card, or a black frame between shots. Such a card is not
# a logo printed on the film (find() above sees only what stays put in all three frames), so it is judged on its own:
# no face, and mostly dark and flat. And a lens or spotlight picked on a frame nobody looked at, that has no face, lands
# on nothing. At Make both give way to another picture of the plan (one with a face first), else the reel is held.
DARK, FLAT, FLAT_ANY = 0.6, 0.45, 0.85
LENS = ("detail", "spotlight_reveal")


def blank(img):
    """True when a picture (PIL) is mostly dark and flat (a card or a black frame); the film's own black bars left out."""
    import numpy as np
    g = np.asarray(img.convert("L").resize((320, 180)), dtype=np.int16)
    rows = [r for r in range(len(g)) if not (g[r].mean() < 18 and g[r].std() < 8)]
    if len(rows) < 20:
        return True
    g = g[rows[0]:rows[-1] + 1]
    g = g[:len(g) - len(g) % 10]
    flat = float((g.reshape(len(g) // 10, 10, 32, 10).std(axis=(1, 3)) < 6).mean())
    return bool(((g < 50).mean() >= DARK and flat >= FLAT) or flat >= FLAT_ANY)


def faced(a):
    """True: the asset's frame shows a main face; False: none; None: not judged (no face finder, not a YouTube frame)."""
    try:
        from . import faces
        if not video_of(a)[0] or faces.detector() is None:
            return None
        return bool(faces.main_faces(faces.find(_frame(*video_of(a)))))
    except Exception as e:
        print(f"empty-frame guard: not judged: {str(e)[:100]}", file=sys.stderr)
        return None


def closeup(a):
    """True when the asset's frame is a film close-up (engine/framecheck.py), which never goes on the title screen."""
    try:
        from . import faces
        return bool(FC.is_closeup(faces.find(_frame(*video_of(a)))))
    except Exception:
        return False


def card(a):
    """True: the asset's frame is a card or a black frame; False: a film frame; None: not judged."""
    f = faced(a)
    if f is not False:
        return False if f else None
    try:
        from PIL import Image
        return blank(Image.open(_frame(*video_of(a))))
    except Exception:
        return None


def empties(plan, skip=(), test=False):
    """Swap out card frames and blind lens frames with no face, in place. Returns (notes, problems that hold the reel).
    test: only say whether any is shown (post time, a reel as it was drawn)."""
    if str(plan.get("id") or plan.get("reel_id") or "")[:10] < str(cfg().get("card_since", "9999")) and not test:
        return [], []
    assets, sc = plan.get("assets") or {}, plan.get("screens") or []
    face = {k: faced(a) for k, a in assets.items()}
    cards = {k for k, a in assets.items() if face[k] is False and card(a)}
    ok = [k for k in assets if face[k] is not None and k not in cards and k not in skip]
    used = {}
    for *_, k in FC.uses(plan):
        used[k] = used.get(k, 0) + 1
    notes, problems = [], []
    for i, h, f, k in FC.uses(plan):
        s = sc[i]
        lens = h is s and f == "image" and s.get("kind") in LENS and (s.get("spot") or {}).get("on") != "thing" \
            and face.get(k) is False and "not looked at" in str(assets[k].get("shows") or "not looked at")
        if k not in cards and not lens:
            continue
        if test:
            return ["shows an empty or card frame"], ["shows an empty or card frame"]
        here = {x[3] for x in FC.uses(plan) if x[0] == i}
        title = i == FC._title(plan)                          # the cover: a face, never a close-up (5.10 #21)
        pool = sorted((c for c in ok if c not in here and (face[c] or not (lens or title)) and not (title and closeup(assets[c]))),
                      key=lambda c: (not face[c], used.get(c, 0)))
        what = "a card or an empty frame" if k in cards else "a frame with no face for the lens, picked without looking"
        if not pool:                          # 19 Dec: leave it out rather than hold the reel
            notes.append(no_picture(plan, i, h, f, k, "is " + what))
            continue
        h[f], used[pool[0]] = pool[0], used.get(pool[0], 0) + 1
        for ax in (("fx", "fy") if f == "image" else (f + "_fx", f + "_fy")):
            h.pop(ax, None)
        notes.append(f"screen {i + 1}: '{k}' is {what}; '{pool[0]}' took its place (empty-frame guard)")
    return notes, problems


def empty_held(rec, date):
    """The last look before a reel posts (Boss, 15 Dec). True: a reel made before Make fixed this shows a card or empty
    frame, so it must not post. False: clean, fixed at Make, or not a series this covers. None: not judged."""
    rid = str(rec.get("reel_id") or "")
    plan = FC.plan_of(rid)
    since = str(cfg().get("card_since", "9999"))
    if plan is None or str(date) < since or rid[:10] >= since or not FC.applies(plan, str(date) + rid[10:]):
        return False
    return bool(empties(FC.as_made(plan, rec.get("fixed")), test=True)[1])


def cover_logo(rec, date):
    """The last look before a reel posts. True: a picture it shows carries a logo, so it must not post. False: clean, not
    a series this covers, or no plan file. None: not judged. A reel made from `logo_since` is first fixed as the guard
    fixed it at Make, by the rules of the time it was made (`made_at`); then every picture it shows is judged, stamped channels included (Boss,
    16 Dec: the Vettaiyaadu Vilaiyaadu cover carried a moving mark the guard of the day could not see)."""
    global _stamp_off
    rid = str(rec.get("reel_id") or "")
    plan = FC.plan_of(rid)
    if plan is None or str(date) < str(cfg().get("logo_since", "9999")) or not FC.applies(plan, str(date) + rid[10:]):
        return False
    plan = FC.as_made(plan, rec.get("fixed"))
    _stamp_off = str(rec.get("made_at") or rid[:10])[:16] < str(cfg().get("stamp_since", "9999"))   # made before the rule
    try:
        guard(plan)
    finally:
        _stamp_off = False
    assets = plan.get("assets") or {}
    seen = [(a, logos(a)) for a in (assets.get(k) or {} for k in dict.fromkeys(k for *_, k in FC.uses(plan)))]
    if any(found and hits(a.get("crop"), found) for a, found in seen):
        return True
    return None if any(found is None for _, found in seen) else False
