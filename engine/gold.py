"""The Gold score (Boss, 13 Dec; AGENT.md 5.18). Plain code, no AI cost.

A breakdown plan gets a mark out of 100 before it is made, in four parts that follow what a viewer does:
  stop  25  will they stop scrolling?   a film they know and love, a dated reason today, a short hook that names it
  hold  30  will they stay?             the retention forecast (engine/retention.py) against the bar for its length
  keep  30  will they save, send, follow?   a screen worth a screenshot, one line to repeat, an ending about their life,
                                        what it means for the viewer's own day
  trust 15  is it true and is it ours?  sources on every screen, our own angle, one visual idea drawn for this film
A plan takes a slot only at `gate` (80); nothing posts under `floor` (70). The mark is checked by code from what is in
the plan, so it cannot be talked up; the self-graded "virality" lines stay in the plan as notes only (they bunched at
61-76 and did not track results: r 0.13 on 35 measured breakdowns). The Weekly run back-tests it against the measured
breakdown score (engine/bdscore.py) and shows how well it ranks reels, so it is never trusted more than it has earned.

    python -m engine.gold plans/2026-12-14/*.json     the mark, its parts and what to fix first
    python -m engine.gold --backtest                  the mark against what our posted breakdowns really did"""
import datetime as dt
import json
import re
import statistics
import sys
from pathlib import Path

from .settings import ROOT, load_yaml

CFG_PATH = "config/gold.yaml"
ITEM_KEYS = ("people", "events", "stops", "items", "nodes", "steps", "clues", "rows", "bars", "stats", "links", "layers",
             "lanes", "pins", "cards")


def cfg():
    return load_yaml(CFG_PATH) or {}


def _words(t):
    return [w for w in re.split(r"\s+", str(t or "").strip()) if w]


def _rid(plan):
    return str(plan.get("id") or plan.get("reel_id") or "")


def _day(plan):
    try:
        return dt.date.fromisoformat(_rid(plan)[:10])
    except ValueError:
        return None


def applies(plan, C=None):
    """Breakdown plans dated from `since`, not references or dropped plans."""
    C = C or cfg()
    return plan.get("series") in (C.get("series") or []) and _rid(plan)[:10] >= str(C.get("since", "9999")) \
        and not plan.get("reference") and not plan.get("dropped")


def _key(name):
    k = re.sub(r"[^a-z0-9]+", " ", str(name or "").lower()).strip()
    return re.sub(r"^the ", "", k)


def _loved():
    """(film keys, star names): the films our audience knows and loves (Boss, 14 Dec), niches/tamil-cinema/knowledge/loved.yaml."""
    y = load_yaml("niches/tamil-cinema/knowledge/loved.yaml") if (ROOT / "niches/tamil-cinema/knowledge/loved.yaml").exists() else {}
    films = {_key(v) for x in y.get("films") or [] for v in str(x).split("|")}
    return {f for f in films if f}, [str(x) for x in y.get("stars") or []]


def _known_films():
    """Films most of our audience knows and loves (14 Dec: this list only; a teaser's views made Navoria count as known)."""
    return _loved()[0]


def loved(plan, known=None):
    """True when the reel is about a loved film, or a new film of a loved star (a release, OTT drop or new trailer)."""
    films, stars = _loved()
    known = films if known is None else known
    if _key(_film(plan)) in known:
        return True
    g, lead = plan.get("gold") or {}, plan.get("lead") or {}
    now = g.get("now") if isinstance(g.get("now"), dict) else {}
    fresh = now.get("type") in ("new_release", "ott_drop", "new_trailer", "re_release", "sequel_news")
    if current(plan, now):
        return True
    text = " ".join(str(lead.get(k) or "") for k in ("topic", "point", "film")).lower()
    return bool(fresh and any(re.search(r"\b" + re.escape(st.lower()) + r"\b", text) for st in stars))


def current(plan, now=None):
    """Boss, 16 Dec: "it's really about making hit reels", so loved films fill most days, but "once in a while" a newer
    film or a trending one ("up to 3 to 6 months") comes in "to stay relevant", "provided that they are also of great
    quality". Such a film is one people are talking about, so it counts as known (the hook names it, like a loved film),
    and `gate` asks it for `stop.current.gate` (90). Our data: all five breakdowns on that week's films of 10-13 Dec
    (Scene, Train, Mr. Bhaarath, Love Bite, Thagappan) reached about 1,000 people."""
    c = (cfg().get("stop") or {}).get("current") or {}
    now = now if isinstance(now, dict) else ((plan.get("gold") or {}).get("now") or {})
    day = _day(plan)
    if not isinstance(now, dict) or now.get("type") not in (c.get("types") or []) or day is None:
        return False
    try:
        gap = (dt.date.fromisoformat(str(now.get("on"))[:10]) - day).days
    except ValueError:
        return False
    lo, hi = c.get("days") or [0, 0]
    return lo <= gap <= hi


