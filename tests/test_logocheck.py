"""The watermark guard (Boss, 12 Dec: no watermarked covers; engine/logocheck.py). No network: frames are drawn here."""
import copy
import json
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine import framecheck as FC
from engine import logocheck as LC

ok = True


def t(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok &= bool(cond)


def scene(seed):
    """A made-up film frame: soft shapes, different each time."""
    r = random.Random(seed)
    im = Image.new("RGB", (1280, 720), tuple(r.randint(0, 255) for _ in range(3)))
    d = ImageDraw.Draw(im)
    for _ in range(60):
        x, y = r.randint(-100, 1280), r.randint(-100, 720)
        d.ellipse([x, y, x + r.randint(40, 400), y + r.randint(40, 300)], fill=tuple(r.randint(0, 255) for _ in range(3)))
    return im.filter(ImageFilter.GaussianBlur(2))


def stamp(im, where=(1080, 30), alpha=255):
    """A channel's name printed on the frame, as a YouTube upload carries it."""
    o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(o).text(where, "SUN TV", font=ImageFont.load_default(size=40), fill=(255, 255, 255, alpha),
                           stroke_width=2, stroke_fill=(0, 0, 0, alpha))
    return Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")


def bars(im):
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 90], fill=0)
    d.rectangle([0, 630, 1280, 720], fill=0)
    return im


F = [scene(s) for s in (1, 2, 3)]
t("a clean video has no logo", LC.find(F) == [])
top_right = LC.find([stamp(f) for f in F])
t("a channel name in the corner is found", len(top_right) == 1 and top_right[0][0] > 0.75 and top_right[0][1] < 0.05)
see = LC.find([stamp(f, alpha=110) for f in F])
t("a see-through logo is found too", len(see) == 1 and see[0][0] == top_right[0][0])
t("black bars above and below are not a logo", LC.find([bars(f) for f in F]) == [])
t("the same picture three times cannot tell", LC.find([F[0]] * 3) is None)
t("two frames are not enough", LC.find(F[:2]) is None)

TR, BL, MID = [0.8125, 0.0, 0.1875, 0.1667], [0.0, 0.72, 0.19, 0.17], [0.3, 0.25, 0.4, 0.5]
t("a corner logo is trimmed off the side", LC.cut(None, [TR]) == [0, 0, 0.8125, 1])
t("a logo already outside the crop changes nothing", LC.cut([0.0, 0.2, 0.8, 0.8], [TR]) == [0.0, 0.2, 0.8, 0.8])
t("a logo in the middle cannot be trimmed", LC.cut(None, [MID]) is None)
t("a face in the way: the top is trimmed instead", LC.cut(None, [TR], face=[0.7, 0.3, 0.2, 0.4]) == [0, 0.1667, 1, 0.8333])
t("two corners: both trimmed", LC.cut(None, [TR, BL]) == [0.19, 0, 0.6225, 1])

