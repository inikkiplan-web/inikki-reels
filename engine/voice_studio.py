"""Studio voice v2: the free Microsoft voice performs like a storyteller (Harish, 9 Dec 2026; AGENT.md 4.4).

What a listener hears in our ElevenLabs takes, measured word by word on six lines (scratch study, 9 Dec):
  * every phrase is its own small arc: its FIRST word starts high, loud and a little stretched, the phrase falls,
    the voice stops in clean silence (0.2-0.43 s), then jumps back up for the next phrase. That reset keeps people listening.
  * a line lands low and slow on its last word, like someone who knows the ending.
  * pauses come after "in/at" words, after a whole name or date, never inside a number, never after ஒரு or before தான்.
  * no breathing sounds: the pauses are silence. Speed inside words is the same as the free voice.
What the free voice did wrong: one flat take with the pitch drifting down; English words written in Tamil letters
(டைரக்டர், ஸ்கிரீன்ப்ளே) read with Tamil letter rules; thin 48 kbps sound.

So, for each line:
  1. English words go to the free voice in English letters (niches/<niche>/knowledge/free_voice_english.yaml), so it says
     them the way Chennai does. Subtitles keep the Tamil spelling.
  2. The line is split into phrases (rules above). Each phrase is one request to the free voice: its first word lifted
     (higher, louder, slower), the rest at the phrase's own pitch, the last phrase landing lower and slower. The service
     allows one change of speaking style per request, which is exactly a phrase's head and body.
  3. Phrases are joined with silences sized by what ends them: phrase, sentence, a question left hanging, a tease.
  4. The reel has a shape: hook (first line), build, tease (a line that ends on ... or a "standoff" screen), the answer
     after a question, and the closing ask. Each takes a mood (config: voice.studio.roles); a screen may name its own.
  5. Our own narrator: the free voice made deeper and fuller (Praat "Change gender": vocal size, pitch, melody range).
  6. Studio polish: warmth, presence, a little air, gentle compression. 96 kbps from the service, not 48.
Every step fails soft: the caller gets an error and speaks the plain free voice. No randomness (CLAUDE.md rule 2).
"""
import asyncio, hashlib, json, os, re, subprocess, sys
import numpy as np

SR = 48000
VERSION = "s4"                       # bump when the sound changes, so kept lines are made again

# ---------------------------------------------------------------- phrase rules (Tamil)
PLACE_END = ("ல", "லே", "யில", "யில்", "த்தில்", "த்துல", "ல்ல")        # in / at
SOFT_END = ("க்கு", "ட்டு", "னு", "ன்னு", "ப்போ", "ம்போது", "ச்சு", "ங்க", "ரு")
RUN_ON = ("யிரத்து", "த்தி", "த்து", "ற்று")      # numbers and "of" words (மதுரை பக்கத்து கிராமத்து ...)
LEANS = {"ஒரு", "ஒரே", "அந்த", "இந்த", "எந்த", "புது", "புதிய", "முதல்", "நிஜ", "பெரிய", "சின்ன", "ரொம்ப", "மிக", "அது", "இது",
         "ரெண்டு", "மூணு", "நாலு", "அஞ்சு", "ஆறு", "ஏழு", "எட்டு", "ஒம்பது", "பத்து", "நூறு"}
CLINGS = {"தான்", "தான", "கூட", "மட்டும்", "மாதிரி", "போல", "ஆச்சு", "இல்ல", "வேணாம்"}
SENT_END = re.compile(r"[.!?…]+[\"')]*$")
# Where the push goes (measured on our ElevenLabs lines, 9 Dec): the first word that carries meaning (not ஒரு/அந்த ...),
# the word before தான்/மட்டும்/கூட, the last part of a number, a question word, ஒரே / நிஜ.
HEAD_SKIP = {"ஒரு", "அந்த", "இந்த", "அது", "இது"}
POINTS_BACK = {"தான்", "தானே", "மட்டும்", "கூட"}
QUESTION = ("எது", "எதுக்கு", "எங்க", "யாரு", "யார்", "ஏன்", "எப்படி", "என்ன", "எத்தனை", "எவ்வளவு", "எப்போ", "எந்த")
INTENSE = {"ஒரே", "நிஜ", "நிஜமா", "ரொம்ப", "செம"}
NUMBER = ("ஒண்ணு", "ரெண்", "மூணு", "நாலு", "அஞ்சு", "ஆறு", "ஏழு", "எட்டு", "ஒம்பது", "பத்து", "பதின", "இருபத", "முப்ப",
          "நாப்ப", "அம்ப", "அறுப", "எழுப", "எண்ப", "தொண்", "நூறு", "நூத்", "ஆயிர", "தொள்ளாயிர", "லட்ச", "கோடி")


