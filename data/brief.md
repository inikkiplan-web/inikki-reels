# Brief · refresh run · 2026-12-08 (written 2026-12-08 16:19 IST)

Switch: **run** · Phase: **live** · Respect mode: **off** · Approval: autopilot
Control Room settings copied to data/control/: switch.json, overrides.yaml, feedback.jsonl, commands.jsonl

## To do
1. Breaking check: the top stories are below.
2. Fresh evening updates (Harish, 19 Nov): rewrite the movie-updates plans for 18:00 in plans/2026-12-08/ with news from today (since the morning run): new films, new numbers, new announcements, checked in 2 sources, variety rule. Keep a morning plan only if it is still the day's strongest story. Same file name per slot, so Make renders the new one.
3. Breakdown bank: 2 of 4 ready that pass the stay-green rules (AGENT.md 5.10 #13). Add 1 breakdown plan to plans/bank/ (frames from inside the video, never maxresdefault; no asks).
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
Tuesday 08 Dec 2026 · quiet weeknight · season: Chennai rains (north-east monsoon)
Coming up: Rajinikanth's birthday (Sat 12 Dec)
Words that fit each slot's hour: 08:30 morning: TODAY / THIS WEEK · 11:00 morning: TODAY / THIS WEEK · 12:30 afternoon: TONIGHT / AFTER WORK · 18:00 evening: TONIGHT · 20:00 evening: TONIGHT · 21:30 late night: LATE NIGHT / BEFORE YOU SLEEP
Title angles for today (fill {N} and {FILM}; a film in today's news makes the strongest tie-in): RAINY NIGHT: {N} FILMS | MAZHAI + MOVIE: {N} PICKS | {N} FILMS UNDER 2 HOURS | WEEKNIGHT WATCH: {N} PICKS

## Series settings changed in the Control Room (these win over the series file; AGENT.md 6.5)
- artwork-quote: per_day = 0
- film-breakdown: per_day = 2; slots = ["20:00", "21:30"]
- movie-updates: per_day = 4; slots = ["08:30", "11:00", "12:30", "18:00"]
- trailer-breakdown: status = "live"

## Releases and reviews (knowledge/releases.yaml: every Tamil release in the next 8 weeks; AGENT.md 10.5)
Calendar: 20 film(s) in the next 21 days: 606 12-11 (tentative), Arikomban 12-11 (tentative), Arivu 12-11 (tentative), John Doe 12-11 (tentative), Mr. Bhaarath 12-11, Nova 12-11 (tentative), Vadamanjuviratu 12-11 (tentative), Gurukulam 12-12 (tentative), Rakkayie 12-14 (tentative), Vettri Payanam 12-14 (tentative), Dhruva Natchathiram: Chapter One - Yuddha Kaandam 12-15 (tentative), Love Bite 12-18.
Date changes this week (recorded by code): Dayangaram: 2026-12-11 → 2027-01-14.
REVIEWS DUE (they stay on even when extras are off):
- TRUSTED REVIEW (trusted-review) for Hello Kadhal (out 4 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Makkal Kaavalan (out 4 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Scene (out 4 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Train (out 4 day(s) ago, window ends on day 4)
- TRUSTED REVIEW (trusted-review) for Vrushakarma (out 4 day(s) ago, window ends on day 4)
Trusted Review: only when at least 3 of these have reviewed the film: Baradwaj Rangan, Prashanth Rangaswamy, Sudhir Srinivasan. Slots 17:00, then 18:00; at most 2 a day (the oldest release first, the rest the next day). Too few in: wait, and say so in the digest.
Too late, skipped (do not plan them): Hello Kadhal (Quick), Scene (Quick), Train (Quick). A Quick Review posts on release day only; a Trusted Review only inside its window.

## What the channels we study teach (AGENT.md 10.3)
Breakdowns lead with one specific detail or a true story (AGENT.md 5.7). Patterns, in our words: lab/study/patterns.md. Their best recent shorts: data/study/channels.md. Never copy their wording or order; check any story in 2 trusted sources and credit the original interview.
Digest 'Needs you' line: 1 short(s) to study, command in Drive requests/study_to_get.md (same laptop helper).

## Films the updates covered in the last 3 days (pick other films unless there is real new news; lead.film, lead.new_event)
- asareeri · avengers-doomsday · dayangaram · deepavali-2007 · demonte-colony-3 · kaithi-2 · love-bite · makkal-kaavalan · moonwalk · mr-bhaarath · murattu-kaalai · om · rajinikanth-birthday · scene · train
Today: at least 3 different films, and one update from outside the top films (smaller film, OTT drop, another-language or Hollywood release in Tamil Nadu, industry story). Use the news watch's lower-ranked stories too.

## Playful scenes (every update and reserve: ONE of its own; skill plan-reel, templates/README.md)
- Last 3 updates: speedo, race, tug · today so far: levelup, fight, rocket, match
- Free to use: match, fight, tug, race, rocket, speedo, levelup

## Breakdown designs used lately (the next breakdown names another kit in "design" and a different build; AGENT.md 5.8)
- 2026-12-08-breakdown-nkpk-it-really-happened: kit neon · scene → source → scene → detail
- 2026-12-08-breakdown-muthu-found-in-singapore: kit royal · scene → quote → scene → timeline
- 2026-12-07-breakdown-kaaka-muttai-toronto-to-national-awards: kit paper · board → detail
- 2026-12-07-breakdown-demonte-colony-the-street-is-real: kit noir · scene → chain → layers → detail
- Cooling now (refused in the next breakdown): timeline (used in 2026-12-08-breakdown-muthu-found-in-singapore), source (used in 2026-12-08-breakdown-nkpk-it-really-happened)
- Hero visual drawn for the film: scene (the scene builder, templates/README.md), or board, climb, track, layers, detail.
- Music played by breakdowns in the last 7 days (refused): lib_doctor_theme, lib_bhavani_theme, lib_keerthana_s_dream, lib_maya_nadhi_piano, lib_thiruchitrambalam_title_theme, lib_prabanjan_theme_background_score, lib_a_passage, lib_10_revenge_of_petta, lib_the_tragedy, lib_powerhouse_x_disco, lib_16_missing_girl_investigation, lib_revolt, lib_aaditya_investigates, lib_will_do_anything_for_you, lib_maan_karate_theme, lib_the_chase_anxious, lib_inikki_original_rise, lib_inikki_original_night_pulse, lib_father_son_drama, inikki_night_pulse, inikki_rise
- Fresh music for breakdowns (track · from): suspense: lib_arasiyal (from 30.4), lib_pookie_gaja (from 13.8), lib_memories (from 43.3) | tension: lib_i_m_waiting (from 33.4), lib_kural_breaks (from 35.0), lib_shoot_out (from 71.2) | emotional: lib_pothidu_poda (from 23.7), lib_mother_s_explanation (from 37.8), lib_oor_makkal (from 71.6) | confident: lib_kakki_sattai_theme_music (from 25.7), lib_porkanda_singam_edm_version_additional_s (from 74.7), lib_varman_theme (from 36.0) | stinger: lib_gaja_entry (from 21.8), lib_arasiyal_balam (from 47.7), lib_hyderabad_v_mumbai_2 (from 38.0)
- Hero visual: the last 2 breakdowns were 'scene': the next one is drawn as board, climb, track, layers, detail
- Angles taken today: true_story, behind_the_scenes (a second breakdown today takes another angle)

## Breakdown films already done (engine/history.py; the plan check refuses a repeat)
- Breakdown films already done (49; the plan check refuses them again, except a declared part 2/3 within a week): 96, Aadukalam, Aaranya Kaandam, Amaran, Anbe Sivam, Aramm, Asuran, Avengers: Endgame, Baashha, Demonte Colony, F1, Jai Bhim, Jailer, Jigarthanda, Joker, Kaaka Muttai, Kaithi, Karnan, Leo, Lubber Pandhu, Maaveeran, Madras, Maharaja, Master, Memento, Mission: Impossible – Fallout, Muthu, Naduvula Konjam Pakkatha Kaanom, Nayakan, Parasite, Pariyerum Perumal, Peranbu, Pizza, Ratsasan, Sarpatta Parambarai, Se7en, Soodhu Kavvum, Super Deluxe, Taxi Driver, Thani Oruvan, The Prestige, The Shawshank Redemption, Thupparivaalan, Viduthalai, Vikram, Vikram Vedha, Virumaandi, Visaranai, Whiplash

## Music (1 Dec): film music, songs AND background scores, got the page flagged as not original. Only tracks marked free to use go in the file: inikki_night_pulse, inikki_rise, lib_inikki_original_night_pulse, lib_inikki_original_rise. No Instagram songs from 8 Dec (Harish, 7 Dec): see Covers below.

## Covers (Harish, 7 Dec; reels dated 2026-12-08 on): every reel plays ONE approved Tamil instrumental cover in its file, never an Instagram song (its singing fights the voice). Name the one that fits the reel's film, star or mood: music.sections = [{"screen": 0, "track": "<key>", "from": <hook_at>}], not one another reel has today; "ig_audio": {"none": "cover"}. No pick: the Engine picks by fit at Make.
- None in Drive yet: the free tracks play until Harish's approved covers are fetched.
- Cover scout: 4 wait for Harish. Add up to 3 new to_hear covers to niches/<niche>/knowledge/covers.yaml (a YouTube link of an instrumental cover, no singing, of a hit the approved covers do not cover; moods no cover fits first). Never mark one approved: only Harish does.

## Today's slots (2026-12-08)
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
| 08:30 | 2026-12-08-update-kaithi-2-after-aa23-levelup | movie-updates | posted |  |
| 11:00 | 2026-12-08-update-train-monday-drop-fight | movie-updates | posted |  |
| 12:30 | 2026-12-08-update-love-bite-wrap-to-screen-rocket | movie-updates | posted |  |
| 18:00 | 2026-12-08-update-scene-tamil-vs-telugu-match | movie-updates | ready |  |
| 20:00 | 2026-12-08-breakdown-nkpk-it-really-happened | film-breakdown | ready |  |
| 21:30 | 2026-12-08-breakdown-muthu-found-in-singapore | film-breakdown | ready |  |
| - | 2026-12-08-update-dayangaram-pongal-tug-reserve | movie-updates | ready |  |
| - | 2026-12-08-update-mr-bhaarath-friday-levelup-reserve | movie-updates | ready |  |

## Yesterday's numbers (per reach; colour against the series median)
| reel | series | views | skip | watch | share | follow |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-02-breakdown-nayakan-real-don | film-breakdown | 1549 | 45.1% green | 25.9% green | 0.0% red | - grey |
| 2026-12-03-breakdown-lubber-pandhu-village-rivals | film-breakdown | 1202 | 43.8% green | 26.9% green | 0.0% red | - grey |
| 2026-12-07-update-train-sneak-peek-speedo | movie-updates | 202 | 74.6% red | 21.9% red | 0.0% grey | - grey |
| 2026-12-07-breaking-vettuvam-teaser | breaking-news | 183 | 69.9% green | 30.1% green | 0.0% grey | - grey |
| 2026-12-07-update-mr-bhaarath-friday-tug | movie-updates | 84 | 61.8% amber | 19.1% red | 0.0% grey | - grey |
| 2026-12-07-breakdown-demonte-colony-the-street-is-real | film-breakdown | 199 | 58.8% amber | 22.9% amber | 0.0% red | - grey |
| 2026-12-07-breakdown-baashha-the-dropped-scene | film-breakdown | 208 | 59.0% amber | 33.2% green | 0.0% red | - grey |

## Early numbers (2 hours after posting)
- 2026-12-07-breaking-vettuvam-teaser: 145 views, share 0.0%, skip 59.0%
- 2026-12-07-update-mr-bhaarath-friday-tug: 72 views, share 0.0%, skip 56.3%
- 2026-12-07-breakdown-demonte-colony-the-street-is-real: 96 views, share 0.0%, skip 51.9%
- 2026-12-07-breakdown-baashha-the-dropped-scene: 626 views, share 0.0%, skip 51.2%
- 2026-12-08-update-kaithi-2-after-aa23-levelup: 165 views, share 0.0%, skip 44.1%
- 2026-12-08-update-train-monday-drop-fight: 31 views, share 0.0%, skip 72.4%

## News now: hot and important first (no AI; rank = importance + heat; heat = how fast people like it against the page's usual; FIRST SOURCE = the official upload, its own proof). Movie updates pick from the top (AGENT.md 10.2)
- [16.0] Vettuvam (Kannada) - Official Teaser | Pa Ranjith | Learn and Teach Productions | Neelam Productions · 6 src (3 trusted) · FIRST SOURCE Sony Music South 18:00 https://www.youtube.com/watch?v=atudEuJViuU · heat 77.99x (2007454 views) · breaking asked
- [14.0] OM box office collection Day 2: Dhanush-Mammootty film sees 14.9% drop, earns Rs 60 crore · 35 src (10 trusted)
- [14.0] Train - Sneak Peek | Vijay Sethupathi | Mysskin | Shruti Haasan | Kalaippuli S Thanu · 1 src (1 trusted) · FIRST SOURCE Saregama Tamil 18:08 https://www.youtube.com/watch?v=KIP_mdXqpdE · heat 49.71x (405857 views) · breaking asked
- [11.2] 'Scene' OTT release date confirmed: When and where to stream Suriya, Nazriya, and Naslen starrer · 26 src (3 trusted) · off-screen: people
- [11.0] Kannan Varum Velai | 8K Video Song | கண்ணன் வரும் வேளை|  Deepavali | Jayam Ravi | Bhavana · 1 src (1 trusted) · FIRST SOURCE Ayngaran Music 18:00 https://www.youtube.com/watch?v=AMeL_fHRKA4 · heat 45.05x (256199 views)
- [11.0] Irul Enbathey Nijam Lyrical Video: Demonte Colony 3 | Arulnithi, Priya Bhavani Shankar | Sam CS · 1 src (1 trusted) · FIRST SOURCE T-Series Tamil 17:01 https://www.youtube.com/watch?v=d6ud30f0OdE · heat 264.83x (615152 views)
- [10.8] Director Lokesh Kanagaraj Confirms Kaithi 2 as His Next Project After Allu Arjun Film! · 1 src (1 trusted) · heat 3.51x (15987 likes) · off-screen: projects · breaking asked
- [10.2] Chittamma - 8K Video Song | Kaala (Telugu) | Rajinikanth | Dhanush | Pa Ranjith | Santhosh Narayanan · 1 src (1 trusted) · FIRST SOURCE Wunderbar Films 20:04 https://www.youtube.com/watch?v=RVgIh2a7rTo · heat 2.72x (3028 views)
- What people like on @update.machi (14 days, middle heat): announced 6.7x (2), promo 2.6x (3), ott 1.0x (4), projects 0.7x (6), box office 0.1x (3), song 0.1x (3)

## Changes in force (newest first)
- #39 · 6 Dec 2026 · rule (every series) · the playbook still said "Endings that invite sends: Send this to your cinema friend" and listed the no-asks rule as "#34" (the nu
- #38 · 6 Dec 2026 · series (film-breakdown) · the last screen gave nothing to keep → the payoff screen carries a recap card: the named technique or real fact in 3 words or
- #37 · 1 Dec 2026 · rule (playbook) · v1 playbook (92 lines, mixed series, old lessons, rules Harish later replaced) → v2, one short section per series; removed: "music bo
- #36 · 1 Dec 2026 · rule (every series) · #20 "captions always carry #fyp #trending #viral #explorepage #reels" → fresh hashtags for each reel: 3 to 5, at least 2 about th
- #35 · 1 Dec 2026 · rule (every series) · songs named only on updates → every reel names a catchy, trending Tamil song from Instagram's list ("ig_audio") so it posts with 

## Open alerts
- 2026-12-08 05:47 IST: A note from the thinking run
- 2026-12-07 16:42 IST: A note from the thinking run
- 2026-12-07 06:04 IST: 7 reel(s) held for 2026-12-07
- 2026-12-07 05:47 IST: A note from the thinking run

## Money and limits
- Images ₹0 of ₹500 this month
- Runner minutes: 10264 used this month. No limit (the repository is public): plan the full day, reserves included, nothing held back for minutes.
- Storage: 12.42 GB of 30 GB

Plan forms: templates/<template>/plan_form.json · motion library: rules/motion.md · check: python -m engine.plancheck <file>