def _film(plan):
    lead = plan.get("lead") or {}
    g = plan.get("gold") or {}
    return str(g.get("film") or lead.get("film") or (plan.get("screens") or [{}])[0].get("film") or "").strip()


# ---------------------------------------------------------------- the four parts
def part_stop(plan, C, known=None):
    S = C.get("stop") or {}
    pts, why, fix = 0.0, [], []
    g, lead, v3 = plan.get("gold") or {}, plan.get("lead") or {}, plan.get("v3") or {}
    lab = v3.get("labels") or {}
    # a dated reason to watch today
    now = g.get("now") if isinstance(g.get("now"), dict) else None
    day = _day(plan)
    ok_now = False
    if now and now.get("type") in (S.get("now_types") or []):
        try:
            on = dt.date.fromisoformat(str(now.get("on"))[:10])
            lo, hi = S.get("now_window_days") or [-14, 7]
            ok_now = day is None or lo <= (on - day).days <= hi    # a round year counts on its own date, like the rest
        except ValueError:
            ok_now = False
    elif not now and lab.get("topic_type") in (S.get("now_types") or []) and lead.get("why_now"):
        ok_now = True                                         # older plans: the label and the why-now line
    if ok_now:
        pts += S.get("now", 10)
        why.append("a dated reason to watch today")
    else:
        fix.append("Give it a dated reason to watch today (gold.now: a release, OTT drop, birthday, anniversary, round year, "
                   "trailer or trend from the scout, within 14 days)")
    # a film people know
    film = _film(plan).lower()
    if loved(plan, known):
        pts += S.get("known", 12)
        why.append("a film our audience knows and loves")
    else:
        fix.append("Pick a film our audience knows and loves (niches/tamil-cinema/knowledge/loved.yaml), or a loved star's new film")
    # the hook: short, names the film, a style that works for us
    first = next((s for s in plan.get("screens") or [] if isinstance(s, dict) and (s.get("voice_tg") or s.get("voice"))), {})
    n = len(_words(first.get("voice_tg") or first.get("voice")))
    h = 0.0
    if 0 < n <= int(S.get("hook_words", 9)):
        h += 3
    else:
        fix.append(f"Say the hook in {S.get('hook_words', 9)} words or fewer (it has {n})")
    cover = str((plan.get("package") or {}).get("cover") or "")
    if film and film.split()[0].lower() in cover.lower():
        h += 2
    if lab.get("hook_style") in (S.get("good_hooks") or []):
        h += 2
    pts += min(h, S.get("hook", 7))
    return round(pts, 1), why, fix


def part_hold(plan, C):
    from . import retention
    H = C.get("hold") or {}
    full = (C.get("parts") or {}).get("hold", 30)
    try:
        fc = retention.forecast(plan, retention.cfg())
    except Exception as e:   # noqa: BLE001  a plan the forecast cannot read earns nothing here
        return 0.0, [], [f"The retention forecast could not read the plan ({e})"]
    bar = retention.bar_for(fc["length"], retention.cfg())
    d = fc["share"] - bar
    mid = float(H.get("points_at_bar", full / 2))
    if d >= 0:
        pts = mid + (full - mid) * min(1.0, d / float(H.get("full_above_bar", .08)))
    else:
        pts = max(0.0, mid * (1 + d / float(H.get("zero_below_bar", .08))))
    why = [f"forecast {fc['share'] * 100:.0f}% watched at {fc['length']:.0f} s (bar {bar * 100:.0f}%)"]
    fix = [] if pts >= full - .5 else [f"Raise the forecast to {(bar + float(H.get('full_above_bar', .08))) * 100:.0f}%: "
                                         + "; ".join(fc.get("fixes", [])[:3])]
    return round(pts, 1), why, fix


def _items(s):
    for k in ITEM_KEYS:
        if isinstance(s.get(k), list):
            return len(s[k])
    if s.get("left") and s.get("right"):
        return 2
    return 0


