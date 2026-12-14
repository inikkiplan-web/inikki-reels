"""Every picture shows what its line says (Boss, 14 Dec: "pictures were side characters and random moments";
engine/framecheck.py line_match, run by the plan check from 15 Dec)."""
import copy
import json

from engine import framecheck as FC
from engine import ytstills

ok = True


def t(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok &= bool(cond)


base = json.load(open("plans/2026-12-14/2026-12-14-breakdown-koondukkili-two-kings-one-film.json", encoding="utf-8"))
RID = "2026-12-15" + base["id"][10:]
E = FC.line_match(base, RID)
t("14 Dec Koondukkili: the doorway couple on the MGR-Sivaji hook is refused", any("Screen 1" in e and "side character" in e for e in E))
t("14 Dec Koondukkili: 'MGR in jail' over two men under a tree is refused", any("Screen 3 names mgr" in e for e in E))
t("the rule starts on 15 Dec (14 Dec plans already made are left alone)", FC.line_match(base) == [])

good = copy.deepcopy(base)
A = good["assets"]
A["b1"] = dict(A["b1"], shows="MGR and Sivaji side by side in a courtyard (medium two-shot)", **{"for": "MGR-um Sivaji-yum"})
A["b2"] = dict(A["b2"], shows="MGR behind prison bars (medium)", **{"for": "MGR paadhi neram jail-la"})
A["b3"] = dict(A["b3"], shows="a crowd outside an old cinema hall (wide)", **{"for": "Appo padam flop"})
A["b4"] = dict(A["b4"], shows="B.S. Saroja on a verandah (medium)", **{"for": "Appa"})
for s in good["screens"]:
    if s.get("kind") == "versus":
        s["right"]["image"] = "b3"                  # one frame per line
    if s.get("kind") == "end":
        s["bg"] = "b2"
t("the same reel with each frame picked for its line passes", FC.line_match(good, RID) == [])

p = copy.deepcopy(good)
p["assets"]["b2"].pop("for")
t("a frame with no 'for' is refused", any("\"for\"" in e for e in FC.line_match(p, RID)))
p = copy.deepcopy(good)
p["assets"]["b2"]["for"] = "rendu raajaavum"
t("a frame 'for' words its screen does not say is refused", any("does not say" in e for e in FC.line_match(p, RID)))
p = copy.deepcopy(good)
p["screens"][2]["backdrop"] = None
t("a line that names MGR may draw its screen instead (no film frame)",
  not any("Screen 3" in e for e in FC.line_match(p, RID)))

t("names match Tanglish endings: Rajini-yoda says Rajinikanth", "rajinikanth" in FC._named("Rajini-yoda padam", {"rajinikanth"}))
t("a common word is not a name: vetri is not Vetrimaaran", not FC._named("vetri thaan", {"vetrimaaran"}))

t("frames from scene clips too, a few per search", "{film} movie scenes" in ytstills.CFG["queries"]
  and int(ytstills.CFG["keep_per_query"]) <= 4 and int(ytstills.CFG["max_videos"]) >= 15)
t("the designed thumbnail is never fetched (refused since 4 Dec)", "maxresdefault" not in ytstills.CFG["frames"])

if not ok:
    raise SystemExit(1)
