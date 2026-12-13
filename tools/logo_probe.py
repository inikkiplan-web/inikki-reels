"""Scratch probe 3 (not merged): fainter outlines."""
import glob, json, sys, collections, base64, io
sys.path.insert(0, ".")
from PIL import Image, ImageDraw
from engine import logocheck as LC
vids = {}
for f in sorted(glob.glob("plans/2026-12-*/*.json")) + sorted(glob.glob("plans/bank/*.json")):
    p = json.load(open(f, encoding="utf-8"))
    if p.get("series") not in ("film-breakdown", "trailer-breakdown"):
        continue
    for k, a in (p.get("assets") or {}).items():
        yid, frame = LC.video_of(a)
        if yid:
            vids.setdefault((yid, frame), (f.split("/")[-1][:40], k, a))
res = collections.defaultdict(dict)
for edge, share in ((48, 0.12), (32, 0.12), (24, 0.12), (24, 0.08)):
    LC.EDGE, LC.CELL_SHARE = edge, share
    LC._seen.clear()
    n = 0
    for v, (f, k, a) in vids.items():
        r = LC.logos(a)
        res[v][(edge, share)] = r
        n += bool(r)
    print("EDGE", edge, share, "pictures with a logo:", n, "of", len(vids))
tiles = []
for v, d in res.items():
    if d[(24, 0.08)] != d[(48, 0.12)] and len(tiles) < 32:
        f, k, a = vids[v]
        print("TILE", len(tiles), f, k, "48:", d[(48, 0.12)], "32:", d[(32, 0.12)], "24:", d[(24, 0.12)], "24/.08:", d[(24, 0.08)])
        im = Image.open(LC._frame(*v)).convert("RGB").resize((320, 180)); dr = ImageDraw.Draw(im)
        for col, key in (((0, 255, 255), (24, 0.08)), ((255, 255, 0), (24, 0.12)), ((255, 0, 0), (32, 0.12))):
            for b in d[key] or []:
                dr.rectangle([b[0]*320, b[1]*180, (b[0]+b[2])*320, (b[1]+b[3])*180], outline=col, width=2)
        tiles.append(im)
for page in range(0, len(tiles), 12):
    part = tiles[page:page + 12]
    W = Image.new("RGB", (1280, 180 * ((len(part) + 3) // 4)))
    for i, im in enumerate(part):
        W.paste(im, ((i % 4) * 320, (i // 4) * 180))
    b = io.BytesIO(); W.save(b, "JPEG", quality=70); s = base64.b64encode(b.getvalue()).decode()
    for j in range(0, len(s), 2000):
        print(f"IMG{page // 12}:" + s[j:j + 2000])
