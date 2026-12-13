"""The Make job makes the day's reels in order of their post time, earliest first, then the bank (13 Dec: by name before,
so the 08:30 reel could wait behind later ones while our own voice took its time). Run: python -m tests.test_make_order"""
import json
import sys
import tempfile
from pathlib import Path

from engine import make

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


check(make.slot_of({"slot": "8:30"}) == "08:30" and make.slot_of({"package": {"slot": "18:00"}}) == "18:00", "post time read from the plan or its package")
check(make.slot_of({"package": {"slot": "reserve"}}) == "99:99" and make.slot_of({}) == "99:99", "no post time sorts last")

d = Path(tempfile.mkdtemp())
files = []
for name, slot in (("a-late", "18:00"), ("b-first", "08:30"), ("c-reserve", "reserve"), ("d-noon", "12:30")):
    p = d / f"{name}.json"
    p.write_text(json.dumps({"reel_id": name, "package": {"slot": slot}}), encoding="utf-8")
    files.append(p)
bank = d / "bank-1.json"
bank.write_text(json.dumps({"reel_id": "bank-1"}), encoding="utf-8")
make.plan_files = lambda date: (sorted(files), [bank])
make.is_done = lambda rec, h, retry=False: False
order = [p.stem for p, _ in make.todo({}, {}, "2026-12-13")]
check(order == ["b-first", "d-noon", "a-late", "c-reserve", "bank-1"], f"earliest post first, reserves then the bank last ({order})")
sys.exit(1 if failed else 0)
