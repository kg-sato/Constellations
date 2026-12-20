# Wing Workshop cost sim (2026-12-19)

`python tools/playtest_sim.py 60 30 --workshop`: 30 players per skill (casual, average, keen, trainer) for 60 minutes, the same seeds twice. Before: today's flight, with the Wing Power reach bonus as at commit 9a8055e. After: no reach bonus; each player buys the cheapest Workshop level under the wing tier's cap whenever affordable; the glide adds glideSeconds x maxSpeed x 0.7 (Wing Workshop task 4). Flights below are Good timing, full power, no pet speed.

## Checks

- PASS section clear times within 15 % of today (worst 9.3 % over 44 mean clear times)
- PASS a full Workshop adds at most one wing tier: at every tier it flies no farther than today's next tier when bought (12 tiers reached)
- PASS level n costs 2-4 minutes of the Wing Power average players earn on tier n (12 levels)

## Costs (Wing Power a level, the same for all three stats)

| level | Wing Power a minute on that tier (average) | (trainer) | cost | minutes of average play |
|---|---|---|---|---|
| 1 | 43 | 47 | 130 | 3.0 |
| 2 | 355 | 426 | 1,100 | 3.1 |
| 3 | 2,094 | 2,550 | 6,300 | 3.0 |
| 4 | 14,873 | 29,567 | 45,000 | 3.0 |
| 5 | 124,294 | 129,843 | 370,000 | 3.0 |
| 6 | 191,394 | 316,497 | 570,000 | 3.0 |
| 7 | 601,219 | 957,724 | 1,800,000 | 3.0 |
| 8 | 1,544,170 | 1,919,128 | 4,600,000 | 3.0 |
| 9 | 2,611,000 | 2,880,085 | 7,800,000 | 3.0 |
| 10 | 4,184,936 | 4,170,905 | 13,000,000 | 3.1 |
| 11 | 5,985,776 | 5,916,020 | 18,000,000 | 3.0 |
| 12 | 9,347,677 | 8,683,919 | 28,000,000 | 3.0 |

## Section clear times, before and after

