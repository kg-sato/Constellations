# Constellation Day 9 plan

Written 2026-12-14 by the planner agent, from the files and the web only (no Studio, nothing in the repo changed).
Line numbers are from the tree as it stood then (Day 8 installed). Re-grep a symbol if a file has moved.
All paths are under `C:\Users\kgsat\Documents\Roblox\Games\Constellation`. Coordinates are studs, `(x, y, z)`; the
launch direction is -Z ("north" in this plan). Speeds are studs per second.

Three one-number switches let the owner overturn the biggest choices in the morning:
`WorldConfig.Hub.WalkSpeed` (28, was the engine's 16), `PetsConfig.RevealPlunge` (1.6; 0 brings back the mid-air
reveal) and `HubServer AUTO_COLLECT_SECONDS` (5).

---

## 1. Decisions made for the owner

| # | Decision | Reason |
|---|---|---|
| D1 | The launch pad, the corridor and Gate_1 do not move. The island shrinks from 220 x 220 to 200 x 200 and the plots, spawn and stations move in around the pad. | Moving the pad means moving `CorridorMath.ORIGIN`, the torii and all of section 1 (a frozen contract and a full corridor rebuild). Wrapping the hub round the pad gives the same result: the pad is now the middle of where players stand. |
| D2 | Layout "U": two plots west and two east of the pad, four in a row to the south, the spawn plaza 49 studs south of the pad, the Training Shrine and the Wing Shop on the plaza's west and east sides. | Worst walk from a plot to the pad falls from 10.6 s to 4.3 s, the best from 3.0 s to 1.0 s; both stations are 0.5 s from the spawn. It matches REF-001 (stalls in a central safe zone, plots round it). |
| D3 | Plot numbers run nearest first (1 and 2 beside the pad, 7 and 8 the far south corners). | `HubServer.assignPlot` already hands out the lowest free number, so the first players get the closest plots with no code change. |
| D4 | Hub walk speed 28 (engine default 16). Flight speed is not touched. | "The character is too slow" read as walking: flight speed times stamina is the pay per run, which is frozen. 28 crosses the new island in 7 s and does not break the pad's 18 / 20 stud enter and exit rings. |
| D5 | A top-centre offer card with a TELEPORT button appears when the next wing is affordable; the server moves the player (`HubAction "TeleportTo"`). Buying still needs the player to be at the shop. | This is what Throw Food For Animals does (section 2.0). Keeping the "be at the shop" rule keeps `BuyWing` unchanged and the station meaningful. |
| D6 | The same card offers the Training Shrine on every third return to the hub when no wing is affordable. A TRAIN button in the Wings screen teleports on demand. | Training costs nothing, so "when you can afford it" has no trigger of its own. A paced offer plus an always-there button gives easy access without a new HUD button on phones. |
| D7 | Pedestals fill by themselves: the top earners among the pets that are not equipped always stand on the unlocked pedestals. No button press. | The owner asked for no manual placing. Neither reference game is fully automatic (both use a one-press "Equip Best"); this goes one step further on purpose. Equip Best stays for the equip slot. |
| D8 | The manual pedestal controls leave the UI (PLACE ON / REMOVE / slot picker / pedestal prompt). `SetPedestals` stays in the remote whitelist as a harmless no-op. | Auto-placement would undo any manual choice at once. Keeping the action name keeps the fuzz gate and the soak test green. |
| D9 | Equipping or merging a pet that stands on a pedestal is now allowed (the pedestals refill). Deleting a placed pet is still refused. | With auto-placement the best pets are always placed, so the old refusals would block equip and merge. The delete rule still protects the top earners from a bulk delete. |
| D10 | Pedestal Stardust is banked for the player every 5 s while they are in the hub (and on return from a run). The per-second rate is unchanged. | Today income only reaches the wallet when the owner stands within 7 studs of a pedestal; no menu collects it. With nothing left to do at the plot, walking there to collect is the same tedium. |
| D11 | One pedestal per pet whatever its size. The 10 pedestals get different floor space ("bays"): one centre stage 20 studs wide, two of 12, two of 11, one of 9, four of 5 to 6. The biggest pets get the biggest bays. A pet too big for its bay is drawn smaller, but never below 1.3 x (Giant) or 1.6 x (Colossal), and its label always shows its true size. | Both reference games use one slot per animal and let big ones overlap. Ten Colossal dragons (20 studs each) cannot fit a 44 x 44 plot, so a clamp is needed; the floors keep Normal < Giant < Colossal readable. |
| D12 | The pedestal label gains a line with the size and mutation and their income multipliers, for example "GIANT x2.5 - GOLDEN x2". | Answers "how do pedestals account for size and lucky rolls" on the object itself. |
| D13 | "1 in N" on the reveal card = species chance at the luck of that roll (the full zone table, the one the Odds screen shows) x size chance x mutation chance. A roll forced by pity or a guarantee is tagged GUARANTEED. | These are the numbers `LuckMath` and `OddsScreen` use. Showing "1 in 1.1" for a pity Legendary would be true but useless; showing "1 in 250" with no mark would hide that it was guaranteed. |
| D14 | The reveal becomes: stall, a 1.6 s plunge to a landing isle under the stall point, the pets walk up, the card, the summary on the ground, return. Every reveal is 1.6 s longer than today. | The owner's request. The isle is built on the client, under where the run ended, so there is no teleport, no streaming wait and no world part cost. The ladder, the tier set-pieces and the hold keep their lengths, so the server timing is today's plus one constant. |
| D15 | Pets approach with a per-species procedural gait (trot, bound, hop, stomp, slide; the 12 flying species glide). Nobody rides a pet any more. | Checked: no pet has separate legs or a walk cycle (6 have one merged `Legs` part, 1 has `Feet`, the rest have legs fused into the body). The pets must stay as they are. Dropping the ride removes the hidden-rider and foot faults. |
| D16 | Lower-rarity pets of a multi-pet landing walk up first; the rarity ladder then plays on the ground while the rarest pet approaches as a dark silhouette. | Keeps "rarest last" and ties the ladder's suspense to a shape walking toward the player. |
| D17 | No full-screen flash or nova while a pet is in close-up: bursts fire at the summoning spot 18+ studs away, behind the pet, and at least 0.5 s before the close-up; the light rig for Legendary and Mythic drops to 0.65 x. | Fixes "Epic's white flash hides the pet" and the overexposed Cosmic Lion and Storm Dragon. |
| D18 | Animated skies = a slow sway of the painted skybox, a drifting layer of voxel clouds (hub and sections 1 to 3), a twinkle dome (sections 4 to 6). No engine `Clouds` object. | Cheap on phones and on style; volumetric clouds are realistic, not stepped cubes. |
| D19 | One art style: stepped small cubes with stud accents (the hub, the pets, the section walls, the sky props). Smooth and faceted meshes are remade under the same asset names. | Same names mean no builder code changes and `tools/vox_swap.py` can restore any of them. |
| D20 | No profile field is added or changed. | Saves load as they are; `PlotSlots` is only re-arranged by the same rule Equip Best used. |
| D21 | A stall above the hub island (the first 21 studs of a flight, possible on a 10 % power launch) lands on the hub lawn in front of the pad instead of on an isle. | An isle there would sit inside the island's underside. |

Income effect of D7, D10 and D11, exactly: the per-pet rate (`LuckMath.PedestalIncome`) is unchanged and the size
(x1 / x2.5 / x6) and mutation (x2 to x8) multipliers are unchanged. The pedestal set is the one Equip Best already
picks (top earners among the pets not equipped), so a player who used Equip Best earns exactly the same per hour
(+0.0 %). A player who never placed pets goes from 0 to that same ceiling. Collection changes when the Stardust is
spendable, not how much there is.

Run pace effect of D14: +1.6 s per landing. On a tier 1 loop of about 19.8 s that is 8 % fewer runs per hour; on a
tier 6 two-pet loop of about 28.6 s, 5.6 %. The shorter hub walks do not offset it (the return point was already 7
studs from the pad). If the owner wants the old pace: `HERO_HOLD` for Common and Uncommon 2.2 / 2.3 to 1.6 / 1.7 and
`RevealPlunge` 1.4 gives back 0.8 s. Not done tonight: it changes five timing checks for a taste call.

---

## 2. The work, in build order

New surface in total: one HubAction name (`TeleportTo`, no new remote instance); pedestal attributes `PetSize`,
`Bay`, `ShownTop`; `RolledPet` fields `Chance`, `OneIn`, `Guaranteed`; config `WorldConfig.Hub.WalkSpeed`,
`WorldConfig.PlotCFrame`, `WorldConfig.PedestalLayout`, `PetsConfig.Footprint`, `PetsConfig.RevealPlunge`; modules
`shared/PedestalPlan`, `client/UI/OfferCard`, `client/Pets/LandingGround`, `client/Flight/SkyMotion`. No profile
field.

### 2.0 What the reference games do (read 2026-12-14)

Opened by me:
- `https://allthings.how/throw-food-for-animals-all-food-items-and-shop-prices/` (updated 31 Oct 2026). Confirms
  the card: "NEW FOOD UNLOCKED!", "YOU CAN NOW BUY", item, price, its own Shop button. It does not say the button
  teleports.
- `https://create.roblox.com/docs/reference/engine/classes/Sky`. Confirms `Sky.SkyboxOrientation: Vector3`; the
  official sample writes it every Heartbeat.

Read by a research sub-agent (video frames and pages; I did not watch the videos myself, treat as claims):
- Throw Food For Animals (place 120219252362013). Top-centre card when cash reaches a price (nothing at $3.82K,
  card at $4.06K for a $4K item). Green button UPGRADE or SHOP. On press: a white flash of about 0.35 s, then the
  player stands at the buy pad or stall with the shop open; it does not buy. Closes by X or after about 7.5 s; one
  card at a time; an ignored card came back about 36 s later. Videos: youtube.com/watch?v=FX-MHM1TfZw at 1:03,
  v=nbuuDd4NXHQ at 3:05, 12:47, 13:44, 15:50, v=55cCOFQ6pzk at 7:21.
- Throw Food For Animals placement: not automatic. Catches go to the backpack; "EQUIP BEST" is a manual press; a
  full plot shows "Your plot is full!". One slot per animal; big ones overlap the fence. Label: mutation, name, size,
  income. "1 in N" counts up at the catch and combines species, mutation and size odds (throwfoodforanimals.site,
  "rarest animals", 30 Oct 2026; v=ipiM4-jDuXc at 7:09).
