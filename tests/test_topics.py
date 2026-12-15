"""Topics our audience cares about (Boss, 14 Dec): loved films first, a less-known film only when it connects through a
loved name, and nothing our audience does not know. No keys, no network."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine import evergreen as EV  # noqa: E402
from engine import scout  # noqa: E402
from engine.gold import _key, _loved  # noqa: E402


def _fake(found):
    """Run the scout on these topics only (the real loved list and done films)."""
    keep = (scout.calendar_topics, scout.releases, scout.round_years, scout.new_trailers)
    scout.calendar_topics = lambda day, days=4: [t for t in found if t["type"] in ("birthday", "anniversary")]
    scout.releases = lambda day, back=3, ahead=7: [t for t in found if t["type"] in ("new_release", "ott_drop")]
    scout.round_years = lambda day: []
    scout.new_trailers = lambda seen: ([], [])
    try:
        return scout.scout("2026-12-15", offline=True, save=False)
    finally:
        scout.calendar_topics, scout.releases, scout.round_years, scout.new_trailers = keep


def test_loved_first_unknown_left_out_less_known_marked():
    res = _fake([
        # an unknown film with a debut cast, like Navoria on 14 Dec (a made-up name: Navoria itself is now a done film,
        # so the scout skips it before judging it)
        {"type": "new_release", "topic": "Velliyani", "film": "Velliyani", "why": "in theatres today", "in_days": 0, "note": "debut cast"},
        {"type": "new_release", "topic": "Kaatru Veli", "film": "Kaatru Veli", "why": "in theatres today", "in_days": 0,
         "note": "Mysskin, Vijay Sethupathi"},
        {"type": "birthday", "topic": "Rajinikanth's birthday", "on": "2026-12-15", "why": "today", "in_days": 0},
    ])
    tops = res["topics"]
    names = [t["topic"] for t in tops]
    assert "Velliyani" not in names and "Velliyani" in res["left_out"], res["left_out"]
    train = next(t for t in tops if t["topic"] == "Kaatru Veli")
    assert train["less_known"] and "Vijay Sethupathi" in train["why"], train
    assert "note" not in train
    loved = _loved()[0]
    picks = [t for t in tops if t["type"] == "loved_pick"]
    assert len(picks) >= 5 and all(_key(t["film"]) in loved for t in picks)
    assert all(t["rank"] > train["rank"] for t in picks if not t.get("risk")), "a loved film beats a less-known one"
    bday = next(t for t in tops if t["type"] == "birthday")
    assert "loved film of Rajinikanth" in bday["why"]
    assert [t["rank"] for t in tops] == sorted((t["rank"] for t in tops), reverse=True)
    assert any("Left out" in line for line in _brief(res))


def _brief(res):
    keep = scout._json
    scout._json = lambda p, d: res
    try:
        return scout.brief_lines()
    finally:
        scout._json = keep


def test_loved_picks_skip_done_films_and_turn_daily():
    done = scout.taken("2026-12-15")
    a = scout.loved_picks(dt.date(2026, 12, 15), done)
    assert a == scout.loved_picks(dt.date(2026, 12, 15), done), "the same day gives the same picks"
    assert not any(_key(t["film"]) in done for t in a)
    assert a != scout.loved_picks(dt.date(2026, 12, 16), done)
    assert len({_key(t["film"]) for t in a}) == len(a)


def test_evergreen_fills_any_day_formats_with_loved_films():
    day = dt.date(2026, 12, 15)
    tops = [{"type": "loved_pick", "topic": "Ghilli", "film": "Ghilli", "why": "a loved film", "rank": 85}]
    ps = EV.pitches(day, hist=[], tops=tops)
    assert any(p["film"] == "Ghilli" for p in ps)
    assert all(p["film"] or "pick a loved film" in p["why"] for p in ps), [p["why"] for p in ps]
    C = EV.cfg()
    C = {**C, "ideas": [{"format": "if_you_liked", "film": "Navoria", "angle": "x"}], "queue": []}
    ps = EV.pitches(day, C, hist=[], tops=[])
    nav = [p for p in ps if p["film"] == "Navoria"]
    assert not nav or "not on the loved list" in nav[0]["why"]


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok  ", k)
