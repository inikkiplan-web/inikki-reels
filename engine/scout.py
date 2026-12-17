"""The breakdown scout (Breakdowns v3, AGENT.md 5.16). By code, no AI: each morning it lists the timely breakdown topics
for the Plan run, ranked, and puts them in the brief ("## Breakdown scout") and the Control Room.

Where topics come from (all settings or data already in the repository, plus one free public count):
- birthdays and anniversaries in the next days     niches/<niche>/knowledge/calendar.yaml  (dates, moving)
- films that turn 10, 15, 20, 25, 30 ... this year knowledge/film_bank.json (year)
- releases this week, in theatres or on OTT        knowledge/releases.yaml (confirmed first; tentative is marked)
- new trailers                                     data/trailers.json (a film not seen by the last scout is new)
- old films trending again                         Wikipedia's free daily page views (the last 3 days against the
                                                   month before), for the film bank's films; fails soft offline
- loved films not yet broken down                   knowledge/loved.yaml, a few each day, turned by the date
A film that already has a breakdown (engine/history.py) or is booked in a dated plan is left out.

Who it is for comes before the date (Boss, 14 Dec: today's topics were "quite irrelevant" apart from Madras Pattinam, a
film he loved and remembers). A loved film ranks first. A less-known film stays only when it connects: a loved star or
maker is in it (a release's note names them) or people are looking it up again; it is marked so the hook opens on that
name. A less-known film with nothing our audience knows is left out (listed under left_out, never picked).

    python -m engine.scout [--date YYYY-MM-DD] [--offline]   prints the list and writes data/out/scout.json"""
import argparse
import datetime as dt
import json
import random
import re
import statistics
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

from .settings import ENGINE, niche_dir

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "out" / "scout.json"
ROUND = (5, 10, 15, 20, 25, 30, 35, 40, 50)
# The rank of each topic type: the rarer and the more dated the reason, the higher (a birthday beats a weekly release).
WEIGHT = {"birthday": 90, "anniversary": 85, "new_trailer": 80, "ott_drop": 75, "new_release": 70,
          "trending_again": 65, "round_year": 55, "loved_pick": 45}
LOVED_BONUS, STAR_BONUS, NO_STAR = 40, 20, -10   # a loved film +40 (it beats any date); a loved star's birthday +20
CURRENT_BONUS, CURRENT, CURRENT_MAX = 10, ("new_release", "ott_drop", "new_trailer", "trending_again"), 1
# Boss, 16 Dec: hit reels first, loved films fill most days; once in a while one newer film (out in the last 90 days, a
# new trailer, or trending), the most recent first, ranked under the loved picks and made only at Gold 90 (gold.current)
LOVED_PICKS = 8                                    # loved films with no date, offered each day so the list never runs dry
RISK = ENGINE.get("originality_risk") or {}
UA = "inikki-reels-scout/1.0 (breakdown topics; no personal data)"


def _yaml(p):
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.exists() else {}


