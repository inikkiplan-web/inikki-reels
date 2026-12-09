"""Cloned voice, test only (AGENT.md 4.4): the voice sample's words and the test lines come from the transcript's times,
and the Engine stays off the cloned voice until Harish approves. Run: python -m tests.test_voice_clone (no keys, no Drive)"""
import sys

from engine import voice_clone as vc
from engine.settings import ENGINE

failed = 0


def check(cond, what):
    global failed
    print(("ok   " if cond else "FAIL ") + what)
    failed += 0 if cond else 1


T = """[0:00.0] one two
[0:04.4] three four
[0:09.4] five

[0:30.7] story two first
[0:35.0] story two second

[1:23.8] story three first
"""
S = vc.parse_transcript(T)
check(len(S) == 3 and S[0][1] == (4.4, "three four"), "transcript: stories and times read")
check(vc.ref_text(S, 0.0, 9.4) == "one two three four", "sample words: only the lines said inside the sample")
check(vc.sample_lines(S, 0.0, 9.4, 4) == ["story two first", "story three first"], "test lines: first line of each other story")
check(vc.sample_lines(S, 0.0, 9.4, 1) == ["story two first"], "test lines: capped")
C = vc.CFG
check(C.get("enabled") is False and C.get("ref_to") and not ENGINE["voice"]["clone"], "the Engine does not use the cloned voice until Harish approves")
check(ENGINE["voice"].get("provider") != "clone", "the main voice is unchanged")
sys.exit(1 if failed else 0)