def is_number(tok):
    w = _clean(tok)
    return bool(re.search(r"\d", w)) or w.startswith(NUMBER)


def head_len(tokens):
    """How many words the lifted head of a phrase takes: ஒரு வீடியோ, not just ஒரு."""
    n = 0
    while n < len(tokens) - 1 and _clean(tokens[n]) in HEAD_SKIP:
        n += 1
    return n + 1


def focus_of(tokens):
    """The word that carries the meaning inside a phrase, when it is not the head (None if the head is enough)."""
    clean = [_clean(t) for t in tokens]
    h = head_len(tokens)
    for j in range(1, len(clean)):                       # X தான்: X is the point
        if clean[j] in POINTS_BACK and j - 1 >= h:
            return j - 1
    for j, w in enumerate(clean):                        # a question word
        if j >= h and w.startswith(QUESTION):
            return j
    j = 0
    while j < len(clean):                                # the last part of a number
        if is_number(clean[j]):
            e = j
            while e + 1 < len(clean) and is_number(clean[e + 1]):
                e += 1
            if e > j and e >= h:
                return e
            j = e + 1
        else:
            j += 1
    for j, w in enumerate(clean):
        if j >= h and w in INTENSE:
            return j
    return None

# Tamil endings that may follow an English word (டைரக்டருக்கு, ஸ்கிரிப்ட்லயே, ஹீரோவோட)
VOWEL_SIGN = {"ா": "ஆ", "ி": "இ", "ீ": "ஈ", "ு": "உ", "ூ": "ஊ", "ெ": "எ", "ே": "ஏ", "ை": "ஐ", "ொ": "ஒ", "ோ": "ஓ", "ௌ": "ஔ"}
ENDINGS = {"", "ல", "ல்ல", "லயே", "லேயே", "ல்லயே", "ல்லாம்", "க்கு", "க்கும்", "க்கா", "க்குத்தான்", "ஐ", "ஐயே", "உக்கு", "உக்கும்",
           "உக்கா", "ஓட", "ஓடு", "ஆ", "ஆவே", "உம்", "ஏ", "யே", "னு", "ன்னு", "கள்", "களுக்கு", "ஸ்", "இல", "ஆல",
           "வுக்கு", "வுக்கே", "வோட", "வை", "வும்", "வா", "வுல", "வே"}


def cfg():
    try:
        import yaml
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        with open(os.path.join(root, "config", "engine.yaml"), encoding="utf-8") as f:
            return ((yaml.safe_load(f) or {}).get("voice") or {}).get("studio") or {}
    except Exception:
        return {}


DEFAULT_MOOD = {"rate": 28, "pitch_hz": 0, "volume": 0, "lift_hz": -4, "lift_rate": -14, "lift_volume": 15, "hang_hz": 8,
                "decline_hz": 3, "landing_hz": -3, "landing_rate": -8, "pause": 1.0, "max_words": 5, "lift_db": 4.0}


def mood_settings(mood=None, c=None):
    c = c if c is not None else cfg()
    moods = c.get("moods") or {}
    name = mood if mood in moods else c.get("mood", "narrator")
    m = dict(DEFAULT_MOOD)
    m.update(moods.get(name) or {})
    m["name"] = name
    return m


# ---------------------------------------------------------------- 1. English words
_TABLE = None


def english_table():
    global _TABLE
    if _TABLE is None:
        _TABLE = []
        try:
            import yaml
            from engine.settings import niche_dir
            p = niche_dir() / "knowledge" / "free_voice_english.yaml"
            words = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("words") or {}
            _TABLE = sorted(((str(k), str(v)) for k, v in words.items()), key=lambda kv: -len(kv[0]))
        except Exception as e:
            print("studio voice: English word list not read:", str(e)[:100], file=sys.stderr)
    return _TABLE


