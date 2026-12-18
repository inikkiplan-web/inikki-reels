# Brief · plan run · 2026-12-19 (written 2026-12-19 05:12 IST)

Switch: **run** · Phase: **live** · Respect mode: **off** · Approval: autopilot
Control Room settings copied to data/control/: switch.json, overrides.yaml, feedback.jsonl, commands.jsonl

## To do
1. Plan 5 reel(s) for 2026-12-19 at the slots below, and NO reserves (Harish turned reserves off in the Control Room). Save each to plans/2026-12-19/<reel_id>.json and check it with: python -m engine.plancheck <file>.

## Harish's standing rules (set in the Control Room; follow them in every plan, AGENT.md 8.4)
- every series: Every reel names a catchy, trending Tamil song from Instagram's list in the brief ("ig_audio"), so it posts with a credited song. Never film music inside the file: only our own free tracks. On updates the song is the hook: pick the catchiest one that fits. (2026-12-01)
- every series: Legible and readable at reading pace (Harish, 1 Dec): every text line, number and scoreboard is big and simple enough to read at a glance on a phone; each screen stays up for about 1.2 s plus 3.5 words a second; one idea per screen; few things moving at once; no fast flashing or busy motion behind t (2026-12-01)
- every series: Reel pace (Harish, 11 Dec): every reel is spoken between 1x and 1.25x speed, fast enough to feel like a reel and pass information in quick bits, not slow storytelling. Our own voice and ElevenLabs speak at 1.15x. A reel outside 1x to 1.25x is held. (2026-12-11)
- film-breakdown: Make music sublte and less louder than the voiceover, make voice over more natural and paced for people to understand and loud and clear but don't compromise the music either make them play well together. (2026-11-13)
- film-breakdown: A reel may make several points, but each point must be clear, focused and worth the viewer's time, stated in plain words (e.g. 'In the film, Maara is an Air Force officer. In real life, Captain G.R. Gopinath was an Army officer.'), and the viewer must know what the reel is about from the hook. (2026-11-20)
- film-breakdown: Motion graphics are made fresh for each reel like the Joker and F1 samples, and each screen shows exactly what that line says; the visual must suit the subject (a person gets a person-style visual such as a portrait card with name and role, never axonometric grids or diagrams used just because they  (2026-11-20)
- film-breakdown: When naming the real person behind a character, introduce them simply with who they are (e.g. 'Bommi is based on Bhargavi, Gopinath's wife') so the name never feels strange. (2026-11-20)
- film-breakdown: The loop is seamless: the last spoken line flows straight into the hook with no extra bridging line, and a reel never ends on a dangling word like 'yenna'. (2026-11-20)
- film-breakdown: No word may be said twice in a row in the script or the ElevenLabs voice; listen back to the finished voice track and redo any line where a word repeats. (2026-11-20)
- Kept for paused series, back when the series is (not for today): breaking-news 1, movie-recommendations 1, movie-review 1.

## Today (use it in hooks and titles; AGENT.md 10.5)
Saturday 19 Dec 2026 · weekend binge, friends over
Coming up: Christmas (Fri 25 Dec)
Words that fit each slot's hour: 08:30 morning: TODAY / THIS WEEK · 11:00 morning: TODAY / THIS WEEK · 12:30 afternoon: TONIGHT / AFTER WORK · 15:30 afternoon: TONIGHT / AFTER WORK · 18:00 evening: TONIGHT
Title angles for today (fill {N} and {FILM}; a film in today's news makes the strongest tie-in): SATURDAY NIGHT: {N} FILMS | WEEKEND BINGE: {N} FILMS | LOVED {FILM}? WATCH THESE {N}

## Series settings changed in the Control Room (these win over the series file; AGENT.md 6.5)
- artwork-quote: per_day = 0
- film-breakdown: per_day = 5; slots = ["08:30", "11:00", "12:30", "15:30", "18:00"]
- movie-updates: per_day = 4; slots = ["08:30", "11:00", "12:30", "18:00"]
- trailer-breakdown: status = "live"

## Releases and reviews (knowledge/releases.yaml: every Tamil release in the next 8 weeks; AGENT.md 10.5)
Calendar: 13 film(s) in the next 21 days: Kannamoochi 12-21 (tentative), Coimbatore Mappillaii 12-24, Moonwalk 12-24, Raawadi 12-24, Thagappan 12-24, Avira 12-25 (tentative), Genie 12-25 (tentative), Achamillai Achamillai 12-31 (tentative), Reunion 12-31 (tentative), Slumdog: 33 Temple Road 12-31 (tentative), Thamizh Murugan 12-31 (tentative), Asareeri 01-01.
Date changes this week (recorded by code): 606: 2026-12-11 → 2026-12-18.

## What the channels we study teach (AGENT.md 10.3)
Breakdowns lead with one specific detail or a true story (AGENT.md 5.7). Patterns, in our words: lab/study/patterns.md. Their best recent shorts: data/study/channels.md. Never copy their wording or order; check any story in 2 trusted sources and credit the original interview.

## Breakdown designs used lately (the next breakdown names another kit in "design" and a different build; AGENT.md 5.8)
- 2026-12-18-breakdown-kannathil-muthamittal-short-story: kit forest · detail → character_card → chain → scene
- 2026-12-18-breakdown-iruvar-tamizhselvan-no: kit royal · scene → board → detail → spec_compare
- 2026-12-18-breakdown-gentleman-arjun-said-no: kit noir · board → scene → dialogue → spotlight_reveal
- 2026-12-18-breakdown-arunachalam-hundred-year-story: kit spotlight · scene → checklist → detail → timeline
- Cooling now (refused in the next breakdown): chain (used in 2026-12-18-breakdown-kannathil-muthamittal-short-story)
- Hero visual drawn for the film: scene (the scene builder, templates/README.md), or board, climb, track, layers, detail.
- Motion library (templates/stage/library.json): use "finish": "print" (the last one was bold). Fresh graphics by story job: hook → keyword, numbers → percent_ring, comparison → bar_compare, cast → cast_lineup, time → then_now, quotes → line_highlight, reveal → twist_flip, place → location_pin, chapter → chapter_card, ending → payoff_stamp, process → checklist, tension → heartbeat. Resting: character_card, spec_compare.
- Music played by breakdowns in the last 7 days (refused): lib_inikki_original_night_pulse, the_story, own_noir_hidden, own_mass_swagger, lib_inikki_original_rise, inikki_night_pulse, own_noir_night, own_classic_nostalgia, inikki_rise, own_epic_king, own_folk_village, own_noir_short, own_grand_short, own_classic_short, own_folk_raw_short, own_mass_countdown, own_epic_short, own_grand_pulse, own_classic_romance, own_folk_gang, own_mass_villain, own_folk_revenge, own_noir_case, own_mass_rise, own_grand_rain, own_classic_friends, own_classic_amma, own_grand_desert, own_grand_sacrifice, own_epic_underdog, own_mass_kuthu_twist, own_epic_space, own_noir_mind, own_epic_reveal, own_folk_streets, own_grand_legend, own_epic_chase, own_noir_twist, own_grand_destiny, own_folk_soil
- Fresh music for breakdowns (track · from): tension: own_epic_war (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s) | emotional: own_classic_legacy (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s) | confident: own_noir_heist (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s) | upbeat: own_mass_entry (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s), own_mass_boxoffice (from 0 · hook 0s build 5s turn 28s payoff 34s loop 63s)
- Our own scores (AGENT.md 5.4): one track for the whole reel, from 0; the title lands on its hook, the turn screen on its 'turn' time, the payoff line on its 'payoff' time, and the reel ends in its 'loop'.

## Breakdown films already done (engine/history.py; the plan check refuses a repeat)
- Breakdown films already done (88; the plan check refuses them again, except a declared part 2/3 within a week): 96, Aadukalam, Aaranya Kaandam, Amaran, Anbe Sivam, Aramm, Arikomban, Asuran, Avengers: Endgame, Baashha, Chandramukhi, Demonte Colony, Dhruva Natchathiram, Enthiran, F1, Gentleman, Iravin Nizhal, Jai Bhim, Jailer, Jigarthanda, John Doe, Joker, Kaaka Muttai, Kabali, Kadaisi Vivasayi, Kadhalukku Mariyadhai, Kaithi, Kannathil Muthamittal, Karnan, Kumki, Leo, Love Bite, Love Today, Lubber Pandhu, Maaveeran, Madras, Madrasapattinam, Maharaja, Mandela, Mannan, Master, Memento, Mission: Impossible – Fallout, Moonwalk, Mr. Bhaarath, Muthu, Naduvula Konjam Pakkatha Kaanom, Navoria, Nayakan, Nizhal, Parasite, Pariyerum Perumal, Parking, Peranbu, Petta, Pizza, Ponniyin Selvan, Pudhupettai, Raawadi, Ratsasan, Sarpatta Parambarai, Scene, Se7en, Soodhu Kavvum, Soorarai Pottru, Super Deluxe, Taxi Driver, Thagappan, Thalapathi, Thani Oruvan, The Prestige, The Shawshank Redemption, Theeran Adhigaaram Ondru, Thiruchitrambalam, Thiruvilaiyadal, Thupparivaalan, Train, Vada Chennai, Velaikkaran, Vettaiyaadu Vilaiyaadu, Viduthalai, Vikram, Vikram Vedha, Vip, Virumaandi, Visaranai, Vishwaroopam, Whiplash

## Music (1 Dec): film music, songs AND background scores, got the page flagged as not original. Only tracks marked free to use go in the file: inikki_night_pulse, inikki_rise, lib_inikki_original_night_pulse, lib_inikki_original_rise, own_classic_amma, own_classic_friends, own_classic_legacy, own_classic_nostalgia, own_classic_romance, own_classic_short, own_epic_chase, own_epic_king, own_epic_reveal, own_epic_short, own_epic_space, own_epic_underdog, own_epic_war, own_folk_gang, own_folk_raw_short, own_folk_revenge, own_folk_soil, own_folk_streets, own_folk_village, own_grand_desert, own_grand_destiny, own_grand_legend, own_grand_pulse, own_grand_rain, own_grand_sacrifice, own_grand_short, own_mass_boxoffice, own_mass_countdown, own_mass_entry, own_mass_kuthu_twist, own_mass_rise, own_mass_swagger, own_mass_villain, own_noir_case, own_noir_heist, own_noir_hidden, own_noir_mind, own_noir_night, own_noir_short, own_noir_twist. No Instagram songs from 8 Dec (Harish, 7 Dec): see Covers below.

## Covers: none today. Every series posting today plays only our own scores (music.own_library, 9 Dec); covers come back with the other series.

## Today's slots (2026-12-19)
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
- A Knight Of The Seven Kingdoms: date (‘A Knight Of The Seven Kingdoms’ season 2: ‘Game of Thrones’ prequel sets releas)

## New trailers in the library (last 3 days)
- WISH (trailer, grid: clip-library/sheets/WISH - trailer [oyRxxpD3yNw].jpg)
- Happy Birthday (trailer, grid: clip-library/sheets/Happy Birthday - trailer [oh1m0EJI8NI].jpg)
- Asareeri (trailer, grid: clip-library/sheets/Asareeri - trailer [c55ZgaREpE8].jpg)
Extras are OFF (Control Room): plan no flex reels (no trailer-breakdown, movie-review or artwork-quote) today.

## Yesterday's numbers (per reach; colour against the series median)
| reel | series | views | skip | watch | share | follow |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-18-breakdown-gentleman-arjun-said-no | film-breakdown | 1403 | 40.5% green | 42.7% green | 0.0% grey | - grey |
| 2026-12-18-breakdown-kannathil-muthamittal-short-story | film-breakdown | 178 | 65.0% red | 21.3% red | 0.0% grey | - grey |

## Breakdown scout (2026-12-18; by code: pick from here, best first. Loved films lead; a less-known film only as marked, its hook opening on the loved name; a newer film, at most 1, names itself and needs Gold 90)
- [round_year] Mouna Ragam: 40 years old this year (1986); a loved film
- [loved_pick] Kaththi: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [loved_pick] Good Bad Ugly: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [loved_pick] Dasavathaaram: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [loved_pick] Angadi Theru: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [loved_pick] Agni Natchathiram: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [loved_pick] Siva Manasula Sakthi: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [loved_pick] Vazhakku Enn 18/9: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film
- [new_release] Arivu: in theatres 7 days ago; a newer film: name it in the hook with one plain surprise (Train padathula, oru nija train-e illa); set gold.now to its date; made only at Gold 90
- [loved_pick] Mankatha: a loved film with no breakdown yet; the film is not the topic: find a surprise that flips what fans hold dear in it (its star, character, scene, song or line: gold.stake), or take the next film; flag risk 30: rare frames only, never the star's iconic moment
- Left out, nothing our audience knows in them (never pick): 606, Deluxe, Dhruva Natchathiram: Chapter One - Yuddha Kaandam, Kannamoochi, Vettri Payanam, Rakkayie, Gurukulam, Coimbatore Mappillaii

## Breakdown scores (by code; forecast off by 6.9 points on 73 reels)
- 2026-12-18-breakdown-kannathil-muthamittal-short-story: 21/100 (hook 35, retention 21, payoff 0); 21% watched, predicted 35%
- 2026-12-18-breakdown-gentleman-arjun-said-no: 61/100 (hook 60, retention 99, payoff 2); 43% watched, predicted 37%
- 2026-12-17-breakdown-vishwaroopam-first-plan: 59/100 (hook 56, retention 97, payoff 1); 42% watched, predicted 38%
- Working: topic type 'trending again': score 58 against 38 on average, 44% watched, 3 reels (e.g. 2026-12-18-breakdown-gentleman-arjun-said-no, 2026-12-14-breakdown-mannan-one-story-six-languages)
- Working: hook style 'number': score 55 against 38 on average, 42% watched, 3 reels (e.g. 2026-12-14-breakdown-mannan-one-story-six-languages, 2026-12-11-breakdown-dhruva-natchathiram-since-2017)
- Not working: topic type 'real story': score 28 against 38 on average, 22% watched, 4 reels (e.g. 2026-12-07-breakdown-demonte-colony-the-street-is-real, 2026-12-05-breakdown-visaranai-the-lockup-was-real)
- Not working: topic type 'screenplay': score 28 against 38 on average, 18% watched, 12 reels (e.g. 2026-12-02-breakdown-asuran-novel-first, 2026-12-01-breakdown-super-deluxe-four-writers)
- Try next: Untried hook style: 'known bridge' on 1 reel in 5 (v3.test).
- Try next: Too early to say (under 3 reels): topic type 'casting', topic type 'what almost was', topic type 'hidden source', topic type 'anniversary', topic type 'ott drop', topic type 'birthday'.

## News now: hot and important first (no AI; rank = importance + heat; heat = how fast people like it against the page's usual; FIRST SOURCE = the official upload, its own proof). Movie updates pick from the top (AGENT.md 10.2)
- [20.0] Irandu Vaanam - Official Trailer | Vishnu Vishal | Mamitha Baiju | Ramkumar | Dhibu Ninan Thomas · 7 src (2 trusted) · FIRST SOURCE Saregama Tamil 19:00 https://www.youtube.com/watch?v=elf-RA_WuOM · heat 142.16x (2569072 views)
- [13.0] 🟠Live: #IranduVaanam Audio & Trailer Launch Event | Vishnu Vishal | Mamitha Baiju | SJF · 1 src (1 trusted) · FIRST SOURCE Sathya Jyothi Films 16:44 https://www.youtube.com/watch?v=mvaROSIkOC8 · heat 8.68x (38256 views)
- [12.0] பழம்​பெரும் நடிகை பி.எஸ்.சரோஜா காலமானார் · 39 src (6 trusted)
- [11.2] 'Scene' OTT release date confirmed: When and where to stream Suriya, Nazriya, and Naslen starrer · 27 src (3 trusted) · off-screen: deals
- [11.2] ‘O.M: Operation Mole’ OTT release date confirmed: Here's when and where to watch Dhanush, Mammootty, · 8 src (1 trusted)
- [11.0] Thanga Sela - Video with Lyrics | Kaala | Rajinikanth | Pa Ranjith | Santhosh Narayanan | Dhanush · 1 src (1 trusted) · FIRST SOURCE Wunderbar Films 17:00 https://www.youtube.com/watch?v=cq6zuO2MEmA · heat 4.45x (14017 views)
- [11.0] Navoria - Official Trailer | Vemal | Ann Sheetal | Chimbudeven | D. Imman · 1 src (1 trusted) · FIRST SOURCE Saregama Tamil 17:00 https://www.youtube.com/watch?v=C8BQJeeFlxw · heat 28.33x (182126 views)
- [11.0] Shakkalaka Baby - 8K Video Song | ஷகாலக்க பேபி | Mudhalvan | Arjun | Shankar | A.R.Rahman | Ayngaran · 1 src (1 trusted) · FIRST SOURCE Ayngaran Music 18:00 https://www.youtube.com/watch?v=O8kcusL9iAk · heat 6.63x (8846 views)
- What people like on @update.machi (14 days, middle heat): ott 14.2x (3), projects 0.1x (6)

## Changes in force (newest first)
- #45 · 14 Dec 2026 · series (film-breakdown) · hooks named the film or opened on a riddle, scripts read like fact lists → hooks.md: a loved film opens on its name or star;
- #44 · 13 Dec 2026 · series (film-breakdown) · Breakdowns v3 weekly: no new thing under test → v3.test = topic type "hidden_detail" (one small detail inside a film people 
- #43 · 13 Dec 2026 · series (film-breakdown) · any topic type allowed → drop topic type "screenplay" (how a script is built, told as a technique): a breakdown leads with a
- #42 · 13 Dec 2026 · series (film-breakdown) · #30 (the 1/2/3 choice on the last screen) marked REVERT by the week table → nothing left to remove: it was already retired o
- #41 · 13 Dec 2026 · series (film-breakdown) · #31 "at least 4 of 5 breakdowns on Tamil films" and #33 "the bank follows #31" → removed from the playbook (auto-revert) · w

## Open alerts
- 2026-12-18 16:42 IST: The sync job did not finish
- 2026-12-18 16:42 IST: A note from the thinking run
- 2026-12-18 06:49 IST: 4 reel(s) held for 2026-12-18
- 2026-12-18 06:00 IST: A note from the thinking run
- 2026-12-17 16:39 IST: A note from the thinking run

## Money and limits
- Images ₹0 of ₹500 this month
- Runner minutes: 30473 used this month. No limit (the repository is public): plan the full day, reserves included, nothing held back for minutes.
- Storage: 13.13 GB of 30 GB

Plan forms: templates/<template>/plan_form.json · motion library: rules/motion.md · check: python -m engine.plancheck <file>
