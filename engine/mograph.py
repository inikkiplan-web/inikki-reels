"""The motion library of the Stage look (AGENT.md 5.8; templates/stage/library.js, catalogue templates/stage/library.json).

22 graphics grouped by what they do in the story (hooks, numbers, cast, time, quotes, comparisons, reveals, places,
chapters, endings, process, tension), each drawn in one of four finishes (glass, bold, line, print). This file:
  - checks a plan's library screens have what they need to draw (fields, list sizes, short labels)       check_screens
  - keeps breakdowns from looking alike: a library graphic rests for a few breakdowns, and the finish
    changes from the last breakdown that used the library (series card `library`)                       check_variety
  - suggests graphics for a line of the script, fresh ones first                                          purpose_for, suggest
  - writes the brief's line of fresh finishes and graphics                                                menu
No AI; same plan, same answer (CLAUDE.md rule 2).

    python -m engine.mograph "இந்த படம் 42 நாள்ல எடுத்தாங்க"      # what fits this line, fresh first
"""
import json
import re
import sys
from functools import lru_cache

from .settings import ROOT

CATALOGUE = ROOT / "templates" / "stage" / "library.json"
FINISHES = ("glass", "bold", "line", "print")
DEFAULTS = {"cooldown": 2, "finish_repeat": 1, "window": 6}


@lru_cache(maxsize=1)
def catalogue():
    with open(CATALOGUE, encoding="utf-8") as f:
        return json.load(f)


def kinds():
    return set(catalogue()["graphics"])


def fnv(s):
    """The same hash as templates/_shared/runtime.js hash() (FNV-1a over code points), so Python and the template agree."""
    h = 2166136261
    for c in str(s):
        h ^= ord(c)
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def default_finish(rid):
    return FINISHES[fnv(rid) % len(FINISHES)]


def finish_of(plan):
    """The finish a plan draws in: its own "finish", or the one its id picks (as library.js finishOf)."""
    f = plan.get("finish")
    return f if f in FINISHES else default_finish(plan.get("id") or plan.get("reel_id") or "")


def used(plan):
    """The library graphics a plan uses, in order, once each."""
    lib = kinds()
    return list(dict.fromkeys(s.get("kind") for s in plan.get("screens") or [] if s.get("kind") in lib))


def _words(t):
    return len(re.sub(r"[*{}\"'“”]", "", str(t or "")).split())


