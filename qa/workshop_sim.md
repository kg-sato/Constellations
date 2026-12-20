# Wing Workshop cost sim (2026-12-20)

`python tools/playtest_sim.py 60 100 --workshop --seeds 1000,5000,9000`: 100 players per skill (casual, average, keen, trainer) for 60 minutes, the same seeds twice. Before: today's flight, with the Wing Power reach bonus as at commit 9a8055e. After: no reach bonus; each player buys the cheapest Workshop level under the wing tier's cap whenever affordable; the glide adds glideSeconds x maxSpeed x 0.7 after the rings, clouds and pickups (Wing Workshop task 4). Flights below are Good timing, full power, no pet speed. The tables are seed 1000's.

## Checks

- seed 1000: PASS section clear times within 15 % of today (worst 13.7 % over 44 mean clear times)
- seed 1000: PASS a full Workshop adds at most one wing tier: at every tier it flies no farther than today's next tier when bought (12 tiers reached)
- seed 1000: PASS level n costs 2-4 minutes of the Wing Power average players earn on tier n (12 levels)
- seed 5000: PASS section clear times within 15 % of today (worst 6.0 % over 44 mean clear times)
- seed 5000: PASS a full Workshop adds at most one wing tier: at every tier it flies no farther than today's next tier when bought (12 tiers reached)
- seed 5000: PASS level n costs 2-4 minutes of the Wing Power average players earn on tier n (12 levels)
- seed 9000: PASS section clear times within 15 % of today (worst 5.1 % over 44 mean clear times)
- seed 9000: PASS a full Workshop adds at most one wing tier: at every tier it flies no farther than today's next tier when bought (12 tiers reached)
- seed 9000: PASS level n costs 2-4 minutes of the Wing Power average players earn on tier n (12 levels)

## Costs (Wing Power a level, the same for all three stats)

| level | Wing Power a minute on that tier (average) | (trainer) | cost | minutes of average play |
|---|---|---|---|---|
| 1 | 46 | 50 | 130 | 2.8 |
| 2 | 347 | 433 | 1,100 | 3.2 |
| 3 | 2,045 | 2,559 | 6,300 | 3.1 |
| 4 | 17,706 | 27,918 | 45,000 | 2.5 |
| 5 | 113,103 | 131,295 | 370,000 | 3.3 |
| 6 | 173,749 | 306,510 | 570,000 | 3.3 |
| 7 | 643,564 | 928,567 | 1,800,000 | 2.8 |
| 8 | 1,490,653 | 1,821,011 | 4,600,000 | 3.1 |
| 9 | 2,474,114 | 2,841,202 | 7,800,000 | 3.2 |
| 10 | 3,878,342 | 4,183,135 | 13,000,000 | 3.4 |
| 11 | 5,869,090 | 6,068,529 | 18,000,000 | 3.1 |
| 12 | 9,309,597 | 9,013,172 | 28,000,000 | 3.0 |

## Section clear times, before and after