- Steal An Egg (place 107778070777162). No affordable-teleport card found in three sampled runs; the upgrade sign
  shows a red "!" and a green price instead (v=yLKQqHpQ76g at 3:52). Hatched pets wait in the hotbar; "Equip Best"
  fills the pen and swaps weaker pets out; a huge pet still takes one slot. No "1 in N" at hatch.
- Relative: Steal a Brainrot units walk to the base and take a free slot by themselves (Fandom "Base").

Not confirmed anywhere: the card's re-show rule, the SHOP teleport in a second video, phone layouts, behaviour on the
newest builds. The plan below follows the owner's description where the sources stop.

### Step A. Walk speed and automatic collection (server, 20 minutes)

Player sees: the character runs at 28; Stardust from pets ticks into the wallet every 5 s in the hub and in one
lump on return from a run.

Changes:
- `src/shared/Config/WorldConfig.luau:9-20` add `WalkSpeed = 28` to `Hub`.
- `src/server/Systems/HubServer.luau:1442` (`Init`): `game:GetService("StarterPlayer").CharacterWalkSpeed =
  WorldConfig.Hub.WalkSpeed`, and set it once on any character that already exists. Set it nowhere else: a
  Humanoid born with 28 has no later server write, so `FlightClient.lockMove` (`FlightClient.luau:524-546`, saves and
  restores `WalkSpeed`) keeps working and a first-run player placed on the pad cannot be unlocked by a late
  replicated value.
- `HubServer.luau:39` replace `AUTO_COLLECT_RADIUS = 7` with `AUTO_COLLECT_SECONDS = 5`. In `tickPlayer`
  (`:1337-1356`) keep the accrual loop (`:1343-1349`), drop the `xzDist ... <= AUTO_COLLECT_RADIUS` test
  (`:1350-1352`) and the `hrp` / `plot` locals, add `st.collectAcc += dt` and, when `st.collectAcc >=
  AUTO_COLLECT_SECONDS and inHub(player)`, reset it and call the existing `collect(player, data, 1, PEDESTALS)`
  (`:793-802`). Add `collectAcc = 0` to the state table at `:1215` and to the `PlayerState` type (`:27`; step D adds
  `lastTeleport: number?` there too). `pedestalPos` (`:245-251`) loses its last
  caller: delete it.
- `src/client/UI/WorldBillboards.luau:173-176` drop the "pending" suffix (it never passes 5 s of income now).

Depends on the old values: nothing reads `AUTO_COLLECT_RADIUS` outside the tick. `AnalyticsManager` already batches
economy events (header lines 5-12), so one `AddStardust` per 5 s per player is inside its budget.

Edge cases: banked `PendingStardust` in old saves pays out on the first collection (the player's own earnings).
Income keeps accruing in flight and is banked on return, so no "+N" floats appear over the flight HUD. In HudMode
"Dynamic" the hub chrome wakes on every gain (`DynamicHUDController.luau:583`), so it will no longer dim while pets
earn; accept tonight, or ignore gains under 1 % of the balance there.

Verify: `python tools/ship.py` (sync, gate0, compile, smoke) passes; in Play, `Humanoid.WalkSpeed` reads 28 on
spawn, 0 in the launch scene, 28 after Step Off; with one pet placed the `Stardust` attribute rises every 5 s while
the player stands at the spawn; `python tools/hub_cost.py 20` within 0.05 ms of the Day 8 figure.

### Step B. The hub re-layout (world rebuild, 90 minutes)

Player sees: the island in section 4. Spawn faces the pad 31 studs away, the shrine is on the left and the shop on
the right, plots ring the pad.

`src/shared/Config/WorldConfig.luau` (whole file, 63 lines):
- `Hub.FloorCenter = (0, 0, -10)`, `Hub.FloorSize = (200, 4, 200)` (x -100..100, z -110..90: the north edge stays
  at -110).
- `Hub.Spawn = CFrame.lookAt((0, 2, -26), (0, 2, -100))`.
- `Hub.Shrine = (-28, 2, -26)`, `Hub.WingShop = (28, 2, -26)`, `Hub.DailyChest = (0, 2, 3)`.
- `Hub.LaunchPad`, `LaunchPadRadius`, `StationRadius`, `TopY`, `ReturnPoint` unchanged.
- Plots: replace `FacingX` with `Facing: Vector3` and derive every centre from the plot size so plots can grow:
  ```lua
  local S, GAP = WorldConfig.PLOT_SIZE.X, 2
  local FRONT_X, NORTH_Z = 44, -80              -- west / east plot fronts; north edge of plots 1 and 2
  local colX, z1 = FRONT_X + S / 2, NORTH_Z + S / 2          -- 66, -58
  local z2 = z1 + S + GAP                                    -- -12
  local rowZ = NORTH_Z + 2 * S + GAP + 6 + S / 2             -- 38 (front edge 16)
  local inX, outX = 1 + S / 2, 1 + S + GAP + S / 2           -- 23, 69
  -- { centre x, centre z, facing }
  1 (-colX, z1, +X)  2 (colX, z1, -X)  3 (-colX, z2, +X)  4 (colX, z2, -X)
  5 (-inX, rowZ, -Z) 6 (inX, rowZ, -Z) 7 (-outX, rowZ, -Z) 8 (outX, rowZ, -Z)
  ```
- `WorldConfig.PlotCFrame(i) = CFrame.lookAt(c0, c0 + Facing)` with `c0 = (Center.X, 0, Center.Z)`. Plot-local
  coordinates `(u, v)`: `u` across, `v` positive toward the back; world = `PlotCFrame * Vector3.new(u, y, v)`.
- `WorldConfig.PedestalLayout` (studs for S = 44; multiply u, v and Bay by S / 44):

  | Slot | u | v | Bay (studs) | Pedestal scale K |
  |---|---|---|---|---|
  | 1 | 0 | 3 | 20 | 2.0 |
  | 2 | -13.5 | 14.5 | 12 | 1.5 |
  | 3 | 13.5 | 14.5 | 12 | 1.5 |
  | 4 | 0 | -15 | 9 | 1.25 |
  | 5 | -14.5 | -10 | 11 | 1.25 |
  | 6 | 14.5 | -10 | 11 | 1.25 |
  | 7 | -17 | 2.5 | 6 | 1 |
  | 8 | 17 | 2.5 | 6 | 1 |
  | 9 | -7.5 | -18.5 | 5 | 1 |
  | 10 | 7.5 | -18.5 | 5 | 1 |

  Checked by script: no two bays, pedestal blocks (4K square) or glow discs (6.2K) overlap; every block is inside
  the fence line (20.5 from the centre) and clear of the banner posts. With 4 unlocked the plot shows slots 1 to 4
  (centre, two back corners, front centre), which is symmetric.
- `PedestalPosition(i, k) = PlotCFrame(i) * Vector3.new(u, PLOT_TOP_Y, v)`; `BannerPosition` = local `(0, 18)`;
  `PlotSpawn` = local `(0, -21)` looking at the centre (no caller today; -18 would stand in pedestal 4).

`src/server/WorldBuilder/Plots.luau`:
- `:37` `fx` becomes `local pcf = WC.PlotCFrame(i)`, `local face = plot.Facing`.
- `:25, :51-88` per slot: `K = layout.K`; block size `PED_SIZE * K`; block and visual `CFrame.lookAt(at, at +
  face)`; `visual:ScaleTo(K)`; glow disc `6.2 * K`; `ped:SetAttribute("Bay", layout.Bay * S / 44)` and
  `ped:SetAttribute("PetSize", "Normal")`. Delete the `Util.Prompt` call (`:85`). Sign height `2.2` to `3.0`
  (`:87`) for the new third label line.
- `:92-115` fence: pivot the `PlotFence` model at `pcf` (it is built for 44; `fence:ScaleTo(S / 44)` if S differs)
  and place the three `FenceWall` parts in plot-local space: back wall `pcf * CFrame.new(0, h, half - inset)` size
  `(2 * sideOff + 1, wallH, 1)`; side walls `pcf * CFrame.new(+-sideOff, h, -0.55)` size `(1, wallH, 2 * (half -
  inset) - 1.1)`. The primitive fallback (`:117-134`) gets the same local-space treatment or is deleted.
- `:139-166` banner: `CFrame.lookAt(foot, foot + face)`.

`src/server/WorldBuilder/Hub.luau` (`buildCore`):
- `:118-123` before measuring the underside: `under:ScaleTo(size.X / 220)`.
- `:165-173` and `:226-229` the overhang tests compare an absolute Z with `hz`: use `p.Center.Z - centre.Z`. (No
  plot overhangs the new floor, so both lists come out empty.)
- `:268-273` runway unchanged (it now runs z -21.5 to -57.5). Chevrons: two, at `z1 + 6` and `z1 + 12` (-51.5,
  -45.5).
- `:276-285` lamps: two pairs at x +-8, z `z1 + 5.5` and `z1 + 13.5` (-52, -44).
- `:307-322` trees at (+-94, -58), (+-94, -12), (+-46, 75), (+-92, 75), (+-54, -94), (+-92, -94); hedges at
  (+-12, 76), (+-69, 68), (+-94, -35). Give them as absolute points; the old fractions land inside plots.
- `:326-341` dressing: planters (+-18.5, -36) and (+-18.5, -16); one bench pair (+-10, -6) facing -Z; the pad flag
  poles keep their formula ((+-26, -61)); the second pair moves from `spawnZ + 14` to (+-20, -8); crates and star
  statues keep their formulas ((+-10.5, 6) and (+-14.5, -46)). Drop the second bench pair.
- `:343-363` edge clouds, `:365-382` plaza and chest medallion: unchanged (they follow the config).
- `:391-407` walkways, replace with six parts (none overlap, checked):
  chest link `walk(0, -11.5, 0, -3.5, 5)` (existing formula); per side a plaza-to-station stub `walk(sx * 14.5,
  -26, sx * 24, -26, 5)` (tucks 0.5 under the station's front, as the old one did) and a plot frontage `walk(sx * 41, -80, sx * 41, 10.5, 5)`; one south lane `walk(-92, 13,
  92, 13, 5)`. `spineX = |plot 1 x| - S / 2 - 3`, `laneZ = plot 5 z - S / 2 - 3`.
- `buildShrine` (`:531-532`) and `buildWingShop` (`:586, :591`) need no change: the stations are still on -X / +X
  and face the axis.

Everything else that depends on the old coordinates:

| Where | Old | New |
|---|---|---|
| `src/client/CutsceneClient.luau:1756, 1769` | `CFrame.new(0, 7, 20)` | `WorldConfig.Hub.Spawn.Position + (0, 5, 0)` (needs a `WorldConfig` require) |
| `src/client/Flight/HubAmbience.luau:93` | motes box `(210, 24, 210)` at `(0, top + 14, 0)` | `(FloorSize.X - 10, 24, FloorSize.Z - 10)` at `(FloorCenter.X, top + 14, FloorCenter.Z)` |
| `src/client/Flight/HubAmbience.luau:313` | shop frame from the sign of X | still right, no change |
| `src/client/PetVisualController.luau:1092` | pedestal pet faces by the sign of X | `socket.WorldCFrame.LookVector` (south plots face -Z) |
| `src/server/Tests/ServerSoakTest.luau:167` | meet point `(0, TopY + 3, 10)` | `hubDef.Spawn.Position + (0, 3, 8)` |
| `src/client/TutorialClient.luau:158-173, 430` | reads `HUB.*` | no coordinate change (step 3 text changes in step C) |
| `src/server/WorldBuilder/Corridor.luau:153-155, 372` | Gate_1 9 studs inside the floor's north edge | value unchanged (-101); no Corridor rebuild. The pillars at x +-74 still stand on the floor |
| `HubServer.luau:1177-1179`, `FlightServer.luau:292, 497-499`, `FlightClient.luau:319, 502`, `CorridorVFXClient.luau:528-564` | read the config | no change |
| `FlightClient.luau` launch scene camera `SCENE_CAM (5.5, 2.2, 11.5)`, `SCENE_LOOK (0, 4.5, -18)` | offsets from the pad | no change |
| `src/client/UI/WorldBillboards.luau` station, plot and pedestal signs | found by model and part name | no coordinate change |
| `tools/gates/gate0.luau:102` | `Plots[1].Center.X == -85 ...` | `Plots[1].Center == Vector3.new(-66, 1, -58) and Plots[2].Center.X == 66 and Plots[8].Center == Vector3.new(69, 1, 38)`; add: every plot rectangle inside the floor less 2, no two overlap, none within 6 of the pad disc, `#PedestalLayout == 10` |
| `tools/coverage_probe.py:28`, `day3_ui_sweep.py:33, 40, 49, 69`, `hub_cost.py:29`, `review_play.py:148`, `ui_look.py:26` | `CFrame.new(0, 7, 20)` | `CFrame.new(0, 7, -26)` (the old point is now the 2 stud gap between plots 5 and 6) |
| `tools/hud_shots.py:25`, `wing_check.py:27` | `CFrame.new(0, 6, 20)` | `CFrame.new(0, 6, -26)` |
| `tools/collide_probe.py:12-15` CASES (start, centre) | chest (0,33)(0,45); shop pillar (30,-37.5)(42,-37.5); shrine pillar mirrored; planter (10.5,12)(10.5,2.5); hedge (36.3,1)(46.2,11); fence back (98,-55)(106,-55); bench (32,35)(32,25.6); crates (10.5,58)(10.5,48) | chest (0,-9)(0,3); shop pillar (16,-35.5)(28,-35.5); shrine pillar mirrored; planter (18.5,-27)(18.5,-36); hedge (12,66)(12,76); fence back (79,-58)(87,-58); bench (10,-14)(10,-6); crates (10.5,14)(10.5,6). Statue and pylon unchanged |
| `tools/hub_probe.py:53` SHOTS (camera, look) | shop (20,9,-28)(46,7,-28); shrine mirrored; chest (0,8,30)(0,4,46); spawn_view (0,9,34)(0,9,-60) | shop (6,9,-26)(30,7,-26); shrine mirrored; chest (0,8,-10)(0,4,4); spawn_view (0,9,-12)(0,9,-100). pad_back unchanged |
| `tools/pad_probe.py:40, 62` | (6,7,-62), (40,7,-10) | both still free ground, no change |
| `tools/prelaunch_shots.py:76-121`, `tools/gates/prelaunch_stage.luau`, `pets_probe.py:114`, `review_play.py:67-68, 118-119`, `shots.py:21-23`, `wings_probe.py:45, 52` | cameras and stand points at the old stations (+-42, -28), plots (+-85, z) and chest (0, 45) | map by rule: station x to +-28 and z to -26 (a camera that stood between axis and station moves 14 toward the axis); plots from the table in section 4; chest z to 3 |
| `docs/CONTRACTS.md:170` | old coordinates | the section 4 table; `:88-90` action notes change in steps C and D |

Budgets: hub parts must not exceed the last build's count (walkways go from 17 to 6, trees from 6 to 12); the whole
world stays under `Util.PART_BUDGET` 2,500. No new mesh.

Edge cases: eight full plots are the layout itself (all eight fit with the south row; checked). A plot bigger than
44 fits up to 46 with this floor (south row width 4S + 6 <= 196); beyond that raise `FloorSize` (one number) and
gate0's new check says so. The 44-stud `PlotFence` mesh is scaled uniformly for other sizes. More than 10 pedestals
per plot needs `HubServer.normalize` (`:328-359`) to grow the saved array: not tonight.

Verify (main chat, Studio in Edit): `python tools/build_world.py Hub Plots` reports no warnings and the part
count; `python tools/studio.py luau tools/gates/zfight_scan.luau` reports 0 pairs; `python tools/ship.py`;
`python tools/hub_probe.py d9_hub` and `python tools/collide_probe.py` print 0 failed; then a walk check in Play:
`Humanoid:MoveTo` along the waypoints of the section 4 table from each plot's front-centre, time until the
horizontal distance to the pad is 18. Expected 1.0, 2.3, 2.7 and 4.3 s for plot pairs (1,2), (3,4), (5,6), (7,8),
within 15 % (a straight MoveTo from plots 3, 4, 7 and 8 runs into a station or a fence: use the waypoints).
Photos: `python tools/prelaunch_shots.py hub`.

### Step C. Automatic pedestals, size-aware bays, labels (75 minutes)

Player sees: a new pet that out-earns a placed one is on a pedestal when they get back; the biggest pet stands on
the centre stage; each label reads name, "GIANT x2.5 - GOLDEN x2", "+N/s". The Pets screen has no pedestal button.

The owner's question, in plain words. Income: a pedestal pays 1 x rarity x size (Normal x1, Giant x2.5, Colossal
x6) x mutation (Golden x2, Solar x3, Rainbow x4, Storm x5, Cosmic x6, Eclipse x8) x bonuses, as it does today.
Auto-placement ranks pets by that number, so a lucky size or mutation wins a pedestal by itself. Floor space: one
pedestal each; the biggest footprints get the biggest bays; anything still too big is drawn at the largest size
that fits 1.25 x its bay, never below 1.3 x for a Giant or 1.6 x for a Colossal. Label: the true size and mutation
with their multipliers, always. Ordering: by income, ties to the bigger pet, then the rarer, then the older uid.

