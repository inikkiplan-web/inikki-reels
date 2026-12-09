import re
TWISTERS = [
    "யாரு தச்ச சட்டை? தாத்தா தச்ச சட்டை.",
    "கொக்கு நெட்ட கொக்கு. நெட்ட கொக்கு இட்ட முட்டை, கட்ட முட்டை.",
    "ஓடுற நரியில ஒரு நரி கிழ நரி. கிழ நரி முதுகுல ஒரு பிடி நரை முடி.",
    "ஏழைக் கிழவன், வாழைப்பழத் தோல் வழுக்கி, கீழே விழுந்தான்.",
]
def syllables(text):
    n = 0
    chars = list(text)
    for i, ch in enumerate(chars):
        o = ord(ch)
        if 0x0B85 <= o <= 0x0B94:          # a vowel on its own
            n += 1
        elif 0x0B95 <= o <= 0x0BB9:        # a consonant: a syllable unless a pulli follows
            if not (i + 1 < len(chars) and chars[i + 1] == '்'):
                n += 1
    return n
import numpy as np
def peaks(v, min_prom=2.0, min_dist=10):
    idx = [i for i in range(1, len(v) - 1) if v[i] > v[i - 1] and v[i] >= v[i + 1]]
    out = []
    for i in idx:
        l = i
        while l > 0 and v[l - 1] <= v[i]:
            l -= 1
        r = i
        while r < len(v) - 1 and v[r + 1] <= v[i]:
            r += 1
        prom = v[i] - max(np.min(v[l:i + 1]), np.min(v[i:r + 1]))
        if prom >= min_prom:
            out.append((i, prom))
    keep = []
    for i, pr in sorted(out, key=lambda x: -x[1]):
        if all(abs(i - j) >= min_dist for j, _ in keep):
            keep.append((i, pr))
    return sorted(keep)
