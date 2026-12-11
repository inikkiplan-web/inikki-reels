"""How fast a reel is spoken (Harish, 11 Dec: "all the reels between 1 and 1.25x the speed, from now on").

Speed here is the voice's speaking speed, against the voice's own natural pace (1.0). It is the only speed a reel has:
the picture is drawn in real time and never sped up. Every voice, in every series, ends up inside
config/engine.yaml `voice.speed_range` ([1.0, 1.25]), counting everything that makes it faster: the voice's own speed
setting (our own voice's `speed`, ElevenLabs' `speed`, Microsoft's `rate` such as "+25%") times the fit-to-length
speed-up. A value outside the range is moved to its nearest edge here; the inspection (engine/render/check_reel.py)
holds a made reel whose speed still falls outside it."""
import re

try:
    from .settings import ENGINE
except ImportError:                       # run as a plain script (engine/render/*.py): read the file directly
    import os
    import yaml
    with open(os.path.join(os.path.dirname(__file__), "..", "config", "engine.yaml"), encoding="utf-8") as _fh:
        ENGINE = yaml.safe_load(_fh) or {}

DEFAULT = (1.0, 1.25)


def bounds():
    """(slowest, fastest) speed any reel may be spoken at."""
    r = (ENGINE.get("voice") or {}).get("speed_range") or DEFAULT
    try:
        lo, hi = float(r[0]), float(r[1])
    except (TypeError, ValueError, IndexError):
        return DEFAULT
    return (lo, hi) if 0 < lo <= hi else DEFAULT


def clamp(x, lo=None, hi=None):
    """A speed moved inside the range (and inside a voice's own narrower limits, lo/hi, when it has them)."""
    a, b = bounds()
    a, b = max(a, lo) if lo is not None else a, min(b, hi) if hi is not None else b
    try:
        x = float(x)
    except (TypeError, ValueError):
        x = a
    return round(min(b, max(a, x)), 3)


def from_rate(rate):
    """Microsoft's rate ("+25%", "-10%", "+0%") as a speed (1.25, 0.9, 1.0)."""
    m = re.fullmatch(r"\s*([+-]?\d+(?:\.\d+)?)\s*%\s*", str(rate or "+0%"))
    return 1.0 + float(m.group(1)) / 100 if m else 1.0


def to_rate(speed):
    """A speed as Microsoft's rate: 1.25 → "+25%"."""
    return f"{int(round((float(speed) - 1.0) * 100)):+d}%"


def clamp_rate(rate):
    """Microsoft's rate kept inside the range: "+35%" → "+25%", "-10%" → "+0%"."""
    return to_rate(clamp(from_rate(rate)))


def fit_room(base):
    """How much faster a line at speed `base` may still be made to fit a length, staying inside the range (1.0 = none)."""
    return max(1.0, bounds()[1] / max(0.01, float(base or 1.0)))


def in_range(speed, slack=0.01):
    a, b = bounds()
    return a - slack <= float(speed) <= b + slack


def inspection(timeline):
    """The inspection's check of a made reel's voice speed (engine/render/check_reel.py), or None for a reel with no voice."""
    sp = (timeline or {}).get("voice_speed")
    if sp is None:
        return None
    return {"ok": in_range(sp), "speed": sp, "range": list(bounds())}
