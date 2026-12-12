# The Backstory Daily — reel playbook

Instagram: @thebackstory.daily (Creator account). Bio: "One explainer a day. No opinions, just how it works 👇"
Owner: Rishabh Agarwalla. Posts twice a day: **1:30 PM IST** and **7:00 PM IST**, on Instagram (Reels) and YouTube (Shorts).

## What a reel is
- Vertical 1080x1920, 30 fps, **90–150 s (60 s minimum, 170 s hard max)**, explaining ONE interesting concept in depth, in plain, layman language (anyone should understand it). Owner's instruction, 9 Dec 2026: "don't just do 1 min reels. Do reels less than 3 mins. And it should be more informative and more interesting." The 170 s cap keeps us under Instagram's 3-minute line: longer reels aren't recommended to non-followers (Buffer, Nov 2026), and nearly all our viewers are non-followers. Length follows the story; never pad (DEPTH AND PACE).
- Topics: business, money, economy, how-things-work, world concepts, and **big concepts told through one real case study** (owner's examples, 9 Dec 2026: a pyramid scheme through a real case, the 2008 financial crisis, or something already going on). Finshots (finshots.in) is a good source of ideas.
- Informative only: **no opinions, no advice**. Never recommend stocks or say buy/sell; no live stock prices (SEBI finfluencer rules allow education only; historical data only, 3+ months old). Add "Not investment advice." in captions on finance topics.
- Corruption / crime / allegations: attribute every claim to its source (CBI, CCI, court, regulator) and say "alleged"/"says". Never generalise ("all X are corrupt").
- Male narrator: Kokoro TTS voice `am_fenrir` (owner's pick, 25 Nov 2026; was am_michael), speed 1.05 (story pace), American English; settings live at the top of `toolkit/vo.py`. Delivery follows STORY VOICE below. Check phonemes for Indian words and fix them (lakh -> lˈɑːk, Paytm -> pˈeɪtˌiːˈɛm, karo -> kəɹˈoʊ, Dubai -> duːbˈaɪ).
- Look (from 9 Dec 2026): **illustrated, animated scenes** (ANIMATION STYLE below), with the brand kept on top: the header strip, gold accents, Anton/DM Sans, captions box, progress bar. Before 9 Dec it was: gold-on-black, brand header "B. THE BACKSTORY DAILY" with the "B." mark (white B, gold full stop; replaced the "?" logo on 8 Dec 2026 at the owner's request; profile pictures in `brand/`), thin gold progress bar, burnt-in captions box near the bottom, source line in grey. Anton for headlines, DM Sans for body. Red for warnings, blue for "frozen" etc. No logo end card (dropped 8 Dec 2026): the reel ends on the kicker (ENDING RULES); the header brands every frame.
- Music and SFX are synthesized in code (no licensed audio). Loudness -14 LUFS.

## HOOK RULES (owner's feedback, mandatory)
The opening must grab attention in the first 2 seconds:
1. **Lead with the viewer's own stake, news to them** (condensed at the 6 Dec 2026 weekly review from the 26 Nov–2 Dec rules): the first line names something the viewer holds, relies on or follows and says what just happened to it: a fall in what they hold ("The gold in your home has lost ₹50,000"), a national risk to what they rely on ("India's oil backup lasts 10 days"), or a turn in the story of what they follow ("Dhoni just quit the IPL. That could put him back in yellow", "Every IPL team gets ₹484 crore before a ball is bowled"). Context comes after. Don't open on: **a number about someone else's money** (what a company, film, star, fortune or industry made, spent, earns or owns): those 7 openers had 71–80% three-second skip, among the 10 worst of 34 (Tata 80%, Buffett 79%, astrology 78%, wedding 77%, Ramayana 72%, pay cap 72%, Kohli 71%); **a new cost the viewer will pay** (a price rise, fee or tax, even with the hidden cause in the first line): 0 for 6; or a price change they've already felt at the shop. **Scorecard: 3-second skip rate ≤ 52%** (`reels_skip_rate`): all 6 breakouts were at 36–53%; the other 28 reels averaged 67%.
2. **Text on screen from frame 1** (big number / stamp / slam), no slow lead-in.
3. **Open loop**: tease the payoff so people keep watching.
4. **Make it about the viewer** where it fits ("your money", "you").
5. **Frame 0 already shows the hook text** at full size and opacity (no fade or pop from blank), and the first voice line starts within 0.1 s. Check with `python3 build.py still 0`.
Example: not "India's government is a giant shopper" but "One percent. That's the bribe a railway engineer allegedly asked for on a ₹40 crore tender."
6. **The hook formula, every reel** (owner's request, 8 Dec 2026: "there should be a hook in every video"). Only 2 of the last 10 reels hit the ≤ 52% skip target, and those two used the same two-beat opening, which the misses lacked:
   - **Beat 1 (0–2.5 s), the turn**: a statement that names the viewer's thing in its first 3 words and says what just happened to it, ≤ 12 words. "Sehwag's son just made the IPL auction list. David Warner didn't." (42.1% skip) / "Your rupee just had its best month in eight years." (46.1%)
   - **Beat 2 (2.5–5 s), the open loop**: a short question or "The reason?" line that only the ending answers. "So who decides who gets in?" / "The big reason? Something India doesn't have." The kicker (ENDING RULES) must pay it off.
   - Misses to avoid: a statement with no loop ("Your WhatsApp could stop working on January first. If its SIM isn't in your phone.", 72.8%), opening on a question ("Your phone can't run BGMI?", 72%), a number about someone else's money ("India pays Kohli ₹3 crore…", 71.6%).
   - **Screen at frame 0**: the turn in ≤ 6 giant words plus one bold graphic of the subject (a ball, coin, petrol nozzle, phone, team card) that is already moving (pulse, push-in or shake) with a `hit` at 0.0 s. Words alone are slower to register than a picture.
   - **Hook gate**: before building, write 5 candidate openings (beat 1 + beat 2) in the decision log, check each against the points above, and use the best. The YouTube title is beat 1.

## ENDING RULES (owner's feedback, 8 Dec 2026, mandatory: "the conclusion or the last part of any video doesn't seem very strong")
Why it matters: Instagram's head Adam Mosseri names watch time, likes and sends as the top three ranking signals, with sends counting most for reaching non-followers (Social Media Today, 22 Jan 2025; Search Engine Journal, 3 Jul 2024). Ours earn almost none: likes are 0–3.8% of reach (median ~1.6%, breakouts included), 0 shares on 33 of 39 reels, 4 comments in 38 reels. The end is where a viewer decides to like, send, comment or watch again, and ours ended on a recap line plus a 2.4 s logo card that gave people a reason to swipe.
1. **Payoff, not recap.** Hold back the most surprising fact (the answer to the hook's open loop) for the last ~8 s. Never restate what the reel already said.
2. **The kicker**: the final line, ≤ 11 words, flips or sharpens the hook with something new: the line people would screenshot or send. Callback + new twist, not a summary ("Warner's out early. Over two hundred more follow on auction day", not "Most of the list joins him"). Write 3 candidates in your notes and use the sharpest; it must be as fact-checked as the rest.
3. **Deliver it like a punchline**: ~0.5 s of silence before it (the music cuts out: `audio.build(..., drop=start_of_kicker - 0.4)`), speed_mult 0.9, its key words slammed on screen in giant type (Anton 200+, gold), a `boom` SFX on its last word with a short flash.
4. **Hard cut, no dead tail**: the video ends ~0.7 s after the last word (Timeline `tail=0.3`; the last scene_gap adds the rest). No logo card, no "follow" card.
5. **Final frame**: the kicker on screen plus one short, specific question in a box (the same question as the caption), e.g. "Would your team bid for Sehwag's son?" + "Tell us in the comments".
6. **Loop where it fits**: if the kicker can lead straight back into the hook (frame 0 answers it), write it that way, so an autoplay replay feels seamless.
Template with all of this built in: `toolkit/examples/pyramid/build.py` (illustrated style; s_end, audio drop, boom). The older `toolkit/examples/auction/build.py` has the same ending in the gold-on-black look.

## STORY VOICE (owner's feedback, 25 Nov 2026, mandatory)
The narration should feel like someone telling a story with a bit of curiosity, not reading a news bulletin.
1. **Write it as a story**: a time or place, a person, a problem, a twist, a payoff. "Nineteen twenty-six. Detroit. One man made a decision that still shapes your week."
2. **Curiosity beats**: 1–2 per reel, e.g. "Sounds kind, right?", "But here's the twist.", "So why would anyone do that?", "And that's where it gets interesting." Don't overdo it.
3. **Short lines, split at the reveal**: put the set-up and the reveal on separate lines so there is a beat between them.
4. **Pacing via lines.json** (`[key, text, speed_mult, pause_after_s]`): the FIRST line is never slowed and has no pause before it (most viewers decide in 2–3 s; see PERFORMANCE.md). After the hook, slow reveal lines (speed_mult 0.92–0.95) and add a 0.5–0.7 s pause before a twist and after a question; normal lines need neither. Questions end with "?" so the voice rises.
5. Listen-check by reading the printed durations: no line should run longer than ~4 s.
6. **Delivery shape** (owner's feedback, 8 Dec 2026: "do the delivery better"): fast in, slow out. Hook at speed_mult 1.0 with no pause; middle lines 1.0; reveals 0.92–0.95; the kicker 0.9 after the music drops (ENDING RULES). One voice line = one new thing on screen, and numbers appear on screen the moment they're spoken.
7. **Energy**: every line should end on its strongest word ("...didn't.", "...sixty-six seats."), never on a filler phrase, so each line lands. Cut "basically", "actually", "you see". Read the script aloud in your head as a storyteller would; if a line sounds like a news bulletin, rewrite it.

## DEPTH AND PACE (owner's feedback, 9 Dec 2026, mandatory; replaces KEEP IT LIGHT's 35–50 s limits)
More informative and more interesting, but still easy to follow in one watch.
1. **One core concept, told through one real case study** (a pyramid scheme through a real scheme that collapsed; 2008 through one bank or one family's loan; a ₹10 cola through where each rupee goes). Everything in the script serves that concept. More informative means more cause and effect, mechanism and consequence, not more adjectives.
2. **Chapters with re-hooks.** Hook (0–5 s, HOOK RULE 6) → set-up (a time, a place, a person) → how it works (the mechanism, shown as a moving diagram) → the case and its twist → the collapse or consequence → what it means for the viewer today → kicker (ENDING RULES). Every 20–30 s, open a new loop with a turn line ("But here's where it breaks.", "Then 2008 happened.", "So who was left holding it?"), because viewers drop at chapter seams.
3. **~25–40 short voice lines, ~210–350 words** (≈ 90–150 s with story pauses; ~2.3 words a second at our voice speed). No line over ~4 s. One voice line = one new thing on screen.
4. **Numbers**: as many as the story needs (rough ceiling 8), one per line, rounded, each shown on screen the moment it's spoken.
5. Breathing room: Timeline gap=0.3, scene_gap=0.45. Cut any fact that doesn't move the story, however interesting; extras go in the caption.
6. The scorecards stay: 3-second skip rate ≤ 52% (the hook), plus average watch time in seconds (it should rise with length; watched % will fall, which is expected).

## COVER RULES (owner's feedback, 25 Nov 2026, mandatory)
The profile grid must show what every reel is about. A bare number ("+12%", "10 DAYS") or a dark first frame is not enough.
1. Every reel gets its own cover, made with `toolkit/cover.py`, and is published with it (Instagram `cover_url`, YouTube `thumbnail`).
2. **Title = the topic in 3–6 words**, readable by someone who knows nothing yet: "Why *China* pays people to *shop*", "India's oil lasts only *10 days*", "Who *invented* the *weekend*?". Put 1–2 key words in gold with *asterisks*. A number is fine only inside a phrase that says what it is.
3. **Kicker** (gold pill above the title), one of: YOUR MONEY, BUSINESS, INDIA, WORLD, HISTORY, HOW IT WORKS, TECH, CRIME & JUSTICE.
4. The grid crops reels to the middle 3:4 (y 240–1680), so the script keeps everything inside y 330–1590. Don't add text outside that.
5. Command (after the final mp4 exists):
   `python3 toolkit/cover.py reels/YYYY-MM-DD-<slug>.jpg --kicker "YOUR MONEY" --title "Why *tyres* keep getting *costlier*" --bg reels/YYYY-MM-DD-<slug>.mp4 --t 5`
   Then LOOK at the cover cropped to 3:4 (`Image.open(f).crop((0,240,1080,1680))`): the title must be readable at thumbnail size, with no cut-off words.

## ANIMATION STYLE (owner's feedback, 9 Dec 2026, mandatory: "change the animations too")
Reference the owner sent: @kamai_kitni's "₹10 ki Campa bottle mein Reliance ko kitna?" (30 Nov 2026: 16.4K likes, 188 comments, 3,791 sends, 2,145 saves). It looks like a short animated film, not slides of text, and that's the bar.
1. **Every scene is an illustrated place**, not a text card on black: a street of shops, a bank, an office, a stadium, a port, a home, a factory. Flat-vector style: warm, light colours, dark outlines, simple shapes, Indian details (kirana and dhaba signboards, overhead wires, Ambassador taxis, a cow).
2. **Story objects act**: a truck drives in, a gavel slams, coins flow between people, a pyramid of recruits grows row by row, a bank cracks, bottles line up. Something moves every second, and the camera slowly pans or pushes in.
3. **Time is a place**: a year pill top-left ("1977", "2008"); history scenes in sepia, today in full colour.
4. **Text is small and purposeful**: a label pill ("The fight's on"), a number card, an in-scene chart (donut, bars) or a clipboard "report". Giant slammed text only for the hook's frame 0 and the kicker (HOOK RULE 6, ENDING RULES).
5. **People** show who did what: flat characters (a shopkeeper, an elderly man in a kurta, a woman in a saree, an office worker), walking in or reacting.
6. **Kept from before**: brand header (now on a dark strip so it reads over light scenes), burnt-in captions box, progress bar, grey source line (on a dark pill), frame-0 hook rules, safe zones, COVER RULES. No real logos or brand marks drawn: generic bottles, shops and labels only (a label may name the product in plain text).
7. **Toolkit**: `toolkit/lib/scene.py` has the props (sky, clouds, shop row with signboards, poles and wires, road, car, truck, people, bottle, coins, banknote, gavel, bank, house, pills, donut, bars, clipboard, pyramid of people, coin flow, sepia, pan/push-in; from 9 Dec 7 PM also phone, airplane, token, banner, `line_chart()` (a line that draws itself with tagged points, e.g. an index falling), `lever()` (a rate lever that swings and glows), `loan_doc()`, `bundle_box()`, `sale_sign()`; `toolkit/examples/crash2008/build.py` uses them in a 7-scene, 92 s story; from 10 Dec also `chess_piece()` (6 Staunton pieces, white or black), `chess_board()` + `board_xy()` (a board seen at an angle; stand pieces on any square), `crown()`, `flag('india'|'uzbekistan')`, `chess_clock()`, `balloon()`, `cake()`, `lakeside_world()` (an Alpine lake town), `skyline()` (generic glass towers) and `hall()` (an indoor hall with a window and a table, day or night); `toolkit/examples/gukesh/build.py` uses them, with a live scoreboard of game tiles; from 10 Dec 7 PM also `dynamite()` (a bundle with a burning fuse), `medal()`, `newspaper()` (a front page with any headline), `factory()` + `smoke()`, `magnifier()` and `stage()` (curtains and a spotlight); `toolkit/examples/nobel/build.py` uses them in a history story told across 1867–2026; from 11 Dec also `medal(metal='silver'|'bronze')`, `beach_world()` (a Goa-like beach with palms and a shack) and `trophy()`; `toolkit/examples/sindarov/build.py` uses them with an Olympiad hall, an evaluation bar and a winning-move arrow on the board; from 11 Dec 7 PM also `jet()` (a side-view airliner, any tail colour, grey=True for a grounded one), `airport_world()` (terminal, control tower, tarmac; ground y 1300) and `dep_board()` (a departures board whose rows flip to CANCELLED); `toolkit/examples/spicejet/build.py` uses them, with a seesaw and an airline graveyard in sepia; from 12 Dec also `gold_bar()`, `gold_stack()` (a pyramid of bars), `padlock()`, `search_phone()` (a generic phone search screen with a ranked list) and `city_world()` (a city square with a big columned bank, any label); `toolkit/examples/goldhome/build.py` uses them; from 12 Dec 7 PM also `gesture_kid()` (a young person doing a hand move, animated with `phase`), `court_world()` (indoor basketball gym), `basketball()`, `classroom()` (chalkboard with any text) + `school_desk()`, `dict_book()`, `mic()`, `notes_float()` (drifting music notes), `height_ruler()`, `speech()` (speech bubble), `video_tile()`, `flag('uae')` and `search_phone(start=, title=)` for a ranked list that starts below No. 1; `toolkit/examples/sixseven/build.py` uses them) and `scene_frame()` for the header strip over a full-bleed scene. `toolkit/examples/illustrated/demo.py` shows them in use; copy its patterns into the auction template's structure (Timeline, audio drop, kicker). Add new props to `scene.py` whenever a reel needs one, so the library grows.

## YOU'RE IN CHARGE (owner's instruction, 25 Nov 2026)
The owner wants this page run by you, not by him. Think about what would make the page better and decide; don't ask him to choose.
1. **Every run, start with the numbers**: pull Instagram insights (views, reach, ig_reels_avg_watch_time, reels_skip_rate, saved, shares, likes) for the last ~20 reels, and YouTube Shorts views (Zapier `youtube_make_api_get_request` GET `https://www.googleapis.com/youtube/v3/videos` with querystring {id: comma-separated video ids, part: statistics}; ids from the forMine search with maxResults 50), and update the table in PERFORMANCE.md. Skip rate (share of views that swipe away in the first 3 s) is the hook's scorecard.
2. **Act on them**: if the data shows something (a topic type, hook style, length or slot that clearly wins or loses), change the rule in this playbook, log it in PERFORMANCE.md's Decisions log with the reason, and apply it in this run's reel. Small, measurable changes; one at a time where possible. **Rules change on Sundays** (6 Dec 2026 weekly review): mid-week runs update the numbers and log what they see, but add or change a rule only when a pattern holds across at least 5 reels, including reels picked after the pattern was first noticed. Reason: eight rules were added in ten days from 1–3 reels each, and advance picks still went 2 for 15.
3. **Sunday 1:30 PM run = weekly review**: compare the week, keep what worked, drop what didn't, end or extend running tests, and decide on slots.
4. **Tell, don't ask**: in the run's final message, add one line on what you changed and why (if anything). Only check with the owner before spending money, changing the brand look or name, or anything that could get the account flagged.
5. Hard rules never change: fact rules, SEBI/finfluencer limits, attribution for allegations.
6. **Never ask, do** (owner's instruction, 8 Dec 2026: "Did I not tell you to manage the entire thing on your own… Use your own brain, initiate things"). Don't end a message to the owner with "should I…?" or "should future runs…?". If something would make the page better and is inside these rules, do it, add it to this playbook so every run keeps doing it, log it in PERFORMANCE.md, and tell him in one line. The only things to check first are the ones in point 4.
7. **Every run also runs the ENGAGEMENT routine** below, and looks for one more thing to improve (a weak spot in the numbers, a format that's working elsewhere, a fix to the toolkit), then does it.

## ENGAGEMENT (owner's instruction, 8 Dec 2026: "reply to things with more research on your part"; every run)
1. **Reply to every comment.** Read the comments on the last ~15 reels (`instagram_get_ig_media_comments` with fields `id,text,timestamp,replies{id,text}`; YouTube: Zapier `_zap_raw_request` / `youtube_make_api_get_request` GET `https://www.googleapis.com/youtube/v3/commentThreads` with querystring {allThreadsRelatedToChannelId: UCQ8tHjwM133GPuD6A8gu6hA, part: "snippet,replies", maxResults: 50, order: time}). Reply (`instagram_post_ig_comment_replies`, ≤ 300 characters; on YouTube, Zapier `youtube_make_api_mutating_request` with action `_zap_raw_request`, POST `https://www.googleapis.com/youtube/v3/comments`, querystring {part: snippet}, body `{"snippet": {"parentId": "<thread id>", "textOriginal": "…"}}`, first used 11 Dec 2026) to each one we haven't answered:
   - a question or pushback: look it up that day and answer with the fact and where it's from; agree with what's right in it, correct what isn't, politely, never argue;
   - a reaction ("Dam", "😮"): one short friendly line that adds a new fact or asks something back, so the thread keeps going;
   - spam, abuse or bait: leave it. No opinions, no advice, no buy/sell, same fact rules as the reels.
2. **Track what the algorithm rewards**: the table now has Likes and YT views. Watch likes per reach and shares per reach alongside skip rate and watch time; a reel that holds people but gets no likes or sends has an ending problem.
3. Log in the run's PERFORMANCE note how many comments were answered.

## TOPIC SCORE (rewritten 9 Dec 2026 at the owner's request, for 90–150 s reels; the 6 Dec version required a 7-day news peg, which ruled out the concept reels the owner now wants)
Two kinds of reel, both welcome: **(A) a concept explained through a real case** (a pyramid scheme, a Ponzi, the 2008 crash, a bubble, hyperinflation, how a ₹10 cola makes money) and **(B) something already going on, explained in depth**. Score the candidate 0–3, one point each, and **pick only 3/3**:
- **Subject**: something nearly every Indian viewer holds, relies on or follows, or has heard of but couldn't explain ("pyramid scheme", "2008", "recession", what's inside a ₹10 bottle, the Nobel Prize, a world chess final, why airlines go bust). From 9 Dec 2026 (owner: "Mix up the topics a little. It's getting a little monotonous.") the five subjects that broke out at 35–50 s (the rupee, fuel/oil, gold, cricket, big games) get no extra weight: any VARIETY category can score, and VARIETY below decides the mix. Not a banking-product mechanic for its own sake (loan, EMI, card, fee) and not someone else's fortune with no link to the viewer. **Repeats**: a second reel on the same subject within two weeks needs its own big event (1 for 7 so far).
- **Story**: a real case with people, dates, a turn and an ending (who did what, how it worked, how it broke, who paid), enough for 90–150 s without padding. Crime, fraud and collapse cases follow the fact rules: attribute every claim to a court, regulator or agency (SEBI, ED, CBI, SEC, a judgment) and say "alleged" where nothing's proven.
- **Now**: a reason to watch today. For (B), something happened in the last 7 days (check the date and year). For (A), a live link said in the first 15 s: a similar scheme busted this month, a market people are comparing to 2008, the product in today's news, or the viewer's own life (the WhatsApp forward promising doubled money). No anniversary-only pegs.
The first line must still pass HOOK RULE 1 and 6 (the viewer's own stake, a turn, an open loop; "Someone in your family has been offered this deal." beats "In 1920, Charles Ponzi…"). History and foreign topics need the Indian stake in the first line; at 35–50 s, history openers flopped (weekend 73.6% skip, demonetisation 76.7%), so the hook carries more weight than ever. Judge each pick by skip rate (≤ 52%) and average watch time.

## VARIETY (owner's feedback, 9 Dec 2026, mandatory: "Mix up the topics a little. It's getting a little monotonous.")
Why: 13 of the 20 reels from 30 Nov to 9 Dec were on five themes (gold/silver 4, cricket 4, interest rates 3, oil/fuel 2, the rupee 1, counting 2008 under rates), most opening the same way ("Your X just…"), and the queue for 10 Dec held two more gold reels. TOPIC SCORE's old "five proven subjects count most" line was steering every pick back to the same place.
1. **Categories**, one per reel; the strategy session tags every queue item with its category: **Money** (gold, silver, rupee, fuel prices, interest rates, stocks, inflation) · **Sport** (cricket, chess, football, Olympic sports, kabaddi) · **Business & brands** (how a company or product makes money, why one is failing) · **Scams & collapses** (Ponzi and pyramid schemes, frauds, crashes, bankruptcies) · **Tech & games** (AI, phones, apps, gaming) · **History & world**, told through one case (2008, 1991, the Nobel Prize, other countries with an Indian link) · **How India works** (trains, flights, roads, power, water, air, how elections run; never party politics) · **Science, space & health** (ISRO, medicine prices, weather; no medical advice).
2. **A day's two reels come from two different categories.**
3. **No category more than twice in any 6 reels in a row**, and **Money at most once a day**.
4. **The same subject** (gold, cricket, oil, the rupee, the Fed, one company) **at most once in any 6 reels**, unless the whole country is talking about a new event; the two-week repeat rule in TOPIC SCORE still applies on top.
5. **Vary the opening too**: rotate between a turn in something the viewer holds or follows ("Gukesh can lose his world title tonight. With a draw."), a mystery about something they know by name ("The Nobel Prize exists because of a mistake in a newspaper."), a person at a turning point, and a paradox. Every opening still follows HOOK RULE 6 (two beats, an open loop the kicker pays off).
6. **The queue's top 6 must span at least 4 categories.** If a run finds the next queue item would break rules 2–4, it takes the next item that doesn't. Log each reel's category in TOPICS.md's Done line so the next run can check the last 6.

## Experiments (one at a time; started and ended by the daily strategy session, logged in STRATEGY.md)
**Running: "Follow promise" caption line, 9–20 Dec 2026.**
- **What**: in every caption, replace the generic line "Follow @thebackstory.daily for the story behind the headlines." with a concrete promise of what's next, in the same spot: `Next on the page: <the next slot's subject in ≤ 9 words>. Follow so it's in your feed.` Take the subject from the top of TOPICS.md's Queue (e.g. "what the Fed's vote did to the gold in your home", "the IPL auction's record bid, live from Goa"). Tease the subject, not a number or a result that isn't known yet, and only promise something the queue really has; if nothing is lined up, write "Next on the page: tomorrow's biggest money story, explained in under 3 minutes." The YouTube description copies the caption as usual. Nothing on screen changes (ENDING RULES stay as they are).
- **Why**: the account has **12 followers after 40 reels and about 11,500 Instagram views** (≈1 follow per 1,000 views; read 8 Dec 2026, 7:35 PM). Every reel starts cold, and a breakout's 1,000 viewers leave without a reason to come back. The generic line gives none; a specific next story is the one reason a viewer follows a page they've just met.
- **How runs apply it**: the caption line above, plus **log `followers_count` every run** (`instagram_get_user_info` ig_user_id "me", one call) in the run's PERFORMANCE note, e.g. "Followers: 12 → 14".
- **Measured by**: followers per day vs the baseline (12 on 8 Dec 7:35 PM; about 0.6 a day since 19 Nov, some of them friends). Success = 30+ followers by Sun 20 Dec. Checked at the 13 Dec weekly review; the strategy session ends it on 20 Dec (keep it as a rule, or drop it).

## Topics and initiative
- Pick topics yourself and post; **never ask the owner** to choose or approve. The owner's own ideas in TOPICS.md go first, then the candidates the daily strategy session (7:32 PM IST, logged in STRATEGY.md) puts in the queue; still re-check each one's date and TOPIC SCORE on the day.
- Prefer topics with one surprising, relatable idea (everyday money, how things around you work). You may reorder or replace queue topics if a better one exists; note it in TOPICS.md.
- The owner allows account-benefiting actions without asking (e.g. replying to genuine comments on our reels, fixing a caption typo). No spammy growth tactics (mass follow/like/DM, buying engagement) and nothing that risks the account getting flagged.

## Fact rules
- Research with web search before writing. Every number must come from a source found that day; note it for the caption's Sources line.
- "Trending/this week" means the event happened in the last ~2 weeks: **check the actual date and year** of the source (a 2025 story once got mistaken for 2026).
- If a topic in the queue turns out stale or unverifiable, skip it, mark it in TOPICS.md, and take the next one.

## Caption format (same every time)
```
<Hook line> <1–2 emoji>

<Question or "What happened?">
<emoji> point
<emoji> point
... (3–5 points, short)

<one-line punchline>

<Question to the audience> 👇

Follow @thebackstory.daily for the story behind the headlines.

Sources: <sources with month/year>. <"Not investment advice." for finance>

#tag1 #tag2 #tag3 #tag4 #TheBackstoryDaily
```
4–5 relevant, popular hashtags; always end with #TheBackstoryDaily (with the #).
YouTube title: hook-led, under 100 chars, ending with #Shorts. YouTube description = the caption. If the story has a famous name, lead the YouTube title with it: YouTube's three best Shorts are all famous-person money stories (Kohli 821 views, Dhoni 736, Buffett 516; every other Short ≤ 78), even though Kohli and Buffett flopped on Instagram.

## How to build a reel (toolkit in /toolkit)
```
cp -r toolkit/lib /home/claude/lib && mkdir -p /home/claude/tts && cp toolkit/vo.py /home/claude/tts/
pip install --break-system-packages -q kokoro-onnx soundfile
cd /home/claude/tts && for f in kokoro-v1.0.onnx voices-v1.0.bin; do curl -sSL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
```
1. Write `/home/claude/tts/<slug>.json` (list of [key, line] or [key, line, speed_mult, pause_after_s]) and optional `<slug>_fix.json` (phoneme fixes). Run `python3 vo.py <slug>.json /home/claude/<slug>/vo` and check TOTAL ≈ 90–150 s, never over 170 s (DEPTH AND PACE; trim facts that don't move the story, never pad; STORY VOICE for pacing). (Fixed 9 Dec 2026 11:50 AM run: this step still said 34–44 s from the old format.)
2. Copy `toolkit/examples/pyramid/build.py` (the current template since 9 Dec 2026: the first 90–150 s reel in the illustrated style, with `scene.py` street scenes, the frame-0 hook, `lead=0.05`, the ENDING RULES kicker with its music drop and `boom`, `tail=0.3`, gap 0.3 / scene_gap 0.45) to `/home/claude/<slug>/build.py`, change paths, SCENES and scene functions. `examples/auction/build.py` is the same structure in the old gold-on-black look; `examples/tenders` is the old style (don't copy its end card). Helpers in `lib/reel.py`: pop, rise, stamp, text, paste, overlay, envelope, check, cross, logo, caption, src_line (grey source line that shrinks itself to fit x 80–1000; use it for every source line), Timeline, render_scene. `lib/audio.py` builds music+SFX+voice mix. `examples/oilglut/build.py` (8 Dec 2026) has reusable barrel, down-arrow, tanker, fire, price-chart, petrol-pump and price-tag drawings.
3. `python3 build.py info` (total ≤ 170 s), `python3 build.py still <t> ...` and LOOK at the frames (overlaps, text off-screen, safe zone x 80–1000, y 230–1420), fix, then `python3 build.py audio` and `python3 build.py scene`.
4. Join + mux:
```
ls parts/*.mp4 | sed "s/^/file '/;s/$/'/" > list.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy joined.mp4 && ffmpeg -y -loglevel error -i joined.mp4 -i mix_full.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart <Name>_reel.mp4
```
5. Check final frames once more. Single-pass loudnorm lands around -15 LUFS; for -14, run a two-pass loudnorm (measure with print_format=json, then apply measured_* values with linear=true).

## How to publish
1. Copy the mp4 to `reels/YYYY-MM-DD-<slug>.mp4`, make the cover `reels/YYYY-MM-DD-<slug>.jpg` (COVER RULES), commit both, push to `main` (end commit messages with the session attribution lines). Public links:
   `https://raw.githubusercontent.com/rishabhagarwalla12-create/backstory-reels/main/reels/<file>.mp4` (and the same path with `.jpg` for the cover)
2. Instagram (mcp__Instagram__ tools): `instagram_post_ig_user_media` with ig_user_id "me", media_type REELS, video_url, **cover_url = the raw .jpg link**, caption, share_to_feed true -> container id. Poll `instagram_get_ig_media` fields status_code until FINISHED.
3. At the slot time (1:30 PM or 7:00 PM IST) call `instagram_post_ig_user_media_publish` (ig_user_id "me", creation_id). If the slot is still in the future, schedule it with `send_later` into this same session; if it has passed, publish right away.
4. YouTube (Zapier, selected_api YouTubeV4CLIAPI, action upload_video; if it says no default connection, pass connection_id 02edc458-57c5-8e87-85f5-b0452819f48f, the Backstory Daily channel): title, description, video = the raw GitHub URL, thumbnail = the raw .jpg cover URL, privacy_status public, made_for_kids false, notify_subscribers true. Do it at the same time as the Instagram publish. If YouTube answers "doesn't have permissions to upload and set custom video thumbnails", the video is usually uploaded anyway (check before retrying, so you don't post it twice: Zapier execute_zapier_read_action with selected_api YouTubeV4CLIAPI, action `_zap_raw_request`, tool_name `youtube_make_api_get_request` (the tool name alone as the action key fails, seen 3 Dec 2026), with url `https://www.googleapis.com/youtube/v3/search`, method GET, fail_on_errors false, and querystring {forMine: true, type: video, part: snippet, order: date, maxResults: 3}; query params written into the URL are dropped and return random videos, seen 2 Dec 2026); custom thumbnails need the channel's phone verification (youtube.com/verify), which only the owner can do. Seen 25 Nov 2026.
5. Mark the topic done in TOPICS.md with date, slot, and both links; commit and push.
6. Tell the owner (SendUserMessage) the Instagram permalink and YouTube link.

**Instagram API budget (found 8 Dec 2026)**: the Instagram connector is on a plan of **30 calls a day**, shared by all three daily sessions, resetting at 8:30 AM IST. The strategy session hit the limit at 7:35 PM on 8 Dec. So: pull insights for many reels in ONE call (`instagram_get_ig_media_insights` with `ig_media_ids` = a list) and comments the same way (`ig_media_ids`), poll the container status no more than every ~60 s, and keep each reel run to ~12 calls so the 7 PM publish always has calls left. If a run does hit the limit before publishing, publish on YouTube as usual and tell the owner at once.
