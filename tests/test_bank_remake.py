"""Boss, 12 Dec: a bank reel that can never stand in (older track, no voice-only copy) is made again by the next make run."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import make as M, own_music  # noqa: E402

own_music.bank_reserve_own = lambda: True
old = {"reel_id": "2026-12-08-breakdown-x", "state": "ready", "drive_reel": "f1", "music": "lib_inikki_original_rise",
       "made_at": "2026-12-08T16:44:57+05:30", "hash": "h"}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        sys.exit(1)


check(M.stuck_in_bank(old), "an older bank reel with a library track and no voice-only copy is stuck")
check(not M.stuck_in_bank(dict(old, drive_reel_voice="v1")), "with a voice-only copy it can take our own score: not stuck")
check(not M.stuck_in_bank(dict(old, music="own_grand_legend")), "playing our own score already: not stuck")
check(not M.stuck_in_bank(dict(old, made_at="2026-12-12T07:00:00+05:30")), "made again under the rule: never remade in a loop")
check(not M.stuck_in_bank(dict(old, state="held")), "a held bank reel is left alone")
check(not M.stuck_in_bank(None), "no record: not stuck")


class Ledger:
    def __init__(self, recs):
        self.recs = recs

    def get(self, rid):
        return self.recs.get(rid)


with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "2026-12-08-breakdown-x.json"
    f.write_text(json.dumps({"id": "2026-12-08-breakdown-x"}), encoding="utf-8")
    h = M.plan_hash(f)
    M.plan_files = lambda date: ([], [f])
    check(M.todo(Ledger({}), Ledger({"2026-12-08-breakdown-x": dict(old, hash=h)}), "2026-12-12") == [(f, True)],
          "the make run picks the stuck bank reel up again")
    check(M.todo(Ledger({}), Ledger({"2026-12-08-breakdown-x": dict(old, hash=h, drive_reel_voice="v1")}), "2026-12-12") == [],
          "a bank reel that can stand in is not made again")
print("all bank remake tests passed")