def english(token, table=None):
    """டைரக்டருக்கு -> directorஉக்கு; a word not on the list (or a native word that only starts like one) is kept."""
    table = english_table() if table is None else table
    m = re.match(r"^([^஀-௿]*)([஀-௿]+)(.*)$", token)
    if not m:
        return token
    lead, core, tail = m.groups()
    for stem, eng in table:
        if core.startswith(stem) and core[len(stem):] in ENDINGS:
            return lead + eng + core[len(stem):] + tail
        if stem.endswith("்") and len(core) >= len(stem) and core.startswith(stem[:-1]) and core[len(stem) - 1] in VOWEL_SIGN:
            rest = VOWEL_SIGN[core[len(stem) - 1]] + core[len(stem):]
            if rest in ENDINGS:
                return lead + eng + rest + tail
    return token


# ---------------------------------------------------------------- 2. phrases and the reel's shape
def _clean(w):
    return re.sub(r"[^\w஀-௿]+$", "", w)


def breaks(words, text, mood):
    """[(index_after_which_to_pause, seconds)] (the phrase rules; tested)."""
    toks = text.split()
    punct = [""] * len(words)
    if len(toks) == len(words):
        for i, t in enumerate(toks):
            m = re.search(r"([.,!?…:;—]+)$", t)
            punct[i] = m.group(1)[-1] if m else ""
    base, scale, most = 0.33, float(mood["pause"]), int(mood["max_words"])
    stop, nxt_stop = len(words) - 1, [0] * len(words)          # where the next punctuation (or the line) ends
    for i in range(len(words) - 1, -1, -1):
        if punct[i]:
            stop = i
        nxt_stop[i] = stop
    out, run, best, soft = [], 0, None, None
    for i in range(len(words) - 1):
        w = _clean(words[i]["w"])
        run += 1
        if punct[i]:
            out.append((i, base * (1.25 if punct[i] in ".!?…" else 0.9) * scale)); run, best, soft = 0, None, None
            continue
        nxt = _clean(words[i + 1]["w"])
        ok = not w.endswith(RUN_ON) and w not in LEANS and nxt not in CLINGS and len(nxt) > 1 and nxt_stop[i + 1] - i >= 2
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


def phrases(text, mood):
    """The line as phrases: [{"tokens": [...], "end": phrase|comma|sentence|question|tease|line, ...}]."""
    toks = text.split()
    if not toks:
        return []
    cuts = {i for i, _ in breaks([{"w": t} for t in toks], text, mood)}
    out, cur = [], []
    for i, t in enumerate(toks):
        cur.append(t)
        last = i == len(toks) - 1
        if i in cuts or last:
            end = "line" if last else "phrase"
            if t.endswith(("...", "…")) and not last:
                end = "tease"
            elif t.endswith("?") and not last:
                end = "question"
            elif SENT_END.search(t) and not last:
                end = "sentence"
            elif t.endswith(",") and not last:
                end = "comma"
            out.append({"tokens": cur, "end": end, "q": t.endswith("?")})
            cur = []
    for k, p in enumerate(out):              # the phrase right after a question is its answer
        p["answer"] = k > 0 and out[k - 1]["end"] == "question"
        p["sentence_start"] = k == 0 or out[k - 1]["end"] in ("sentence", "question", "tease")
    return out


PAUSE = {"phrase": 0.26, "comma": 0.30, "sentence": 0.55, "question": 0.75, "tease": 0.85, "line": 0.0}


def role_for(k, n, texts, kind=None):
    """The reel's shape: hook, build, tease, answer, ask."""
    text = texts[k].strip()
    if kind in ("standoff", "tease", "teaser") or text.endswith(("...", "…")):
        return "tease"
    if k == 0:
        return "hook"
    if n >= 3 and k == n - 1:
        return "ask"
    if texts[k - 1].strip().endswith("?"):
        return "answer"
    return "build"


def role_mood(role, mood=None, c=None):
    """A screen's own mood wins; else the role's mood (config voice.studio.roles); else the series mood."""
    c = c if c is not None else cfg()
    if mood:
        return mood
    return ((c.get("roles") or {}).get(role)) or c.get("mood", "narrator")


# ---------------------------------------------------------------- 3. speaking each phrase
def _pct(v):
    return f"{int(round(v)):+d}%"


