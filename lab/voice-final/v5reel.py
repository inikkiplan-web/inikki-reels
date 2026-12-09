"""The final narrator: the free voice as clean as it comes, one take per line, English words in English, a storyteller's
pacing by role. No pitch or throat effects."""
import asyncio, re, json, sys, subprocess, numpy as np, parselmouth
import v5lib as L
from engine import voice_studio as V
SR = 48000
LINES = [  # (role, text) - the F1 reel, words as planned; English words in English letters, numbers in English
    ('hook',  'F one படத்துல Brad Pitt ஓட்டின கார், F one காரே இல்ல.'),
    ('build', 'ஆனா track நிஜம், race weekend நிஜம், வேகம் நிஜம். அப்போ எது பொய்?'),
    ('answer', 'அது F two கார். மேல, Mercedes F one team செஞ்ச F one body. பாக்க F one, உள்ள F two.'),
    ('tease', 'அடுத்த ரகசியம், காருக்குள்ள ஒளிஞ்சிருக்கு.'),
    ('build', 'Apple company, iPhone chip வச்சு, காருக்குள்ள பொருந்துற சின்ன camera செஞ்சாங்க.'),
    ('tease', 'கடைசி ரகசியம், Top Gun படத்துல இருந்து வந்தது.'),
    ('build', 'Director Joseph Kosinski, Top Gun Maverick ல நடிகர்களை நிஜ jet ல ஏத்தினார். இப்போ அதே formula, நிஜ கார்ல.'),
    ('build', 'இதுக்கு பேரு practical filmmaking. Screen ல பயம் நிஜம். Result? Brad Pitt career லயே பெரிய hit.'),
    ('ask',   'அடுத்தது எந்த Hollywood படம்? Comment ல சொல்லுங்க. மறந்துடாதீங்க.'),
]
ROLE = {  # rate %, pitch Hz, volume %: small changes the free voice makes itself (clean)
    'hook':   (14, 3, 5),
    'build':  (12, 0, 0),
    'answer': (10, 0, 3),
    'tease':  (0, -6, -15),
    'ask':    (8, 2, 0),
}
def markup(text, rate, pitch, vol):
    """The line's last sentence lands a little slower (a question: slower and up), the one style change a request may have."""
    parts = re.findall(r'[^.?!]+[.?!]+', text)
    if len(parts) < 2:
        return V._esc(text)
    head, last = ''.join(parts[:-1]).strip(), parts[-1].strip()
    q = last.endswith('?')
    return (V._esc(head) + f" </prosody><prosody rate='{rate - (4 if q else 6):+d}%' pitch='{pitch + (2 if q else -2):+d}Hz' "
            f"volume='{vol:+d}%'>" + V._esc(last))
def tighten(y, sr, max_gap=0.5, keep=0.45, floor_db=-45):
    """Cut the silence at the ends, and shorten any pause longer than max_gap to keep (cut from its middle, in silence)."""
    w = int(0.01 * sr)
    e = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, w)]) + 1e-9
    db = 20 * np.log10(e / e.max())
    on = np.where(db > floor_db)[0]
    a, b = max(0, on[0] - 2) * w, min(len(y), (on[-1] + 3) * w)
    y = y[a:b]; db = db[max(0, on[0] - 2):on[-1] + 3]
    quiet = db < floor_db
    out, i, n = [], 0, len(quiet)
    cuts = []
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * 0.01 > max_gap:
                mid = (i + j) // 2
                drop = int(((j - i) * 0.01 - keep) * sr)
                cuts.append((mid * w - drop // 2, mid * w + drop - drop // 2))
            i = j
        else:
            i += 1
    if not cuts:
        return y
    parts, last = [], 0
    for c0, c1 in cuts:
        parts.append(y[last:c0]); last = c1
    parts.append(y[last:])
    return np.concatenate(parts)
def breathe(y, sr, said, text, least=0.32):
    """A sentence that ends inside a line gets at least `least` s of pause: silence added at the quietest moment of the
    service's own gap (never inside a word)."""
    adds = []
    toks = text.split()
    W = V.align(toks, toks, said)
    for i, (a, b) in enumerate(zip(W, W[1:])):
        if not re.search(r'[.?!]$', toks[i]):
            continue
        gap = b['t'] - (a['t'] + a['d'])
        if gap >= least:
            continue
        lo, hi = int((a['t'] + a['d']) * sr), int(b['t'] * sr)
        if hi - lo < int(0.02 * sr):
            continue
        w = int(0.005 * sr)
        e = [np.sum(y[i:i + w] ** 2) for i in range(lo, hi - w, w)]
        at = lo + int(np.argmin(e)) * w + w // 2
        adds.append((at, int((least - max(0.0, gap)) * sr)))
    for at, n in sorted(adds, reverse=True):
        y = np.concatenate([y[:at], np.zeros(n), y[at:]])
    return y
CHAIN = ("highpass=f=70,"
         "firequalizer=gain_entry='entry(0,0);entry(1000,0);entry(1800,1.5);entry(2800,3);entry(4200,5);entry(6000,6);"
         "entry(8000,5.5);entry(10000,4);entry(12000,0)',"
         "acompressor=threshold=-18dB:ratio=2:attack=15:release=200:makeup=1")
async def render(tag, lines=LINES, roles=ROLE, voice=L.VOICE):
    ys = []
    for k, (role, text) in enumerate(lines):
        r, p, v = roles[role]
        out = f'v5/{tag}_{k}.mp3'
        said = await V._tts(markup(text, r, p, v), out, voice, f'{r:+d}%', f'{p:+d}Hz', f'{v:+d}%')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-ac', '1', '-ar', str(SR), out + '.wav'], check=True)
        y = parselmouth.Sound(out + '.wav').values[0]
        y = breathe(y, SR, said, text)
        y = tighten(y, SR)
        fade = int(0.01 * SR)
        y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
        ys.append(y)
        json.dump(said, open(out + '.json', 'w'), ensure_ascii=False)
    return ys
def join(ys, out, lead=0.12, tail=0.3, chain=None):
    y = np.concatenate([np.concatenate([np.zeros(int(lead * SR)), v, np.zeros(int(tail * SR))]) for v in ys])
    V._write_wav(y / max(1e-9, np.max(np.abs(y))) * 0.7, SR, out + '.raw.wav')
    af = (chain + ',' if chain else '') + 'loudnorm=I=-16:TP=-1.5:LRA=11'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.raw.wav', '-af', af, '-ar', '48000', '-c:a', 'libmp3lame', '-b:a', '192k', out + '.mp3'], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.mp3', '-ac', '1', '-ar', '48000', out + '.wav'], check=True)
    return len(y) / SR
