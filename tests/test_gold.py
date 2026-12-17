"""The Gold score (Boss, 13 Dec; AGENT.md 5.18): breakdowns from 14 Dec are made only at 80 or more, and never post under
70. No keys, no network."""
import copy
import json

from engine import gold
from engine.settings import ROOT

EVERGREEN = "plans/reference/evergreen-ponniyin-selvan-family.json"


def _plan(rel=EVERGREEN, day="2026-12-14"):
    p = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    p.pop("reference", None)                    # checked like a real plan of that day
    p["id"] = day + str(p["id"])[10:]
    return p


def test_settings():
    C = gold.cfg()
    assert C["gate"] == 80 and C["floor"] == 70 and C["since"] == "2026-12-14"
    assert sum(C["parts"].values()) == 100


def test_the_evergreen_sample_is_gold():
    r = gold.score(_plan())
    assert r["total"] >= 80 and r["verdict"] == "gold", r
    assert gold.gate(_plan())[0] == []


def test_a_weak_plan_is_refused_with_its_weakest_part_first():
    p = _plan()
    p["screens"] = [s for s in p["screens"] if s["kind"] not in ("family_tree", "year_scrub", "stat_grid")]
    p["v3"].pop("value", None)
    p["gold"].pop("tell", None)
    p["lead"].pop("point", None)
    E, _ = gold.gate(p)
    assert E and "is under 80" in E[0] and "Rewrite the" in E[0], E


def test_before_the_start_day_nothing_is_asked():
    p = _plan(day="2026-12-13")
    p["screens"] = p["screens"][:1]
    assert gold.gate(p) == ([], [])


def test_other_series_and_references_are_left_alone():
    p = _plan()
    p["screens"] = p["screens"][:1]
    q = dict(p, series="update")
    assert gold.gate(q) == ([], []) and gold.floor_ok(q) == (True, None)
    r = dict(p, reference=True)
    assert gold.gate(r) == ([], []) and gold.floor_ok(r) == (True, None)


def test_the_post_time_floor():
    p = _plan()
    assert gold.floor_ok(p)[0]
    thin = copy.deepcopy(p)
    thin["screens"] = [s for s in thin["screens"] if s["kind"] not in ("family_tree", "year_scrub", "stat_grid")]
    thin["lead"]["sources"] = []
    thin["v3"].pop("value", None)
    thin["gold"].pop("tell", None)
    thin["lead"].pop("point", None)
    ok, mark = gold.floor_ok(thin)
    assert not ok and mark < 70


def test_a_dated_reason_counts_only_near_its_date():
    p = _plan()
    p["gold"]["now"] = {"type": "anniversary", "on": "2026-12-15"}
    near = gold.score(p)["parts"]["stop"]
    p["gold"]["now"] = {"type": "round_year", "on": "2026-09-30"}      # a round year counts on its own date only
    far = gold.score(p)["parts"]["stop"]
    assert near == far + gold.cfg()["stop"]["now"]


def test_the_family_tree_is_a_hero_and_a_keepable_screen():
    C = gold.cfg()
    assert "family_tree" in C["keep"]["keepable_kinds"] and "family_tree" in gold.HERO
    lib = json.loads((ROOT / "templates/stage/library.json").read_text(encoding="utf-8"))
    assert "family_tree" in lib["graphics"]
    assert "family_tree(env, s, i, T)" in (ROOT / "templates/stage/library.js").read_text(encoding="utf-8")


def test_post_holds_a_bank_reel_under_the_floor():
    from engine import post
    weak = next(f for f in sorted((ROOT / "plans" / "bank").glob("*.json"))
                if json.loads(f.read_text(encoding="utf-8")).get("series") == "film-breakdown"
                and not gold.floor_ok({**json.loads(f.read_text(encoding="utf-8")), "id": "2026-12-14x"})[0])
    assert "under the floor" in post.below_floor({"reel_id": weak.stem}, "2026-12-14")
    assert post.below_floor({"reel_id": "no-such-reel"}, "2026-12-14") == ""