plan = json.load(open("plans/2026-12-13/2026-12-13-breakdown-john-doe-voice-held-back.json", encoding="utf-8"))
plan["id"] = "2026-12-14" + plan["id"][10:]
real = LC.logos, LC._faces
LC._faces = lambda a: None
try:
    marks = {"PiwwvwiPCBc": [TR], "AvM8PZUgxRI": [MID]}          # j1 and j3: a corner bug; j2 and j5: a logo mid-frame
    LC.logos = lambda a: marks.get(LC.video_of(a)[0], [])
    p = copy.deepcopy(plan)
    notes, held = LC.guard(p)
    t("the title picture is trimmed, not dropped", p["assets"]["j1"]["crop"] == [0.0, 0.0, 0.8125, 0.9] and p["screens"][0]["image"] == "j1")
    t("its framing stays on the same spot", p["screens"][0]["fy"] == 0.4)
    t("a picture that cannot be trimmed gives way to a clean one", p["screens"][1]["backdrop"] in ("j1", "j3", "j4")
      and p["screens"][5]["bg"] in ("j1", "j3", "j4"))
    t("the reel says what was done", any("trimmed" in n for n in notes) and any("took its place" in n for n in notes) and not held)

    marks = {k: [MID] for k in ("PiwwvwiPCBc", "AvM8PZUgxRI", "xRhHTW7ceSM")}
    p = copy.deepcopy(plan)
    notes, held = LC.guard(p)
    # 19 Dec (Boss: "it should not be produced in the first place"): nothing clean left is never a held reel; the
    # marked pictures are left out before anything is drawn
    t("no clean picture left: the reel is not held", not held)
    shown = {k for *_, k in LC.FC.uses(p)}
    t("...and no marked picture is shown anywhere", not shown & {"j1", "j2", "j3", "j4"} - {k for k in shown if LC.video_of(p["assets"][k])[0] not in marks})
    t("a labelled detail becomes a word screen with its line and voice", p["screens"][2]["kind"] == "keyword"
      and p["screens"][2]["word"] and p["screens"][2].get("voice") == plan["screens"][2].get("voice"))
    t("the title keeps its words, without the picture", p["screens"][0]["kind"] == "title" and "image" not in p["screens"][0])
    t("the notes say so in plain words", any("no-picture rule" in n for n in notes))
    q = copy.deepcopy(plan)
    LC.guard(q)
    t("same plan, same reel", q == p)

    p = copy.deepcopy(plan)
    p["id"] = "2026-12-13" + p["id"][10:]
    t("a reel before the guard's first day is left as planned", LC.guard(p) == ([], []) and p == dict(plan, id=p["id"]))
    p = copy.deepcopy(plan)
    p["id"], p["series"] = "2026-12-14" + p["id"][10:], "movie-updates"
    t("other series keep their own rules", LC.guard(p) == ([], []))
    LC.logos = lambda a: None
    t("frames that cannot be judged: used as planned (fail soft)", LC.guard(copy.deepcopy(plan)) == ([], []))

    # --- the last look before posting: the cover, bank reels made before the guard included
    from engine import framecheck as FC
    real_plan = FC.plan_of
    FC.plan_of = lambda rid: copy.deepcopy(dict(plan, id=rid))
    try:
        LC.logos = lambda a: marks.get(LC.video_of(a)[0], [])
        marks = {"PiwwvwiPCBc": [TR]}
        old = {"reel_id": "2026-12-09-breakdown-john-doe-voice-held-back"}
        new = {"reel_id": "2026-12-14-breakdown-john-doe-voice-held-back"}
        t("a bank reel made before the guard, logo on its cover: not posted", LC.cover_logo(old, "2026-12-14") is True)
        t("a reel made after it was trimmed at Make: posts", LC.cover_logo(new, "2026-12-14") is False)
        t("before the guard's first day nothing is judged at Post", LC.cover_logo(old, "2026-12-13") is False)
        marks = {}
        t("a clean cover posts", LC.cover_logo(old, "2026-12-14") is False)
        LC.logos = lambda a: None
        t("a cover that cannot be judged is left to the alert (fail soft)", LC.cover_logo(old, "2026-12-14") is None)
    finally:
        FC.plan_of = real_plan
finally:
    LC.logos, LC._faces = real

# --- the empty-frame guard (Boss, 15 Dec): a studio, music or title card, or a black frame, is not the film
card = Image.new("RGB", (1280, 720), (8, 12, 30))
ImageDraw.Draw(card).rectangle([520, 300, 760, 420], fill=(230, 30, 40))
ImageDraw.Draw(card).text((540, 340), "MUSIC", font=ImageFont.load_default(size=60), fill=(255, 255, 255))
t("a music label's end card is a card", LC.blank(card) is True)
t("a black frame between shots is a card", LC.blank(Image.new("RGB", (1280, 720), (3, 3, 3))) is True)
t("a film frame is not", LC.blank(F[0]) is False and LC.blank(bars(F[1])) is False)

