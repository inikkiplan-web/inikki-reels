"""The end card lands in full and holds before the reel ends (Boss, 13 Dec: "The reels in the end always cut really fast
and don't wait to show the last frame"; engine/render/ending.py, config/engine.yaml `ending`).
Run: python -m tests.test_ending (no keys, no Drive, no network)"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "engine", "render"))

import ending  # noqa: E402
import standin  # noqa: E402
from engine.settings import ENGINE  # noqa: E402

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


END = ending.settings(ENGINE)
check(END["min_s"] >= 3.0 and END["after_voice_s"] >= 1.0, f"settings: the end card lasts {END['min_s']} s at least, {END['after_voice_s']} s after its last word")
check(END["silent_after_voice_s"] < 1.0, "settings: a reel with no music never ends on a silence of 1 s or more")

# a breakdown as the Plan run writes it (13 Dec): the end card has lead 0.05 and tail 0.25
plan = json.load(open(os.path.join(ROOT, "plans", "reference", "breakdown-endgame-short.json"), encoding="utf-8"))
plan["screens"][-1].update({"lead": 0.05, "tail": 0.25, "voice": "அதான், அவன் பேரு இது.", "voice_tg": "Adhaan, avan peru idhu."})
plan["screens"][-1].pop("dur", None)
plan["music"] = {"sections": [{"screen": 0, "track": "own_folk_streets", "from": 0}]}
tl = standin.timeline(copy.deepcopy(plan))
last = tl["screens"][-1]
length = last["end"] - last["start"]
check(last["kind"] == "end", "breakdown: the last screen is the end card")
was = 0.05 + len(plan["screens"][-1]["voice"].split()) * standin.WORD_S + 0.25
check(length >= END["min_s"] - 1e-6, f"breakdown: the end card lasts {length:.2f} s (was {was:.2f} s)")
check(last["end"] - last["voice_end"] >= END["after_voice_s"] - 1e-6, f"breakdown: {last['end'] - last['voice_end']:.2f} s after the last word")
check(abs(tl["duration"] - last["end"]) < 1e-6, "breakdown: the reel ends when the end card ends")
check(tl["ending"]["loop_fade_s"] == END["loop_fade_s"], "breakdown: the template is told how long the loop fade is")
check(all(a["end"] == b["start"] for a, b in zip(tl["screens"], tl["screens"][1:])), "breakdown: every other screen keeps its timing")

# the hold never shortens a screen that was already long
check(ending.hold({"start": 10, "end": 16, "voice_end": 12}, END) == 16, "a long end card keeps its planned length")
# a long last line still gets its hold after the last word
check(ending.hold({"start": 10, "end": 14.3, "voice_end": 14}, END) == round(14 + END["after_voice_s"], 3), "a long last line: the hold comes after it")
# no music of ours: never a silence over 1 s at the end
h = ending.hold({"start": 10, "end": 11.4, "voice_end": 11.1}, END, has_music=False)
check(h - 11.1 < 1.0 and h >= 11.4, f"no music: the reel stops {h - 11.1:.2f} s after the last word")
# a look held to its series' length is never pushed past it
check(ending.hold({"start": 27, "end": 28.6, "voice_end": 28.3}, END, cap=30) == 30, "a look held to its length: the hold stops at its longest length")
check(ending.hold({"start": 27, "end": 30.5}, END, cap=30) == 30.5, "the cap never shortens a planned screen")

# the updates' and reviews' end cards (planned 3.4 to 6 s) are not changed by the hold
for name in ["update-viral-scene.json", "review-quick.json"]:
    p = json.load(open(os.path.join(ROOT, "plans", "reference", name), encoding="utf-8"))
    before = sum(float(s.get("dur", 3.0)) for s in p["screens"]) if not any(s.get("voice") for s in p["screens"]) else None
    t2 = standin.timeline(copy.deepcopy(p))
    lst = t2["screens"][-1]
    check(lst["end"] - lst["start"] >= min(END["min_s"], float(p["screens"][-1].get("dur", 0) or 0)) - 1e-6
          and t2["duration"] <= (p.get("length_s") or [0, 999])[-1] + 1.0 + 1e-6,
          f"{name}: the end card holds and the reel stays inside its length ({t2['duration']:.1f} s)")
    if before is not None:
        check(abs(t2["duration"] - before) < 1e-6 or lst.get("hold_s"), f"{name}: unchanged unless its end card was short")

# the stage template reads the setting (no fade back to the opening frame when it is 0)
src = open(os.path.join(ROOT, "templates", "stage", "template.js"), encoding="utf-8").read()
check("loop_fade_s" in src, "the stage template takes its loop fade from the timeline")

print("all passed" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
