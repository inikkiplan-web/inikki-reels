# Brief · refresh run · 2026-12-07 (written 2026-12-07 16:18 IST)

Switch: **run** · Phase: **live** · Respect mode: **off** · Approval: autopilot
Control Room settings copied to data/control/: switch.json, overrides.yaml, feedback.jsonl, commands.jsonl

## To do
1. Breaking check: the top stories are below.
2. Fresh evening updates (Harish, 19 Nov): rewrite the movie-updates plans for 18:00 in plans/2026-12-07/ with news from today (since the morning run): new films, new numbers, new announcements, checked in 2 sources, variety rule. Keep a morning plan only if it is still the day's strongest story. Same file name per slot, so Make renders the new one.
3. Breakdown bank: 1 of 4 ready that pass the stay-green rules (AGENT.md 5.10 #13). Add 1 breakdown plan to plans/bank/ (frames from inside the video, never maxresdefault; no asks).
4. Feedback: nothing new.
5. Write the daily digest (6 lines, each one fact in 12 words at most, AGENT.md 16.4) to data/out/digest.md.

## Harish's standing rules (set in the Control Room; follow them in every plan, AGENT.md 8.4)
- every series: Every reel names a catchy, trending Tamil song from Instagram's list in the brief ("ig_audio"), so it posts with a credited song. Never film music inside the file: only our own free tracks. On updates the song is the hook: pick the catchiest one that fits. (2026-12-01)
- every series: Legible and readable at reading pace (Harish, 1 Dec): every text line, number and scoreboard is big and simple enough to read at a glance on a phone; each screen stays up for about 1.2 s plus 3.5 words a second; one idea per screen; few things moving at once; no fast flashing or busy motion behind t (2026-12-01)
- breaking-news: Make sure there are gradrail for images picked and avoid risks of random images being picked (2026-11-13)
- film-breakdown: Make music sublte and less louder than the voiceover, make voice over more natural and paced for people to understand and loud and clear but don't compromise the music either make them play well together. (2026-11-13)
- film-breakdown: A reel may make several points, but each point must be clear, focused and worth the viewer's time, stated in plain words (e.g. 'In the film, Maara is an Air Force officer. In real life, Captain G.R. Gopinath was an Army officer.'), and the viewer must know what the reel is about from the hook. (2026-11-20)
- film-breakdown: Motion graphics are made fresh for each reel like the Joker and F1 samples, and each screen shows exactly what that line says; the visual must suit the subject (a person gets a person-style visual such as a portrait card with name and role, never axonometric grids or diagrams used just because they  (2026-11-20)
- film-breakdown: When naming the real person behind a character, introduce them simply with who they are (e.g. 'Bommi is based on Bhargavi, Gopinath's wife') so the name never feels strange. (2026-11-20)
- film-breakdown: The loop is seamless: the last spoken line flows straight into the hook with no extra bridging line, and a reel never ends on a dangling word like 'yenna'. (2026-11-20)
- film-breakdown: No word may be said twice in a row in the script or the ElevenLabs voice; listen back to the finished voice track and redo any line where a word repeats. (2026-11-20)
- movie-recommendations: Make reels slightly longer, match the reading pace of a person to the reel and secondly add a motion graphics of the plot of the movie and extend length of reel accordingly so ppl get excited about the plot of each movie also without any spoilers (2026-11-13)
- movie-review: Change series to be more direct of its content which is movie review, people may skip thinking it's something else and use the actors make sure a popular element like the actors face, post is on the first fram and make it feel richer for the visual hook and interesting visual desings to it make the  (2026-11-13)

## Today (use it in hooks and titles; AGENT.md 10.5)
Monday 07 Dec 2026 · back to work, short attention · season: Chennai rains (north-east monsoon)
Coming up: Rajinikanth's birthday (Sat 12 Dec)
Words that fit each slot's hour: 08:30 morning: TODAY / THIS WEEK · 11:00 morning: TODAY / THIS WEEK · 12:30 afternoon: TONIGHT / AFTER WORK · 18:00 evening: TONIGHT · 20:00 evening: TONIGHT · 21:30 late night: LATE NIGHT / BEFORE YOU SLEEP
Title angles for today (fill {N} and {FILM}; a film in today's news makes the strongest tie-in): RAINY NIGHT: {N} FILMS | MAZHAI + MOVIE: {N} PICKS | ONE FILM TO FIX YOUR MONDAY | MONDAY NIGHT: {N} EASY WATCHES

## Series settings changed in the Control Room (these win over the series file; AGENT.md 6.5)
- artwork-quote: per_day = 0
- film-breakdown: per_day = 2; slots = ["20:00", "21:30"]
- movie-updates: per_day = 4; slots = ["08:30", "11:00", "12:30", "18:00"]
- trailer-breakdown: status = "live"

## Releases and reviews (knowledge/releases.yaml: every Tamil release in the next 8 weeks; AGENT.md 10.5)
Calendar: 21 film(s) in the next 21 days: Golmaal 12-07 (tentative), 606 12-11 (tentative), Arikomban 12-11 (tentative), Arivu 12-11 (tentative), John Doe 12-11 (tentative), Mr. Bhaarath 12-11, Nova 12-11 (tentative), Vadamanjuviratu 12-11 (tentative), Gurukulam 12-12 (tentative), Rakkayie 12-14 (tentative), Vettri Payanam 12-14 (tentative), Dhruva Natchathiram: Chapter One - Yuddha Kaandam 12-15 (tentative).
Date changes this week (recorded by code): Dayangaram: 2026-12-11 → 2027-01-14.
Releasing TODAY: Golmaal. Its 'out now' update takes the first morning slot (08:30, else the next open one). A release on its day is never breaking news.
REVIEWS DUE (they stay on even when extras are off):
- TRUSTED REVIEW (trusted-review) for Hello Kadhal (out 3 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Makkal Kaavalan (out 3 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Scene (out 3 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Train (out 3 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Vrushakarma (out 3 day(s) ago, window ends on day 4)
Trusted Review: only when at least 3 of these have reviewed the film: Baradwaj Rangan, Prashanth Rangaswamy, Sudhir Srinivasan. Slots 17:00, then 18:00; at most 2 a day (the oldest release first, the rest the next day). Too few in: wait, and say so in the digest.
Too late, skipped (do not plan them): Hello Kadhal (Quick), Scene (Quick), Train (Quick). A Quick Review posts on release day only; a Trusted Review only inside its window.

## What the channels we study teach (AGENT.md 10.3)
Breakdowns lead with one specific detail or a true story (AGENT.md 5.7). Patterns, in our words: lab/study/patterns.md. Their best recent shorts: data/study/channels.md. Never copy their wording or order; check any story in 2 trusted sources and credit the original interview.

## Films the updates covered in the last 3 days (pick other films unless there is real new news; lead.film, lead.new_event)
- asareeri · avengers-doomsday · deepavali-2007 · demonte-colony-3 · hello-kadhal · makkal-kaavalan · moonwalk · mr-bhaarath · murattu-kaalai · om · pocket-novel · rajinikanth-birthday · scene · train
Today: at least 3 different films, and one update from outside the top films (smaller film, OTT drop, another-language or Hollywood release in Tamil Nadu, industry story). Use the news watch's lower-ranked stories too.

## Playful scenes (every update and reserve: ONE of its own; skill plan-reel, templates/README.md)
- Last 3 updates: levelup, fight, match · today so far: rocket, speedo, race, tug
- Free to use: match, fight, tug, race, rocket, speedo, levelup

## Breakdown designs used lately (the next breakdown names another kit in "design" and a different build; AGENT.md 5.8)
- 2026-12-07-breakdown-demonte-colony-the-street-is-real: kit noir · scene → chain → layers → detail
- 2026-12-07-breakdown-baashha-the-dropped-scene: kit spotlight · scene → source → detail
- 2026-12-06-breakdown-thalapathi-mahabharata: kit royal · board → versus → timeline
- 2026-12-06-breakdown-soorarai-pottru-army-not-air-force: kit neon · quote → track → detail → source
- Cooling now (refused in the next breakdown): meter (used in 2026-12-04-breakdown-madras-the-wall), chain (used in 2026-12-07-breakdown-demonte-colony-the-street-is-real)
- Hero visual drawn for the film: scene (the scene builder, templates/README.md), or board, climb, track, layers, detail.
- Music played by breakdowns in the last 7 days (refused): lib_maya_nadhi_piano, lib_thiruchitrambalam_title_theme, lib_prabanjan_theme_background_score, lib_a_passage, lib_10_revenge_of_petta, lib_the_tragedy, lib_powerhouse_x_disco, lib_16_missing_girl_investigation, lib_revolt, lib_aaditya_investigates, lib_will_do_anything_for_you, lib_maan_karate_theme, lib_the_chase_anxious, lib_inikki_original_rise, lib_inikki_original_night_pulse, lib_father_son_drama, inikki_night_pulse, inikki_rise, the_story, giant_emerges, climax_theme, lone_wolf, true_love
- Fresh music for breakdowns (track · from): suspense: lib_pookie_gaja (from 13.8), lib_aadhiyaman_tries_to_threaten_kural (from 17.8), lib_arasiyal (from 30.4) | tension: lib_i_m_waiting (from 33.4), lib_shoot_out (from 71.2), lib_riots (from 28.9) | emotional: lib_kabali_s_reunion (from 31.8), lib_keerthana_s_dream (from 25.9), lib_oor_makkal (from 71.6) | confident: lib_sandhanam_theme_background_score (from 58.0), lib_rolex_theme_background_score (from 14.0), lib_bhavani_theme (from 42.8) | stinger: lib_arasiyal_balam (from 47.7), lib_gaja_entry (from 21.8), lib_hyderabad_v_mumbai_2 (from 38.0)
- Hero visual: the last 2 breakdowns were 'scene': the next one is drawn as board, climb, track, layers, detail
- Angles taken today: real_story, behind_the_scenes (a second breakdown today takes another angle)

## Breakdown films already done (engine/history.py; the plan check refuses a repeat)
- Breakdown films already done (46; the plan check refuses them again, except a declared part 2/3 within a week): 96, Aadukalam, Aaranya Kaandam, Amaran, Anbe Sivam, Aramm, Asuran, Avengers: Endgame, Baashha, Demonte Colony, F1, Jai Bhim, Jailer, Jigarthanda, Joker, Kaithi, Karnan, Leo, Lubber Pandhu, Maaveeran, Madras, Maharaja, Master, Memento, Mission: Impossible – Fallout, Nayakan, Parasite, Pariyerum Perumal, Peranbu, Pizza, Ratsasan, Sarpatta Parambarai, Se7en, Soodhu Kavvum, Super Deluxe, Taxi Driver, Thani Oruvan, The Prestige, The Shawshank Redemption, Thupparivaalan, Viduthalai, Vikram, Vikram Vedha, Virumaandi, Visaranai, Whiplash

## Trending Tamil songs on Instagram (the series in music.ig_audio.series): attached from Instagram when posted, like "Use audio" by hand. Name one whose mood fits: "ig_audio": {"song": "<song>", "film": "<film>"} (or its key in the music, as before). Not the same song twice in a day. The file keeps our own music (the fallback).
- id 1248636753214119 · Monica (Coolie) · fits: fun, dance, celebration · 94 s (a music-only reel no longer than this)
- id 24561201036911060 · Pavazha Malli (Sai Abhyankkar single) · fits: romance, feel_good, soft · 60 s (a music-only reel no longer than this)
- id 25438091749199286 · Naa Ready (Leo) · fits: mass, hype · 13 s (a music-only reel no longer than this)
- id 25848987354705173 · Rolex theme (Vikram) · fits: villain, tense, mass, action · 73 s (a music-only reel no longer than this)
- id 26330788493205427 · Rowdy Baby (Maari 2) · fits: fun, dance · 11 s (a music-only reel no longer than this)
- id 27243064078706294 · Pesamale (independent single (Siri Xander, Arra Aria Khayal)) · fits: romance, feel_good · 60 s (a music-only reel no longer than this)
- id 27399615783071878 · God Mode (Karuppu) · fits: mass, hype, rivalry, celebration · 60 s (a music-only reel no longer than this)
- id 32619968294317839 · Badass (Leo) · fits: villain, tense, rivalry · 61 s (a music-only reel no longer than this)
- id 396887086158147 · Katchi Sera (independent single) · fits: romance, feel_good · 39 s (a music-only reel no longer than this)
- id 415355463357631 · Vikram theme (Vikram) · fits: tense, action, rivalry · 41 s (a music-only reel no longer than this)
- id 637121142256424 · Kanimaa (Retro) · fits: celebration, dance, feel_good · 45 s (a music-only reel no longer than this)
- id 642807903890630 · Megham Karukatha (Thiruchitrambalam) · fits: soft, feel_good, romance · 60 s (a music-only reel no longer than this)
- id 657855598598590 · Arabic Kuthu (Beast) · fits: celebration, dance, fun · 26 s (a music-only reel no longer than this)
- id 784135173503683 · Naa Ready (Mega Mix) (Leo) · fits: mass, hype, celebration · 71 s (a music-only reel no longer than this)
- Write "ig_audio": {"id": "<id>", "song": "<name>", "mood": "<the reel's mood>"}; the mood must be one the song fits. No approved song fits the reel, or it already plays today: {"none": "why"} (the reel keeps our own music). Never any other song, not even a famous one: Instagram's uploads of film songs are often spoofs.
- Suggest (Refresh run, up to 3 a day): new hit songs for Harish to hear, added to niches/tamil-cinema/knowledge/song_log.csv as rows with status to_hear (date, Instagram id from the list above, song, film, the moods it fits joined by |, note). Only the official upload of a real hit, never a spoof or a cover, never one already in the log. Moods no approved song fits yet come first: sad, emotional, comedy, nostalgia.

## Instrumental beds under the voice (engine/ig_audio.py; Harish, 6 Dec: contextually relevant, each carefully picked)
Under the voice (a reel that speaks) only an instrumental bed plays, never singing. Pick the one that fits the story: the reel's own film or star first, else its mood; never the same bed twice a day. Write "ig_audio": {"bed": "<id>", "why": "<one line: why this fits>"}.
- 28731443733185113: Hukum (cover, solo), Jailer / Rajinikanth; moods mass, hype, rivalry
- 28907967562166914: Hukum (cover, solo), Jailer / Rajinikanth; moods mass, hype, rivalry
- 29867845056156813: Hukum (cover, solo), Jailer / Rajinikanth; moods mass, hype, rivalry
- 220730530422928: Kaavaalaa (cover, full), Jailer / Rajinikanth; moods dance, celebration, fun
- 136820456089998: Vikram title track (cover, full), Vikram / Kamal Haasan; moods action, tense, mass
- 28787653124259060: God Mode (cover, full), Karuppu / Suriya; moods mass, hype
- 989698344997531: Rowdy Baby (cover, solo), Maari 2 / Dhanush; moods fun, dance
- 3083373145286830: Megham Karukatha (cover, full), Thiruchitrambalam / Dhanush; moods soft, feel_good, romance
- 1421438585592891: Katchi Sera (cover, full), Sai Abhyankkar; moods romance, feel_good
- 713163031020801: Katchi Sera (cover, solo), Sai Abhyankkar; moods romance, feel_good
- 29231129979852747: Katchi Sera (cover, solo), Sai Abhyankkar; moods romance, feel_good
- 27869015622768888: Pesamale (cover, solo), any film; moods romance, feel_good, soft
- 27834145616253783: Pesamale (cover, solo), any film; moods romance, feel_good, soft
- 27965883389763723: Pesamale (cover, solo), any film; moods romance, feel_good, soft
- 28428624670131968: Pesamale (cover, solo), any film; moods romance, feel_good, soft
- 40025988783667208: Pesamale (cover, solo), any film; moods romance, feel_good, soft
- 27230187023237563: Pavazha Malli (cover, full), Sai Abhyankkar; moods romance, feel_good, soft
- 26484109901230471: Pavazha Malli (cover, full), Sai Abhyankkar; moods romance, feel_good, soft
- 27016654854609500: Pavazha Malli (cover, full), Sai Abhyankkar; moods romance, feel_good, soft
- 29462793800020882: Veezha Veera (cover, full), O.M: Operation Mole; moods -
- 1323434629132931: Aasa Kooda (cover, solo), Sai Abhyankkar single; moods -
- 27964440136489970: Raga of Revenge (cover, full), DC; moods -
- 27054821447493776: Raga of Revenge (cover, full), DC; moods -
- 27090512920585278: Raga of Revenge (cover, full), DC; moods -
- 27099379633029028: Raga of Revenge (cover, full), DC; moods -
- 523966117385305: beat (beat, full), any film; moods hype, mass, action
- 4003093963296771: beat (beat, full), any film; moods hype, mass, action
- 1198038750753302: beat (beat, full), any film; moods hype, mass, action
- 1579921342191993: beat (beat, full), any film; moods hype, mass, action
- 1628848314386700: beat (beat, full), any film; moods hype, mass, action
- 723032787546972: beat (beat, full), any film; moods hype, mass, action
- 263212660001549: beat (beat, full), any film; moods hype, mass, action
- 1846059299408059: beat (beat, full), any film; moods hype, mass, action
- 1392368834824673: beat (beat, full), any film; moods hype, mass, action
- 473815599863496: beat (beat, full), any film; moods hype, mass, action

## Music (1 Dec): film music, songs AND background scores, got the page flagged as not original. Only tracks marked free to use go in the file: inikki_night_pulse, inikki_rise, lib_inikki_original_night_pulse, lib_inikki_original_rise. Every reel also names an Instagram song ("ig_audio") from the list above when one fits (a reel that speaks: name the song the mood wants; the Post run puts its instrumental cover, never the singing, under the voice; Harish, 5 Dec); with no free track the reel has voice and sound effects only, and a music-only reel needs its Instagram song.

## Covers (Harish, 7 Dec; reels dated 2026-12-08 on): every reel plays ONE approved Tamil instrumental cover in its file, never an Instagram song (its singing fights the voice). Name the one that fits the reel's film, star or mood: music.sections = [{"screen": 0, "track": "<key>", "from": <hook_at>}], not one another reel has today; "ig_audio": {"none": "cover"}. No pick: the Engine picks by fit at Make.
- None in Drive yet: the free tracks play until Harish's approved covers are fetched.
- Cover scout: 1 wait for Harish. Add up to 3 new to_hear covers to niches/<niche>/knowledge/covers.yaml (a YouTube link of an instrumental cover, no singing, of a hit the approved covers do not cover; moods no cover fits first). Never mark one approved: only Harish does.

## Today's slots (2026-12-07)
| time | series | template | notes |
| --- | --- | --- | --- |
| - | guess-the-movie | paused |  |
| 08:30 | movie-updates | bulletin | voice, 18-35 s |
| 11:00 | movie-updates | bulletin | voice, 18-35 s |
| 12:30 | movie-updates | bulletin | voice, 18-35 s |
| 18:00 | movie-updates | bulletin | voice, 18-35 s |
| 20:00 | film-breakdown | stage | voice, 25-45 s |
| 21:30 | film-breakdown | stage | voice, 25-45 s |

## Pictures for the approved looks (AGENT.md 5.11, skill plan-reel)
Breakdowns, updates, Watch This Next, reviews and breaking use official YouTube frames and posters, which the Engine fetches itself: an asset {"src": "engine/.cache/stills/<film>/<YouTube id>_maxres2.jpg"} (maxresdefault, maxres1, maxres2 or maxres3), or a poster with "fetch": {"url": ...}. Any film works; no film waits for the library. The YouTube ids of the trailers below are in their grid names, e.g. Kaithi [g79CvhHaj5I].

## Trailer ids for the official frames (YouTube id in brackets)
Lubber Pandhu [oP88LHBukW8], Master [1_iUFT3nWHk], Maaveeran [EcNACt-LOi0], Amaran [hylIXfZeB4c], Jailer [Y5BeWdODPqo], Leo [Po3jStA673E], Virumaandi [RVN_g9XYUsY], Pizza [1ORbkrHs5JU], Soodhu Kavvum [JwDc_9J9QqI], Vikram Vedha [eLucCWmf6V4], 96 [r0synl-lI4I], Karnan [pgfUzQ8nzBY], Viduthalai Part 1 [GYeSfq_bj_M], Maharaja [Otcr-vRuaQs], Jai Bhim [Gc6dEDnL8JA], Soorarai Pottru [fa_DIwRsa9o], Pariyerum Perumal [GMNsUxJe4R4], Aaranya Kaandam [haI-Rq8PX3g], Super Deluxe [3-Xq_Zz3nPA], Vikram [OKBMCL-frPU], Ratsasan [GsrN7rNch9Y], Jigarthanda [_T8n-EHr4ZE], Kaithi [g79CvhHaj5I], Mission: Impossible – Fallout [wb49-oV0F78], The Matrix [vKQi3bBA1y8], Avengers: Endgame [ee1172yeqyE], Top Gun: Maverick [giXco2jaZ_4], F1 [69ffwl-8pCU], Dune: Part Two [Way9Dexny3w], Taxi Driver [T5IligQP7Fo], Goodfellas [2ilzidi_J8Q], The Shawshank Redemption [NmzuHjWmXOc], Prisoners [bpXfcTF6iVk], Gone Girl [2-_-1nJf8Vg], Se7en [u5pP9dWGCu8], Fight Club [qtRKdVHc-cE], Whiplash [zIP_gtjDtfE], Joker [4xr59w5r6Hw], Parasite [isOGD_7hNIY], Memento [xpmSH3nx6Sw]

## Trailers expected (announced dates)
- Hello Kadhal: To Drop Today (Hello Kadhal Trailer Release Time: Arya, Nikhila Vimal & Vaishnavi Chaitanya's F)
- Train: Date (Train Trailer: Vijay Sethupathi, Mysskin Cast and December 4 Release Date)
Flex slots 11:00, 17:00: trailer-breakdown when a new trailer lands, movie-review (Quick Review) on release days, trusted-review 1-4 days after a release. Turned off by Harish: artwork-quote.

## Today's reels
| slot | reel | series | state | note |
| --- | --- | --- | --- | --- |
| 08:30 | 2026-12-02-breakdown-nayakan-real-don | film-breakdown | posted |  |
| 11:00 | 2026-12-03-breakdown-lubber-pandhu-village-rivals | film-breakdown | posted |  |
| 11:00 | 2026-12-07-update-train-sneak-peek-speedo | movie-updates | posted |  |
| 12:30 | 2026-12-07-update-deepavali-2007-song-8k-race | movie-updates | skipped | Inspection: the picture stands still for over 1 s (at 10.07  |
| 12:30 | 2026-12-07-update-demonte-colony-3-song-rocket | movie-updates | posted |  |
| 18:00 | 2026-12-07-update-mr-bhaarath-friday-tug | movie-updates | held | Inspection: the picture stands still for over 1 s (at 10.33  |
| 20:00 | 2026-12-07-breakdown-demonte-colony-the-street-is-real | film-breakdown | ready |  |
| 21:30 | 2026-12-07-breakdown-baashha-the-dropped-scene | film-breakdown | ready |  |
| - | 2026-12-07-update-scene-netflix-trailer-rocket-reserve | movie-updates | held | Inspection: the picture stands still for over 1 s (at 9.77 s |
| - | 2026-12-07-update-weekend-uploads-race-reserve | movie-updates | held | Inspection: the picture stands still for over 1 s (at 15.03  |

## Yesterday's numbers (per reach; colour against the series median)
Nothing posted yesterday.

## Early numbers (2 hours after posting)
- 2026-12-06-update-train-saturday-rise-rocket: 168 views, share 0.0%, skip 63.5%
- 2026-12-06-update-asareeri-first-look-levelup: 136 views, share 0.0%, skip 78.6%
- 2026-12-06-update-moonwalk-raawadi-song-fight: 129 views, share 0.0%, skip 63.5%
- 2026-12-02-breakdown-nayakan-real-don: 1023 views, share 0.0%, skip 40.0%
- 2026-12-03-breakdown-lubber-pandhu-village-rivals: 340 views, share 0.0%, skip 44.7%
- 2026-12-07-update-train-sneak-peek-speedo: 162 views, share 0.0%, skip 74.0%

## News now: hot and important first (no AI; rank = importance + heat; heat = how fast people like it against the page's usual; FIRST SOURCE = the official upload, its own proof). Movie updates pick from the top (AGENT.md 10.2)
- [15.0] Scene | Official Trailer | Suriya, Nazriya Nazim, Naslen | Netflix India · 1 src (1 trusted) · FIRST SOURCE Netflix India 16:00 https://www.youtube.com/watch?v=1Zydh3CSMYA · heat 12.87x (215920 views) · breaking asked
- [14.0] OM box office collection Day 2: Dhanush-Mammootty film sees 14.9% drop, earns Rs 60 crore · 35 src (10 trusted)
- [14.0] Train - Sneak Peek | Vijay Sethupathi | Mysskin | Shruti Haasan | Kalaippuli S Thanu · 1 src (1 trusted) · FIRST SOURCE Saregama Tamil 18:08 https://www.youtube.com/watch?v=KIP_mdXqpdE · heat 49.71x (405857 views) · breaking asked
- [11.2] 'Scene' OTT release date confirmed: When and where to stream Suriya, Nazriya, and Naslen starrer · 25 src (3 trusted)
- [11.0] Kannan Varum Velai | 8K Video Song | கண்ணன் வரும் வேளை|  Deepavali | Jayam Ravi | Bhavana · 1 src (1 trusted) · FIRST SOURCE Ayngaran Music 18:00 https://www.youtube.com/watch?v=AMeL_fHRKA4 · heat 45.05x (256199 views)
- [11.0] Irul Enbathey Nijam Lyrical Video: Demonte Colony 3 | Arulnithi, Priya Bhavani Shankar | Sam CS · 1 src (1 trusted) · FIRST SOURCE T-Series Tamil 17:01 https://www.youtube.com/watch?v=d6ud30f0OdE · heat 264.83x (615152 views)
- [10.2] Chittamma - 8K Video Song | Kaala (Telugu) | Rajinikanth | Dhanush | Pa Ranjith | Santhosh Narayanan · 1 src (1 trusted) · FIRST SOURCE Wunderbar Films 20:04 https://www.youtube.com/watch?v=RVgIh2a7rTo · heat 2.72x (3028 views)
- [10.1] Kolar Lyric Video | Mr.Bhaarath | Niranjan | Anirudh | Samyuktha | Pranav Muniraj | Lokesh Kanagaraj · 1 src (1 trusted) · FIRST SOURCE Think Music India 17:00 https://www.youtube.com/watch?v=GoJs4jFgbCs · heat 2.02x (410350 views) · breaking asked
- What people like on @update.machi (14 days, middle heat): announced 6.7x (2), ott 2.8x (2), promo 1.8x (3), projects 0.7x (6), box office 0.1x (3), song 0.1x (3)

## Changes in force (newest first)
- #39 · 6 Dec 2026 · rule (every series) · the playbook still said "Endings that invite sends: Send this to your cinema friend" and listed the no-asks rule as "#34" (the nu
- #38 · 6 Dec 2026 · series (film-breakdown) · the last screen gave nothing to keep → the payoff screen carries a recap card: the named technique or real fact in 3 words or
- #37 · 1 Dec 2026 · rule (playbook) · v1 playbook (92 lines, mixed series, old lessons, rules Harish later replaced) → v2, one short section per series; removed: "music bo
- #36 · 1 Dec 2026 · rule (every series) · #20 "captions always carry #fyp #trending #viral #explorepage #reels" → fresh hashtags for each reel: 3 to 5, at least 2 about th
- #35 · 1 Dec 2026 · rule (every series) · songs named only on updates → every reel names a catchy, trending Tamil song from Instagram's list ("ig_audio") so it posts with 

## Open alerts
- 2026-12-07 06:04 IST: 7 reel(s) held for 2026-12-07
- 2026-12-07 05:47 IST: A note from the thinking run

## Money and limits
- Images ₹0 of ₹500 this month
- Runner minutes: 8243 used this month. No limit (the repository is public): plan the full day, reserves included, nothing held back for minutes.
- Storage: 12.23 GB of 30 GB

Plan forms: templates/<template>/plan_form.json · motion library: rules/motion.md · check: python -m engine.plancheck <file>
