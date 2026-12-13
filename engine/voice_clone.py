"""Harish's own voice, cloned with AI4Bharat IndicF5 (AGENT.md 4.4): the main voice of every reel since 9 Dec (batch, below),
and the test job that makes sample lines for him to hear (config/voice-clone.yaml enabled false: the Engine never uses it).
Run by the voice-clone workflow (by itself when its code or settings change), never on a schedule:
  python -m engine.voice_clone --space   fast and free first: AI4Bharat's Space (shared graphics card)
  python -m engine.voice_clone --local   the lines still missing, with the same model on this computer (free, slower)
  python -m engine.voice_clone --upload  the samples and a short report to Drive voice-clone/samples/<date>/
Exit 3 from --space means some lines are still missing (the workflow then installs the model and runs --local).

The recording and its transcript live only in Drive voice-clone/ (the repository is public: CLAUDE.md rule 10).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import traceback

from .settings import load_yaml

CFG = load_yaml("config/voice-clone.yaml")
WORK = os.environ.get("VOICE_CLONE_WORK", "/tmp/voice-clone")
LINE = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\]\s*(.+)$")


def parse_transcript(text):
    """'[m:ss.s] words' lines; a blank line starts a new story. Returns [[(seconds, words), ...], ...]."""
    stories, cur = [], []
    for raw in text.splitlines():
        m = LINE.match(raw.strip())
        if m:
            cur.append((int(m.group(1)) * 60 + float(m.group(2)), m.group(3).strip()))
        elif not raw.strip() and cur:
            stories.append(cur)
            cur = []
    if cur:
        stories.append(cur)
    return stories


def ref_text(stories, a, b):
    """The words said inside the sample (a line counts if it starts inside it)."""
    return " ".join(t for s in stories for sec, t in s if a <= sec < b)


def sample_lines(stories, a, b, n):
    """The first line of each story that is not in the sample, n at most."""
    out = []
    for s in stories:
        if any(a <= sec < b for sec, _ in s):
            continue
        out.append(s[0][1])
    return out[:n]


def _ffmpeg():
    return shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()


def _state():
    p = os.path.join(WORK, "state.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def _save(st):
    with open(os.path.join(WORK, "state.json"), "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=2)


def prepare():
    """Fetch the recording and transcript from Drive, cut the voice sample. Done once per run."""
    st = _state()
    if st:
        return st
    from .drive import Drive
    os.makedirs(WORK, exist_ok=True)
    d = Drive()
    fid = d.folder(CFG["drive_folder"], create=False)
    if not fid:
        raise SystemExit(f"Drive folder {CFG['drive_folder']}/ is missing: put the recording and its transcript there.")
    rec, tr = d.find_child(fid, CFG["recording"]), d.find_child(fid, CFG["transcript"])
    if not rec or not tr:
        raise SystemExit(f"Drive {CFG['drive_folder']}/ needs {CFG['recording']} and {CFG['transcript']}.")
    full = d.download(rec["id"], os.path.join(WORK, "recording" + os.path.splitext(CFG["recording"])[1]))
    stories = parse_transcript(d.read_bytes(tr["id"]).decode("utf-8"))
    a, b = float(CFG["ref_from"]), float(CFG["ref_to"])
    ref = os.path.join(WORK, "ref.wav")
    subprocess.run([_ffmpeg(), "-y", "-v", "error", "-i", full, "-ss", str(a), "-to", str(b), "-ac", "1",
                    "-ar", str(CFG.get("sample_rate", 24000)), ref], check=True)
    os.remove(full)
    st = {"ref": ref, "ref_text": ref_text(stories, a, b),
          "lines": [{"n": i + 1, "text": t, "file": None, "made_on": None, "error": None}
                    for i, t in enumerate(sample_lines(stories, a, b, int(CFG.get("samples", 4))))]}
    if not st["ref_text"] or not st["lines"]:
        raise SystemExit("The transcript gave no sample words or no test lines: check its [m:ss] times and voice.clone ref_from/ref_to.")
    _save(st)
    return st


def _wav(path_in, n):
    out = os.path.join(WORK, f"sample_{n}.wav")
    subprocess.run([_ffmpeg(), "-y", "-v", "error", "-i", path_in, "-ac", "1", "-ar", str(CFG.get("sample_rate", 24000)), out], check=True)
    return out


def by_space(st):
    from gradio_client import Client, handle_file
    try:
        client = space_client(Client)
    except Exception as e:  # the Space is down or asleep: the local step makes every line
        print("Space not reachable:", space_why(e))
        return
    for ln in st["lines"]:
        if ln["file"]:
            continue
        for _ in range(int(CFG.get("space_tries", 2))):
            try:
                res = client.predict(ln["text"], handle_file(st["ref"]), st["ref_text"], api_name=CFG["space_api"])
                ln.update(file=_wav(res if isinstance(res, str) else res[0], ln["n"]), made_on="space", error=None)
                break
            except Exception as e:  # busy or out of free time: try once more, then leave it to the local step
                ln["error"] = space_why(e)
        print(f"line {ln['n']}: {'made on the Space' if ln['file'] else 'left for this computer'}")
        _save(st)


def by_local(st):
    import numpy as np
    import soundfile as sf
    from transformers import AutoModel
    model = AutoModel.from_pretrained(CFG["model"], trust_remote_code=True)
    for ln in st["lines"]:
        if ln["file"]:
            continue
        try:
            audio = model(ln["text"], ref_audio_path=st["ref"], ref_text=st["ref_text"])
            if audio.dtype == np.int16:
                audio = audio.astype(np.float32) / 32768.0
            out = os.path.join(WORK, f"sample_{ln['n']}.wav")
            sf.write(out, np.array(audio, dtype=np.float32), samplerate=int(CFG.get("sample_rate", 24000)))
            ln.update(file=out, made_on="this computer", error=None)
        except Exception as e:  # fail soft: one line held, the others still made (CLAUDE.md rule 4)
            ln["error"] = str(e)[:200]
            traceback.print_exc()
        print(f"line {ln['n']}: {'made' if ln['file'] else 'failed'}")
        _save(st)


def upload(st, day):
    from .drive import Drive
    d = Drive()
    folder = f"{CFG['drive_folder']}/samples/{day}"
    rep = [f"Your cloned voice, test samples ({day}). The Engine does NOT use this voice until you approve it.", "",
           f"Your voice sample: the first {CFG['ref_to']} seconds of {CFG['recording']} (your_sample.wav).", ""]
    d.upload(st["ref"], folder, "your_sample.wav")
    for ln in st["lines"]:
        if ln["file"]:
            mp3 = ln["file"][:-4] + ".mp3"
            subprocess.run([_ffmpeg(), "-y", "-v", "error", "-i", ln["file"], "-b:a", "128k", mp3], check=True)
            d.upload(mp3, folder, f"sample_{ln['n']}.mp3")
            rep.append(f"sample_{ln['n']}.mp3 (made on {ln['made_on']}): {ln['text']}")
        else:
            rep.append(f"line {ln['n']} could not be made: {ln['text']}")
    rep += ["", "Like it? Tell the Workshop chat: \"approve my cloned voice\". Not right? Say what sounds off."]
    d.write_text(folder, "report.txt", "\n".join(rep))
    print("\n".join(rep))
    return sum(1 for ln in st["lines"] if ln["file"])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--space", action="store_true")
    ap.add_argument("--local", action="store_true")
    ap.add_argument("--upload", metavar="DATE")
    a = ap.parse_args(argv)
    st = prepare()
    if a.space:
        by_space(st)
        sys.exit(3 if any(not ln["file"] for ln in st["lines"]) else 0)
    if a.local:
        by_local(st)
    if a.upload:
        sys.exit(0 if upload(st, a.upload) else 1)



# ---------------------------------------------------------------- the Engine's main voice (Harish approved, 9 Dec)
# The model runs in its own Python (CLONE_PY, set up by the make jobs from requirements-voice-clone-local.txt), through
# engine/clone_speak.py, so its packages never touch the reel maker's. No CLONE_PY: the backup voice speaks.

SPEAKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clone_speak.py")
_REF = {}


def on():
    return bool(CFG.get("enabled")) and bool(os.environ.get("CLONE_PY"))


def tone(plan):
    """deeper or higher: the plan's own choice ("voice": {"tone": ...}), else its mood, else its series, else the default."""
    tones = CFG.get("tones") or {}
    t = str((plan or {}).get("tone") or "").lower()
    if t in tones:
        return t
    mood = str((plan or {}).get("mood") or "").lower()
    if any(m in mood for m in CFG.get("deeper_moods") or []):
        return "deeper"
    if any(m in mood for m in CFG.get("higher_moods") or []):
        return "higher"
    if str((plan or {}).get("series") or "") in (CFG.get("deeper_series") or []):
        return "deeper"
    return CFG.get("default_tone", "higher")


