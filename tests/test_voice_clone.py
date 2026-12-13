"""Harish's own voice (AGENT.md 4.4): the voice sample's words and the test lines come from the transcript's times, and
since 9 Dec it is the main voice of every reel: 1.05x with a breath between lines since 13 Dec, deeper or higher, ElevenLabs then Microsoft as backups. Run: python -m tests.test_voice_clone (no keys, no Drive)"""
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

# The Engine's main voice (Harish, 9 Dec): his own, at 1.05x with a breath (13 Dec), deeper or higher; ElevenLabs then Microsoft as backups.
import os
import subprocess
import tempfile
from engine import voice as V

check(C.get("speed") == 1.05 and set(C.get("tones") or {}) == {"deeper", "higher"}, "always 1.05x with a breath between lines (Harish 13 Dec: clearer), only the two approved tones")
check(vc.tone({"series": "breaking-news"}) == "deeper" and vc.tone({"series": "movie-updates"}) == "higher", "tone by series")
check(vc.tone({"series": "movie-updates", "mood": "emotional tribute"}) == "deeper" and vc.tone({"series": "movie-review", "mood": "fun, hype"}) == "higher",
      "the mood decides before the series")
check(vc.tone({"series": "breaking-news", "tone": "higher"}) == "higher", "a plan's own tone wins")
w = vc.words_even("ரஜினி தான் கர்ணன்.", 2.0)
check(len(w) == 3 and w[0]["t"] == 0 and w[-1]["t"] + w[-1]["d"] <= 2.0 and w[-1]["w"] == "கர்ணன்", "word times share the line")
check(V.only_own() and V.order("microsoft") == ["clone"] and V.order("elevenlabs") == ["clone"] and V.order(None) == ["clone"],
      "Harish 13 Dec: no backup voice at all while his voice is the main one (a reel it cannot say is held)")