def _too_long(tag, field, text, limit):
    """[words, letters] (or a bare word count): the most a field may hold and still draw cleanly. One error or none."""
    words, letters = (limit, None) if isinstance(limit, int) else (limit[0], limit[1])
    t = re.sub(r"[*{}]", "", str(text or ""))
    if _words(t) > words:
        return [f"{tag}: '{t}' has more than {words} words; the rest belongs in the voice (AGENT.md 5.8)."]
    if letters and len(t) > letters:
        return [f"{tag}: '{t}' is {len(t)} letters; '{field}' holds {letters} at most so it stays big and clear (AGENT.md 5.8)."]
    return []


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_screens(plan):
    """What each library screen needs to draw (templates/stage/library.json). Errors in plain words."""
    G, E = catalogue()["graphics"], []
    if plan.get("finish") is not None and plan.get("finish") not in FINISHES:
        E.append(f"'finish' is one of {', '.join(FINISHES)} (the motion library's looks, AGENT.md 5.8); this plan says '{plan.get('finish')}'.")
    for n, s in enumerate(plan.get("screens") or [], 1):
        k = s.get("kind")
        if k not in G:
            continue
        g, tag = G[k], f"Screen {n} ({k})"
        if s.get("finish") is not None and s.get("finish") not in FINISHES:
            E.append(f"{tag}: 'finish' is one of {', '.join(FINISHES)}.")
        for f in g.get("needs", []):
            if s.get(f) in (None, "", [], {}):
                E.append(f"{tag}: '{f}' is missing. {g['does']}")
        for f in g.get("numbers", []):
            if s.get(f) is not None and not _num(s.get(f)):
                E.append(f"{tag}: '{f}' is a number, without words or units (put a unit in 'suffix').")
        for f, (lo, hi) in (g.get("range") or {}).items():
            if _num(s.get(f)) and not lo <= s[f] <= hi:
                E.append(f"{tag}: '{f}' is from {lo} to {hi}.")
        for f, mx in (g.get("words") or {}).items():
            if s.get(f):
                E += _too_long(tag, f, s[f], mx)
        for f, (lo, hi) in (g.get("lists") or {}).items():
            items = s.get(f) or []
            if not isinstance(items, list) or not lo <= len(items) <= hi:
                E.append(f"{tag}: {lo} to {hi} '{f}'" + (f", each {{{', '.join(g['item_needs'][f])}, cue}}" if f in g.get("item_needs", {}) else "") + ".")
                continue
            for x in items:
                if not isinstance(x, dict) or any(x.get(r) in (None, "") for r in g.get("item_needs", {}).get(f, [])):
                    E.append(f"{tag}: each of '{f}' needs {', '.join(g['item_needs'][f])} (and a cue on the word that names it).")
                    break
            for x in items:
                for kk, mx in (g.get("item_words", {}).get(f) or {}).items():
                    if isinstance(x, dict) and x.get(kk):
                        E += _too_long(tag, kk, x[kk], mx)
        for f, rules in (g.get("item_words_obj") or {}).items():
            o = s.get(f)
            if o is not None and not isinstance(o, dict):
                E.append(f"{tag}: '{f}' is an object ({', '.join(rules)}).")
                continue
            for kk, mx in rules.items():
                if isinstance(o, dict) and o.get(kk):
                    E += _too_long(tag, kk, o[kk], mx)
        # the few rules a list of fields cannot say
        if k == "then_now" and not all(isinstance(s.get(x), dict) and s[x].get("year") for x in ("left", "right")):
            E.append(f"{tag}: 'left' and 'right' each need a 'year' (and a 'label' and 'image' if there is one).")
        if k == "map_route":
            for x in s.get("stops") or []:
                if isinstance(x, dict) and not all(_num(x.get(a)) and 0 <= x[a] <= 1 for a in ("x", "y")):
                    E.append(f"{tag}: each stop's 'x' and 'y' place it on the drawn map, from 0 to 1.")
                    break
        if k == "spotlight_reveal" and s.get("spot") is not None:
            sp = s.get("spot") or {}
            if not all(_num(sp.get(a)) and 0 <= sp[a] <= 1 for a in ("x", "y")):
                E.append(f"{tag}: 'spot' is where the thing is in the still, {{x, y}} from 0 to 1.")
        if k in ("line_highlight", "redacted"):
            key = "mark" if k == "line_highlight" else "hide"
            word = re.sub(r"[^\w]", "", str(s.get(key) or "").lower())
            if word and word not in [re.sub(r"[^\w]", "", w.lower()) for w in str(s.get("text") or "").split()]:
                E.append(f"{tag}: '{key}' must be one word of the line itself ('{s.get(key)}' is not in '{s.get('text')}').")
        if k == "chapter_card" and s.get("of") is not None and not (isinstance(s.get("number"), int) and isinstance(s.get("of"), int) and 1 <= s["number"] <= s["of"] <= 8):
            E.append(f"{tag}: 'number' and 'of' are whole numbers, number from 1 to 'of' (8 at most).")
        if k == "spec_compare" and s.get("winner") not in (None, "left", "right"):
            E.append(f"{tag}: 'winner' is \"left\" or \"right\".")
        if k == "checklist":
            for x in s.get("items") or []:
                if isinstance(x, dict) and x.get("state", "yes") not in ("yes", "no", "wait"):
                    E.append(f"{tag}: an item's 'state' is yes, no or wait.")
                    break
        if k == "dialogue":
            for x in s.get("lines") or []:
                if isinstance(x, dict) and x.get("side") not in (None, "left", "right"):
                    E.append(f"{tag}: a line's 'side' is left or right.")
                    break
    mixed = {s.get("finish") for s in plan.get("screens") or [] if s.get("finish")}
    if len(mixed | ({plan["finish"]} if plan.get("finish") in FINISHES else set())) > 2:
        E.append("A reel keeps to one finish, two at most (a screen may change it once, for a reveal); this plan mixes "
                 + ", ".join(sorted(mixed)) + ".")
    return E


def settings(series):
    s = dict(DEFAULTS)
    s.update((series or {}).get("library") or {})
    return s


def recent(series, rid, n=None):
    """The last breakdowns in the Stage look before this one, newest first."""
    from .plancheck import recent_plans
    return recent_plans((series or {}).get("template") or "stage", rid, n or settings(series)["window"])


def resting(series, rid):
    """Library graphics still resting: {kind: the plan that used it}, from the last `cooldown` breakdowns."""
    cd, out = int(settings(series)["cooldown"]), {}
    for d in recent(series, rid, cd):
        for k in used(d):
            out.setdefault(k, d.get("id") or d.get("reel_id"))
    return out


def last_finishes(series, rid):
    """The finishes of the last breakdowns that used the library, newest first, as many as `finish_repeat`."""
    out = []
    for d in recent(series, rid):
        if used(d):
            out.append((finish_of(d), d.get("id") or d.get("reel_id")))
        if len(out) >= int(settings(series)["finish_repeat"]):
            break
    return out


