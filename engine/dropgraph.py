"""Where people leave (Breakdowns v3, AGENT.md 5.16). Instagram's API has no second-by-second retention graph, so Harish
uploads the app's graph screenshot for a few reels a week (Control Room → Breakdowns → Retention graph; into Drive
control/graphs/, named <reel id>.png or .jpg). By code, no AI:

1. read the curve from the picture: the line is the most common strong colour (or, on a grey picture, the brightest
   line); the top of the line in each column is the curve; its first column is 100%;
2. turn it into the share still watching at each second of the reel (the reel's measured length);
3. find the drop points: the seconds that lose clearly more than the reel's usual second (the first 3 s are the hook's
   skip, counted apart);
4. match each drop to what was on screen and in the voice at that second (from the plan's timeline).

The result is text only (no media in git): data/retention/graphs/<reel id>.json. The picture stays in Drive.
The reading is approximate: a screenshot has no numbers, so a drop is "about" its second and the shares are rounded.

    python -m engine.dropgraph                    read new screenshots in Drive control/graphs/
    python -m engine.dropgraph <image> <reel id>  read one local picture (a test; writes nothing)"""
import glob
import io
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "retention" / "graphs"
FOLDER = "control/graphs"


def _rgb_to_hs(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    sat = 0 if mx == 0 else (mx - mn) / mx
    if mx == mn:
        hue = 0
    elif mx == r:
        hue = (60 * (g - b) / (mx - mn)) % 360
    elif mx == g:
        hue = 60 * (b - r) / (mx - mn) + 120
    else:
        hue = 60 * (r - g) / (mx - mn) + 240
    return hue, sat, mx


def trace(img):
    """The curve from a picture (a PIL image): a list of values from 1.0 (start) down, one per column of the graph."""
    im = img.convert("RGB")
    w, h = im.size
    if w > 900:
        im = im.resize((900, max(1, int(h * 900 / w))))
        w, h = im.size
    px = im.load()
    top, bottom = int(h * 0.12), int(h * 0.95)            # skip the status bar and the bottom buttons
    buckets = {}
    for y in range(top, bottom, 2):
        for x in range(0, w, 2):
            hue, sat, val = _rgb_to_hs(*px[x, y])
            if sat > 0.45 and val > 90:
                buckets[int(hue // 20)] = buckets.get(int(hue // 20), 0) + 1
    if buckets:
        hb = max(buckets, key=buckets.get)

        def on(p):
            hue, sat, val = _rgb_to_hs(*p)
            return sat > 0.45 and val > 90 and int(hue // 20) == hb
    else:                                                  # a grey picture: the brightest pixels are the line
        def on(p):
            return min(p) > 225
    cols = []
    for x in range(w):
        ys = [y for y in range(top, bottom) if on(px[x, y])]
        cols.append(min(ys) if ys else None)
    xs = [x for x, y in enumerate(cols) if y is not None]
    if len(xs) < 20:
        raise ValueError("no curve found in the picture")
    # The graph's run: the longest stretch of columns with the line (small gaps filled).
    runs, start, last = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - last > 8:
            runs.append((start, last))
            start = x
        last = x
    runs.append((start, last))
    a, b = max(runs, key=lambda r: r[1] - r[0])
    ys, prev = [], None
    for x in range(a, b + 1):
        y = cols[x] if cols[x] is not None else prev
        ys.append(y)
        prev = y
    y0 = ys[0]
    # 0% is the lowest the line could go: the bottom of the drawn area below the curve (the axis), else the picture's.
    floor = _axis(px, a, b, max(ys), bottom) or bottom
    span = max(1, floor - y0)
    return [max(0.0, min(1.0, (floor - y) / span)) for y in ys]


def _axis(px, a, b, below, bottom):
    """The first long even horizontal line under the curve (the graph's base), or None."""
    for y in range(below + 2, bottom):
        row = [px[x, y] for x in range(a, b + 1, 3)]
        if len(row) < 10:
            return None
        ref = row[len(row) // 2]
        same = sum(1 for p in row if sum(abs(p[i] - ref[i]) for i in range(3)) < 30)
        bg = px[a, max(0, y - 3)]
        if same > 0.9 * len(row) and sum(abs(ref[i] - bg[i]) for i in range(3)) > 40:
            return y
    return None


def per_second(curve, seconds):
    """The share still watching at each whole second, 0..seconds."""
    n = len(curve) - 1
    out = []
    for s in range(int(seconds) + 1):
        i = min(n, round(s / max(seconds, 1e-6) * n))
        out.append(round(curve[i], 3))
    return out


def drops(sec, hook_s=3, top=4):
    """The seconds that lose clearly more than the reel's usual second (after the hook)."""
    loss = [max(0.0, sec[i] - sec[i + 1]) for i in range(len(sec) - 1)]
    body = loss[hook_s:]
    if not body:
        return []
    usual = statistics.median(body) or 0.002
    cand = [(i, d) for i, d in enumerate(loss) if i > hook_s and d >= max(1.8 * usual, 0.012)]
    cand.sort(key=lambda x: -x[1])
    picked = []
    for i, d in cand:
        if all(abs(i - j) > 1 for j, _ in picked):
            picked.append((i, d))
        if len(picked) == top:
            break
    return sorted(picked)


def at_second(plan, s, length):
    """What was on screen and in the voice at second s (the plan's timeline stretched to the real length)."""
    from . import retention
    tl, est = retention.timeline(plan)
    k = (length / est) if est else 1.0
    for sc in tl:
        if sc["start"] * k <= s < (sc["start"] + sc["dur"]) * k:
            return {"screen": sc["n"], "kind": sc["kind"], "on_screen": " / ".join(sc["texts"][:2])[:80], "voice": sc["first_line"][:90]}
    return {"screen": None, "kind": "after the end", "on_screen": "", "voice": ""}


def read(img, rid, seconds, plan=None):
    curve = trace(img)
    sec = per_second(curve, seconds)
    hook_loss = round(1 - sec[min(3, len(sec) - 1)], 3)
    out = {"reel_id": rid, "seconds": seconds, "per_second": sec, "lost_by_3s": hook_loss,
           "watched_to_end": sec[-1], "drops": [], "note": "read from a screenshot: seconds and shares are approximate"}
    for i, d in drops(sec):
        row = {"second": i, "lost": round(d, 3)}
        if plan:
            row.update(at_second(plan, i + 0.5, seconds))
        out["drops"].append(row)
    return out


def _plan(rid):
    hits = glob.glob(str(ROOT / "plans" / "**" / f"{rid}.json"), recursive=True)
    return json.loads(Path(hits[0]).read_text(encoding="utf-8")) if hits else None


def _seconds(rid, plan):
    from . import retention
    m = retention.measured().get(rid)
    if m:
        return m["seconds"]
    return retention.timeline(plan)[1] if plan else 30.0


def run(drive):
    """Read every new screenshot in Drive control/graphs/. Never raises; returns how many were read."""
    from PIL import Image

    from . import guard
    try:
        files = drive.children(drive.folder(FOLDER))
        people = guard.trusted_people(drive)
    except Exception as e:   # noqa: BLE001
        print("dropgraph: folder not readable:", str(e)[:120])
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in files:
        name = str(f.get("name", ""))
        stem, ext = (name.rsplit(".", 1) + [""])[:2]
        if ext.lower() not in ("png", "jpg", "jpeg") or (OUT / f"{stem}.json").exists():
            continue
        if guard.stranger(f, people):
            print("dropgraph: skipped a picture from an account that is not Harish's:", name[:60])
            continue
        try:
            plan = _plan(stem)
            img = Image.open(io.BytesIO(drive.read_bytes(f["id"])))
            res = read(img, stem, _seconds(stem, plan), plan)
            res["file"] = name
            (OUT / f"{stem}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
            n += 1
            print(f"dropgraph: {stem}: {len(res['drops'])} drop points, {res['lost_by_3s']:.0%} gone by 3 s")
        except Exception as e:   # noqa: BLE001  one bad picture never stops the job
            print(f"dropgraph: {name[:60]} not read: {str(e)[:120]}")
    return n


def common(limit=6):
    """The most common drop points across all read graphs: by screen kind, with examples."""
    by = {}
    for p in sorted(OUT.glob("*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        for d in r.get("drops") or []:
            k = d.get("kind") or "unknown"
            by.setdefault(k, []).append({"reel": r["reel_id"], "second": d["second"], "lost": d["lost"],
                                         "on_screen": d.get("on_screen", ""), "voice": d.get("voice", "")})
    rows = [{"where": k, "times": len(v), "examples": v[:3]} for k, v in by.items()]
    return sorted(rows, key=lambda r: -r["times"])[:limit]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 2:
        from PIL import Image
        plan = _plan(argv[1])
        print(json.dumps(read(Image.open(argv[0]), argv[1], _seconds(argv[1], plan), plan), ensure_ascii=False, indent=1))
        return
    from .drive import Drive
    print(f"dropgraph: {run(Drive())} new graph(s) read")


if __name__ == "__main__":
    main()