New shared module `src/shared/PedestalPlan.luau` (pure, about 50 lines):
```lua
-- [slot 1..10] = uid or ""
function PedestalPlan.Plan(ownedPets, equippedUid: string?, unlocked: number): { string }
```
1. Candidates: every owned pet whose species `PetsConfig.ById` knows, except `equippedUid`.
2. Sort by `LuckMath.PedestalIncome(pet, 0, 0)` descending; ties by need descending, rarity tier descending, uid
   ascending. Keep the first `unlocked`.
3. `need = PetsConfig.Footprint[species] * PetsConfig.Sizes[tier].Scale`. Sort the kept pets by need descending
   (ties income, uid). Give them, in that order, the unlocked slots sorted by Bay descending then slot number:
   `1, 2, 3, 5, 6, 4, 7, 8, 9, 10` filtered to `slot <= unlocked`.

`src/shared/Config/PetsConfig.luau` add (largest of width and length at Normal size, from
`assets/models/SculptPets/*.json`):
```lua
PetsConfig.Footprint = { SkyChick = 2.85, CloudSlime = 5.82, WindBunny = 3.37, PrismFox = 4.86, SparkWolf = 5.18,
  OrbitDrone = 4.70, CloudPuppy = 4.30, SkyUnicorn = 3.54, ThunderOwl = 1.98, StarHamster = 3.51, AlienJelly = 2.98,
  GoldenRobin = 4.49, LightningGriffin = 5.00, MechaDog = 4.90, MoonRabbit = 2.02, GalaxyShark = 6.50,
  RainbowPegasus = 7.56, CraterGolem = 4.11, CosmicLion = 7.56, StormDragon = 7.54, AstroCat = 5.70,
  LunarWolf = 5.90, StarlightPhoenix = 7.96, NebulaDragon = 8.16 }
```

`src/server/Systems/HubServer.luau`:
- New local `autoPlace(player, data): boolean` writes `PedestalPlan.Plan(data.OwnedPets, data.EquippedPets[1],
  maxPed(player))` into `data.PlotSlots[k].PetUid`, returns whether anything changed, and fires
  `funnel(player, "FirstPedestalEquip")` the first time a slot is filled.
- `commit` (`:315-322`): if `keys` holds `OwnedPets`, `EquippedPets` or `MaxPedestals`, call `autoPlace` first and
  add `"PlotSlots"` to `keys` when it changed. This one hook covers `EquipPet`, `UnequipPet`, `EquipBest`,
  `MergePets`, `DeletePet`, `ClaimIndexReward` (`:1049`), `BuyUpgrade` (`:1076`), `AwardBreakthroughs` (`:597`)
  and `RefreshPedestals` (`:1439`).
- `onLoaded` (`:1214-1220`): `autoPlace(player, data)` after `normalize`, before `syncPlot`.
- `HubServer.AutoPlace(player)` public: `autoPlace`, then `syncPlot` and `PushSnapshot({ "PlotSlots" })` when it
  changed. `src/server/Systems/PetGachaServer.luau:170-177` (`finish`): `callOptional("HubServer", "AutoPlace",
  player)` after the snapshot push.
- `EquipPet` (`:675-677`): delete the "Take that pet off its pedestal first" refusal.
- `MergePets` (`:843-845`): refuse only when `data.EquippedPets[1] == uid` ("Unequip that pet first").
- `EquipBest` (`:705-763`): keep the choice of `best` (`:710-729`), `equipReady` and `data.EquippedPets = {
  best.uid }`, then `commit(player, data, { "EquippedPets" })`; remove its own pedestal fill (the income sort and
  `want` table `:730-747` and the slot write `:755-757`); the early return compares the equip slot only. Reply
  `Placed` = the number of filled slots after the commit.
- `SetPedestals` (`:765-791`): keep the ownership checks, change nothing, return `true, { Slot = slotOf(data, uid)
  or 0, Uid = uid }`.
