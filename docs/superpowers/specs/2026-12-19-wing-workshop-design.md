# Wing Workshop: training that grows your wings (design, 2026-12-19)

## Intent
The owner: training "gives you slight power"; make it "more creative such as training gives you other modifers too, like larger wings, more vfx, faster speed", meshing with the Sky Tree without overlapping it, and remake the training models.

Why it feels weak today: training pays only Wing Power, and Wing Power does two small, invisible things on a log curve (at most +25 % stamina at about 10 M, at most +1 luck at about 2e10; `LuckMath.luau:280-290`). Nothing grows on screen, and nothing in the game changes wing size or adds glide.

## Approaches considered
1. **Wing Workshop (picked by the owner).** Training earns Wing Power; Wing Power is spent at the pen's station on wing stats and unlocks effects. Biggest change; touches flight balance.
2. Milestone track: keep training as is, Wing Power totals unlock fixed rewards. Small, but tapping still feels weak and there is no choice.
3. Three drills: three mini-games, each training one stat. Most variety and most work; a possible later add-on to 1.

## The split rule (no overlap with the Sky Tree)
- **Money buys the Sky Tree: your pens and pets.** Income, Luck, Bag, Space stay as they are. The Training branch keeps its 15 levels and values (Wing Power per second while training) but is renamed **Tailwind**, so "Training" no longer names two things. It is how fast you earn Wing Power.
- **Wing Power buys the Workshop: your wings and your flight.** Nothing in the Workshop pays money, luck or pets; nothing in the Sky Tree changes wings or flight.

## Wing Power becomes a currency
- Spending lowers the balance. A new saved total, `WingPowerLifetime`, counts everything ever earned.
- The Wing Power luck bonus stays and reads the lifetime total, so spending never lowers luck.
- `WingPowerReachMult` (the hidden stamina bonus) is removed: Wing Size replaces it with a visible one.
- Old saves: lifetime = balance = today's Wing Power. Players lose no reach they had: their first Workshop levels are paid for out of that balance. (Builder: check whether a big old balance buys a whole stat at once and cap the first-visit catch-up if it looks wrong in the sim.)
  - Builder's decision (2026-12-20, final review M2; owner to accept or ask for a fix): no cap. The median Wing Power held when buying tier 12 is 64.4M, one full stat costs 74.2M and all three 222.6M, so a median tier-12 veteran buys about one stat: roughly the old +25 % and not more. The other edge stays: the tier cap stops a low-tier veteran with a big balance from buying back the whole old bonus (a full Workshop at the cap gives +5.7 % at tier 1, +10.5 % at 2, +15.2 % at 3, +19.6 % at 4 and +24.0 % at 5; e.g. a tier-3 player with 1M Wing Power had +20 % and now reaches +15.2 %, about 4 % less reach until their next wing tier). Table and formulas: `qa/workshop_sim.md`, "Catch-up for old balances".
- The 2x Wing Power pass, the 15-min 2x Training boost and the free playtime 2x Training keep working: they speed up earning.

## Pacing: the cap rises with your wing tier (owner left it to me, 2026-12-19)
Each stat has 12 levels, one per wing tier, and a stat's level cap equals the equipped wing tier (WingsConfig has 12). Buying a wing tier unlocks the next level of all three stats, so Wing Power stays worth earning all game and the Workshop can never make the next wing tier pointless. Costs scale with the Wing Power income of that tier (the sim sets them). The screen shows the next level as "locked until tier N".

## Three wing stats (12 levels each; values are my calls, the sim may move them)
| Stat | Per level | At level 12 | What you see |
|---|---|---|---|
| Wing Size | +2.5 % wing scale, +1.67 % stamina | 1.30x wings, +20 % stamina | the wings on your back grow, in the hub and in flight |
| Top Speed | +1.67 % speed (added to SpeedPct) | +20 % | longer speed lines; the existing top-speed cap stays |
| Glide | +0.25 s glide-out | 3 s | when stamina hits 0 you glide on, slowing to about 40 % speed, before the fall |

- Glide is new: the run's distance includes the glide. The server budget (`LuckMath.FlightBudget`, `FlightServer`) adds the glide distance, so a gliding finish passes the distance check. The after-fall sequence (Aeolus's gust) starts when the glide ends.
- Balance target: a fully trained Workshop adds at most about one wing tier's worth of distance late in the game and never makes the next tier pointless early on. The sim (`tools/playtest_sim.py`) decides the costs and may trim the per-level values. Section clear times may move by at most about 15 % against today.
- Baseline (my call): "one wing tier" is measured against today's flight with its Wing Power reach bonus, since that bonus is removed. Today a full reach bonus already lets tier 11 hit the corridor's 11,850 cap, so the cap flattens the top anyway. If the sim must trim, it trims the distance part (stamina and speed per level) and keeps the visible part big: the wing scale, the speed lines and the glide shimmer stay as in the table.
- This lifts the economy freeze for flight distance only (pay per run follows distance); wing costs, pet odds and per-section pay rates stay as they are.

