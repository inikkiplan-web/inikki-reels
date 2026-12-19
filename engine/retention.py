"""Retention forecast (AGENT.md 5.16). Plain code, no AI cost.

    python -m engine.retention plans/2026-12-10/*.json      # forecast: predicted share watched, risky seconds
    python -m engine.retention --calibrate                   # fit the forecast on measured breakdowns (Weekly run)

It lays a plan out second by second (screen lengths from the words, cues on the words), finds the seconds that lose
people (no new visual, no new fact, too many words, voice too fast or slow, silence, the payoff too early or too late,
a long end card) and runs a simple survival curve. The share watched is the area under that curve, mapped through
the calibration in config/retention.yaml, and is always shown with how far off it was on real reels."""
import datetime as dt
import glob
import json
import os
import re
import sys

from .settings import ROOT, load_yaml

CFG_PATH = "config/retention.yaml"
TEXT_KEYS = ("heading", "label", "slam_text", "type", "film", "phrase", "text", "name", "role", "title", "echo", "note",
             "kicker", "sub", "footer", "unit")
SMALL_TEXT = ("note", "sub", "role", "source", "footer", "echo")   # small print: not counted as words on screen
SKIP_KEYS = ("voice", "voice_tg", "src", "image", "bg", "in", "kind", "sfx", "fetch", "icon", "color", "id", "enter",
             "ground", "label_at", "do", "source")


def cfg():
    return load_yaml(CFG_PATH) or {}


def _words(t):
    return [w for w in re.split(r"\s+", str(t or "").strip()) if w]


def _cue_frac(cue, voice_words, dur):
    """Seconds into the screen where a cue lands: {"word": w} at that word's place in the voice, {"at": s} as given."""
    if not isinstance(cue, dict):
        return None
    if "at" in cue and isinstance(cue["at"], (int, float)):
        return min(float(cue["at"]), dur)
    w = cue.get("word")
    if w and voice_words:
        for i, v in enumerate(voice_words):
            if v == w or v.strip(".,!?:;") == str(w).strip(".,!?:;"):
                return dur * (i + 0.5) / len(voice_words)
    return None


def _walk_cues(node, out, parent=None):
    """Every cue in a screen, with the text it brings (a label, a number) when there is one."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("voice", "voice_tg", "sfx"):
                continue
            if k == "cue" or k.endswith("_cue") or k == "tilt_cue":
                txt = node.get("label") or node.get("text") or node.get("phrase") or node.get("slam_text") \
                    or node.get("name") or node.get("value") \
                    or (str(node.get("to")) if isinstance(node.get("to"), (int, float)) else None)
                out.append((v, txt))
            elif k == "cues" and isinstance(v, dict):
                for kk, vv in v.items():
                    out.append((vv, node.get(kk)))
            else:
                _walk_cues(v, out, node)
    elif isinstance(node, list):
        for x in node:
            _walk_cues(x, out, parent)


def _texts(node, out):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in SKIP_KEYS:
                continue
            if k in TEXT_KEYS and isinstance(v, str):
                out.append(v)
            else:
                _texts(v, out)
    elif isinstance(node, list):
        for x in node:
            if isinstance(x, dict) and "text" in x and isinstance(x["text"], str):
                out.append(x["text"])
            else:
                _texts(x, out)


def timeline(plan, C=None):
    """The plan, second by second: each screen's start and length, its visual beats, facts and words."""
    C = C or cfg()
    T = C.get("timing") or {}
    spw, sps, mn = float(T.get("s_per_word", .54)), float(T.get("s_per_screen", .17)), float(T.get("min_screen_s", 1.6))
    out, t = [], 0.0
    for n, s in enumerate(plan.get("screens") or []):
        if not isinstance(s, dict):
            continue
        vtg = _words(s.get("voice_tg") or s.get("voice"))
        vta = _words(s.get("voice") or s.get("voice_tg"))
        if s.get("dur") is not None:
            dur = float(s["dur"])
        else:
            dur = max(mn, len(vtg) * spw + sps + float(s.get("tail") or 0) * 0 + float(s.get("lead") or 0) * 0)
        cues = []
        _walk_cues({k: v for k, v in s.items()}, cues)
        visual = [0.0]
        facts = [0.0] if s.get("kind") != "end" and s.get("src") not in (None, "analysis") else []
        for cue, txt in cues:
            at = _cue_frac(cue, vta, dur)
            if at is None:
                continue
            visual.append(round(at, 2))
            if txt and re.search(r"[0-9A-Za-z]", str(txt)) and s.get("kind") != "end":
                facts.append(round(at, 2))
        texts = []
        _texts({k: v for k, v in s.items() if k not in SMALL_TEXT}, texts)
        out.append({"n": n + 1, "kind": s.get("kind"), "start": round(t, 2), "dur": round(dur, 2), "words": len(vtg),
                    "wps": round(len(vtg) / max(.1, dur - sps), 2) if vtg else 0.0,
                    "visual": sorted({round(t + v, 2) for v in visual}), "facts": sorted({round(t + f, 2) for f in facts}),
                    "max_text_words": max([len(_words(x)) for x in texts] or [0]), "texts": texts[:8],
                    "voiced": bool(vtg), "first_line": " ".join(vtg)})
        t += dur
    return out, round(t, 2)