def words_even(text, secs):
    """The clone gives no word times: each word gets a share of the line by its length (subtitles and cues follow)."""
    toks = [w.strip(".,!?;:\"'“”‘’()[]…-–—|") for w in str(text).split()]
    toks = [w for w in toks if w]
    total = sum(len(w) + 1 for w in toks) or 1
    out, t = [], 0.0
    for w in toks:
        d = secs * (len(w) + 1) / total
        out.append({"w": w, "t": round(t, 3), "d": round(max(0.05, d * 0.92), 3)})
        t += d
    return out


def reference(drive, workdir):
    """The voice sample (the recording's first seconds, cut) and its words, once per job."""
    if _REF.get("ref") and os.path.exists(_REF["ref"]):
        return _REF["ref"], _REF["text"]
    fid = drive.folder(CFG["drive_folder"], create=False)
    rec = drive.find_child(fid, CFG["recording"]) if fid else None
    tr = drive.find_child(fid, CFG["transcript"]) if fid else None
    if not rec or not tr:
        raise RuntimeError(f"the voice recording is missing from Drive {CFG['drive_folder']}/")
    os.makedirs(workdir, exist_ok=True)
    full = drive.download(rec["id"], os.path.join(workdir, "recording" + os.path.splitext(CFG["recording"])[1]))
    a, b = float(CFG["ref_from"]), float(CFG["ref_to"])
    ref = os.path.join(workdir, "ref.wav")
    subprocess.run([_ffmpeg(), "-y", "-v", "error", "-i", full, "-ss", str(a), "-to", str(b), "-ac", "1",
                    "-ar", str(CFG.get("sample_rate", 24000)), ref], check=True)
    os.remove(full)
    _REF.update(ref=ref, text=ref_text(parse_transcript(drive.read_bytes(tr["id"]).decode("utf-8")), a, b))
    return _REF["ref"], _REF["text"]