Mean time to first reach a section, over all players (one who never got there counts as the run's end), for the sections at least half the players reach today. The medians beside them jump by a whole flight where the times split into two groups (section 3: tier 2 bought on one flight or the next), so the check uses the mean.

| skill | section | before | after | change | median before | median after |
|---|---|---|---|---|---|---|
| casual | section 2 | 0:37 | 0:40 | +7 % | 0:22 | 0:22 |
| casual | section 3 | 2:15 | 2:16 | +1 % | 2:18 | 2:18 |
| casual | section 4 | 5:14 | 5:23 | +3 % | 5:14 | 5:20 |
| casual | section 5 | 7:54 | 7:49 | -1 % | 7:40 | 7:44 |
| casual | section 6 | 10:05 | 10:16 | +2 % | 10:00 | 10:17 |
| casual | section 7 | 13:43 | 13:31 | -1 % | 14:16 | 14:03 |
| casual | section 8 | 15:10 | 15:13 | +0 % | 15:06 | 15:41 |
| casual | section 9 | 18:31 | 19:28 | +5 % | 18:01 | 19:39 |
| casual | section 10 | 21:43 | 22:27 | +3 % | 22:22 | 22:58 |
| casual | section 11 | 23:31 | 24:13 | +3 % | 23:36 | 24:13 |
| casual | section 12 | 25:10 | 26:06 | +4 % | 25:09 | 26:06 |
| average | section 2 | 0:28 | 0:28 | -0 % | 0:22 | 0:22 |
| average | section 3 | 1:55 | 1:56 | +1 % | 1:38 | 2:08 |
| average | section 4 | 4:41 | 4:39 | -1 % | 4:33 | 4:30 |
| average | section 5 | 6:12 | 6:07 | -1 % | 6:00 | 5:45 |
| average | section 6 | 8:35 | 8:44 | +2 % | 8:26 | 8:43 |
| average | section 7 | 11:02 | 11:07 | +1 % | 10:42 | 11:29 |
| average | section 8 | 12:38 | 12:52 | +2 % | 12:47 | 12:39 |
| average | section 9 | 16:16 | 15:59 | -2 % | 15:48 | 16:18 |
| average | section 10 | 18:01 | 17:56 | -0 % | 18:02 | 17:41 |
| average | section 11 | 19:59 | 19:47 | -1 % | 20:48 | 19:49 |
| average | section 12 | 21:18 | 21:24 | +0 % | 22:11 | 21:52 |
| keen | section 2 | 0:23 | 0:23 | -0 % | 0:23 | 0:23 |
| keen | section 3 | 1:39 | 1:42 | +3 % | 1:28 | 1:29 |
| keen | section 4 | 4:12 | 4:26 | +6 % | 4:31 | 4:39 |
| keen | section 5 | 4:47 | 4:59 | +4 % | 4:39 | 5:08 |
| keen | section 6 | 7:13 | 7:17 | +1 % | 7:21 | 7:16 |
| keen | section 7 | 8:37 | 8:49 | +2 % | 8:56 | 9:04 |
| keen | section 8 | 10:10 | 10:55 | +7 % | 10:08 | 11:16 |
| keen | section 9 | 12:53 | 14:05 | +9 % | 12:59 | 14:13 |
| keen | section 10 | 14:17 | 15:34 | +9 % | 13:51 | 15:47 |
| keen | section 11 | 16:12 | 17:31 | +8 % | 15:37 | 17:35 |
| keen | section 12 | 17:03 | 18:20 | +8 % | 16:44 | 18:28 |
| trainer | section 2 | 0:29 | 0:29 | -0 % | 0:22 | 0:22 |
| trainer | section 3 | 2:23 | 2:29 | +5 % | 1:59 | 2:50 |
| trainer | section 4 | 5:55 | 6:10 | +4 % | 6:11 | 6:19 |
| trainer | section 5 | 7:57 | 7:52 | -1 % | 8:09 | 8:14 |
| trainer | section 6 | 11:09 | 11:21 | +2 % | 11:20 | 11:33 |
| trainer | section 7 | 13:52 | 14:02 | +1 % | 13:45 | 14:43 |
| trainer | section 8 | 16:34 | 16:38 | +0 % | 16:46 | 16:07 |
| trainer | section 9 | 21:15 | 21:11 | -0 % | 22:58 | 21:12 |
| trainer | section 10 | 23:42 | 23:40 | -0 % | 24:42 | 23:52 |
| trainer | section 11 | 26:24 | 26:09 | -1 % | 28:01 | 26:12 |
| trainer | section 12 | 28:07 | 28:04 | -0 % | 29:27 | 28:30 |

## One wing tier

| tier | today's flight when bought | full Workshop | today's next tier when bought | share of the gap a full Workshop uses | Wing Power held when bought | full Workshop up to this tier costs |
|---|---|---|---|---|---|---|
| 1 | 450 | 475 | 985 | 5 % | 0 | 390 |
| 2 | 985 | 1,077 | 1,662 | 14 % | 66 | 3,690 |
| 3 | 1,662 | 1,813 | 2,548 | 17 % | 1,194 | 22,590 |
| 4 | 2,548 | 2,776 | 3,578 | 22 % | 8,858 | 157,590 |
| 5 | 3,578 | 3,887 | 4,457 | 35 % | 67,907 | 1,267,590 |
| 6 | 4,457 | 4,826 | 6,012 | 24 % | 594,930 | 2,977,590 |
| 7 | 6,012 | 6,616 | 7,460 | 42 % | 1,284,282 | 8,377,590 |
| 8 | 7,460 | 8,365 | 9,058 | 57 % | 2,760,364 | 22,177,590 |
| 9 | 9,058 | 10,358 | 10,813 | 74 % | 5,366,680 | 45,577,590 |
| 10 | 10,813 | 11,850 | 11,850 | 100 % | 11,124,072 | 84,577,590 |
| 11 | 11,850 | 11,850 | 11,850 | 0 % | 26,500,722 | 138,577,590 |
| 12 | 11,850 | 11,850 | no player bought tier 13 | | 64,648,601 | 222,577,590 |
