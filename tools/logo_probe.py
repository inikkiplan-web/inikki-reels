"""Scratch probe (not merged): run the watermark guard over the pictures recent plans and bank reels use."""
import glob, json, sys, collections
sys.path.insert(0, ".")
from PIL import Image, ImageDraw
from engine import logocheck as LC, framecheck as FC
base = LC.cfg()
LC.cfg = lambda: {**base, "logo_since": "2000-01-01"}
seen, sheet, stats = {}, [], collections.Counter()
files = sorted(glob.glob("plans/2026-12-*/*.json")) + sorted(glob.glob("plans/bank/*.json"))
for f in files:
    try:
        p = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    if p.get("series") not in ("film-breakdown", "trailer-breakdown"):
        continue
    stats["plans"] += 1
    for k, a in (p.get("assets") or {}).items():
        yid, frame = LC.video_of(a)
        if not yid or (yid, frame) in seen:
            continue
        found = LC.logos(a)
        new = LC.cut(a.get("crop"), found, LC._faces(a)) if found else a.get("crop")
        seen[(yid, frame)] = found
        stats["judged" if found is not None else "not judged"] += 1
        stats["with logo" if found else "clean"] += 1 if found is not None else 0
        visible = bool(found) and bool(LC.hits(a.get("crop"), found))
        stats["logo inside planned crop" if visible else "-"] += 1 if found else 0
        stats["trim fixes it" if (visible and new) else ("cannot trim" if visible else "-")] += 1 if visible else 0
        print(f"{f.split('/')[-1][:60]:60s} {k:6s} {yid}_{frame:13s} logos={found} crop={a.get('crop')} -> {new} | {a.get('shows','')[:70]}")
        if found and len(sheet) < 60:
            try:
                im = Image.open(LC._frame(yid, frame)).convert("RGB").resize((480, 270))
                d = ImageDraw.Draw(im)
                for b in found:
                    d.rectangle([b[0]*480, b[1]*270, (b[0]+b[2])*480, (b[1]+b[3])*270], outline=(255, 0, 0), width=3)
                if new:
                    d.rectangle([new[0]*480, new[1]*270, (new[0]+new[2])*480-1, (new[1]+new[3])*270-1], outline=(0, 255, 0), width=2)
                sheet.append(im)
            except Exception as e:
                print("sheet:", e)
    plan = json.loads(json.dumps(p)); plan["id"] = "2026-12-14" + str(p.get("id"))[10:]
    notes, probs = LC.guard(plan)
    if notes or probs:
        stats["plans changed" if not probs else "plans held"] += 1
        print("   GUARD", f.split('/')[-1], notes, probs)
print(dict(stats))
if sheet:
    W = Image.new("RGB", (480 * 4, 270 * ((len(sheet) + 3) // 4)))
    for i, im in enumerate(sheet):
        W.paste(im, ((i % 4) * 480, (i // 4) * 270))
    W.save("probe.jpg", quality=80)
