"""The originality risk (Harish, 10 Dec: the Padayappa flag; AGENT.md 5.10 #22)."""
import copy
import json
import sys

from engine import origrisk as O
from engine import plancheck as PC

ok = True


def t(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok &= bool(cond)


def load(p):
    return json.load(open(p, encoding="utf-8"))


pad = load("plans/2026-12-10/2026-12-10-breakdown-padayappa-two-intervals.json")
pad11 = {**copy.deepcopy(pad), "id": "2026-12-11-breakdown-padayappa-two-intervals"}
r = O.score(pad11)
t("the flagged Padayappa plan is red", r["level"] == "red" and r["risk"] >= 60)
t("the plan check refuses it from 11 Dec", any("Originality risk" in e for e in PC.check(pad11)[0]))
t("before 11 Dec it is not checked", not O.check(pad))
for f in ("mandela-tv-to-national-award", "mouna-ragam-manohar-added-late", "train-never-a-train", "scene-three-debuts"):
    p = load(f"plans/2026-12-10/2026-12-10-breakdown-{f}.json")
    p["id"] = "2026-12-11" + p["id"][10:]
    if f.startswith("scene"):                # a Suriya film: from 11 Dec every frame says what it shows
        t("a mainstream star's frames without 'shows' are refused", O.check(p))
        for a in p["assets"].values():
            a["shows"] = "the film set and the crew"
    t(f"{f} (not flagged) passes", not O.check(p))
t("Star Vijay TV is not the star Vijay", not O.stars_in("premiered on Star Vijay TV") and O.stars_in("Thalapathy Vijay"))
t("Vijay Sethupathi is not the star Vijay", not O.stars_in("Vijay Sethupathi in Maharaja"))
pts, why = O.topic_risk("Padayappa: two intervals", "Padayappa", "2026-12-10")
t("the scout's topic risk: star + film + hot week", pts == 45 and len(why) == 3)
t("an off-season small film has no topic risk", O.topic_risk("Mandela at 5", "Mandela", "2026-12-10")[0] == 0)
# amber: a mainstream topic with rare frames passes, with the star's frames it is refused
m = load("plans/2026-12-08/2026-12-08-breakdown-muthu-found-in-singapore.json")
m["id"] = "2026-12-11" + m["id"][10:]
for a in m["assets"].values():
    a["shows"] = "the Singapore street"
t("a mainstream topic with rare frames passes", not O.check(m))
for a in m["assets"].values():
    a["shows"] = "Rajinikanth's iconic entry"
t("the same topic with the star's iconic frames is refused", O.check(m))
p = copy.deepcopy(pad11); p["reference"] = True
t("reference plans are not checked", not O.check(p))
# posting (Harish, 10 Dec: bank and reserve reels too, aim for zero flags)
from engine import post
t("a mainstream bank reel is not posted from 11 Dec", post.stale_bank({"reel_id": "2026-12-09-breakdown-enthiran-first-cast-kamal"}, "2026-12-11"))
t("a small-film bank reel still posts", not post.stale_bank({"reel_id": "2026-11-14-breakdown-maharaja"}, "2026-12-11"))
t("a reel with no plan file is not posted from 11 Dec", post.unoriginal({"reel_id": "2026-12-11-breakdown-nowhere", "series": "film-breakdown"}, "2026-12-11"))
t("before 11 Dec the old rule stands", not post.unoriginal({"reel_id": "2026-12-11-breakdown-nowhere"}, "2026-12-10"))
t("a planned reel is checked on its posting day", post.unoriginal({"reel_id": "2026-12-10-breakdown-padayappa-two-intervals"}, "2026-12-11"))
sys.exit(0 if ok else 1)
