"""How a reel ends (Boss, 13 Dec: "The reels in the end always cut really fast and don't wait to show the last frame").

The last screen's length came only from its voice: a few words, then the plan's tail (0.25 s on breakdowns), so a
breakdown's end card lasted about 1.4 s. Its question, fact pill, sub line, @handle and mascot need about 2.6 s to land,
and the loop fade (19 Nov) covered its last 0.75 s with the opening frame, so the card was never seen whole.

Now the last screen lasts at least `ending.min_s` and at least `ending.after_voice_s` after its last word, so the end
card lands in full and then holds. Settings in config/engine.yaml `ending`. Used by audio.py (the real timeline) and
standin.py (the test timeline), so both agree.
"""

DEFAULTS = {"min_s": 3.5, "after_voice_s": 1.2, "silent_after_voice_s": 0.8, "loop_fade_s": 0.0}


def settings(engine):
    cfg = dict(DEFAULTS)
    cfg.update({k: float(v) for k, v in ((engine or {}).get("ending") or {}).items() if k in DEFAULTS and v is not None})
    return cfg


def hold(entry, cfg, has_music=True, cap=None):
    """The new end (seconds into the reel) of the last screen, given its timeline entry ({start, end, voice_end?}).

    It never ends sooner than planned. A reel with no music of ours stops `silent_after_voice_s` after the last word, so
    the end never brings a silence the inspection would hold (no silence over 1 s). `cap` (the series' longest length,
    for the looks held to it) is never passed by the hold."""
    start, end = float(entry["start"]), float(entry["end"])
    want = max(end, start + cfg["min_s"])
    ve = entry.get("voice_end")
    if ve is not None:
        want = max(want, float(ve) + cfg["after_voice_s"])
        if not has_music:
            want = min(want, float(ve) + cfg["silent_after_voice_s"])
    if cap:
        want = min(want, float(cap))
    return round(max(end, want), 3)


def apply(tl, cfg, has_music=True, cap=None):
    """Lengthen the last screen of a timeline's screen list in place. Returns the new total length."""
    if not tl:
        return 0.0
    last = tl[-1]
    new_end = hold(last, cfg, has_music, cap)
    if new_end > float(last["end"]):
        last["hold_s"] = round(new_end - float(last["end"]), 3)
        last["end"] = new_end
    return float(last["end"])
