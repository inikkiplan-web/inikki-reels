# Voice choice: Sarvam replaces Microsoft as the everyday narrator (Harish, 9 Dec)

Harish: "the free studio voice still sounds like a machine; I like Sarvam's Varun (at 1.25x) and Aditya; it is a lot
cheaper than ElevenLabs; switch completely; use ElevenLabs' free credits first, then Sarvam."

What we found
- Microsoft (ta-IN-ValluvarNeural) is a read-aloud voice: its melody comes from punctuation patterns, not meaning, and
  our phrase-by-phrase requests cut the links between words. Tuning cannot close the gap to ElevenLabs. Studio voice v2
  (8efc160, "C") stays unmerged and off.
- Sarvam Bulbul v3 (api.sarvam.ai, header api-subscription-key) understands the line like ElevenLabs. 23 male voices
  tried on the Vada Chennai line; Harish liked varun (pace 1.25) and aditya (pace 1.0). Settings: target_language_code
  ta-IN, speech_sample_rate 48000, pace 0.5-2.0, temperature 0.01-1.0 (default 0.6: takes vary, so keep every take).
- Cost: Rs 30 per 10,000 characters (beta price). Our reels: ~311 characters, ~5 a day, ~50,000 a month = ~Rs 150 a
  month if Sarvam speaks every reel. New accounts get a one-time Rs 1,000 credit. bulbul:v4 flash (Rs 20 / 10,000) not heard yet.
- No word timings found in Sarvam's docs: subtitles need them; test first, else time words from the audio.
- AI4Bharat indic-parler-tts (free, open) is gated on Hugging Face: not heard yet; the free-forever candidate.

Decided
- Order for every reel: ElevenLabs while this month's free credits last (economy model), then Sarvam, then Microsoft.
  One voice per reel. Keep every take by its words (voice-cache), as ElevenLabs does.
- No copying of the ElevenLabs voice (Ashwin is a real voice artist's voice). A "library" of ElevenLabs words stitched
  together sounded stitched before (19 Nov), so it is not built.
- Built switched off, a dry day, then on when Harish says. The key goes in GitHub Secrets as SARVAM_API_KEY.