def _marker(plan, key, tl):
    """Where the plan says the question opens / the payoff lands: {"screen": n} (1-based). Old plans: inferred."""
    v3 = plan.get("v3") or {}
    m = v3.get(key) or {}
    n = m.get("screen") if isinstance(m, dict) else None
    if isinstance(n, int) and 1 <= n <= len(tl):
        sc = tl[n - 1]
        return sc["start"] + float(m.get("at") or (0.0 if key == "question" else sc["dur"] * 0.75))
    if key == "question":
        return tl[0]["start"] + min(2.0, tl[0]["dur"]) if tl else None
    body = [x for x in tl if x["kind"] != "end"]
    return body[-1]["start"] + body[-1]["dur"] * 0.6 if body else None


def forecast(plan, C=None):
    """{"share", "raw", "length", "risky": [(second, reasons)], "fixes": [...], "curve": [...], "labels": {...}}"""
    C = C or cfg()
    L, M = C.get("limits") or {}, C.get("model") or {}
    R = M.get("risk") or {}
    tl, length = timeline(plan, C)
    if not tl or length <= 0:
        return {"share": 0.0, "raw": 0.0, "length": 0, "risky": [], "fixes": ["The plan has no screens."], "curve": []}
    secs = int(length + 0.999)
    visual = sorted({v for x in tl for v in x["visual"]})
    facts = sorted({f for x in tl for f in x["facts"]})
    q_at, pay_at = _marker(plan, "question", tl), _marker(plan, "payoff", tl)
    end = next((x for x in tl if x["kind"] == "end"), None)
    reasons = {i: [] for i in range(secs)}

    def screen_at(sec):
        for x in tl:
            if x["start"] <= sec < x["start"] + x["dur"]:
                return x
        return tl[-1]

    for i in range(secs):
        mid = i + 0.5
        lastv = max([v for v in visual if v <= mid] or [0])
        if mid - lastv > float(L.get("new_visual_s", 3)):
            reasons[i].append("stale_visual")
        lastf = max([f for f in facts if f <= mid] or [0])
        sc = screen_at(mid)
        if mid - lastf > float(L.get("new_fact_s", 6)) and sc["kind"] != "end":
            reasons[i].append("no_fact")
        if sc["max_text_words"] > int(L.get("words_on_screen", 6)):
            reasons[i].append("dense_text")
        if sc["voiced"] and sc["wps"] > float(L.get("fast_wps", 2.7)):
            reasons[i].append("fast_voice")
        if sc["voiced"] and sc["wps"] < float(L.get("slow_wps", 1.1)):
            reasons[i].append("slow_voice")
        if not sc["voiced"] and sc["dur"] > float(L.get("silence_s", 1.2)):
            reasons[i].append("silence")
        if pay_at is not None and mid > pay_at + 1.0 and sc["kind"] != "end":
            reasons[i].append("after_payoff")
        if end and sc is end and mid - end["start"] > float(L.get("end_card_max_s", 3.2)):
            reasons[i].append("end_card")

    # the first 3 seconds: how many skip
    hb = M.get("hook_bonus") or {}
    first = tl[0]
    hook_loss = float(M.get("hook_loss", .5))
    checks = {"question_open": q_at is not None and q_at <= float(L.get("question_by_s", 3)),
              "face_or_frame": bool((plan.get("screens") or [{}])[0].get("image")),
              "short_first_line": 0 < first["words"] <= int(L.get("first_words", 9)),
              "music_hook": _music_hook(plan)}
    for k, ok in checks.items():
        if ok:
            hook_loss -= float(hb.get(k, 0))
    hook_loss = max(.15, min(.85, hook_loss))
    curve, alive, area = [], 1.0, 0.0
    base = float(M.get("base_hazard", .03))
    for i in range(secs):
        frac = min(1.0, length - i)
        if i < 3:
            alive_next = 1.0 - hook_loss * (i + 1) / 3
        else:
            h = base
            for r in reasons[i]:
                h *= float(R.get(r, 1.0))
            if q_at is not None and pay_at is not None and q_at <= i + .5 < pay_at:
                h *= float(M.get("open_question", 1.0))
            alive_next = alive * (1 - min(.5, h))
        area += frac * (alive + alive_next) / 2
        alive = alive_next
        curve.append(round(alive, 3))
    raw = area / length
    if (plan.get("v3") or {}).get("loop"):
        raw += float(M.get("loop_bonus", 0))
    cal = C.get("calibration") or {}
    share = max(0.0, min(1.0, float(cal.get("a", 0)) + float(cal.get("b", 1)) * raw))

    # which seconds lose the most people
    losses = []
    prev = 1.0
    for i, a in enumerate(curve):
        if i >= 3 and reasons[i]:
            losses.append((round(prev - a, 4), i, reasons[i]))
        prev = a
    losses.sort(reverse=True)
    risky = [(i, r) for _, i, r in sorted(losses[:6], key=lambda x: x[1])]
    fixes = _fixes(tl, reasons, checks, q_at, pay_at, length, L, plan)
    return {"share": round(share, 3), "raw": round(raw, 3), "length": length, "skip": round(hook_loss, 2),
            "question_at": q_at and round(q_at, 1), "payoff_at": pay_at and round(pay_at, 1),
            "risky": risky, "fixes": fixes, "curve": curve, "hook": checks,
            "calibration": {"n": cal.get("n", 0), "mae": cal.get("mae")}, "labels": labels(plan, length)}


