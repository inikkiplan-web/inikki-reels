"""Studio voice: makes the free Microsoft voice sound like a storyteller in a studio (Harish, 9 Dec 2026; AGENT.md 4.4).

Measured on six ElevenLabs lines against the same lines in the free voice (scratch study, 9 Dec):
  pauses      ElevenLabs breaks a line into phrases of 2-5 words, 200-430 ms apart, after "in/at" words
              (-ல, -யில), after a whole date or name; the free voice runs on without a breath.
  melody      the pitch moves about 50% more from word to word (3.3 vs 2.2 semitones).
  emphasis    the loudest words stand out twice as much (word loudness spread 2.9 vs 1.45 dB).
  tone        the free voice comes at 24 kHz / 48 kbps: thinner low end, about 6 dB less "air" above 5 kHz.
  speed       inside words both speak at the same speed (18.5 letters a second); only the pauses differ.

So the whole line is still spoken in ONE take (its natural sentence tune is kept, nothing is stitched), then:
  1. melody widened around the voice's own middle (Praat PSOLA, length unchanged)          [needs praat-parselmouth]
  2. the take is opened at phrase points and a pause is placed there (cut in the quietest spot near the word edge)
  3. the strongest word of each phrase is lifted a few dB (smooth, no clicks)
  4. polished: warmth, less boxiness, presence, air (exciter), gentle compression, de-ess, 48 kHz
Every step fails soft: a step that cannot run is skipped and the line is still spoken. No randomness (CLAUDE.md rule 2).
Settings: config/engine.yaml voice.studio (on/off, mood, the moods). A plan or screen may name a mood.
"""
import json, os, re, subprocess, sys
import numpy as np

SR = 48000
VERSION = "s1"                       # bump when the sound changes, so cached lines are made again

# Word endings after which ElevenLabs pauses (Tamil "in/at/on", "to", quote "that ...")
PLACE_END = ("ல", "லே", "யில", "யில்", "த்தில்", "த்துல", "ல்ல")
SOFT_END = ("க்கு", "ட்டு", "னு", "ன்னு", "ப்போ", "ம்போது", "ச்சு", "ங்க", "ரு")
# Number words that run on into the next (ஆயிரத்து தொள்ளாயிரத்து ...): never pause after them
RUN_ON = ("யிரத்து", "த்தி", "த்து", "ற்று")      # numbers and "of" words (மதுரை பக்கத்து கிராமத்து ...)
# Words that lean on the next word (one, the same, this, new, first, real): never pause after them
LEANS = {"ஒரு", "ஒரே", "அந்த", "இந்த", "எந்த", "புது", "புதிய", "முதல்", "நிஜ", "பெரிய", "சின்ன", "ரொம்ப", "மிக", "அது", "இது",
         "ரெண்டு", "மூணு", "நாலு", "அஞ்சு", "ஆறு", "ஏழு", "எட்டு", "ஒம்பது", "பத்து", "நூறு"}
# Little words that belong to the word before them (only, also, itself): never pause before them
CLINGS = {"தான்", "தான", "கூட", "மட்டும்", "மாதிரி", "போல", "ஆச்சு", "இல்ல", "வேணாம்"}
PUNCT_PAUSE = {".": 1.25, "!": 1.25, "?": 1.3, "…": 1.4, ":": 1.0, ";": 1.0, "—": 1.0, "-": 0.0, ",": 0.85}


def cfg():
    try:
        import yaml
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        with open(os.path.join(root, "config", "engine.yaml"), encoding="utf-8") as f:
            return ((yaml.safe_load(f) or {}).get("voice") or {}).get("studio") or {}
    except Exception:
        return {}


def mood_settings(mood=None, c=None):
    c = c if c is not None else cfg()
    moods = c.get("moods") or {}
    name = mood if mood in moods else c.get("mood", "narrator")
    m = dict(DEFAULT_MOOD)
    m.update(moods.get(name) or {})
    m["name"] = name
    return m


DEFAULT_MOOD = {"rate": "+30%", "pitch": "-2Hz", "melody": 1.4, "pause": 1.0, "base_pause": 0.33,
                "max_words": 6, "emphasis_db": 4.0, "warmth_db": 2.0, "air_db": 2.5, "final_pause": 0.0}


