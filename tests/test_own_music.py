"""Our own scores, made once (Harish, 9 Dec; AGENT.md 5.4). Run: python -m tests.test_own_music   (no keys, no Drive)"""
import sys

from engine import compose_music, own_music
from engine.settings import ENGINE

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


lib = compose_music.briefs()
tracks = lib.get("tracks") or []
check(len(tracks) >= 30 and len({t["key"] for t in tracks}) == len(tracks), "the brief lists 30+ tracks, each key once")
plans = [compose_music.plan_for(t, lib) for t in tracks]
check(all(p[0]["sections"][0]["section_name"] == "hook" and p[1][0]["at"] == 0 for p in plans), "every track opens on its hook at 0 s")
check(all(any(s["name"] == "payoff" for s in p[1]) for p in plans), "every track has a payoff section")
check(all(3000 <= s["duration_ms"] <= 120000 for p in plans for s in p[0]["sections"]), "every section is 3 to 120 s")
check(all("vocals" in p[0]["negative_global_styles"] for p in plans), "every track is instrumental (no vocals)")
check(all(compose_music.named(str(p[0])) is None for p in plans), "no composer or film is named in any prompt")
bad = dict(tracks[0], idea="sounds like A.R. Rahman's Roja theme")
try:
    compose_music.plan_for(bad, lib)
    check(False, "a brief naming a composer is refused")
except ValueError:
    check(True, "a brief naming a composer is refused")
check(compose_music.named("dramatic strings") is None and compose_music.named("anirudh style") == "anirudh", "the name check finds names, not words")
check(compose_music.due(lib, {"tracks": [{"key": tracks[0]["key"]}]})[0]["key"] == tracks[1]["key"], "a track already made is not made again")
check(compose_music.run(dry=True, most=2)["dry"], "a dry run needs no key")
smp = compose_music.due(lib, {"tracks": [{"key": tracks[0]["key"], "family": tracks[0]["family"]}]}, samples=True)
check(len(smp) == len(lib["families"]) - 1 and len({t["family"] for t in smp}) == len(smp), "samples: one per style not yet heard")

OWN = [{"key": "own_noir_case", "best": ["suspense_ticks"], "hook_at": 0, "sections": [{"name": "hook", "at": 0}, {"name": "turn", "at": 34}], "licence": "own"}]
keep = own_music._tracks
own_music._tracks = lambda name: OWN if name == "own.json" else (
    [{"key": "lib_x", "best": ["suspense_ticks"], "licence": "free", "hook_at": 5}] if name == "library.json" else [])
ENGINE["music"]["own_library"]["enabled"] = True
check("own_noir_case" in own_music.free_keys(), "our own tracks may play (they are ours)")
check(own_music.own_series({"series": "film-breakdown"}) and not own_music.own_series({"series": "movie-updates"}), "breakdowns play our own scores")
check(not own_music.covers_on({"series": "film-breakdown", "reel_id": "2026-12-10-breakdown-x"}), "no covers on a breakdown once our library has tracks")
check(own_music.free_stand_in("film_bgm", "2026-12-10-breakdown-x")[0] == "own_noir_case", "a film track in a plan is swapped for our own score")
own_music._tracks = lambda name: []
check(not own_music.own_series({"series": "film-breakdown"}), "with no own tracks yet, breakdowns keep today's music")
own_music._tracks = keep

print("all ok" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