def part_keep(plan, C):
    K = C.get("keep") or {}
    pts, why, fix = 0.0, [], []
    g, v3, lead = plan.get("gold") or {}, plan.get("v3") or {}, plan.get("lead") or {}
    screens = [s for s in plan.get("screens") or [] if isinstance(s, dict)]
    # a screen worth a screenshot
    keep = [s for s in screens if s.get("kind") in (K.get("keepable_kinds") or [])]
    best = max([_items(s) for s in keep] or [0])
    if keep and best >= int(K.get("keepable_items", 4)):
        pts += K.get("keepable", 10)
        why.append(f"a screen worth saving ({keep[0]['kind']}, {best} items)")
    elif keep:
        pts += K.get("keepable", 10) * .6
        fix.append(f"Make the {keep[0]['kind']} screen carry {K.get('keepable_items', 4)} or more items, so it is worth a screenshot")
    else:
        fix.append("Add one screen people would screenshot: a family tree, a map, a ranked list or a timeline of the facts")
    # one line to repeat
    tell = g.get("tell") or lead.get("point")
    tw = len(_words(tell))
    if tell and tw <= int(K.get("tell_words", 20)) + (0 if g.get("tell") else 5) and re.search(r"[0-9]|[A-Z][a-z]", str(tell)):
        pts += K.get("tell", 8)
        why.append("one line a viewer can repeat")
    else:
        fix.append(f"Write gold.tell: the one line a viewer repeats to a friend, {K.get('tell_words', 20)} words or fewer, with a name or a number")
    # an ending about their own life
    lab = v3.get("labels") or {}
    if lab.get("ending_type") in (K.get("good_endings") or []) or (v3.get("value") or {}).get("lesson"):
        pts += K.get("ending", 6)
        why.append("an ending about the viewer's own life")
    else:
        fix.append("End on the viewer's own life (ending_type relatable, or the value layer's lesson)")
    # what the viewer takes away (Boss, 14 Dec: not history; rules/value-layer.md)
    val = v3.get("value") or {}
    if val.get("context") and val.get("connect") and any(talks_to_viewer(s) for s in screens[1:-1]):
        pts += K.get("research", 6)
        why.append("what it means for the viewer's own day (context, connect, a line to them)")
    elif val:
        pts += K.get("research", 6) * .5
        fix.append("Turn the story to the viewer: v3.value context and connect, and one spoken line to them (neenga, namma)")
    else:
        fix.append("Add what it means for the viewer's own day (v3.value context, connect, lesson; rules/value-layer.md)")
    return round(pts, 1), why, fix


HERO = {"scene", "board", "climb", "track", "layers", "detail", "family_tree", "web", "map_route", "year_scrub", "chain"}


def part_trust(plan, C):
    T = C.get("trust") or {}
    pts, why, fix = 0.0, [], []
    lead, v3 = plan.get("lead") or {}, plan.get("v3") or {}
    screens = [s for s in plan.get("screens") or [] if isinstance(s, dict)]
    body = [s for s in screens if s.get("kind") not in ("end",)]
    srcs = lead.get("sources") or []
    unsourced = [i for i, s in enumerate(body, 1) if s.get("src") in (None, "", [])]
    if len(srcs) >= 2 and not unsourced:
        pts += T.get("sources", 5)
        why.append(f"{len(srcs)} sources, every screen sourced")
    elif len(srcs) >= 2:
        pts += T.get("sources", 5) * .6
        fix.append(f"Name a source on screens {', '.join(map(str, unsourced[:4]))}")
    else:
        fix.append("Use 2 or more sources (lead.sources)")
    story = ((plan.get("originality") or {}).get("story") or "").lower()
    if story == "rare" or lead.get("analysis"):
        pts += T.get("original", 5)
        why.append("our own angle")
    elif story == "known":
        pts += T.get("original", 5) * .6
        fix.append("Find the angle few pages have told (originality.story rare), or add our own analysis")
    else:
        fix.append("Our own angle: a story few pages have told, or our own analysis (lead.analysis)")
    if v3.get("signature") and any(s.get("kind") in HERO for s in screens):
        pts += T.get("hero", 5)
        why.append("a visual idea drawn for this film")
    else:
        fix.append("Carry the reel on one visual idea drawn for this film (v3.signature and a scene or illustrated graphic)")
    return round(pts, 1), why, fix


