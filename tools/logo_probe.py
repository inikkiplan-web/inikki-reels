"""Scratch probe 4 (not merged): which covers the last look before posting would hold from 14 Dec."""
import glob, json, sys
sys.path.insert(0, ".")
from engine import logocheck as LC, framecheck as FC
for f in sorted(glob.glob("plans/bank/*.json")) + sorted(glob.glob("plans/2026-12-1[3-9]/*.json")):
    p = json.load(open(f, encoding="utf-8"))
    if p.get("series") not in ("film-breakdown", "trailer-breakdown"):
        continue
    rid = str(p.get("id"))
    print("COVER", "bank" if "/bank/" in f else "day ", rid[:60], LC.cover_logo({"reel_id": rid}, "2026-12-14"))
    q = json.loads(json.dumps(p)); q["id"] = "2026-12-14" + rid[10:]
    print("   MAKE", LC.guard(q))
