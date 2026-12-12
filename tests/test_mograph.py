"""The motion library (AGENT.md 5.8): the catalogue and library.js agree, plancheck knows the graphics, each screen's
words fit, a graphic rests between breakdowns, the finish changes reel to reel, the picker reads a line of script, and
the no-browser layout check finds no crash, overlap or spill in the demo in all four finishes.
Run: python -m tests.test_mograph   (no keys, no Drive, no browser)"""
import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from engine import mograph as M, plancheck as PC

failed = 0
ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "plans" / "reference" / "breakdown-library-demo.json"


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


def screen(kind):
    return copy.deepcopy(next(s for s in json.loads(DEMO.read_text(encoding="utf-8"))["screens"] if s["kind"] == kind))


def plan(rid, kinds, finish=None):
    p = {"id": rid, "series": "film-breakdown", "template": "stage", "screens": [screen(k) for k in kinds]}
    if finish:
        p["finish"] = finish
    return p


def main():
    # the catalogue and the drawings agree; every graphic is a kind plancheck knows
    st = M.selftest()
    check(not st["missing_in_js"] and not st["missing_in_catalogue"], f"library.json and library.js name the same {len(M.kinds())} graphics")
    check(not st["unknown_purpose"] and st["finishes_match"], "every graphic has a story purpose; the finishes match")
    check(len(M.kinds()) >= 20 and len(M.catalogue()["purposes"]) >= 10, "at least 20 graphics across 10 story purposes")
    check(M.kinds() <= PC.LOOK_KINDS["stage"], "plancheck knows every library graphic as a stage kind")
    yaml_text = (ROOT / "niches/tamil-cinema/series/film-breakdown/series.yaml").read_text(encoding="utf-8")
    check(all(k in yaml_text for k in M.kinds()) and "library:" in yaml_text, "the breakdown series lists the graphics and its library rules")

    # the demo plan is clean
    demo = json.loads(DEMO.read_text(encoding="utf-8"))
    check(M.check_screens(demo) == [], "the demo plan's 22 library screens pass their checks")
    check(set(M.used(demo)) == M.kinds(), "the demo uses every graphic once")

    # each screen's words: too many words, too many letters, a missing field, a wrong value
    p = plan("2026-12-20-t", ["stat_grid"]); p["screens"][0]["stats"][0]["label"] = "one two three four"
    check(any("more than 3 words" in e for e in M.check_screens(p)), "a stat label of four words is refused")
    p = plan("2026-12-20-t", ["stat_grid"]); p["screens"][0]["stats"][0]["label"] = "Extraordinarily unbelievable record"
    check(any("letters" in e for e in M.check_screens(p)), "a stat label too long to draw cleanly is refused, in letters")
    p = plan("2026-12-20-t", ["big_number"]); del p["screens"][0]["value"]
    check(any("'value' is missing" in e for e in M.check_screens(p)), "a big number with no value is refused")
    p = plan("2026-12-20-t", ["big_number"]); p["screens"][0]["value"] = "42 days"
    check(any("is a number" in e for e in M.check_screens(p)), "a value written with words is refused")
    p = plan("2026-12-20-t", ["line_highlight"]); p["screens"][0]["mark"] = "nowhere"
    check(any("must be one word of the line" in e for e in M.check_screens(p)), "a highlighted word that is not in the line is refused")
    p = plan("2026-12-20-t", ["checklist"]); p["screens"][0]["items"][0]["state"] = "maybe"
    check(M.check_screens(p) != [], "a checklist state other than yes, no or wait is refused")
    p = plan("2026-12-20-t", ["keyword"], finish="matte")
    check(any("'finish' is one of" in e for e in M.check_screens(p)), "an unknown finish is refused")
    p = plan("2026-12-20-t", ["keyword", "big_number", "rank_list"]); p["screens"][0]["finish"] = "bold"; p["screens"][1]["finish"] = "line"; p["finish"] = "glass"
    check(any("finish" in e for e in M.check_screens(p)), "more than two finishes in one reel is refused")

    # the finish follows the reel id the same way in Python and in the browser (FNV-1a over code points)
    check(M.fnv("2026-12-12-x") == 1396936586 and M.fnv("நிழல்") == 2391748285, "the finish hash matches runtime.js, Tamil included")
    check(M.finish_of({"id": "2026-12-20-a"}) in M.FINISHES and M.finish_of({"id": "x", "finish": "print"}) == "print", "a plan's finish is its own, else from its id")

    # variety: a graphic rests for two breakdowns; the finish changes from the last breakdown that used the library
    series = {"id": "film-breakdown", "template": "stage", "library": {"since": "2026-12-13", "cooldown": 2, "finish_repeat": 1, "window": 6}}
    hist = [plan("2026-12-19-b", ["big_number", "dialogue"], finish="glass"), plan("2026-12-18-a", ["rank_list"], finish="bold"),
            plan("2026-12-17-z", ["keyword"], finish="line")]
    real = PC.recent_plans
    PC.recent_plans = lambda template, rid, n=3: [d for d in hist if d["id"] < rid][:n]
    try:
        E, W = M.check_variety(plan("2026-12-20-c", ["big_number"], finish="print"), series, "2026-12-20-c")
        check(any("'big_number' graphic was in 2026-12-19-b" in e for e in E) and not W, "a graphic used one breakdown ago is refused while planning")
        check(any("Fresh ones for the same job" in e for e in E), "the refusal names fresh graphics for the same job")
        E, _ = M.check_variety(plan("2026-12-20-c", ["keyword"], finish="print"), series, "2026-12-20-c")
        check(E == [], "a graphic used three breakdowns ago is free again")
        E, _ = M.check_variety(plan("2026-12-20-c", ["keyword"], finish="glass"), series, "2026-12-20-c")
        check(any("'glass' finish" in e for e in E), "the same finish as the last breakdown is refused")
        E, W = M.check_variety(plan("2026-12-20-c", ["big_number"], finish="glass"), series, "2026-12-20-c", at_make=True)
        check(E == [] and len(W) == 2, "at Make the same findings are only notes (a planned reel is never held)")
        line = M.menu("2026-12-20-c", series)
        check("use \"finish\"" in line and "glass" in line and "Resting:" in line and "big_number" in line.split("Resting:")[1], "the brief names the finish, fresh graphics and the resting ones")
        check("\"finish\": \"glass\"" not in line, "the brief never offers the last finish")
        sug = M.suggest("2026-12-20-c", series, purpose="numbers", n=5)
        check(sug and sug[-1] == "big_number" and all(M.catalogue()["graphics"][k]["purpose"] == "numbers" for k in sug), "the picker offers number graphics, the resting one last")
        check(M.suggest("2026-12-20-c", series, purpose="numbers") == M.suggest("2026-12-20-c", series, purpose="numbers"), "same reel, same picks")
    finally:
        PC.recent_plans = real
    check(M.check_variety(plan("2026-12-20-c", ["keyword"]), {"id": "x"}, "2026-12-20-c") == ([], []), "a series without library rules is not checked for variety")

    # the picker reads a line of script, English, Tanglish and Tamil
    check(M.purpose_for("He shot it in 42 days")[0] == "numbers", "a line with a number points to the number graphics")
    check("reveal" in M.purpose_for("aana the twist is, he was the father"), "a twist points to the reveal graphics")
    check("time" in M.purpose_for("Back in 1996 the street was empty"), "a year points to the time graphics")

    # the layout check without a browser: no crash, no words on words, nothing outside the safe zone or too long
    node = shutil.which("node")
    if node:
        out = subprocess.run([node, "engine/tools/library_layout.mjs", "--finishes", str(DEMO)], cwd=ROOT, capture_output=True, text=True, timeout=600)
        rows = [json.loads(x) for x in out.stdout.splitlines() if x.startswith("{")]
        check(len(rows) == 4, "the layout check drew the demo in all four finishes")
        for r in rows:
            bad = r["errors"] + r["nan"] + r["overlaps"] + r["outside_safe"] + r["subtitle_band"] + r["too_long"]
            check(not bad, f"{r['finish']}: every frame draws, words never overlap or spill" + (f" ({bad[:2]})" if bad else ""))
        # one look (Boss, 12 Dec): the older stage screens wear the four finishes too, and every stage test reel stays clean
        stage = [str(p) for p in sorted((ROOT / "plans" / "reference").glob("*.json"))
                 if json.loads(p.read_text(encoding="utf-8")).get("template") == "stage" and p != DEMO]
        for path in stage:
            out = subprocess.run([node, "engine/tools/library_layout.mjs", "--finishes", path], cwd=ROOT, capture_output=True, text=True, timeout=600)
            rows = [json.loads(x) for x in out.stdout.splitlines() if x.startswith("{")]
            bad = [b for r in rows for b in r["errors"] + r["nan"] + r["overlaps"] + r["outside_safe"] + r["subtitle_band"] + r["too_long"]]
            check(len(rows) == 4 and not bad, f"{os.path.basename(path)}: clean in all four finishes" + (f" ({bad[:2]})" if bad else ""))
        lib = (ROOT / "templates" / "stage" / "template.js").read_text(encoding="utf-8")
        check("makeSkin(finishOf(env, s)" in lib, "every stage screen is drawn in its reel's finish")
    else:
        print("skip the layout check (no node here)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
