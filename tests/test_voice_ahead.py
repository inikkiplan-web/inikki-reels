"""Voice ahead (AGENT.md 4.4; Harish, 13 Dec: "free and reliable, no fall back"): the lines made ahead on many free
computers are the very lines each reel asks for, they are shared fairly, and the Make job waits for them instead of
making them again. Run: python -m tests.test_voice_ahead (no keys, no Drive)"""
import glob
import json
import os
import sys
import tempfile

from engine import voice as V, voice_ahead as VA, voice_clone as VC

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


# 1. The same lines as the reel: the reel's own sound step (engine/render/audio.py) is run up to the voice, and what it
#    asks for is compared with what the voice-ahead job would make.
class _Asked(BaseException):
    pass


asked = {}


def _main_voice(cfg, outdir, drive=None, reel_id=None):
    asked.update(cfg=cfg, reel_id=reel_id)
    raise _Asked()


_saved = (V.main_voice, V.order, V.job_drive)
V.main_voice, V.order, V.job_drive = _main_voice, (lambda want=None, drive=None: ["clone", "microsoft"]), (lambda: None)
audio = VA._audio()
plans = [p for p in sorted(glob.glob("plans/2026-12-1*/*.json")) + sorted(glob.glob("plans/reference/*.json"))]
compared = 0
try:
    for path in plans:
        plan = json.load(open(path, encoding="utf-8"))
        try:
            items = VA.lines_of(plan, None, audio)
        except Exception as e:
            check(False, f"{os.path.basename(path)}: its lines can be listed ahead ({str(e)[:80]})")
            continue
        if not items:
            continue
        asked.clear()
        try:
            audio.main(path, tempfile.mkdtemp())
        except _Asked:
            pass
        except Exception:
            pass
        if not asked:
            continue
        _, _, want = VC.plan_lines(V.clone_plan(asked["cfg"], None), asked["reel_id"])
        same = [w["name"] for w in want] == [i["name"] for i in items] and [w["seed"] for w in want] == [i["seed"] for i in items]
        check(same, f"{os.path.basename(path)}: the lines made ahead are the lines the reel asks for ({len(items)} lines)")
        compared += 1
        if compared >= 6:
            break
finally:
    V.main_voice, V.order, V.job_drive = _saved
check(compared >= 2, f"real plans were compared ({compared})")

# 2. Fair shares, earliest reel first, and never more computers than the cap.
check(VA.computers(0) == 0 and VA.computers(1) == 1, "no lines, no computers; one line, one computer")
check(VA.computers(500) == int(VC.CFG.get("ahead_shards_max", 12)), "never more computers than the cap")
todo = list(range(10))
n = 3
parts = [VA.share(todo, k, n) for k in range(n)]
check(sorted(x for p in parts for x in p) == todo, "every line goes to exactly one computer")
check(all(p[0] < n for p in parts), "each computer starts with the earliest reel's lines")


# 3. The Make job waits for lines being made ahead, and makes a line that is not on the list at once.
class _Drive:
    def __init__(self, note):
        self.note, self.cache = note, set()

    def read_json(self, folder, name, default=None):
        return self.note if name == "voice-ahead.json" else default


import time as _t
d = _Drive({"state": "running", "started": _t.time(), "todo": [{"name": "clone_a.wav"}]})
_have = VC.have
VC.have = lambda it, outdir, drive: it["name"] in drive.cache
naps = []


def _nap(s):
    naps.append(s)
    d.cache.add("clone_a.wav")


os.environ.pop("MAKE_DEADLINE", None)
try:
    left = VC.wait_for_ahead([{"name": "clone_a.wav"}], tempfile.mkdtemp(), d, sleep=_nap)
    check(left == [] and len(naps) == 1, "the Make job waits for a line being made ahead, then uses it")
    naps.clear()
    left = VC.wait_for_ahead([{"name": "clone_b.wav"}], tempfile.mkdtemp(), d, sleep=_nap)
    check(left == [{"name": "clone_b.wav"}] and not naps, "a line not on the list is made at once, no waiting")
    d.note = {"state": "done", "started": _t.time(), "todo": [{"name": "clone_c.wav"}]}
    left = VC.wait_for_ahead([{"name": "clone_c.wav"}], tempfile.mkdtemp(), d, sleep=_nap)
    check(left and not naps, "no waiting once the voice-ahead job has ended")
    d.note = {"state": "running", "started": _t.time() - 10 * 3600, "todo": [{"name": "clone_c.wav"}]}
    left = VC.wait_for_ahead([{"name": "clone_c.wav"}], tempfile.mkdtemp(), d, sleep=_nap)
    check(left and not naps, "an old note that still says running is not waited for")
    d.note = {"state": "running", "started": _t.time(), "todo": [{"name": "clone_c.wav"}]}
    os.environ["MAKE_DEADLINE"] = str(_t.time() + 60)
    left = VC.wait_for_ahead([{"name": "clone_c.wav"}], tempfile.mkdtemp(), d, sleep=_nap)
    check(left and not naps, "never waits past the Make job's end")
finally:
    VC.have = _have
    os.environ.pop("MAKE_DEADLINE", None)

print("\nALL PASSED" if not failed else f"\n{failed} FAILED")
sys.exit(1 if failed else 0)
