"""English words in a voice line become Tamil letters, so our own voice says them (it skips English letters; Boss,
14 Dec). Run: python -m tests.test_tamil_english   (no keys, no network)"""
import re

from engine.tamil_english import english_words, to_tamil

LATIN = re.compile(r"[A-Za-z]")


def test_todays_skipped_words_are_said():
    lines = {
        "படம் blockbuster ஆச்சு, அடுத்தது flop.": "பிளாக்பஸ்டர்",
        "இது ஒரு remake. அவர் ஒரு extra.": "ரீமேக்",
        "N. P. C. tattoo போட்ட cowboy. The Game for Life.": "என்",
        "அவன் script படி நடக்கல.": "ஸ்கிரிப்ட்",
    }
    for line, said in lines.items():
        out = to_tamil(line)
        assert not LATIN.search(out) and said in out, (line, out)


def test_tamil_lines_stay_as_they_are():
    line = "சுந்தர சோழருக்கு மூணு பிள்ளைங்க. 985ல ராஜராஜ சோழன்."
    assert to_tamil(line) == line and english_words(line) == []


def test_unknown_words_go_by_sound_and_stay_one_word():
    for w in ("Netflix", "Christmas", "Prime", "Mission"):
        out = to_tamil(w)
        assert out and not LATIN.search(out) and " " not in out, (w, out)
    assert english_words("ஒரு flop படம், NPC") == ["flop", "NPC"]


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok  ", k)