def _hz(v):
    return f"{int(round(v)):+d}Hz"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def phrase_requests(ph, m, f=1.0, shift=0.0):
    """For each phrase: (head rate, head pitch, head volume, markup, spoken tokens). The head word is lifted (the one
    style change a request may have), the body sits at the phrase's own pitch, sentence ends land lower and slower.
    f, shift: our narrator's size (size_of): the free voice speaks 1/f faster and shift Hz lower, as the size change
    then slows it by f."""
    R = lambda v: _pct(((1 + v / 100) / f - 1) * 100)
    H = lambda v: _hz(v + shift)
    out, level = [], 0.0
    for k, p in enumerate(ph):
        if p["sentence_start"]:
            level = 0.0
        spoken = [english(t) for t in p["tokens"]]
        end_mark = "?" if p["q"] else {"sentence": ".", "line": ".", "tease": "..."}.get(p["end"], ",")
        spoken[-1] = re.sub(r"[.,!?…:;—]+$", "", spoken[-1]) + end_mark
        body_pitch, body_rate = m["pitch_hz"] + level, m["rate"]
        lift_hz, lift_vol, lift_rate = m["lift_hz"], m["lift_volume"], m["lift_rate"]
        if p["answer"]:
            lift_hz, lift_vol, lift_rate = lift_hz + 3, lift_vol + 10, lift_rate - 6
        if p["end"] in ("sentence", "tease", "line") and not p["q"]:
            body_pitch += m["landing_hz"]
            body_rate += m["landing_rate"]
        else:                                # a phrase inside a sentence hangs a little: it is not the end yet
            body_pitch += m.get("hang_hz", 0)
        h = head_len(p["tokens"])
        head, body = " ".join(spoken[:h]), spoken[h:]
        markup = _esc(head)
        if body:
            markup += (f" </prosody><prosody rate='{R(body_rate)}' pitch='{H(body_pitch)}' volume='{_pct(m['volume'])}'>"
                       + _esc(" ".join(body)))
        out.append((R(m["rate"] + lift_rate), H(m["pitch_hz"] + level + lift_hz), _pct(m["volume"] + lift_vol), markup, spoken))
        level -= m["decline_hz"]
    return out


_FORMAT = "audio-24khz-96kbitrate-mono-mp3"     # twice the default 48 kbps; the service allows it


def _edge():
    """The free voice's client, trusting the runner's certificate file when one is set (as engine/render/audio.py does)."""
    ca = os.environ.get("SSL_CERT_FILE")
    if ca and os.path.exists(ca) and "edge_tts" not in sys.modules:
        import certifi
        certifi.where = lambda: ca
    import edge_tts
    return edge_tts


async def _tts(markup, out, voice, rate, pitch, volume, tries=3):
    import aiohttp
    edge_tts = _edge()
    orig = aiohttp.ClientWebSocketResponse.send_str

    async def send_str(self, data, *a, **k):
        return await orig(self, data.replace("audio-24khz-48kbitrate-mono-mp3", _FORMAT), *a, **k)
    for attempt in range(tries):
        words = []
        try:
            aiohttp.ClientWebSocketResponse.send_str = send_str
            c = edge_tts.Communicate("x", voice, rate=rate, pitch=pitch, volume=volume, boundary="WordBoundary",
                                     proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None)
            c.texts = [markup.encode("utf-8")]
            with open(out, "wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        words.append({"w": ch["text"], "t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7})
            return words
        except Exception:
            if attempt == tries - 1:
                raise
            await asyncio.sleep(1.5 + attempt * 2)
        finally:
            aiohttp.ClientWebSocketResponse.send_str = orig


def _read(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def _write_wav(y, sr, path):
    import wave
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)


def align(tokens, spoken, said):
    """Word times for the WRITTEN tokens from the service's times for what it was given (an English word may come back
    split, a Tamil ending as its own word). One {"w","t","d"} per token, in order."""
    joined, spans = "", []
    for s in spoken:
        start = len(joined) + (1 if joined else 0)
        joined = (joined + " " + s) if joined else s
        spans.append((start, len(joined)))
    owner, cursor = [[] for _ in tokens], 0
    for w in said:
        at = joined.find(w["w"], cursor) if w["w"] else -1
        if at < 0:
            continue
        cursor = at + len(w["w"])
        for k, (a, b) in enumerate(spans):
            if a <= at < b:
                owner[k].append(w)
                break
    out = []
    for k, t in enumerate(tokens):
        if owner[k]:
            s = min(w["t"] for w in owner[k]); e = max(w["t"] + w["d"] for w in owner[k])
            out.append({"w": _clean(t), "t": s, "d": e - s})
        else:
            out.append({"w": _clean(t), "t": None, "d": 0.0})
    for k, w in enumerate(out):              # a token the service did not time sits right after the one before
        if w["t"] is None:
            prev = out[k - 1] if k else None
            w["t"], w["d"] = ((prev["t"] + prev["d"]) if prev else 0.0), 0.12
    return out


