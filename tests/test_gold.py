"""The Gold score (Boss, 13 Dec; AGENT.md 5.18): breakdowns from 14 Dec are made only at 80 or more, and never post under
70. No keys, no network."""
import copy
import json

from engine import gold
from engine.settings import ROOT

EVERGREEN = "plans/reference/evergreen-ponniyin-selvan-family.json"


def _plan(rel=EVERGREEN, day="2026-12-14"):
    p = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    p.pop("reference", None)                    # checked like a real plan of that day
    p["id"] = day + str(p["id"])[10:]
    return p


def test_settings():
    C = gold.cfg()
    assert C["gate"] == 80 and C["floor"] == 70 and C["since"] == "2026-12-14"
    assert sum(C["parts"].values()) == 100


def test_the_evergreen_sample_is_gold():
    r = gold.score(_plan())
    assert r["total"] >= 80 and r["verdict"] == "gold", r
    assert gold.gate(_plan())[0] == []


def test_a_weak_plan_is_refused_with_its_weakest_part_first():
    p = _plan()
    p["screens"] = [s for s in p["screens"] if s["kind"] not in ("family_tree", "year_scrub", "stat_grid")]
    p["v3"].pop("value", None)
    p["gold"].pop("tell", None)
    p["lead"].pop("point", None)
    E, _ = gold.gate(p)
    assert E and "is under 80" in E[0] and "Rewrite the" in E[0], E


def test_before_the_start_day_nothing_is_asked():
    p = _plan(day="2026-12-13")
    p["screens"] = p["screens"][:1]
    assert gold.gate(p) == ([], [])


def test_other_series_and_references_are_left_alone():
    p = _plan()
    p["screens"] = p["screens"][:1]
    q = dict(p, series="update")
    assert gold.gate(q) == ([], []) and gold.floor_ok(q) == (True, None)
    r = dict(p, reference=True)
    assert gold.gate(r) == ([], []) and gold.floor_ok(r) == (True, None)


def test_the_post_time_floor():
    p = _plan()
    assert gold.floor_ok(p)[0]
    thin = copy.deepcopy(p)
    thin["screens"] = [s for s in thin["screens"] if s["kind"] not in ("family_tree", "year_scrub", "stat_grid")]
    thin["lead"]["sources"] = []
    thin["v3"].pop("value", None)
    thin["gold"].pop("tell", None)
    thin["lead"].pop("point", None)
    ok, mark = gold.floor_ok(thin)
    assert not ok and mark < 70


def test_a_dated_reason_counts_only_near_its_date():
    p = _plan()
    p["gold"]["now"] = {"type": "anniversary", "on": "2026-12-15"}
    near = gold.score(p)["parts"]["stop"]
    p["gold"]["now"] = {"type": "round_year", "on": "2026-09-30"}      # a round year counts on its own date only
    far = gold.score(p)["parts"]["stop"]
    assert near == far + 10


def test_the_family_tree_is_a_hero_and_a_keepable_screen():
    C = gold.cfg()
    assert "family_tree" in C["keep"]["keepable_kinds"] and "family_tree" in gold.HERO
    lib = json.loads((ROOT / "templates/stage/library.json").read_text(encoding="utf-8"))
    assert "family_tree" in lib["graphics"]
    assert "family_tree(env, s, i, T)" in (ROOT / "templates/stage/library.js").read_text(encoding="utf-8")


def test_post_holds_a_bank_reel_under_the_floor():
    from engine import post
    weak = next(f for f in sorted((ROOT / "plans" / "bank").glob("*.json"))
                if json.loads(f.read_text(encoding="utf-8")).get("series") == "film-breakdown"
                and not gold.floor_ok({**json.loads(f.read_text(encoding="utf-8")), "id": "2026-12-14x"})[0])
    assert "under the floor" in post.below_floor({"reel_id": weak.stem}, "2026-12-14")
    assert post.below_floor({"reel_id": "no-such-reel"}, "2026-12-14") == ""


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok  ", k)
