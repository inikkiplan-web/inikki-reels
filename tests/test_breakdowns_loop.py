"""Breakdowns v3 part 2 (AGENT.md 5.16, 9.5): the scout, the score and the retention-graph reader. No keys, no network."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image, ImageDraw  # noqa: E402

from engine import bdscore, dropgraph, scout  # noqa: E402


def test_scout_offline_finds_dated_topics_and_skips_done_films():
    res = scout.scout("2026-12-10", offline=True, save=False)
    types = {t["type"] for t in res["topics"]}
    assert "birthday" in types, "Rajinikanth's birthday (12 Dec) is 2 days away"
    from engine.history import film_key
    done = scout.taken("2026-12-10")
    assert not any(t.get("film") and film_key(t["film"]) in done for t in res["topics"]), "a film with a breakdown is left out"
    ranks = [t["rank"] for t in res["topics"]]
    assert ranks == sorted(ranks, reverse=True)


def test_scout_trending_uses_page_views_and_fails_soft():
    def fake(url):
        if "(1991_film)" not in url and "Thalapathi" not in url:
            return None
        base = [100] * 30 + [900, 1000, 1100]
        return {"items": [{"views": v} for v in base]}
    titles = {}
    out = scout.trending(dt.date(2026, 12, 10), titles, fetch=fake)
    assert any(t["film"] == "Thalapathi" for t in out), out
    assert scout.trending(dt.date(2026, 12, 10), {}, fetch=lambda u: None) == []


def _graph(path, seconds=30):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (18, 18, 18))
    d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 100, 1000, 600, 1300
    d.line([(x0, y1 + 4), (x1, y1 + 4)], fill=(80, 80, 80), width=3)
    pts = []
    for x in range(x0, x1 + 1):
        s = (x - x0) / (x1 - x0) * seconds
        v = 1 - 0.35 * min(s, 3) / 3 - 0.004 * max(0, s - 3) - (0.08 if s > 5 else 0) - (0.06 if s > 14 else 0)
        pts.append((x, y1 - (y1 - y0) * v))
    d.line(pts, fill=(160, 90, 255), width=5)
    im.save(path)


def test_dropgraph_reads_the_curve_and_finds_drops(tmp="/tmp/inikki-test-graph.png"):
    _graph(tmp)
    r = dropgraph.read(Image.open(tmp), "x", 30.0)
    assert abs(r["lost_by_3s"] - 0.35) < 0.05, r["lost_by_3s"]
    assert abs(r["watched_to_end"] - 0.40) < 0.05, r["watched_to_end"]
    secs = [d["second"] for d in r["drops"]]
    assert any(abs(s - 5) <= 1 for s in secs) and any(abs(s - 14) <= 1 for s in secs), secs


def test_dropgraph_refuses_a_picture_without_a_curve():
    im = Image.new("RGB", (400, 800), (20, 20, 20))
    try:
        dropgraph.trace(im)
    except ValueError:
        return
    raise AssertionError("an empty picture must not give a curve")


def test_score_parts_and_plain_lines():
    rows = bdscore.score_rows()
    assert rows, "measured breakdowns exist in data/metrics"
    for x in rows:
        assert 0 <= x["score"] <= 100 and set(x["parts"]) == {"hook", "retention", "payoff"}
        assert x["parts"]["hook"] == round(100 * (1 - x["skip"]))
    comp = bdscore.compare(rows)
    p = bdscore.plain(rows, comp)
    assert set(p) == {"working", "not_working", "try_next"}
    for line in p["working"] + p["not_working"]:
        assert "reels" in line, "every claim names its reels"


def test_score_build_writes_the_panel_file():
    res = bdscore.build()
    assert json.loads(bdscore.OUT.read_text(encoding="utf-8"))["weights"] == {"hook": 35, "retention": 40, "payoff": 25}
    assert res["forecast_n"] > 0 and res["forecast_error"] is not None


def test_thin_screens_are_refused_and_frames_count():
    from engine import retention as R
    plan = json.loads(Path("plans/2026-12-11/2026-12-11-breakdown-moonwalk-rahman-acts.json").read_text(encoding="utf-8"))
    assert R.visuals(plan) == []
    thin = json.loads(json.dumps(plan))
    for s in thin["screens"]:
        s.pop("backdrop", None)
    E = R.visuals(thin)
    assert any("thin" in e for e in E) and any("real film frame" in e for e in E), E


def test_length_never_refuses_by_itself():
    from engine import retention as R
    assert R.bar_for(20) == R.bar_for(30) == 0.27
    assert abs(R.bar_for(45) - 0.22) < 1e-9 and R.bar_for(90) == 0.18
    assert R.bar_for(38) < 0.27


def test_no_series_number():
    from engine import retention as R
    from engine.settings import load_yaml
    series = load_yaml("niches/tamil-cinema/series/film-breakdown/series.yaml")
    plan = json.loads(Path("plans/2026-12-10/2026-12-10-breakdown-train-never-a-train.json").read_text(encoding="utf-8"))
    assert R.v3_form(plan, series) == []
    plan["v3"]["tag"] = "BREAKDOWN #2"
    assert any("series number" in e for e in R.v3_form(plan, series))


def test_own_voice_always_first_and_missing_it_raises_an_alert():
    from engine import status, voice
    old = voice.live
    voice.live = lambda drive=None: {"provider": "clone", "backups": ["elevenlabs", "microsoft"]}
    seen = []
    keep = status.alert
    status.alert = lambda *a, **k: seen.append(a)
    try:
        assert voice.order("elevenlabs")[0] == "clone", "no plan or series picks another voice while Harish's is the main one"
        assert voice.order("microsoft")[0] == "clone"
        voice.own_voice_missed(None, "2026-12-10-x", "ElevenLabs", ["the clone did not load"])
        assert seen and "not in your voice" in seen[0][1]
    finally:
        voice.live, status.alert = old, keep


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
