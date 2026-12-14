"""The value layer (Boss, 13 Dec; AGENT.md 5.17): film fact, our own research, one lesson on the end card. No keys."""
import copy
import json

from engine import retention as R
from engine.settings import ROOT, load_yaml

SERIES = load_yaml("niches/tamil-cinema/series/film-breakdown/series.yaml")
V = SERIES["v3"]["value_layer"]


def _plan():
    p = json.loads((ROOT / "plans/reference/breakdown-value-arikomban.json").read_text(encoding="utf-8"))
    p.pop("reference", None)                    # checked like a real plan of a test day
    return p


def test_the_example_passes():
    assert R.value_form(_plan(), V) == []


def test_a_test_slot_needs_the_layer():
    p = _plan()
    del p["v3"]["value"]
    assert any("11:00 slot is in the test" in e for e in R.value_form(p, V))
    p["package"]["slot"] = "17:00"              # a time outside the test stays plain
    assert R.value_form(p, V) == []


def test_all_five_breakdown_slots_carry_it():
    assert V["slots"] == ["08:30", "11:00", "12:30", "15:30", "18:00"]   # Boss, 13 Dec: every breakdown of the day


def test_outside_the_test_days_nothing_is_asked():
    p = _plan()
    del p["v3"]["value"]
    p["id"] = "2026-12-21-breakdown-after-the-test"
    assert R.value_form(p, V) == []


def test_the_lesson_is_short_and_on_the_end_card():
    p = _plan()
    p["screens"][-1]["voice_tg"] = ("Idatha maathinaa pogaadhu, vazhiya maathanum, namma pazhakkamum appadithaan, "
                                    "naalaikku kooda idhe maadhiri dhaan irukkum.")
    assert any("end card says the lesson" in e for e in R.value_form(p, V))


def test_voice_time_cap():
    p = _plan()
    p["screens"][1:1] = [copy.deepcopy(p["screens"][1]) for _ in range(3)]
    assert any("spoken screens" in e for e in R.value_form(p, V))


def test_missing_parts_and_label():
    p = _plan()
    p["v3"]["value"].pop("connect")
    p["v3"]["labels"]["story_shape"] = "reveal_at_end"
    E = R.value_form(p, V)
    assert any("'connect'" in e for e in E) and any("story_shape" in e for e in E)


def test_the_example_keeps_the_retention_bar():
    fc = R.forecast(_plan())
    assert 30 <= fc["length"] <= 60
    assert fc["share"] >= R.bar_for(fc["length"])


def test_the_samples_tell_what_the_viewer_takes_away():
    """Boss, 14 Dec (rules/value-layer.md): not history telling; the story is turned to the viewer and the musts pass."""
    from engine import gold
    for rel in ("plans/reference/breakdown-value-arikomban.json", "plans/reference/evergreen-ponniyin-selvan-family.json"):
        p = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        p.pop("reference", None)
        p["id"] = "2026-12-15-" + p["id"].split("-", 3)[-1]
        val = p["v3"]["value"]
        assert "history" not in val and val["connect"] and val["proof"], rel
        assert gold.musts(p) == [], rel


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
