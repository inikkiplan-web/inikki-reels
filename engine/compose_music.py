"""Our own background scores, made once (Harish, 9 Dec; AGENT.md 5.4 "Our own scores, made once").

Reads the briefs (niches/<niche>/music/own_library.yaml: families, shapes, tracks), asks ElevenLabs Music for each track
not yet made with a section-by-section plan (hook, build, turn, payoff, loop), stores the file in Drive music/own/ and
lists it in data/music/own.json with its moods and section times, so plans pick from it and cut on its sections.

Inspired, never a copy: a prompt describes a sound in musical words only. A composer's, film's or song's name in a brief
(config music.own_library.never_name) is refused before anything is sent.
Cost guards are code (CLAUDE.md rule 5): at most `max_per_run` tracks a run, and the credits are read before each one.

Run:  python -m engine.compose_music --dry        (prints the plans; no key, no Drive)
      python -m engine.compose_music [--only KEY] [--max N]
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys

import requests

from .settings import ENGINE, ROOT, load_yaml, niche_dir
from . import status

OWN = ROOT / "data" / "music"
CACHE = ROOT / "engine" / ".cache" / "own_music"


def cfg():
    return (ENGINE.get("music") or {}).get("own_library") or {}


def briefs():
    p = niche_dir() / str(cfg().get("briefs") or "music/own_library.yaml")
    return load_yaml(p.relative_to(ROOT)) if p.exists() else {}


def made():
    """data/music/own.json as {"tracks": [...]}."""
    try:
        return json.loads((OWN / str(cfg().get("list") or "own.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"tracks": []}


def save_list(lst):
    lst["updated"] = status.stamp()
    lst["note"] = ("Our own background scores (AGENT.md 5.4), made by the Compose job. A plan names a track by its key; "
                   "'sections' are the times its hook, build, turn, payoff and loop start.")
    lst["tracks"] = sorted(lst.get("tracks") or [], key=lambda t: t.get("key", ""))
    (OWN / str(cfg().get("list") or "own.json")).write_text(json.dumps(lst, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def named(text):
    """The first banned name found in `text` (a composer, a film), or None."""
    low = " " + re.sub(r"\s+", " ", str(text).lower()) + " "
    for n in cfg().get("never_name") or []:
        if re.search(r"(?<![a-z])" + re.escape(str(n).lower()) + r"(?![a-z])", low):
            return n
    return None


def plan_for(track, lib):
    """The ElevenLabs composition plan for one track, and its section times. Raises ValueError on a bad brief."""
    fam = (lib.get("families") or {}).get(track.get("family"))
    shape = (lib.get("shapes") or {}).get(track.get("shape"))
    if not fam or not shape:
        raise ValueError(f"{track.get('key')}: unknown family or shape")
    glob = list(fam.get("styles") or []) + [f"{track['bpm']} BPM" if track.get("bpm") else None,
                                            track.get("scale") and f"in {track['scale']}", track.get("idea"), "instrumental"]
    glob = [str(g) for g in glob if g]
    secs, times, at = [], [], 0
    for s in shape:
        secs.append({"section_name": s["name"], "positive_local_styles": [str(x) for x in s.get("styles") or []],
                     "negative_local_styles": [], "duration_ms": int(s["seconds"] * 1000), "lines": []})
        times.append({"name": s["name"], "at": at})
        at += s["seconds"]
    plan = {"positive_global_styles": glob, "negative_global_styles": [str(x) for x in lib.get("avoid") or []], "sections": secs}
    bad = named(json.dumps(plan, ensure_ascii=False))
    if bad:
        raise ValueError(f"{track.get('key')}: the brief names '{bad}'. Describe the sound in musical words instead (AGENT.md 5.4).")
    return plan, times, at


def due(lib, lst, only=None, samples=False):
    """Tracks still to make. samples=True: one per family that has none yet, so Harish hears each sound before the rest
    of it is made (no credits spent on a style he would reject)."""
    have = {t.get("key") for t in lst.get("tracks") or []}
    todo = [t for t in lib.get("tracks") or [] if t.get("key") and t["key"] not in have and (not only or t["key"] == only)]
    if samples:
        heard = {t.get("family") for t in lst.get("tracks") or []}
        out = []
        for t in todo:
            if t.get("family") not in heard:
                out.append(t)
                heard.add(t.get("family"))
        return out
    return todo


def _api():
    from . import voice
    return voice.eleven().get("base", "https://api.elevenlabs.io"), voice.key()


def compose(plan, key):
    """mp3 bytes for one plan. Raises RuntimeError with ElevenLabs' own words on failure (never retried with a guess)."""
    base, k = _api()
    c = cfg()
    url = f"{base}/v1/music?output_format={c.get('output_format') or 'mp3_44100_192'}"
    body = {"composition_plan": plan, "model_id": c.get("model") or "music_v1"}
    r = requests.post(url, headers={"xi-api-key": k, "Content-Type": "application/json"}, json=body, timeout=600)
    if r.ok and "json" not in r.headers.get("content-type", "") and len(r.content) > 10_000:
        return r.content
    try:
        detail = r.json().get("detail")
    except ValueError:
        detail = r.text[:300]
    sugg = (detail or {}).get("data", {}).get("composition_plan_suggestion") if isinstance(detail, dict) else None
    if sugg and not named(json.dumps(sugg)):          # ElevenLabs offered a cleaned plan (a style it would not make): use it once
        r2 = requests.post(url, headers={"xi-api-key": k, "Content-Type": "application/json"},
                           json={**body, "composition_plan": sugg}, timeout=600)
        if r2.ok and "json" not in r2.headers.get("content-type", "") and len(r2.content) > 10_000:
            return r2.content
    raise RuntimeError(f"ElevenLabs Music said {r.status_code}: {str(detail)[:300]}")