real = LC.faced, LC.card, LC.closeup, FC.plan_of
try:
    LC.closeup = lambda a: "_".join(LC.video_of(a)) == "JY3z7xKORiU_maxres1"     # th6, the dancer's close-up
    kab = json.load(open("plans/2026-12-15/2026-12-15-breakdown-kabali-the-book-in-his-hand.json", encoding="utf-8"))
    the = json.load(open("plans/2026-12-15/2026-12-15-breakdown-theeran-one-fingerprint.json", encoding="utf-8"))
    LC.faced = lambda a: {"yrI0cqiNkyQ_maxres1": False, "t3a4gmUfi1c_maxres3": False, "t3a4gmUfi1c_maxres2": False,
                          "uLuGOOFORAs_maxres1": False}.get("_".join(LC.video_of(a)), True)
    LC.card = lambda a: "_".join(LC.video_of(a)) in ("t3a4gmUfi1c_maxres3", "uLuGOOFORAs_maxres1")
    p = copy.deepcopy(kab)
    p["id"] = "2026-12-16" + p["id"][10:]
    notes, held = LC.empties(p)
    t("a lens picked blind on a frame with no face moves to a picture with a face (Kabali, 15 Dec)",
      p["screens"][1]["image"] in ("k1", "k3", "k4") and "lens" in notes[0] and not held)
    p = copy.deepcopy(the)
    p["id"] = "2026-12-16" + p["id"][10:]
    notes, held = LC.empties(p)
    used = [k for *_, k in FC.uses(p)]
    t("the music label card in a then/now gives way to a film frame (Theeran, 15 Dec)",
      "th5" not in used and "th1" not in used and not held and any("card" in n for n in notes))
    t("the cover takes a film frame with a face that is not a close-up", p["screens"][0]["image"] in ("th3", "th4"))
    p = copy.deepcopy(the)
    t("reels before the guard's first day are left as made at Make", LC.empties(p) == ([], []))
    FC.plan_of = lambda rid: copy.deepcopy(the)
    t("an older reel showing a card is held at posting", LC.empty_held({"reel_id": the["id"]}, "2026-12-16") is True)
    t("not before the guard's first day", LC.empty_held({"reel_id": the["id"]}, "2026-12-15") is False)
    t("a reel made after it was fixed at Make posts", LC.empty_held({"reel_id": "2026-12-16" + the["id"][10:]}, "2026-12-16") is False)
finally:
    LC.faced, LC.card, LC.closeup, FC.plan_of = real

# --- stamped channels (Boss, 16 Dec): Ayngaran's name moves about the frame and Eros's is faint, so three frames
# cannot show them; no picture of theirs is used from `stamp_since`, and Post judges every picture an older reel shows
t("a stamped channel is known by its name", LC.stamped_name("Ayngaran Music") and LC.stamped_name("Eros Universe Tamil")
  and LC.stamped_name("SUN MUSIC") and not LC.stamped_name("Sun TV") and not LC.stamped_name("Superheroes Tamil"))