def _json(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _key(name):
    from .history import film_key
    return film_key(name)


def _risk(t, day):
    try:
        from . import origrisk
        return origrisk.topic_risk(t.get("topic", ""), t.get("film", ""), day.isoformat())
    except Exception:   # noqa: BLE001  fail soft
        return 0, []


def _loved():
    """(film keys, star names) from knowledge/loved.yaml (the same list the Gold check reads)."""
    try:
        from .gold import _loved as gl
        return gl()
    except Exception:   # noqa: BLE001  fail soft: no list, no change in rank
        return set(), []


def _stars_in(text, stars):
    """The loved names in a text, the longest first ("Vijay Sethupathi" is not "Vijay")."""
    low, out = str(text or "").lower(), []
    for s in sorted(stars, key=len, reverse=True):
        pat = r"(?<![a-z])" + re.escape(s.lower()) + r"(?![a-z])"
        if re.search(pat, low):
            out.append(s)
            low = re.sub(pat, " ", low)
    return out


def loved_picks(day, block, n=LOVED_PICKS):
    """Loved films with no breakdown yet, a different few each day (turned by the date, so the same day gives the same few)."""
    y = _yaml(niche_dir() / "knowledge" / "loved.yaml")
    names, seen = [], set()
    for x in y.get("films") or []:
        name = str(x).split("|")[0].strip()
        k = _key(name)
        if k and k not in seen and k not in block:
            seen.add(k)
            names.append(name)
    rng = random.Random(day.toordinal())
    return [{"type": "loved_pick", "topic": f, "film": f, "why": "a loved film with no breakdown yet; the film is not the "
             "topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: "
             "gold.stake), or take the next film"}
            for f in rng.sample(names, min(n, len(names)))]


def taken(today):
    """Film keys that already have a breakdown, or are booked in a dated plan from today on."""
    try:
        from . import history
        keys = set(history.done(today))
        keys |= {r["key"] for r in history.breakdowns() if r.get("where") == "day" and str(r.get("date")) >= today}
        return keys
    except Exception:   # noqa: BLE001  fail soft: an empty list never stops the scout
        return set()


def calendar_topics(day, days=4):
    cal = _yaml(niche_dir() / "knowledge" / "calendar.yaml")
    out = []
    for n in range(days + 1):
        d = day + dt.timedelta(days=n)
        for e in (cal.get("dates") or []) + (cal.get("moving") or []):
            on = str(e.get("date"))
            if on not in (d.strftime("%m-%d"), d.isoformat()):
                continue
            name = str(e.get("name", ""))
            low = name.lower()
            kind = "birthday" if "birthday" in low else "anniversary" if ("anniversary" in low or "years of" in low) else None
            if kind:
                out.append({"type": kind, "topic": name, "on": d.isoformat(), "in_days": n,
                            "why": "today" if n == 0 else f"in {n} day{'s' * (n > 1)} ({d.strftime('%a %d %b')})"})
    return out


def round_years(day):
    films = (_json(niche_dir() / "knowledge" / "film_bank.json", {}) or {}).get("films") or []
    out = []
    for f in films:
        try:
            age = day.year - int(f.get("year"))
        except (TypeError, ValueError):
            continue
        if age in ROUND:
            out.append({"type": "round_year", "topic": f["film"], "film": f["film"], "why": f"{age} years old this year ({f['year']})"})
    return out


def releases(day, back=90, ahead=7):
    rel = (_yaml(niche_dir() / "knowledge" / "releases.yaml").get("releases")) or []
    out = []
    for r in rel:
        try:
            d = dt.date.fromisoformat(str(r.get("date"))[:10])
        except ValueError:
            continue
        gap = (d - day).days
        if -back <= gap <= ahead:
            ott = "theatre" not in str(r.get("where", "theatres")).lower()
            sure = r.get("status") == "confirmed"
            when = "today" if gap == 0 else "tomorrow" if gap == 1 else "yesterday" if gap == -1 else f"in {gap} days" if gap > 0 else f"{-gap} days ago"
            out.append({"type": "ott_drop" if ott else "new_release", "topic": r["film"], "film": r["film"], "on": d.isoformat(),
                        "why": f"{'on ' + str(r.get('where')) if ott else 'in theatres'} {when}" + ("" if sure else " (date not confirmed)"),
                        "confirmed": sure, "in_days": gap, "note": str(r.get("note") or "")})
    return out


def new_trailers(seen):
    films = [t.get("film") for t in (_json(ROOT / "data" / "trailers.json", {}) or {}).get("trailers") or [] if t.get("kind") == "trailer"]
    films = list(dict.fromkeys(f for f in films if f))
    if seen is None:                     # the first run: nothing counts as new, everything is remembered
        return [], films
    return [{"type": "new_trailer", "topic": f, "film": f, "why": "trailer downloaded since the last scout"}
            for f in films if f not in seen], films


def _views(title, start, end, fetch):
    t = urllib.parse.quote(title.replace(" ", "_"), safe="")
    url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{t}/daily/"
           f"{start:%Y%m%d}00/{end:%Y%m%d}00")
    data = fetch(url)
    return [int(i.get("views", 0)) for i in (data or {}).get("items") or []]


def _fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:   # noqa: BLE001  a missing page or no network: no signal, never a failure
        return None


def trending(day, titles, fetch=_fetch, ratio=1.8, floor=300, limit=80):
    """Old films whose Wikipedia page views of the last 3 days are well above the month before.
    `titles` is the cache {film: wikipedia title or ""}; it is updated in place."""
    films = (_json(niche_dir() / "knowledge" / "film_bank.json", {}) or {}).get("films") or []
    start, end = day - dt.timedelta(days=33), day - dt.timedelta(days=1)
    out = []
    for f in films[:limit]:
        name, year = f.get("film"), f.get("year")
        if not name or titles.get(name) == "":
            continue
        tries = [titles[name]] if titles.get(name) else [f"{name} ({year} film)", f"{name} (film)", name]
        series = []
        for t in tries:
            series = _views(t, start, end, fetch)
            if series:
                titles[name] = t
                break
        if not series:
            titles.setdefault(name, "")
            continue
        recent, before = series[-3:], series[:-3]
        if len(before) < 10:
            continue
        base = max(statistics.median(before), 1)
        now = sum(recent) / len(recent)
        if now >= floor and now / base >= ratio:
            out.append({"type": "trending_again", "topic": name, "film": name, "score": round(now / base, 1),
                        "why": f"Wikipedia views {now / base:.1f}x the month before ({int(now)} a day)"})
    return sorted(out, key=lambda x: -x["score"])


