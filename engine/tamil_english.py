"""English words in a Tamil voice line, written in Tamil letters (Boss, 14 Dec: "it's not pronouncing ... especially the
English words ... being cut off").

Our own voice (IndicF5, AGENT.md 4.4) reads Tamil letters only: a word in English letters is skipped, so "flop" or "NPC"
left a gap in the line. The plan check asks the Brain to write every spoken word in Tamil letters (engine/gold.py); this
is the safety net for anything that still slips through. One written word stays one word (the word timings still match):
    to_tamil("அப்போ படம் flop.")  -> "அப்போ படம் ஃப்ளாப்."
    to_tamil("N. P. C.")           -> "என். பி. சி."
Common words come from WORDS; a short word in capitals is spelled letter by letter; anything else is written by sound.
No keys, no network: pure text. Tests: tests/test_tamil_english.py."""
import re

LATIN = re.compile(r"[A-Za-z]+")
LETTER = {"a": "ஏ", "b": "பி", "c": "சி", "d": "டி", "e": "ஈ", "f": "எஃப்", "g": "ஜி", "h": "ஹெச்", "i": "ஐ", "j": "ஜே",
          "k": "கே", "l": "எல்", "m": "எம்", "n": "என்", "o": "ஓ", "p": "பி", "q": "க்யூ", "r": "ஆர்", "s": "எஸ்", "t": "டி",
          "u": "யூ", "v": "வி", "w": "டபிள்யூ", "x": "எக்ஸ்", "y": "ஒய்", "z": "இசட்"}
# How Tamil speakers say the English words our reels use most (add freely: lowercase word -> Tamil letters, one word)
WORDS = {
    "the": "த", "for": "ஃபார்", "of": "ஆஃப்", "and": "அண்ட்", "in": "இன்", "is": "இஸ்", "life": "லைஃப்",
    "game": "கேம்", "flop": "ஃப்ளாப்", "hit": "ஹிட்", "superhit": "சூப்பர்ஹிட்", "blockbuster": "பிளாக்பஸ்டர்",
    "remake": "ரீமேக்", "extra": "எக்ஸ்ட்ரா", "script": "ஸ்கிரிப்ட்", "tattoo": "டாட்டூ", "cowboy": "கவ்பாய்",
    "dubbing": "டப்பிங்", "teaser": "டீசர்", "trailer": "ட்ரெய்லர்", "poster": "போஸ்டர்", "climax": "க்ளைமாக்ஸ்",
    "scene": "சீன்", "shot": "ஷாட்", "hero": "ஹீரோ", "heroine": "ஹீரோயின்", "villain": "வில்லன்", "director": "டைரக்டர்",
    "producer": "ப்ரொட்யூசர்", "music": "மியூசிக்", "song": "சாங்", "mass": "மாஸ்", "class": "கிளாஸ்", "budget": "பட்ஜெட்",
    "box": "பாக்ஸ்", "office": "ஆபீஸ்", "record": "ரெக்கார்டு", "release": "ரிலீஸ்", "first": "ஃபர்ஸ்ட்", "look": "லுக்",
    "set": "செட்", "sets": "செட்ஸ்", "cgi": "சிஜிஐ", "ott": "ஓடிடி", "fans": "ஃபேன்ஸ்", "fan": "ஃபேன்", "story": "ஸ்டோரி",
    "screen": "ஸ்க்ரீன்", "screenplay": "ஸ்க்ரீன்ப்ளே", "cameo": "கேமியோ", "sequel": "சீக்வல்", "prequel": "ப்ரீக்வல்",
    "universe": "யுனிவர்ஸ்", "twist": "ட்விஸ்ட்", "audio": "ஆடியோ", "launch": "லாஞ்ச்", "interval": "இன்டர்வல்",
    "theatre": "தியேட்டர்", "theater": "தியேட்டர்", "super": "சூப்பர்", "star": "ஸ்டார்", "superstar": "சூப்பர்ஸ்டார்",
    "national": "நேஷனல்", "award": "அவார்டு", "real": "ரியல்", "reel": "ரீல்", "version": "வெர்ஷன்", "copy": "காப்பி",
    "player": "ப்ளேயர்", "character": "கேரக்டர்", "role": "ரோல்", "team": "டீம்", "cut": "கட்", "editing": "எடிட்டிங்",
    "camera": "கேமரா", "location": "லொகேஷன்", "shooting": "ஷூட்டிங்", "comedy": "காமெடி", "action": "ஆக்ஷன்",
    "love": "லவ்", "fight": "ஃபைட்", "dance": "டான்ஸ்", "style": "ஸ்டைல்", "punch": "பஞ்ச்", "dialogue": "டயலாக்",
}
# Writing by sound, for a word not in WORDS (rough but never silent): longest letters first
CONS = [("sh", "ஷ"), ("ch", "ச"), ("th", "த"), ("ph", "ஃப"), ("ck", "க"), ("ng", "ங"), ("k", "க"), ("c", "க"), ("q", "க"),
        ("g", "க"), ("j", "ஜ"), ("t", "ட"), ("d", "ட"), ("n", "ன"), ("p", "ப"), ("b", "ப"), ("m", "ம"), ("y", "ய"),
        ("r", "ர"), ("l", "ல"), ("v", "வ"), ("w", "வ"), ("s", "ஸ"), ("h", "ஹ"), ("f", "ஃப"), ("x", "க்ஸ"), ("z", "ஸ")]