def _music_hook(plan):
    secs = (plan.get("music") or {}).get("sections") or []
    if not secs:
        return False
    s0 = secs[0]
    tr = own_track(s0.get("track"))
    if tr:
        return abs(float(s0.get("from") or 0) - float(tr.get("hook_at") or 0)) < 0.6
    return True


_OWN = None


def own_track(key):
    global _OWN
    if _OWN is None:
        try:
            _OWN = {t["key"]: t for t in json.loads((ROOT / "data/music/own.json").read_text(encoding="utf-8")).get("tracks") or []}
        except (OSError, ValueError):
            _OWN = {}
    return _OWN.get(key)


def _fixes(tl, reasons, checks, q_at, pay_at, length, L, plan):
    """Plain sentences: which seconds to fix and how."""
    F = []
    def span(tag):
        s = [i for i, r in reasons.items() if tag in r]
        if not s:
            return ""
        runs, a = [], s[0]
        for x, y in zip(s, s[1:] + [None]):
            if y != x + 1:
                runs.append(f"{a}-{x + 1}" if x != a else f"{a}")
                if y is not None:
                    a = y
        return ", ".join(runs[:5])
    msgs = {"stale_visual": "no new visual for over {v} s at second {s}: land a graphic on a word, cut to a new frame, or push in".format(v=L.get("new_visual_s", 3), s="{s}"),
            "no_fact": "no new fact for over {v} s at second {s}: add a name, a number or a label on the word".format(v=L.get("new_fact_s", 6), s="{s}"),
            "dense_text": "more than {v} words in one text block at second {s}: cut the label".format(v=L.get("words_on_screen", 6), s="{s}"),
            "fast_voice": "the voice is too fast to follow at second {s}: fewer words, or split the screen",
            "slow_voice": "the voice drags at second {s}: tighten the line",
            "silence": "silence at second {s}: give the screen a line, or shorten it",
            "after_payoff": "the reel goes on after the payoff at second {s}: end sooner, or move the payoff later",
            "end_card": "the end card runs long at second {s}: keep it under {v} s".format(s="{s}", v=L.get("end_card_max_s", 3.2))}
    for tag, m in msgs.items():
        s = span(tag)
        if s:
            F.append(m.format(s=s))
    if not checks["question_open"]:
        F.append(f"the open question is set after second {L.get('question_by_s', 3)}: say it in the first line")
    if not checks["short_first_line"]:
        F.append(f"the first line is {tl[0]['words']} words: say the hook in {L.get('first_words', 9)} or fewer")
    if pay_at is not None and length:
        f = pay_at / length
        if f < float(L.get("payoff_min_frac", .55)):
            F.append(f"the payoff lands at {pay_at:.0f} s of {length:.0f} s, too early: people leave once they have the answer")
        if f > float(L.get("payoff_max_frac", .92)):
            F.append(f"the payoff lands at {pay_at:.0f} s of {length:.0f} s, too late: most are gone before it")
    return F


