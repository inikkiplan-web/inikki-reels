"""Our own music on bank and reserve reels at Post (Harish, 10 Dec; AGENT.md 5.4).

"If we need to use the bank reels or reserved reels, we do not post a song from Instagram. We post one from ElevenLabs at
the background." A bank or reserve reel made before this rule carries an older track in its file (a cover, a library
track) and was posted with an Instagram song on its voice-only copy. Before such a reel posts, this takes that voice-only
copy, lays one of our own ElevenLabs scores under it (picked by the reel's old track's mood and the reel id, started on
its hook, ducked under the voice the way music.mix sets it), saves the new file next to the day's reels in Drive and
points the reel at it. No voice-only copy, or the mix fails: the reel is not posted with the wrong music (fail soft: the
slot's next filler, or the slot stays empty; never the day)."""
import os
import re
import subprocess
import sys

from .settings import ENGINE, OUT
from . import own_music


def _ffmpeg():
    import shutil
    return shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()


def stands_in(r):
    """A reel from the bank, or a reserve that took a slot."""
    why = str(r.get("reason") or "")
    return bool(r.get("from_bank") or r.get("was_reserve") or r.get("reserve") or "From the bank" in why
                or "From the breakdown bank" in why)


def needs_own(r):
    """True when this reel stands in for a slot and its file does not play our own scores only."""
    return own_music.bank_reserve_own() and stands_in(r) and not own_music.all_own(r.get("music"))


def can_fix(r):
    """A reel that needs our music can get it: its voice-only copy is in Drive."""
    return not needs_own(r) or bool(r.get("drive_reel_voice"))


def _seconds(ff, path):
    err = subprocess.run([ff, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", err)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def mix_cmd(ff, voice, track, out, hook_at, seconds, voiced=True):
    """ffmpeg: the voice copy's picture and voice, our score from its hook looped to the reel's length, ducked under each
    word (sidechain), levelled for Instagram and faded out at the end."""
    mix = (ENGINE.get("music") or {}).get("mix") or {}
    gaps = float(mix.get("gaps_db", -5))
    under = float((mix.get("under_voice_db") or {}).get("default", -15))
    rel = int(float(mix.get("release_s", 0.7)) * 1000)
    base = float(mix.get("voice_copy_lufs", -14))
    music_lufs = base + gaps if voiced else base               # a music-only reel: the score leads
    ratio = max(2.0, min(20.0, abs(under - gaps) / 2.0))        # about (under - gaps) dB more cut while a word is spoken
    fade_at = max(0.0, seconds - 1.2)
    graph = (f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,loudnorm=I={music_lufs}:TP=-3:LRA=11[m];"
             f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[v][sc];"
             f"[m][sc]sidechaincompress=threshold=0.015:ratio={ratio:.1f}:attack=15:release={rel}:makeup=1[d];"
             f"[v][d]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={fade_at:.2f}:d=1.2,alimiter=limit=0.89[a]")
    return [ff, "-y", "-v", "error", "-i", voice, "-stream_loop", "-1", "-ss", f"{hook_at:.2f}", "-i", track,
            "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-t", f"{seconds:.2f}", "-movflags", "+faststart", out]


def fix(drive, day, r, ctl):
    """Give a bank or reserve reel our own score. Returns the updated reel record; raises when it cannot."""
    rid = r["reel_id"]
    if not needs_own(r):
        return r
    if not r.get("drive_reel_voice"):
        raise RuntimeError("it has no copy without its old music, so our own music cannot be laid under it")
    from .drive import MUSIC_CACHE, sync_music
    keys = own_music.music_keys(r.get("music"))
    today = {k for x in day.reels() if x.get("reel_id") != rid for k in own_music.music_keys(x.get("music"))}
    t = own_music.own_pick(keys[0] if keys else "", rid, today)
    if not t:
        raise RuntimeError("our own music library is empty")
    got, missing = sync_music(drive, [t["key"]])
    track = os.path.join(MUSIC_CACHE, t["key"] + ".mp3")
    if missing or not os.path.exists(track):
        raise RuntimeError(f"our track {t['key']} could not be fetched from Drive")
    work = OUT / "post" / "own-mix"
    os.makedirs(work, exist_ok=True)
    voice = drive.download(r["drive_reel_voice"], str(work / f"{rid}.voice.mp4"))
    ff = _ffmpeg()
    secs = _seconds(ff, voice)
    if secs <= 1:
        raise RuntimeError("its voice copy could not be read")
    out = str(work / f"{rid}.own.mp4")
    subprocess.run(mix_cmd(ff, voice, track, out, float(t.get("hook_at") or 0), secs, voiced=r.get("voiced", True) is not False),
                   check=True)
    if os.path.getsize(out) < 50_000:
        raise RuntimeError("the new file came out empty")
    root = "finished" if getattr(ctl, "phase", "") == "live" else "rehearsal"
    fid = drive.upload(out, f"{root}/{day.date}/{rid}", name=f"{rid}.own.mp4")["id"]
    old = r.get("music") or "none"
    fields = {"drive_reel": fid, "music": t["key"], "ig_audio": {"none": "our own ElevenLabs score in the file (Harish, 10 Dec)"},
              "ig_prepared": {}, "music_swap": f"{old} → {t['key']} (our own score, at Post)"}
    day.upsert(rid, **fields)
    print(f"[{rid}] bank/reserve reel: {old} → our own score {t['key']}")
    return dict(r, **fields)


def guard(drive, day, r, ctl):
    """Post's check: (record, None) when the reel may post, or (record, why) when it must not."""
    try:
        return fix(drive, day, r, ctl), None
    except Exception as e:                                         # fail soft: this reel only
        print(f"[{r.get('reel_id')}] our own music could not go on: {str(e)[:200]}", file=sys.stderr)
        return r, f"Not posted: it is a bank or reserve reel and our own music could not be laid under it ({str(e)[:120]})."
