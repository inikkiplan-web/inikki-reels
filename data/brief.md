# Brief · plan run · 2026-12-11 (written 2026-12-11 05:12 IST)

Switch: **run** · Phase: **live** · Respect mode: **off** · Approval: autopilot
Control Room settings copied to data/control/: switch.json, overrides.yaml, feedback.jsonl, commands.jsonl

## To do
1. Plan 3 reel(s) for 2026-12-11 at the slots below, and NO reserves (Harish turned reserves off in the Control Room). Save each to plans/2026-12-11/<reel_id>.json and check it with: python -m engine.plancheck <file>.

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
Friday 11 Dec 2026 · Friday night, date night, new releases in theatres · season: Chennai rains (north-east monsoon)
Coming up: Rajinikanth's birthday (Sat 12 Dec)
Words that fit each slot's hour: 08:30 morning: TODAY / THIS WEEK · 11:00 morning: TODAY / THIS WEEK · 12:30 afternoon: TONIGHT / AFTER WORK · 15:30 afternoon: TONIGHT / AFTER WORK · 18:00 evening: TONIGHT
Title angles for today (fill {N} and {FILM}; a film in today's news makes the strongest tie-in): RAINY NIGHT: {N} FILMS | MAZHAI + MOVIE: {N} PICKS | FRIDAY NIGHT: {N} FILMS | DATE NIGHT: {N} FILMS | LOVED {FILM}? WATCH THESE {N}

## Series settings changed in the Control Room (these win over the series file; AGENT.md 6.5)
- artwork-quote: per_day = 0
- film-breakdown: per_day = 5; slots = ["08:30", "11:00", "12:30", "15:30", "18:00"]
- movie-updates: per_day = 4; slots = ["08:30", "11:00", "12:30", "18:00"]
- trailer-breakdown: status = "live"

## Releases and reviews (knowledge/releases.yaml: every Tamil release in the next 8 weeks; AGENT.md 10.5)
Calendar: 26 film(s) in the next 21 days: 606 12-11 (tentative), Arikomban 12-11 (tentative), Arivu 12-11, John Doe 12-11 (tentative), Mr. Bhaarath 12-11, Nova 12-11 (tentative), Superhero 12-11 (tentative), Vadamanjuviratu 12-11 (tentative), Gurukulam 12-12 (tentative), Rakkayie 12-14 (tentative), Vettri Payanam 12-14 (tentative), Dhruva Natchathiram: Chapter One - Yuddha Kaandam 12-15 (tentative).
Date changes this week (recorded by code): Dayangaram: 2026-12-11 → 2027-01-14.
Releasing TODAY: 606, Arikomban, Arivu, John Doe, Mr. Bhaarath, Nova, Superhero, Vadamanjuviratu. Its 'out now' update takes the first morning slot (08:30, else the next open one). A release on its day is never breaking news.
Releasing TOMORROW: Gurukulam. One 'releases tomorrow' news reel today (breaking-news Flash look: title, date, team, fact) in an evening slot, unless the Plan run already made one.
REVIEWS DUE (they stay on even when extras are off):
- QUICK REVIEW (movie-review) for Arivu: Plan run: keep 17:00 free; the Refresh run writes it. A 'rating' block, the 'stars' screen and the answer GO / WAIT / SKIP (templates/README.md, Verdict).
- QUICK REVIEW (movie-review) for Mr. Bhaarath: Plan run: keep 17:00 free; the Refresh run writes it. A 'rating' block, the 'stars' screen and the answer GO / WAIT / SKIP (templates/README.md, Verdict).
Too late, skipped (do not plan them): Hello Kadhal (Quick and Trusted), Makkal Kaavalan (Trusted), Scene (Quick and Trusted), Train (Quick and Trusted), Vrushakarma (Trusted). A Quick Review posts on release day only; a Trusted Review only inside its window.

## What the channels we study teach (AGENT.md 10.3)
Breakdowns lead with one specific detail or a true story (AGENT.md 5.7). Patterns, in our words: lab/study/patterns.md. Their best recent shorts: data/study/channels.md. Never copy their wording or order; check any story in 2 trusted sources and credit the original interview.

## Films the updates covered in the last 3 days (pick other films unless there is real new news; lead.film, lead.new_event)
- dayangaram · john-doe · kaithi-2 · love-bite · mr-bhaarath · om-operation-mole · purushan · rajan-vagaiyaraa · scene · train · vettuvam
Today: at least 3 different films, and one update from outside the top films (smaller film, OTT drop, another-language or Hollywood release in Tamil Nadu, industry story). Use the news watch's lower-ranked stories too.

## Playful scenes (every update and reserve: ONE of its own; skill plan-reel, templates/README.md)
- Last 3 updates: tug, levelup, race · today so far: none
- Free to use: match, fight, rocket, speedo

## Breakdown designs used lately (the next breakdown names another kit in "design" and a different build; AGENT.md 5.8)
- 2026-12-12-breakdown-rajini-first-entry-gate: kit royal · scene → detail → scene → detail
- 2026-12-11-breakdown-moonwalk-rahman-acts: kit neon · timeline → detail → scene → scene
- 2026-12-11-breakdown-dhruva-natchathiram-since-2017: kit spotlight · detail → scene → detail → scene
- 2026-12-10-breakdown-train-never-a-train: kit paper · scene → detail → scene
- Cooling now (refused in the next breakdown): timeline (used in 2026-12-11-breakdown-moonwalk-rahman-acts)
- Hero visual drawn for the film: scene (the scene builder, templates/README.md), or board, climb, track, layers, detail.
- Music played by breakdowns in the last 7 days (refused): own_mass_entry, own_noir_heist, own_noir_night, own_mass_swagger, own_noir_hidden, own_epic_king, own_classic_nostalgia, own_folk_village, lib_arasiyal, lib_kabali_s_reunion, lib_rolling_action, lib_doctor_theme, lib_bhavani_theme, lib_oor_makkal, lib_keerthana_s_dream, lib_maya_nadhi_piano, lib_thiruchitrambalam_title_theme, lib_prabanjan_theme_background_score, lib_a_passage, lib_10_revenge_of_petta, lib_the_tragedy, lib_powerhouse_x_disco, lib_16_missing_girl_investigation, lib_revolt, lib_aaditya_investigates
- Fresh music for breakdowns (track · from): suspense: own_epic_space (from 0 · hook 0s build 4s turn 34s payoff 40s loop 65s), own_noir_mind (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s), own_noir_case (from 0 · hook 0s build 4s turn 34s payoff 40s loop 65s) | tension: own_epic_war (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s), own_epic_chase (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s), own_grand_pulse (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s) | emotional: own_classic_amma (from 0 · hook 0s build 4s turn 34s payoff 40s loop 65s), own_epic_underdog (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s), own_classic_legacy (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s) | stinger: own_grand_short (from 0 · hook 0s build 4s payoff 14s loop 26s), own_epic_short (from 0 · hook 0s build 4s payoff 14s loop 26s), own_mass_countdown (from 0 · hook 0s build 4s payoff 14s loop 26s) | upbeat: own_mass_kuthu_twist (from 0 · hook 0s build 4s payoff 14s loop 26s), own_mass_boxoffice (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s) | soft: own_classic_short (from 0 · hook 0s build 4s payoff 14s loop 26s), own_classic_friends (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s), own_classic_romance (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s)
- Our own scores (AGENT.md 5.4): one track for the whole reel, from 0; the title lands on its hook, the turn screen on its 'turn' time, the payoff line on its 'payoff' time, and the reel ends in its 'loop'.
- Hero visual: the last 2 breakdowns were 'detail': the next one is drawn as scene, board, climb, track, layers
- Angles taken today: sound_music, true_story (a second breakdown today takes another angle)

## Breakdown films already done (engine/history.py; the plan check refuses a repeat)
- Breakdown films already done (59; the plan check refuses them again, except a declared part 2/3 within a week): 96, Aadukalam, Aaranya Kaandam, Amaran, Anbe Sivam, Aramm, Asuran, Avengers: Endgame, Baashha, Demonte Colony, Dhruva Natchathiram, Enthiran, F1, Jai Bhim, Jailer, Jigarthanda, Joker, Kaaka Muttai, Kadaisi Vivasayi, Kaithi, Karnan, Leo, Lubber Pandhu, Maaveeran, Madras, Maharaja, Mandela, Master, Memento, Mission: Impossible – Fallout, Moonwalk, Muthu, Naduvula Konjam Pakkatha Kaanom, Nayakan, Parasite, Pariyerum Perumal, Peranbu, Pizza, Pudhupettai, Ratsasan, Sarpatta Parambarai, Scene, Se7en, Soodhu Kavvum, Super Deluxe, Taxi Driver, Thalapathi, Thani Oruvan, The Prestige, The Shawshank Redemption, Thupparivaalan, Train, Vada Chennai, Viduthalai, Vikram, Vikram Vedha, Virumaandi, Visaranai, Whiplash

## Music (1 Dec): film music, songs AND background scores, got the page flagged as not original. Only tracks marked free to use go in the file: inikki_night_pulse, inikki_rise, lib_inikki_original_night_pulse, lib_inikki_original_rise, own_classic_amma, own_classic_friends, own_classic_legacy, own_classic_nostalgia, own_classic_romance, own_classic_short, own_epic_chase, own_epic_king, own_epic_reveal, own_epic_short, own_epic_space, own_epic_underdog, own_epic_war, own_folk_gang, own_folk_raw_short, own_folk_revenge, own_folk_soil, own_folk_streets, own_folk_village, own_grand_desert, own_grand_destiny, own_grand_legend, own_grand_pulse, own_grand_rain, own_grand_sacrifice, own_grand_short, own_mass_boxoffice, own_mass_countdown, own_mass_entry, own_mass_kuthu_twist, own_mass_rise, own_mass_swagger, own_mass_villain, own_noir_case, own_noir_heist, own_noir_hidden, own_noir_mind, own_noir_night, own_noir_short, own_noir_twist. No Instagram songs from 8 Dec (Harish, 7 Dec): see Covers below.

## Covers (Harish, 7 Dec; reels dated 2026-12-08 on): every reel plays ONE approved Tamil instrumental cover in its file, never an Instagram song (its singing fights the voice). Name the one that fits the reel's film, star or mood: music.sections = [{"screen": 0, "track": "<key>", "from": <hook_at>}], not one another reel has today; "ig_audio": {"none": "cover"}. No pick: the Engine picks by fit at Make.
- None in Drive yet: the free tracks play until Harish's approved covers are fetched.

## Today's slots (2026-12-11)
| time | series | template | notes |
| --- | --- | --- | --- |
| - | movie-recommendations | paused |  |
| - | movie-updates | paused |  |
| 08:30 | film-breakdown | stage | voice, 25-45 s |
| 11:00 | film-breakdown | stage | voice, 25-45 s |
| 12:30 | film-breakdown | stage | voice, 25-45 s |
| 15:30 | film-breakdown | stage | voice, 25-45 s |
| 18:00 | film-breakdown | stage | voice, 25-45 s |

## Pictures for the approved looks (AGENT.md 5.11, skill plan-reel)
Breakdowns, updates, Watch This Next, reviews and breaking use official YouTube frames and posters, which the Engine fetches itself: an asset {"src": "engine/.cache/stills/<film>/<YouTube id>_maxres2.jpg"} (maxresdefault, maxres1, maxres2 or maxres3), or a poster with "fetch": {"url": ...}. Any film works; no film waits for the library. The YouTube ids of the trailers below are in their grid names, e.g. Kaithi [g79CvhHaj5I].

## Trailer ids for the official frames (YouTube id in brackets)
Lubber Pandhu [oP88LHBukW8], Master [1_iUFT3nWHk], Maaveeran [EcNACt-LOi0], Amaran [hylIXfZeB4c], Jailer [Y5BeWdODPqo], Leo [Po3jStA673E], Virumaandi [RVN_g9XYUsY], Pizza [1ORbkrHs5JU], Soodhu Kavvum [JwDc_9J9QqI], Vikram Vedha [eLucCWmf6V4], 96 [r0synl-lI4I], Karnan [pgfUzQ8nzBY], Viduthalai Part 1 [GYeSfq_bj_M], Maharaja [Otcr-vRuaQs], Jai Bhim [Gc6dEDnL8JA], Soorarai Pottru [fa_DIwRsa9o], Pariyerum Perumal [GMNsUxJe4R4], Aaranya Kaandam [haI-Rq8PX3g], Super Deluxe [3-Xq_Zz3nPA], Vikram [OKBMCL-frPU], Ratsasan [GsrN7rNch9Y], Jigarthanda [_T8n-EHr4ZE], Kaithi [g79CvhHaj5I], Mission: Impossible – Fallout [wb49-oV0F78], The Matrix [vKQi3bBA1y8], Avengers: Endgame [ee1172yeqyE], Top Gun: Maverick [giXco2jaZ_4], F1 [69ffwl-8pCU], Dune: Part Two [Way9Dexny3w], Taxi Driver [T5IligQP7Fo], Goodfellas [2ilzidi_J8Q], The Shawshank Redemption [NmzuHjWmXOc], Prisoners [bpXfcTF6iVk], Gone Girl [2-_-1nJf8Vg], Se7en [u5pP9dWGCu8], Fight Club [qtRKdVHc-cE], Whiplash [zIP_gtjDtfE], Joker [4xr59w5r6Hw], Parasite [isOGD_7hNIY], Memento [xpmSH3nx6Sw]

## Trailers expected (announced dates)
- Hello Kadhal: To Drop Today (Hello Kadhal Trailer Release Time: Arya, Nikhila Vimal & Vaishnavi Chaitanya's F)
- Train: Date (Train Trailer: Vijay Sethupathi, Mysskin Cast and December 4 Release Date)

## New trailers in the library (last 3 days)
- Hirayasumi (trailer, grid: clip-library/sheets/Hirayasumi - trailer [asnBHC6MX7U].jpg)
Extras are OFF (Control Room): plan no flex reels (no trailer-breakdown, movie-review or artwork-quote) today.

## Today's reels
| slot | reel | series | state | note |
| --- | --- | --- | --- | --- |
| 12:30 | 2026-12-11-breakdown-moonwalk-rahman-acts | film-breakdown | ready |  |
| 18:00 | 2026-12-11-breakdown-dhruva-natchathiram-since-2017 | film-breakdown | ready |  |

## Yesterday's numbers (per reach; colour against the series median)
| reel | series | views | skip | watch | share | follow |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10-breakdown-mandela-tv-to-national-award | film-breakdown | 1364 | 42.7% green | 36.5% green | 0.0% red | - grey |
| 2026-12-10-breakdown-scene-three-debuts | film-breakdown | 779 | 56.2% amber | 41.2% green | 0.0% red | - grey |
| 2026-12-10-breakdown-train-never-a-train | film-breakdown | 1092 | 54.6% amber | 43.0% green | 0.1% red | - grey |

## Breakdown scout (2026-12-10; by code: pick from here, each topic type at most twice a day)
- [birthday] Rajinikanth's birthday: in 2 days (Sat 12 Dec)
- [new_release] Mr. Bhaarath: in theatres tomorrow
- [new_release] Arivu: in theatres tomorrow
- [ott_drop] John Doe: on Netflix tomorrow (date not confirmed)
- [new_release] Golmaal: in theatres 3 days ago (date not confirmed)
- [new_release] 606: in theatres tomorrow (date not confirmed)
- [new_release] Arikomban: in theatres tomorrow (date not confirmed)
- [new_release] Vadamanjuviratu: in theatres tomorrow (date not confirmed)

## Breakdown scores (by code; forecast off by 7.3 points on 49 reels)
- 2026-12-10-breakdown-train-never-a-train: 56/100 (hook 45, retention 100, payoff 1); 43% watched, predicted 31%
- 2026-12-10-breakdown-scene-three-debuts: 56/100 (hook 44, retention 100, payoff 2); 41% watched, predicted 29%
- 2026-12-10-breakdown-mandela-tv-to-national-award: 59/100 (hook 57, retention 98, payoff 0); 36% watched, predicted 29%
- Working: story shape 'reveal at end': score 57 against 39 on average, 40% watched, 3 reels (e.g. 2026-12-10-breakdown-train-never-a-train, 2026-12-10-breakdown-scene-three-debuts)
- Working: length 'short': score 54 against 39 on average, 36% watched, 8 reels (e.g. 2026-12-10-breakdown-train-never-a-train, 2026-12-10-breakdown-scene-three-debuts)
- Not working: topic type 'screenplay': score 29 against 39 on average, 18% watched, 15 reels (e.g. 2026-12-02-breakdown-asuran-novel-first, 2026-12-01-breakdown-super-deluxe-four-writers)
- Not working: topic type 'real story': score 34 against 39 on average, 22% watched, 4 reels (e.g. 2026-12-07-breakdown-demonte-colony-the-street-is-real, 2026-12-05-breakdown-visaranai-the-lockup-was-real)
- Try next: Untried topic type: 'birthday' on 1 reel in 5 (v3.test).
- Try next: Untried hook style: 'shock claim' on 1 reel in 5 (v3.test).

## News now: hot and important first (no AI; rank = importance + heat; heat = how fast people like it against the page's usual; FIRST SOURCE = the official upload, its own proof). Movie updates pick from the top (AGENT.md 10.2)
- [16.0] Vettuvam (Kannada) - Official Teaser | Pa Ranjith | Learn and Teach Productions | Neelam Productions · 8 src (4 trusted) · FIRST SOURCE Sony Music South 18:00 https://www.youtube.com/watch?v=atudEuJViuU · heat 85.88x (3402339 views) · breaking asked
- [14.0] OM box office collection Day 2: Dhanush-Mammootty film sees 14.9% drop, earns Rs 60 crore · 35 src (10 trusted)
- [13.0] Unakke Nizhalaanen - Video Song | Scene | Suriya | Nazriya| Naslen | Sushin Shyam | Jithu Madhavan · 1 src (1 trusted) · FIRST SOURCE Sony Music South 18:00 https://www.youtube.com/watch?v=7C6V0Eo6DrY · heat 16.47x (147240 views)
- [12.2] Love Bite - Trailer | Santhanam | Aparna Das | Selvin Raj Xavier | Foxn | AGS Entertainment · 2 src (2 trusted) · FIRST SOURCE Think Music India 18:03 https://www.youtube.com/watch?v=k1tnE89PaxA · heat 108.52x (773133 views)
- [12.0] பழம்​பெரும் நடிகை பி.எஸ்.சரோஜா காலமானார் · 36 src (6 trusted)
- [11.2] 'Scene' OTT release date confirmed: When and where to stream Suriya, Nazriya, and Naslen starrer · 26 src (3 trusted) · off-screen: people
- [11.0] Love Birds - Promo | Purushan | Sundar C | Vishal | Tamannaah Bhatia | Yogi Babu | Hiphop Tamizha · 1 src (1 trusted) · FIRST SOURCE Saregama Tamil 18:30 https://www.youtube.com/watch?v=5wTJGziVqZE · heat 83.63x (1378158 views)
- [11.0] Thagappan - Trailer | Jiiva | Rajisha Vijayan | Marshall Robinson | Ra.Venkat | Lark Studios · 1 src (1 trusted) · FIRST SOURCE Think Music India 16:30 https://www.youtube.com/watch?v=KueirYhyjBU · heat 71.9x (592750 views)
- What people like on @update.machi (14 days, middle heat): ott 14.2x (4), announced 6.7x (2), promo 2.6x (3), projects 0.3x (9), box office 0.1x (3), song 0.1x (3)

## Changes in force (newest first)
- #39 · 6 Dec 2026 · rule (every series) · the playbook still said "Endings that invite sends: Send this to your cinema friend" and listed the no-asks rule as "#34" (the nu
- #38 · 6 Dec 2026 · series (film-breakdown) · the last screen gave nothing to keep → the payoff screen carries a recap card: the named technique or real fact in 3 words or
- #37 · 1 Dec 2026 · rule (playbook) · v1 playbook (92 lines, mixed series, old lessons, rules Harish later replaced) → v2, one short section per series; removed: "music bo
- #36 · 1 Dec 2026 · rule (every series) · #20 "captions always carry #fyp #trending #viral #explorepage #reels" → fresh hashtags for each reel: 3 to 5, at least 2 about th
- #35 · 1 Dec 2026 · rule (every series) · songs named only on updates → every reel names a catchy, trending Tamil song from Instagram's list ("ig_audio") so it posts with 

## Open alerts
- 2026-12-10 17:34 IST: 1 reel(s) held for 2026-12-10
- 2026-12-10 17:32 IST: A reel is not in your voice
- 2026-12-10 17:07 IST: A reel is not in your voice
- 2026-12-10 16:44 IST: A note from the thinking run

## Money and limits
- Images ₹0 of ₹500 this month
- Runner minutes: 13571 used this month. No limit (the repository is public): plan the full day, reserves included, nothing held back for minutes.
- Storage: 12.75 GB of 30 GB

Plan forms: templates/<template>/plan_form.json · motion library: rules/motion.md · check: python -m engine.plancheck <file>