def labels(plan, length=None):
    """The labels the learning loop compares (AGENT.md 5.16, 9.5)."""
    v3 = plan.get("v3") or {}
    lab = dict(v3.get("labels") or {})
    lab.setdefault("topic_type", (plan.get("lead") or {}).get("angle"))
    lab.setdefault("design", plan.get("design"))
    secs = (plan.get("music") or {}).get("sections") or []
    if secs:
        tr = own_track(secs[0].get("track"))
        lab.setdefault("music_track", secs[0].get("track"))
        lab.setdefault("music_family", (tr or {}).get("family"))
    if length:
        lab.setdefault("length", "short" if length < 30 else "mid" if length < 42 else "long")
    slot = (plan.get("package") or {}).get("slot")
    if slot:
        lab.setdefault("slot", slot)
    return {k: v for k, v in lab.items() if v}


def summary(plan, fc=None):
    """A few plain lines for Harish."""
    fc = fc or forecast(plan)
    cal = fc["calibration"]
    err = f" (±{cal['mae'] * 100:.0f} points on {cal['n']} measured reels)" if cal.get("mae") else " (not yet checked against real reels)"
    lines = [f"Predicted share watched: {fc['share'] * 100:.0f}%{err}; {fc['length']:.0f} s; about {fc['skip'] * 100:.0f}% leave in the first 3 s.",
             f"Question opens at {fc['question_at']} s, payoff at {fc['payoff_at']} s."]
    if fc["risky"]:
        lines.append("Seconds most likely to lose people: " + "; ".join(f"{s} s ({', '.join(r).replace('_', ' ')})" for s, r in fc["risky"]))
    return lines


def bar_for(length, C=None):
    """The lowest predicted share a plan may have at this length (min_share_by_length; else min_share)."""
    C = C or cfg()
    pts = sorted((float(a), float(b)) for a, b in (C.get("min_share_by_length") or []))
    if not pts:
        return float(C.get("min_share", .3))
    if length <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if length <= x1:
            return y0 + (y1 - y0) * (length - x0) / (x1 - x0)
    return pts[-1][1]


