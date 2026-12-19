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
t("no other picture: the close-up is left out, the reel is not held (19 Dec)", FC.fix(p4, {"key": CLOSE, "gang": CLOSE}) != []
  and not FC.problems(p4, {"key": CLOSE, "gang": CLOSE}))
t("a blurred end background does not count", not any("screen 5" in p for p in FC.problems(p2, faces_by)))

old = copy.deepcopy(base)
t("a reel made before the guard is not judged at Make", FC.problems(old, faces_by) == [])
up = copy.deepcopy(plan); up["series"] = "movie-updates"
t("other series are left to their own rules", FC.problems(up, faces_by) == [])
t("no faces read: nothing is judged", FC.problems(plan, {}) == [])

# --- the last look before posting (Boss, 12 Dec: "make sure any reel that gets posted doesn't have this issue, including
# bank reels"): every reel, planned, bank, reserve, or made before the guard, has its cover judged at Post
import datetime as dt
from engine import post, status
from engine.control import Control
from engine.day import Bank, Day
from tests.test_control_room import FakeDrive

RAJ = "2026-12-12-breakdown-rajini-first-entry-gate"      # made on 9 Dec, before the guard; cover = Rajini's face filling it
judged = []
real_judge = FC._judge


def fake_judge(pl):
    judged.append(pl.get("id"))
    t_ = FC._title(pl)
    k = (pl.get("screens") or [])[t_].get("image")
    return {"r1": True, "key": True}.get(k, False)


FC._judge = fake_judge
FC._seen.clear()
try:
    t("a reel made before the guard is judged at posting time", FC.cover_closeup({"reel_id": RAJ}, "2026-12-12") is True)
    t("...on the day it posts", any(str(i).startswith("2026-12-12") for i in judged))
    t("a bank reel is judged too", FC.cover_closeup({"reel_id": "2026-12-10-breakdown-pudhupettai-sethupathi-in-the-gang"}, "2026-12-12") is True)
    sw = {"reel_id": "2026-12-10-breakdown-pudhupettai-sethupathi-in-the-gang",
          "fixed": ["screen 1: the close-up 'key' gave way to 'gang' (close-up guard)"]}
    t("a cover the fix-it loop already swapped at Make is judged as made", FC.cover_closeup(sw, "2026-12-12") is False)
    t("a reel with no plan file here is left to its other checks", FC.cover_closeup({"reel_id": "2026-12-12-breakdown-nowhere"}, "2026-12-12") is False)
    t("before the guard's first day nothing is judged", FC.cover_closeup({"reel_id": RAJ}, "2026-12-10") is False)

    drive = FakeDrive()
    ctl = Control(drive, relay=False)
    n = status.now()
    day, bank = Day(drive), Bank(drive)
    day.date = "2026-12-12"
    day.upsert(RAJ, series="film-breakdown", state="ready", post_at=(n - dt.timedelta(minutes=1)).isoformat(timespec="seconds"), slot="12:30")
    got = post.choose(day, bank, n, ctl)
    t("Post never takes the close-up reel for its slot", (got or {}).get("reel_id") != RAJ)
    t("it is held, with the reason in plain words", day.get(RAJ).get("state") == "held" and "close-up" in day.get(RAJ).get("reason", ""))
    t("a bank reel with a close-up cover is never a stand-in",
      post.stale_bank({"reel_id": "2026-12-10-breakdown-pudhupettai-sethupathi-in-the-gang"}, "2026-12-12"))
    t("publish() holds it too (Post now and every other path)", post.publish(drive, day, dict(day.get(RAJ), state="ready"), ctl) is False)
    FC._judge = lambda pl: None
    FC._seen.clear()
    t("not judged: Post does not hold it (fail soft) and says so", post.closeup_cover({"reel_id": RAJ}, "2026-12-12") is False)
finally:
    FC._judge = real_judge
    FC._seen.clear()

if not ok:
    raise SystemExit(1)