- `DeletePet` (`:874-893`): unchanged.
- `syncPlot` (`:262-274`) and `PEDESTAL_DEFAULTS` (`:52-54`): add `PetSize` (the pet's `SizeTier`, default
  "Normal").

Client:
- `src/client/PetVisualController.luau:1080-1096` (`refreshPedestal`): facing from the socket (step B) and the
  display clamp:
  ```lua
  local bay = tonumber(ped:GetAttribute("Bay")) or 8
  local fit = bay * 1.25 / (PetsConfig.Footprint[species] or 5)
  local floor = if scale >= 2.5 then 1.6 elseif scale >= 1.75 then 1.3 else 1
  local shown = math.min(scale, math.max(fit, floor))        -- a Normal pet is never shrunk
  ```
  Build the model at `shown`; after it is placed write `ped:SetAttribute("ShownTop", topY)` (client-local, the
  model's top above the socket). Examples (checked): Colossal Nebula Dragon 2.5 in the 20 bay, 1.84 in a 12 bay,
  1.6 in the small bays; Colossal Sky Chick 2.5 everywhere but the 5 bay.
- `src/client/UI/WorldBillboards.luau:159-178`: title = name in the rarity colour; a third label `Tags` (made once
  per sign on the client: clone of `Sub`) = size tag and mutation tag joined by " - ", hidden for Normal / None;
  sub = "+N/s". Layout with tags: title 0.24 / 0.44 high, tags 0.60 / 0.26, sub 0.87 / 0.26. Size tag text
  `GIANT x2.5` / `COLOSSAL x6` from `PetsConfig.Sizes[tier].IncomeMult` in the RevealUI colours (176, 84, 255) and
  (255, 196, 40); mutation `GOLDEN x2` in `PetsConfig.Mutations[m].Color`. Lift the sign:
  `sign.StudsOffsetWorldSpace.Y = max(baked, ShownTop + 1.5)`. EMPTY hint text "Fills by itself". `:254` pedestal
  prompts always off; `:359` branch is dead.
- `src/client/UI/PetsScreen.luau`: remove the card's Pedestal button (`:333-335`, `:411-416`), `openSlotPicker`
  (`:669-696`), the `"Pedestal"` action (`:705-712`), the `PedSlot` mode (`:122, :130, :601`) and its QA hook
  (`:752`); in `mergeSet` (`:348`) drop `or e.Slot`. Keep the "P<n>" badge and the Pedestals tab. The freed button
  cell shows a pill: "ON PEDESTAL #n" or "IN BAG". Header comment lines 3-12 follow.
- `src/client/TutorialClient.luau:163-166`: step 3 text "Your pet earns Stardust at your base!" with the same
  target; `:141-142` step 3 is done 5 s after it first shows (it would otherwise pass in one frame).
- `RevealUI.ShowPet` size tag: see step E.

New attributes: pedestal `PetSize` (string, server), `Bay` (number, baked), `ShownTop` (number, client-local).
No new remote. No profile change.

Depends on the old behaviour: `tools/gates/fuzz_remotes.luau:73` and `ServerSoakTest.luau:356` call
`SetPedestals` and expect ok: still true. `tools/review_play.py:113` calls `EquipBest`: still valid.
`docs/CONTRACTS.md:88-89` rows change.

Edge cases: empty inventory or only the equipped pet: every slot "". Pets reshuffle bays when a bigger one arrives:
banked Stardust stays with the slot, as Equip Best already did, and is collected every 5 s anyway. Unknown species
stay in the bag (as today). VIP pedestal lost: `RefreshPedestals` trims, the hook refills. A player with fewer pets
than pedestals cannot delete a placed pet: they never need to, a new better pet replaces it by itself.

Verify: add to `tools/gates/gate0.luau`: Plan with 12 fake pets (one equipped) returns the 4 top incomes for
`unlocked = 4`, the equipped uid nowhere, the largest need in slot 1, and the same answer twice. In Play with the
Studio `TestPet` seam grant a Normal NebulaDragon (8.2 studs), a Colossal SkyChick (7.1) and a Giant CosmicLion
(13.2): expected `PetSpecies` CosmicLion on pedestal 1, NebulaDragon on 2, SkyChick on 3, and `IncomePerSec` 100,
400 and 6 on them (before bonuses). `python tools/pets_perf.py 80` unchanged (80 pets at 60 fps); `python
tools/ship.py --soak`.

### Step D. The teleport offer (60 minutes)

Player sees: in the hub, when the next wing is affordable and they are not at the shop, a card slides in at the top
centre: wing icon, "YOU CAN NOW BUY", "<wing name> - <cost>", a green TELEPORT button, an X, a 7.5 s timer line.
TELEPORT: a 0.35 s white flash, they stand 9 studs in front of the shop facing it, the Wings screen opens. The
shrine card reads "TRAIN YOUR WINGS", "+N Wing Power/s at the Shrine"; pressing it teleports and starts training.

Server, `src/server/Systems/HubServer.luau`:
```lua
actions.TeleportTo = function(player, p)
  local key = p and p.Station                       -- "WingShop" | "Shrine"
  local pos = if key == "WingShop" or key == "Shrine" then WorldConfig.Hub[key] else nil
  if not pos then return fail("Bad request") end
  if not inHub(player) then return fail("Land first") end
  local st, root = state[player], rootPart(player)
  local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
  if not st or not root or not hum or hum.Health <= 0 then return fail("Not right now") end
  hum.Sit = false
  if os.clock() - (st.lastTeleport or -math.huge) < 2 then return fail("Slow down a little") end
  st.lastTeleport = os.clock()
  local at = pos + Vector3.new(if pos.X >= 0 then -9 else 9, 3, 0)      -- (19, 5, -26) / (-19, 5, -26)
  player.Character:PivotTo(CFrame.lookAt(at, Vector3.new(pos.X, at.Y, pos.Z)))
  root.AssemblyLinearVelocity = Vector3.zero
  return true, { Station = key }
end
```
- `src/shared/Remotes.luau:53-59` add `TeleportTo = true`. The manifest count stays 15 (gate0 `:137`).
  `RemoteValidator` already rate-limits `HubAction` at 12 / s and checks the payload string
  (`RemoteValidator.luau:71-74`). `tools/gates/fuzz_remotes.luau:73-76` add `"TeleportTo"`. `docs/CONTRACTS.md`
  add the row `TeleportTo | { Station: "WingShop" | "Shrine" }`.

Client:
- New `src/client/UI/OfferCard.luau` (`Mount(parent)`, `Layout(mt, maxW) -> height`, `Show(kind, data)`,
  `Hide()`, signal `Pressed(kind)`), built with `UITheme.cluster / frame / label / candyButton / closeX` only
  (Scale sizes, centred anchors or an `AnchorReason`). It sits in the tutorial coach pill's slot: top anchored at
  `(0.5, 0.025)`, width `min(coach.MaxW, 0.78)` height-units, height `0.105 * (touch and mt.Soft or 1)`. Rows: line
  1 at 0.30 (height 0.26), line 2 at 0.64 (height 0.38), timer line 0.05 at the bottom. Button: right, 0.30 of the
  width, 0.62 of the height (47 px on a 720 px phone). X: top right, 0.42 of the height.
- `src/client/HUDController.luau`: mount it beside the coach (`:581-591`); in `layout` (`:691-707`) lay it out with
  `coach.MaxW` and add its height to `push` (`:705`) so event chips and toasts move under it. Visible only when
  `hudMode == "Hub"` and `coach.Text == nil`.
- Rules (client): hub state only, no modal screen open, tutorial done, not within `StationRadius` of that station.
  Wing offer: `Stardust >= WingsConfig.List[WingTier + 1].Cost`; after X or the timeout it sleeps 45 s; each return
  to the hub wakes it. Shrine offer: only when no wing offer applies and `Training` is false, on hub returns 2, 5,
  8, ...; X skips the next six returns. One card at a time; the wing offer wins.
- Press: fire `TeleportTo`; a full-screen white frame fades in 0.12 s, holds until `HubActionResult` (0.6 s at
  most), fades 0.25 s (Reduced Motion: a 0.2 s fade to 40 % black). On ok: `openScreen("Wings")`, or
  `HubAction("Train", { On = true })` for the shrine. On fail: the usual error toast. Sound `Notify` when the card
  shows, `LaunchWhoosh` at Volume 0.4 on the teleport.
- `src/client/UI/WingShopScreen.luau:73-74`: BUY away from the shop fires `TeleportTo` and, on its ok result,
  `BuyWing` (replaces the "Walk to the Wing Shop" toast). Add a TRAIN button in the screen's footer: teleport to
  the shrine, start training, close the screen.
- `HUDController.luau:862-864`: the `ClosestUpgrade` toast tap still opens Wings (unchanged).

Edge cases: already flying or revealing: `inHub` refuses and the card is hidden (`FlightState ~= "Hub"`). Aiming on
the pad: card hidden; a forced call only moves the player off the pad and FlightClient closes the scene. Dead or
respawning: refused. Leaves mid-teleport: `PivotTo` is one synchronous call, nothing is left pending. Teleporting
away while training: the tick switches training off (`HubServer.luau:1359-1360`). Two players at one stand point:
characters collide and push apart, harmless. Phone: the card shares the coach slot between the sidebar block and the
right column; bottom corners stay clear.

Verify: `python tools/ship.py` (fuzz and gate0); in Play set Stardust above the next wing cost with the player on
their plot: the card shows; press: position within 0.5 of (19, 5, -26) and `Kit.near(WingShop)` true; 5 calls in 1 s
give 1 ok and 4 "Slow down a little". `python tools/ui_sweep.py` with the card held on: 0 problems on all 7
devices, UIValidate list empty, text height >= 3.5 % of the screen height on phone_20x9.

### Step E. Real odds on the card (40 minutes)

Player sees: under the rarity ribbon a gold "1 in N" that counts up in 0.6 s; the size tag reads "GIANT x2.5"; a
pity or guaranteed roll adds a GUARANTEED tag.

- `src/shared/LuckMath.luau` (additive, after `:161`):
  ```lua
  function LuckMath.SizeChance(tier: string): number                 -- PetsConfig.Sizes[tier].Chance
  function LuckMath.MutationChance(mut: string, activeEvent: string?): number
    -- q = ModifierRollChance (0.20) while activeEvent is a mutation, else 0
    -- event mutation: q;  variant v: (1 - q) * v.Chance;  "None": (1 - q) * (1 - sum of variant chances)
  function LuckMath.RollChance(rates: { Rate }, speciesId, sizeTier, mut, activeEvent): number
    -- the species' chance in `rates` (0 when absent: use PetsConfig.Rarities[r].Chance) x SizeChance x MutationChance
  function LuckMath.FormatOneIn(n: number): string    -- < 10 "%.1f"; < 1e3 integer; then K / M / B, 3 significant digits
  ```
- `src/server/Systems/PetGachaServer.luau:137-168` (`rollPets`): before the loop `local base =
  LuckMath.GetZoneTable(zone, luck)`; per roll keep the table `pickRates` returned; after `addPet` set `pet.Chance =
  LuckMath.RollChance(base, ...)`, `pet.OneIn = 1 / pet.Chance`, `pet.Guaranteed = #rates < #base`. Extend the
  `RolledPet` type (`:19-29`) with the three optional fields (CONTRACTS allows extending it). `GrantPet` sets none.
- `src/server/Systems/FlightServer.luau:417-420` (Studio `TestRoll` seam): fill `Chance` and `OneIn` with
  `LuckMath.RollChance(LuckMath.GetZoneTable(zoneId, 1), ...)`.
- `src/client/UI/RevealUI.luau`: `CARD_R` 3.2 to 2.6 (`:44`); new `el.Odds` label (`:121-131`), gold, at 0.40 of
  the card height, 0.20 high; name to 0.60 (0.24 high; 0.66 with no tags); tags to 0.84 (0.20 high). In `ShowPet`
  (`:319-390`): when `rolledPet.OneIn` is a number, `UITheme.countTo` from 1 to it over 0.6 s through
  `LuckMath.FormatOneIn`, text "1 in N"; hide the label when it is nil (old payloads, the QA seam). Size tag
  (`:343-351`) text `GIANT x2.5` / `COLOSSAL x6` (income multiplier, the same words as the pedestal label).
  Mutation tag `GOLDEN x2`. Status tag: `AUTO-DELETED`, else `GUARANTEED` (gold) when `rolledPet.Guaranteed`.
  `CutsceneClient.cardBand` reads `RevealUI.CardTop()`, so the framing follows the taller card.
- `tools/reveal_time.py:17` `pet()` add `"OneIn"` so QA captures show the number.

Numbers to check against (luck 1, no event): Common Normal None in zone 1 = 0.55 / 0.98 x 0.88 x 0.969 = 0.4786,
"1 in 2.1". Secret Colossal Cosmic in zone 6 = 0.0005 x 0.015 x 0.001 = 7.5e-9, "1 in 133M". With a sky event active
the Cosmic factor is 0.8 x 0.001.

Edge cases: bag full or auto-deleted pets still carry the number. A phone 20:9 at 1080 px high gives the card 670 x
258 px and the odds line 52 px.

Verify: gate0 asserts the two products above (to 1e-9) and that `MutationChance` over None, the three variants and
the event sums to 1 with and without an event. `python tools/reveal_probe.py phone_20x9 pc_16x9`: card inside the
band, UIValidate empty. `LuckChiSquareTest` still passes (no roll changed).

### Step F. The ground reveal (150 minutes). Beats in section 3

Kill switch: `PetsConfig.RevealPlunge = 1.6`. `CutsceneClient` runs the ground flow when it is above 0 and today's
aerial flow when it is 0; the server adds the same number to its timer. Keep the aerial code until the owner has
seen the new one.

Files:
- `src/shared/Config/PetsConfig.luau`: `PetsConfig.RevealPlunge = 1.6`. `RevealSeconds` stay as they are.
- `src/server/Systems/FlightServer.luau:317-324` (`revealSeconds`): `return longest + num(PetsConfig.RevealPlunge,
  0) + INTERCEPT_SECONDS * ...`. Nothing else: `STREAM_SLACK`, `REVEAL_TAIL`, `MILESTONE_SECONDS` and
  `INTERCEPT_SECONDS` keep their values. Checked: every position test in FlightServer is guarded by `run.Phase ==
  "Flying"` (`:567-770`), so the plunge during "Landing" is not judged.
- New `src/client/Pets/LandingGround.luau`: `Show(zoneId, G: Vector3, fwd: Vector3) -> Model`, `Hide()`. Built from
  Parts once per zone and cached (parent nil between reveals). In the ground frame `gcf = CFrame.lookAt(G, G +
  fwd)` (local -Z toward the pets, +X camera right):
  - slab 96 x 6 x 96, centre local (0, -3, -24), colour `ZonesConfig.List[z].Colors.GroundTop`, one `Texture` on
    the top with the id read from `workspace.HubIsland.Floor.Studs` (4 studs per tile);
  - three stepped skirt layers under it (84 x 10, 64 x 12, 44 x 14, each sunk 0.12) and a root column 30 x 150 x
    30, in `GroundTrim` darkened 35 %, so the isle stands on the valley floor like a butte;
  - 28 rim blocks on the perimeter, sizes multiples of 4, heights 4 to 16 (4 at most on the +Z side behind the
    cameras), seeded `Random.new(9100 + zoneId)`;
  - up to 10 prop clones from `ReplicatedStorage.Assets` outside the lanes (|x| >= 28 for z > -50): zone 1
    `VoxTree` x4 + `VoxTreePink` x2; zone 2 `VoxTreePink` x4 + `VoxTree` x2; zone 3 `LightningMonolith` x2 +
    `StormCitadel` at 0.6; zone 4 `OrbitBeacon` x2 + `StationModule`; zone 5 rim blocks only plus `OrbitBeacon`
    x1; zone 6 `GalaxyMonolith` at 0.5 x1. A missing asset is skipped;
  - a neon landing ring at G (radius 6, 0.1 thick, zone accent, raised 0.05).
  Everything anchored, no collision, no query, no shadow cast. Budget: 60 parts, 12,000 triangles, 1 texture.
- `src/client/Pets/RevealStage.luau`: `puff` (`:313-319`) loses its sphere mesh (voxel cloud chunks); new
  `M.Ground()` = `Calm()` plus fade and clear the cloud chunks in 0.3 s; new `M.ClearBox(cf, size)` hides
  (`LocalTransparencyModifier = 1`) every SkyCorridor part under 150 studs long whose bounding sphere meets the box,
  restored by `stopOccluders`; `RIG_POWER` (`:74`) GoldBeam 0.32 to 0.21 and DarkOrbit 0.5 to 0.33 (x 0.65, the
  first exposure lever; the 8 % gate below decides).
- `src/client/PetVisualController.luau`:
  - `makeRig` (`:337`): mark a joint `legs = (nm == "Legs" or nm == "Feet")`. `poseRig` (`:427-438`): when
    `rig.legSwing` is set and `j.legs`, multiply the joint by `CFrame.Angles(rig.legSwing, 0, 0)`.
  - `SpawnAerialPet` (`:721-759`) new opts `Walk = true` (full size at once, the rig made at spawn, no swoop
    trail, the rarity effect fires from a new `M.RevealArrive(model)` that the cutscene calls at arrival), `GroundY` (a blob shadow: one black cylinder 0.05
    thick, 0.8 x the footprint, Transparency 0.55, kept at `GroundY + 0.04` under the pet).
  - `M.SetRevealGait(model, gait: string?, dist: number?)` stores the gait and the distance walked on the pop;
    `stepPops` (`:778-786`) poses a walking pop with the gait offset instead of the idle bob:

    | Gait | Species | Stride (studs x sqrt(scale)) | Motion, `ph = 2 pi dist / stride`, H = model height |
    |---|---|---|---|
    | trot | CloudPuppy, SparkWolf, MechaDog, SkyUnicorn | 3.2 | y = 0.10 H abs(sin ph); pitch 4 deg sin 2ph; `legSwing` 22 deg sin ph |
    | bound | PrismFox, LunarWolf, CosmicLion | 5.0 | y = 0.22 H max(0, sin ph); pitch -10 deg cos ph while airborne |
    | hop | WindBunny, MoonRabbit, SkyChick | 2.6 | y = 0.34 H abs(sin(ph / 2)); pitch 6 deg sin ph; `legSwing` 15 deg on WindBunny |
    | stomp | CraterGolem | 3.6 | y = 0.05 H abs(sin ph); roll 5 deg sin ph; a 0.08 camera shake per footfall |
    | slide | CloudSlime | 2.4 | y = 0.08 H abs(sin ph); roll 3 deg sin ph |
    | glide | the 12 `Flying` species | time-based | hover 1.2 + 0.3 sin(3t); bank 8 deg sin(2t); nose -6 deg while moving |

    Reduced Motion: no bob, pitch or roll; the pet slides in on the eased path.
  - `M.SetRevealSilhouette(model, on, outline: Color3?)`: one `Highlight` (fill (8, 8, 14) opaque, outline in the
    rung colour, `DepthMode` Occluded); off fades both transparencies to 1 in 0.25 s and destroys it; any other
    Highlight under the model (Rainbow mutation) is disabled while it is on.
- `src/client/CutsceneClient.luau`:
  - constants: `PLUNGE = PetsConfig.RevealPlunge or 0`, `GROUND_OY = 120`, `DROP_MIN, DROP_MAX = 90, 200`,
    `SPOT_Z = 18`, `RIM_RUN = 22`, `ESCORT_WALK = 0.9`. Requires for `CorridorMath`, `WorldConfig`,
    `LandingGround`.
  - `play` after `startFall` (`:778`): choose the ground.
    Over the hub floor rectangle (D21): `G = (ReturnPoint.X, Hub.TopY, ReturnPoint.Z)` = (0, 2, -50), `fwd = +Z`,
    no isle. Otherwise `drop = clamp((oy + GROUND_OY) / cos 20 deg, DROP_MIN, DROP_MAX)` with `oy` from
    `CorridorMath.toCorridor(stall)`, `G = stall - Y * drop`, `fwd = -Z`, `LandingGround.Show(zone, G, fwd)`,
    `RevealStage.ClearBox`. Real stalls give drops of 90 to 172 studs.
  - `Fall` gains `plunge { from, to, t, dur }`, `anchor: Vector3?`, `face: Vector3?`. In the render step
    (`:543-554`) while `f.plunge`: `u = t / dur`; height `from.Y + (to.Y - from.Y) u^2`; horizontal
    `from:Lerp(to, smooth(u))`; `f.v` = the downward speed (for `fallShot` and the cloud speed); `f.upright =
    smooth((u - 0.7) / 0.3)`. `to = G + Y * (Humanoid.HipHeight + root.Size.Y / 2)` (not the fixed `STAND_DROP`).
  - `fallCF` (`:349`): face `f.face or HERO_LOOK`. Pets loop (`:633, :644`): origin `f.anchor or f.pos`, so pets do
    not dip with the player's landing spring. New path type `p.walk { t, dur, from, to, dir, gait, ease }` beside
    `p.sw`: lerp, `MoveRevealPet(model, cf, true)`, `SetRevealGait(model, gait, distance)`; fliers keep `p.sw`
    curves ending 1.2 above the ground.
  - `land()`: `f.pos = to`, `f.vel = 0`, `f.plunge = nil`, `f.anchor = to`, `startCatch(f, 0, 0.8)` (the existing
    spring: a 0.8 stud crouch, no lift; 0 under Reduced Motion or skip), pose brace then stand (`f.kind = "stand"`,
    `f.rideT = 0` after 0.15 s), `f.face = fwd`, `State.FallCaught = true` (wings fold), `RevealStage.Ground()`.
    `State.FallHover` is never set on the ground.
  - escorts (`:856-898`): same waits (0.25 + 0.3 = 0.55 s each); spawn with `Walk`, path from `gcf * (side * 30,
    0, -14)` to the slot `gcf * (side * (max(4.5, heroHalfX + 1.5) + ext.X / 2 + (rank - 1) * 4.5), 0, -(1 + ext.Z /
    4))`, `side` = +1 for odd i and -1 for even, `rank = ceil(i / 2)`, `heroHalfX` from the rarest pet's footprint
    (known from the payload before it spawns), so a wide hero never walks through them.
  - `ladder` (`:1115-1188`): skip the fall-speed lines (`:1119-1124`); `RevealStage.Pulse(f.pos, ...)` (`:1139,
    :1171`) becomes one `Shockwave(G + Y * 0.3, color, 15 + 2r, 0.55)`; after the settle spawn the hero at the rim
    with `Walk` and the silhouette on, walking to the spot over the rest of the ladder; each rung sets the outline
    colour.
  - tier branches (`:1263-1491`): every `f.pos` that places an effect becomes the spot (the pet's centre at the
    summoning spot), `feetAt()` the pet's feet, "behind" = `spot + fwd * 3`; rings that were stacked under the
    falling player stack upward from the ground; the Orb radius is `max(4.5, 0.6 x the pet's largest side)`; the
    `setScale` slow-motion calls do nothing on the ground and may stay. All waits stay.
  - `catchHero` (`:909-1007`) is replaced on the ground by `revealHero`: silhouette off, `Flash(color, min(0.2,
    0.12 + 0.025 tier))`, `ShowPet(heroPet, n, n)`, the run from the spot to the stop point over `CATCH_AT` (0.86
    s), then at arrival the existing contact lines (`mark("catch")`, ring at the pet's feet, FovPunch, shake,
    `RevealStage.Fit` after 0.3 s). No `MinSpan` / `MinSeat` / `Ridden`.
  - `heroMoment` (`:1232-1248`) keeps its three waits and calls a new `petShot` (section 3) instead of `heroShot`.
  - end state (`:1501-1538`): if the plunge is not done, `land()`; the hero and escorts go to the summary slots;
    no `FallHover`. Summary slots in the ground frame (y = the ground): the hero at x `-(2.5 + heroHalfX)`, z `+1`
    (camera-left of the player, a step toward the camera); escort j at x `+(3 + ext.X / 2 + (j - 1) * 4.5)`, z
    `0.5 - (j - 1) * 1.5`; every pet faces the camera; reached by a 0.5 s walk. The existing summary shot math
    (`:1549-1567`) frames them.
  - `cleanup` (`:230-252`) and `Abort` (`:1696-1716`): `LandingGround.Hide()`.
  - n = 0 (`:1250-1257`): plunge, `land()`, wait 0.4, summary on the ground.
  - marks: add `impact`.

Edge cases:
- Phone: every shot is defined in the ground frame and scaled by `k = max(1, hero height / 7)`; the player's feet
  sit at 0.63 of the screen height in the ladder shot, above the phone card top (0.66). Checked by projection for
  16:9, 20:9 and 4:3.
- Colossal: the stop point is `3.5 + ext.Z / 2` in front of the player; the spot moves out to `max(18, stop + 12)`
  and the rim 22 beyond it (47.7 for a Colossal Nebula Dragon; the slab runs to 72).
- Multi-pet (up to 6): escorts alternate sides, 0.55 s apart, walks overlap; the hero is last.
- Skip (all pets known): every wait returns at once, so `land()` and the end-state block must place everything in
  its final spot without paths.
- Auto-return: the server timer is today's plus 1.6 s; the summary still ends when `ActiveState` turns "Hub".
- Leaves or dies mid-reveal: `Abort` and `cleanup` hide the isle; the isle is client-local, nothing is left on the
  server.
- Other players see the lander fall and stand in the air below the corridor (today they see it hover). The pets and
  the isle are local.
- Reduced Motion: no roll, shake, FOV change or flash (existing rules); the plunge keeps its path with the calm
  camera only (shot S2 from the start); gaits off.
- The QA seam (`:1773`) starts 400 studs over the hub: the drop clamps to 200.

Budgets: isle 60 parts and 12,000 triangles; blob shadows 7 parts; 1 Highlight; particles: impact 24 dust,
footfalls 6 each and 48 per pet, all taken from RevealStage's 950 budget.

Verify: `python tools/reveal_time.py d9` with the marks in section 3 (each within 0.08 s) and "errors 0";
`python tools/reveal_clip.py d9 common epic legendary mythic secret multi dev=phone_20x9` and `size=Colossal` for
legendary and secret: in every sheet the pet is visible from the frame the silhouette lifts, no frame is white, the
player's feet are on the ground, no camera is under the slab. Exposure gate on the hold close-up of Epic
(LightningGriffin), Legendary (CosmicLion), Mythic (StormDragon), Secret (NebulaDragon): pixels with max(R, G, B) >=
250 inside the pet's screen box under 8 % (record today's figure first). `python tools/flight_full.py 6:200000
1:Perfect qa/d9_flight 2,8,14`; `python tools/ship.py --reveal --flight --soak --leak`.

