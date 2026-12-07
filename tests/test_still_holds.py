"""7 Dec 2026 (Harish): a short planned pause never holds a reel; a real freeze still does.
The calm look lets each screen land and stand still to be read; six updates were held for that.
Run: python -m tests.test_still_holds   (no keys, no Drive; needs ffmpeg)"""
import json, os, shutil, subprocess, sys, tempfile

from tests.test_control_room import check

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def video(d, parts):
    """parts: [(seconds, moving)]. Moving parts are a test pattern; still parts repeat one frame."""
    files = []
    for k, (sec, moving) in enumerate(parts):
        f = os.path.join(d, f"p{k}.mp4")
        src = "testsrc2=s=270x480:r=30" if moving else "color=c=0x334455:s=270x480:r=30"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-t", str(sec), "-pix_fmt", "yuv420p", f], check=True)
        files.append(f)
    lst = os.path.join(d, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    out = os.path.join(d, "reel.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi", "-i", "sine=f=220:r=48000",
                    "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out], check=True)
    return out


def inspect(parts, screens):
    with tempfile.TemporaryDirectory() as d:
        mp4 = video(d, parts)
        total = sum(p[0] for p in parts)
        tl = {"duration": total, "screens": [{"start": a, "end": b} for a, b in screens]}
        json.dump(tl, open(os.path.join(d, "timeline.json"), "w"))
        json.dump({"length_s": [1, 60]}, open(os.path.join(d, "plan.json"), "w"))
        r = subprocess.run([sys.executable, os.path.join(ROOT, "engine", "render", "check_reel.py"), mp4,
                            os.path.join(d, "timeline.json"), os.path.join(d, "plan.json")], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)["checks"]["no_frozen_picture_over_1s"]


def main():
    try:
        import numpy  # noqa: F401  (the inspection needs it; the light test machine has none)
    except ImportError:
        numpy = None
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe") and numpy):
        print("skip: no ffmpeg/ffprobe/numpy on this machine (the inspection itself runs where they are)")
        return
    c = inspect([(3, 1), (2, 0), (3, 1), (2.5, 0)], [(0, 5), (5, 10.5)])
    check(c["ok"] and len(c["planned_holds"]) == 2, "a 2 s hold at the end of a screen and a 2.5 s still last screen pass")
    c = inspect([(2, 1), (3, 0), (3, 1)], [(0, 3), (3, 8)])
    check(not c["ok"], "a still that runs across a screen change (the picture did not move on) still holds the reel")
    c = inspect([(2, 1), (5, 0), (2, 1), (2, 1)], [(0, 9), (9, 11)])
    check(not c["ok"], "a 5 s still in the middle of a screen still holds the reel")
    c = inspect([(2, 1), (7, 0)], [(0, 2), (2, 9)])
    check(not c["ok"], "a 7 s still last screen still holds the reel")
    print("still holds:", "all good" if not check.failed else f"{check.failed} failed")
    sys.exit(1 if check.failed else 0)


if __name__ == "__main__":
    main()