def speed():
    """Our own voice's speed, kept between 1x and 1.25x (Harish, 11 Dec; engine/speed.py)."""
    try:
        from .speed import clamp
    except ImportError:
        from engine.speed import clamp
    return clamp(CFG.get("speed", 1.0))


def breath():
    """Seconds of extra pause after each line of a reel but the last, in our own voice (Harish, 13 Dec), 0 to 1.5."""
    try:
        return max(0.0, min(1.5, float(CFG.get("breath_s", 0) or 0)))
    except (TypeError, ValueError):
        return 0.0


POLISH_FILTERS = {"highpass", "lowpass", "equalizer", "highshelf", "lowshelf", "deesser", "acompressor"}   # tone only: no echo or reverb


def polish():
    """The tone finish every line gets after pitch and speed (config/voice-clone.yaml `polish`), or "" when it is off or not
    plain tone shaping: only the filters in POLISH_FILTERS, with simple settings (13 Dec, Harish: sharper, less machine-like,
    no reverb)."""
    v = str(CFG.get("polish") or "").strip()
    if not v or not re.fullmatch(r"[a-z]+(=[A-Za-z0-9_.:=-]+)?(,[a-z]+(=[A-Za-z0-9_.:=-]+)?)*", v):
        return ""
    return v if all(f.split("=", 1)[0] in POLISH_FILTERS for f in v.split(",")) else ""


