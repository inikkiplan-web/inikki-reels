"""The breakdown score and the learning loop's nightly table (Breakdowns v3, AGENT.md 5.16 and 9.5). By code, no AI.

Each measured breakdown gets a score out of 100 in 3 parts:
  hook 35       stayed past 3 seconds: 100 - skip rate
  retention 40  share of the reel watched, against the page's own range (10th to 90th percentile = 0 to 100)
  payoff 25     shares + saves + follows per 1,000 reached, against the page's own range
Follows per reel are estimated: the day's follower gain split over that day's reels by reach (Instagram gives no
per-reel follows). Every label value (topic type, hook style, story shape, ending, music, length, slot ...) is compared on
share watched, skip rate, shares, saves, follows and views. Fewer than 3 reels: "too early to say".
The forecast is put next to what was measured, so its error is always on screen.

    python -m engine.bdscore      writes data/out/breakdowns.json and prints the plain lines"""
import datetime as dt
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "out" / "breakdowns.json"
WEIGHTS = {"hook": 35, "retention": 40, "payoff": 25}
MIN_N = 3
COMPARE = ["topic_type", "hook_style", "story_shape", "ending_type", "visual_idea", "music_family", "length", "slot", "design"]


def _pct(vals, q):
    v = sorted(vals)
    if not v:
        return 0.0
    i = (len(v) - 1) * q
    lo, hi = int(i), min(len(v) - 1, int(i) + 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def _scale(x, lo, hi):
    return 50.0 if hi <= lo else max(0.0, min(100.0, (x - lo) / (hi - lo) * 100))


def follows_by_reel(rows):
    """{reel id: estimated follows}: each day's follower gain, split over that day's reels by reach."""
    p = ROOT / "data" / "metrics" / "followers.jsonl"
    days = {}
    for line in (p.read_text(encoding="utf-8").splitlines() if p.exists() else []):
        try:
            r = json.loads(line)
            days[r["date"]] = int(r["followers"])
        except (ValueError, KeyError, TypeError):
            continue
    gain = {}
    for d, n in days.items():
        prev = days.get((dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat())
        if prev is not None:
            gain[d] = max(0, n - prev)
    by_day = {}
    for rid, m in rows.items():
        by_day.setdefault(str(m["r"].get("posted_at", rid))[:10], []).append(rid)
    out = {}
    for d, ids in by_day.items():
        reach = {i: max(1, int(rows[i]["r"].get("reach") or 0)) for i in ids}
        tot = sum(reach.values())
        for i in ids:
            out[i] = round(gain.get(d, 0) * reach[i] / tot, 2) if d in gain else None
    return out


def score_rows():
    from . import retention
    C = retention.cfg()
    M = {k: v for k, v in retention.measured().items() if v["series"] in (C.get("series") or [])}
    P = retention.plan_paths()
    F = follows_by_reel(M)
    rows = []
    for rid, m in M.items():
        r, raw = m["r"], m["r"].get("raw") or {}
        reach = max(1, int(r.get("reach") or raw.get("reach") or 0))
        fol = F.get(rid)
        plan, fc = None, None
        if rid in P:
            try:
                plan = json.loads(Path(P[rid]).read_text(encoding="utf-8"))
                fc = retention.forecast(plan, C)
            except Exception:   # noqa: BLE001  an unreadable plan: measured numbers only
                plan = None
        rows.append({"reel_id": rid, "posted": str(r.get("posted_at", ""))[:16], "views": r.get("views"), "reach": reach,
                     "seconds": m["seconds"], "share": round(m["share"], 3), "skip": round(m["skip"], 3),
                     "shares_k": round(1000 * (raw.get("shares") or 0) / reach, 1), "saves_k": round(1000 * (raw.get("saved") or 0) / reach, 1),
                     "follows_k": None if fol is None else round(1000 * fol / reach, 1),
                     "predicted": None if not fc else fc["share"], "v3": bool(plan and plan.get("v3")),
                     "number": ((plan or {}).get("v3") or {}).get("number"), "hook": r.get("hook"),
                     "labels": retention.labels(plan, m["seconds"]) if plan else {}, "test": ((plan or {}).get("v3") or {}).get("test")})
    for x in rows:                                     # the real posting hour, not the plan's wished slot (a bank reel fills any slot)
        if len(x["posted"]) >= 13:
            x["labels"]["slot"] = x["posted"][11:13] + ":00"
    shares = [x["share"] for x in rows]
    pay = [x["shares_k"] + x["saves_k"] + (x["follows_k"] or 0) for x in rows]
    lo_s, hi_s, lo_p, hi_p = _pct(shares, .1), _pct(shares, .9), _pct(pay, .1), _pct(pay, .9)
    for x, p in zip(rows, pay):
        part = {"hook": round(100 * (1 - x["skip"])), "retention": round(_scale(x["share"], lo_s, hi_s)), "payoff": round(_scale(p, lo_p, hi_p))}
        x["parts"] = part
        x["score"] = round(sum(part[k] * w for k, w in WEIGHTS.items()) / 100)
    rows.sort(key=lambda x: x["posted"], reverse=True)
    return rows


def compare(rows):
    """For every label value: reels, average share watched, skip, shares/saves/follows per 1,000 reached, views."""
    out = {}
    for key in COMPARE:
        vals = {}
        for x in rows:
            v = (x.get("labels") or {}).get(key)
            if v:
                vals.setdefault(str(v), []).append(x)
        for v, xs in vals.items():
            def avg(f):
                got = [f(x) for x in xs if f(x) is not None]
                return round(statistics.mean(got), 3) if got else None
            out.setdefault(key, []).append({"value": v, "n": len(xs), "share": avg(lambda x: x["share"]), "skip": avg(lambda x: x["skip"]),
                                            "shares_k": avg(lambda x: x["shares_k"]), "saves_k": avg(lambda x: x["saves_k"]),
                                            "follows_k": avg(lambda x: x["follows_k"]), "views": avg(lambda x: x["views"]),
                                            "score": avg(lambda x: x["score"]), "reels": [x["reel_id"] for x in xs][:5]})
        out.get(key, []).sort(key=lambda r: -(r["score"] or 0))
    return out


def plain(rows, comp):
    """What is working, what is not, what we try next: plain lines with the reels that prove them."""
    if not rows:
        return {"working": [], "not_working": [], "try_next": ["No breakdown measured yet."]}
    avg = statistics.mean(x["score"] for x in rows)
    good, bad, early = [], [], []
    for key, vals in comp.items():
        for v in vals:
            name = f"{key.replace('_', ' ')} '{v['value'].replace('_', ' ')}'"
            if v["n"] < MIN_N:
                early.append(name)
                continue
            line = (f"{name}: score {v['score']:.0f} against {avg:.0f} on average, {v['share'] * 100:.0f}% watched, "
                    f"{v['n']} reels (e.g. {', '.join(v['reels'][:2])})")
            if v["score"] >= avg * 1.1:
                good.append((v["score"], line))
            elif v["score"] <= avg * 0.9:
                bad.append((v["score"], line))
    nxt = []
    try:
        import yaml

        from .settings import niche_dir
        ser = yaml.safe_load((niche_dir() / "series" / "film-breakdown" / "series.yaml").read_text(encoding="utf-8")) or {}
        v3 = ser.get("v3") or {}
        allowed = {f"{k}s": v3.get(f"{k}s") for k in v3.get("labels") or [] if isinstance(v3.get(f"{k}s"), list)}
        tried = {(k, v["value"]) for k, vs in comp.items() for v in vs}
        for k, vals in allowed.items():
            key = k[:-1] if k.endswith("s") else k
            fresh = [v for v in vals or [] if (key, v) not in tried]
            if fresh:
                nxt.append(f"Untried {key.replace('_', ' ')}: '{fresh[0].replace('_', ' ')}' on 1 reel in 5 (v3.test).")
    except Exception:   # noqa: BLE001
        pass
    if early:
        nxt.append(f"Too early to say (under {MIN_N} reels): " + ", ".join(early[:6]) + ".")
    return {"working": [l for _, l in sorted(good, reverse=True)][:5], "not_working": [l for _, l in sorted(bad)][:5], "try_next": nxt[:5]}


def brief_lines(n=3):
    """The brief's section (Plan and Weekly runs): the last scores, the forecast's error, what works and what to try."""
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if not res.get("reels"):
        return []
    L = ["", f"## Breakdown scores (by code; forecast off by {(res.get('forecast_error') or 0) * 100:.1f} points on {res.get('forecast_n')} reels)"]
    for x in res["reels"][:n]:
        pr = "-" if x.get("predicted") is None else f"{x['predicted'] * 100:.0f}%"
        L.append(f"- {x['reel_id']}: {x['score']}/100 (hook {x['parts']['hook']}, retention {x['parts']['retention']}, payoff {x['parts']['payoff']}); "
                 f"{x['share'] * 100:.0f}% watched, predicted {pr}")
    for k, t in (("working", "Working"), ("not_working", "Not working"), ("try_next", "Try next")):
        for line in (res.get(k) or [])[:2]:
            L.append(f"- {t}: {line}")
    return L


def build():
    from . import dropgraph
    rows = score_rows()
    comp = compare(rows)
    pred = [x for x in rows if x["predicted"] is not None]
    err = round(statistics.mean(abs(x["predicted"] - x["share"]) for x in pred), 3) if pred else None
    res = {"made": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "weights": WEIGHTS, "reels": rows[:40], "compare": comp,
           "forecast_error": err, "forecast_n": len(pred), "where_people_leave": dropgraph.common(), **plain(rows, comp)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


def main():
    res = build()
    print(f"breakdown scores: {len(res['reels'])} reels; forecast off by {(res['forecast_error'] or 0) * 100:.1f} points on average "
          f"({res['forecast_n']} reels)")
    for x in res["reels"][:6]:
        print(f"  {x['score']:>3}  hook {x['parts']['hook']:>3} ret {x['parts']['retention']:>3} pay {x['parts']['payoff']:>3}  "
              f"{x['share'] * 100:.0f}% watched (predicted {'-' if x['predicted'] is None else f'{x['predicted'] * 100:.0f}%'})  {x['reel_id']}")
    for k in ("working", "not_working", "try_next"):
        print(k.replace("_", " ") + ":")
        for line in res[k]:
            print("  - " + line)


if __name__ == "__main__":
    main()