def trim(y, sr, words, floor_db=-45):
    """Cut the silence the service puts around a phrase; word times move with it."""
    if not len(y):
        return y, words
    thr = 10 ** (floor_db / 20) * max(1e-9, float(np.max(np.abs(y))))
    idx = np.where(np.abs(y) > thr)[0]
    if not len(idx):
        return y, words
    a = max(0, idx[0] - int(0.02 * sr)); b = min(len(y), idx[-1] + int(0.06 * sr))
    shift = a / sr
    return y[a:b], [{**w, "t": max(0.0, w["t"] - shift)} for w in words]


def assemble(pieces, pauses, sr=SR, spans=None):
    """Phrases joined by silences. pieces: [(audio, words)], pauses: seconds after each. Returns (audio, words); `spans`
    (a list) gets each phrase's (start, end) in seconds."""
    out, words, t = [], [], 0.0
    fade = int(0.008 * sr)
    for (y, ws), gap in zip(pieces, pauses):
        y = np.array(y, dtype=np.float64)
        if len(y) > 2 * fade:
            y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
        out.append(y)
        words += [{**w, "t": round(w["t"] + t, 3), "d": round(w["d"], 3)} for w in ws]
        if spans is not None:
            spans.append((t, t + len(y) / sr))
        t += len(y) / sr
        if gap > 0:
            out.append(np.zeros(int(gap * sr))); t += int(gap * sr) / sr
    return (np.concatenate(out) if out else np.zeros(0)), words


def lift_heads(y, sr, words, heads):
    """The first word of each phrase a few dB louder, with smooth 40 ms ramps (after polish, so no compressor flattens it).
    heads: [(word index, dB)]."""
    g, ramp = np.ones(len(y)), int(0.04 * sr)
    for i, db in heads:
        if i >= len(words) or db <= 0:
            continue
        a, b = int(words[i]["t"] * sr), int((words[i]["t"] + words[i]["d"]) * sr)
        a, b = max(0, a), min(len(y), b)
        if b <= a:
            continue
        lift = 10 ** (db / 20)
        env = np.full(b - a + 2 * ramp, lift)
        env[:ramp] = np.linspace(1, lift, ramp); env[-ramp:] = np.linspace(lift, 1, ramp)
        a0 = a - ramp
        lo, hi = max(0, a0), min(len(y), a0 + len(env))
        g[lo:hi] = np.maximum(g[lo:hi], env[lo - a0:hi - a0])
    return y * g


# ---------------------------------------------------------------- 4. the human throat (one pass, so the sound is reshaped once)
# Measured on our ElevenLabs lines against the free voice (9 Dec): at the end of a phrase the voice sinks low (44% of the
# last 0.3 s below 80% of its middle pitch; free voice 12%), turns creaky (28% loud but without a steady pitch; 9%) and
# breathy (+5 dB of air; +1.7); the whole voice is less "clean" (harmonics-to-noise 9 dB; free voice 12); syllables vary
# more in length (rhythm index 53; 43). These are what a real throat does, and what a machine voice lacks.
HUMAN = {"enabled": True, "accent_st": 2.0, "accent_db": 2.0, "sink_s": 0.25, "sink_st": 4.5, "creak_s": 0.16,
         "creak_ratio": 0.62, "creak_jitter": 0.18, "creak_shimmer": 0.7, "breath_db": -18.0, "breath_end_db": 8.0}


def _pulses(y, sr, floor=50):
    """The voice's own beats (one per vocal-fold cycle), in seconds."""
    import parselmouth
    from parselmouth.praat import call
    pp = call(parselmouth.Sound(np.asarray(y, dtype=np.float64), sr), "To PointProcess (periodic, cc)", floor, 400)
    return np.array([call(pp, "Get time from index", i) for i in range(1, call(pp, "Get number of points") + 1)])


def _half(n, rising):
    x = (np.arange(n) + 0.5) / max(1, n)
    return np.sin(np.pi / 2 * x) ** 2 if rising else np.cos(np.pi / 2 * x) ** 2