def gate(plan, rid=None):
    """The plan check's refusal (engine/plancheck.py): breakdowns dated from `since` below `min_share`."""
    C = cfg()
    rid = rid or str(plan.get("id") or plan.get("reel_id") or "")
    if plan.get("series") not in (C.get("series") or []) or rid[:10] < str(C.get("since", "9999")) \
            or plan.get("reference") or plan.get("dropped"):
        return [], []
    fc = forecast(plan, C)
    bar = bar_for(fc["length"], C)
    W = [f"Retention forecast: {fc['share'] * 100:.0f}% watched (needs {bar * 100:.0f}% at {fc['length']:.0f} s)."]
    if fc["share"] < bar:
        return [f"Retention forecast {fc['share'] * 100:.0f}% is below {bar * 100:.0f}% for a {fc['length']:.0f} s reel "
                f"(AGENT.md 5.16). Fix: " + "; ".join(fc["fixes"][:5]) + "."], W
    return [], W + [f"Retention: {f}." for f in fc["fixes"][:3]]


def v3_form(plan, series):
    """Breakdowns v3 plan form (AGENT.md 5.16): series number, signature idea, open question, payoff, next, comment question,
    labels, and at most `words_on_screen` words in a text block. Returns errors."""
    V = (series or {}).get("v3") or {}
    rid = str(plan.get("id") or plan.get("reel_id") or "")
    if not V or rid[:10] < str(V.get("since", "9999")) or plan.get("reference") or plan.get("dropped"):
        return []
    v3, E = plan.get("v3") or {}, []
    for k in V.get("need") or []:
        if not v3.get(k):
            E.append(f"Breakdowns v3: the plan has no v3.{k} (AGENT.md 5.16).")
    if v3.get("tag") or v3.get("number"):
        E.append("Breakdowns v3: no series number on the reel (Harish, 9 Dec): drop v3.tag and v3.number.")
    lab = v3.get("labels") or {}
    for k in V.get("labels") or []:
        if not lab.get(k):
            E.append(f"Breakdowns v3: label '{k}' is missing (the learning loop compares it).")
    for k, opts in (("topic_type", "topic_types"), ("hook_style", "hook_styles"), ("story_shape", "story_shapes"), ("ending_type", "ending_types")):
        if lab.get(k) and V.get(opts) and lab[k] not in V[opts] and not v3.get("test"):
            E.append(f"Breakdowns v3: label {k} '{lab[k]}' is not one of {', '.join(V[opts])} (or mark the plan v3.test: the 1-in-5 new thing).")
    n = len(plan.get("screens") or [])
    for key in ("question", "payoff"):
        m = v3.get(key)
        if isinstance(m, dict) and not (isinstance(m.get("screen"), int) and 1 <= m["screen"] <= n):
            E.append(f"Breakdowns v3: v3.{key}.screen must name a screen, 1 to {n}.")
    lim = int(((cfg().get("limits") or {}).get("words_on_screen")) or 6)
    for i, s in enumerate(plan.get("screens") or [], 1):
        texts = []
        _texts({k: v for k, v in (s or {}).items() if k not in SMALL_TEXT}, texts)
        long = [x for x in texts if len(_words(x)) > lim]
        if long:
            E.append(f"Screen {i}: '{long[0]}' is {len(_words(long[0]))} words; at most {lim} words in one block (premium standard, AGENT.md 5.10 #20).")
    E += visuals(plan)
    E += value_form(plan, V.get("value_layer") or {})
    return E


