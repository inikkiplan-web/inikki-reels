"""Studio voice (engine/voice_studio.py, 9 Dec 2026): phrase rules, English words, the reel's shape, the requests to the
free voice (one style change each), word times for subtitles, joining, the meaning word, the narrator's size and the human
throat (beat-keeping reshaping, breath). No network.
Run: python -m tests.test_voice_studio"""
import sys

import numpy as np

from tests.test_control_room import check
from engine import voice_studio as VS

N = VS.mood_settings("narrator")


def cuts_of(text):
    w = [{"w": t} for t in text.split()]
    return [w[i]["w"] for i, _ in VS.breaks(w, text, N)]


def pause_rules():
    c = cuts_of("ஆயிரத்து தொள்ளாயிரத்து தொண்ணூத்தி எட்டுல டோக்கியோ ஷிபுயால ஒரே ஒரு தியேட்டர் முத்து ஓடுச்சு")
    check(c[:2] == ["எட்டுல", "ஷிபுயால"], f"pauses after 'in' words, as ElevenLabs does: {c}")
    check(not any(x in c for x in ("ஆயிரத்து", "தொள்ளாயிரத்து", "தொண்ணூத்தி")), "never a pause inside a number")
    check(not any(x in c for x in ("ஒரே", "ஒரு")), "never a pause after ஒரு / ஒரே")
    c = cuts_of("விஜய் சேதுபதி தான் பிரேம் டைரக்டர் பாலாஜி தான் பஜ்ஜி சொன்னாரு")
    check("சேதுபதி" not in c and "பாலாஜி" not in c, f"never a pause before தான்: {c}")
    c = cuts_of("டாப் கன் மேவரிக்ல நடிகர்களை நிஜ ஜெட்ல ஏத்தினார். இப்போ அதே ஃபார்முலா")
    check("ஜெட்ல" not in c, f"never a phrase of one word left before a full stop: {c}")
    check(VS.mood_settings("suspense")["pause"] > VS.mood_settings("hype")["pause"], "suspense pauses longer than hype")
    check(VS.mood_settings("no-such-mood")["name"] == "narrator", "an unknown mood falls back to the narrator")


def english_words():
    t = {"டைரக்டர்": "director", "ஸ்கிரிப்ட்": "script", "ஹீரோ": "hero", "கார்": "car", "பாடி": "body", "ரிசல்ட்": "result"}
    T = sorted(t.items(), key=lambda kv: -len(kv[0]))
    e = lambda w: VS.english(w, T)
    check(e("டைரக்டர்") == "director" and e("டைரக்டருக்கு") == "directorஉக்கு", "director, and director + its Tamil ending")
    check(e("ஸ்கிரிப்ட்லயே") == "scriptலயே" and e("ஹீரோவோட") == "heroவோட", "Tamil endings stay in Tamil")
    check(e("ரிசல்ட்?") == "result?", "punctuation is kept")
    check(e("கார்த்திக்") == "கார்த்திக்" and e("பாடினார்") == "பாடினார்", "a Tamil word that only starts like one stays (Karthik, sang)")
    full = dict(VS.english_table())
    check(len(full) > 150 and "சீன்" not in full, "the niche list is read; சீன் is left out (சீனா is China)")