def score(plan, C=None, known=None):
    """{"total", "parts": {stop, hold, keep, trust}, "max", "why", "fixes" (weakest part first), "verdict"}."""
    C = C or cfg()
    P = C.get("parts") or {"stop": 25, "hold": 30, "keep": 30, "trust": 15}
    got = {"stop": part_stop(plan, C, known), "hold": part_hold(plan, C), "keep": part_keep(plan, C), "trust": part_trust(plan, C)}
    parts = {k: min(float(P[k]), v[0]) for k, v in got.items()}
    total = round(sum(parts.values()))
    short = sorted(P, key=lambda k: parts[k] - P[k])          # the part furthest from full first
    fixes = [f for k in short for f in got[k][2]]
    gate, floor = int(C.get("gate", 80)), int(C.get("floor", 70))
    verdict = "gold" if total >= gate else "rewrite" if total >= floor else "change the topic"
    return {"total": total, "parts": {k: round(v) for k, v in parts.items()}, "max": P, "why": [w for k in P for w in got[k][1]],
            "fixes": fixes[:5], "weakest": short[0], "verdict": verdict}


def names_subject(plan, screen):
    """True when a hook screen names the reel's film (any spelling on loved.yaml, in either subtitle) or a loved star."""
    y = load_yaml("niches/tamil-cinema/knowledge/loved.yaml") if (ROOT / "niches/tamil-cinema/knowledge/loved.yaml").exists() else {}
    fk = _key(_film(plan))
    names = {fk} | {_key(v) for x in y.get("films") or [] if fk in {_key(v) for v in str(x).split("|")} for v in str(x).split("|")}
    names.add(str((plan.get("gold") or {}).get("film_ta") or "").strip())
    words = _key(screen.get("voice_tg")).split()
    said = "".join(words) + " " + str(screen.get("voice") or "")
    return any(n and n.replace(" ", "") in said for n in names) or says_star(words, [str(x) for x in y.get("stars") or []])


TO_YOU = ("neeng", "unga", "ungal", "unakk", "unna", "namma", "naama", "namak", "நீங்க", "உங்க", "உனக்", "உன்ன", "நம்ம", "நாம",
          "நமக்")


def talks_to_viewer(screen):
    """True when a spoken line talks to the viewer (you, we, us), in either subtitle: the moment the story becomes theirs."""
    toks = [t.strip(".,!?:;'\"-") for t in f"{_key(screen.get('voice_tg'))} {screen.get('voice') or ''}".split()]
    return any(t in ("nee", "un", "நீ") or t.startswith(TO_YOU) for t in toks)


def opens_on_known(screen):
    """A less-known film's hook (Boss, 14 Dec): it opens on what the viewer already knows (a loved film or star) or on their
    own life, never on a name or a riddle they have not heard of."""
    films, stars = _loved()
    words = _key(screen.get("voice_tg")).split()
    said = "".join(words)
    return (any(len(k) >= 5 and k.replace(" ", "") in said for k in films) or says_star(words, stars)
            or talks_to_viewer(screen))


def says_star(words, stars):
    """True when a spoken word starts with a loved star's name (MGR-um, Sivaji-yum, Rajini-yoda)."""
    star = {w for n in stars for w in _key(n).replace("-", " ").split() if len(w) >= 3} - {"kumar", "mani", "ravi", "mohan"}
    return any(w.startswith(tuple(star)) for w in words)