def finish(raw, out, semitones):
    """One change, once: the clone's line trimmed at its edges, its pitch moved by resampling, its speed set to `speed`,
    then its tone finished (`polish`). If the finish fails, the line goes out without it (CLAUDE.md rule 4)."""
    sr = int(CFG.get("sample_rate", 24000))
    p = 2 ** (float(semitones) / 12)
    trim = "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse"
    tempo = speed() / p
    pol = polish()
    for tone in ([pol, ""] if pol else [""]):
        for rs in (":resampler=soxr:precision=28", ""):          # the clean resampler when this ffmpeg has it
            af = f"{trim},asetrate={sr}*{p:.6f},aresample={sr}{rs},atempo={tempo:.6f}" + (f",{tone}" if tone else "")
            r = subprocess.run([_ffmpeg(), "-y", "-v", "error", "-i", raw, "-af", af, "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", out])
            if r.returncode == 0:
                return out
    raise RuntimeError("the voice line could not be finished")


def _seconds(path):
    r = subprocess.run([_ffmpeg(), "-i", path, "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"time=(\d+):(\d+):(\d+(?:\.\d+)?)", r.stderr or "")
    h, mi, s = m[-1] if m else (0, 0, 0)
    return int(h) * 3600 + int(mi) * 60 + float(s)


def space_client(Client):
    """The Space's client. gradio_client 2.x names the key `token`; older ones `hf_token` (9 Dec: the old name stopped every
    reel from using the Space, so the slower local copy spoke)."""
    tok = os.environ.get("HF_TOKEN") or None
    try:
        return Client(CFG["space"], token=tok, verbose=False)
    except TypeError:
        return Client(CFG["space"], hf_token=tok, verbose=False)


def space_lines(job):
    """Make what the Space can of a reel's lines (job["lines"][i]["out"], 24 kHz mono). Never raises: whatever is missing
    afterwards is made on this computer. Off with `space_for_reels: false` in config/voice-clone.yaml."""
    if not CFG.get("space") or CFG.get("space_for_reels") is False:
        return 0
    try:
        from gradio_client import Client, handle_file
        client = space_client(Client)
    except Exception as e:   # noqa: BLE001  not installed, down or asleep
        print("voice: the Space is not reachable, this computer speaks:", str(e)[:120], file=sys.stderr)
        return 0
    made, why = 0, ""
    for ln in job["lines"]:
        for _ in range(int(CFG.get("space_tries", 2))):
            try:
                res = client.predict(ln["text"], handle_file(job["ref"]), job["ref_text"], api_name=CFG["space_api"])
                src = res if isinstance(res, str) else res[0]
                subprocess.run([_ffmpeg(), "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", str(job["sample_rate"]), ln["out"]], check=True)
                made += 1
                break
            except Exception as e:   # noqa: BLE001  busy or out of free time: once more, then this computer
                why = space_why(e)
                continue
        else:
            break                            # the Space stopped answering: leave the rest to this computer
    # 13 Dec: the Space's own answer is printed, so the logs show why it stopped (out of free time, asleep, busy)
    print(f"voice: {made} of {len(job['lines'])} lines made on the Space" + (f" (it said: {why})" if why else ""), file=sys.stderr)
    return made


def space_why(e):
    """The Space's answer when it makes no line, in one short line, with any key or link masked (CLAUDE.md rule 10)."""
    t = " ".join(f"{type(e).__name__}: {e}".split())
    t = re.sub(r"hf_[A-Za-z0-9]{6,}", "hf_***", t)
    t = re.sub(r"https?://\S+", "<link>", t)
    return t[:200]


def local_budget(n_lines, now=None):
    """Seconds the Make job's own computer may spend on this reel's missing lines: the model's load and each line, up to the
    cap, and never past the Make job's end (MAKE_DEADLINE, seconds since 1970, set by make.yml) less a reserve for the
    reel's picture. 0 means: not enough time left, the backup voice speaks at once (13 Dec)."""
    want = int(CFG.get("local_seconds_load", 240)) + int(CFG.get("local_seconds_per_line", 240)) * max(0, int(n_lines))
    secs = min(want, int(CFG.get("max_seconds_per_reel", 2100)))
    try:
        end = float(os.environ.get("MAKE_DEADLINE") or 0)
    except ValueError:
        end = 0
    if end:
        left = end - (time.time() if now is None else now) - int(CFG.get("job_reserve_seconds", 600))
        secs = min(secs, int(left))
    return secs if secs >= int(CFG.get("min_seconds_local", 300)) else 0


def line_key(text, semis):
    """The name a finished line is kept under in Drive work/voice-cache: its words and everything that changes its sound."""
    return hashlib.md5(json.dumps([text, CFG.get("model"), CFG.get("recording"), CFG.get("ref_from"), CFG.get("ref_to"), semis,
                                   CFG.get("speed")] + ([polish()] if polish() else []), ensure_ascii=False).encode()).hexdigest()[:20]


def plan_lines(plan, reel_id=None):
    """A reel's lines as our own voice makes them: (tone, semitones, [{"line", "text", "name", "seed"}]). The reel (batch)
    and the voice-ahead job (engine/voice_ahead.py) both use this, so a line made ahead is the very line the reel asks for."""
    tn = tone(plan)
    semis = (CFG.get("tones") or {}).get(tn, 0)
    seed = int(hashlib.md5(str(reel_id or "reel").encode()).hexdigest()[:7], 16)           # same plan, same reel (rule 2)
    items = []
    for i, l in enumerate(plan["lines"]):
        t = str(l["text"]).strip()
        items.append({"line": i, "text": t, "name": f"clone_{line_key(t, semis)}.wav", "seed": seed + i})
    return tn, semis, items


def have(item, outdir, drive):
    """True when the finished line (sound and word timings) is here, or was fetched from Drive work/voice-cache."""
    from . import voice as V
    out = os.path.join(outdir, item["name"])
    return (os.path.exists(out) and os.path.getsize(out) > 1000 and os.path.exists(out + ".json")) or V._cache_get(drive, item["name"], out)


def cached(item, drive):
    """True when the finished line is already kept in Drive work/voice-cache (a look only, nothing downloaded)."""
    from . import voice as V
    try:
        folder = drive.folder(V.CACHE_FOLDER)
        return bool(drive.find_child(folder, item["name"]) and drive.find_child(folder, item["name"] + ".json"))
    except Exception:
        return False


def ahead_running(drive, now=None):
    """The voice-ahead job's note (Drive status/voice-ahead.json) when it is making lines right now, else None."""
    if not drive:
        return None
    try:
        st = drive.read_json("status", "voice-ahead.json") or {}
    except Exception:
        return None
    t = time.time() if now is None else now
    if st.get("state") == "running" and 0 <= t - float(st.get("started") or 0) <= int(CFG.get("ahead_wait_max_s", 3600)):
        return st
    return None


def wait_for_ahead(todo, outdir, drive, sleep=time.sleep):
    """While the voice-ahead job is making this day's lines on its many computers at once, wait for the missing ones to
    land in the voice cache instead of making them again here, one by one (13 Dec, Harish: "free and reliable, no
    fall back"). Never past the Make job's end less its reserve. → the lines still missing."""
    st = ahead_running(drive)
    if not st or not todo or not {it["name"] for it in todo} & {x.get("name") for x in st.get("todo") or []}:
        return todo                          # not on its list (a plan changed or came later): made here at once
    end = float(st.get("started") or time.time()) + int(CFG.get("ahead_wait_max_s", 3600))
    try:
        dl = float(os.environ.get("MAKE_DEADLINE") or 0)
    except ValueError:
        dl = 0
    if dl:
        end = min(end, dl - int(CFG.get("job_reserve_seconds", 600)) - int(CFG.get("min_seconds_local", 300)))
    print(f"voice: {len(todo)} line(s) are being made ahead on other computers; waiting for them", file=sys.stderr)
    while todo and time.time() < end:
        sleep(int(CFG.get("ahead_poll_s", 30)))
        todo = [it for it in todo if not have(it, outdir, drive)]
        if not ahead_running(drive):          # the job ended: one last look, then this computer makes the rest
            todo = [it for it in todo if not have(it, outdir, drive)]
            break
    return todo


def speak(todo, outdir, drive, secs=None):
    """Make the raw sound of each line in `todo` (<outdir>/<name>.raw.wav): AI4Bharat's Space first (fast, free while its
    daily time lasts), then this computer (free, about 3 to 4 minutes a line). → why it stopped early, or None."""
    ref, rtext = reference(drive, os.path.join(outdir, "_ref"))
    job = {"model": CFG["model"], "ref": ref, "ref_text": rtext, "sample_rate": int(CFG.get("sample_rate", 24000)),
           "lines": [{"text": it["text"], "out": os.path.join(outdir, it["name"]) + ".raw.wav", "seed": it["seed"]} for it in todo]}
    space_lines(job)                     # fast and free first: AI4Bharat's Space (the same model); the rest on this computer
    job["lines"] = [ln for ln in job["lines"] if not os.path.exists(ln["out"])]
    if not job["lines"]:
        return None
    secs = local_budget(len(job["lines"])) if secs is None else secs
    if not os.environ.get("CLONE_PY"):
        return "our cloned voice is not set up on this job and the Space did not answer"
    if not secs:
        return "too little time left in this Make job for our cloned voice"
    jp = os.path.join(outdir, "job.json")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(job, f, ensure_ascii=False)
    t0, failed = time.time(), None
    try:
        subprocess.run([os.environ["CLONE_PY"], SPEAKER, jp], check=True, timeout=secs)
    except subprocess.TimeoutExpired:
        failed = "our cloned voice took too long on this job"
    except Exception as e:
        failed = f"our cloned voice did not answer ({str(e)[:120]})"
    done = sum(1 for ln in job["lines"] if os.path.exists(ln["out"]))
    print(f"voice: {done} of {len(job['lines'])} lines made on this computer in {int(time.time() - t0)} s "
          f"(allowed {secs} s)", file=sys.stderr)
    return failed


def keep(todo, outdir, drive, semis):
    """Finish every line that was made (pitch, speed, tone) and keep it in Drive work/voice-cache, even when the reel goes
    to another voice, so it is never made twice (13 Dec: lines made before a timeout were thrown away). → the first
    line still missing, or None."""
    from . import voice as V
    missing = None
    for it in todo:
        f = os.path.join(outdir, it["name"])
        if not os.path.exists(f + ".raw.wav"):
            missing = missing if missing is not None else it["line"]
            continue
        finish(f + ".raw.wav", f, semis)
        os.remove(f + ".raw.wav")
        with open(f + ".json", "w", encoding="utf-8") as fh:
            json.dump(words_even(it["text"], _seconds(f)), fh, ensure_ascii=False)
        V._cache_put(drive, it["name"], f)
    return missing


def batch(plan, outdir, drive=None, reel_id=None):
    """Every line of a reel in Harish's voice. → {"ok", "provider": "clone", "tone", "clips": [{"line","file","seconds","words"}]}
    or {"ok": False, "error"}. Lines made before (Drive work/voice-cache, often by the voice-ahead job) are reused; one
    failed line fails the reel (one voice per reel)."""
    if not CFG.get("enabled"):
        return {"ok": False, "error": "our cloned voice is switched off (config/voice-clone.yaml)"}
    os.makedirs(outdir, exist_ok=True)
    tn, semis, items = plan_lines(plan, reel_id)
    todo = [it for it in items if not have(it, outdir, drive)]
    reused = len(items) - len(todo)
    todo = wait_for_ahead(todo, outdir, drive)
    if todo:
        try:
            failed = speak(todo, outdir, drive)
        except Exception as e:
            return {"ok": False, "error": f"the voice sample could not be read ({str(e)[:120]})"}
        missing = keep(todo, outdir, drive, semis)
        if failed:
            return {"ok": False, "error": failed}
        if missing is not None:
            return {"ok": False, "error": f"our cloned voice could not say line {missing + 1}"}
    out = []
    for it in items:
        f = os.path.join(outdir, it["name"])
        with open(f + ".json", encoding="utf-8") as fh:
            out.append({"line": it["line"], "file": os.path.abspath(f), "seconds": _seconds(f), "words": json.load(fh)})
    return {"ok": True, "provider": "clone", "speed": speed(), "tone": tn, "reused": reused, "clips": out}


# Last, after every name it uses is defined (13 Dec: in the middle of the file, the samples job ran main() before
# space_client existed, so it never tried the Space and made every sample on its own computer).
if __name__ == "__main__":
    main()