# ---------------------------------------------------------------- 1. where the pauses go
def _clean(w):
    return re.sub(r"[^\w஀-௿]+$", "", w)


def breaks(words, text, mood):
    """[(index_after_which_to_pause, seconds)]. Uses the written line for punctuation when the words line up."""
    toks = text.split()
    punct = [""] * len(words)
    if len(toks) == len(words):
        for i, t in enumerate(toks):
            m = re.search(r"([.,!?…:;—]+)$", t)
            punct[i] = m.group(1)[-1] if m else ""
    base, scale, most = float(mood["base_pause"]), float(mood["pause"]), int(mood["max_words"])
    out, run, best, soft = [], 0, None, None
    for i in range(len(words) - 1):
        w = _clean(words[i]["w"])
        run += 1
        p = punct[i]
        if p and PUNCT_PAUSE.get(p, 0):
            out.append((i, base * PUNCT_PAUSE[p] * scale)); run, best, soft = 0, None, None
            continue
        nxt = _clean(words[i + 1]["w"])
        ok = not w.endswith(RUN_ON) and w not in LEANS and nxt not in CLINGS and len(nxt) > 1 and len(words) - i - 1 >= 2
        if ok and w.endswith(PLACE_END) and run >= 2:
            out.append((i, base * 1.1 * scale)); run, best, soft = 0, None, None
            continue
        if ok and run >= 2:
            best = i
            if w.endswith(SOFT_END):
                soft = i
        if run >= most and (soft or best) is not None:
            at = soft if soft is not None else best
            out.append((at, base * 0.7 * scale)); run, best, soft = i - at, None, None
    return out


# ---------------------------------------------------------------- 2. melody (PSOLA, length unchanged)
def widen_melody(y, sr, factor):
    if abs(factor - 1.0) < 0.02:
        return y
    try:
        import parselmouth
        from parselmouth.praat import call
    except Exception:
        print("studio voice: melody step skipped (praat-parselmouth not installed)", file=sys.stderr)
        return y
    snd = parselmouth.Sound(y.astype(np.float64), sr)
    man = call(snd, "To Manipulation", 0.01, 70, 400)
    tier = call(man, "Extract pitch tier")
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=400).selected_array["frequency"]
    voiced = pitch[pitch > 0]
    if len(voiced) < 10:
        return y
    mid = float(np.median(voiced))
    call(tier, "Formula", f"{mid} * (self / {mid}) ^ {factor}")
    call([tier, man], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)").values[0]
    n = min(len(out), len(y))
    res = np.zeros_like(y)
    res[:n] = out[:n]
    return res


# ---------------------------------------------------------------- 3. pauses and emphasis
def _quiet_point(y, sr, t, span=0.05):
    """The quietest 5 ms spot within +-span of t (so a cut never lands inside a sound)."""
    a, b = max(0, int((t - span) * sr)), min(len(y), int((t + span) * sr))
    if b - a < int(0.01 * sr):
        return int(t * sr)
    win = int(0.005 * sr)
    e = np.convolve(y[a:b] ** 2, np.ones(win) / win, mode="same")
    return a + int(np.argmin(e))


def open_pauses(y, sr, words, cuts):
    """Insert silence at the chosen word gaps. Returns (audio, words with new times)."""
    if not cuts:
        return y, words
    fade = int(0.012 * sr)
    pieces, shift, last, new = [], 0.0, 0, [dict(w) for w in words]
    for idx, secs in sorted(cuts):
        edge = (words[idx]["t"] + words[idx]["d"] + words[idx + 1]["t"]) / 2
        at = _quiet_point(y, sr, edge)
        seg = y[last:at].copy()
        if len(seg) > fade * 2:
            seg[-fade:] *= np.linspace(1, 0, fade)
            if last:
                seg[:fade] *= np.linspace(0, 1, fade)
        pieces += [seg, np.zeros(int(secs * sr))]
        shift += secs
        for k in range(idx + 1, len(new)):
            new[k]["t"] = words[k]["t"] + shift
        last = at
    tail = y[last:].copy()
    if len(tail) > fade:
        tail[:fade] *= np.linspace(0, 1, fade)
    pieces.append(tail)
    return np.concatenate(pieces), new