def test_evergreen_formats_are_wide_and_drawable():
    from engine import evergreen as EV
    C = EV.cfg()
    F = EV.formats(C)
    assert len(F) >= 30
    lib = json.loads((ROOT / "templates/stage/library.json").read_text(encoding="utf-8"))["graphics"]
    for name, spec in F.items():
        assert spec["graphic"] in lib, name
        assert spec.get("hook") and spec.get("payoff") and spec.get("fits"), name


def test_evergreen_picks_for_the_day_and_never_repeats():
    import datetime as dt
    from engine import evergreen as EV
    C = EV.cfg()
    day = dt.date(2026, 12, 14)
    tops = [{"type": "birthday", "topic": "A star's birthday", "on": "2026-12-14", "rank": 70},
            {"type": "ott_drop", "topic": "Film A", "film": "Film A", "on": "2026-12-12", "rank": 60}]
    ps = EV.pitches(day, C, hist=[], tops=tops)
    assert len({p["format"] for p in ps}) == len(ps) >= 6          # one pitch per format
    assert ps[0]["now"] and ps[0]["trigger"] in ("birthday", "ott_drop")
    assert max(sum(1 for p in ps if p["subject"] == x) for x in {p["subject"] for p in ps}) <= 2
    # a format used this week and a film and format pair ever used are dropped
    hist = [(day - dt.timedelta(days=3), "", "one_actor_many_faces"), (day - dt.timedelta(days=200), "film a", "if_you_liked")]
    ps2 = EV.pitches(day, C, hist=hist, tops=tops)
    assert "one_actor_many_faces" not in {p["format"] for p in ps2}
    assert not any(p["film"] == "Film A" and p["format"] == "if_you_liked" for p in ps2)
    # a film used in the last 21 days is dropped
    ps3 = EV.pitches(day, C, hist=[(day - dt.timedelta(days=5), "film a", "")], tops=tops)
    assert not any(p["film"] == "Film A" for p in ps3)


def test_evergreen_calendar():
    import datetime as dt
    from engine import evergreen as EV
    assert {"christmas", "year_end", "holiday"} <= set(EV.calendar_tags(dt.date(2026, 12, 25)))
    assert "holiday" in EV.calendar_tags(dt.date(2027, 1, 1)) and "new_year" in EV.calendar_tags(dt.date(2027, 1, 1))
    assert "pongal" in EV.calendar_tags(dt.date(2027, 1, 14))


def test_the_musts_from_15_dec():
    """Boss, 14 Dec: a hook that fits the film, a first picture that shows it, no English letters in the voice, the
    story connected to the viewer's own day, a full-line takeaway."""
    ok = _plan(day="2026-12-15")
    assert gold.musts(ok) == [] and gold.gate(ok)[0] == [] and gold.floor_ok(ok)[0]
    assert gold.musts(_plan(day="2026-12-14")) == []         # 14 Dec plans are judged by the old rules
    p = copy.deepcopy(ok)                                     # a loved film: the hook names it
    p["screens"][0]["voice"], p["screens"][0]["voice_tg"] = "சோழ குடும்பம்.", "Chola kudumbam."
    assert any("name it or its star" in e for e in gold.musts(p)), gold.musts(p)
    p = copy.deepcopy(ok)                                     # a less-known film: open on what the viewer knows
    p["gold"]["film"] = p["lead"]["film"] = "Navoria"
    p["screens"][0]["voice"], p["screens"][0]["voice_tg"] = "நவோரியா டீசர்ல மூணு எழுத்து.", "Navoria teaser-la moonu ezhuthu."
    assert any("not on the loved list" in e for e in gold.musts(p)), gold.musts(p)
    p["screens"][0]["voice_tg"] = "Game-la neenga player-a, illa NPC-a?"
    assert not any("loved list" in e for e in gold.musts(p))
    p["screens"][0]["voice_tg"] = "Imsai Arasan director-oda pudhu padam."
    assert not any("loved list" in e for e in gold.musts(p))
    p = copy.deepcopy(ok)                                     # the first picture shows what the hook says
    key = p["screens"][0]["image"] if isinstance(p["screens"][0].get("image"), str) else "x"
    p.setdefault("assets", {}).setdefault(key, {})["shows"] = "a woman on a verandah (side character)"
    p["screens"][0]["image"] = key
    assert any("first picture" in e for e in gold.musts(p)), gold.musts(p)
    p = copy.deepcopy(ok)
    p["screens"][1]["voice"] += " script flop."
    E = gold.musts(p)
    assert any("English letters" in e for e in E) and not gold.floor_ok(p)[0] and gold.gate(p)[0], E
    p = copy.deepcopy(ok)
    p["screens"][-1]["voice"] = "விட்டுக்கொடுக்கறது தோல்வி இல்ல."
    assert any("takeaway" in e for e in gold.musts(p)), gold.musts(p)
    p = copy.deepcopy(ok)                                     # facts alone, never turned to the viewer's own day
    for s in p["screens"][1:-1]:
        s["voice"] = s["voice_tg"] = "அருள்மொழி விட்டுக்கொடுத்தார்."
    assert any("Connect the story" in e for e in gold.musts(p)), gold.musts(p)


