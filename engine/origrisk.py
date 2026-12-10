"""Originality risk (Harish, 10 Dec; AGENT.md 5.10 #22). By code, no AI, no network.

The 10 Dec Padayappa breakdown was flagged "may not be original" while the other four of the day were not. Same look, our
own voice and music on all five; what differed: the most reposted star, in his birthday week, his most reposted film, and
YouTube's auto frames (the same pictures every thumbnail grabber gets) of that star's iconic moments. Instagram's matching
sees pictures that thousands of pages already posted. So every topic gets a risk out of 100 before the script is written:

  star (a name in knowledge/mainstream.yaml)  + film (a film in that list)  + hot week (its birthday or anniversary)
  + frames (YouTube auto frames, big-view videos, the star's face or an iconic moment, one frame on several screens)
  + story (the plan's own "originality.story": rare, known or everywhere)

At hold_at or more the topic is skipped (the scout leaves it out; the plan check refuses it, so Make, render and Post hold
it and a spare takes the slot). From amber_at the frames must be rare. Settings: config/engine.yaml `originality_risk`.

    python -m engine.origrisk plans/2026-12-10/x.json ...           the risk of plans
    python -m engine.origrisk --topic "Rajinikanth's birthday" --film Padayappa --date 2026-12-10   before writing one"""
import argparse
import datetime as dt
import json
import re
import sys

import yaml

from .settings import ENGINE, niche_dir

CFG = ENGINE.get("originality_risk") or {}
FRAME_RE = re.compile(r"^maxres[123]$")


def _yaml(name):
    try:
        return yaml.safe_load((niche_dir() / "knowledge" / name).read_text(encoding="utf-8")) or {}
    except Exception:   # noqa: BLE001  fail soft: no list means no star or film points
        return {}


def _key(name):
    k = re.sub(r"[^a-z0-9]+", " ", str(name or "").lower()).strip()
    return re.sub(r"^the ", "", k)


def stars_in(text):
    """The mainstream stars a text names."""
    out = []
    for name, pat in ((_yaml("mainstream.yaml").get("stars") or {}).items()):
        try:
            if re.search(str(pat), text, re.I):
                out.append(name)
        except re.error:
            if name.lower() in text.lower():
                out.append(name)
    return out


def _films():
    f = _yaml("mainstream.yaml").get("films") or {}
    return {_key(k): str(v or "") for k, v in (f.items() if isinstance(f, dict) else ((x, "") for x in f))}


def mainstream_film(film):
    return bool(film) and _key(film) in _films()


def film_star(film):
    """The star of a film on the list ("" when none)."""
    return _films().get(_key(film), "") if film else ""


def hot_events(date, text, film, days=None):
    """Birthdays and anniversaries within `days` of the date whose name names a star the text names, or the film."""
    days = int(CFG.get("hot_days", 4) if days is None else days)
    try:
        day = dt.date.fromisoformat(str(date)[:10])
    except ValueError:
        return []
    cal = _yaml("calendar.yaml")
    ours = set(stars_in(text))
    out = []
    for n in range(-days, days + 1):
        d = day + dt.timedelta(days=n)
        for e in (cal.get("dates") or []) + (cal.get("moving") or []):
            if str(e.get("date")) not in (d.strftime("%m-%d"), d.isoformat()):
                continue
            name = str(e.get("name", ""))
            if not re.search(r"birthday|anniversary|years of", name, re.I):
                continue
            if set(stars_in(name)) & ours or (film and _key(film) and _key(film) in _key(name)):
                out.append(f"{name} ({d.strftime('%d %b')})")
    return out


def topic_risk(text, film="", date=""):
    """The part known before any frame is picked: star, film and hot week. Returns (points, reasons)."""
    P = CFG.get("points") or {}
    pts, why = 0, []
    text = f"{text} {film_star(film)}"                  # Padayappa means Rajinikanth, even when the topic does not say it
    st = stars_in(f"{text} {film}")
    if st:
        pts += int(P.get("star", 20))
        why.append(f"{', '.join(st)}: one of the most reposted names")
    if mainstream_film(film):
        pts += int(P.get("film", 20))
        why.append(f"{film}: one of the most reposted films")
    hot = hot_events(date, f"{text} {film}", film) if date else []
    if hot:
        pts += int(P.get("hot", 25))
        why.append(f"hot week, every page posts it: {hot[0]}")
    return pts, why


def _plan_text(plan):
    lead = plan.get("lead") or {}
    bits = [str(lead.get(k) or "") for k in ("topic", "point", "film", "star", "insight")]
    bits += [str(v) for v in (plan.get("worth_it") or {}).values() if isinstance(v, str)]
    bits.append(str(plan.get("id") or ""))
    return " ".join(bits)


def _uses(plan):
    """How many screens show each asset."""
    n = {}
    for s in plan.get("screens") or []:
        for k in ("image", "backdrop", "bg"):
            v = s.get(k)
            if isinstance(v, str):
                n[v] = n.get(v, 0) + 1
    return n