def seconds(path, fallback):
    try:
        out = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return round(float(out), 1)
    except Exception:
        return float(fallback)


def upload(drive, path, name):
    from googleapiclient.http import MediaFileUpload
    from .drive import FOLDER
    mid = drive.music_folder() or drive.folder("music")
    sub = drive.find_child(mid, str(cfg().get("folder") or "own"), FOLDER)
    if not sub:
        sub = drive.svc.files().create(body={"name": str(cfg().get("folder") or "own"), "mimeType": FOLDER, "parents": [mid]},
                                       fields="id", supportsAllDrives=True).execute(num_retries=3)
    return drive._put(MediaFileUpload(str(path), mimetype="audio/mpeg"), sub["id"], name)


def entry(track, times, total, secs_long):
    return {"key": track["key"], "title": track["key"].replace("own_", "").replace("_", " ").title(), "file": track["key"] + ".mp3",
            "family": track["family"], "shape": track["shape"], "best": list(track.get("mood") or []), "bpm": track.get("bpm"), "scale": track.get("scale"),
            "idea": track.get("idea"), "seconds": secs_long, "hook_at": 0, "sections": times, "licence": "own",
            "made": dt.date.today().isoformat(), "planned_seconds": total}


def run(only=None, most=None, dry=False, samples=False):
    c, lib, lst = cfg(), briefs(), made()
    todo = due(lib, lst, only, samples)
    most = int(most or c.get("max_per_run") or 8)
    print(f"Own library: {len(lst.get('tracks') or [])} made, {len(todo)} to make; this run makes up to {most}.")
    if dry:
        for t in todo[:most]:
            plan, times, total = plan_for(t, lib)
            print(json.dumps({"key": t["key"], "seconds": total, "sections": times, "plan": plan}, ensure_ascii=False)[:900])
        return {"made": [], "dry": True, "left": len(todo)}
    if not c.get("enabled", True):
        return {"made": [], "note": "music.own_library is off"}
    from . import voice
    if not voice.key():
        return {"made": [], "note": "No ElevenLabs key reaches this job (secret ELEVENLABS_API_KEY)."}
    from .drive import Drive
    drive = Drive()
    CACHE.mkdir(parents=True, exist_ok=True)
    done, failed, note = [], [], ""
    for t in todo[:most]:
        sub = voice.subscription()
        if sub is not None and sub["left"] < int(c.get("reserve_credits") or 0):
            note = f"Stopped: {sub['left']} ElevenLabs credits left (reserve {c.get('reserve_credits')})."
            break
        try:
            plan, times, total = plan_for(t, lib)
            path = CACHE / (t["key"] + ".mp3")
            path.write_bytes(compose(plan, t["key"]))
            upload(drive, path, t["key"] + ".mp3")
            e = entry(t, times, total, seconds(path, total))
            after = voice.subscription()
            if sub is not None and after is not None:      # what this track cost, so the whole library's cost is known
                e["credits"] = max(0, sub["left"] - after["left"])
                print(f"credits: {e['credits']} for {t['key']}, {after['left']} left this month")
            lst.setdefault("tracks", []).append(e)
            save_list(lst)                              # after each track: a stop half-way keeps what was made
            done.append(t["key"])
            print("made", t["key"])
        except Exception as e:                          # fail soft: one track is held, never the run
            failed.append({"key": t.get("key"), "why": str(e)[:300]})
            print("held", t.get("key"), str(e)[:300])
            if "401" in str(e) or "402" in str(e) or "403" in str(e):
                note = "ElevenLabs refused the key or the plan (music needs a paid plan)."
                break
    out = {"made": done, "held": failed, "library": len(lst.get("tracks") or []), "to_make": len(todo) - len(done), "note": note}
    status.write(drive, "compose.json", out)
    if failed and not done:
        status.alert(drive, "Our music was not made", f"{len(failed)} track(s) held: {failed[0]['why'][:160]}",
                     "Nothing posted changed; reels keep the music they had.", "Check the ElevenLabs plan and key, then run compose-music again.",
                     level="warn")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--max", type=int)
    ap.add_argument("--samples", action="store_true", help="one track per style not yet heard")
    a = ap.parse_args(argv)
    if not a.dry:
        from .drive import Drive
        from .control import Control
        if Control(Drive()).mode == "sleep":            # the master switch first (CLAUDE.md rule 6)
            print("Asleep: no music made.")
            return 0
    out = run(a.only, a.max, a.dry, a.samples)
    print(json.dumps(out, ensure_ascii=False)[:1500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