C["only_voice"] = False
check(V.order("microsoft") == ["clone", "elevenlabs", "microsoft"], "only_voice off: plans that say microsoft (a free voice) get our own voice first")
check(V.order("elevenlabs")[0] == "clone" and V.order(None)[-1] == "microsoft", "guardrail (9 Dec): no plan picks another voice while ours is the main one; Microsoft is always last")
C["only_voice"] = True
os.environ.pop("CLONE_PY", None)
os.environ.pop("ELEVENLABS_API_KEY", None)
V.note_use = lambda *a, **k: None
r, why = V.main_voice({"provider": "microsoft", "lines": [{"text": "x"}]}, tempfile.mkdtemp() + "/elevenlabs", None, "r1")
check(r is None and ("not set up" in why or "could not be read" in why), "no clone on the job: the backups speak, and the reason is kept")
spoke = []
keep_ms = V.microsoft_batch
V.microsoft_batch = lambda *a, **k: spoke.append("microsoft") or {"ok": True, "clips": []}
r = V.batch({"lines": [{"text": "x"}]}, tempfile.mkdtemp(), drive=None, reel_id="r0")
V.microsoft_batch = keep_ms
check(not r.get("ok") and not spoke and r.get("error"), "only_voice: our voice cannot speak, so no other voice speaks and the reason is kept")
tmp = tempfile.mkdtemp()
raw, out = os.path.join(tmp, "raw.wav"), os.path.join(tmp, "out.wav")
subprocess.run([vc._ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=2.5", "-ar", "24000", raw], check=True)
for name, semis in (C.get("tones") or {}).items():
    vc.finish(raw, out, semis)
    import wave
    with wave.open(out) as _w:                 # exact length from the file itself (ffmpeg's progress time runs a little short)
        s = _w.getnframes() / _w.getframerate()
    check(abs(s - 2.5 / float(C["speed"])) < 0.03, f"{name}: the line comes out at exactly {C['speed']}x ({s:.2f} s from 2.50 s)")
seen = {}
class _New:                       # gradio_client 2.x: the key is `token`
    def __init__(self, space, token=None, verbose=True):
        seen["token"] = True
check(isinstance(vc.space_client(_New), _New) and seen.get("token"), "the Space is called with the key name its current library takes")

# 13 Dec: time for our own voice on the Make job's computer, the Space's own answer in the log, lines kept after a timeout.
import time as _t
os.environ.pop("MAKE_DEADLINE", None)
L, P, CAP = int(C["local_seconds_load"]), int(C["local_seconds_per_line"]), int(C["max_seconds_per_reel"])
check(vc.local_budget(6) == min(CAP, L + 6 * P) and vc.local_budget(6) > 1200, "a 6-line reel gets more than the old flat 20 minutes")
check(vc.local_budget(50) == CAP, "no reel gets more than the cap")
now = _t.time()
os.environ["MAKE_DEADLINE"] = str(now + int(C["job_reserve_seconds"]) + 400)
check(vc.local_budget(6, now) == 400, "never past the Make job's end, less the reserve for the picture")
os.environ["MAKE_DEADLINE"] = str(now + int(C["job_reserve_seconds"]) + 100)
check(vc.local_budget(6, now) == 0, "too little time left: 0, the backup voice speaks at once")
os.environ.pop("MAKE_DEADLINE", None)
w = vc.space_why(RuntimeError("You have exceeded your GPU quota (60s requested vs. 0s left). hf_abcdefghijkl https://huggingface.co/pricing"))
check("GPU quota" in w and "hf_abcdefghijkl" not in w and "https://" not in w, "the Space's answer is logged, with keys and links masked")

kept = []
calls = {}
def _space(job):                  # the Space makes line 1 only
    subprocess.run([vc._ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=200:duration=1.5", "-ar", "24000",
                    job["lines"][0]["out"]], check=True)
    return 1
_saved = (vc.reference, vc.space_lines, V._cache_get, V._cache_put)
vc.reference = lambda drive, wd: (raw, "one two")
vc.space_lines = _space
V._cache_get = lambda drive, name, out: False
V._cache_put = lambda drive, name, path: kept.append(name)
fake = os.path.join(tmp, "slow_clone.py")
with open(fake, "w") as f:
    f.write("import time\ntime.sleep(30)\n")
os.environ["CLONE_PY"] = sys.executable
_spk = vc.SPEAKER
vc.SPEAKER = fake
_cfg = dict(C)
C.update(local_seconds_load=0, local_seconds_per_line=1, max_seconds_per_reel=1, min_seconds_local=1)
try:
    r = vc.batch({"series": "film-breakdown", "lines": [{"text": "line one 13 dec"}, {"text": "line two 13 dec"}]}, tempfile.mkdtemp(), None, "r-test")
finally:
    vc.reference, vc.space_lines, V._cache_get, V._cache_put = _saved
    vc.SPEAKER = _spk
    C.clear()
    C.update(_cfg)
    os.environ.pop("CLONE_PY", None)
check(r.get("ok") is False and "too long" in r.get("error", ""), "a timeout still hands the reel to the backup voice (one voice per reel)")
check(len(kept) == 1, "the line made before the timeout is kept in the voice cache, so it is never made again")
import ast
_tree = ast.parse(open(vc.__file__, encoding="utf-8").read())
_last = _tree.body[-1]
check(isinstance(_last, ast.If) and "__main__" in ast.unparse(_last.test), "the samples job's start is the file's last statement, so it sees every name (13 Dec)")
check(0.3 <= vc.breath() <= 1.0, "a breath between lines in our own voice (13 Dec)")
_b = C.get("breath_s")
C["breath_s"] = 9
check(vc.breath() == 1.5, "a breath is never longer than 1.5 s")
C["breath_s"] = "x"
check(vc.breath() == 0.0, "a bad breath setting means no extra pause (fail soft)")
C["breath_s"] = _b
_src = open(os.path.join(os.path.dirname(vc.__file__), "render", "audio.py"), encoding="utf-8").read()
check("breath.get(i, 0.0)" in _src and _src.count("breath.get(i, 0.0)") == 2, "the reel's timeline and its length estimate both count the breath")
# 13 Dec (Harish: sharper, less machine-like, no reverb): the tone finish every line gets after pitch and speed.
_pol = C.get("polish")
check(vc.polish() and "equalizer" in vc.polish() and "deesser" in vc.polish(), "every line of our own voice gets the sharper tone finish")
for _bad in ("aecho=0.8:0.9:1000:0.3", "equalizer=f=900,areverb", "highpass=f=70;rm", "highpass=f=70,[a]amix"):
    C["polish"] = _bad
    check(vc.polish() == "", f"no echo, reverb or anything but tone shaping in the finish ({_bad})")
C["polish"] = "equalizer=f=notanumber"
_t2 = tempfile.mkdtemp()
_raw2, _out2 = os.path.join(_t2, "raw.wav"), os.path.join(_t2, "out.wav")
subprocess.run([vc._ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=1.5", "-ar", "24000", _raw2], check=True)
vc.finish(_raw2, _out2, 0)
check(os.path.getsize(_out2) > 1000, "a finish that fails sends the line out without it (fail soft)")
C["polish"] = _pol
_key_src = open(vc.__file__, encoding="utf-8").read()
check("+ ([polish()] if polish() else [])" in _key_src, "a new tone finish makes the lines again (it is part of the voice cache's key)")
sys.exit(1 if failed else 0)
