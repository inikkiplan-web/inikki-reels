"""A paused job is paused everywhere (11 Dec audit: the Refresh run was "paused" in config/agent.yaml and in
runs/renew/tasks.json, but the catch-up check never read the pause, so it ran every afternoon on Opus).
Run: python -m tests.test_paused   (no keys, no git)"""
import importlib.util
import json
import sys
from pathlib import Path

import yaml

from tests.test_control_room import check

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_due", ROOT / "tools" / "run_due.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

# each paused_jobs flag the clock knows about, and the tasks.json prompts it switches off
FLAG_TASKS = {"refresh_run": ["RUN refresh", "TICK daily brief-refresh"], "news_watch": ["TICK watch"]}


def main():
    agent = yaml.safe_load((ROOT / "config" / "agent.yaml").read_text(encoding="utf-8"))
    tasks = json.loads((ROOT / "runs" / "renew" / "tasks.json").read_text(encoding="utf-8"))
    paused = {x["prompt"] for x in tasks.get("paused", [])}
    active = {x["prompt"] for k in ("clock", "dispatcher") for x in tasks.get(k, [])}
    jobs = agent.get("paused_jobs") or {}
    for flag, prompts in FLAG_TASKS.items():
        for p in prompts:
            want = paused if jobs.get(flag) else active
            check(p in want, f"{flag}={bool(jobs.get(flag))}: '{p}' is in tasks.json {'paused' if jobs.get(flag) else 'clock/dispatcher'}")
    hourly = [x for k in ("dispatcher", "paused") for x in tasks.get(k, []) if x["prompt"] == "RUN catchup" and "7-22" in x["cron"]]
    check(bool(hourly) and (hourly[0] in tasks["paused"]) == bool(jobs.get("news_watch")),
          "the hourly catch-up runs only while the news watch (Breaking news) runs")
    check(len([x for x in tasks["dispatcher"] if x["prompt"] == "RUN catchup"]) == 1, "exactly one catch-up task is on")

    check(R.paused_runs({"paused_jobs": {"refresh_run": True}}) == {"refresh"}, "a paused Refresh run is reported paused")
    check(R.paused_runs({"paused_jobs": {"refresh_run": "true"}}) == {"refresh"}, "the small reader's 'true' text counts too")
    check(R.paused_runs({"breaking": {"enabled": True}}, {"breaking": {"enabled": False}}) == {"breaking"},
          "the Control Room's Breaking switch wins over the settings file")
    check(R.paused_runs({"paused_jobs": {"refresh_run": False}, "breaking": {"enabled": True}}) == set(), "nothing paused: every run may start")
    s = {"paused": {"refresh"}, "runs": {}, "slots": [], "flex": [], "refresh_until": "22:45", "make_minutes": 75}
    check(R.check("refresh", R.dt.datetime(2026, 12, 11, 17, 37, tzinfo=R.IST), s)[0] == "paused", "the catch-up never starts a paused run")

    from engine import dayplan

    class Ctl:
        settings, overrides = {}, {"series": {"movie-review": {"paused": True}}}

        def series_paused(self, sid):
            return bool(((self.overrides["series"].get(sid)) or {}).get("paused"))
    check(not dayplan.live(Ctl(), "movie-review") and dayplan.live(Ctl(), "film-breakdown"),
          "dayplan.live: a paused series makes nothing, a live one does")
    from engine import releases
    keep, releases.save = releases.save, (lambda seen: None)
    off = releases.brief_lines("2026-12-11", "refresh", [], None, live=lambda sid: False)
    releases.save = keep
    check(off[1].startswith("## Releases") and not any(("REVIEW" in x or "Releasing" in x) for x in off),
          "with updates and reviews paused, the brief keeps the calendar and drops review and release-day asks")
    print("\nALL PASSED" if not check.failed else "\nFAILED")
    return 1 if check.failed else 0


if __name__ == "__main__":
    sys.exit(main())
