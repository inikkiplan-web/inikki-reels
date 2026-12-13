"""Scratch probe 5 (not merged): pictures that only the finer outline step catches."""
import glob, json, sys, base64, io
sys.path.insert(0, ".")
from PIL import Image, ImageDraw
from engine import logocheck as LC
vids = {}
for f in sorted(glob.glob("plans/2026-12-*/*.json")) + sorted(glob.glob("plans/bank/*.json")):
    p = json.load(open(f, encoding="utf-8"))
    if p.get("series") in ("film-breakdown", "trailer-breakdown"):
        for k, a in (p.get("assets") or {}).items():
            yid, frame = LC.video_of(a)
            if yid and yid not in vids:
                vids[yid] = (f.split("/")[-1][:40], k, a)
tiles = []
for yid, (f, k, a) in vids.items():
    out = {}
    for e in (48, 32):
        LC.EDGE = e; LC._seen.clear(); out[e] = LC.logos(a) or []
    new = [b for b in out[32] if not LC.hits(b, out[48])]
    if new:
        print("TILE", len(tiles), f, k, "48:", out[48], "32:", out[32])
        im = Image.open(LC._frame(yid, LC.video_of(a)[1])).convert("RGB").resize((320, 180)); d = ImageDraw.Draw(im)
        for b in new:
            d.rectangle([b[0]*320, b[1]*180, (b[0]+b[2])*320, (b[1]+b[3])*180], outline=(255, 0, 0), width=2)
        tiles.append(im)
for page in range(0, len(tiles), 12):
    part = tiles[page:page + 12]
    W = Image.new("RGB", (1280, 180 * ((len(part) + 3) // 4)))
    for i, im in enumerate(part):
        W.paste(im, ((i % 4) * 320, (i // 4) * 180))
    b = io.BytesIO(); W.save(b, "JPEG", quality=72); s = base64.b64encode(b.getvalue()).decode()
    for j in range(0, len(s), 2000):
        print(f"IMG{page // 12}:" + s[j:j + 2000])