## Effect unlocks (cosmetic, by total Workshop levels 0-36)
| Levels | Effect |
|---|---|
| 3 | Feather Trail: a thicker tip trail in your wing colour |
| 9 | Flap Burst: a puff of feathers on launch and on each training flap |
| 18 | Wing Aura: a soft glow round the wings, in flight and in the hub |
| 27 | Halo Wake: a ring left behind at every Star Ring |
| 36 | Mythic Plumage: glowing edge feathers on the wings |

Each can be switched off in the Workshop. Other players see them.
- On every wing tier (my call): each effect is drawn per wing family, matching the tier's own Beat (feather, jet, crystal), and tinted with the tier's Trail colour. Feather Trail and Flap Burst shed feathers on feather wings, sparks on jet wings and shards on crystal wings; Mythic Plumage is a glowing edge on all of them. Workshop effects are added on top and never replace a tier's own trail or tip particles, which the player bought with money.

## The upgrade moment (the owner's cutscene standard)
Buying a level plays a short beat at the station, about 2.5 s: the character steps up and spreads its wings, the camera follows, the wing grows (or the speed lines or the glide shimmer play), then the new value appears beside the character, one fact per beat. After the first time each stat, a tap skips it. Reduced Motion shortens it to the fact.

## The station (models remade)
- The TrainTower in front of every pen is replaced by a **Wing Workshop**: a mythic feather forge with the training vent kept in front, a wing stand that shows your own wings at their trained size with your unlocked effects (the live preview, since ParticleEmitters don't render in UI ViewportFrames), and three stat banners or gauges that light up by level.
- The flap game stays, so the forge carries its moving parts under the names gate0 (rows 408-436) and TrainingClient's rig table expect: the climb target about 5.5 studs over the vent becomes a glowing feather on the forge's chimney, the prize star stays the gauge's goal, and the five crest stars sit on the forge's crown. This also answers the open "Still not unique enough… models have to be high quality" mark on Star Climb: the tower is replaced, not re-dressed.
- Built like `tools/art/hub_train.py` (new `tools/art/hub_workshop.py`, headless Blender), uploaded with `tools/oc_upload.py`, logged in `assets/uploads.json`.
- Limits: the existing station spot (`WorldConfig.Train`), at most 26 parts per pen, nothing collidable (gate0), the hub spatial rules and `tools/hub_layout_check.py`.

## Popups show the station
Owner (2026-12-19): "make sure that the popup uses the training stations model instead of the icon". The TRAIN offer card (`src/client/UI/OfferCard.luau`, "TRAIN YOUR WINGS!") and every other popup that points at training or the Workshop show the remade station model turning in a ViewportFrame, lit and outlined like the menu pets, in place of the icon.

## Training itself
The flap game at the vent stays (taps, gust gauge, five stars). Its HUD shows Wing Power as a balance and a "next upgrade" bar for the cheapest Workshop level, replacing the old "next step" bar. A TRAIN offer and the Wing Shop keep sending players there.

## The Workshop screen
Opened from the station's prompt and from the training HUD. 3D slab look like the other windows: three stat cards (level, now and next value, cost, UPGRADE), the effect track along the bottom with toggles. Scale-only UI, phone first, UIValidate and the probe at 0.

## Goals, non-goals, anti-goals
- Goals: training visibly changes your wings and how you fly; one clear rule for what Wing Power buys versus money.
- Non-goals: the three drills (later), new paid products, wing tier or pet odds changes.
- Anti-goals: Workshop stats that outclass wing tiers; training as a mandatory grind; a second "Training" label anywhere.

## Build order
1. Storyboards first (owner gate), in `qa/canvas/9-training/v2-*`: the Workshop screen, each stat's upgrade moment, the glide-out in flight, the effect unlocks, the station concept.
2. Server and data: Wing Power as a currency with the lifetime total, the Workshop levels in the profile, the purchase action (server-validated), the glide in the flight budget, the sim pass for costs.
3. Station model and wing scaling (the wing model scales at runtime with its Motor6D offsets).
4. Client: Workshop screen, upgrade moment, glide-out flight, effects, Tailwind rename.
5. Sound for the upgrade beats.

## Verification
gate0 rows for the Workshop ladders (going up, caps), the lifetime total and the glide budget; the sim report before and after; luau_blocks, ship.py, 0 console errors; Play paths: buy each stat, glide-out finish accepted by the server, old save migration, effects toggled; captures on PC and phone in `qa/canvas/9-training/`.

## Left to the builder
Exact costs and any trimmed values (from the sim); the station's shape within its limits; screen layout details within the TSR rules.
