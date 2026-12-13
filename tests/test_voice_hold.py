"""No backup voice (AGENT.md 4.4; Harish, 13 Dec: "I cannot keep microsoft voice as back up"): when his cloned voice cannot
say a reel, no other voice speaks it and it is never made silent. The reel is held, made again later in the same Make
run, and every later Make run tries it again. Run: python -m tests.test_voice_hold (no keys, no Drive)"""
import glob
import json
import os
import shutil
import subprocess
import tempfile

from engine import voice as V, voice_ahead as VA, render, make

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


check(V.only_own() and V.order(None) == ["clone"], "his voice is the only voice")

# 1. The reel's sound step: our voice fails, so the reel stops with a note; the Microsoft voice is never asked.
audio = VA._audio()
saved = (V.main_voice, V.job_drive, audio.speak)
spoke = []


async def _speak(*a, **k):
    spoke.append(a)
    return None, []

V.main_voice = lambda cfg, outdir, drive=None, reel_id=None: (None, "the free computers were busy")
V.job_drive = lambda: None
audio.speak = _speak
plan_path = None
for p in sorted(glob.glob("plans/2026-12-1*/*.json")):
    with open(p, encoding="utf-8") as f:
        if audio.spoken_screens(json.load(f)):
            plan_path = p
            break
work = tempfile.mkdtemp()
code = None
try:
    audio.main(plan_path, work)
except SystemExit as e:
    code = e.code
finally:
    V.main_voice, V.job_drive, audio.speak = saved
hold = os.path.join(work, audio.HOLD_FILE)
check(plan_path and code == 3 and os.path.exists(hold), "the sound step stops and leaves a note when our voice cannot speak")
check(not spoke, "the Microsoft voice is never asked")
with open(hold, encoding="utf-8") as f:
    check("busy" in json.load(f).get("why", ""), "the note keeps the reason")

# 2. Making the reel: the note becomes a hold, not a crash and not a silent reel.
tmp = tempfile.mkdtemp()
copy = os.path.join(tmp, os.path.basename(plan_path))
shutil.copy(plan_path, copy)
with open(copy, encoding="utf-8") as f:
    plan = json.load(f)
rid = plan.get("reel_id") or plan["id"]
real_run = render.subprocess.run


def _run(cmd, *a, **k):
    if cmd and cmd[0] == "node":
        os.makedirs(render.ROOT / "engine" / ".work" / rid, exist_ok=True)
        shutil.copy(hold, render.ROOT / "engine" / ".work" / rid / audio.HOLD_FILE)
        raise subprocess.CalledProcessError(3, cmd)
    return real_run(cmd, *a, **k)


render.subprocess.run = _run
err = None
try:
    render.render_look(copy, plan)
except V.VoiceHold as e:
    err = str(e)
except Exception as e:                 # anything else is a fail
    err = "other: " + repr(e)[:120]
finally:
    render.subprocess.run = real_run
    shutil.rmtree(render.ROOT / "engine" / ".work" / rid, ignore_errors=True)
check(err is not None and not err.startswith("other") and "busy" in err, f"the reel is held for our voice ({err})")

# 3. Every Make run tries a reel held for our voice again; other holds stand until --retry.
w = {"state": "held", "hash": "h", "reason": make.VOICE_WAIT + " It is being made again later in this run."}
check(make.is_done(w, "h") is False, "a reel waiting for our voice is made again by the next Make run")
check(make.is_done({"state": "held", "hash": "h", "reason": "Inspection: a face was cut"}, "h") is True, "other held reels stand")

# 4. Boss, 13 Dec ("Block them"): a bank reel fills an empty slot only if it was made in his voice.
from engine import post
check(post.own_voice_ok({"voice": "clone"}), "a bank reel made in his voice may fill a slot")
check(post.own_voice_ok({}) and post.own_voice_ok({"voice": "elevenlabs"}), "older bank reels and ElevenLabs ones still fill (Boss, 13 Dec)")
check(not post.own_voice_ok({"voice": "microsoft"}), "a bank reel recorded in the Microsoft voice never fills a slot")
src = open("engine/make.py", encoding="utf-8").read()
check('voice=r.get("voice")' in src, "the Make job records each reel's voice")

os.environ["REHEARSAL_VOICE"] = "microsoft"
check(audio.no_backup_voice() is False, "the Make reels job's test reels of the looks (never posted) may still speak")
os.environ.pop("REHEARSAL_VOICE")
check(audio.no_backup_voice() is True, "everywhere else, no backup voice")

raise SystemExit(1 if failed else 0)
