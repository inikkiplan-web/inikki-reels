#!/usr/bin/env python3
"""Inspect a finished reel (AGENT.md stage 8). No AI.
Usage: python3 engine/render/check_reel.py reel.mp4 timeline.json plan.json
Checks: sound in the first half-second, no unplanned silence over 1 s, no frozen picture over 1 s
(a planned hold inside one screen passes),
no black frames, length within the series range, loudness, the voice spoken between 1x and 1.25x (Harish, 11 Dec). Prints a JSON report; "pass" is true or false."""
import sys, json, re, subprocess, os
import numpy as np

mp4, tl_path, plan_path = sys.argv[1:4]
tl = json.load(open(tl_path, encoding="utf-8"))
plan = json.load(open(plan_path, encoding="utf-8"))
checks = {}


def ff(filters, audio=False):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", mp4] + (["-af", filters, "-vn"] if audio else ["-vf", filters, "-an"]) + ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stderr


# sound from the first half-second
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-t", "0.5", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.float32)
first_db = float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)) if len(x) else -120
checks["sound_in_first_half_second"] = {"ok": first_db > -35, "db": round(first_db, 1)}

# silences over 1 s
sil = re.findall(r"silence_start: ([\d.]+)", ff("silencedetect=noise=-45dB:d=1", audio=True))
checks["no_silence_over_1s"] = {"ok": len(sil) == 0, "at": [round(float(s), 2) for s in sil]}

# frozen picture over 1 s. A planned hold is not a fault (Harish, 7 Dec: six updates were held for the result holding
# still to be read): the calm look lets each screen land and then stand still before the next one, and the last screen
# stands still to the end. A still inside one screen, no longer than HOLD_MAX_S (END_HOLD_MAX_S on the last screen), passes.
# A still that runs across a screen change (the picture did not move on) or lasts longer still holds the reel.
HOLD_MAX_S, END_HOLD_MAX_S, EDGE_S = 3.5, 5.0, 0.15
try:
    import yaml
    _ins = (yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "..", "..", "config", "engine.yaml"), encoding="utf-8")) or {}).get("inspection") or {}
    HOLD_MAX_S, END_HOLD_MAX_S = float(_ins.get("hold_max_s", HOLD_MAX_S)), float(_ins.get("end_hold_max_s", END_HOLD_MAX_S))
except Exception:
    pass


def stills(log, total):
    st = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    return [(a, en[i] if i < len(en) else total) for i, a in enumerate(st)]


def planned_hold(a, b, screens, total):
    """True when the still [a, b] sits inside one screen and is short enough to be that screen's planned hold."""
    for k, sc in enumerate(screens):
        s0, s1 = float(sc.get("start", 0)), float(sc.get("end", total))
        if s0 - EDGE_S <= a and b <= s1 + EDGE_S:
            last = k == len(screens) - 1
            return (b - a) <= (END_HOLD_MAX_S if last else HOLD_MAX_S)
    return False


_total = float(tl.get("duration") or 0)
_frz = stills(ff("freezedetect=n=0.0015:d=1"), _total)
_bad = [(a, b) for a, b in _frz if not planned_hold(a, b, tl.get("screens") or [], _total)]
checks["no_frozen_picture_over_1s"] = {"ok": len(_bad) == 0, "at": [round(a, 2) for a, _ in _bad],
                                       "planned_holds": [[round(a, 2), round(b - a, 2)] for a, b in _frz if (a, b) not in _bad]}

# black frames
blk = re.findall(r"black_start:([\d.]+)", ff("blackdetect=d=0.3:pix_th=0.06"))
checks["no_black_frames"] = {"ok": len(blk) == 0, "at": [round(float(s), 2) for s in blk]}

# length within series range (content can stretch a breakdown to 75 s with a reason)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout.strip() or 0)
lo, hi = plan.get("length_s", [10, 75])
checks["length"] = {"ok": lo - 1 <= dur <= hi + 1, "seconds": round(dur, 1), "range": [lo, hi]}

# loudness (Instagram plays around -14 LUFS)
m = re.findall(r"I:\s+(-?[\d.]+) LUFS", ff("ebur128", audio=True))
lufs = float(m[-1]) if m else -99
checks["loudness"] = {"ok": -20 <= lufs <= -9, "lufs": lufs}

# no words on words (Harish, 3 Dec): the renderer notes lines that sit on each other for a quarter second or more
ov_path = os.path.join(os.path.dirname(tl_path), "overlaps.json")
if os.path.exists(ov_path):
    ov = json.load(open(ov_path, encoding="utf-8"))
    checks["no_text_overlap"] = {"ok": len(ov) == 0, "pairs": ov[:6]}
# the voice's speed, everything that made it faster counted (Harish, 11 Dec: every reel between 1x and 1.25x; engine/speed.py)
if tl.get("voice_speed") is not None:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
    from engine import speed as SPEED
    checks["voice_speed"] = {"ok": SPEED.in_range(tl["voice_speed"]), "speed": tl["voice_speed"], "range": list(SPEED.bounds())}
ok = all(c["ok"] for c in checks.values())
print(json.dumps({"pass": ok, "checks": checks}, ensure_ascii=False))