Mean time to first reach a section, over all players (one who never got there counts as the run's end), for the sections at least half the players reach today. The medians beside them jump by a whole flight where the times split into two groups (section 3: tier 2 bought on one flight or the next), so the check uses the mean.

| skill | section | before | after | change | median before | median after |
|---|---|---|---|---|---|---|
| casual | section 2 | 0:32 | 0:33 | +2 % | 0:22 | 0:22 |
| casual | section 3 | 2:11 | 2:14 | +3 % | 2:17 | 2:17 |
| casual | section 4 | 5:27 | 5:38 | +3 % | 5:24 | 5:47 |
| casual | section 5 | 8:10 | 7:46 | -5 % | 7:37 | 7:33 |
| casual | section 6 | 10:35 | 10:24 | -2 % | 10:34 | 10:25 |
| casual | section 7 | 14:04 | 13:38 | -3 % | 14:16 | 14:00 |
| casual | section 8 | 15:54 | 15:32 | -2 % | 15:55 | 15:59 |
| casual | section 9 | 19:55 | 19:30 | -2 % | 20:06 | 19:32 |
| casual | section 10 | 22:58 | 22:15 | -3 % | 23:00 | 22:39 |
| casual | section 11 | 24:41 | 24:11 | -2 % | 24:28 | 24:43 |
| casual | section 12 | 26:17 | 25:55 | -1 % | 26:16 | 26:05 |
| average | section 2 | 0:26 | 0:26 | -0 % | 0:22 | 0:22 |
| average | section 3 | 1:58 | 2:01 | +3 % | 2:10 | 2:10 |
| average | section 4 | 4:56 | 4:56 | +0 % | 5:02 | 5:06 |
| average | section 5 | 6:17 | 6:12 | -1 % | 6:15 | 6:19 |
| average | section 6 | 8:48 | 8:43 | -1 % | 8:33 | 8:37 |
| average | section 7 | 11:12 | 10:57 | -2 % | 10:59 | 10:56 |
| average | section 8 | 13:00 | 12:53 | -1 % | 13:08 | 12:59 |
| average | section 9 | 16:39 | 16:38 | -0 % | 16:31 | 16:22 |
| average | section 10 | 18:38 | 18:33 | -0 % | 18:02 | 18:23 |
| average | section 11 | 20:37 | 20:29 | -1 % | 20:48 | 20:10 |
| average | section 12 | 22:00 | 21:55 | -0 % | 22:11 | 21:23 |
| keen | section 2 | 0:24 | 0:24 | -0 % | 0:23 | 0:23 |
| keen | section 3 | 1:39 | 1:41 | +1 % | 1:28 | 1:29 |
| keen | section 4 | 4:17 | 4:32 | +6 % | 4:31 | 4:42 |
| keen | section 5 | 4:52 | 5:09 | +6 % | 5:00 | 5:15 |
| keen | section 6 | 7:10 | 7:40 | +7 % | 7:09 | 7:40 |
| keen | section 7 | 8:44 | 9:20 | +7 % | 8:48 | 9:05 |
| keen | section 8 | 10:27 | 11:22 | +9 % | 10:29 | 11:22 |
| keen | section 9 | 13:14 | 15:03 | +14 % | 13:21 | 15:12 |
| keen | section 10 | 14:36 | 16:13 | +11 % | 14:26 | 16:24 |
| keen | section 11 | 16:26 | 18:03 | +10 % | 16:49 | 18:04 |
| keen | section 12 | 17:16 | 18:52 | +9 % | 17:43 | 18:58 |
| trainer | section 2 | 0:26 | 0:26 | -0 % | 0:22 | 0:22 |
| trainer | section 3 | 2:30 | 2:36 | +4 % | 2:51 | 2:52 |
| trainer | section 4 | 6:35 | 6:40 | +1 % | 6:59 | 7:05 |
| trainer | section 5 | 8:34 | 8:41 | +1 % | 8:17 | 8:32 |
| trainer | section 6 | 11:52 | 11:44 | -1 % | 11:30 | 11:36 |
| trainer | section 7 | 14:35 | 14:04 | -4 % | 14:44 | 13:58 |
| trainer | section 8 | 17:16 | 16:37 | -4 % | 17:12 | 16:23 |
| trainer | section 9 | 21:40 | 21:25 | -1 % | 22:03 | 21:46 |
| trainer | section 10 | 24:23 | 24:04 | -1 % | 24:52 | 24:05 |
| trainer | section 11 | 26:42 | 26:23 | -1 % | 26:53 | 26:40 |
| trainer | section 12 | 28:36 | 28:19 | -1 % | 29:28 | 28:30 |

## One wing tier

| tier | today's flight when bought | full Workshop | today's next tier when bought | share of the gap a full Workshop uses | Wing Power held when bought | full Workshop up to this tier costs |
|---|---|---|---|---|---|---|
| 1 | 450 | 475 | 986 | 5 % | 0 | 390 |
| 2 | 986 | 1,077 | 1,663 | 13 % | 69 | 3,690 |
| 3 | 1,663 | 1,813 | 2,549 | 17 % | 1,238 | 22,590 |
| 4 | 2,549 | 2,776 | 3,586 | 22 % | 9,016 | 157,590 |
| 5 | 3,586 | 3,887 | 4,456 | 35 % | 75,664 | 1,267,590 |
| 6 | 4,456 | 4,826 | 6,004 | 24 % | 587,990 | 2,977,590 |
| 7 | 6,004 | 6,616 | 7,460 | 42 % | 1,188,352 | 8,377,590 |
| 8 | 7,460 | 8,365 | 9,055 | 57 % | 2,757,130 | 22,177,590 |
| 9 | 9,055 | 10,358 | 10,813 | 74 % | 5,271,815 | 45,577,590 |
| 10 | 10,813 | 11,850 | 11,850 | 100 % | 10,941,772 | 84,577,590 |
| 11 | 11,850 | 11,850 | 11,850 | 0 % | 25,417,166 | 138,577,590 |
| 12 | 11,850 | 11,850 | no player bought tier 13 | | 64,378,787 | 222,577,590 |

## Catch-up for old balances (decision, 2026-12-20)

Hand-written after the final review (M2); `tools/playtest_sim.py --workshop` keeps this section when it rewrites the file. **Owner to accept or ask for a fix.** No balance value changed with it.

- **Decision: no cap on the first-visit catch-up.** The median player holds 64.4M Wing Power when buying tier 12 (table above); one full stat costs 74.2M and all three 222.6M. A median tier-12 veteran therefore buys about one stat at once, which gives back roughly the old +25 % reach and not more. The tier caps already bound the rest.
- **What it leaves: low-tier veterans with big balances.** The tier cap stops them from buying back the whole old bonus. The old bonus was `min(25 %, 5 % x log10(1 + WP / 100))`. A full Workshop at cap T flies `(1 + T/60) x ((1 + T/60) + 0.175 T / stamina_T) - 1` farther (Top Speed and Wing Size +T/60 each, the glide 0.25 T seconds at 0.7 pace; stamina_T = the tier's StaminaSeconds).

| tier | full Workshop at the cap | the old bonus was larger above |
|---|---|---|
| 1 | +5.7 % | about 1.3K Wing Power |
| 2 | +10.5 % | about 12.4K |
| 3 | +15.2 % | about 107K |
| 4 | +19.6 % | about 819K |
| 5 | +24.0 % | about 6.3M |

From tier 6 a full Workshop (+28.7 %) passes the old +25 %. Example: a tier-3 player holding 1M Wing Power had +20 % and can now reach +15.2 %, about 4 % less reach until their next wing tier raises the cap.