def musts(plan, C=None):
    """The rules no score can buy (Boss, 14 Dec): a hook that fits the film (a loved film named; a less-known one opened on
    what the viewer knows), a first picture that shows what the hook says, every spoken word in Tamil letters (our own
    voice skips English letters), the story connected to the viewer's own life, and a takeaway said in a full line."""
    C = C or cfg()
    M = C.get("musts") or {}
    if not applies(plan, C) or _rid(plan)[:10] < str(M.get("since", "9999")):
        return []
    E = []
    voiced = [(i, s) for i, s in enumerate(plan.get("screens") or [], 1) if isinstance(s, dict) and s.get("voice")]
    if voiced and loved(plan) and not names_subject(plan, voiced[0][1]):
        E.append(f"{_film(plan)} is a film people love: name it or its star in the hook, so the subject is clear from the "
                 "first line. Say the surprising fact plainly.")
    elif voiced and not loved(plan) and not opens_on_known(voiced[0][1]):
        E.append(f"{_film(plan) or 'This film'} is not on the loved list, so its name means nothing in the first second. "
                 "Open on what the viewer knows: a loved star or film (knowledge/loved.yaml) or their own life (neenga, "
                 "namma), then bring in the film. Never a riddle about a name or a code they have not heard of.")
    first = next((s for s in plan.get("screens") or [] if isinstance(s, dict)), {})
    assets = plan.get("assets") or {}
    for k in ("image", "backdrop", "bg"):
        shows = str((assets.get(first.get(k)) or {}).get("shows") or "") if isinstance(first.get(k), str) else ""
        if re.search(str(M.get("side_words") or r"side (character|scene)"), shows, re.I):
            E.append(f"The first picture shows a side character ({shows[:60]}). It must show what the hook says: the place, "
                     "the moment or the person named (wide or medium, never the star's famous close-up, 5.10 #21-22), or "
                     "open on a screen we draw.")
    from .tamil_english import english_words
    try:
        says = set(load_yaml("niches/tamil-cinema/knowledge/pronunciations.yaml") or {})
    except Exception:   # noqa: BLE001
        says = set()
    for i, sc in voiced:
        t = str(sc["voice"])
        for k in says:
            t = t.replace(str(k), "")
        eng = english_words(t)
        if eng:
            E.append(f"Screen {i}: '{' '.join(eng[:4])}' is in English letters, and our voice skips English letters. "
                     "Write every spoken word in Tamil letters (flop -> ஃப்ளாப், NPC -> என்பிசி).")
    if _rid(plan)[:10] >= str(M.get("hit_since", "9999")):
        E += hit(plan, voiced, M)
    if _rid(plan)[:10] >= str(M.get("story_since", "9999")):
        E += story(plan, voiced, M)
    elif (plan.get("v3") or {}).get("value") and not any(talks_to_viewer(s) for _, s in voiced[1:-1]):
        E.append("Connect the story to the viewer before the takeaway: one spoken line, between the hook and the end, that "
                 "says what this means for their own day (neenga, namma). Not history for its own sake: why it is told to "
                 "them, as an epic is told for what people take from it (Boss, 14 Dec).")
    end = voiced[-1][1]["voice"] if voiced else ""
    lo, hi = M.get("lesson_words") or [5, 12]
    if voiced and not lo <= len(_words(end)) <= hi:
        E.append(f"The last line is the takeaway for the viewer's own life: one plain, full sentence of {lo} to {hi} words "
                 "that follows from the story (not a slogan).")
    return E


def _first_sentence(text):
    m = re.match(r"\s*([^.?!]*[.?!]?)", str(text or ""))
    return m.group(1).strip() if m else ""


def hit(plan, voiced, M=None):
    """Boss, 17 Dec (the Vishwaroopam reel, "definitely not a 90 above reel"; "we are trying to achieve viral reels for
    every single reel"). The Gold score checks that a plan is complete; on our 40 measured breakdowns it no longer ranks
    them (back-test r 0.02 on 17 Dec), and every plan now scores 90-94. What it never asked: does line 1 make sense in one
    hearing, is the surprise news to a fan, and does it touch something fans love? Three musts from 18 Dec:
    1. line 1 opens on a plain claim, never a bare question (all 17 reels that reached about 1,000 people did; three
       17 Dec reels opened on a riddle like "Vishwaroopam, theatre-ukku oru naal munnaadi enga vara irundhuchu?");
    2. gold.stake: what fans already hold dear that the surprise flips (a star, a character, a scene, a song, a line, or a
       film everyone is talking about this week), said in line 1 (hits: Dhanush was Rajan, Velu Naicker was real, the
       Raghavan that was not written for Kamal; misses: a book in a hand, an award count, a release-day dispute);
    3. viewer_test: a fresh reader who sees only line 1, the cover and gold.tell, beside our real hooks and how many people
       each reached, says it is clear, news to fans, changes how they see what they love, and sits with the hits."""
    M = M or {}
    E, g = [], plan.get("gold") or {}
    if not voiced:
        return E
    first = voiced[0][1]
    one = _first_sentence(first.get("voice_tg") or first.get("voice"))
    if one.endswith("?"):
        E.append(f"Line 1 opens on a question ('{one}'): a scroller hears a riddle and leaves. Open on the surprise as a "
                 "plain claim about a name they love, then hold back only the name or the reason (hooks.md, 17 Dec): "
                 "'Kamal, Vishwaroopam-a theatre-ukku munnaadiye veettu TV-la release panna paathaaru.'")
    st = g.get("stake") if isinstance(g.get("stake"), dict) else {}
    kinds = M.get("stake_kinds") or ["star", "character", "scene", "song", "line", "buzz"]
    if st.get("kind") not in kinds or not str(st.get("name") or "").strip():
        E.append("Name gold.stake: what fans already love that this surprise flips, {\"kind\": " + "|".join(kinds)
                 + ", \"name\": \"Raghavan\"}. A business deal, an award count, a budget or a small prop is no stake: "
                 "find another surprise in this film, or take the next film.")
    else:
        said = f"{_key(first.get('voice_tg'))} {first.get('voice') or ''}".lower()
        name = str(st["name"]).lower()
        ta = str(st.get("name_ta") or "")
        parts = [w for w in re.findall(r"[a-z]{3,}", name)]
        if not ((parts and any(w[:5] in said for w in parts)) or (ta and ta in said)):
            E.append(f"Line 1 never says the stake ({st['name']}): the thing fans love must be heard in the first "
                     "second, then the surprise about it.")
    vt = plan.get("viewer_test") if isinstance(plan.get("viewer_test"), dict) else {}
    bad = []
    if str(vt.get("verdict")).lower() != "hit":
        bad.append("its verdict is not hit")
    if str(vt.get("group")) != "1000":
        bad.append("it sits with the reels that reached about 150 people")
    if vt.get("fans_know") is not False:
        bad.append("fans may already know it")
    if not str(vt.get("about") or "").strip() or "unclear" in str(vt.get("about")).lower():
        bad.append("the reader could not say what it is about")
    if not str(vt.get("changes") or "").strip() or str(vt.get("changes")).strip().lower() in ("nothing", "none", "-"):
        bad.append("it changes nothing fans see")
    if not vt:
        E.append("Run the viewer test before writing the script: `python -m engine.gold --viewer-test <plan>` prints the "
                 "prompt; give it to a fresh reader (the Agent tool) and paste its answer as viewer_test (runs/plan.md).")
    elif bad:
        E.append("The viewer test says this is not a hit (" + "; ".join(bad) + (f"; its fix: {vt['fix']}" if vt.get("fix") else "")
                 + "). Rewrite line 1 once and test again; a second miss means the next topic.")
    return E