def psola(y, sr, P, ratio, creak=(), fc=70.0, jit=0.18, shim=0.7):
    """Reshape the pitch beat by beat and keep the voice's own beat-to-beat wobble: each new period is the voice's own
    period divided by ratio(t), so where ratio is 1 the sound comes back exactly as it was. (A common pitch tool
    smooths every beat to a perfect curve; measured on 9 Dec it took away half the natural wobble, a machine tell.)
    creak: [(start, end)]: there the beats slow to fc, alternate long/short (jit) and strong/weak (shim), and fade."""
    out = np.array(y, dtype=np.float64)
    if len(P) < 3:
        return out
    for A in np.split(P, np.where(np.diff(P) > 0.025)[0] + 1):         # one voiced stretch at a time
        if len(A) < 3:
            continue
        T = np.diff(A)
        crs = [(c0, c1) for c0, c1 in creak if c1 > A[0] and c0 < A[-1]]
        if not crs and np.all(np.abs(ratio(A) - 1.0) < 1e-3):
            continue
        beats, s, sign = [], float(A[0]), 1
        while s <= A[-1] + 1e-9:
            n = int(np.clip(np.searchsorted(A, s), 1, len(A) - 1))
            n = n if abs(A[n] - s) < abs(A[n - 1] - s) else n - 1
            Tn = float(T[min(n, len(T) - 1)])
            g, per = 1.0, Tn / float(ratio(np.array([s]))[0])
            for c0, c1 in crs:
                if c0 <= s <= c1:
                    r = min(1.0, (s - c0) / max(1e-6, 0.3 * (c1 - c0)))
                    f0 = 1.0 / Tn + (fc - 1.0 / Tn) * r
                    per = (1.0 / f0) * (1 + sign * jit * r)
                    g = (shim if sign < 0 else 1.0) * (1 - 0.3 * (s - c0) / max(1e-6, c1 - c0))
                    sign = -sign
            beats.append((s, n, g))
            s += max(per, 0.0015)
        if A[-1] - beats[-1][0] > 0.3 * float(T[-1]):
            beats.append((float(A[-1]), len(A) - 1, beats[-1][2]))
        lo, hi = max(0, int((A[0] - T[0]) * sr) - 2), min(len(y), int((A[-1] + T[-1]) * sr) + 2)
        acc = np.zeros(hi - lo)
        for s, n, g in beats:
            L = int(round(float(T[n - 1] if n > 0 else T[0]) * sr))
            R = int(round(float(T[n] if n < len(T) else T[-1]) * sr))
            c, d = int(round(A[n] * sr)), int(round(s * sr))
            seg = np.zeros(L + R)
            a0, a1 = max(0, c - L), min(len(y), c + R)
            seg[a0 - (c - L):a1 - (c - L)] = y[a0:a1]
            seg *= np.concatenate([_half(L, True), _half(R, False)]) * g
            b0 = d - L - lo
            i0, i1 = max(0, b0), min(len(acc), b0 + L + R)
            if i1 > i0:
                acc[i0:i1] += seg[i0 - b0:i1 - b0]
        cover = np.zeros(hi - lo)                                       # where the reshaped beats replace the old sound
        L0, R1 = int(round(T[0] * sr)), int(round(T[-1] * sr))
        s0, s1 = int(round(A[0] * sr)) - lo, int(round(beats[-1][0] * sr)) - lo
        cover[max(0, s0 - L0):s0] = _half(L0, True)[max(0, L0 - s0):]
        cover[s0:s1] = 1.0
        tail = _half(R1, False)[:max(0, min(R1, len(cover) - s1))]
        cover[s1:s1 + len(tail)] = tail
        out[lo:hi] = out[lo:hi] * (1 - cover) + acc
    return out