def value_form(plan, V):
    """The value layer (Boss, 13 Dec; AGENT.md 5.17): the film fact, then our own research (context, history), then one
    lesson for the viewer's life, said on the end card. A plan in one of the test's slots must carry it. Returns errors."""
    if not V:
        return []
    rid = str(plan.get("id") or plan.get("reel_id") or "")
    slot = str((plan.get("package") or {}).get("slot") or plan.get("slot") or "")
    v3 = plan.get("v3") or {}
    val = v3.get("value")
    in_test = str(V.get("since", "9999")) <= rid[:10] <= str(V.get("until", "0000")) and slot in (V.get("slots") or [])
    if not val:
        return ["Value layer (AGENT.md 5.17): the " + slot + " slot is in the test; add v3.value with context, connect (what it means for the viewer's own day) and lesson."] if in_test else []
    E = [f"Value layer: v3.value has no '{k}'." for k in V.get("need") or [] if not val.get(k)]
    if (v3.get("labels") or {}).get("story_shape") != "value_layer":
        E.append("Value layer: label story_shape 'value_layer' (the Weekly run compares it with the plain breakdowns).")
    screens = [s for s in plan.get("screens") or [] if isinstance(s, dict)]
    voiced = [s for s in screens if s.get("voice") or s.get("voice_tg")]
    if len(voiced) > int(V.get("max_voiced_screens", 8)):
        E.append(f"Value layer: {len(voiced)} spoken screens; at most {V.get('max_voiced_screens', 8)} (our own voice's time cap).")
    end = screens[-1] if screens and screens[-1].get("kind") == "end" else None
    said = _words((end or {}).get("voice_tg") or (end or {}).get("voice"))
    if not said or len(said) > int(V.get("lesson_words", 6)):
        E.append(f"Value layer: the end card says the lesson in 1 to {V.get('lesson_words', 6)} words (nothing after the payoff but the end card).")
    return E


VISUAL_KEYS = ("image", "bg", "backdrop", "photo", "still")
DRAWN = ("counter", "spot", "center", "focus", "compare", "map")


