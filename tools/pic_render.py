"""Throwaway (15 Dec, not for merge): draw stills of breakdown plans with the picture fixes, stand-in timing, no voice."""
import glob, json, os, subprocess, sys
from PIL import Image
from engine import logocheck as LC
ROOT = os.getcwd()
os.makedirs("plans/_tmp", exist_ok=True); os.makedirs("out/render", exist_ok=True)
for src in sys.argv[1:]:
    p = json.load(open(src, encoding="utf-8"))
    rid = "2026-12-16" + (p.get("reel_id") or p["id"])[10:]
    p["id"] = p["reel_id"] = rid
    notes, held = LC.guard(p)
    print(rid, "NOTES", notes, "HELD", held, flush=True)
    path = f"plans/_tmp/{rid}.json"; json.dump(p, open(path, "w"), ensure_ascii=False)
    work = f"engine/.work/{rid}"
    subprocess.run([sys.executable, "engine/render/standin.py", path, work], check=True)
    tl = json.load(open(f"{work}/timeline.json"))
    sc = tl if isinstance(tl, list) else tl.get("screens") or tl.get("timeline") or []
    ts = []
    for e in sc:
        if isinstance(e, dict) and e.get("kind") in ("detail", "spotlight_reveal", "then_now", "title"):
            s0, s1 = e.get("start", 0), e.get("end", e.get("start", 0) + 4)
            ts += [round(s0 + min(2.6, (s1 - s0) * .6), 2), round(s1 - .3, 2)]
    ts = ts or [1.5, 8]
    print(rid, "stills at", ts, flush=True)
    r = subprocess.run(["node", "engine/render/render.mjs", path, "--stills", ",".join(map(str, ts)), "--skip-audio"])
    ims = [Image.open(f).convert("RGB").resize((360, 640)) for f in sorted(glob.glob(f"{work}/still_*.jpg"))]
    if ims:
        sheet = Image.new("RGB", (360 * len(ims), 640))
        for n, im in enumerate(ims): sheet.paste(im, (360 * n, 0))
        sheet.save(f"out/render/{rid}.jpg", quality=80)