def test_the_story_rules_from_16_dec():
    """Boss, 15 Dec: the day's reels lost viewers early and mid-way. From 16 Dec the hook asks and only the payoff answers,
    nothing but one short screen follows the payoff, and a line to the viewer is only in the hook, payoff or end card."""
    ok = _plan(day="2026-12-16")
    assert gold.musts(ok) == [] and gold.gate(ok)[0] == []
    old = _plan(day="2026-12-15")                            # 15 Dec plans keep the 15 Dec rules
    old["v3"].pop("answer")
    assert gold.musts(old) == []
    p = copy.deepcopy(ok)
    p["v3"].pop("answer")
    assert any("v3.answer" in e for e in gold.musts(p)), gold.musts(p)
    p = copy.deepcopy(ok)                                     # the hook gives the answer away
    p["screens"][0]["voice_tg"] += " Arulmozhi vittukoduthaar."
    assert any("already says the answer" in e for e in gold.musts(p)), gold.musts(p)
    p = copy.deepcopy(ok)                                     # two screens after the payoff
    p["v3"]["payoff"]["screen"] = 2
    assert any("screens follow it" in e for e in gold.musts(p)), gold.musts(p)
    p["v3"]["payoff"]["screen"] = 3                           # one short screen after it is fine
    assert not any("screens follow it" in e for e in gold.musts(p)), gold.musts(p)
    p = copy.deepcopy(ok)                                     # the film stops mid-story for a line to the viewer
    p["screens"][1]["voice_tg"] += " Neenga yosichu paarunga."
    assert any("Screen 2 turns to the viewer" in e for e in gold.musts(p)), gold.musts(p)


def test_a_newer_film_counts_as_known_at_great_quality():
    """Boss, 16 Dec: hit reels first; once in a while a newer film (up to 3 months) or a trending one, only at great
    quality. It is named in the hook like a loved film, scores as known, is made only at stop.current.gate, and the scout
    offers at most one a day, under the loved picks."""
    p = _plan(day="2026-12-16")
    p["gold"]["film"] = p["lead"]["film"] = "Train"
    p["gold"]["now"] = {"type": "new_release", "on": "2026-11-20"}
    p["screens"][0]["voice_tg"] = "Train padathula, oru nija train-e illa."
    assert gold.current(p) and gold.loved(p)
    assert not any("loved list" in e or "name it or its star" in e for e in gold.musts(p)), gold.musts(p)
    C = copy.deepcopy(gold.cfg())
    total = gold.score(p, C)["total"]
    C["stop"]["current"]["gate"] = total + 1
    assert any("great quality" in e for e in gold.gate(p, C)[0]), gold.gate(p, C)
    C["stop"]["current"]["gate"] = min(total, 100)
    assert not any("great quality" in e for e in gold.gate(p, C)[0])
    assert gold.gate(_plan(day="2026-12-16"), C)[0] == []    # a loved film keeps the usual gate
    p["gold"]["now"]["on"] = "2026-08-01"                    # over 3 months old: not newer any more
    assert not gold.current(p) and any("loved list" in e for e in gold.musts(p))
    p["gold"]["now"] = {"type": "birthday", "on": "2026-12-16"}
    assert not gold.current(p)
    from engine import scout
    res = scout.scout("2026-12-16", offline=True, save=False)
    kept = [t for t in res["topics"] if t.get("current")]
    loved_top = max(t["rank"] for t in res["topics"] if t["type"] == "loved_pick")
    assert len(kept) <= scout.CURRENT_MAX and all(t["rank"] < loved_top for t in kept), kept


