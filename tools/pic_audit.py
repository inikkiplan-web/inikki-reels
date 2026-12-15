"""Throwaway (15 Dec audit): every YouTube frame today's breakdowns use, with the faces found (green), the logo boxes the
watermark guard finds (red) and each zoom screen's planned spot (yellow). Writes out/audit/*.jpg."""
import glob, io, json, pathlib, sys
from PIL import Image, ImageDraw
from engine import logocheck as L, faces as F

out = pathlib.Path("out/audit"); out.mkdir(parents=True, exist_ok=True)
for pf in sorted(glob.glob(sys.argv[1])):
    plan = json.load(open(pf)); tiles = []
    spots = {s.get("image"): s.get("spot") for s in plan.get("screens") or [] if s.get("spot")}
    for k, a in (plan.get("assets") or {}).items():
        yid, fr = L.video_of(a)
        if not yid:
            continue
        try:
            p = L._frame(yid, fr)
        except Exception as e:
            print(k, "fetch failed", e); continue
        im = Image.open(p).convert("RGB").resize((640, 360)); d = ImageDraw.Draw(im)
        fam = fr.rstrip("123").replace("default", "") if fr[-1].isdigit() else "maxres"
        logos = L.logos(a); fs = F.main_faces(F.find(p))
        for b in logos or []:
            d.rectangle([b[0]*640, b[1]*360, (b[0]+b[2])*640, (b[1]+b[3])*360], outline=(255, 0, 0), width=3)
        for b in fs:
            d.rectangle([b[0]*640, b[1]*360, (b[0]+b[2])*640, (b[1]+b[3])*360], outline=(0, 255, 0), width=3)
        sp = spots.get(k)
        if sp:
            d.ellipse([sp["x"]*640-12, sp["y"]*360-12, sp["x"]*640+12, sp["y"]*360+12], outline=(255, 230, 0), width=4)
        d.rectangle([0, 0, 640, 26], fill=(0, 0, 0)); d.text((6, 6), f"{k} {yid}_{fr} logos={logos} faces={len(fs)}", fill=(255, 255, 255))
        tiles.append(im); print(pf, k, yid, fr, "logos", logos, "faces", fs)
    if tiles:
        cols = 2; sheet = Image.new("RGB", (640*cols, 360*-(-len(tiles)//cols)))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols)*640, (i//cols)*360))
        sheet.save(out / (pathlib.Path(pf).stem + ".jpg"), quality=82)
