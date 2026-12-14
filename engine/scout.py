"""The breakdown scout (Breakdowns v3, AGENT.md 5.16). By code, no AI: each morning it lists the timely breakdown topics
for the Plan run, ranked, and puts them in the brief ("## Breakdown scout") and the Control Room.

Where topics come from (all settings or data already in the repository, plus one free public count):
- birthdays and anniversaries in the next days     niches/<niche>/knowledge/calendar.yaml  (dates, moving)
- films that turn 10, 15, 20, 25, 30 ... this year knowledge/film_bank.json (year)
- releases this week, in theatres or on OTT        knowledge/releases.yaml (confirmed first; tentative is marked)
- new trailers                                     data/trailers.json (a film not seen by the last scout is new)
- old films trending again                         Wikipedia's free daily page views (the last 3 days against the
                                                   month before), for the film bank's films; fails soft offline
A film that already has a breakdown (engine/history.py) or is booked in a dated plan is left out.

    python -m engine.scout [--date YYYY-MM-DD] [--offline]   prints the list and writes data/out/scout.json"""
import argparse
import datetime as dt
import json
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
          "trending_again": 65, "round_year": 55}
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


def releases(day, back=3, ahead=7):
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
                        "confirmed": sure, "in_days": gap})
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
    try:
        from .gold import _known_films
        loved = _known_films()
    except Exception:   # noqa: BLE001  fail soft: no list, no change in rank
        loved = set()
    out, seen, skipped = [], set(), []
    for t in found:
        k = _key(t.get("film") or t["topic"])
        if t.get("film") and k in block:
            continue
        if (t["type"], k) in seen:
            continue
        seen.add((t["type"], k))
        rank = WEIGHT.get(t["type"], 50) - 4 * max(0, t.get("in_days", 0) or 0) - (15 if t.get("confirmed") is False else 0)
        if t.get("film"):                      # Boss, 14 Dec: a film our audience loves first; a date alone found obscure films
            lv = _key(t["film"]) in loved
            rank += 25 if lv else -10
            t = {**t, "why": t["why"] + ("; a loved film" if lv else "; not on the loved list: only if a loved star leads it")}
        risk, why = _risk(t, day)              # Harish, 10 Dec: mainstream topics get flagged as unoriginal (AGENT.md 5.10 #22)
        if risk >= int(RISK.get("scout_skip_at", 45)):
            skipped.append(f"{t['topic']} (risk {risk}: {'; '.join(why)})")
            continue
        if risk >= int(RISK.get("scout_warn_at", 15)):
            t = {**t, "risk": risk, "why": t["why"] + f"; flag risk {risk}: rare frames only, never the star's iconic moment"}
            rank -= risk // 2
        out.append({**t, "rank": rank})
    out.sort(key=lambda t: -t["rank"])
    res = {"date": day.isoformat(), "topics": out[:12], "trailers_seen": sorted(set(prev.get("trailers_seen") or []) | set(films_now)),
           "skipped_risk": skipped, "wiki_titles": titles, "made": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
    if save:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


def brief_lines(date=None, n=8):
    """The brief's section: the day's topics, best first (read from the last scout; empty when there is none)."""
    res = _json(OUT, {})
    if not res.get("topics"):
        return []
    L = ["", f"## Breakdown scout ({res.get('date')}; by code: pick from here, each topic type at most twice a day)"]
    for t in res["topics"][:n]:
        L.append(f"- [{t['type']}] {t['topic']}: {t['why']}")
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
