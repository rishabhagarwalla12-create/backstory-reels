# Strategy log

Written by the daily growth strategy session (7:32 PM IST, set up 8 Dec 2026 at the owner's request). Newest entry first. Each entry: numbers seen, what's working and why, decisions, actions taken, the running experiment, items for Sunday's review, what to check tomorrow.

## Running experiment
**"Follow promise" caption line, 9–20 Dec 2026** (PLAYBOOK → Experiments). Every caption names the next story instead of the generic follow line; every run logs `followers_count`. Baseline 12 followers (8 Dec, 7:35 PM). Success = 30+ by Sun 20 Dec. Check at the 13 Dec review; end or keep on 20 Dec.

## Items for Sunday's review (13 Dec)
- Why the rupee/AI reel (46% skip, 13 s hold) got no second wave (PERFORMANCE.md, 8 Dec note). Same for the auction reel (42.7%, 14.7 s, 185 views).
- First results of the ENDING RULES (likes and shares per reach vs the ~1.6% / ~0 baseline).
- YouTube responds to famous names, Instagram to the viewer's own stake: should the two platforms get different hooks or titles?
- **Followers as a scorecard.** 12 followers from ~11,500 views. Propose: log followers every run permanently and judge the week by followers gained as well as breakouts (decide with the first week of the experiment's numbers).
- **Topic supply.** The five proven subjects ran out of fresh events for Wed 9 Dec (see today's entry). Two reels a day on five subjects means repeats; decide whether to (a) post the second slot only when a 3/3 topic exists, (b) let a 2/3 pick on a proven subject beat a 3/3 on a new one, or (c) add a sixth subject with evidence.
- Instagram API budget: 30 calls/day (see owner items). If the owner doesn't upgrade, consider dropping the strategy session's insight pull to every other day.

## 2026-12-09 (Wed), owner's changes (live, after the 8 Dec session)
- **Length**: reels go from 35–50 s to **90–150 s (max 170 s)**. Instagram allows 20 minutes now, but reels over 3 minutes aren't recommended to non-followers (Buffer, Nov 2026). PLAYBOOK: "What a reel is", DEPTH AND PACE (replaces KEEP IT LIGHT).
- **Topics**: concepts through real case studies (pyramid scheme, 2008) and things already going on; TOPIC SCORE rewritten (Subject, Story, Now). Both owner ideas are at the top of the queue: pyramid scheme Wed 1:30 PM, 2008 Thu 7 PM.
- **Look**: illustrated, animated scenes like the owner's reference (@kamai_kitni's Campa Cola reel: 16.4K likes, 3,791 sends, 2,145 saves). New `toolkit/lib/scene.py` (street, shops, poles, road, car, truck, people, bottle, coins, notes, gavel, bank, house, crack, pills, donut, bars, clipboard, pyramid, coin flow, sepia, camera pan/push-in, header strip) and `toolkit/examples/illustrated/demo.py`. Render speed ~40 ms a frame, so a 150 s reel renders in ~3 min.
- The follow-promise experiment keeps running; its baseline is unchanged (12 followers).
- **Sunday items added**: (1) the reference reel is in **Hinglish** (voice and caption); ours is English with an American voice, the owner's pick. Worth a test once the new format settles. (2) The reference pinned a comment disputing its own figure ("Video is baseless", 88 likes): debate drives comments. We can't pin through the API; the owner can, and our replies already answer every comment. (3) Measure the new format: skip rate, avg watch seconds, sends and saves per reach vs the 35–50 s reels.

## 2026-12-08 (Tue), first session
**Numbers** (Instagram, 7:35 PM): oil glut (posted 7:00 PM) 7 views / 3 reach at ~35 min, 40% skip on a tiny sample, too early. Auction list (1:30 PM) 185 views / 146 reach, 14.7 s, 42.7% skip, 3 likes, 0 shares, 0 saves: flat since ~2 h, no second wave. BGMI 128 / 72%; rupee/AI 150 / 46.1%; WhatsApp 112 / 72.8%; silver 349 / 74.8%: all settled. YouTube: auction Short 77 → 124 views (best non-name Short this week, still led by names: Kohli 827, Dhoni 736, Buffett 516); oil 12 at ~35 min. **Account: 12 followers after 40 reels.** Comments: none new on the last 16 reels (silver's 2 already answered), 0 on YouTube; nothing to reply to.

**What I think is happening**: the hooks are fixed (two of the last three reels at 42–46% skip, the page's best since PlayStation), but nothing after the hook converts. 0 shares, ~1.5% likes, and almost no follows: ≈1 follow per 1,000 views. Every reel starts from a cold test audience of ~150 because there's no follower base to seed it, and a breakout's 1,000 viewers leave without a reason to come back. The ENDING RULES (from tonight) attack likes and sends; nothing yet attacks follows. That's the gap this session goes after.

**Decisions and actions**
1. Started the one experiment: **"Follow promise"** (PLAYBOOK → Experiments). Cheap, doesn't touch the on-screen ending rules, measurable with one API call per run.
2. **Found an operational risk**: the Instagram connector's plan allows 30 calls a day across all three sessions; it ran out at 7:35 PM today, so this session couldn't read account-level insights (follows, profile visits). Added an API-budget note to PLAYBOOK → How to publish (bulk calls, ~12 per reel run, YouTube first if blocked). Upgrading costs money, so it's the owner's call.
3. Queue refilled for 9–10 Dec (TOPICS.md): IPL trade-deadline (conditional on a big trade), gold-before-the-Fed fallback, the Fed's result for gold on 10 Dec, BGMI Air launch day; Tata item marked [skip]; watch list for the Sri Lanka ODIs (13 Dec) and auction day (16 Dec).
4. Viral/format check skipped today (time went to the follower finding and the queue); first thing tomorrow.

**For the owner (only he can do these)**
- **Bio**: it says "One explainer a day" but the page posts two, and it doesn't say what the page covers. Suggested: "The money story behind India's headlines 🇮🇳 Rupee, fuel, gold, cricket, games. 2 explainers a day. No opinions 👇" (no tool can edit the bio).
- **Pin 3 reels** to the top of the grid so profile visitors see the best first: Dhoni → SA20, IPL's ₹484 crore cheque, India's oil lasts 10 days (no tool can pin).
- **Instagram connector limit**: 30 calls/day on the free plan; Pro is US$9.90/month for 1,000/day. Not needed yet if runs stay within budget; flagged because a reel run that hits the limit can't publish to Instagram.
- **Facebook**: if the account is linked to a Facebook Page, turning on Instagram's setting to share reels to Facebook automatically (in Accounts Center's sharing settings) adds a second free audience for every reel.

**Check tomorrow**: followers (vs 12); oil glut's 4 h and 22 h skip rate, likes and shares (the first ENDING RULES reel); whether the IPL trade window produced a big trade by the 9 Dec deadline; the viral/format scan (what Indian explainer, money, cricket and gaming reels are doing well this week).