def humanize(y, sr, words, spans, focus, c, m):
    """The human throat, where it matters and nowhere else: the meaning word rises a little, a phrase sinks as it runs out
    of air and ends in a creak. spans: [(start, end, "mid"|"end"|"question")]. Same length out.
    Returns (audio, the moments each phrase's voice ends)."""
    import parselmouth
    hu = dict(HUMAN); hu.update(c.get("human") or {})
    pitch = parselmouth.Sound(np.asarray(y, dtype=np.float64), sr).to_pitch(time_step=0.01, pitch_floor=50, pitch_ceiling=400)
    F0, T = pitch.selected_array["frequency"], pitch.xs()
    v = F0 > 0
    if v.sum() < 10:
        raise ValueError("too little voice to shape")
    med, Tv = float(np.median(F0[v])), T[v]
    grid = np.arange(0, len(y) / sr + 0.002, 0.001)
    st = np.zeros_like(grid)                                # the change, in semitones, every 1 ms
    for i in focus:                                         # the meaning word: a small rise and fall over it
        a, b = words[i]["t"], words[i]["t"] + words[i]["d"]
        mm = (grid >= a) & (grid <= b)
        if b > a:
            st[mm] += float(hu["accent_st"]) * np.sin(np.pi * (grid[mm] - a) / (b - a))
    creak, ends = [], []
    for a, b, kind in spans:                                # phrase ends: sink, then creak as the air runs out
        vt = Tv[(Tv >= a) & (Tv <= b)]
        if not len(vt):
            continue
        e = float(vt[-1])                                   # the last moment the voice still sounds (not the file's end)
        ends.append(e)
        if kind == "question":
            continue
        s0 = max(a, e - float(hu["sink_s"]))
        sink = float(hu["sink_st"]) * float(m.get("sink", 1.0)) * (1.0 if kind == "end" else 0.7)
        mm = (grid >= s0) & (grid <= b)
        st[mm] -= sink * np.clip((grid[mm] - s0) / max(1e-6, e - s0), 0, 1)
        cs = float(hu["creak_s"]) * float(m.get("creak", 1.0)) * (1.0 if kind == "end" else 0.6)
        if cs > 0.03:
            creak.append((max(a, e - cs), e + 0.011))
    ratio = lambda t: 2 ** (np.interp(t, grid, st) / 12)
    out = psola(y, sr, _pulses(y, sr), ratio, creak, med * float(hu["creak_ratio"]), float(hu["creak_jitter"]),
                float(hu["creak_shimmer"]))
    return out, ends


def breath(y, sr, ends, c, m, seed):
    """Soft air in the voice: noise that pulses with each opening of the vocal folds, follows the voice's loudness and
    rises as a phrase runs out of air."""
    hu = dict(HUMAN); hu.update(c.get("human") or {})
    P = _pulses(y, sr, 40)
    rs = np.random.default_rng(seed + 1)
    n = rs.standard_normal(len(y))
    N = np.fft.rfft(n)
    fr = np.fft.rfftfreq(len(n), 1 / sr)
    N *= np.clip((fr - 400) / 600, 0, 1) * np.clip((10000 - fr) / 3000, 0, 1) * (1000 / np.maximum(fr, 1000)) ** 0.5
    n = np.fft.irfft(N, len(n))
    mod = np.full(len(y), 0.35)                              # air puffs with each opening of the vocal folds
    for p0, p1 in zip(P, P[1:]):
        if p1 - p0 > 0.025:
            continue
        a, b = int(p0 * sr), int(p1 * sr)
        x = np.linspace(0, 1, max(1, b - a))
        mod[a:b] = 0.35 + 0.65 * np.sin(np.pi * np.clip(x / 0.6, 0, 1)) ** 2
    win = int(0.01 * sr)
    env = np.sqrt(np.convolve(y ** 2, np.ones(win) / win, mode="same"))
    lvl = np.full(len(y), 10 ** ((float(hu["breath_db"]) + float(m.get("breath_add_db", 0))) / 20))
    for e in ends:                                          # more air as a phrase runs out, and a breath trailing after it
        a, b = int(max(0, e - 0.25) * sr), min(len(y), int((e + 0.06) * sr))
        if b > a:
            lvl[a:b] *= 10 ** (float(hu["breath_end_db"]) * np.sin(np.linspace(0, np.pi * 0.8, b - a)) / 20)
    n = n / (np.sqrt(np.mean(n ** 2)) + 1e-12)
    return y + n * mod * env * lvl


# ---------------------------------------------------------------- 4. our narrator, 5. polish
def size_of(c):
    """Our narrator's vocal size: the free voice read slower (every frequency x formant, a bigger throat). The free voice is
    asked to speak faster and lower by the same amount, so pace and pitch land where we want them."""
    ch = c.get("character") or {}
    if not ch or not ch.get("enabled", True):
        return 1.0, 0.0
    return float(ch.get("formant", 1.0)), float(ch.get("voice_hz", 0.0))


