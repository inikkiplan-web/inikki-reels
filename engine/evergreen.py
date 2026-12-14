"""Evergreen pitches for today (Boss, 13 Dec; AGENT.md 5.18): "as many formats as possible, something to pick in context
and relevance to today's date, news, cine events ... something unique each and every single time".

Pairs every format in niches/tamil-cinema/evergreen.yaml (and any new_formats the Plan run invented) with today's
scout topics (data/out/scout.json), today's calendar moments and the idea queue, then drops what we have used too
recently: the same format within format_gap_days, the same film within film_gap_days, and any film and format pair
ever planned before. It ranks what is left: a dated topic first (it also earns the Gold score's "now" points), then a
format we have used least, then the idea queue. Loved films lead here too (Boss, 14 Dec): the scout's loved films with no
date fill the "any day" formats, a pitch with no film asks for a loved one, and an idea on a film our audience does not
know drops down the list. No network, no keys.

    python -m engine.evergreen                 # today's pitches
    python -m engine.evergreen --date 2026-12-25
"""
import datetime as dt
import json
import re
import sys

from .settings import ROOT, load_yaml

FILE = "niches/tamil-cinema/evergreen.yaml"


def cfg():
    return load_yaml(FILE) if (ROOT / FILE).exists() else {}


def formats(C=None):
    C = C or cfg()
    out = dict(C.get("formats") or {})
    for k, v in (C.get("new_formats") or {}).items():
        if isinstance(v, dict) and v.get("graphic") and k not in out:
            out[k] = {**v, "new": True}
    return out


def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower()).strip()


def calendar_tags(day, C=None):
    """Today's fixed-date moments (new_year, pongal, year_end ...)."""
    C = C or cfg()
    cal = C.get("calendar") or {}
    md = day.strftime("%m-%d")
    tags = [v for k, v in cal.items() if k == md and isinstance(v, str)]
    for r in cal.get("ranges") or []:
        a, b = str(r.get("from")), str(r.get("to"))
        if (a <= md <= b) if a <= b else (md >= a or md <= b):     # a range may run over the new year
            tags.append(r.get("tag"))
    return [t for t in tags if t]


def history(day, horizon_days=400):
    """What we planned: [(date, film, format)] from plans/<date>/*.json before `day`."""
    out = []
    for d in sorted((ROOT / "plans").glob("20??-??-??")):
        try:
            when = dt.date.fromisoformat(d.name)
        except ValueError:
            continue
        if not (day - dt.timedelta(days=horizon_days) <= when < day):
            continue
        for f in d.glob("*.json"):
            try:
                p = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            g, lead = p.get("gold") or {}, p.get("lead") or {}
            film = g.get("film") or lead.get("film") or ((p.get("screens") or [{}])[0] or {}).get("film") or ""
            if not film:
                m = re.match(r"\d{4}-\d\d-\d\d-[a-z-]*?breakdown-([a-z0-9]+(?:-[a-z0-9]+)?)", str(p.get("id") or f.stem))
                film = m.group(1).replace("-", " ") if m else ""
            out.append((when, _norm(film), g.get("evergreen") or ""))
    return out