real = LC.channel, LC._faces, dict(LC._seen), FC.plan_of
try:
    LC._faces = lambda a: None
    LC._seen.update({(y, "maxres"): [] for y in ("PiwwvwiPCBc", "AvM8PZUgxRI", "xRhHTW7ceSM")})   # nothing shows in the pixels
    chans = {"AvM8PZUgxRI": "Ayngaran Music"}                                                    # j2 and j5
    LC.channel = lambda yid: chans.get(yid, "Think Music India")
    p = copy.deepcopy(plan)
    p["id"] = "2026-12-17" + p["id"][10:]
    notes, held = LC.guard(p)
    used = [k for *_, k in FC.uses(p)]
    t("a picture from a stamped channel gives way to a clean one", "j2" not in used and "j5" not in used and not held)
    chans = {y: "Ayngaran Music" for y in ("PiwwvwiPCBc", "AvM8PZUgxRI", "xRhHTW7ceSM")}
    q = copy.deepcopy(p)
    t("no clean picture left: not held, every stamped picture is left out (19 Dec)", LC.guard(q)[1] == []
      and not [k for *_, k in FC.uses(q)])
    chans = {"AvM8PZUgxRI": "Ayngaran Music"}
    FC.plan_of = lambda rid: copy.deepcopy(dict(plan, id=rid))
    t("an older reel showing a stamped picture anywhere is not posted (Vettaiyaadu Vilaiyaadu, 16 Dec)",
      LC.cover_logo({"reel_id": "2026-12-16" + plan["id"][10:]}, "2026-12-17") is True)
    t("a reel made after the rule went live had it swapped at Make: posts",
      LC.cover_logo({"reel_id": "2026-12-17" + plan["id"][10:], "made_at": "2026-12-17T09:10:00+05:30"}, "2026-12-17") is False)
    t("a reel for that day made before the rule went live is judged as drawn: not posted (17 Dec, made 06:24)",
      LC.cover_logo({"reel_id": "2026-12-17" + plan["id"][10:], "made_at": "2026-12-17T06:24:11+05:30"}, "2026-12-17") is True)
    LC.channel = lambda yid: ""
    t("a channel that cannot be told is judged by its pixels", LC.cover_logo({"reel_id": "2026-12-16" + plan["id"][10:]},
                                                                           "2026-12-17") is False)
finally:
    LC.channel, LC._faces, FC.plan_of = real[0], real[1], real[3]
    LC._seen.clear()
    LC._seen.update(real[2])

# --- at plan time (Boss, 18 Dec: four reels held at Make for AP International and Ayngaran pictures, slots left empty)
real, real_fc, jt = (LC.channel, LC._faces, dict(LC._seen)), (LC.faced, LC.card, LC.closeup), FC.judge_title
try:
    LC._faces, LC.faced, FC.judge_title = (lambda a: None), (lambda a: None), (lambda plan, rid=None: False)   # no network
    p = copy.deepcopy(plan)
    p["id"] = "2026-12-18" + p["id"][10:]
    ids = {LC.video_of(a)[0] for a in p["assets"].values()} - {None}
    LC._seen.update({(y, "maxres"): [] for y in ids})
    LC.channel = lambda yid: "Think Music India"
    t("clean pictures pass the plan check", LC.at_plan(p) == ([], []))
    LC.channel = lambda yid: "AP International"
    E, _ = LC.at_plan(p)
    t("a stamped channel's picture is refused while the planner can still pick another", E and "AP International" in E[0])
    LC.channel = lambda yid: ""
    LC._seen.update({(y, "maxres"): [[0.9, 0.02, 0.08, 0.1]] for y in ids})
    t("a logo a trim leaves out is fine", LC.at_plan(p)[0] == [])
    LC._seen.update({(y, "maxres"): None for y in ids})
    E, W = LC.at_plan(p)
    t("pictures that cannot be judged here are noted, not refused (Make judges them)", not E and W)
    LC._seen.update({(y, "maxres"): [] for y in ids})
    first = next(iter(p["assets"]))
    LC.faced, LC.card, LC.closeup = (lambda a: a != p["assets"][first]), (lambda a: True), (lambda a: False)
    t("a card or empty frame Make would swap is refused at planning", any("card" in e for e in LC.at_plan(p)[0]))
    LC.faced, FC.judge_title = (lambda a: None), (lambda plan, rid=None: True)
    t("a close-up cover is refused at planning", any("cover" in e for e in LC.at_plan(p)[0]))
finally:
    FC.judge_title = jt
    LC.channel, LC._faces = real[0], real[1]
    LC.faced, LC.card, LC.closeup = real_fc
    LC._seen.clear()
    LC._seen.update(real[2])

if not ok:
    raise SystemExit(1)