def shape():
    texts = ["F1 படத்துல பிராட் பிட் ஓட்டின கார், F1 காரே இல்ல.", "ஆனா ட்ராக் நிஜம். அப்போ எது பொய்?",
             "அது F2 கார்.", "அடுத்த ரகசியம், காருக்குள்ள ஒளிஞ்சிருக்கு.", "கமெண்ட்ல சொல்லுங்க."]
    roles = [VS.role_for(k, len(texts), texts, kind) for k, kind in enumerate(["title", "track", "layers", "standoff", "end"])]
    check(roles == ["hook", "build", "answer", "tease", "ask"], f"the reel's shape: {roles}")
    check(VS.role_mood("tease") == "suspense" and VS.role_mood("tease", "calm") == "calm", "a screen's own mood wins over its role")
    ph = VS.phrases("இதுக்கு பேரு ப்ராக்டிகல் ஃபிலிம்மேக்கிங். ரிசல்ட்? பிராட் பிட் கேரியர்லயே பெரிய ஹிட்.", N)
    check([p["end"] for p in ph] == ["sentence", "question", "line"], f"sentence, question, line: {[p['end'] for p in ph]}")
    check(ph[2]["answer"] and not ph[0]["answer"], "the phrase after a question is its answer")
    reqs = VS.phrase_requests(ph, N)
    check(all(r[3].count("<prosody") <= 1 for r in reqs), "one style change per request (the service refuses two)")
    check(reqs[1][4][-1].endswith("?") and reqs[2][4][-1].endswith("."), "a question keeps its ?, the line ends with a full stop")
    check("practical filmmaking." in " ".join(reqs[0][4]), "English words go to the free voice in English")
    head_hz = lambda r: int(r[1].replace("Hz", ""))
    check(head_hz(reqs[2]) > head_hz(reqs[0]), "the answer starts higher than an ordinary phrase")
    check(VS.cache_key("a", "v", "hook") != VS.cache_key("a", "v", "tease"), "each role is kept as its own take")
    c = VS.cfg()
    check(c.get("enabled") is False and all(isinstance(k, str) for k in c), "the switch is read (enabled: false until Harish says yes)")


def timing():
    spoken = ["directorஉக்கு", "ஜோசப்"]
    said = [{"w": "director", "t": 0.1, "d": 0.4}, {"w": "உக்கு", "t": 0.5, "d": 0.2}, {"w": "ஜோசப்", "t": 0.8, "d": 0.3}]
    w = VS.align(["டைரக்டருக்கு", "ஜோசப்,"], spoken, said)
    check(len(w) == 2 and w[0]["w"] == "டைரக்டருக்கு" and abs(w[0]["d"] - 0.6) < 1e-6, "an English word said as two pieces times one written word")
    check(w[1]["w"] == "ஜோசப்", "subtitle words carry no punctuation")
    w = VS.align(["அ", "ஆ"], ["அ", "ஆ"], [{"w": "அ", "t": 0.0, "d": 0.2}])
    check(w[1]["t"] >= 0.2, "a word the service did not time sits right after the one before")
    sr = VS.SR
    tone = lambda s: 0.3 * np.sin(2 * np.pi * 150 * np.arange(int(s * sr)) / sr)
    p1 = (np.concatenate([np.zeros(int(0.15 * sr)), tone(0.5), np.zeros(int(0.2 * sr))]), [{"w": "அ", "t": 0.15, "d": 0.5}])
    y, ws = VS.trim(p1[0], sr, p1[1])
    check(abs(ws[0]["t"] - 0.02) < 0.01 and len(y) / sr < 0.62, "the service's own silence is cut; word times move with it")
    y2, ws2 = VS.assemble([(y, ws), (tone(0.4), [{"w": "ஆ", "t": 0.0, "d": 0.4}])], [0.3, 0.0])
    check(abs(ws2[1]["t"] - (len(y) / sr + 0.3)) < 0.002, "the second phrase starts after the first and its pause")
    out = VS.lift_heads(y2, sr, ws2, [(0, 4.0), (1, 4.0)])
    check(np.max(np.abs(out)) > np.max(np.abs(y2)) * 1.4, "the head word is lifted about 4 dB")


def meaning():
    check(VS.head_len(["ஒரு", "படம்", "வந்துச்சு"]) == 2, "the head of a phrase takes the word after ஒரு with it")
    check(VS.focus_of(["இந்த", "படம்", "தியேட்டர்ல", "தான்", "ஓடுச்சு"]) == 2, "the meaning word: the one தான் points back to")
    check(VS.focus_of(["அவன்", "எப்படி", "அங்க", "போனான்"]) == 1, "the meaning word: a question word")
    check(VS.focus_of(["இது", "எப்படி", "நடந்துச்சு"]) is None, "a question word already in the lifted head needs no more")
    check(VS.focus_of(["படம்", "வந்துச்சு"]) is None, "no meaning word is forced on a plain phrase")


