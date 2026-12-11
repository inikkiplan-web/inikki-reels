"""Harish's own voice (AGENT.md 4.4): the voice sample's words and the test lines come from the transcript's times, and
since 9 Dec it is the main voice of every reel: 1.15x since 11 Dec, deeper or higher, ElevenLabs then Microsoft as backups. Run: python -m tests.test_voice_clone (no keys, no Drive)"""
import sys

from engine import voice_clone as vc
from engine.settings import ENGINE

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


T = """[0:00.0] one two
[0:04.4] three four
[0:09.4] five

[0:30.7] story two first
[0:35.0] story two second

[1:23.8] story three first
"""
S = vc.parse_transcript(T)
check(len(S) == 3 and S[0][1] == (4.4, "three four"), "transcript: stories and times read")
check(vc.ref_text(S, 0.0, 9.4) == "one two three four", "sample words: only the lines said inside the sample")
check(vc.sample_lines(S, 0.0, 9.4, 4) == ["story two first", "story three first"], "test lines: first line of each other story")
check(vc.sample_lines(S, 0.0, 9.4, 1) == ["story two first"], "test lines: capped")
C = vc.CFG
check(C.get("enabled") is True and C.get("ref_to") and not ENGINE["voice"]["clone"], "Harish approved (9 Dec): our own voice is on")
from engine.settings import AGENT
check(AGENT["voice"]["provider"] == "clone" and AGENT["voice"]["backups"] == ["elevenlabs", "microsoft"], "our own voice first, then ElevenLabs, then Microsoft")

# The Engine's main voice (Harish, 9 Dec): his own, at 1.15x (11 Dec), deeper or higher; ElevenLabs then Microsoft as backups.
import os
import subprocess
import tempfile
from engine import voice as V

check(C.get("speed") == 1.15 and set(C.get("tones") or {}) == {"deeper", "higher"}, "always 1.15x (reel pace, Harish 11 Dec), only the two approved tones")
check(vc.tone({"series": "breaking-news"}) == "deeper" and vc.tone({"series": "movie-updates"}) == "higher", "tone by series")
check(vc.tone({"series": "movie-updates", "mood": "emotional tribute"}) == "deeper" and vc.tone({"series": "movie-review", "mood": "fun, hype"}) == "higher",
      "the mood decides before the series")
check(vc.tone({"series": "breaking-news", "tone": "higher"}) == "higher", "a plan's own tone wins")
w = vc.words_even("ரஜினி தான் கர்ணன்.", 2.0)
check(len(w) == 3 and w[0]["t"] == 0 and w[-1]["t"] + w[-1]["d"] <= 2.0 and w[-1]["w"] == "கர்ணன்", "word times share the line")
check(V.order("microsoft") == ["clone", "elevenlabs", "microsoft"], "plans that say microsoft (a free voice) get our own voice first")
check(V.order("elevenlabs")[0] == "clone" and V.order(None)[-1] == "microsoft", "guardrail (9 Dec): no plan picks another voice while ours is the main one; Microsoft is always last")
os.environ.pop("CLONE_PY", None)
os.environ.pop("ELEVENLABS_API_KEY", None)
V.note_use = lambda *a, **k: None
r, why = V.main_voice({"provider": "microsoft", "lines": [{"text": "x"}]}, tempfile.mkdtemp() + "/elevenlabs", None, "r1")
check(r is None and ("not set up" in why or "could not be read" in why), "no clone on the job: the backups speak, and the reason is kept")
tmp = tempfile.mkdtemp()
raw, out = os.path.join(tmp, "raw.wav"), os.path.join(tmp, "out.wav")
subprocess.run([vc._ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=2.5", "-ar", "24000", raw], check=True)
for name, semis in (C.get("tones") or {}).items():
    vc.finish(raw, out, semis)
    s = vc._seconds(out)
    check(abs(s - 2.5 / float(C["speed"])) < 0.08, f"{name}: the line comes out at exactly {C['speed']}x ({s:.2f} s from 2.50 s)")
seen = {}
class _New:                       # gradio_client 2.x: the key is `token`
    def __init__(self, space, token=None, verbose=True):
        seen["token"] = True
check(isinstance(vc.space_client(_New), _New) and seen.get("token"), "the Space is called with the key name its current library takes")
sys.exit(1 if failed else 0)