VOW = [("aa", "ஆ", "ா"), ("ee", "ஈ", "ீ"), ("oo", "ஊ", "ூ"), ("ai", "ஐ", "ை"), ("ay", "ஏ", "ே"), ("ou", "அவ", "வ"),
       ("ow", "அவ", "வ"), ("oa", "ஓ", "ோ"), ("a", "அ", ""), ("e", "எ", "ெ"), ("i", "இ", "ி"), ("o", "ஒ", "ொ"), ("u", "அ", "")]
VIRAMA = "்"


def by_sound(word):
    w = word.lower().replace("tion", "shan").replace("sion", "shan").replace("chr", "kr")
    if len(w) > 3 and w.endswith("e") and w[-2] not in "aeiou":
        long = {"a": "ay", "i": "ai", "o": "oa", "u": "oo"}.get(w[-3], w[-3])
        w = w[:-3] + long + w[-2]                    # a silent last e makes the vowel long: "line" -> லைன், "prime" -> ப்ரைம்
    out, i, cons = [], 0, None
    while i < len(w):
        v = next((x for x in VOW if w.startswith(x[0], i)), None)
        if v:
            out.append(v[2] if cons else v[1])
            cons, i = None, i + len(v[0])
            continue
        c = next((x for x in CONS if w.startswith(x[0], i)), None)
        if cons:
            out.append(VIRAMA)
        if not c:                                    # anything else (a digit, an apostrophe) is kept as it is
            out.append(w[i])
            cons, i = None, i + 1
            continue
        out.append("ந" if not out and c[1] == "ன" else c[1])
        cons, i = c[1], i + len(c[0])
    if cons:
        out.append(VIRAMA)
    return "".join(out)


def word(latin):
    """One run of English letters in Tamil letters."""
    low = latin.lower()
    if len(latin) > 1 and low in WORDS:
        return WORDS[low]
    if (latin.isupper() and len(latin) <= 5) or len(latin) == 1:
        return "".join(LETTER.get(ch, ch) for ch in low)      # NPC, OTT, a single letter: said letter by letter
    return by_sound(latin)


def to_tamil(text):
    """The line with every run of English letters written in Tamil letters; the spaces between words stay as they are."""
    return LATIN.sub(lambda m: word(m.group(0)), str(text or ""))


def english_words(text):
    """The English-letter words in a line (for the plan check)."""
    return LATIN.findall(str(text or ""))