def size():
    c = {"character": {"enabled": True, "formant": 0.9, "voice_hz": -32}}
    check(VS.size_of(c) == (0.9, -32.0) and VS.size_of({}) == (1.0, 0.0), "our narrator's size is read from the settings")
    check(VS.polish_chain(c).startswith("asetrate=43200,aresample=48000,"), "the size is set once, at the start of the polish")
    check(not VS.polish_chain({}).startswith("asetrate"), "no size change when the character is off")
    ph = VS.phrases("அந்த படம் ரிலீஸ் ஆச்சு. அப்புறம் என்ன ஆச்சு?", N)
    plain, big = VS.phrase_requests(ph, N), VS.phrase_requests(ph, N, 0.9, -32)
    rate = lambda r: int(r.rstrip("%"))
    check(all(abs((1 + rate(b[0]) / 100) * 0.9 - (1 + rate(a[0]) / 100)) < 0.011 for a, b in zip(plain, big)),
          "the free voice speaks 1/0.9 faster, so the slower read lands at the planned pace")
    check(all(int(b[1][:-2]) == int(a[1][:-2]) - 32 for a, b in zip(plain, big)) and "pitch='-" in big[0][3] + big[-1][3],
          "the free voice speaks lower by voice_hz itself (no pitch tool on the whole line)")


def throat():
    sr = 16000
    rng = np.random.default_rng(5)
    t = np.arange(int(0.8 * sr)) / sr
    f0 = 120 * (1 + 0.01 * rng.standard_normal(len(t))).cumsum() / np.arange(1, len(t) + 1)
    ph = 2 * np.pi * np.cumsum(f0) / sr
    y = sum(0.3 / k * np.sin(k * ph) for k in range(1, 12)) * np.minimum(1, np.minimum(t, 0.8 - t) / 0.05)
    y = np.concatenate([np.zeros(sr // 5), y, np.zeros(sr // 5)])
    P = VS._pulses(y, sr)
    same = VS.psola(y, sr, P, lambda x: np.ones_like(np.asarray(x, dtype=float)))
    check(np.array_equal(same, y), "where nothing is reshaped the voice comes back exactly as it was")
    low = VS.psola(y, sr, P, lambda x: np.full_like(np.asarray(x, dtype=float), 2 ** (-3 / 12)))
    import parselmouth
    med = lambda z: float(np.median([f for f in parselmouth.Sound(z, sr).to_pitch_ac(0.01, 50, 400).selected_array["frequency"] if f > 0]))
    check(len(low) == len(y) and abs(12 * np.log2(med(low) / med(y)) + 3) < 0.4, "the reshaping lowers the pitch 3 semitones, same length")
    words = [{"w": "அ", "t": 0.25, "d": 0.3}, {"w": "ஆ", "t": 0.6, "d": 0.35}]
    out, ends = VS.humanize(y, sr, words, [(0.2, 1.0, "end")], [0], {}, N)
    check(len(out) == len(y) and len(ends) == 1 and 0.9 < ends[0] <= 1.0, "the throat keeps the length and finds where the voice ends")
    check(med(out[int(0.78 * sr):int(0.86 * sr)]) < med(y[int(0.78 * sr):int(0.86 * sr)]) * 0.955, "the phrase sinks as it ends")
    steady = lambda z: float(np.mean(parselmouth.Sound(z[int(0.88 * sr):int(0.99 * sr)], sr).to_pitch_ac(0.01, 50, 400).selected_array["frequency"] > 0))
    check(steady(out) < steady(y) * 0.5, "and ends in a creak: beats too uneven to hold a steady pitch")
    br = VS.breath(out, sr, ends, {}, N, 7)
    check(len(br) == len(out) and np.max(np.abs(br)) < 1.0 and np.array_equal(br[:sr // 10], out[:sr // 10]),
          "the breath follows the voice: none in the silence, no clipping")
    check(np.array_equal(br, VS.breath(out, sr, ends, {}, N, 7)), "same line, same breath (seeded)")


if __name__ == "__main__":
    pause_rules()
    english_words()
    shape()
    timing()
    meaning()
    size()
    throat()
    print("all ok" if not check.failed else f"{check.failed} failed")
    sys.exit(1 if check.failed else 0)