def emphasise(y, sr, words, cuts, db):
    """Lift the loudest word of each phrase by `db`, with a smooth 40 ms ramp."""
    if db <= 0 or not words:
        return y
    ends = sorted(i for i, _ in cuts) + [len(words) - 1]
    start, g = 0, np.ones(len(y))
    ramp = int(0.04 * sr)
    for end in ends:
        best, top = None, -1.0
        for k in range(start, end + 1):
            a, b = int(words[k]["t"] * sr), int((words[k]["t"] + words[k]["d"]) * sr)
            if b > a and b <= len(y):
                e = float(np.sqrt(np.mean(y[a:b] ** 2)))
                if e > top:
                    best, top = (a, b), e
        if best and end - start >= 1:
            a, b = best
            lift = 10 ** (db / 20)
            env = np.ones(b - a + 2 * ramp) * lift
            env[:ramp] = np.linspace(1, lift, ramp)
            env[-ramp:] = np.linspace(lift, 1, ramp)
            a0 = max(0, a - ramp)
            seg = env[(a0 - (a - ramp)):][: len(g) - a0]
            g[a0:a0 + len(seg)] = np.maximum(g[a0:a0 + len(seg)], seg)
        start = end + 1
    return y * g


# ---------------------------------------------------------------- 4. polish
def polish_chain(mood):
    w, air = float(mood["warmth_db"]), float(mood["air_db"])
    return ",".join([
        "highpass=f=70",
        f"equalizer=f=150:t=q:w=0.9:g={w}",          # chest / warmth
        "equalizer=f=450:t=q:w=1.2:g=-2",             # less boxy
        "equalizer=f=3200:t=q:w=1.0:g=1.5",           # presence: words stand forward
        "aexciter=amount=2.5:drive=5:blend=0:freq=5000:ceil=18000",   # rebuild the air the 24 kHz source lacks
        f"treble=g={air}:f=8000",
        "deesser=i=0.35",
        "acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5",
    ])


def _ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def _read(path, sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def _write_wav(y, sr, path):
    import wave
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)


def studio(mp3, words, text, out_wav, mood=None):
    """The free voice's take -> the studio take. Returns (out_wav, words). Falls back to the plain take on any error."""
    m = mood_settings(mood)
    try:
        y = _read(mp3, SR)
        steps = []
        try:
            y = widen_melody(y, SR, float(m["melody"])); steps.append("melody")
        except Exception as e:
            print("studio voice: melody skipped:", str(e)[:100], file=sys.stderr)
        cuts = breaks(words, text, m) if len(words) > 1 else []
        y, words2 = open_pauses(y, SR, words, cuts); steps.append(f"{len(cuts)} pauses")
        if m.get("final_pause"):
            y = np.concatenate([y, np.zeros(int(float(m["final_pause"]) * SR))])
        raw, pol = out_wav + ".raw.wav", out_wav + ".pol.wav"
        _write_wav(y * 0.7, SR, raw)
        try:                                     # polish first, so the compressor cannot flatten the emphasis after it
            _ffmpeg(["-i", raw, "-af", polish_chain(m), "-ar", str(SR), pol]); steps.append("polish")
            y = _read(pol, SR)
        except Exception as e:
            print("studio voice: polish skipped:", str(e)[:100], file=sys.stderr)
        y = emphasise(y, SR, words2, cuts, float(m["emphasis_db"]))
        peak = float(np.max(np.abs(y))) or 1.0
        _write_wav(y * min(1.0, 0.89 / peak), SR, out_wav)
        for f in (raw, pol):
            if os.path.exists(f):
                os.remove(f)
        json.dump(words2, open(out_wav + ".json", "w", encoding="utf-8"), ensure_ascii=False)
        print(f"studio voice ({m['name']}): " + ", ".join(steps), file=sys.stderr)
        return out_wav, words2
    except Exception as e:                       # fail soft: the plain take
        print("studio voice: plain take used:", str(e)[:160], file=sys.stderr)
        return mp3, words


def cache_key(text, voice, mood):
    import hashlib
    m = mood_settings(mood)
    return hashlib.sha1(f"{VERSION}|{voice}|{json.dumps(m, sort_keys=True)}|{text}".encode()).hexdigest()[:16]
