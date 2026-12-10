"""Bank and reserve reels play our own ElevenLabs scores, never an Instagram song (Harish, 10 Dec).
Run: python -m tests.test_bank_music   (no keys, no Drive, no Instagram)"""
import datetime as dt
import os
import subprocess
import sys
import tempfile

from engine import ig_audio, own_music, own_mix, status

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


OWN = [{"key": "own_mass_entry", "file": "own_mass_entry.mp3", "best": ["upbeat_percussive", "confident_mid"], "hook_at": 0},
       {"key": "own_noir_case", "file": "own_noir_case.mp3", "best": ["suspense_ticks", "tension_pulse"], "hook_at": 2.0}]
LIB = [{"key": "lib_rolling_action", "best": ["suspense_ticks"]}]
keep_tracks = own_music._tracks
own_music._tracks = lambda name: OWN if name == "own.json" else LIB if name == "library.json" else []

# Instagram songs: off on any day from 8 Dec, whatever day the reel was made
real_now = status.now
status.now = lambda: dt.datetime(2026, 12, 10, 11, 0, tzinfo=status.IST)
check(not ig_audio.enabled({"reel_id": "2026-11-20-breakdown-maaveeran-voice"}),
      "a bank reel made in November gets no Instagram song when it posts on 10 Dec")
check(ig_audio.choice({"reel_id": "2026-11-20-breakdown-x", "series": "film-breakdown", "ig_audio": {"id": "1", "song": "Monica"}}) is None,
      "its planned Instagram song is dropped at Post")
status.now = real_now

# At Make: a bank or reserve plan plays only our own scores
plan = {"id": "2026-12-09-breakdown-enthiran", "series": "film-breakdown", "ig_audio": {"none": "cover"},
        "music": {"sections": [{"track": "lib_rolling_action", "from": 43.1, "screen": 0}]}}
out = own_music.swap(plan, bank=True)
secs = plan["music"]["sections"]
check(out and secs[0]["track"] == "own_noir_case" and secs[0]["from"] == 2.0,
      "a bank plan's library track becomes our own score of the same mood, from its hook")
check(plan["ig_audio"].get("none"), "and it names no Instagram song")
again = {"id": "2026-12-09-breakdown-enthiran", "series": "film-breakdown",
         "music": {"sections": [{"track": "lib_rolling_action", "from": 43.1, "screen": 0}]}}
own_music.swap(again, bank=True)
check(again["music"]["sections"][0]["track"] == secs[0]["track"], "the same plan always gets the same score (CLAUDE.md rule 2)")
res = {"id": "2026-12-10-update-x", "series": "movie-updates", "reserve": True, "music": {"sections": [{"track": "cover_hukum"}]}}
own_music.swap(res)
check(own_music.all_own(res), "a reserve plays our own score, not a cover")
check(not own_music.covers_on(res), "covers are off for a reserve")
empty = {"id": "2026-12-10-update-y", "series": "movie-updates", "reserve": True}
own_music.swap(empty)
check(own_music.all_own(empty), "a reserve with no music gets one of our scores")

# At Post: which reels need our music, and which can get it
bank_old = {"reel_id": "2026-11-20-breakdown-x", "from_bank": True, "music": "lib_rolling_action", "drive_reel_voice": "v1"}
check(own_mix.needs_own(bank_old) and own_mix.can_fix(bank_old), "an old bank reel needs our score and can get it from its voice copy")
check(not own_mix.can_fix(dict(bank_old, drive_reel_voice=None)), "without a voice copy it cannot (it is never picked)")
check(not own_mix.needs_own(dict(bank_old, music="own_noir_case")), "a bank reel that already plays our score is posted as it is")
check(not own_mix.needs_own({"reel_id": "2026-12-10-breakdown-y", "music": "cover_hukum"}), "a reel made for its own slot is untouched")
check(own_mix.needs_own({"reel_id": "r", "reason": "From the breakdown bank, for x.", "music": ""}), "a bank reel read from its reason")


class FakeDay:
    def __init__(self):
        self.date, self.rows = "2026-12-10", {}

    def reels(self, *s):
        return []

    def upsert(self, rid, **f):
        self.rows.setdefault(rid, {}).update(f)

    def get(self, rid):
        return self.rows.get(rid)


class FakeCtl:
    phase = "live"


held = own_mix.guard(None, FakeDay(), dict(bank_old, drive_reel_voice=None), FakeCtl())
check(held[1] and "Not posted" in held[1], "a bank reel that cannot get our score is held, never posted with the old track")

# The mix itself: picture kept, our score under the voice, same length
try:
    ff = own_mix._ffmpeg()
except Exception:
    ff = None
if ff:
    d = tempfile.mkdtemp()
    v, m, o = os.path.join(d, "v.mp4"), os.path.join(d, "m.mp3"), os.path.join(d, "o.mp4")
    subprocess.run([ff, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=320x568:d=6", "-f", "lavfi", "-i",
                    "sine=f=220:d=6", "-shortest", "-c:v", "libx264", "-c:a", "aac", v], check=True)
    subprocess.run([ff, "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=660:d=3", m], check=True)
    subprocess.run(own_mix.mix_cmd(ff, v, m, o, 0.5, own_mix._seconds(ff, v)), check=True)
    check(os.path.getsize(o) > 1000 and abs(own_mix._seconds(ff, o) - 6.0) < 0.3,
          "the voice copy and a short score loop into one reel of the same length")
else:
    print("skip the ffmpeg mix (no ffmpeg here)")

own_music._tracks = keep_tracks
print(f"{failed} failed" if failed else "all passed")
sys.exit(1 if failed else 0)
