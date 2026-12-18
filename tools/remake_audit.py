"""Throwaway (18 Dec): the frames the guard could not judge, as pictures, to look at."""
import pathlib, sys
from PIL import Image, ImageDraw
sys.path.insert(0, ".")
from engine import logocheck as L
IDS = {"alai": ["8phYWdkxHeY", "gisUw5WOY3U", "XoXKDv1QCI8", "ttYczyVZPTs"], "iruvar": ["Z0OIkvlrjuU"], "aruna": ["5J3m4coYXzM"],
       "kannathil": ["zo01nfmTqmk", "xBo5eercXpw", "kIrlFg_1LSs"]}
out = pathlib.Path("audit-out"); out.mkdir(exist_ok=True)
for tag, ids in IDS.items():
    for yid in ids:
        for fr in ("maxres1", "maxres2", "maxres3"):
            try:
                img = Image.open(L._frame(yid, fr)).convert("RGB")
            except Exception:
                continue
            t = img.resize((640, 360)); d = ImageDraw.Draw(t)
            for i in range(1, 10):
                d.line([(i * 64, 0), (i * 64, 360)], fill=(0, 255, 0)); d.line([(0, i * 36), (640, i * 36)], fill=(0, 255, 0))
            d.rectangle([0, 0, 640, 14], fill=(0, 0, 0)); d.text((3, 2), f"{yid}_{fr}", fill=(255, 255, 0))
            t.save(out / f"u_{tag}_{yid}_{fr}.jpg", quality=72)
