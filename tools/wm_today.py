"""Throwaway: what the watermark guard does with today's plans (channels and fixes). Not for main."""
import copy, glob, json, sys
sys.path.insert(0, ".")
from engine import logocheck as LC
for f in sorted(glob.glob(f"plans/{sys.argv[1]}/*.json")):
    p = json.load(open(f, encoding="utf-8"))
    vids = sorted({(a.get("fetch") or {}).get("youtube") for a in (p.get("assets") or {}).values()} - {None})
    print("==", f.split("/")[-1])
    for v in vids:
        print("  ", v, LC.channel(v), "STAMPED" if LC.stamped_name(LC.channel(v)) else "")
    q = copy.deepcopy(p)
    notes, held = LC.guard(q)
    for n in notes + held:
        print("   >", n)