def viewer_prompt(plan, n=6):
    """The fresh reader's prompt: line 1, the cover and the tell beside our real hooks with how many people each reached
    (data/out/breakdowns.json, the best and the worst by reach). It sees nothing else, like a scroller."""
    from . import retention
    try:
        res = json.loads((ROOT / "data" / "out" / "breakdowns.json").read_text(encoding="utf-8")).get("reels") or []
    except (OSError, ValueError):
        res = []
    P, rows = retention.plan_paths(), []
    for r in res:
        if r.get("reel_id") == _rid(plan):
            continue
        try:
            q = json.loads(Path(P[r["reel_id"]]).read_text(encoding="utf-8"))
        except (KeyError, OSError, ValueError, TypeError):
            continue
        v = next((x for x in q.get("screens") or [] if isinstance(x, dict) and (x.get("voice_tg") or x.get("voice"))), {})
        if v:
            rows.append((int(r.get("reach") or 0), v.get("voice_tg") or v.get("voice")))
    rows.sort(key=lambda x: -x[0])
    pick = rows[:n] + rows[-n:] if len(rows) > 2 * n else rows
    first = next((x for x in plan.get("screens") or [] if isinstance(x, dict) and (x.get("voice_tg") or x.get("voice"))), {})
    g = plan.get("gold") or {}
    L = ["You are a Tamil cinema fan scrolling Instagram reels. You hear the first line of a reel once. You know nothing",
         "else about it. Judge it the way you would decide to keep watching or swipe. Be strict: most reels get swiped.",
         "", "Real first lines from this page, and how many people each reel reached:"]
    L += [f"- {reach} people: {line}" for reach, line in pick]
    L += ["", "The new reel:",
          f"- First line (spoken in Tamil): {first.get('voice') or ''}",
          f"- Same line in Tanglish: {first.get('voice_tg') or ''}",
          f"- Cover title: {(plan.get('package') or {}).get('cover') or (first.get('film') or '')} {first.get('type') or ''}".rstrip(),
          f"- What the reel reveals by the end: {g.get('tell') or (plan.get('lead') or {}).get('point') or ''}", "",
          "Answer with only this JSON, no other text:",
          '{"about": "what this reel is about, in 5 words, from the first line alone, or unclear",',
          ' "fans_know": true or false (would most Tamil fans of this film already know what it reveals?),',
          ' "changes": "what a fan now sees differently about a star, character, scene, song or line they love, or nothing",',
          ' "group": "1000" or "150" (which group of real first lines above it belongs with),',
          ' "verdict": "hit" only if about is clear, fans_know is false, changes is something and group is 1000, else "miss",',
          ' "fix": "if miss, the one change that would make it a hit, else empty"}']
    return "\n".join(L)


