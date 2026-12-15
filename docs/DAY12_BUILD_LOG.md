# Day 12 build log (2026-12-15)

Owner's request: "Add playtime rewards, make the more cutscenes and add higher quality / more complex vfx".

## 1. Playtime gifts (commit c8c5d88)

- `EventsConfig.Playtime`: twelve gifts at 1, 3, 5, 8, 12, 16, 20, 25, 30, 40, 50 and 60 minutes of one visit.
  Kinds: Stardust (same scaling as the daily gifts, `EventsConfig.Gift`), Overdrive charge, the shop's luck potion
  for some minutes, and a pet of the best section with a guaranteed rarity (Rare at 16 min, Epic at 30, Legendary at 60).
- Server: `HubServer` action `ClaimPlaytime` (`{ Index = n }` or `{}` for all ready ones). The clock starts when the
  profile loads and is kept for the visit only (attributes `GiftStart`, `GiftsClaimed`); no saved key, so rejoining
  starts the row again. Every gift is marked before anything that could yield. `PetGachaServer.RollGift` rolls one pet
  with the landing rules (banners, index, bag).
- Client: `UI/PlaytimeScreen` (4 x 3 gift cards, countdowns, OPEN!, OPENED veil, OPEN ALL) and a wide GIFTS tile on
  top of the sidebar that counts down to the next gift and says OPEN! with the red badge.