def polish_chain(c, sr=SR):
    p = c.get("polish") or {}
    f = size_of(c)[0]
    size = [f"asetrate={int(round(sr * f))}", f"aresample={sr}"] if abs(f - 1.0) > 1e-3 else []
    return ",".join(size + [
        "highpass=f=60",
        f"equalizer=f=140:t=q:w=0.9:g={p.get('warmth_db', 2.0)}",
        "equalizer=f=420:t=q:w=1.2:g=-1.5",
        f"equalizer=f=3000:t=q:w=1.0:g={p.get('presence_db', 1.5)}",
        f"aexciter=amount={p.get('air', 1.8)}:drive=4:blend=0:freq=5000:ceil=16000",
        f"treble=g={p.get('treble_db', 4.0)}:f=7000",
        "acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5",
    ])


# ---------------------------------------------------------------- the line
def cache_key(text, voice, role, mood=None, c=None):
    c = c if c is not None else cfg()
    blob = json.dumps({"v": VERSION, "voice": voice, "mood": mood_settings(role_mood(role, mood, c), c), "role": role,
                       "ch": c.get("character"), "hu": c.get("human"), "pol": c.get("polish"), "t": text}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(blob.encode()).hexdigest()[:16]


async def speak_line(text, voice, out_wav, role="build", mood=None, c=None):
    """One spoken line as the studio narrator. Returns (wav, words: one per written token). Raises on failure (the caller
    then speaks the plain free voice)."""
    c = c if c is not None else cfg()
    m = mood_settings(role_mood(role, mood, c), c)
    ph = phrases(text, m)
    f, shift = size_of(c)
    reqs = phrase_requests(ph, m, f, shift)
    tmp = out_wav + ".parts"
    os.makedirs(tmp, exist_ok=True)
    sem = asyncio.Semaphore(4)

    async def one(k, req):
        rate, pitch, vol, markup, spoken = req
        mp3 = os.path.join(tmp, f"{k}.mp3")
        async with sem:
            said = await _tts(markup, mp3, voice, rate, pitch, vol)
        return trim(_read(mp3), SR, align(ph[k]["tokens"], spoken, said))
    pieces = await asyncio.gather(*[one(k, r) for k, r in enumerate(reqs)])
    spans = []
    y, words = assemble(pieces, [PAUSE[p["end"]] * float(m["pause"]) * f for p in ph], spans=spans)
    kinds = ["question" if p["q"] else ("end" if p["end"] in ("sentence", "line", "tease") else "mid") for p in ph]
    focus, k0 = [], 0
    for p in ph:
        j = focus_of(p["tokens"])
        if j is not None:
            focus.append(k0 + j)
        k0 += len(p["tokens"])
    seed = int(hashlib.sha1(text.encode("utf-8")).hexdigest()[:8], 16)
    if (c.get("human") or HUMAN).get("enabled", True):
        try:
            y2, ends = humanize(y, SR, words, [(a, b, kd) for (a, b), kd in zip(spans, kinds)], focus, c, m)
            y = breath(y2, SR, ends, c, m, seed)
        except Exception as e:
            print("studio voice: human throat skipped:", str(e)[:120], file=sys.stderr)
    raw, pol = out_wav + ".raw.wav", out_wav + ".pol.wav"
    _write_wav(y * (0.7 / max(1e-9, float(np.max(np.abs(y))))), SR, raw)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", polish_chain(c), "-ar", str(SR), pol], check=True)
    y = _read(pol)                                          # our narrator's size is set here, so this step must not fail
    words = [{**w, "t": round(w["t"] / f, 3), "d": round(w["d"] / f, 3)} for w in words]
    heads, k = [], 0
    for p in ph:
        heads.append((k, float(m.get("lift_db", 4.0)) + (1.5 if p["answer"] else 0.0)))
        k += len(p["tokens"])
    hu = dict(HUMAN); hu.update(c.get("human") or {})
    heads += [(i, float(hu["accent_db"])) for i in focus]
    y = lift_heads(y, SR, words, heads)
    _write_wav(y * (0.89 / max(1e-9, float(np.max(np.abs(y))))), SR, out_wav)
    json.dump(words, open(out_wav + ".json", "w", encoding="utf-8"), ensure_ascii=False)
    for fn in [raw, pol] + [os.path.join(tmp, x) for x in os.listdir(tmp)]:
        if os.path.exists(fn):
            os.remove(fn)
    os.rmdir(tmp)
    print(f"studio voice ({role}, {m['name']}): {len(ph)} phrases", file=sys.stderr)
    return out_wav, words