def frame_risk(plan, mainstream, film=""):
    """Points for the film frames. Every frame counts a little; on a mainstream topic, big-view and iconic frames count more."""
    P = CFG.get("points") or {}
    iconic = re.compile(str(CFG.get("iconic_words") or r"$^"), re.I)
    uses = _uses(plan)
    pts, notes = 0, []
    for key, a in (plan.get("assets") or {}).items():
        if not isinstance(a, dict):
            continue
        f = a.get("fetch") if isinstance(a.get("fetch"), dict) else {}
        auto = bool(f.get("youtube")) and bool(FRAME_RE.match(str(f.get("frame") or "")))
        if not auto and not f.get("youtube") and "stills" not in str(a.get("src") or ""):
            continue                                   # our own drawing or a free photo: not a film frame
        p = int(P.get("frame", 2)) if auto else 1
        shows = str(a.get("shows") or "")
        if mainstream and int(a.get("views") or 0) >= int(CFG.get("views_hot", 1_000_000)):
            p += int(P.get("frame_views", 3))
            notes.append(f"{key}: from a video with {int(a['views']):,} views")
        if mainstream and not shows.strip():
            p += int(P.get("frame_iconic", 5))           # unseen is not safe: on a mainstream topic every frame says what it shows
            notes.append(f"{key}: no 'shows', so counted as a star frame")
        elif mainstream and (iconic.search(shows) or stars_in(shows) or (film and _key(film) in _key(shows))):
            p += int(P.get("frame_iconic", 5))
            notes.append(f"{key}: an iconic or star frame ({shows[:50]})")
        if uses.get(key, 0) >= 2:
            p += int(P.get("frame_reused", 2))
        pts += p
    return min(pts, int(P.get("frames_max", 30))), notes


def score(plan, date=None):
    """The plan's originality risk: {"risk", "topic", "frames", "story", "why", "frame_notes", "level"}."""
    rid = str(plan.get("id") or plan.get("reel_id") or "")
    date = date or rid[:10]
    from .history import film_of
    film = film_of(plan)
    text = _plan_text(plan)
    tp, why = topic_risk(text, film, date)
    fp, fnotes = frame_risk(plan, tp > 0, film)
    story = str((plan.get("originality") or {}).get("story") or "known").lower()
    sp = int(((CFG.get("points") or {}).get("story") or {}).get(story, 8))
    if sp >= 15:
        why.append("the story is told everywhere already")
    risk = min(100, tp + fp + sp)
    level = "red" if risk >= int(CFG.get("hold_at", 60)) else "amber" if risk >= int(CFG.get("amber_at", 40)) else "green"
    return {"risk": risk, "topic": tp, "frames": fp, "story": sp, "why": why, "frame_notes": fnotes, "level": level}


def check(plan, rid=None):
    """Plan-check errors (plain sentences). Empty outside the listed series, before `since` and for reference plans."""
    rid = str(rid or plan.get("id") or plan.get("reel_id") or "")
    if not CFG or plan.get("reference") or rid[:10] < str(CFG.get("since", "9999")):
        return []
    if str(plan.get("series") or "") not in (CFG.get("series") or []):
        return []
    r = score(plan, rid[:10])
    if r["level"] == "red":
        return [f"Originality risk {r['risk']}/100 (hold at {CFG.get('hold_at', 60)}): " + "; ".join(r["why"] + r["frame_notes"][:2])
                + ". Pages everywhere post this, and Instagram flags the copies. Skip this topic and take the next one from the "
                "scout (AGENT.md 5.10 #22)."]
    if r["level"] == "amber" and (r["frames"] > int(CFG.get("amber_frames_max", 12)) or r["frame_notes"]):
        return [f"Originality risk {r['risk']}/100: a mainstream topic needs rare frames. Frames score {r['frames']} (at most "
                f"{CFG.get('amber_frames_max', 12)}), " + ("; ".join(r["frame_notes"][:3]) or "too many auto frames or repeats")
                + ". Pick frames from small videos, never the star's iconic moment, each on one screen only (AGENT.md 5.10 #22)."]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plans", nargs="*")
    ap.add_argument("--topic", default="")
    ap.add_argument("--film", default="")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    if a.topic or a.film:
        pts, why = topic_risk(a.topic, a.film, a.date)
        skip = pts >= int(CFG.get("scout_skip_at", 45))
        print(f"Topic risk {pts}/45 before frames and story: " + ("; ".join(why) or "no mainstream mark")
              + (". SKIP: pick another topic." if skip else ". OK: pick rare frames."))
    for p in a.plans:
        plan = json.load(open(p, encoding="utf-8"))
        r = score(plan)
        print(f"{p.split('/')[-1]}: {r['risk']}/100 {r['level']} (topic {r['topic']}, frames {r['frames']}, story {r['story']}) "
              + "; ".join(r["why"] + r["frame_notes"]))
    sys.exit(0)


if __name__ == "__main__":
    main()
