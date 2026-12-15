# Day 11 roadblock report (robot playtest beside the owner's Snipe for Baddies log)

Sources: `qa/playtest/day11b.md` (the robot plays the real game for 30 minutes on a new save, average skill, never dives
early), `tools/playtest_sim.py 45 30` (30 simulated players, 45 minutes, same config). The robot plays well, so a real
first-time player will be slower. Dates: run on 2026-12-15.

## Pace next to the Snipe log

| step | Snipe for Baddies (owner) | Constellation robot | sim median (30 players) |
|---|---|---|---|
| first upgrade | first gun 1:04 | Training 1 at 0:20 | - |
| 2nd + 3rd area | 3:20 | section 2 0:34, section 3 1:31 | - |
| first modifier | 5:06 | Golden at 5:21 | - |
| 4th area | ocean 9:30 | section 4 4:50 | - |
| 5th area | mountains 18:40 | section 5 6:21 | - |
| last area | Taiga 31:00 | section 6 11:04 | - |
| last wings | - | wings 5 at 16:55 (wings 6 not bought in 30 min) | wings 6 30:33 |
| first Mythic | - | none in 30 min | 33:34 (60 % of players by 45 min) |
| finished | 33:59 | still buying upgrades at 30:00 | last purchase 43:32 |

## The owner's Snipe points, checked in our game

| Snipe point | our game | status |
|---|---|---|
| no way out of shooting after walking in by accident | the launch pad has STEP OFF (X / B) and no re-entry for 1.5 s | in the code since Day 3; seen on screen in `qa/d11b` |
| chat alert too big | no chat alert in our game; the closest are the rare drop banners, remade (LuckBanner) | could not be matched |
| sound effects too rocky | the three stone impacts (rings, pickups, landing) were swapped for softer sounds | written; nobody has listened yet |
| falling animation error at the reveal | the Wake reveal's fall: reveal gate run below | see "Checks" |
| nerf training at start | Training ladder starts at x1, first level 150 Stardust | robot: Training 1 at 0:20 |
| RNG number missing in index / reveal / final screen | "1 in N" on the reveal card, the landing summary (new: "Best 1 in N"), the index (cell and detail), the bag card and the pen signs (new) | done |
| wall at 12:00 (training slower, multiplier behind) | no gap over 4 minutes without a purchase, section or goal for 87 % of simulated players; walls only after 40 min | none found before 40 min |
| stuck in one area 9 to 13 minutes | longest wait between sections: 4:43 (section 5 to 6); all six by 11:04 | none, but see "content ends at 11 min" |
| clicking the dummy should upgrade | the UPGRADE READY card buys a level on the spot; the Shop sells every ladder from anywhere | done |
| event quests give too little | chests and daily rewards now pay their base or minutes of pen income, whichever is more (x2 pass counted once) | done |
| luck wall at 27:30 | first Mythic median 33:34, Secret 20 % by 45 min | close to the Snipe curve; see below |
| range bar shows areas you cannot reach | our launch bar names only the section you will reach | no equivalent problem |
| sell guy not useful | no sell NPC: a full bag turns pets into Stardust | no equivalent |
| leaderboards too hidden | the game has no leaderboard at all | gap (not built tonight) |
| buggy character animations | pets: every trick runs (48 of 48); 21 of 24 gaits pass (two birds fixed tonight), AstroCat, LunarWolf and CosmicLion slide 0.05 to 0.08 studs | see "Checks" |

## Roadblocks the robot found

1. **No new pet after 15:03** (robot; 13 minutes until the end). Each landing draws only the deepest section's pet of
   each rarity (`LuckMath.ZonePool`), so a player who always flies to section 6 can never find the section 1 to 4 pets.
   In the sim, Sky Chick, Prism Fox, Sky Unicorn and Golden Robin were still missing for most players at 45 minutes.
   The only way is to dive early (Shift / the dive button) and land in that section; the index says "Land in Breeze
   Valley", the robot and the sim never do it. **Owner decision:** keep it (diving back is the challenge) or let a
   share of every landing (for example 20 %) draw from the lower sections whose pets are still missing.
2. **Content ends at 11 minutes**: all six sections by 11:04, last new wings 16:55. After that only ladder levels and
   luck. The 6th wings (80M) came at 30:33 in the sim.
3. **Too fast at the start**: 20 big steps came less than 25 s after the one before (section 1 and Training 1 at 0:20,
   wings 2 at 0:49). The Snipe log took 1:04 for its first upgrade. Left as it is on purpose (the first minute should
   reward fast); say if it should slow down.
4. **Time split**: 51 % flying, 40 % watching the reveal, 5 % aiming. The reveal is long next to the flight.

## Checks (Day 11 build)

Performance in the 30-minute run: 0 % slow frames, worst frame 24 ms, memory 3.23 to 3.35 GB, no script errors.
