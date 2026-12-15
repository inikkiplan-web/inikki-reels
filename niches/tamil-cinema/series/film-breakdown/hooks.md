# Hooks and writing: the breakdown playbook (Boss, 14 Dec 2026)
Why: the 14 Dec reels opened on riddles ("Navoria teaser-la, thaatha kaiyila moonu ezhuthu": a film nobody knows, a code
nobody can read) and talked like a fact sheet. Boss: "the hook names the film or its star, that's fine, but that only works
for popular topics and popular actors"; less-known topics need different hooks; the writing is to be reimagined.
Examples below show the shape. Every fact in a real reel is still checked in 2 sources.

## The one test
A stranger scrolling past hears line 1 once. They must know **who or what it is about, through a name they already know**,
and **why the next 30 seconds are worth it**. If either fails, it is not a hook.

## Step 1: which kind of film is it?
- **Loved** (on `knowledge/loved.yaml`, or a loved star's new film): the name is the hook. Film or star in the first
  3 words, then the surprise. Labels: `contrast`, `number`, `real_person`, `myth_bust`, `hidden_detail`.
- **This week's film** (out in theatres or on OTT this week, or a new trailer; the scout marks it `current`): people
  are talking about it, so treat it like a loved film. Name it first, then one plain surprise: "Train padathula, oru nija
  train-e illa." (16 Dec; Scene, Train, Mr. Bhaarath, Love Bite and Thagappan all reached about 1,000 people).
- **Less-known** (everything else): its name means nothing in the first second, so never open on it. Open on a bridge,
  then say the film's name on line 2, as the answer:
  - `known_bridge`: a loved star, film or person it touches (MGR and Sivaji, the Pulikesi director, Rahman's music).
  - `your_life`: a moment the viewer has lived (neenga, unga, namma), concrete, never a vague feeling.
  No bridge that is true and strong? It is the wrong topic: take the next one.

## Strong hooks (voice in Tamil letters; Tanglish is the subtitle)
Loved films:
1. `contrast` · கைதி படத்துல ஹீரோயின் இல்ல, பாட்டு இல்ல. ஆனாலும் ஹிட். · Kaithi padathula heroine illa, paattu illa. Aanaalum hit.
2. `myth_bust` · அசுரன், வெற்றிமாறன் எழுதின கதை இல்ல. ஒரு நாவல். · Asuran, Vetrimaaran ezhudhina kadhai illa. Oru novel.
3. `real_person` · நாயகன் வேலு நாயக்கர், ஒரு நிஜ மனுஷன வெச்சு எழுதினது. · Nayakan Velu Naicker, oru nija manushana vechu ezhudhinadhu.
4. `number` · ரஜினியோட மன்னன். இதே கதை, ஆறு மொழியில. · Rajini-yoda Mannan. Idhe kadhai, aaru mozhiyila.
Less-known films:
5. `known_bridge` · எம்ஜிஆரும் சிவாஜியும் சேர்ந்து நடிச்ச ஒரே படம். · MGR-um Sivaji-yum serndhu nadicha ore padam.
   (line 2: கூண்டுக்கிளி, 1954. · Koondukkili, 1954.)
6. `known_bridge` · இம்சை அரசன் புலிகேசி டைரக்டரோட புது படம். ஒரு கேம் உலகம். · Imsai Arasan Pulikesi director-oda pudhu padam. Oru game ulagam.
7. `known_bridge` · விஜய் சேதுபதி கூட நடிச்ச ஹீரோ, ஒரு நிஜ விவசாயி. · Vijay Sethupathi kooda nadicha hero, oru nija vivasaayi.
8. `your_life` · உங்க ஊரோட பழைய போட்டோ பாத்திருக்கீங்களா? · Unga ooroda pazhaya photo paathirukeengala?
   (line 2: மதராசபட்டினம், அந்த போட்டோக்கள்ல இருந்து கட்டின படம். · Madharasapattinam, andha photo-kkal-la irundhu kattina padam.)

## 14 Dec, line 1 rewritten
| Went out | What went wrong | Now |
| --- | --- | --- |
| Navoria teaser-la, thaatha kaiyila moonu ezhuthu. | unknown film + a code to decode = a riddle | Imsai Arasan Pulikesi director-oda pudhu padam. Oru game ulagam. |
| Oru Kannada kadhai. Aaru mozhiyila remake. | hid the loved names (Rajini, Mannan) | Rajini-yoda Mannan. Idhe kadhai, aaru mozhiyila. |
| Bharathi padathula, Bharathiyoda kural avarodadhu illa. | whose voice? a riddle about a recording | Bharathi-ya nadichadhu, oru Marathi nadigar. |
| 1947 Madras-ukku, oru video kooda illa. | names nothing; the film comes 2 lines late | Madharasapattinam-oda Madras, video illaama katti mudichaanga. |
| MGR-um Sivaji-yum serndhu nadicha ore padam. | the hook was right (a bridge); the topic and first picture were not | keep the shape |

## 15 Dec: the hook asks, the reel answers
Boss liked the topics, but most viewers left in the first seconds and mid-way. Line 1 either gave the answer away
or said what every fan already knows, and the story stopped for lines to the viewer. From 16 Dec the plan check refuses it:
- Write the answer first, in `v3.answer` (1-3 words). Line 1, the title and the cover never say those words.
- The surprise must be news to a fan of the film. A film's known premise or an award they heard of is not a hook.
- "Nija case" (a real case) alone is not a surprise: say what in the real case nobody expects.
- The payoff comes last, at most one short screen before the end card. Nothing new after the answer.
- A line to the viewer (neenga, namma) only in the hook, on the payoff screen or on the end card, never mid-story.
- Label `hook_style` for what line 1 really does, not the style you meant.

| Went out | What went wrong | Now (asks, does not tell) |
| --- | --- | --- |
| Theeran Adhigaaram Ondru, nija case. Oru kairegaiyila udainjudhu. | gave the answer (one fingerprint) | Theeran-oda nija case-ai mudichadhu, oru chinna thadayam. |
| Velaikkaran audio launch-la, Sivakarthikeyan sonnaaru: inime vilambaram illa. | gave the answer (no more ads) | Velaikkaran-ukku apparam, Sivakarthikeyan oru vishayatha niruthinaaru. |
| Velaiilla Pattadhari hero-vukku, naalu varushamaa velaiye illa. | the premise every fan knows | VIP-ku pinnaala, Dhanush-oda yaarum paakkadha oru mudivu. |
| Thiruchitrambalam Shobana-vukku dhesiya virudhu. Periya drama-ve illa. | an award fans heard of 2 years ago | Thiruchitrambalam-la Shobana, oru periya scene kooda illaama virudhu vaanginaanga. |
| Kabali mudhal scene-la, hero kaiyila oru puthagam. | the one open question of the day | keep the shape; put the answer last |

## Never in line 1
- A riddle about a name, code, letter or number the viewer has not heard of ("moonu ezhuthu", "yaaru?").
- A date first ("December 11 ..."): a date is a reason we picked it, not a reason they stay. Only a film out today may open on "today".
- Two names the viewer does not know, or any name without who they are.
- "Yen?" or "theriyuma?" with nothing concrete before it ("Saadhaarana satham. Bayam yen?").
- A lesson or a proverb. The lesson is the end, earned by the story.

## Write 5, keep 1
Write 5 hooks in at least 2 of the styles above. Strike any that fails one check, keep the strongest:
1. Line 1 has a name the viewer knows (loved film, loved star) or speaks to their life (neenga, unga, namma).
2. After line 1 a stranger can say what the reel is about in 5 words.
3. The surprise is one plain, true claim, not something to decode.
4. 9 words or fewer, said in one breath; every word in Tamil letters.
5. If line 1 did not name the film, line 2 does, and pays a first piece of the promise.
6. The first picture shows what line 1 says (the place, the moment or the person named; never a side character).
7. Line 1 does not say `v3.answer`, and a fan of the film does not already know it.
The cover title says the same promise in 6 words or fewer, never a different one.

## How the lines are written
Talk like a friend telling one story at a tea shop, not a Wikipedia page read aloud.
- **One story.** One person, one moment, one turn. Everything else is cut, however true.
- **One fact a line.** A line with two years, or three names, is a list: split it or cut it. (14 Dec, Bharathi:
  "38 varusham. 14 per. 1949-la ... 2000-la ..." was four facts in one breath.)
- **Years only when the year is the point.** "70 varusham munnaadi" lands; "1954-la" is a number to hold.
- **Every name earns its place.** A name they do not know gets who it is in 3 words ("oru Kannada penn ezhuthaalar"),
  or it is cut.
- **Spoken Tamil, not written Tamil.** Say "avar ezhudhinadhu ellaarukkum sondham aachu", not "ezhuthu naattudaimai".
  Short sentences, the verb at the end, full stops.
- **One open question, answered late.** No new riddles in the middle.
- **The order:** what they know → the surprise → how it really happened (a scene, not a list) → what it means for their
  day (the value layer, AGENT.md 5.17) → the takeaway.
- **The takeaway** is a sentence a person would really say to a friend, about this story, 5-12 words: "Periyavanga kitta,
  ippave kelunga." Never a slogan or a pun ("Innaikku flop, naalaikku varalaaru"; "Mozhi vera, neruppu onnu").
- **Read it aloud.** Out of breath: the line is too long. A friend would ask "adhu yaaru?": add who, or cut.
