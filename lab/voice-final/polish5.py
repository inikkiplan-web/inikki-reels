"""Clear and sharp without harshness: brighten the vowels only (a frame mostly below 4.5 kHz), never the s-sounds;
a little more body and clarity; a plain loudness gain at the end (no compressor, no exciter)."""
import numpy as np, subprocess, re
def curve(fr, pts):
    f, g = zip(*pts)
    return np.interp(fr, f, g)
STATIC = [(0, 0), (60, 0), (120, 2.0), (220, 1.0), (350, -1.5), (600, 0), (1300, 0.5), (2000, 2.5), (3200, 2.0), (4500, 0.5), (24000, 0)]
BRIGHT = [(0, 0), (2800, 0), (4500, 6.0), (8000, 6.0), (11000, 3.0), (24000, 0)]   # vowels only
def polish(y, sr, n=1024):
    hop = n // 2
    win = np.sqrt(np.hanning(n + 1)[:n])
    pad = np.concatenate([np.zeros(n), y, np.zeros(n)])
    frames = range(0, len(pad) - n, hop)
    fr = np.fft.rfftfreq(n, 1 / sr)
    X = np.array([np.fft.rfft(pad[i:i + n] * win) for i in frames])
    P = np.abs(X) ** 2
    hf = P[:, fr >= 4500].sum(1); tot = P[:, (fr >= 80) & (fr < 12000)].sum(1) + 1e-12
    share = hf / tot
    w = np.clip((0.4 - share) / (0.4 - 0.12), 0, 1)
    w = np.convolve(np.pad(w, 2, mode='edge'), np.ones(5) / 5, mode='valid')     # smooth over ~50 ms
    S, B = curve(fr, STATIC), curve(fr, BRIGHT)
    G = 10 ** ((S[None, :] + w[:, None] * B[None, :]) / 20)
    out = np.zeros(len(pad))
    for k, i in enumerate(frames):
        out[i:i + n] += np.fft.irfft(X[k] * G[k], n) * win
    return out[n:n + len(y)]
def loudness(path):
    err = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', err)[-1])
    return I, TP
def finish(y, sr, out, write, target=-16.0, ceiling=-1.5):
    write(y / max(1e-9, np.max(np.abs(y))) * 0.5, sr, out + '.tmp.wav')
    I, TP = loudness(out + '.tmp.wav')
    gain = target - I                                   # the few brief peaks above the ceiling are held by a limiter
    lim = 10 ** (ceiling / 20)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.tmp.wav', '-af',
                    f'volume={gain:.2f}dB,alimiter=limit={lim:.3f}:attack=5:release=60:level=disabled', '-ar', '48000',
                    '-c:a', 'libmp3lame', '-b:a', '192k', out + '.mp3'], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.mp3', '-ac', '1', '-ar', '48000', out + '.wav'], check=True)
    return loudness(out + '.mp3')