### Step G. Animated skies (40 minutes)

Player sees: the painted sky drifts slowly, voxel clouds cross it over the hub and sections 1 to 3, stars twinkle
in sections 4 to 6.

New `src/client/Flight/SkyMotion.luau`, started from `EventSky.Start` (`EventSky.luau:233`) with the `Sky`, told
the look in `swap()` (`:307-311`) through `SkyMotion.SetLook(key)`. One Heartbeat accumulator at 20 Hz, wrapped by
PerfStats as "SkyMotion".
- Sway: `sky.SkyboxOrientation = Vector3.new(1.5 sin(2 pi t / 41), 14 sin(2 pi t / 70) + 4 sin(2 pi t / 23), 0)`
  degrees. At most 2.3 deg / s and 18 deg off, so each sky's painted hero stays near the flight axis.
- Cloud layer (looks BreezeValley, RainbowCloudlands, ThunderSpire, Solar, Storm): 10 clones of
  `Assets.CorridorProps.FlatCumulus / LayeredDeck / WispyRibbon` scaled to 180 to 320 studs wide, on a ring 450 to
  600 studs from the camera at 12 to 35 deg elevation, drifting 6 to 14 studs / s round it, moved with one
  `BulkMoveTo`. Colour per look: white, (255, 225, 245), (110, 130, 170). Transparency 0.15, no shadow. Until art rank 2
  lands these are the smooth cloud meshes; build the layer after that swap if both happen tonight.