def check_variety(plan, series, rid, at_make=False):
    """(errors, notes): a library graphic rests for `cooldown` breakdowns; the finish differs from the last breakdown(s) that
    used the library. While planning these are errors; at Make only notes (a planned reel is never held for variety)."""
    E, W = [], []
    mine = used(plan)
    if not mine or not (series or {}).get("library"):
        return E, W
    out = W if at_make else E
    rest = resting(series, rid)
    for k in mine:
        if k in rest:
            fresh = [x for x in suggest(rid, series, purpose=catalogue()["graphics"][k]["purpose"]) if x != k][:3]
            out.append(f"The '{k}' graphic was in {rest[k]}; library graphics rest for {settings(series)['cooldown']} breakdowns (AGENT.md 5.8)."
                       + (f" Fresh ones for the same job: {', '.join(fresh)}." if fresh else ""))
    me = finish_of(plan)
    for f, oid in last_finishes(series, rid):
        if f == me:
            free = [x for x in FINISHES if x not in {g for g, _ in last_finishes(series, rid)}]
            out.append(f"The '{me}' finish was {oid}'s; give this reel another \"finish\" ({', '.join(free)}) so it looks new (AGENT.md 5.8).")
            break
    return E, W


def purpose_for(text):
    """The story purposes a line of script points to, best first (keyword signals in the catalogue; digits mean numbers)."""
    t = " " + str(text or "").lower() + " "
    score = {}
    for p, sig in catalogue()["signals"].items():
        for w in sig:
            if (w.lower() in t) if re.search(r"[^\x00-\x7f]", w) else re.search(r"(?<![a-z])" + re.escape(w.lower()) + r"(?![a-z])", t):
                score[p] = score.get(p, 0) + 1
    if re.search(r"\d", t):
        score["numbers"] = score.get("numbers", 0) + 2
    if re.search(r"\b(19|20)\d\d\b", t):
        score["time"] = score.get("time", 0) + 2
    if re.search(r"\d+\s*%", t):
        score["numbers"] = score.get("numbers", 0) + 1
    return [p for p, _ in sorted(score.items(), key=lambda x: -x[1])]


def suggest(rid, series=None, purpose=None, text=None, n=3):
    """Library graphics for a purpose (or a line of script), resting ones last; the order is fixed by the reel id."""
    G = catalogue()["graphics"]
    want = [purpose] if purpose else (purpose_for(text) if text else [])
    rest = resting(series or {"library": {}}, rid) if rid else {}
    pool = sorted(G, key=lambda k: fnv(f"{rid}:{k}"))
    ranked = sorted(pool, key=lambda k: (k in rest, want.index(G[k]["purpose"]) if G[k]["purpose"] in want else len(want)))
    if want:
        ranked = [k for k in ranked if G[k]["purpose"] in want] or ranked
    return ranked[:n]


def menu(rid, series):
    """The brief's line: the finish to use and a fresh graphic for each story purpose."""
    if not (series or {}).get("library"):
        return ""
    G = catalogue()["graphics"]
    taken = {f for f, _ in last_finishes(series, rid)}
    free = [f for f in FINISHES if f not in taken] or list(FINISHES)
    fin = free[fnv(rid) % len(free)]
    rest = resting(series, rid)
    by = {}
    for k in sorted(G, key=lambda k: fnv(f"{rid}:{k}")):
        if k not in rest:
            by.setdefault(G[k]["purpose"], k)
    picks = ", ".join(f"{p} → {by[p]}" for p in catalogue()["purposes"] if p in by)
    line = f"Motion library (templates/stage/library.json): use \"finish\": \"{fin}\""
    if taken:
        line += f" (the last one was {', '.join(sorted(taken))})"
    line += f". Fresh graphics by story job: {picks}."
    if rest:
        line += f" Resting: {', '.join(sorted(rest))}."
    return line


def selftest():
    """The catalogue and library.js name the same graphics; every graphic has a known purpose."""
    js = (ROOT / "templates" / "stage" / "library.js").read_text(encoding="utf-8")
    drawn = set(re.findall(r"^    ([a-z_]+)\(env, s, i, T\) \{", js, re.M))
    cat = catalogue()
    bad = [k for k, g in cat["graphics"].items() if g.get("purpose") not in cat["purposes"]]
    return {"missing_in_js": sorted(kinds() - drawn), "missing_in_catalogue": sorted(drawn - kinds()), "unknown_purpose": bad,
            "finishes_match": list(cat["finishes"]) == list(FINISHES)}


if __name__ == "__main__":
    line = " ".join(sys.argv[1:])
    print("purposes:", ", ".join(purpose_for(line)) or "none found")
    print("graphics:", ", ".join(suggest("", text=line, n=5)))