def frames_in(s, assets):
    """The film frames a screen shows (asset keys under image/bg/backdrop, anywhere in the screen)."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in VISUAL_KEYS and isinstance(v, str) and v in assets:
                    out.append(v)
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(s)
    return out


def drawn(s):
    """How many things are drawn on a screen without a frame: props, clues, items, rows ... plus a counter, a centre."""
    n = sum(len(v) for k, v in s.items() if isinstance(v, list) and v and isinstance(v[0], dict) and k not in ("sfx", "cues", "src", "voice"))
    return n + sum(1 for k in DRAWN if s.get(k))


def visuals(plan):
    """Visible effort (Harish, 9 Dec: "I don't see Opus high effort in the visuals"). Every screen but the end card shows a
    real film frame or at least `min_drawn` drawn things; at least `min_frame_share` of those screens show a real frame."""
    L = (cfg().get("visuals") or {})
    if L.get("enabled") is False:
        return []
    assets, E = plan.get("assets") or {}, []
    body = [(i, s) for i, s in enumerate(plan.get("screens") or [], 1) if isinstance(s, dict) and s.get("kind") != "end"]
    with_frame = 0
    for i, s in body:
        if frames_in(s, assets) or s.get("no_picture"):   # no_picture: planned with a frame, left out by the Engine (19 Dec)
            with_frame += 1
        elif drawn(s) < int(L.get("min_drawn", 3)):
            E.append(f"Screen {i} ({s.get('kind')}) is thin: no film frame and only {drawn(s)} drawn things. Give it a real frame "
                     f"(scene: \"backdrop\": \"<asset>\") or build the idea out (at least {int(L.get('min_drawn', 3))} things) (AGENT.md 5.10 #20).")
    need = float(L.get("min_frame_share", 0.5))
    if body and with_frame / len(body) < need:
        E.append(f"Only {with_frame} of {len(body)} screens show a real film frame; at least {need:.0%} (trailer frames, stills; a scene "
                 f"takes one as its backdrop) (AGENT.md 5.10 #20).")
    return E


# ---------------------------------------------------------------- calibration (Weekly run)

def measured():
    """Last measurement of every posted breakdown: reel id -> (share watched, skip rate, length)."""
    last = {}
    for f in sorted(glob.glob(str(ROOT / "data/metrics/*.jsonl"))):
        if os.path.basename(f).startswith("followers"):
            continue
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            last[r.get("reel_id")] = r
    out = {}
    for rid, r in last.items():
        raw = r.get("raw") or {}
        if r.get("seconds") and raw.get("ig_reels_avg_watch_time") is not None:
            out[rid] = {"share": raw["ig_reels_avg_watch_time"] / 1000 / float(r["seconds"]), "skip": (raw.get("reels_skip_rate") or 0) / 100,
                        "seconds": float(r["seconds"]), "series": r.get("series"), "views": r.get("views"), "r": r}
    return out


def plan_paths():
    return {os.path.basename(p)[:-5]: p for p in glob.glob(str(ROOT / "plans/**/*.json"), recursive=True)}


def calibrate(write=True):
    C = cfg()
    M, P = measured(), plan_paths()
    pts = []
    for rid, m in M.items():
        if m["series"] not in (C.get("series") or []) or rid not in P:
            continue
        plan = json.loads(open(P[rid], encoding="utf-8").read())
        C0 = dict(C, calibration={"a": 0, "b": 1})
        fc = forecast(plan, C0)
        pts.append((fc["raw"], m["share"], rid, fc["length"], m["seconds"]))
    if len(pts) < 5:
        return {"n": len(pts), "note": "too few measured reels"}
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    n = len(pts)
    mx, my = sum(xs) / n, sum(ys) / n
    vx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx if vx else 0.0
    b = max(0.0, b)
    a = my - b * mx
    pred = [a + b * x for x in xs]
    mae = sum(abs(p - y) for p, y in zip(pred, ys)) / n
    mae0 = sum(abs(my - y) for y in ys) / n          # just guessing the average
    vy = sum((y - my) ** 2 for y in ys)
    r = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (vx * vy) ** .5) if vx and vy else 0.0
    tl_err = sum(abs(p[3] - p[4]) for p in pts) / n
    res = {"a": round(a, 4), "b": round(b, 4), "n": n, "mae": round(mae, 4), "mae_guess_average": round(mae0, 4),
           "r": round(r, 3), "length_error_s": round(tl_err, 1), "fitted": dt.date.today().isoformat()}
    if write:
        txt = (ROOT / CFG_PATH).read_text(encoding="utf-8")
        block = "calibration:" + txt.split("calibration:", 1)[1]
        new = ("calibration:                 # measured = a + b x raw (fitted by --calibrate; n and the error are shown with every forecast)\n"
               f"  a: {res['a']}\n  b: {res['b']}\n  n: {n}\n  mae: {res['mae']}\n  fitted: \"{res['fitted']}\"\n"
               f"  r: {res['r']}                  # how well it ranks reels (1 = perfectly, 0 = not at all)\n"
               f"  mae_guess_average: {res['mae_guess_average']}  # the error of just guessing the average, to compare\n"
               f"  length_error_s: {res['length_error_s']}       # how far the predicted length was from the rendered length\n")
        (ROOT / CFG_PATH).write_text(txt.replace(block, new), encoding="utf-8")
        out = ROOT / "data/retention"
        out.mkdir(parents=True, exist_ok=True)
        rows = []
        for (raw, y, rid, L1, L2), p in zip(pts, pred):
            rows.append({"reel_id": rid, "predicted": round(p, 3), "actual": round(y, 3), "off": round(p - y, 3)})
        (out / "calibration.json").write_text(json.dumps({"fit": res, "reels": sorted(rows, key=lambda x: x["reel_id"])}, indent=1), encoding="utf-8")
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--calibrate" in sys.argv:
        res = calibrate(write="--dry" not in sys.argv)
        print(json.dumps(res))
        return
    for p in args:
        plan = json.loads(open(p, encoding="utf-8").read())
        fc = forecast(plan)
        print(f"{p}:")
        for line in summary(plan, fc):
            print("  " + line)
        for f in fc["fixes"]:
            print("  fix:", f)
        if "--json" in sys.argv:
            print(json.dumps({k: fc[k] for k in ("share", "raw", "length", "skip", "risky", "labels")}))


if __name__ == "__main__":
    main()