- Twinkle dome (StarlightOrbit, LunarCrater, ZodiacNebula, Eclipse): one invisible part at the camera with a
  sphere-surface emitter 1,200 studs wide, `vfx_twinkle_fb`, rate 8 / s, life 1.5 to 2.5 s, size 6 to 10,
  LockedToPart.
- Eclipse: `EventTint.Brightness` +- 0.02 over 4 s.
- Reduced Motion: sway 0, clouds placed but still, twinkles at rate 3.

Budget: 10 parts (6,000 triangles at most), 20 particles alive, one property write and one BulkMoveTo per tick.

Verify: in the hub with the character still, two captures 10 s apart: mean absolute difference over the top 40 %
of the frame >= 3 / 255; `python tools/hub_cost.py 20` client mean within 0.05 ms of before.

### Step H. Art pass (as time allows). List in section 5

Method for every mesh: a new `tools/art/sky_props2.py` on the `sky_props.py` pattern (voxlib grids, studlib ramps,
its checks: <= 2 objects, triangle cap, centred pivot, outward normals, `views` sheet), the asset named exactly as
the one it replaces; upload with `tools/oc_upload.py`; install with `tools/vox_swap.py <Name> <assetId>
CorridorProp` (keeps the old template in `ServerStorage.SmoothBackup`, `--restore` undoes it); then `python
tools/build_world.py Corridor Hub`, `zfight_scan`, `python tools/coverage_probe.py` and one `flight_full` run.

---

## 3. The cutscene, beat by beat

