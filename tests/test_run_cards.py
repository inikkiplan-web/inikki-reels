"""The run cards stay short and current (11 Dec audit): the daily runs read only the live series' rules, and the paused
series' rules wait, word for word, in niches/tamil-cinema/other-series.md. Run: python -m tests.test_run_cards"""
from pathlib import Path
from tests.test_control_room import check

ROOT = Path(__file__).resolve().parent.parent


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def main():
    plan, refresh, skill, other = read("runs/plan.md"), read("runs/refresh.md"), read(".claude/skills/plan-reel/SKILL.md"), \
        read("niches/tamil-cinema/other-series.md")
    for doc, text in (("runs/plan.md", plan), ("runs/refresh.md", refresh), ("plan-reel", skill)):
        check("other-series.md" in text, f"{doc} points to the paused series' notes")
    # the live breakdown rules are where the Plan run reads them
    for rule in ("08:30, 11:00, 12:30, 15:30 and 18:00", "No series number anywhere", "`v3`", "9 words or fewer",
                 "Spend the effort on what people see", "engine.retention", "never one face filling the picture",
                 "Fresh first", "booked", "engine.plancheck"):
        check(rule in plan, f"runs/plan.md keeps: {rule}")
    for rule in ("lead.point", "own scores", "\"ig_audio\": {\"none\": \"own\"}", "No asks, every series", "maxres2", "cue",
                 "breakdown_variety"):
        check(rule in skill, f"plan-reel keeps: {rule}")
    for rule in ("Cover scout", "plans/bank/", "apply-feedback", "advisor-voice"):
        check(rule in refresh, f"runs/refresh.md keeps: {rule}")
    # the paused series' rules moved, they were not lost
    for rule in ("Post order (Harish, 20 Nov)", "TRUSTED REVIEW", "Every update is a viral scene", "Updates are what people already like",
                 "Fresh evening updates", "Watch This Next", "Faces, not posters", "Reviews (from 23 Nov)", "Music, FROM 8 DEC",
                 "Older looks"):
        check(rule in other, f"other-series.md keeps: {rule}")
    # expired or superseded rules are gone from what the runs read
    for doc, text in (("runs/refresh.md", refresh), ("plan-reel", skill)):
        check("until 7 Dec only" not in text and "dated 7 Dec or earlier" not in text and "Song, every series" not in text,
              f"{doc}: no song rule that ended on 8 Dec")
    check(len(plan) < 9500 and len(refresh) < 4000 and len(skill) < 6000, "the cards stay short")
    print("\nALL PASSED" if not check.failed else "\nFAILED")
    return 1 if check.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