- Studio seam: ServerStorage `TestSessionSeconds` (EventServer's) also moves the gift clock.
- Tools: `ui_shots.py` steps `server:<file>` / `client:<file>`; the robot opens gifts as they come.

Checks (qa/d12a):
- Claim tests in Play: one gift by index PASS; the same again "Already opened" PASS; a gift not yet due "Not ready yet"
  PASS; OPEN ALL opened 1, 3, 4, 5, 6 (2 was already open) and the 16-minute pet rolled a Rare PASS; 0 warnings/errors.
- Pictures PC and phone: window and tile render. Defects found and fixed: OPEN ALL counted opened gifts; OVERDRIVE was
  cut on phone cards (now CHARGE on touch).

Decided by Claude: gifts are per visit (Roblox standard, no farm by rejoin since the clock restarts); amounts follow the
pen income like the daily gifts so they stay worth opening late in the game.

Robot `day12a` (15 min, seed 3, gifts on): gifts 1-5 opened on time, 0 faults, 0 % slow frames, worst frame 22 ms,
memory 3.27-3.37 GB. Gift Stardust was too big for the early game (gift 3 = +158K on a bank of 18K; gift 5 = +4.3M),
so PenMinutes went from 2/3/5/8/12 to 1/1.5/2/3/5 (commit 9ee2bff). Sections 2-6 at 0:12 / 1:34 / 4:29 / 5:03 / 7:46.

## 2. Cutscenes (commit 044b86e; plan in docs/DAY12_PLAN.md, part B)

- `Cinematics` is one queue for every hub scene. It plays only in the hub, alive and on the floor, holds the avatar,
  hides the HUD behind letterbox bars, closes an open window and reopens it after (Merge reopens Pets, Index reopens
  the Index on its section), hides other players within 18 studs, and lets the player skip after a short beat.
  Flight, a reveal or death aborts a scene and everything is put back.
- Scenes (`Cine/Scenes`): **Wings** (crouch, cocoon charge, flare, cheer, pillar, stat chips, 4.6 s), **Merge**
  (three small copies swirl in and slam into the big one, 3.5 s), **Index** (the section's pets on an arc, stamp,
  god rays, "<SECTION> COMPLETE!", 4.9 s), **Unbox** (a gift box drops, rattles with the rarity tell, the lid flies,
  pets hop out rarest last, 4.2 s; a Grand skin for the day 7 reward). **Pop** is the light one (UI only, 2 s):
  box icon, rays, paper and reward tiles, for coin gifts, daily days and chests.
- HUDController hands every successful hub action to `Cinematics.Offer`; when a scene takes it, the toast is skipped.
  The luck banner and the offer card wait while a scene plays; the launch pad card is held.
- New sound keys `Fanfare`, `Charge`, `Whirl` (licensed ids already in the game, at other pitches; logged in
  assets/audio/PICKS.md). BodyPose has a `cheer` pose.
- Tool: `python tools/cine_clip.py <tag> [case ...]` films each scene through the Studio-only `QACine` seam.

Checks:
- `cine_clip c1` (no film): all five kinds start and end; after each the camera is Custom, walk speed is back to 28,
  no reveal pets or stage are left. One error (Pop tweened ImageTransparency on a frame) was fixed (`c2`: 0 errors).
- Films `c2`/`c3` (qa/cine): read frame by frame. Fixed: the Pop's rays washed the whole screen white; the Pop title
  left its black outline when fading; the stage circles burnt the grass white (now the grounded look); the Unbox
  camera orbited the avatar in front of the pet (no orbit now).
- Real actions (`qa/d12c`): opening a coin gift played Pop (2.0 s), a pet gift played Unbox (3.9 s); after both the
  camera was Custom and walk speed 28; 0 warnings or errors.

## 3. Higher quality VFX (commit e79e51b; plan part C)

- Textures (uploaded): `vfx_impact_fb`, `vfx_confetti_fb`, `vfx_cubes_fb`, `vfx_ring_hd`, `vfx_star5` and redrawn
  `vfx_trail_soft` and `vfx_flame_fb` (ids in `src/shared/UI/UIAssetIds.luau` and `assets/ui/uploads.json`). Border
  check clean; sheet `qa/vfx_day12/sheet.png` read by eye.
- FXKit: one shared budget, a phone scale, screen kick, light pulse, pillar beam and named recipes (see CONTRACTS 8).
- V1 launch: rings grow from the feet in the timing colour (Perfect magenta, Good gold, Miss cyan), toon impact star,
  voxel chunks, smoke, twinkles, a light pulse, a short kick, a beam up the corridor, a shake after the hit-stop; a
  Perfect adds a white ring and gold stars. The old pad star burst is gone.
- V2 rings: a ring in the ring's own plane, lines shot past, an FOV tick, and from the third ring inside 2.5 s a
  bigger white-hot pop. Each ring sets `State.Boost`.
- V3 speed lines: 8 points round the view instead of 4, tinted a quarter toward the section accent; double rate for
  0.6 s after a ring; past 85 % of top speed a faint ring ahead every 0.9 s.
- V4 wing trails: the own wings get a wider, longer afterglow in the tier's trail colour that widens after a ring;
  tiers 2-6 shed their own pieces (rainbow twinkles, lightning, flame, shards, stars) instead of feathers.
- V5 gates: voxel chunks in the burst and two more rings ahead to thread; a first visit adds a kick, light and paper.
- V7 reveals: each rarity's burst adds one shaded layer: paper (Common, Uncommon), voxel chunks (Rare, Epic), gold
  impact and stars with a light (Legendary), lightning (Mythic), prism stars and paper with a kick (Secret). Counted
  in the same reveal budget.
- Not done (below the plan's cut line): V6 stall / cloud punch, V8 modifier auras, V9 UI celebrate helper, V10 hub
  sky-event rays.

Checks:
- Flights `qa/d12_flight` (tiers 1, 3, 6). Fixed after reading: the launch whited the whole screen for two frames and
  magenta cubes flew into the lens (smaller impact, fewer, smaller cubes thrown up, softer kick, narrower beam);
  a first-visit gate whited a frame (softer kick).
- Found by the console scan, fixed: WingMotion waited forever for `Shared.Config` (the folder is
  `ReplicatedStorage.Config`), then indexed `T` before it was declared. `qa/d12_flight2`: 0 errors.
- Reveals `qa/day4_reveal/d12_*` (zone 1, every rarity): marks unchanged in length; the Epic burst's purple voxel
  chunks read on the bright grass.
- `ship.py --flight --reveal`: all ok. `ship.py --hud --leak --sweep` (with smoke): all ok.

Robot `qa/playtest/day12b` (15 min, seed 4, new save): 29 flights, 46 pets, wings up to tier 5, section 6 reached
at 8:32, 0 % slow frames, worst frame 24 ms. Its one new fault: "stuck walking to the launch pad" six times, each
within 4 s of a wing purchase or gift, because the Wings cutscene holds the player still. Not a player bug; the
robot now waits while the `CineState` attribute is set and books that time as reveal time.
Also new: the Pets screen opens on a pet when asked (`args.Select`), so a scene can hand over to it.

## 4. Island round the hub (owner: "Have something covering the starting / main base so that its not just the edge of the world at certain points. Choose between a island or a cave")

Decided by Claude: an island. The hub already floats in the sky and the corridor leaves it into open sky, so a cave
would fight the theme.

- `tools/art/hub_surround.py` (headless Blender) builds one stepped-voxel island round the 200 x 200 floor in 10-stud
  columns: a ring 3.5 under the floor top (0.5 over the slab's bottom, so no slot under it), a meadow shelf 12 under
  it, terraces that climb to hills and mountains west, south and east, cliffs with dirt and rock bands, 189 blocky
  trees (some pink), 8 waterfalls off the outer cliffs and 9 small islets further out. 43,400 triangles in 5 meshes
  (N, E, S, W quarters and the islets), each under 20k.
- The launch side stays open: under the flight window (CorridorMath: 20 degree climb, 200 x 84 window) the land keeps
  6 studs below the window's floor and 15 studs past its sides, and has no trees.
- Uploaded as asset 108139227612575 (`tools/hub_props_swap.py HubSurround`), staged as `Assets.Props.HubSurround`
  (Box collision, decor only; EdgeGuard still keeps players on the floor). `Hub.luau` places it at the floor centre,
  keeps it at full mesh detail, and skips the under-edge clouds that would sit inside its land.
- New `tools/hub_edge_shots.py`: photos from the spots where the edge showed (south, west, east, launch, south-west
  corner) and an overview into `qa/d12_island/`.

Checks:
- Found in Studio, fixed: every side wall was wound inward (Roblox culls back faces, Blender draws both), so the
  terraces showed holes and sky beside the floor. The builder now orders each wall by its outward side and asserts it;
  grass tops are asserted to face up.
- Edge photos after the fix: land, terraces and trees past every rim, no sky gaps, the floor meets the ring as a clean
  step; the launch view still looks straight down the corridor.
- `zfight_scan`: 0 pairs (2,838 faces). World parts 2,177 / 2,500.

## 5. Colours and impact (owner: "The background coloring for the buttons / icons / notifications / HUD isnt the best especially in the bottom part of the reveal. Also add velocity and shake effects for reveals aswell as upgrades and anything substantial so that its more dramatic")

Colours:
- Side menu: the dark see-through tiles are now candy tiles, one colour each, picked to stand off the icon: Gifts
  purple, Wings orange, Pets sky, Index lime, Shop pink, Daily gold, Settings slate. On phones the Settings tile shows
  the gear only ("SETTINGS" could not fit a 43 px tile at the 12 px minimum and was clipped).
- Reveal pet card (bottom of the reveal): the flat rarity-coloured box is gone. A soft dark band in the rarity's
  deepest shade fades out at both ends between two thin rarity-coloured lines; the ribbon, the gold "1 in N" and the
  white stroked name carry it. It now sits above the bottom letterbox bar instead of on it.
- Rewards card: indigo instead of near-black, and the slab ends under the last line shown with "Tap to continue"
  right below it (no empty bottom). The section card is indigo too.
- Tutorial hint pill: solid blue instead of see-through grey.

Impact (new `client/UI/Impact.luau`): a camera shake, a short FOV punch-in and coloured radial speed lines from the
screen edges, scaled 0..1. Used by every revealed pet (by rarity: Common 0.1 to Secret 1; Epic and up also slam the card
in from 1.45x), the section card (1), gift / daily / chest pops (0.55), shop upgrade levels and the rested bonus (0.5),
Overdrive (0.8), and the big beats of the wing, merge, index and unbox scenes (speed lines on their existing shakes).
Reduced Motion turns it all off.

Wings v6b (the feathers looked too sharp): every feather, plate and rib now ends in a rounded or softly faceted tip,
feathers overlap like a real wing, GalaxyWings ribs end in knobs inside a smooth membrane, AeroJets plates form one
scalloped trailing edge. Part names, joints, scale and the JSON contract unchanged; uploaded and staged with
`tools/voxel_wings_swap.py`; the HUD wing span table follows the new spans.

Checks:
- `hud_shots` PC 16:9 and phone 20:9: 0 overlaps, 0 clipped (was 1), 0 low contrast; 1 small target (unchanged);
  "uneven tiles" 7 is the wide Gifts tile measured against the square ones (since the gifts tile was added).
- Speed lines measured in a frozen capture: white streaks vanished on the pastel floors, so they are coloured and
  thicker; in the filmed wing scene they were hidden under the scene flash at DisplayOrder 48, so they draw at 51.
- Filmed: epic, legendary and multi reveals (`qa/day4_reveal/d12d_*`, `d12g_*`), wing scene (`qa/cine/d12f_*`).
  Card slam, gold streaks and the band read in the frames; the rewards card ends under its last line.
- `ship.py --ui --reveal --flight` (with smoke): all ok. Console: 0 errors.
- Not judged by eye in motion: shake strength and how busy the streaks feel on a phone.