Times are seconds from the start of the reveal (FlightClient's 0.45 s stall comes before and is unchanged). Camera
positions are in the ground frame `gcf` (origin G on the ground under the player, -Z toward the pets, +X camera
right, Y up), scaled by `k = max(1, hero height / 7)`. `Shot.Yaw` 0 is the camera on the +Z side, which is the
player's side when the pets come from -Z; in the hub-lawn case (D21, pets from +Z) add pi to every Yaw below.

Shots:

| Shot | Camera | Framing (16:9 / phone 20:9, checked by projection) |
|---|---|---|
| S1 fall chase | `fallShot(f, 15, -8, 74, 4)` as today: 15 away, 8 below, looking up, FOV 74, 4 deg roll | the tumbling player centred |
| S2 ground rush | orbit shot: Focus tracks the player, Yaw 0, Distance 7, Height 13, LookHeight -6, FOV 80, Rate 6 | the player at (0.50, 0.42); the isle grows below from a quarter of the screen width |
| S3 impact | Pos (6, 1.2, 9), Look (0, 2.2, 0), FOV 62, Snap | head 0.29, feet 0.67 of the screen height, centred |
| S4 over the shoulder | Pos (5k, 6k, 13k), Look (0, -2k, -16), FOV 58, Rate 3 | player left of centre (x 0.41, head 0.32, feet 0.63 of the height); silhouette at the rim at x 0.54, y 0.25 to 0.36 |
| S5 two-shot run-up | Pos (10k, 4.5k, 8k), Look (0, 0.5k, -8), FOV 60, Rate 4 | player at x 0.32 to 0.36, the spot at x 0.57 to 0.62, the stop point at centre |
| S6 pet close-up | `petShot`: Focus tracks the pet's centre, Yaw 0.6, box height = pet height + 1, side = 1.05 x its largest side, distance from the same fit as `heroShot` (`:1047-1050`), Height 0.12 x distance and never under ground + 1.2, FOV 58 | the pet fills the band between the top bar (0.13) and the card top; the player stands 20 deg to its left, turned to it |
| S7 two-shot orbit | `petShot` with Focus = midpoint of player and pet, side = their distance + the pet's side, `OrbitSpeed = HERO_ORBIT[rank] / (hold - close)`, KeepYaw | both in frame, the camera turning round them |
| S8 summary | the existing summary shot (`:1549-1573`) with focus G + (0, 2.5, 1) | the group left of the rewards card |

Beats common to every rarity:

| t | Camera | Character | Pets | Effects | Sound | UI |
|---|---|---|---|---|---|---|
| 0.00 | S1 | back-first tumble (existing) | none | speedlines and voxel cloud chunks rush up; the isle and its landing ring are in view below | DiveWhoosh | letterbox bars in, HUD hidden, SKIP if every pet is known |
| 0.50 | S2 | still tumbling | | | | |
| 0.95 | S2, FOV punch to 88 for 0.15 s | | | `Flash(white, 0.25)`: the cloud bank | DiveWhoosh at Pitch 1.25 | |
| 1.12 | S2 | rights itself feet first over the last 0.48 s | | landing ring pulses | | |
| 1.60 impact | S3, shake 0.6 for 0.3 s | lands in the brace crouch (0.8 stud dip), stands over 0.5 s, wings fold | | ground ring r 18 in 0.5 s, 24 dust; cloud chunks clear | LandingBoom | |
| +0.25 per extra pet | S3, then S4 | turns its head | escort i enters from (+-30, 0, -14), walks or glides 0.9 s to its slot beside the player | ring in its rarity colour where it stops | DiveWhoosh, then footfalls (PickupBody at Volume 0.25, Pitch 0.7 to 0.9) | |
| +0.30 | | | | | RevealPop | card: rarity ribbon, name, "1 in N", size and mutation tags, i / n |
| ladder start (after the escorts) | S4 | faces the lane, stand pose | | guardian star circles the player | | 7 dim gems (LadderShow) |
| +0.45 | S4 | | the rarest pet appears at the rim (40 studs out) as a black silhouette in a dust puff and walks toward the spot (18 studs out) | | | |
| each rung r | S4 | | silhouette outline takes rung r's colour | ground ring r 15 + 2r in that colour; star tighter; rung 5+ turns the sky (gold hour, storm night, void) | RingChime, climbing | gem r lights, rarity named |
| after the last rung (not Secret), 0.55 s | S4 | | | | three TimingTick | the next gem flickers |
| lock, 0.35 s | S4, shake | | reaches the spot | ground ring (rank + 2) | TimingPerfect (Rare+) or TimingGood | ladder locks |

Then by tier (the waits are today's):

| Tier | Set-piece at the spot | Reveal and run-up (0.86 s) | After arrival | Hold |
|---|---|---|---|---|
| Pop (Common to Epic) | none. Epic: `Implode` on the silhouette during the lock | silhouette lifts in 0.25 s; `Flash(colour, <= 0.2)`; Epic: `Nova` r 7 three studs behind the pet; RevealPop; card with the count-up; the pet runs to the stop point (S5); footfalls | ring at its feet, FOV punch 62, light rig after 0.3 s; Rare and Epic: `Summon` circle under it | 2.2 / 2.3 / 2.6 / 3.0 s: S6 wide 0.3 s, S6 close to 62 % of the hold, S7 orbit 0.3 / 0.35 / 0.6 / 0.9 rad |
| GoldBeam (Legendary) | 0.75 s: teaser "A golden radiance breaks the clouds...", god rays behind the pet, `Implode` r 14, three gold rings rising at the spot; then `GoldPillar` behind it, RevealLegendary; 0.25 s | as Pop with the gold ring | `Nova` r 10 behind, `Summon` r 9, `FireRing` r 6 at its feet; 0.35 s | 3.8 s: close to 50 %, S7 orbit pi |
| DarkOrbit (Mythic) | 0.75 s: rune ring and `Summon` under the silhouette, teaser, two heartbeat ticks; 0.25 s: three rune rings stacked 4, 8, 12 above the ground; 0.70 s: `Implode` r 16, three rising ticks; 0.12 s: triple nova (cyan, magenta, violet) behind it, RevealMythic | as Pop, ring (255, 90, 220) | Mythic burst, rune ring under its belly, lanterns r 12, `Summon` r 11, `Zaps` every 0.5 s; 0.58 s | 4.4 s: close to 50 %, S7 orbit 2 pi |
| Blackout (Secret) | 1.5 s: teaser "The constellations shatter...", `Nebula` behind the spot, three fissure waves (0.6, 0.5, 0.4 s) with rising shakes and the quickening heartbeat; 0.9 s: a prismatic orb closes round the silhouette and cracks five times; then it shatters: `Nova` r 26 behind, shockwave r 40, rainbow beams, god rays, shake 1.0; EggCrack + GateShatter + RevealSecret | as Pop, ring (120, 240, 255) | `Summon` r 12; 0.9 s; then the line "SECRET DISCOVERY! The whole server sees your <pet>!" | 5.2 s under the line: close to 50 %, S7 orbit 2 pi |

After the hold, as today: SKIP hides, the grade and light return in 0.8 s, the pets walk 0.5 s to the summary
slots, the player turns to the camera (S8); a first-time section adds its 2.5 s card; the rewards card; tap or
auto-continue; `ReturnToHub`; the isle is hidden when `ActiveState` is "Hub".

Lengths and the marks `tools/reveal_time.py` must read (seconds from the reveal start; today's values are each 1.60
less):

| Rarity | impact | lock | catch (arrival) | wide | holdEnd | with the stall | Server `revealSeconds` (RevealSeconds + 1.6) |
|---|---|---|---|---|---|---|---|
| Common | 1.60 | 2.99 | 4.20 | 5.56 | 6.40 | 6.85 | 6.9 |
| Uncommon | 1.60 | 3.41 | 4.62 | 6.05 | 6.92 | 7.37 | 7.4 |
| Rare | 1.60 | 3.86 | 5.07 | 6.68 | 7.67 | 8.12 | 8.2 |
| Epic | 1.60 | 4.34 | 5.55 | 7.41 | 8.55 | 9.00 | 9.1 |
| Legendary | 1.60 | 4.85 | 7.06 | 9.31 | 11.21 | 11.66 | 11.8 |
| Mythic | 1.60 | 5.39 | 8.42 | 11.20 | 13.40 | 13.85 | 14.0 |
| Secret | 1.60 | 5.41 | 9.02 | 12.52 | 15.12 | 15.57 | 15.7 |

Sums: ladder = 0.45 + sum over rungs of (0.36 + 0.03 r) + 0.55 (not Secret) + 0.35 = 1.74, 2.16, 2.61, 3.09, 3.60,
4.14, 4.16; set-piece 0, 0, 0, 0, 1.00, 1.82, 2.40; run-up 0.86; after arrival 0, 0, 0, 0, 0.35, 0.58, 0.90; hold
2.2, 2.3, 2.6, 3.0, 3.8, 4.4, 5.2; plus the 1.60 plunge.

Multi-pet: each extra pet adds 0.55 s between the impact and the ladder (client and server). Three pets with a
Legendary: pet1 2.15, pet2 2.70, lock 5.95, catch 8.16, holdEnd 12.31. Server auto-return = 1 + (RevealSeconds +
1.6) + 0.55 (n - 1) + 2.5 (first-time section) + 4: 11.9 s for one Common, 20.7 s for one Secret, 25.95 s for the
longest case (Secret, six pets, a section card). No pet: impact 1.60, summary at 2.00; the server allows 3.0.

The silhouette walks 22 studs in the ladder's length less the settle: 17 studs / s for a Common (a trot), 5.9 for a
Secret (a stalk).

---

## 4. Hub layout

Floor 200 x 4 x 200 centred (0, 0, -10): x -100..100, z -110..90, top at y 2. Old floor 220 x 220 at the origin.

| Thing | New | Old |
|---|---|---|
| Launch pad | (0, 2, -75), radius 18 | same |
| Gate_1 pillars | (+-74, -101) | same |
| Spawn | (0, 2, -26) facing -Z; plaza disc radius 15 | (0, 2, 20) |
| Return point | (0, 5, -50) | same |
| Training Shrine | (-28, 2, -26) facing +X; footprint x -37.8..-23.5, z -39..-13 | (-42, 2, -28) |
| Wing Shop | (28, 2, -26) facing -X; footprint x 23.5..37.8, z -39..-13 | (42, 2, -28) |
| Teleport stand points | (19, 5, -26) and (-19, 5, -26) | none |
| Daily Chest | (0, 2, 3); medallion radius 7 | (0, 2, 45) |
| Plot 1, 2 | centre (-66, 1, -58), (66, 1, -58); x 44..88, z -80..-36; face the axis | (-85, 1, -55), (-85, 1, -3) |
| Plot 3, 4 | centre (-66, 1, -12), (66, 1, -12); z -34..10; face the axis | (-85, 1, 49), (-85, 1, 101) |
| Plot 5, 6 | centre (-23, 1, 38), (23, 1, 38); x 1..45, z 16..60; face -Z | (85, 1, -55), (85, 1, -3) |
| Plot 7, 8 | centre (-69, 1, 38), (69, 1, 38); x 47..91; face -Z | (85, 1, 49), (85, 1, 101) |
| Walkways (5 wide) | frontage x +-41 from z -80 to 10.5; south lane z 13 from x -92 to 92; plaza to station x +-14.5..+-24 at z -26; chest link z -11.5..-3.5 | 17 parts |
| Runway | x -6..6, z -57.5..-21.5 | z -57.5..24.5 |

Checked by script: no plot, station, pad, plaza, chest or walkway overlaps another; everything is at least 2 studs
inside the floor; every dressing point in step B is clear of them.

```
            x=-100    -66   -44 -28        0        28  44    66      100
z=-110      +--------------------------------------------------------------+   launch side
z=-101      |      G                   corridor  ^                 G       |   G = Gate_1 pillar
z= -93      |                            .-------.                         |
z= -80      |  +----------+             /         \            +----------+ |
z= -75      |  |          |            (    PAD    )           |          | |
z= -58      |  |  PLOT 1  |             \         /            |  PLOT 2  | |
z= -57      |  |          |              '-------'             |          | |
z= -46      |  |          |           *  lamps | lamps  *      |          | |   * = star statue
z= -36      |  +----------+  +-----+     .----|----.    +-----+ +----------+ |
z= -34      |  +----------+  |     |    /  runway   \   |     | +----------+ |
z= -26      |  |          |  |SHRINE== (    SPAWN    ) ==SHOP | |          | |   == plaza-to-station walk
z= -13      |  |  PLOT 3  |  +-----+    '-----|-----'   +-----+ |  PLOT 4  | |
z=   3      |  |          |   bench        [CHEST]       bench  |          | |
z=  10      |  +----------+ |                                 | +----------+ |   | = plot frontage walk (x +-41)
z=  13      |  ======================== south lane ======================== |
z=  16      | +----------+ +----------+    +----------+ +----------+        |
z=  38      | |  PLOT 7  | |  PLOT 5  |    |  PLOT 6  | |  PLOT 8  |        |
z=  60      | +----------+ +----------+    +----------+ +----------+        |
z=  75      |    T    H        T    H        H    T        H    T           |   T tree, H hedge
z=  90      +--------------------------------------------------------------+
```

Walking time from the front-centre of each plot to the pad's 18 stud trigger:

| From | Before: studs | Before: s at 16 | After: path | After: studs | After: s at 28 |
|---|---|---|---|---|---|
| nearest plots (old z -55; new 1, 2) | 48.1 | 3.0 | straight from (44, -58) | 29.2 | 1.0 |
| second (old z -3; new 3, 4) | 77.7 | 4.9 | (44, -12) north to (41, -40) round the station, then straight | 64.1 | 2.3 |
| third (old z 49; new 5, 6) | 121.1 | 7.6 | straight from (23, 16) | 75.9 | 2.7 |
| farthest (old z 101; new 7, 8) | 168.9 | 10.6 | (69, 16) along the lane to (21, 13), then straight | 120.6 | 4.3 |
| spawn | 77.0 | 4.8 | straight | 31.0 | 1.1 |
| return point | 7.0 | 0.4 | straight | 7.0 | 0.25 |
| spawn to Wing Shop range (14) | 49.8 | 3.1 | straight | 14.0 | 0.5 |
| return point to Wing Shop range | 33.4 | 2.1 | straight | 22.9 | 0.8 |

For reference, the old layout at the new speed would be 1.7, 2.8, 4.3 and 6.0 s: both changes matter.

---

## 5. Art pass

One style: stepped small cubes with stud accents. Ranked by how much of the screen the offender covers. Each
replacement keeps the asset name, stays under 1.5 x the old triangle count and under 2,500, and is made by
`tools/art/sky_props2.py` unless noted.

| Rank | Offender (path or name) | Where it shows | Replacement | Budget |
|---|---|---|---|---|
| 1 | `assets/textures/CheckerStud.png` (256 px for 16 studs) and `StudTile.png` (64 px for 4 studs) | the whole hub floor, every plot, the landing isle | new `tools/art/stud_floor.py` (Pillow, the `stud_texture.py` recipe: lit upper-left rim, shaded lower-right) at 1024 px and 256 px; upload the way `section_sky_upload.py` uploads `StudRelief.png`; new ids into `assets/textures/uploads.json`; `build_world.py Hub Plots` | 2 images, 0 triangles |
| 2 | `Assets.CorridorProps.FlatCumulus`, `LayeredDeck`, `WispyRibbon`, `StormAnvil` (smooth puffs, 406 to 474 tris) | most clusters of sections 1 to 3, the hub's edge clouds, the new sky cloud layer | stepped voxel clouds: flat base, cube puffs, a near-white ramp so the builders' tints still work | 600 tris each |
| 3 | `RevealStage.puff` (sphere meshes) | every reveal's fall | box chunks (step F, one line) | 0 |
| 4 | `Assets.CorridorProps.StormCloud` (448, smooth) | the hazard the player dodges | dark stepped anvil with cyan bolt cells as the glow object | 600 |
| 5 | `Assets.CorridorProps.RainbowArch` (1,024, a smooth tube) | section 2, its landmark and mega arch, seen from the hub | a stair-stepped seven-band arch | 900 |
| 6 | `Assets.CorridorProps.StarRing` (472, a smooth torus) | every ring the player flies through | a ring of cubes with star studs; check the old template's thin axis in Studio and keep it | 500 |
| 7 | `LunarAsteroid` (84, faceted), `RuinPillar`, `MoonTempleArch`, `CrystalComet`, `CrystalPagoda`, `BasaltSpire`, `TieredIsle`, `CryoShard` | most clusters of sections 5 and 6, some of 2 and 3 | voxel rocks, a broken stud column, an arch, a comet, a pagoda, a spire, an isle, a crystal cluster | 300 to 600 each |
| 8 | Ball and cylinder primitives in `Corridor.luau` (`balloon`, `planet`, `ringedPlanet`, `earth`, `bigMoon`, `craterIsle`, kinds at `:707-729`) | landmarks of sections 1, 4 and 5 | clone the existing voxel `FacetedPlanet` tinted and scaled in those builder functions | no new mesh |
| 9 | `TrussRing` (1,256), `ArmillaryRing` (960) | section 4 holo rings, section 6 astrolabe | the rank 6 ring scaled | 500 |
| 10 | `Assets.Props.RomanColumn` (5,838 each, already voxel but dense) | the two Gate_1 pillars, always in the hub view | re-export `vox_models.roman_column` with 1.0 stud cells and 12 flutes | 1,500 each |
| 11 | `ArchGate_2` .. `ArchGate_6` (1,440 to 2,384, sculpted) | one second each per flight | stepped stud arches | 2,000 each |
| 12 | The six `Pickup_*` meshes (80 to 480) | small on screen | voxel versions | 300 each |

Not offenders (keep): the hub props, plots, pets, wings, section walls, valley floor, `VoxIsland`, `VoxTree`, the
eight `sky_props`, the painted skyboxes.

Frame-rate guard for the whole pass: `python tools/ship.py --flight --petcost` and `coverage_probe.py` before and
after; scene triangles in flight must not rise by more than 5 %.

---

## 6. Build order and the cut line

Each step leaves the game working and is its own commit.

| # | Step | Owner request it answers | Est. |
|---|---|---|---|
| 1 | A walk speed and auto-collect | character too slow; tedious pedestals | 20 min |
| 2 | B hub re-layout and rebuild | island scale, spawn to launch, plots that can grow | 90 min |
| 3 | C auto pedestals, bays, labels | pedestals like those games; size and luck on pedestals | 75 min |
| 4 | D teleport offer | shrine and shop access | 60 min |
| 5 | E real odds on the card | rng number beside rarity, size and mutation | 40 min |
| 6 | F1 `LandingGround`, the plunge and `land()` in CutsceneClient, the gait and silhouette calls in PetVisualController, all inert while `RevealPlunge = 0` (try them through a Studio-only `QA_RevealPlunge` attribute) | fall to the ground | 60 min |
| 7 | F2 escorts and hero walk-up, tier set-pieces at the spot, `petShot`, ground summary; then `RevealPlunge = 1.6`, the server line and the timing checks | pets walk up to you | 90 min |
| 8 | G sky sway, then the cloud layer, then twinkles | animated skies | 40 min |
| 9 | H ranks 1 to 3 (floor texture, clouds, reveal chunks) | art quality and one style | 60 min |
| 10 | H ranks 4 to 12 in order | same | as left |

Cut line: steps 1 to 5 are small and independent and must land. If the night runs short inside step 7, leave
`PetsConfig.RevealPlunge = 0`, commit what is safe (everything from step 6 is inert at 0) and say so in the build
log: never ship a half-staged reveal. Steps 8 to 10 are cut from the bottom up; the sway alone (15 lines) is the minimum
for "animated skies". After the last step: `python tools/ship.py --sweep --reveal --flight --soak --leak --save`,
update `docs/CONTRACTS.md` and write `docs/DAY9_BUILD_LOG.md` with PASS / FAIL / UNVERIFIED per check.

For the owner to review in the morning (cannot be machine-checked): the feel of walking at 28; whether the offer
card is welcome or nagging; the look of the isle in each section; the gaits; the sky drift speed.

---

## 7. Risks and what I could not verify

Risks:
1. Reveal length +1.6 s lowers runs per hour by 5.6 to 8 % (section 1). It is the cost of the request; the trim is
   listed there.
2. The landing isle is client-local: other players see the lander stand in the air. Corridor decor can cross the
   isle; `ClearBox` hides small parts but a landmark over 150 studs is left alone. The valley floor's relief tops
   are taken from the Day 4 log ("120 studs under the flight window", so about 162 under the line): the isle's far
   edge clears that by 17 studs with `GROUND_OY` 120. If relief pokes through in a capture, reduce `GROUND_OY` (a
   higher isle).
3. Pets move to other pedestals when a bigger one arrives. Deterministic, but players may find it restless.
4. The silhouette uses a `Highlight`; on devices that do not draw them the pet is simply visible while it walks.
5. The hub rebuild touches every baked hub part: z-fighting and props inside lanes are the likely faults;
   `zfight_scan` and `collide_probe` cover them, the photos cover the look.
6. Fourteen tools carry old coordinates (step B table). One missed literal drops a QA character between plots 5 and
   6.
7. `Dynamic` HUD mode no longer dims in the hub while pets earn (step A).
8. Art uploads need `ROBLOX_API_KEY`, pass moderation and need a Corridor rebuild; a failed swap is undone with
   `vox_swap.py --restore`.
9. `WorldConfig`, `LuckMath`, `Remotes` and `PetsConfig` are headed "FROZEN CONTRACT". Every change here is by the
   owner's request and additive except the plot coordinates; say so in CONTRACTS.

Not verified (no Studio tonight for the planner):
- Any frame time, part count or capture. Every budget above is a limit to check, not a measurement.
- That `StarterPlayer.CharacterWalkSpeed` set in `HubServer.Init` runs before the first character spawns on a live
  server (the fallback line sets existing humanoids).
- The size and pivot of `HubUnderside` after `ScaleTo(200 / 220)`; the thin axis of the `StarRing` template; the
  per-frame cost of `Sky.SkyboxOrientation` on a phone (the property and the per-frame sample are in the docs).
- That a `Texture` id read from the hub floor works on a client-made part without a preload hitch.
- The exposure fix: the levers are named, the 8 % gate decides.
- Throw Food For Animals' teleport on press: seen only in video frames by a sub-agent (section 2.0). Steal An Egg
  has no such card that anyone found. Neither game places pets automatically.
- `AnalyticsManager.LogFunnel` de-duplication for "FirstPedestalEquip" (the plan fires it once per player anyway).
