"""Every reel is spoken between 1x and 1.25x (Harish, 11 Dec; engine/speed.py, AGENT.md 4.4). The settings that speed a
voice up are kept inside the range, and the inspection holds a made reel that is still outside it.
Run: python -m tests.test_speed (no keys, no Drive, no network)"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

from engine import speed as S
from engine import voice as V
from engine import voice_clone as VC
from engine.settings import ENGINE

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


# the range itself
check(S.bounds() == (1.0, 1.25), "range: 1x to 1.25x, from config/engine.yaml voice.speed_range")
check(S.in_range(ENGINE["voice"]["elevenlabs"]["settings"]["speed"]), "range: ElevenLabs' own default speed is inside it")
check(S.in_range(S.from_rate(ENGINE["voice"]["rate"])), "range: the Microsoft backup's default rate is inside it (was +35%)")

# speeds and rates moved to the nearest edge
check(S.clamp(1.4) == 1.25 and S.clamp(0.8) == 1.0 and S.clamp(1.1) == 1.1, "clamp: 1.4 → 1.25, 0.8 → 1.0, 1.1 stays")
check(S.clamp(1.4, 0.7, 1.2) == 1.2, "clamp: ElevenLabs' own top of 1.2 still holds")
check(S.clamp(None) == 1.0 and S.clamp("fast") == 1.0, "clamp: a missing or broken speed is the voice's natural pace")
check(S.clamp_rate("+35%") == "+25%" and S.clamp_rate("-20%") == "+0%" and S.clamp_rate("+10%") == "+10%",
      "Microsoft rate: +35% → +25%, -20% → +0%, +10% stays")

# the fit-to-length speed-up never goes past the top, counting the voice's own speed
for base in (1.0, 1.1, 1.2, 1.25):
    tempo = min(1.15, S.fit_room(base))
    check(S.in_range(base * tempo) and base * tempo <= 1.25 + 1e-9, f"fit to length: {base}x voice sped up at most to {base * tempo:.3f}x")

# Microsoft: the plan the backup voice tool gets has every rate inside the range
seen = {}


def fake_run(args, timeout=600):
    seen.update(json.load(open(args[args.index("--plan") + 1], encoding="utf-8")))
    return {"ok": True, "clips": []}


V._run, real_run = fake_run, V._run
with tempfile.TemporaryDirectory() as d:
    r = V.microsoft_batch({"rate": "+40%", "lines": [{"text": "ஒன்று", "rate": "+50%"}, {"text": "இரண்டு"}]}, d)
V._run = real_run
check(seen.get("rate") == "+25%" and seen["lines"][0]["rate"] == "+25%", "Microsoft: a plan's +40% and a line's +50% are spoken at +25%")
check(r.get("speed") == 1.25, "Microsoft: the result says the speed it was spoken at")

# ElevenLabs: a plan's speed is kept inside the range (lines already kept, so nothing is recorded or paid for)
real_key, real_cache = V.key, V._cache_get
V.key, V._cache_get = (lambda: "test"), (lambda drive, name, path: False)
for asked, want in ((1.2, 1.2), (0.7, 1.0)):
    with tempfile.TemporaryDirectory() as d:
        e = V.eleven()
        vs = {**(e.get("settings") or {}), "speed": want}
        model = (e.get("models") or ["eleven_multilingual_v2"])[0]
        for t in ("ஒன்று", "இரண்டு"):
            f = os.path.join(d, V._line_key(t, V.voice_id(None), model, vs) + ".mp3")
            subprocess.run([V._ffmpeg(), "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=200:duration=1", f], check=True)
            json.dump([{"w": t, "t": 0.0, "d": 0.9}], open(f + ".json", "w", encoding="utf-8"))
        r = V.elevenlabs_batch({"speed": asked, "one_take": False, "lines": [{"text": "ஒன்று"}, {"text": "இரண்டு"}]}, d)
    check(r.get("ok") and r.get("speed") == want and r.get("credits") == 0, f"ElevenLabs: asked {asked}x, spoken at {want}x")
V.key, V._cache_get = real_key, real_cache

# our own voice
check(VC.speed() == 1.05, "our own voice: 1.05x (13 Dec), inside the range")

# the inspection holds a reel spoken outside the range
for spd, ok in ((1.1, True), (1.25, True), (1.32, False), (0.9, False)):
    check(S.inspection({"voice_speed": spd})["ok"] is ok, f"inspection check: a voice at {spd}x {'passes' if ok else 'holds the reel'}")
check(S.inspection({"duration": 3}) is None, "inspection check: a reel with no voice has no speed to check")

# the same through the whole inspection, where ffmpeg and ffprobe are (as tests/test_still_holds.py)
def whole_inspection():
    with tempfile.TemporaryDirectory() as d:
        mp4 = os.path.join(d, "reel.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=320x568:rate=30:duration=2",
                        "-f", "lavfi", "-i", "sine=frequency=300:duration=2", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4], check=True)
        json.dump({"id": "t", "screens": []}, open(os.path.join(d, "plan.json"), "w"))
        for spd, ok in ((1.1, True), (1.25, True), (1.32, False), (0.9, False)):
            json.dump({"duration": 2, "screens": [], "voice_speed": spd}, open(os.path.join(d, "timeline.json"), "w"))
            out = subprocess.run([sys.executable, os.path.join("engine", "render", "check_reel.py"), mp4,
                                  os.path.join(d, "timeline.json"), os.path.join(d, "plan.json")], capture_output=True, text=True)
            rep = json.loads(out.stdout or "{}")
            check((rep.get("checks", {}).get("voice_speed") or {}).get("ok") is ok,
                  f"inspection: a voice at {spd}x {'passes' if ok else 'holds the reel'}")


if shutil.which("ffmpeg") and shutil.which("ffprobe"):
    whole_inspection()
else:
    print("skip: the whole inspection needs ffmpeg and ffprobe on this machine (its speed check is tested above)")

print("all passed" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
