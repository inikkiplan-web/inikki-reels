"""Throwaway (18 Dec): every official frame of the held films, judged by the watermark, card and face guards, as a sheet."""
import json, sys, pathlib
from PIL import Image, ImageDraw
sys.path.insert(0, ".")
from engine import ytstills, logocheck as L
FILMS = [("Arunachalam", "1997"), ("Kannathil Muthamittal", "2002"), ("Alaipayuthey", "2000"), ("Iruvar", "1997")]
out = pathlib.Path("audit-out"); out.mkdir(exist_ok=True)
plans = {p.stem: json.loads(p.read_text()) for p in pathlib.Path("plans/2026-12-18").glob("*.json")}
res = {}
for film, year in FILMS:
    vids = ytstills.find(film, year)
    seen = {}
    for p in plans.values():
        if film.lower().split()[0] in p["id"]:
            for k, a in p["assets"].items():
                f = a.get("fetch") or {}
                if f.get("youtube"):
                    seen[(f["youtube"], f["frame"])] = "plan:" + k
    cands = [(v["id"], fr, v["channel"], v["title"]) for v in vids for fr in ("maxres1", "maxres2", "maxres3")]
    cands += [(y, fr, "?", "plan") for (y, fr) in seen if not any(c[0] == y and c[1] == fr for c in cands)]
    rows = []
    for yid, fr, ch, title in cands:
        a = {"fetch": {"youtube": yid, "frame": fr}}
        try:
            img = Image.open(L._frame(yid, fr)).convert("RGB")
        except Exception:
            continue
        chn = L.channel(yid) or ch
        lg = L.logos(a)
        fc = L.faced(a)
        cd = L.card(a)
        ok = (not lg) and lg is not None and fc is not False and not cd and not L.stamped_name(chn)
        rows.append({"yid": yid, "frame": fr, "channel": chn, "title": title[:70], "logos": lg, "face": fc, "card": cd,
                     "clean": ok, "plan": seen.get((yid, fr), "")})
        if ok or seen.get((yid, fr)):
            n = len([r for r in rows if r["clean"] or r["plan"]])
            t = img.resize((480, 270)); d = ImageDraw.Draw(t)
            d.rectangle([0, 0, 480, 22], fill=(0, 0, 0))
            d.text((4, 4), f"{n} {yid}_{fr} {'CLEAN' if ok else 'BAD'} {seen.get((yid, fr), '')} {chn[:20]}", fill=(255, 255, 0))
            rows[-1]["n"] = n
            t.save(out / f"{film.split()[0].lower()}_{n:02d}.jpg", quality=70)
    res[film] = rows
    print(film, len(rows), "clean", sum(r["clean"] for r in rows))
(out / "audit.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
