"""Studio voice (engine/voice_studio.py, 9 Dec 2026): pauses land where ElevenLabs puts them, never inside a number,
before தான் or after ஒரு; the take gets longer by the pauses and the word times move with it; any failure gives the plain
take. No network: a made-up "speech" signal stands in for the free voice. Run: python -m tests.test_voice_studio"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

from tests.test_control_room import check
from engine import voice_studio as VS


def words_of(text, step=0.45):
    return [{"w": w, "t": round(0.1 + k * step, 3), "d": round(step - 0.02, 3)} for k, w in enumerate(text.split())]


def cuts_of(text):
    w = words_of(text)
    return [w[i]["w"] for i, _ in VS.breaks(w, text, VS.mood_settings("narrator"))]


def pause_rules():
    c = cuts_of("ஆயிரத்து தொள்ளாயிரத்து தொண்ணூத்தி எட்டுல டோக்கியோ ஷிபுயால ஒரே ஒரு தியேட்டர் முத்து ஓடுச்சு")
    check(c[:2] == ["எட்டுல", "ஷிபுயால"], f"pauses after 'in' words, as ElevenLabs does: {c}")
    check(not any(x in c for x in ("ஆயிரத்து", "தொள்ளாயிரத்து", "தொண்ணூத்தி")), "never a pause inside a number")
    check(not any(x in c for x in ("ஒரே", "ஒரு")), "never a pause after ஒரு / ஒரே")
    c = cuts_of("விஜய் சேதுபதி தான் பிரேம் டைரக்டர் பாலாஜி தான் பஜ்ஜி சொன்னாரு")
    check("சேதுபதி" not in c and "பாலாஜி" not in c, f"never a pause before தான்: {c}")
    c = cuts_of("படம் வந்தது, எல்லாரும் பார்த்தாங்க. அப்புறம் என்ன ஆச்சு?")
    check(c == ["வந்தது,", "பார்த்தாங்க."], f"commas and full stops pause: {c}")
    w = words_of("ஒண்ணு ரெண்டு மூணு நாலு அஞ்சு ஆறு ஏழு எட்டு ஒம்பது பத்து பதினொண்ணு பன்னெண்டு")
    gaps = VS.breaks(w, " ".join(x["w"] for x in w), VS.mood_settings("narrator"))
    check(all(i < len(w) - 2 for i, _ in gaps), "never a pause that leaves one word alone at the end")
    check(VS.mood_settings("suspense")["pause"] > VS.mood_settings("hype")["pause"], "suspense pauses longer than hype")
    check(VS.mood_settings("no-such-mood")["name"] == "narrator", "an unknown mood falls back to the narrator")


def take():
    tmp = tempfile.mkdtemp()
    sr, text = 24000, "மதுரை பக்கத்துல ஒரு விவசாயி இருந்தாரு, அவர் பேரு நல்லாண்டி"
    w = words_of(text)
    t = np.arange(int((w[-1]["t"] + w[-1]["d"] + 0.2) * sr)) / sr
    y = np.zeros_like(t)
    for x in w:                              # a voiced "word": a 130 Hz buzz with harmonics, faded in and out
        m = (t >= x["t"]) & (t < x["t"] + x["d"] - 0.04)
        y[m] = sum(np.sin(2 * np.pi * 130 * h * t[m] * (1 + 0.05 * np.sin(2 * np.pi * 3 * t[m]))) / h for h in range(1, 6)) * 0.2
    raw = os.path.join(tmp, "plain.wav")
    import wave
    with wave.open(raw, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((y * 32767).astype("<i2").tobytes())
    mp3 = os.path.join(tmp, "plain.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, mp3], check=True)
    out, w2 = VS.studio(mp3, w, text, os.path.join(tmp, "studio.wav"), "narrator")
    check(out.endswith("studio.wav") and os.path.exists(out), "the studio take is written")
    n = len(VS.breaks(w, text, VS.mood_settings("narrator")))
    longer = w2[-1]["t"] - w[-1]["t"]
    check(n >= 2 and longer > 0.2 * n, f"{n} pauses make the take {longer:.2f} s longer")
    check(all(b["t"] >= a["t"] for a, b in zip(w2, w2[1:])) and [x["w"] for x in w2] == [x["w"] for x in w],
          "the words keep their order and their text; only their times move")
    check(json.load(open(out + ".json", encoding="utf-8")) == w2, "the word times are saved beside the take")
    y2 = VS._read(out, VS.SR)
    check(float(np.max(np.abs(y2))) <= 0.9, "the studio take never clips")
    bad, w3 = VS.studio(os.path.join(tmp, "missing.mp3"), w, text, os.path.join(tmp, "x.wav"))
    check(bad.endswith("missing.mp3") and w3 == w, "a take that cannot be read gives the plain take back (fail soft)")
    check(VS.cache_key("a", "v", "suspense") != VS.cache_key("a", "v", "hype"), "each mood is kept as its own take")


if __name__ == "__main__":
    pause_rules()
    take()
    print("all ok" if not check.failed else f"{check.failed} failed")
    sys.exit(1 if check.failed else 0)
