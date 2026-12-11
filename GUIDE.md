# iNiKKi Reels · Your guide

How to run the agent without reading code. Short answers first; open a section for the details.
Last updated 11 Dec 2026. The full design is `AGENT.md`. The guide before this rewrite is kept in `archive/GUIDE-2026-12-10.md`.

## 1. Start here

**Nothing needs you on a normal day.** The agent plans, makes and posts the reels by itself. You look, approve and steer when you want to.

| Part | What it is | What it does |
| --- | --- | --- |
| **Brain** | Claude, on a clock | Thinks: picks topics, writes each reel's plan, learns from the numbers. Writes only small text files. |
| **Engine** | GitHub, on a clock | Does: makes the reels, posts them, pulls the numbers, cleans up. Holds the keys. |
| **Drive** | Your folder "iNiKKi Reels" | The meeting point: finished reels, your settings, the status file. |
| **You** | The Control Room | Look, preview, steer. |

**Your three places, and when to use each:**

| Place | Use it for | Token cost |
| --- | --- | --- |
| **Control Room page** (in your Claude artifacts; the link is in your Control Room project) | Looking and pressing buttons | **None** |
| **Control Room chat** (your Claude project) | Anything that needs words: a new hook together, a question, a decision | Small |
| **Workshop** (a Claude Code session on `inikki-reels`) | Changing the machine itself: a new look, the schedule, a new feature | Larger, and rare |

**Rule of thumb:** buttons first. Chat when you need words. Workshop when you want the machine changed.

**How a button works:** the page drops one small note into Drive (`control/inbox`). The Engine picks it up at the start of its next job and writes back what happened. The page shows "Sent, applied at …" until then, and the result appears under Setup → Your last actions. By day the wait is at most about 2.5 hours. **Hold and Sleep always count before the next post.** To apply at once, use the ready prompt "Apply now" (section 13).

## 2. The page in one minute

The page has five tabs at the bottom (at the top on a computer) and the **master switch** in the header.

