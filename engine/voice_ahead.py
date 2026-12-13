"""Voice ahead (AGENT.md 4.4; Harish, 13 Dec: "free and reliable, no fall back"). The day's lines in our own voice are made
as soon as the plans land, on many free GitHub computers at once, and kept in Drive work/voice-cache. The Make job then
finds every line ready (engine/voice_clone.py batch) instead of making them one by one, about 4 minutes a line.

Run by the voice-ahead workflow (free: the repository is public):
  python -m engine.voice_ahead --list    the lines still to make → Drive status/voice-ahead.json, and how many computers
  python -m engine.voice_ahead --make K  computer K makes its share (every Nth line, earliest post first)
  python -m engine.voice_ahead --done    one last look: how many lines are ready, the note set to done
Nothing here spends money or calls a paid voice: AI4Bharat's free Space first while its daily time lasts, then the same
model on the computer itself.
"""
import argparse
import importlib.util
import json
import math
import os
import sys
import time
import traceback

from .settings import ROOT
from . import status, voice_clone as VC

NOTE = "voice-ahead.json"


def _audio():
    """engine/render/audio.py (a script, not a package module), for the reel's own line preparation."""
    spec = importlib.util.spec_from_file_location("reel_audio", os.path.join(str(ROOT), "engine", "render", "audio.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def lines_of(plan, drive=None, audio=None, V=None):
    """The lines a reel will ask our own voice for, exactly as the reel asks (same words, tone, key and seed), or []
    when its voice is off, it is not a stage-template reel, or our own voice does not speak first."""
    from . import render, voice
    V = V or voice
    if not VC.CFG.get("enabled") or render.template_of(plan) not in render.LOOKS:
        return []
    audio = audio or _audio()
    spoken = audio.spoken_screens(plan)
    if not spoken:
        return []
    _, prepared = audio.said_lines(spoken)
    cfg = audio.voice_request(plan, prepared, V, drive)
    if V.order(cfg.get("provider"), drive)[0] != "clone":
        return []
    _, semis, items = VC.plan_lines(V.clone_plan(cfg, drive), plan.get("reel_id") or plan.get("id"))
    for it in items:
        it["semis"] = semis
    return items


def day_lines(date, drive=None):
    """Every line of the day's plans (plans/<date>/), earliest post first, each once."""
    from .make import slot_of
    folder = os.path.join(str(ROOT), "plans", date)
    plans = []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".json"):
            try:
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    plans.append(json.load(f))
            except Exception as e:                       # fail soft: one bad plan, the others still voiced
                print(f"voice ahead: {name} skipped ({str(e)[:100]})", file=sys.stderr)
    plans.sort(key=lambda p: (bool(p.get("reserve")) or str((p.get("package") or {}).get("slot") or "").lower() == "reserve", slot_of(p)))
    audio, seen, out = _audio(), set(), []
    for p in plans:
        try:
            items = lines_of(p, drive, audio)
        except Exception as e:
            print(f"voice ahead: {p.get('reel_id')} skipped ({str(e)[:100]})", file=sys.stderr)
            continue
        for it in items:
            if it["name"] not in seen:
                seen.add(it["name"])
                out.append(dict(it, reel=p.get("reel_id") or p.get("id")))
    return out


def computers(n_lines):
    """How many computers share the lines: about `ahead_lines_per_shard` each, never more than `ahead_shards_max`."""
    if n_lines <= 0:
        return 0
    per = max(1, int(VC.CFG.get("ahead_lines_per_shard", 3)))
    return max(1, min(int(VC.CFG.get("ahead_shards_max", 12)), math.ceil(n_lines / per)))


def share(todo, k, n):
    """Computer k's lines: every nth, so the earliest reel's lines are spread over all computers and are ready first."""
    return todo[k::n] if n else []


def _today():
    from .day import today
    return today()


def cmd_list(drive, date):
    try:                                                 # the master switch first (CLAUDE.md rule 6): nothing while asleep
        from .control import Control
        if Control(drive).mode == "sleep":
            status.write(drive, NOTE, {"state": "done", "date": date, "started": time.time(), "computers": 0, "lines": 0,
                                       "todo": [], "note": "The master switch says Sleep. No lines were made."})
            print("Asleep: no lines made.")
            if os.environ.get("GITHUB_OUTPUT"):
                with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                    f.write("shards=[]\ncount=0\n")
            return 0
    except Exception as e:
        print("voice ahead: master switch not read:", str(e)[:120], file=sys.stderr)
    todo = [it for it in day_lines(date, drive) if not VC.cached(it, drive)]
    n = computers(len(todo))
    note = {"state": "running" if n else "done", "date": date, "started": time.time(), "computers": n,
            "lines": len(todo), "todo": [{k: it[k] for k in ("name", "text", "seed", "semis", "reel", "line")} for it in todo]}
    status.write(drive, NOTE, note)
    print(f"voice ahead {date}: {len(todo)} line(s) to make on {n} computer(s)")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"shards={json.dumps(list(range(n)))}\ncount={n}\n")
    return n


def cmd_make(drive, k):
    note = drive.read_json("status", NOTE) or {}
    mine = share(note.get("todo") or [], k, int(note.get("computers") or 0))
    outdir = os.path.join("/tmp", f"voice-ahead-{k}")
    os.makedirs(outdir, exist_ok=True)
    mine = [it for it in mine if not VC.have(it, outdir, drive)]       # made meanwhile (a Make job, an earlier run)
    if not mine:
        print(f"computer {k}: nothing left to make")
        return 0
    try:
        end = float(os.environ.get("AHEAD_DEADLINE") or 0)
    except ValueError:
        end = 0
    secs = int(end - time.time()) if end else 3600
    failed = VC.speak(mine, outdir, drive, secs=max(60, secs))
    left = []
    for semis in sorted({it["semis"] for it in mine}):                  # finished at each reel's own tone, then kept
        group = [it for it in mine if it["semis"] == semis]
        if VC.keep(group, outdir, drive, semis) is not None:
            left += [it for it in group if not os.path.exists(os.path.join(outdir, it["name"]))]
    print(f"computer {k}: {len(mine) - len(left)} of {len(mine)} line(s) made" + (f" ({failed})" if failed else ""))
    return len(left)


def cmd_done(drive):
    note = drive.read_json("status", NOTE) or {}
    left = [it for it in note.get("todo") or [] if not VC.cached(it, drive)]
    note.update(state="done", ended=time.time(), missing=len(left), todo=left)
    status.write(drive, NOTE, note)
    print(f"voice ahead: {int(note.get('lines') or 0) - len(left)} of {note.get('lines') or 0} line(s) ready"
          + (f"; {len(left)} left for the Make job" if left else ""))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--make", type=int, metavar="K")
    g.add_argument("--done", action="store_true")
    a = ap.parse_args(argv)
    from .drive import Drive
    drive = Drive()
    try:
        if a.list:
            cmd_list(drive, a.date or _today())
        elif a.make is not None:
            cmd_make(drive, a.make)
        else:
            cmd_done(drive)
    except Exception:                                  # fail soft (CLAUDE.md rule 4): the Make job makes what is missing
        traceback.print_exc()
        if a.list:
            status.write(drive, NOTE, {"state": "done", "error": "the list could not be made", "started": time.time()})
        sys.exit(1)


if __name__ == "__main__":
    main()
