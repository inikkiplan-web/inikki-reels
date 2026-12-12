#!/usr/bin/env python3
"""Look at the motion library (templates/stage/library.js) without keys or Drive:
    NODE_PATH=... python3 engine/tools/library_preview.py [--finish glass,bold] [--overlaps] [--at 0.85]

It draws two stand-in pictures (abstract shapes, no real film or face) into engine/.cache/stills/library_demo/, puts them
in place of the test reel's two trailer frames (nothing is fetched), renders
plans/reference/breakdown-library-demo.json once per finish with stand-in timing (python -m engine.render --local), takes
one still of every screen once its graphic has landed, and puts them on one contact sheet per finish:
engine/.work/library_preview/<finish>.jpg. --overlaps also scans every frame for words sitting on words.
"""
import argparse
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEMO = os.path.join(ROOT, "plans", "reference", "breakdown-library-demo.json")
STILLS = os.path.join(ROOT, "engine", ".cache", "stills", "library_demo")
OUT = os.path.join(ROOT, "engine", ".work", "library_preview")
FINISHES = ["glass", "bold", "line", "print"]
KITS = {"glass": "royal", "bold": "paper", "line": "neon", "print": "noir"}       # a colour kit per finish, for variety


def _grad(w, h, top, bottom):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        p = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[k] + (bottom[k] - top[k]) * p) for k in range(3)))
    return im


def _skyline(d, w, h, base, col, seed, lights):
    import random
    r = random.Random(seed)
    x = 0
    while x < w:
        bw, bh = r.randint(60, 160), r.randint(int(h * .18), int(h * .55))
        d.rectangle([x, base - bh, x + bw, base], fill=col)
        if lights:
            for wy in range(base - bh + 20, base - 10, 34):
                for wx in range(x + 12, x + bw - 16, 26):
                    if r.random() < .35:
                        d.rectangle([wx, wy, wx + 10, wy + 16], fill=(255, 214, 140))
        x += bw + r.randint(4, 20)


def _figure(w, h, top, bottom, rim):
    """A head-and-shoulders silhouette lit from one side: a stand-in portrait with no face in it."""
    im = _grad(w, h, top, bottom)
    sil = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(sil)
    cx = w // 2
    d.ellipse([cx - w * .17, h * .2, cx + w * .17, h * .2 + w * .4], fill=255)
    d.rounded_rectangle([cx - w * .4, h * .2 + w * .42, cx + w * .4, h * 1.2], radius=int(w * .18), fill=255)
    glow = sil.filter(ImageFilter.GaussianBlur(18))
    light = Image.new("RGB", (w, h), rim)
    im = Image.composite(light, im, glow.point(lambda v: int(v * .55)))
    im = Image.composite(Image.new("RGB", (w, h), (10, 10, 14)), im, sil.filter(ImageFilter.GaussianBlur(2)))
    return im


def stills():
    os.makedirs(STILLS, exist_ok=True)
    w, h = 1280, 720
    night = _grad(w, h, (8, 12, 40), (60, 30, 80))
    d = ImageDraw.Draw(night)
    d.ellipse([930, 90, 1050, 210], fill=(250, 240, 210))
    _skyline(d, w, h, h, (12, 10, 24), 3, True)
    night.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(STILLS, "night.jpg"), quality=90)
    city = _grad(w, h, (250, 150, 90), (120, 60, 110))
    d = ImageDraw.Draw(city)
    d.ellipse([200, 260, 360, 420], fill=(255, 220, 160))
    _skyline(d, w, h, h, (40, 22, 40), 9, False)
    d.rectangle([880, 200, 960, 300], fill=(255, 230, 150))                       # the lit window the spotlight finds
    d.rectangle([905, 220, 935, 300], fill=(20, 12, 20))
    city.save(os.path.join(STILLS, "city.jpg"), quality=90)
    _figure(720, 900, (30, 60, 90), (10, 16, 30), (120, 200, 255)).save(os.path.join(STILLS, "face_a.jpg"), quality=90)
    _figure(720, 900, (90, 40, 30), (25, 10, 12), (255, 170, 90)).save(os.path.join(STILLS, "face_b.jpg"), quality=90)


def times(plan, at):
    t, out = 0.0, []
    for s in plan["screens"]:
        d = float(s.get("dur", 3.0))
        out.append((s["kind"], round(t + d * at, 2)))
        t += d
    return out


def sheet(paths, labels, out, cols=6):
    w, h = 270, 480
    rows = math.ceil(len(paths) / cols)
    s = Image.new("RGB", (cols * w, rows * (h + 30)), (14, 14, 18))
    d = ImageDraw.Draw(s)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 16)
    except OSError:
        f = ImageFont.load_default()
    for k, (p, lab) in enumerate(zip(paths, labels)):
        x, y = (k % cols) * w, (k // cols) * (h + 30)
        s.paste(Image.open(p).resize((w, h)), (x, y))
        d.text((x + 8, y + h + 6), lab, fill=(240, 240, 240), font=f)
    s.save(out, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--finish", default=",".join(FINISHES))
    ap.add_argument("--at", type=float, default=.86, help="where in each screen the still is taken (0-1)")
    ap.add_argument("--overlaps", action="store_true")
    a = ap.parse_args()
    stills()
    os.makedirs(OUT, exist_ok=True)
    base = json.load(open(DEMO, encoding="utf-8"))
    report = {}
    for fin in a.finish.split(","):
        plan = json.loads(json.dumps(base))
        plan["id"] = f"{base['id']}-{fin}"
        plan["finish"], plan["design"] = fin, KITS.get(fin, base.get("design"))
        for key in ("night", "city"):        # offline: our drawn stand-ins, not the trailer frames
            plan["assets"][key] = {"src": f"engine/.cache/stills/library_demo/{key}.jpg"}
        path = os.path.join(OUT, f"{fin}.json")
        json.dump(plan, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ts = times(plan, a.at)
        # straight to the renderer: a preview of the template, not a reel, so the day's plan check is not run on it
        subprocess.run([sys.executable, "-c", "import sys; from engine.render import render; render(sys.argv[1], local=True, snap=sys.argv[2])",
                        path, ",".join(str(t) for _, t in ts)], cwd=ROOT, check=True)
        work = os.path.join(ROOT, "engine", ".work", plan["id"])
        paths = [os.path.join(work, f"still_{str(t).replace('.', '_')}.jpg") for _, t in ts]
        sheet(paths, [k for k, _ in ts], os.path.join(OUT, f"{fin}.jpg"))
        if a.overlaps:
            r = subprocess.run(["node", os.path.join(ROOT, "engine", "render", "render.mjs"), path, "--skip-audio", "--overlaps"],
                               cwd=ROOT, capture_output=True, text=True, check=True)
            report[fin] = json.loads(r.stdout.strip().splitlines()[-1])["overlaps"]
        print("sheet:", os.path.join(OUT, f"{fin}.jpg"))
    if a.overlaps:
        print(json.dumps(report, ensure_ascii=False, indent=1))
        sys.exit(1 if any(report.values()) else 0)


if __name__ == "__main__":
    main()