def _stems(text, drop=()):
    """Word starts (5 letters) of the longer words in a text, film-name words left out: enough to see one word inside another."""
    return {w[:5] for w in re.findall(r"[a-z]{4,}", str(text or "").lower()) if w[:5] not in drop}


def story(plan, voiced, M=None):
    M = M or {}
    """Boss, 15 Dec (the 15 Dec reels lost most viewers by the middle): the hook asks and only the payoff answers, so the
    hook never says the answer (v3.answer); nothing comes after the answer but the end card; and the story stays on the
    film until then: a line to the viewer only in the hook, on the payoff screen or on the end card."""
    v3, E = plan.get("v3") or {}, []
    screens = [s for s in plan.get("screens") or [] if isinstance(s, dict)]
    film = _stems(_film(plan)) | _stems((plan.get("gold") or {}).get("film"))
    ans = _stems(v3.get("answer"), film)
    if not ans:
        E.append("Name the answer in v3.answer: the 1-3 words the payoff reveals (Tanglish and English), so the check can "
                 "keep them out of the hook (hooks.md: the hook asks, the payoff answers).")
    else:
        from .retention import _texts
        first, on = (screens[0] if screens else {}), []
        _texts({k: v for k, v in first.items() if k not in ("voice", "sfx", "src")}, on)
        hook = f"{' '.join(on)} {first.get('voice_tg') or ''} {(plan.get('package') or {}).get('cover') or ''}".lower()
        said = sorted(a for a in ans if a in hook)
        if said:
            E.append(f"The hook already says the answer ({', '.join(said)}): a viewer who has it swipes away. Line 1 and the "
                     "title ask; only the payoff screen answers (hooks.md, 15 Dec).")
    pay = v3.get("payoff") if isinstance(v3.get("payoff"), dict) else {}
    pay_i = pay.get("screen") if isinstance(pay.get("screen"), int) else None
    end_i = next((i for i, s in enumerate(screens, 1) if s.get("kind") == "end"), len(screens) + 1)
    after = int(M.get("after_payoff", 1))
    if pay_i and end_i - 1 - pay_i > after:
        E.append(f"The payoff is screen {pay_i}, but {end_i - 1 - pay_i} screens follow it before the end card: people "
                 f"leave once they have the answer. Put the payoff last before the end card (at most {after} short screen "
                 "after it), and say the takeaway with it (rules/value-layer.md).")
    for i, s in voiced:
        if talks_to_viewer(s) and i not in (1, pay_i, end_i):
            E.append(f"Screen {i} turns to the viewer (neenga, namma) in the middle of the story: the film stops and people "
                     "leave. Keep the story on the film; a line to the viewer goes in the hook, on the payoff screen or on the end card.")
    if v3.get("value") and not any(talks_to_viewer(s) for i, s in voiced if i in (pay_i, end_i)):
        E.append("Say what it means for the viewer's own day on the payoff screen or the end card (neenga, namma): the "
                 "takeaway lands with the answer (Boss, 14 Dec).")
    return E


def gate(plan, C=None):
    """The plan check's refusal (engine/plancheck.py): a breakdown dated from `since` under the gate. Returns (E, W)."""
    C = C or cfg()
    if not applies(plan, C):
        return [], []
    r = score(plan, C)
    must = musts(plan, C)
    line = (f"Gold score {r['total']}/100 (stop {r['parts']['stop']}/{r['max']['stop']}, hold {r['parts']['hold']}/{r['max']['hold']}, "
            f"keep {r['parts']['keep']}/{r['max']['keep']}, trust {r['parts']['trust']}/{r['max']['trust']})")
    if must:
        return must, [f"{line}, but the rules above come first."]
    bar = int(((C.get("stop") or {}).get("current") or {}).get("gate", 90))
    if current(plan) and _key(_film(plan)) not in _loved()[0] and r["total"] < bar:
        return [f"{line} is under {bar}: a newer film comes in only at great quality (Boss, 16 Dec), otherwise take a "
                f"loved film. Rewrite the {r['weakest']} part first: " + "; ".join(r["fixes"][:3]) + "."], []
    if r["total"] < int(C.get("gate", 80)):
        return [f"{line} is under {C.get('gate', 80)} (AGENT.md 5.18). Rewrite the {r['weakest']} part first: "
                + "; ".join(r["fixes"][:3]) + "."], []
    return [], [line + "."]


