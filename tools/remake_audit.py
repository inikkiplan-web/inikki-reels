"""Throwaway (18 Dec): every official frame of the held films that the watermark guard could trim, as pictures."""
import json, sys, pathlib
from PIL import Image, ImageDraw
sys.path.insert(0, ".")
from engine import ytstills, logocheck as L
ytstills.CFG.update(queries=["{film} {year} official trailer", "{film} video song", "{film} full video song", "{film} movie scenes",
                             "{film} comedy scene", "{film} climax", "{film} songs jukebox", "{film} hd song", "{film} best scenes"],
                    per_query=15, max_videos=40)
FILMS = [("Arunachalam", "1997"), ("Kannathil Muthamittal", "2002"), ("Alaipayuthey", "2000"), ("Iruvar", "1997")]
out = pathlib.Path("audit-out"); out.mkdir(exist_ok=True)
res = {}
for film, year in FILMS:
    rows, tag = [], film.split()[0].lower()
    for v in ytstills.find(film, year):
        for fr in ("maxres1", "maxres2", "maxres3"):
            a = {"fetch": {"youtube": v["id"], "frame": fr}}
            try:
                img = Image.open(L._frame(v["id"], fr)).convert("RGB")
            except Exception:
                continue
            lg, fc = L.logos(a), L.faced(a)
            if lg is None:
                lg = "unjudged"
            crop = L.cut(None, lg, L._faces(a)) if isinstance(lg, list) else None
            ok = fc is not False and not L.card(a) and (lg == [] or crop is not None)
            r = {"yid": v["id"], "frame": fr, "channel": v["channel"], "title": v["title"][:80], "views": v["views"],
                 "logos": lg, "crop": crop, "face": fc, "ok": ok}
            rows.append(r)
            if ok:
                r["n"] = n = sum(1 for x in rows if x["ok"])
                t = img.resize((480, 270)); d = ImageDraw.Draw(t)
                if crop and crop != [0, 0, 1, 1]:
                    x, y, w, h = crop; d.rectangle([x * 480, y * 270, (x + w) * 480 - 1, (y + h) * 270 - 1], outline=(0, 255, 0), width=3)
                d.rectangle([0, 0, 480, 20], fill=(0, 0, 0))
                d.text((4, 4), f"{n} {v['id']}_{fr} {v['channel'][:18]} {v['title'][:30]}", fill=(255, 255, 0))
                t.save(out / f"{tag}_{n:02d}.jpg", quality=72)
    res[film] = rows
    print(film, len(rows), "usable", sum(r["ok"] for r in rows))
(out / "audit.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