| Tab | What you find there |
| --- | --- |
| **Today** | The master switch, the next run with a countdown, **Needs you** (every notice, sorted: needs you now, your call today, for your info), today's reels with their buttons, back-up reels, the briefing (digest, calendar, news), and a box to suggest a topic |
| **Schedule** | What runs next and when, tomorrow's slots, reviews, the release calendar |
| **Results** | **Insights** (what works and a short "do next" list), **Breakdowns** (scores, forecast, where people leave, upload a retention graph), **Numbers** (followers and each reel's numbers) |
| **Series** | Every series, its 7 blocks, rules for every series, and Add a series |
| **Setup** | Phase, switches, **Reels per day**, and More: Manual work, Usage and limits, Your last actions (with Undo), Health, YouTube sources and songs, this Guide |

**The master switch** (tap the coloured pill at the top, or use Today):
- **Run:** reels are made and post at their times.
- **Hold posts:** reels are still made; nothing posts until you press **Post now** on a reel. This is how you approve each reel yourself.
- **Sleep:** nothing is made or posted until you switch back to Run. **In an emergency, press Sleep.**

Run and Hold posts ask you first. Sleep counts at once.

**Every question opens from the bottom of the screen** (change words, rate a reel, skip, post now). Cancel, tap outside or press Esc to close it. Buttons that cannot be undone are red and always ask first. A reel shows at most three buttons; **More…** opens the rest. Each button keeps the same picture and colour on every page: green **Post now**, orange **Hold**, red **Skip**, pink **Love it**, blue **Watch**. A reel's state is a coloured word too: green Posted, blue Ready, orange Held or Waits for you, red Failed.

## 3. Your day (India time)

| Time | Who | What happens |
| --- | --- | --- |
| 04:01 | Engine | Health check: keys, credit, storage, voice |
| 04:52 | Engine | Fetches new trailers |
| 05:12 | Engine | Writes the one-page brief for the Brain (yesterday's numbers, your rules, your ideas) |
| **05:37** | **Brain** | **Plan run:** plans the day's reels and the reserves |
| about 05:50 | Engine | Checks the plans and makes the reels (06:42 is the safety net) |
| 08:30, 12:30, 15:30, 18:00, 20:00, 21:30 | Engine | Posts the reel for that slot (the job starts 12 minutes early). 11:00 and 17:00 are flex slots for trailers, reviews and breaking news. |
| 2 hours after each post | Engine | First numbers |
| 16:12 → **16:37** | Engine → **Brain** | Brief, then the **Refresh run:** news check, evening refresh, one breakdown for the bank, your feedback applied, the daily digest |
| 17:22 | Engine | Makes anything new from the Refresh run |
| 23:05 | Engine | Cloud fetch: trailers, shorts and songs from YouTube |
| 23:40 | Engine | Nightly: all numbers, the dashboard sheet, clean-up |

**Your moments, if you want them:**
- **Morning, after about 07:00:** today's reels are made. Watch them on Today. Change words, hold or skip before the first slot.
- **Evening, after 17:00:** read "Today in short" on Today.
- **Any time:** the master switch.

**What keeps time:** GitHub's own timer runs hours late, so a free GitHub "metronome" job starts each post, brief and nightly job at its minute. It uses no Claude.

**If a run is missed** (your Claude usage ran out, or a session did not start): every hour from 07:37 to 22:37 a quick check that uses no AI starts the missed run, and a Breaking run when the news watch found strong news. A late Plan run moves its reels to the post times still open; what does not fit waits in the bank, except news that would be stale. Weekly catches up until Tuesday, Monthly until the 3rd.

## 4. On the page: I want to…

| I want to… | On the page | Or say in the chat |
| --- | --- | --- |
| See how today stands | **Today** | `status` |
| Watch a reel before it posts | Today → the reel → **Watch** | `preview 2` |
| See what runs next | The countdown on Today, and **Schedule** | `next` |
| See tomorrow's slots | **Schedule** → Tomorrow | `tomorrow` |
| See numbers and what they mean | **Results** | `numbers` · `insights` |
| Stop everything now | Master switch → **Sleep** | `stop everything` |
| Keep making reels but post nothing | Master switch → **Hold posts** | `hold posts` |
| Start again | Master switch → **Run** | `resume` |
| Hold one reel | the reel → **Hold** | `hold 2` |
| Drop one reel | the reel → **Skip** | `skip 2` |
| Post one reel now | the reel → **Post now** | `post 2 now` |
| Change a hook or caption before it posts | the reel → **Change words** | `change the hook on 2 to …` |
| Make a better version of a posted reel | the reel → More… → **New version** | `new version of 1 with the hook …` |
| Rate a reel | the reel → **Love it** or **Not good**, tap the reasons | `feedback on 1: hook slow` |
| Suggest a topic | Today → **Suggest a topic** | `cover this: …` |
| Set a habit for one series | Series → the series → Rules → **Add rule** | `rule for watch this next: …` |
| Set a habit for every series | Series → **Rules for every series** | `rule for every series: …` |
| Pause or resume a series | Series → **Pause / Resume** | `pause guess the movie` |
| Change how many reels each series posts, and when | Setup → **Reels per day**: tap a number, pick each time, **Save** | `2 movie updates a day, no extras` |
| Change a switch (voice, saver mode, breaking news…) | Setup → **Switches**: one tap | `saver mode on` |
| Go live or back to rehearsal | Setup → **Phase** (asks first) | `rehearsal` |
| See costs, limits and voice credits | Setup → **Usage and limits** | `money` |
| Take something back | Setup → **Your last actions** → **Undo** | `undo` |
| Clear a notice | Today → the notice → **✕**, or **Clear notices** | `clear alerts` |
| See failed runs | Setup → **Health** | `alerts` |

## 5. Fix or improve a reel

Ask two questions: **one reel or every reel?** and **has it posted?**

| Situation | Use | Counts from |
| --- | --- | --- |
| One reel, **not posted yet** | **Change words.** The Engine swaps the words, checks them, makes the reel again, and you watch it. It cannot post half-changed. | About 10 minutes after the next Engine job |
| One reel, **already posted** | **Not good** and a reason. Instagram cannot swap a posted video, so this teaches the next reels. Add **New version** only if you want it re-posted. | The next Plan run |
| **Every reel of a series** | A **rule**: one sentence, kept until you remove it | The next Plan run (05:37) |
| **The look itself** (layout, animation, a stronger picture) | The **Workshop**, ready prompt "Change a look" | When the build is merged |

**How feedback is used:** **Not good** becomes a soft rule tried on the next 5 reels; if the numbers disagree, you see both and choose. **Love it** becomes an example for the series. A rule you write applies from the next Plan run and is never undone by numbers. The same note three times becomes a hard rule at once.

**Worked example: the "Loved Jailer 2? Watch these 4" hook felt weak, and it has posted.**
1. The reel → **Not good** → **Hook slow**.
2. Series → Watch This Next → Rules → **Add rule**: *"Open with a promise and a number, then who it is for: 4 FILMS TO WATCH TONIGHT / IF YOU LOVED JAILER 2. Never open with a question about the last film."*
3. Optional: the reel → More… → **New version** → type the new hook. It waits on Today; watch it, press **Post now**, and delete the old one in the Instagram app if you want only one.
4. Check it worked: Results → Insights, the skip rate of the next 5 Watch This Next reels.

**Writing a good rule:** say what to do, give one example in capitals, say what to avoid. One sentence beats three.

**Previews:** today's reels have **Watch** from about 07:00. To look at every reel first, switch to **Hold posts** and press **Post now** on each one you approve. Tomorrow's slots are on Schedule; the topics are chosen at 05:37, so send an idea or a rule before 05:00 to steer them.

## 6. Series

A series is one settings card. Every series is the same **7 blocks**: Basics → Structure → Visuals → Voice → Music → Caption and hashtags → Rules. Open a series on the Series tab to see them.

| I want to… | How (Series tab) |
| --- | --- |
| Pause or resume | **Pause / Resume** |
| Change anything about it | Open it → open a block → **Edit** → **Save** |
| Add, reorder or remove sections | Structure → Edit → **＋ ↑ ↓ ✕** → Save |
| Change its voice | Voice → Edit: provider, voice, speed |
| Change hashtags or caption style | Caption and hashtags → Edit |
| Test it | **Make a test reel**: its reference reel, made with today's settings, lands in Drive `rehearsal/tests`. Never posted. |
| Improve it with sample reels | **Train with samples**: a link and one line on what to learn. The Sunday run studies them. Or copy the training prompt and train it now in a Workshop chat. |
| Add a new series | **Add a series**: a few short steps, or start from a copy. It starts as a **draft**: one reel every other day lands in Drive for you to watch; nothing posts until you press **Move to trial**. |
| Move it forward | **Move to trial** → **Make it live** |
| Retire one | **Retire** (asks first; its history is kept; Undo brings it back) |
| A brand-new look | Workshop, ready prompt "Add a series" |

A change you made shows a small gold dot until it is undone. All of this costs no tokens and counts from the next Plan run.

**Life of a series:** pitch → draft → trial (2 weeks, Trial Reels) → live → reworked or retired. Every second Sunday the agent pitches up to 3 new series with evidence and cost.

## 7. Setup, switches and limits

- **Phase:** Live posts; Rehearsal makes every reel and posts nothing. Both ask first.
- **Reels per day:** how many reels each series makes and at what times, extras on or off (extras post only on days their news lands), and how many back-up reels are made each morning. Nothing changes until you press **Save**; one Undo brings all of it back.
- **Switches:** main voice (ElevenLabs, with Microsoft always as the backup), which voice, voice quality and speed, breaking news, calendar awareness, a different design for every breakdown, saver mode, approval, away mode. One tap each; each can be undone.
- **Usage and limits:** GitHub runner minutes (free while the repository is public), ElevenLabs credits and how many reels they still cover, AI pictures (capped each month), Drive storage (capped), and the two times of day to keep Claude free for the runs.
- **Every reel is a Trial Reel:** shown to non-followers first; Instagram shares it with your followers when non-followers like it. Instagram allows about 5 a day, so the rest post normally. If Instagram refuses a Trial Reel several times, it posts as a normal reel in the same slot, with a notice.
- **To approve each reel yourself:** use **Hold posts** on the master switch, then **Post now** on each reel.

## 8. The week and the month

| When | Run | What it does | What you do |
| --- | --- | --- | --- |
| **Sunday 22:37** | Weekly | Compares each series with its own 14-day middle value. Undoes any change that cost 20% or more. At most 3 rule changes per series, one test each. Every second week, up to 3 new series pitches. Writes the weekly report. | Read the report on Monday. Undo what you disagree with. Answer its one question, if it has one. |
| **1st, 23:07** | Monthly | Pace toward 1,000 followers, the mix of series, competitors, costs, storage. Offers at most 3 decisions. | Tap your answers. |

**The agent changes alone:** hook styles, story shapes, lengths, music moods, caption wording, hashtags, post times by up to an hour.
**It only proposes:** brand, niche, safety rules, budgets, daily volume, pausing or adding a series.
**Guard rails:** no rule changes until 10 reels are measured over 14 days; one thing changed per test; a change that hurts is undone by itself.

**Results → Insights** (worked out by code, no tokens) says which series earn their slot, which hour works, which first frames lose people, and gives a short "do next" list. **Apply** sets up the change in Reels per day for you to check and Save; **Send to the agent** passes a line to the next run. With fewer than 10 measured reels, every line is an early signal.

## 9. What the agent does by itself

**News within minutes.** The Engine reads the studios' and music labels' own YouTube channels and Instagram accounts every 20 minutes from 5 AM to midnight. A new trailer, teaser, first look or release date of a big Tamil film starts the Breaking run within the hour, up to 3 a day. Off-screen industry news (deals, OTT rights, a star's next film) is its own list; never gossip, never politics.

**Post what people already like.** Every story gets a "heat": how fast people like it compared with that page's usual. The hottest important stories are picked first. Results → Insights → Fast pages study shows what people like most.

**Music.** Movie updates get the film's own trending song from Instagram, attached when posted (no copyright flag). Voiced breakdowns keep our own library music. Film songs are never baked into the video.

**Reviews and the release calendar.** Every release gets a **Quick Review** on release day at 17:00, and a **Trusted Review** 1 to 4 days later once your 3 trusted reviewers are in (Baradwaj Rangan, Prashanth Rangaswamy, Sudhir Srinivasan). Each shows stars out of 5 and **GO** (3.5 and above), **WAIT** (2.5 to 3.4) or **SKIP**, worked out by code from the reviews. The calendar covers the next 8 weeks and is checked daily; a moved date is marked on Schedule. To change the reviewers, ask the Workshop (`niches/tamil-cinema/knowledge/critics.yaml`).

**Breakdowns.** About 50 seconds or more. A strong hook, one clear point told in the order that suits the film, then a loop back to the start. Every fact names its source. A visual is made for each film. No film is broken down twice, and no two breakdowns in a row feel the same (music, main picture, closing line, angle). Years and dates are said in Tamil. Results → Breakdowns shows each one's score, the forecast against what happened, and where viewers leave.

**Picture checks on every reel:** the cover is not blank, dark or blurred; faces stay inside every crop; ₹ only on money. What the Engine fixed by itself is in the reel's notes.

**Fresh first.** Today's reels post first. A reserve or a bank reel posts only when today's reel for that slot could not be made.

**The channel study.** Every night the Engine reads the newest shorts of the channels in the niche file, for free; the Weekly run writes what works, in our own words, to `lab/study/patterns.md`. We never copy their videos or words.

**YouTube Shorts.** Every reel that posts on Instagram also goes to your YouTube channel, private until Google approves the audit form.

## 10. Manual work and the laptop run

**Cloud first.** Every night at 11:05 PM the cloud downloads the trailers, older trailers, shorts to study and trending songs itself. Setup → Manual work shows a job, with a badge on Setup, **only when the cloud has failed 3 nights in a row** and something still waits. Nothing stops while you wait: reels use YouTube frames and library music meanwhile.

**The cloud needs one thing, once: a YouTube sign-in (10 minutes).**
1. Make a spare Google account (never your main one: YouTube may block an account used this way).
2. Open a **private (incognito) window**, sign in to youtube.com with it, then open `youtube.com/robots.txt`.
3. With the Chrome extension "Get cookies.txt LOCALLY" (allowed in private windows), export the cookies.
4. Close the private window without signing out.
5. GitHub → the repository → Settings → Secrets and variables → Actions → New secret, name `YOUTUBE_COOKIES`, paste the whole file, Save. Delete the file from your computer.

The sign-in lasts weeks to months. When it stops, a notice says so: do the steps again. If YouTube says "This content isn't available" for every video, that account is flagged: make a new spare account. Instagram song links still need the laptop.

**The laptop run, only when a job appears.**
- **Set up once:** install Python from python.org/downloads, ticking "Add python.exe to PATH"; install Google Drive for desktop and sign in with the account that owns the iNiKKi Reels folder; make a folder **iNiKKi** on your Desktop; save `iNiKKi Laptop Run.bat` into it (the link and steps are on Setup → Manual work → "How to do the laptop run").
- **When a job appears:** plug in the laptop, double-click **iNiKKi Laptop Run**, keep the black window open (30 to 60 minutes). At the end it may ask for a trending song: type one or press Enter. With Drive for desktop the files go into Drive by themselves; otherwise drag the files in `for_drive` into Drive › iNiKKi Reels › from-laptop.
- Press **Mark as done** on the job. The Engine picks everything up at once.
- In the chat: `manual` shows the job; `done <job id>` marks it finished.

## 11. When something goes wrong

Every notice says what happened, what the system already did, and what you do (usually nothing). All notices sit in one list under **Needs you** on Today, in three groups: **Needs you now** (red), **Your call today** (orange) and **For your info** (blue, folded until you open it). The line at the top counts each group; tap a count to jump to it. Each notice is one line with one button; tap it to read the rest. ✓ marks one as read; **Mark all read** clears the info group. The red or orange number on the Today tab is how many need you.

| You see | It means | You do |
| --- | --- | --- |
| "A reel was held" | It failed the plan check or the inspection. A reserve or a bank reel takes its slot. | Nothing. **Make again** if you want that exact reel. |
| "A reel could not be posted" | Instagram refused. The slot was skipped. | Nothing, unless it repeats: then the Instagram key needs a look (Workshop). |
| "Runs failed in the last 24 hours" | A job stopped. The next run starts fresh. | Nothing, unless it repeats. Setup → Health has the log. |
| "A change you asked for was not made" | Your new words failed the check (too long, or the wrong number of lines). | Try again with shorter words. |
| "Health check: … need a look" | A key, credit or limit needs attention. It names which. | Follow the one line it gives. |
| "Respect mode is on" | Sad news was reported by two trusted sources. Only fitting reels post today. | Nothing. Say `respect mode off` if it is wrong. |
| "This is a copy from … ago" | The page cannot see new files, or no Engine job ran. | If GitHub → Actions shows jobs running: Claude → Settings → Connectors → Google Drive, sign in with the account that owns the folder. Else ask the Workshop to "check the clock". |

**Emergency:** press **Sleep**. Nothing is made or posted until you switch back to **Run**.

### Security (the repository is public)
Anyone can read the files and the job logs. Nobody else can change anything, start a job, or see a key. The Engine masks keys and your email before it prints or saves anything, takes commands only from your own Drive account, and checks around once a day (04:01).

| You see | It means | You do |
| --- | --- | --- |
| "Security: a command came from an account that is not yours" | Someone else put a file in the inbox. It was refused. Posting is on hold. | Drive → iNiKKi Reels → Share: remove anyone you do not know. Then **Run**. |
| "Security: a Drive folder was open to anyone with the link" | The Engine closed it again. | If you did not open it: change your Google password. |
| "Security: a job was started by someone who is not you" | Someone else used your GitHub account. Posting is on hold. | "If someone gets in", below. |
| "Security: a key may be visible in the repository" | A file holds something shaped like a key. | "If a key leaks", below. |
| "Security: a post appeared that the Engine did not make" | Something is on the page that the Engine did not publish. | If it was you: nothing. If not: "If a key leaks", for Instagram. |
| "Security: voice credits were used outside the Engine" | ElevenLabs credits went down more than the Engine used. | If it was you or a test: nothing. If not: make a new ElevenLabs key. |

**Two GitHub settings to keep on.** Settings → Emails: "Keep my email addresses private" and "Block command line pushes that expose my email". The repository's Settings → Rules → Rulesets: a rule for `main` that blocks force pushes and deletion.

**If a key leaks (5 minutes).**
1. Make a new key on that service's own site and delete the old one there (the list of sites is in AGENT.md 21.4; for Instagram, change your password first).
2. GitHub → Settings → Secrets and variables → Actions → click the secret → **Update**.
3. Switch back to **Run** if posting was on hold. The old key is dead the moment you delete it.

**If someone gets in to GitHub.**
1. Press **Sleep**.
2. GitHub → Settings → Password: change it. Settings → Sessions: sign out everything else. Settings → Applications: remove anything you do not know.
3. Replace every key (see "If a key leaks"), because a job could have read them.
4. Press **Run**.

### A free clock, if you want one (10 minutes, once)
A free outside pinger can start the jobs with no tokens:
1. GitHub: Settings → Developer settings → Fine-grained tokens → a new token for `inikki-reels` only, permission **Actions: Read and write**.
2. On cron-job.org (free): one job per line of the clock table in `runs/README.md`. Each sends a POST to `https://api.github.com/repos/inikkiplan-web/inikki-reels/actions/workflows/<workflow>.yml/dispatches` with the header `Authorization: Bearer <your token>` and the body `{"ref":"main"}` (for a daily job: `{"ref":"main","inputs":{"job":"brief-plan"}}`).
3. Tell a Workshop session "the outside clock is set up".
Or ask the Workshop: "walk me through the free clock, one step at a time."

## 12. Tokens, files and clean-up

**Keep tokens low:**
1. **Page first.** Looking and pressing cost nothing there.
2. **Short words in the chat:** `status`, `next`, `hold 2`. The chat answers from one small file.
3. **One topic per chat.** Long chats cost more with every message.
4. **Upload only this guide to the Control Room project**, never `AGENT.md`.
5. **Workshop:** one task per session, starting with "Use the workshop skill."
6. **Keep your Claude account lean:** every new session loads every plugin and connector you have on (about 60,000 tokens). The agent needs only GitHub, Google Drive and the Claude Code session tools.
7. **Thinking runs:** Plan and Refresh use Opus at medium effort; Weekly and Monthly at high. Say `plan on opus high` in the chat for more care, `plan on opus medium` to go back.
8. **A chat manager tidies your chats every night at 03:17.** It archives finished thinking runs, old helper chats and your own chats finished 2+ days ago (7 if they wait on you). It never deletes, and never touches THE CONTROL ROOM or "Movie review reels improvements". To keep another chat, add its title to `runs/renew/chats.json`.

**Where things live:** GitHub `inikki-reels` holds settings, plans, rules, numbers and this guide (text only). Drive "iNiKKi Reels" holds the reels, pictures, music, status and your settings, capped at 30 GB (shared with anything else in that Google account). Instagram holds the posted reels.

**Deleted by itself every night at 23:40:** working files after 3 days; rehearsal reels after 14 days; finished reels after 30 days (14 when storage is tight), except the top 10% by views; the clip library above 10 GB and the picture library above 4 GB, oldest first; daily status files after 30 days. Plans are kept forever, packed monthly. "Deleted" means Drive's bin: you can restore for 30 days. **Never touched:** `reference-reels`, `meme-bank`, your music folder, `control`. A warning shows at 22 GB; at 26 GB the clean-up tightens by itself. You never need to delete anything by hand.

**The skills** (short cards that make repeat work cheap): `quiet-exit`, `daily-brief`, `plan-reel`, `score-reel`, `pick-clips`, `apply-feedback`, `weekly-learn`, `series-pitch`, `advisor-voice` for the thinking runs; `series-change` and `workshop` for the Workshop.

## 13. Ready prompts

### In the Control Room chat
Short is best: `status` · `next` · `tomorrow` · `numbers` · `money` · `alerts` · `series` · `preview 2` · `hold 2` · `skip 2` · `post 2 now` · `stop everything` · `resume`

- `change the hook on 2 to 4 FILMS TO WATCH TONIGHT / IF YOU LOVED JAILER 2`
- `new version of 1 with a stronger hook` (it offers three, you pick)
- `feedback on 1: hook slow, great style`
- `rule for watch this next: open with a promise and a number`
- `rule for every series: never start with a question`
- `pause guess the movie` · `resume guess the movie`
- `cover this: 5 one-night thrillers on Netflix`
- `post 5 a day` · `move the 21:30 slot to 22:00`
- `undo` · `clear alerts`

### In the Workshop (open a Claude Code session on `inikki-reels`, paste one)

**Apply now**
> Use the workshop skill. Apply my Control Room changes now: run the post workflow on main, then tell me what was applied.

**Add a series**
> Use the workshop skill and the series-change skill. Add a new series: [name]. Idea: [one or two sentences]. It should post [how often, which slot]. Closest existing series: [name]. Start it as a trial. Show me its settings card and one sample plan before merging.

**Replace a series**
> Use the workshop skill and the series-change skill. Replace [old series] with [new series idea] in the same slot. Keep the old one's history. Show me the new settings card before merging.

**Retire a series**
> Use the workshop skill and the series-change skill. Retire [series]. Tell me what fills its slot.

**Change a look**
> Use the workshop skill. In the [Poster Wall] look, make the title screen stronger: [one striking full-screen still behind the hook instead of the four-poster grid; hook in two lines, the number largest]. Re-render the reference reel and show me before and after frames. Do not change the other looks.

**Change a run**
> Use the workshop skill. Change the [Plan] run card so that [what you want]. Show me the before and after lines.

**Check the clock**
> Use the workshop skill. Check that the Engine's jobs ran on time in the last 24 hours (posts at their slots, both briefs, the nightly job) and that the thinking runs started. Say whether GitHub's own timer is still late. List anything that did not run and fix what you can.

**Renew the clock** (every few weeks)
> Use the workshop skill. Make a new clock chat from the rules in runs/README.md, move the clock tasks to it, and switch the old ones off.

**Measure thinking cost**
> Use the workshop skill. Read the usage of the last Plan, Refresh and Weekly sessions (tag inikki-brain), work out tokens and cost per reel, write one line to data/notes/usage.json for the panel, and tell me the numbers in a small table.

**Self-test the thinking runs**
> Use the workshop skill. Fire "RUN selftest" at the dispatcher and tell me whether the note reached main.

**Monthly tidy**
> Use the workshop skill. Tidy up: list branches older than a week, open pull requests, old test files in Drive rehearsal/, and sessions tagged inikki-brain that are not archived. Tell me what you would remove, then remove what is safe.

**Full audit**
> Use the workshop skill. Audit the last 7 days: jobs that failed, reels held and why, alerts that repeated, costs against limits. Give me 5 lines and at most 3 fixes.