def scout(date=None, offline=False, fetch=_fetch, save=True):
    day = dt.date.fromisoformat(str(date)[:10]) if date else dt.date.today()
    prev = _json(OUT, {})
    titles = dict(prev.get("wiki_titles") or {})
    tr, films_now = new_trailers(prev.get("trailers_seen"))
    found = calendar_topics(day) + releases(day) + tr + round_years(day)
    if not offline:
        found += trending(day, titles, fetch)
    block = taken(day.isoformat())
    found += loved_picks(day, block | {_key(t.get("film")) for t in found if t.get("film")})
    loved, stars = _loved()
    out, seen, skipped, left = [], set(), [], []
    for t in sorted(found, key=lambda t: abs(t.get("in_days") or 0)):   # the most recent newer film first
        k = _key(t.get("film") or t["topic"])
        if t.get("film") and k in block:
            continue
        if (t["type"], k) in seen:
            continue
        seen.add((t["type"], k))
        rank = WEIGHT.get(t["type"], 50) - 4 * max(0, t.get("in_days", 0) or 0) - (15 if t.get("confirmed") is False else 0)
        named = _stars_in(f"{t['topic']} {t.get('note', '')}", stars)
        if t.get("film") and k in loved:       # Boss, 14 Dec: a film our audience loves first; a date alone found obscure films
            rank += LOVED_BONUS
            if t["type"] != "loved_pick":
                t = {**t, "why": t["why"] + "; a loved film"}
        elif t.get("film") and named:          # a less-known film that connects: a loved star or maker is in it
            t = {**t, "less_known": True, "why": t["why"] + f"; less-known, connects through {named[0]}: open the hook on {named[0]}"}
        elif (t.get("film") and t["type"] in CURRENT and -90 <= (t.get("in_days") or 0) <= 3
              and (t.get("confirmed") is True or t["type"] in ("new_trailer", "trending_again"))   # a tentative date: Navoria
              and sum(1 for o in out if o.get("current")) < CURRENT_MAX):
            rank += CURRENT_BONUS - abs(min(0, t.get("in_days") or 0)) // 10
            t = {**t, "current": True, "why": t["why"] + "; a newer film: name it in the hook with one plain surprise "
                 "(Train padathula, oru nija train-e illa); set gold.now to its date; made only at Gold 90"}
        elif t.get("film") and t["type"] == "trending_again":
            rank += NO_STAR
            t = {**t, "less_known": True, "why": t["why"] + "; less-known: open the hook on why people are looking it up"}
        elif t.get("film"):                    # nothing our audience knows: never picked (Navoria, 14 Dec)
            left.append(t["topic"])
            continue
        elif named:                            # a loved star's birthday or anniversary
            rank += STAR_BONUS
            t = {**t, "why": t["why"] + f"; pick a loved film of {named[0]} with no breakdown yet"}
        else:
            rank += NO_STAR
        t = {k2: v for k2, v in t.items() if k2 != "note"}
        risk, why = _risk(t, day)              # Harish, 10 Dec: mainstream topics get flagged as unoriginal (AGENT.md 5.10 #22)
        if risk >= int(RISK.get("scout_skip_at", 45)):
            skipped.append(f"{t['topic']} (risk {risk}: {'; '.join(why)})")
            continue
        if risk >= int(RISK.get("scout_warn_at", 15)):
            t = {**t, "risk": risk, "why": t["why"] + f"; flag risk {risk}: rare frames only, never the star's iconic moment"}
            rank -= risk // 2
        out.append({**t, "rank": rank})
    best = max([t["rank"] for t in out if t["type"] == "loved_pick"] or [0])
    for t in out:                              # Boss, 16 Dec: a newer film comes in under the loved picks, never above
        if t.get("current") and best and t["rank"] >= best:
            t["rank"] = best - 1
    out.sort(key=lambda t: -t["rank"])
    res = {"date": day.isoformat(), "topics": out[:12], "trailers_seen": sorted(set(prev.get("trailers_seen") or []) | set(films_now)),
           "skipped_risk": skipped, "left_out": left, "wiki_titles": titles, "made": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
    if save:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


def brief_lines(date=None, n=10):
    """The brief's section: the day's topics, best first (read from the last scout; empty when there is none)."""
    res = _json(OUT, {})
    if not res.get("topics"):
        return []
    L = ["", f"## Breakdown scout ({res.get('date')}; by code: pick from here, best first. Loved films lead; a less-known "
              "film only as marked, its hook opening on the loved name; a newer film, at most 1, names itself and needs Gold 90)"]
    for t in res["topics"][:n]:
        L.append(f"- [{t['type']}] {t['topic']}: {t['why']}")
    if res.get("left_out"):
        L.append("- Left out, nothing our audience knows in them (never pick): " + ", ".join(res["left_out"][:8]))
    if res.get("skipped_risk"):
        L.append("- Skipped, too mainstream to stay original (AGENT.md 5.10 #22): " + "; ".join(res["skipped_risk"][:4]))
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    res = scout(a.date, a.offline)
    print(f"scout {res['date']}: {len(res['topics'])} topics")
    for t in res["topics"]:
        print(f"  {t['rank']:>3} [{t['type']}] {t['topic']}: {t['why']}")


if __name__ == "__main__":
    main()
