import asyncio, sys, os, subprocess, json
sys.path.insert(0, '/home/user/inikki-reels')
import certifi; certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
import numpy as np, parselmouth
from engine import voice_studio as V
VOICE = 'ta-IN-ValluvarNeural'
async def tts(text, out, rate=0, pitch=0, vol=0, markup=None):
    said = await V._tts(markup or V._esc(text), out, VOICE, f'{rate:+d}%', f'{pitch:+d}Hz', f'{vol:+d}%')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-ac', '1', '-ar', '24000', out + '.wav'], check=True)
    return said
def mfcc(path, a=None, b=None):
    s = parselmouth.Sound(path)
    if a is not None:
        s = s.extract_part(a, b)
    return s.to_mfcc(number_of_coefficients=12, time_step=0.005).to_array()[1:].T
def dtw(A, B):
    A = (A - A.mean(0)) / (A.std(0) + 1e-9); B = (B - B.mean(0)) / (B.std(0) + 1e-9)
    D = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1))
    n, m = D.shape; C = np.full((n + 1, m + 1), np.inf); C[0, 0] = 0
    for i in range(1, n + 1):
        Ci, Cp, Di = C[i], C[i - 1], D[i - 1]
        for j in range(1, m + 1):
            Ci[j] = Di[j - 1] + min(Cp[j], Ci[j - 1], Cp[j - 1])
    return C[n, m] / (n + m)
