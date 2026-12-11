"""The close-up guard (Boss, 11 Dec: Pudhupettai flagged "may not be original"; engine/framecheck.py)."""
import copy
import json

from engine import framecheck as FC

ok = True


def t(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok &= bool(cond)


base = json.load(open("plans/bank/2026-12-10-breakdown-pudhupettai-sethupathi-in-the-gang.json", encoding="utf-8"))
plan = copy.deepcopy(base)
plan["id"] = "2026-12-12" + str(base["id"])[10:]          # as if made today
CLOSE = [[0.3, 0.05, 0.42, 0.75, 0.95]]                     # one face, three quarters of the picture high
WIDE = [[0.2, 0.3, 0.08, 0.16, 0.9], [0.5, 0.32, 0.07, 0.15, 0.88], [0.7, 0.3, 0.07, 0.14, 0.86]]

t("one big face is a close-up", FC.is_closeup(CLOSE))
t("a group shot is not a close-up", not FC.is_closeup(WIDE))
t("a two-shot of big faces is not a close-up", not FC.is_closeup([[0.1, 0.1, 0.3, 0.7, 0.9], [0.55, 0.1, 0.3, 0.68, 0.9]]))
t("a medium shot is not a close-up", not FC.is_closeup([[0.4, 0.2, 0.15, 0.3, 0.9]]))

faces_by = {"key": CLOSE, "gang": WIDE}
P = FC.problems(plan, faces_by)
t("Pudhupettai as planned is held: its title is a close-up", any("title screen" in p for p in P))

p2 = copy.deepcopy(plan)
notes = FC.fix(p2, faces_by)
title = next(s for s in p2["screens"] if s.get("kind") == "title")
t("the fix puts the group frame on the title", title["image"] == "gang" and notes)
t("the old framing goes with the old picture", "fy" not in title)
t("after the fix nothing holds the reel", FC.problems(p2, faces_by) == [])
t("the close-up keeps its one other screen (the climb backdrop)",
  any(s.get("backdrop") == "key" for s in p2["screens"]))

p3 = copy.deepcopy(plan)
for s in p3["screens"]:
    if s.get("kind") == "climb":
        s["backdrop"] = "gang"
    if s.get("kind") == "detail":
        s["image"] = "key"                                     # a close-up with a label pointing into it, plus the title
p3["screens"].append({"kind": "scene", "backdrop": "key"})
P3 = FC.problems(p3, faces_by)
t("a close-up on a third screen is counted", any("screen 6" in p for p in P3))
FC.fix(p3, faces_by)
t("the extra plain use gives way", p3["screens"][5]["backdrop"] == "gang")
t("the labelled detail keeps its picture", p3["screens"][1]["image"] == "key")

p4 = copy.deepcopy(plan)
t("no other picture: nothing to swap, the reel is held", FC.fix(p4, {"key": CLOSE, "gang": CLOSE}) == []
  and FC.problems(p4, {"key": CLOSE, "gang": CLOSE}))
t("a blurred end background does not count", not any("screen 5" in p for p in FC.problems(p2, faces_by)))

old = copy.deepcopy(base)
t("a reel made before the guard is not judged at Make", FC.problems(old, faces_by) == [])
up = copy.deepcopy(plan); up["series"] = "movie-updates"
t("other series are left to their own rules", FC.problems(up, faces_by) == [])
t("no faces read: nothing is judged", FC.problems(plan, {}) == [])

if not ok:
    raise SystemExit(1)
