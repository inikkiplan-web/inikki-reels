"""The bed under the voice is picked for the story, and its level keeps the voice on top (Harish, 6 Dec: "a Tamil song
contextually relevant, each carefully picked"; "the voice dominant enough to be heard").
Run: python -m tests.test_bed_pick   (no keys, no Instagram)"""
import json
import sys
import tempfile
from pathlib import Path

from engine import ig_audio
from engine.settings import ENGINE

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


tmp = Path(tempfile.mkdtemp()) / "ig_trending.json"
tmp.write_text(json.dumps({"ok": True, "beds": [
    {"id": "1", "title": "Hukum violin cover", "song": "Hukum", "kind": "cover"},
    {"id": "2", "title": "Naa Ready BGM", "song": "Naa Ready", "kind": "cover"},
    {"id": "3", "title": "Pesamale flute", "song": "Pesamale", "kind": "cover"},
    {"id": "4", "title": "Epic trailer beat instrumental", "song": "", "kind": "beat"}]}), encoding="utf-8")
ig_audio.OUT = tmp
base = ig_audio.cfg()
ig_audio.cfg = lambda: dict(base, beds=dict(base.get("beds") or {}, auto=True, beat_series=["movie-updates"]), blocked=[])

up = lambda about, **k: dict({"reel_id": "2026-12-07-update-" + about[:8], "series": "movie-updates", "voiced": True,
                              "about": about, "ig_audio": {}}, **k)
check(ig_audio.bed_for(up("Jailer 2 shooting wraps"))["id"] == "1", "a Jailer update gets the Jailer song (Hukum)")
check(ig_audio.bed_for(up("Vijay's last film update"))["id"] == "2", "a Vijay update gets a Vijay song")
check(ig_audio.bed_for(up("Rajini birthday re-release"))["id"] == "1", "'Rajini' finds Rajinikanth's song")
check(ig_audio.bed_for(up("Hollywood box office"))["id"] == "4", "no film or star match: a catchy beat, not a random film's song")
check(ig_audio.bed_for(up("a love story", moods=["romance"]))["id"] == "3", "no film or star: the mood decides")
check(ig_audio.bed_for(up("Jailer 2", ig_audio={"bed": "3", "why": "soft moment"}))["id"] == "3", "the plan's own pick wins")
check(ig_audio.bed_for(up("Jailer 2"))["id"] == ig_audio.bed_for(up("Jailer 2"))["id"], "same reel, same bed")
bd = dict(up("Hollywood"), series="film-breakdown")
check(ig_audio.bed_for(bd)["bed"] == "cover", "a breakdown never gets a beat, only a Tamil cover")
check(ig_audio.band({"title": "Hukum violin cover"}) == "solo" and ig_audio.band({"title": "Naa Ready BGM"}) == "full",
      "a violin cover is a solo track, a BGM a full one")
v = base.get("voiced_by_kind") or {}
check(v.get("full", 99) < v.get("solo", 0) <= 50 and int((base.get("voiced") or {}).get("audio_volume", 99)) <= 45,
      "Instagram's song under the voice: full tracks lower than solo covers, none above 50%")
mix = (ENGINE.get("music") or {}).get("mix") or {}
check(mix.get("auto") and all(float(x) <= -5 for x in (mix.get("under_voice_db") or {}).values()) and float(mix.get("gaps_db", 0)) < 0,
      "our own music: at least 5 dB under the voice while it speaks, just under it in the pauses")
uv = mix.get("under_voice_db") or {}
check(float(uv.get("default", 0)) <= -14 and float(mix.get("gaps_db", 0)) <= -4 and float(mix.get("release_s", 0)) >= 0.5,
      "Harish, 9 Dec: the voice is the hero: music 14+ dB under a spoken word, under it in the pauses, slow to come back between words")

print("all passed" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
