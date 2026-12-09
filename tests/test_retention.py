"""Retention forecast and the Breakdowns v3 plan form (AGENT.md 5.16). No keys."""
import copy
import glob
import json

from engine import retention as R
from engine.settings import ROOT, load_yaml


def _plan():
    return json.loads(open(sorted(glob.glob(str(ROOT / "plans/2026-12-10/*breakdown*.json")))[0], encoding="utf-8").read())


def test_forecast_shape():
    fc = R.forecast(_plan())
    assert 0 < fc["share"] < 1 and fc["length"] > 10
    assert fc["question_at"] is not None and fc["payoff_at"] is not None
    assert len(fc["curve"]) == int(fc["length"] + .999)
    assert all(a >= b for a, b in zip(fc["curve"], fc["curve"][1:])), "people never come back mid-reel"


def test_same_plan_same_forecast():
    assert R.forecast(_plan()) == R.forecast(_plan())


def test_padding_lowers_the_forecast():
    p = _plan()
    worse = copy.deepcopy(p)
    s = worse["screens"][2]
    s["voice_tg"] = (s["voice_tg"] + " ") * 4             # one long stretch with no new visual or fact
    s["voice"] = (s["voice"] + " ") * 4
    assert R.forecast(worse)["share"] < R.forecast(p)["share"]


def test_gate_refuses_a_weak_v3_plan():
    p = _plan()
    weak = copy.deepcopy(p)
    for s in weak["screens"][1:-1]:
        s["voice_tg"] = (s["voice_tg"] + " ") * 5
        s["voice"] = (s["voice"] + " ") * 5
    E, _ = R.gate(weak)
    assert E and "below" in E[0]
    E2, W2 = R.gate(p)
    assert not E2 and W2


def test_old_plans_are_not_gated():
    p = _plan()
    p["id"] = "2026-12-01-breakdown-x"
    assert R.gate(p) == ([], [])


def test_v3_form():
    series = load_yaml("niches/tamil-cinema/series/film-breakdown/series.yaml")
    p = _plan()
    assert R.v3_form(p, series) == []
    bad = copy.deepcopy(p)
    del bad["v3"]["payoff"]
    bad["v3"]["tag"] = "BREAKDOWN #9"            # no series number any more (Harish, 9 Dec)
    bad["screens"][0]["type"] = "ONE TWO THREE FOUR FIVE SIX SEVEN"
    E = R.v3_form(bad, series)
    assert any("payoff" in e for e in E) and any("tag" in e for e in E) and any("7 words" in e for e in E)


def test_calibration_is_honest():
    cal = (R.cfg().get("calibration") or {})
    assert cal.get("n", 0) >= 5 and cal.get("mae") is not None, "the forecast shows its error on real reels"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