def floor_ok(plan, C=None):
    """Post time (engine/post.py): may this plan's reel go out? (ok, mark). Only breakdowns are marked; under `floor` never posts."""
    C = C or cfg()
    if plan.get("series") not in (C.get("series") or []) or plan.get("reference"):
        return True, None
    r = score(plan, C)
    return r["total"] >= int(C.get("floor", 70)) and not musts(plan, C), r["total"]


# ---------------------------------------------------------------- the back-test (Weekly run)
def backtest():
    """The mark against the measured breakdown score on every posted breakdown we have the plan for."""
    from . import retention
    res = json.loads((ROOT / "data" / "out" / "breakdowns.json").read_text(encoding="utf-8"))
    P = retention.plan_paths()
    C, known, rows = cfg(), _known_films(), []
    for r in res.get("reels") or []:
        p = P.get(r["reel_id"])
        if not p:
            continue
        try:
            plan = json.loads(Path(p).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        g = score(plan, C, known)
        vir = (plan.get("virality") or {}).get("total_100")
        rows.append({"reel_id": r["reel_id"], "gold": g["total"], "parts": g["parts"], "measured": r["score"], "views": r["views"],
                     "share": r["share"], "self_grade": vir, "slot": str(r.get("posted", ""))[11:16]})

    def corr(a, b):
        if len(a) < 3 or statistics.pstdev(a) == 0 or statistics.pstdev(b) == 0:
            return None
        ma, mb = statistics.mean(a), statistics.mean(b)
        return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) * statistics.pstdev(a) * statistics.pstdev(b)), 2)
    g = [x["gold"] for x in rows]
    m = [x["measured"] for x in rows]
    sv = [(x["self_grade"], x["measured"]) for x in rows if x["self_grade"]]
    top = sorted(rows, key=lambda x: -x["measured"])
    q = max(1, len(rows) // 4)
    out = {"n": len(rows), "r_gold": corr(g, m), "r_self_grade": corr([a for a, _ in sv], [b for _, b in sv]) if sv else None,
           "gold_top_quarter": round(statistics.mean(x["gold"] for x in top[:q]), 1) if rows else None,
           "gold_bottom_quarter": round(statistics.mean(x["gold"] for x in top[-q:]), 1) if rows else None,
           "measured_if_gold_70": round(statistics.mean([x["measured"] for x in rows if x["gold"] >= 70] or [0]), 1),
           "measured_if_under_70": round(statistics.mean([x["measured"] for x in rows if x["gold"] < 70] or [0]), 1),
           "n_gold_70": sum(1 for x in rows if x["gold"] >= 70), "rows": rows}
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "--viewer-test":                # all of today's hooks in one prompt: one fresh reader, one call
        files = argv[1:]
        if len(files) > 1:
            print(f"Below are {len(files)} separate reels. Judge each one on its own, as if it were the only one, and answer "
                  "with one line per reel: its id, then its JSON. Nothing else.\n")
        for f in files:
            plan = json.loads(Path(f).read_text(encoding="utf-8"))
            if len(files) > 1:
                print(f"=== {_rid(plan)}")
            print(viewer_prompt(plan) + "\n")
        return 0
    if argv and argv[0] == "--backtest":
        b = backtest()
        print(f"Gold score back-test on {b['n']} measured breakdowns: ranks them r {b['r_gold']} "
              f"(the self-graded virality lines: r {b['r_self_grade']}).")
        print(f"  measured score when gold >= 70: {b['measured_if_gold_70']} ({b['n_gold_70']} reels); under 70: {b['measured_if_under_70']}")
        print(f"  gold of our best quarter: {b['gold_top_quarter']}; of our worst quarter: {b['gold_bottom_quarter']}")
        for x in sorted(b["rows"], key=lambda x: -x["gold"])[:40]:
            print(f"  gold {x['gold']:>3}  measured {x['measured']:>3}  self {x['self_grade'] or '-':>3}  {x['slot']}  {x['reel_id']}")
        return 0
    C, known = cfg(), _known_films()
    for f in argv:
        plan = json.loads(Path(f).read_text(encoding="utf-8"))
        r = score(plan, C, known)
        P = r["max"]
        print(f"{r['total']:>3}/100  {r['verdict'].upper():<16} {Path(f).name}")
        print("       " + "  ".join(f"{k} {r['parts'][k]}/{P[k]}" for k in P))
        for w in musts(plan, C):
            print("       must: " + w)
        for w in r["fixes"][:3]:
            print("       fix: " + w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