def topics(day):
    """Today's dated topics from the scout, when the scout ran for today or yesterday."""
    try:
        sc = json.loads((ROOT / "data" / "out" / "scout.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    try:
        made = dt.date.fromisoformat(str(sc.get("date"))[:10])
    except ValueError:
        made = None
    if made is not None and abs((day - made).days) > 1:
        return []
    return [t for t in sc.get("topics") or [] if isinstance(t, dict) and t.get("type")]


def pitches(day=None, C=None, hist=None, tops=None):
    """The ranked pitches for `day`: [{format, film, trigger, now, hook, payoff, graphic, why, score}]."""
    C = C or cfg()
    day = day or dt.date.today()
    R = C.get("rules") or {}
    fgap, filmgap = int(R.get("format_gap_days", 7)), int(R.get("film_gap_days", 21))
    hist = history(day) if hist is None else hist
    tops = topics(day) if tops is None else tops
    F = formats(C)
    used_pair = {(f, x) for _, f, x in hist if x}
    recent_film = {f for w, f, _ in hist if (day - w).days <= filmgap}
    recent_fmt = {x for w, _, x in hist if x and (day - w).days <= fgap}
    count_fmt = {}
    for _, _, x in hist:
        if x:
            count_fmt[x] = count_fmt.get(x, 0) + 1
    tags = calendar_tags(day, C)
    try:
        from .gold import _key, _loved
        loved = _loved()[0]
    except Exception:   # noqa: BLE001  fail soft: no list, no change in rank
        loved, _key = set(), _norm
    out = []

    def add(fmt, film, trigger, now, why, base, subject=""):
        if fmt not in F or fmt in recent_fmt:
            return
        nf = _norm(film)
        if nf and (nf in recent_film or (nf, fmt) in used_pair):
            return
        spec = F[fmt]
        score = base - 3 * count_fmt.get(fmt, 0) + (4 if spec.get("new") else 0)
        if film and loved and _key(film) not in loved and trigger == "idea":   # an idea on a film our audience does not know
            score -= 15
            why += "; not on the loved list: only if it connects through a loved name"
        elif not film:
            why += "; pick a loved film (knowledge/loved.yaml)"
        out.append({"format": fmt, "film": film, "subject": subject or film or trigger, "trigger": trigger, "now": now, "graphic": spec.get("graphic"),
                    "hook": spec.get("hook"), "payoff": spec.get("payoff"), "what": spec.get("what"),
                    "why": why, "score": round(score, 1)})

    # 1. today's dated topics: a birthday, a release, an OTT drop, an anniversary, a festival ...
    for t in tops:
        film = t.get("film") or ""                            # a birthday names a person, not a film
        now = {"type": t.get("type"), "on": t.get("on")} if t.get("on") else None
        pick = t["type"] == "loved_pick"                       # a loved film with no date: it fits the "any day" formats
        for fmt, spec in F.items():
            if t["type"] in (spec.get("fits") or []) or (pick and "any" in (spec.get("fits") or [])):
                add(fmt, film, t["type"], now, f"{t.get('topic')}: {t.get('why') or t['type']}",
                    (30 if pick else 60) + float(t.get("rank") or 0) / 5, subject=t.get("topic") or film)
    # 2. today's calendar moments (no film yet: the planner picks one that fits)
    for tag in tags:
        for fmt, spec in F.items():
            if tag in (spec.get("fits") or []):
                add(fmt, "", tag, None, f"today is {tag.replace('_', ' ')}", 50)
    # 3. the idea queue and the ideas the Plan run added
    for i, q in enumerate(list(C.get("ideas") or [])[::-1] + list(C.get("queue") or [])):
        if isinstance(q, dict) and q.get("format"):
            add(q["format"], q.get("film") or "", "idea", None, q.get("angle") or "from the idea list", 40 - i * .5)
    # 4. any format, for a day with nothing dated
    for fmt, spec in F.items():
        if "any" in (spec.get("fits") or []):
            add(fmt, "", "any", None, "fits any day", 20)
    out.sort(key=lambda p: -p["score"])
    # keep the list wide: one pitch per format, and at most two per topic or moment, taken in turns
    seen, per, best = set(), {}, []
    cap = int(R.get("per_topic", 2))
    for p in out:
        if p["format"] in seen or per.get(p["subject"], 0) >= cap:
            continue
        seen.add(p["format"])
        per[p["subject"]] = per.get(p["subject"], 0) + 1
        best.append(p)
    return best[: int(R.get("max_pitches", 8))]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    day = dt.date.today()
    if "--date" in argv:
        day = dt.date.fromisoformat(argv[argv.index("--date") + 1])
    ps = pitches(day)
    tags = calendar_tags(day)
    print(f"Evergreen pitches for {day}" + (f" ({', '.join(tags)})" if tags else "") + f": {len(formats())} formats")
    for n, p in enumerate(ps, 1):
        film = p["film"] or (p["subject"] if p["trigger"] not in ("any",) and p["subject"] != p["trigger"] else "(pick a film that fits)")
        print(f"{n}. {p['format']} · {film} · {p['trigger']}  [{p['graphic']}]")
        print(f"   hook: {p['hook']}   payoff: {p['payoff']}")
        print(f"   why: {p['why']}" + (f"   gold.now: {json.dumps(p['now'])}" if p["now"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