def test_a_hit_needs_a_plain_claim_a_stake_and_a_fresh_reader():
    """Boss, 17 Dec (Vishwaroopam: "definitely not a 90 above reel"): from 18 Dec line 1 opens on a plain claim, says what
    fans love that the surprise flips (gold.stake), and a fresh reader's viewer_test calls it a hit."""
    p = json.loads((ROOT / "plans/2026-12-17/2026-12-17-breakdown-vishwaroopam-first-plan.json").read_text(encoding="utf-8"))
    assert gold.musts(p) == [] or not any("viewer test" in e for e in gold.musts(p))     # 17 Dec: not asked yet
    p["id"] = "2026-12-18" + p["id"][10:]
    E = gold.musts(p)
    assert any("opens on a question" in e for e in E) and any("gold.stake" in e for e in E), E
    assert any("Run the viewer test" in e for e in E), E
    first = next(s for s in p["screens"] if s.get("voice"))
    first["voice_tg"] = "Kamal, Vishwaroopam-a theatre-ukku munnaadiye veettu TV-la release panna paathaaru."
    first["voice"] = "கமல், விஸ்வரூபத்த தியேட்டருக்கு முன்னாடியே வீட்டு டிவில ரிலீஸ் பண்ண பாத்தாரு."
    p["gold"]["stake"] = {"kind": "star", "name": "Kamal Haasan"}
    p["viewer_test"] = {"by": "fresh reader", "about": "Kamal's home TV release plan", "fans_know": True,
                        "changes": "nothing", "group": "150", "verdict": "miss", "fix": "a fact fans feel"}
    E = gold.hit(p, [(1, first)])
    assert len(E) == 1 and "not a hit" in E[0] and "fans may already know" in E[0], E
    p["viewer_test"].update(fans_know=False, changes="Kamal tried OTT ten years early", group="1000", verdict="hit")
    assert gold.hit(p, [(1, first)]) == []
    p["gold"]["stake"] = {"kind": "star", "name": "Rajinikanth"}            # a stake line 1 never says
    assert any("never says the stake" in e for e in gold.hit(p, [(1, first)]))
    p["gold"]["stake"] = {"kind": "deal", "name": "DTH"}                    # a business deal is no stake
    assert any("gold.stake" in e for e in gold.hit(p, [(1, first)]))
    prompt = gold.viewer_prompt(p)
    assert "people:" in prompt and first["voice_tg"] in prompt and '"verdict"' in prompt
    assert "2026-12-17-breakdown-vishwaroopam" not in prompt


def test_talks_to_viewer():
    assert gold.talks_to_viewer({"voice_tg": "Nammaala ivvalavu kaathirukka mudiyumaa?"})
    assert gold.talks_to_viewer({"voice": "நீங்க பார்த்திருப்பீங்க."})
    assert not gold.talks_to_viewer({"voice_tg": "Neeraa kaalam aandaar.", "voice": "நீளமான கதை."})


def test_scout_puts_loved_films_first():
    films, stars = gold._loved()
    assert "madrasapattinam" in films and "mannan" in films and "navoria" not in films and "Rajinikanth" in stars


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok  ", k)
