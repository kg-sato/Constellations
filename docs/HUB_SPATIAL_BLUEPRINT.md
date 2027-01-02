# Constellation — Hub Spatial Placement Blueprint & Clearance Rules

Created `2026-12-17` after auditing `src/shared/Config/WorldConfig.luau`, `src/server/WorldBuilder/Hub.luau`, `src/server/WorldBuilder/Plots.luau`, and live hub captures (`qa/d9_hub/*.png`).

Use this document alongside `References/H_Lobby_UI_Lock/LOCK_GUIDE.md` (`LOBBY-01`..`LOBBY-08`) before placing or moving **any** structure, walkway, shrine, kiosk, or plot in the Hub.

---

## 1. The 3-Zone Hub Architecture (Accessible Yet Never In The Way)

```text
                -Z  (Flight Corridor / Gate_1 at Z = -101)
                 ▲
     ┌───────────┼───────────────────────────────────────────┐
     │  Plot 3   │       Zone A: Sacred Launch Corridor       │  Plot 4
     │  (West)   │   [LaunchPad]  ▲   (X = -20..+20,          │  (East)
     ├───────────┼────   ▲        │    Z = -101..-26)         ├──────────┤
     │  Plot 1   │   [Spawn]      │   ZERO obstacles/props    │  Plot 2
     │  (West)   │                │                           │  (East)
     ├───────────┼────────────────┼───────────────────────────┼──────────┤
     │  Plot 5   │   Frontage     │      Open Back Court      │  Plot 6
     │  (West)   │   Walk (>=6w)  │      Spine (>=6w)         │  (East)
     ├───────────┤                │                           ├──────────┤
     │  Plot 7   │  Zone C: Plots │  Zone B: Perimeter-Backed │  Plot 8
     │  (West)   │  & Training    │  Stations (Flush Back)    │  (East)
     └───────────┴────────────────┴───────────────────────────┴──────────┘
                +Z  (Back Rim / Roman Arcade Wall at Z = +90)
```

1. **Zone A — Sacred Spawn-to-Launch Corridor (`X = -20 .. +20`, `Z = -101 .. -26`):**
   - Contains only flush floor elements (`Runway`, `Plaza` discs `<= 0.62` high, `LaunchPad`) and `Gate_1` pillars outside the opening.
   - **Strictly ZERO** props, columns, arches, statues, chests, or shop booths inside this lane.
2. **Zone B — Perimeter-Backed or Open-Flank Stations (Never Island-Stranded Back Walls):**
   - Interactive stations (`WingShop`, `DailyChest`, future Upgrader/Event booths) must either:
     - **Stand flush against an outer rim / temple perimeter wall** (so players only approach from the open plaza side and never walk behind a dead solid wall), **OR**
     - Keep `>= 10` studs of open clearance on **every** walkable flank and never turn a solid wall toward a Plot gate.
3. **Zone C — Symmetrical Plot Wings + Frontage Promenade:**
   - West/East plot columns (`X = ±50 .. ±94`) face the central plaza through `14`-stud open gates.
   - Frontage Promenade between plot fences and any plaza structure must remain completely unobstructed (`Walkway` + `TrainSpot` clearance, zero solid obstacles in the straight walk line from each plot gate to `X = 0`).

---

## 2. Hard Quantitative Clearance Rules (Studs)

| Rule | Threshold | Why |
| :--- | :--- | :--- |
| **Walkway Widths** | Main Spine/Runway `>= 12` studs (min `6` studs secondary) | Comfortably fits wide winged avatars (`7–8` studs tall/wide) without clipping neighbors. |
| **Pinch-Gap Ban** | Gap `d` between any two solid structures (or structure and walkway edge) must be `0` studs (flush) OR `>= 10.0` studs. **NEVER `0.5 < d < 10.0`.** | A `1–9` stud gap reads visually like a narrow alley players get caught in or try to squeeze behind (`WingShop`/`DailyChest` had a `2`-stud pinch against the frontage walk). |
| **No Back-Wall Blocking** | Straight line from each Plot's gate (`X = ±50`, `Z = plot.Z`) to the center spine (`X = 0`, `Z = plot.Z`) must cross **0** solid walls/pillars. | Players walking out of their pen must see and walk straight to the center plaza without detouring around the back of a shrine. |
| **Accessibility & Sightline** | Station front (`-Z` local) must open onto the walkway/plaza (`dot >= 0.5`), and `StationRadius` (`14`) must cover the adjacent walkway edge. Avoid hiding core first-run stations `> 40` studs straight behind Spawn. | Every interactive station must be obvious on spawn or along the natural spawn-to-plot loop. |
| **Collision Hygiene** | Decorative props (`TrainRig`, lamp posts, banners, planters, holo rings) keep `CanCollide = false`. Only floors, steps, fences, perimeter walls, and load-bearing columns collide. | Prevents bumping into waist-high scenery while steering wide wing rigs. |

---

## 3. Exact Diagnosis of Day 17 Layout (`WorldConfig.luau` + `Hub.luau`)

Running `python tools/hub_layout_check.py` against the Day 17 coordinates pinpoints four concrete layout defects:

1. **2-Stud Pinch Trap Against Frontage Walkways (`CHECK 2 FAIL`):**
   - `WingShop` (`X = +16, Z = +50`) and `DailyChest` (`X = -16, Z = +50`) use `shrine()` steps extending to local `Z = +12.5` → world `X = ±28.5` (cornice overhang `±29.5`).
   - Frontage walkways run at `X = ±30.5 .. ±35.5`. That leaves only a **`2.0`-stud crack** (`X = 28.5 .. 30.5`) between the back wall of each shrine and the walkway!
2. **Solid Back Walls Blocking Plots 5–8 (`CHECK 3 FAIL`):**
   - Both `16`-stud-wide solid `BackWall`s sit at `Z = +38 .. +62`, directly straddling the `Z = +21.5` (Plots 5/6) and `Z = +66` (Plots 7/8) cross-axis and sealing off the central plaza corridor behind the shrines.
3. **Blind 180° Approach Behind Spawn (`CHECK 4 WARN`):**
   - `Spawn` is at `Z = -26` facing `-Z` (`LaunchPad`), while both `WingShop` and `DailyChest` sit at `Z = +50` (`76` studs directly behind the player's back).
4. **Wasted `Temple` Dead Space (`Z = +70 .. +87.5`):**
   - The `48 x 18` purely decorative `Temple` occupies the entire back rim while leaving an awkward `7.5`-stud gap behind the two side shrines (`Z = +62 .. +70`).

---

## 4. Recommended Fix Options (Zero Plot Moves Needed)

### Option A — 3-Bay Roman Temple Arcade at the Back Rim *(Recommended)*
Merge `Temple`, `DailyChest`, and `WingShop` into **one unified back-rim colonnade (`Z = +66 .. +88`)** facing `-Z` (looking straight down the central spine toward Spawn and `Gate_1`):
- **West Bay (`X = -18, Z = +73`, facing `-Z`):** `DailyChest` shrine opening straight toward Spawn.
- **Center Bay (`X = 0, Z = +73`, facing `-Z`):** Grand Temple Portal / future Event Pedestal (`Steps` flush to back rim).
- **East Bay (`X = +18, Z = +73`, facing `-Z`):** `WingShop` shrine opening straight toward Spawn.
- **Why it wins:**
  - `DailyChest` & `WingShop` are **clearly visible when panning** or glancing back, facing the spine directly (`0` awkward side walls).
  - **Zero back-wall alleys** (`+Z` back wall sits right against the hub rim `Z = +88`).
  - **Huge open central court (`60` studs wide)** between `X = -30 .. +30` from `Spawn` all the way to `Z = +65` — Plots 1–8 all have straight, unobstructed views and walks into the plaza!

### Option B — Open-Flank Flanking Pavilions (If Nearer Spawn)
If stations must sit forward (`Z = -35` or `Z = +10`) on an expanded floor (`FloorSize.X >= 230`), build open 4-pillar **peristyle canopies** (`NO solid BackWall` blocking plots), centered `>= 14` studs clear of every frontage walkway and runway edge.

---

## 4b. What was built (Day 19, 2026-12-17)

Option B, on the existing `200`-stud floor (no plot moved), because the owner asked for the shop and the wings within 3 seconds of the playing section:

- `WingShop = (22.5, 2, -50)` and `DailyChest = (-22.5, 2, -50)`: open striped-awning pavilions (`Hub.luau` `pavilion`, footprint `PAV`) beside the runway between Spawn and the Launch Pad, each facing the runway, with no back wall and a two-sided sign board on the roof.
- Each pavilion's back stands flush on its frontage walk; an `8`-stud shop street joins its front to the runway. Every other walk and every pen is `10` studs or more away.
- The temple stays at the back on a terrace flush with the rim and both frontage walks (`TEMPLE`), `0.3` studs behind the last pens' straight walk to the middle.
- The floor is toned stud grass; marble is for the paths. Only the Launch Pad's core is still neon.
- Result: `CHECK 1`..`CHECK 6` all `PASS`, no `WARN`. Walk time to either shop: `1.1 s` from Spawn, `0.8 s` from the landing point.

The checker is stricter than on Day 17: the launch lane is `X -20..20` (Zone A), pinch gaps are measured against every walkway and every pen, and `CHECK 4` fails a station more than `3 s` of walking from Spawn or the landing point and warns when it is more than `50` degrees off the spawn's facing. Sections 3 and 4 above describe the Day 17 state and are kept as the record of why.

## 4c. Second pass (Day 19, 2026-12-17): the ring

The owner reviewed 4b on the canvas: "Make the layout so the pens are all facing the launch pad and the shop and gift are on the side of the launch facing them". Built:

- **Pens:** on a half ring round the launch pad, south of it, each turned to face it (`WorldConfig.PenRing = { Radius = 128, Pitch = 23.6 }`). Neighbours' front corners stand 0.3 apart, so the ring is closed; every gate is 88 studs (3.1 s) from the pad's rim; a marble spoke runs from the pad to every gate.
- **Stations:** Wing Shop `(42, -84.5)` and Daily Gift `(-42, -84.5)`, beside the pad, turned 10 degrees from due south toward the middle (`WorldConfig.StationCFrame`). 2.5 s from the spawn, 1.9 s from the landing point. Each is one sculpted stand (22 x 11 footprint, `STAND` in `Hub.luau`); its name floats over it, no sign board.
- **Floor:** `307.2 x 188.3` at `(0, 0, -15.85)`; the north edge and Gate_1 did not move. The island's hills cover the two south corners behind the ring (`tools/art/hub_surround.py`); an invisible guard runs round the back of the ring.
- **Gone:** the temple, the back court, the frontage and cross walks, the pad's separate pylons.
- **Checker:** `tools/hub_layout_check.py` works on turned rectangles now: 7 checks (launch lane, pinch gaps and walk crowding, pen facing and walk to the pad, station reach and facing, bounds and overlaps, training decor, training spots) and `--selftest` (six bad layouts must fail).

## 5. Mandatory Hub Spatial Verification Gate

Before and after **any** edit to `WorldConfig.luau`, `Hub.luau`, or `Plots.luau`:
1. Run `python tools/hub_layout_check.py` from `Games\Constellation`.
2. Inspect `qa/hub_blueprint.png` visually to verify zero red pinch gaps, zero blocked plot sightlines, and clean station facing arrows.
3. Do not treat a Hub layout PR/commit as complete while `CHECK 1`, `CHECK 2`, `CHECK 3`, or `CHECK 5` fails.

## 4d. Day 20 (2026-12-18): closer, no runway

Owner on the canvas (hub v4 overview): "Remove the small grey path to the launch and move everything closer together".
- The runway from the spawn to the pad is gone (`Hub.luau`); the layout check still models the walk there.
- Eight 44-stud pens cannot close in on a half ring (their fronts already touched), so the pens are 36 studs now and the
  ring is radius `102.66`, pitch `24.2` (was 128 / 23.6): gate to pad rim 2.4 s at WalkSpeed. Walk zone and gate scale
  with the pen (`WorldConfig.Pen`); the training pieces keep their distance in front of the fence and the sign moves to
  the other side of the gate.
- Floor `247.2 x 158.52` at `(0, 0, -30.74)`: the north edge stays at `z -110`; the island (`tools/art/hub_surround.py`)
  was rebuilt for it. Spawn at `z -35`; both stations 2.5 studs north (`z -87`) to stay 10 clear of the end pens' walks.
- `tools/hub_layout_check.py`: all 7 checks pass. gate0 checks the new ring and floor.

## 4e. 2026-12-24: the sleigh beside the pad, gardens between the pens

- "swap places with the physical location of it with the daily gift": Frostfall's sleigh `(-35.8, -87.8)` stands beside the
  pad, the Daily Gift `(-50.28, -85.25)` flush outside of it, 0.2 between them. The gift is measured by its own footprint now
  (`GIFT` in `Hub.luau`, 9.5 to each side; `STAND`'s 11 does not fit in there). Left free: 10.1 to the pad's wing, to Gate_1's
  west column and to pen 7's walk, so neither of them can move a quarter of a stud. The sleigh's name hangs at 16.6, over the gift's.
- "the gaps because its a half circle kind of looks unpolished": a garden (`PenGarden`) in the wedge between each two pens, half
  a one (`PenGardenL`, `PenGardenR`) outside of pens 7 and 8, and a low wall with arches behind the ring (`PenBack`, a piece a
  pen); models `tools/art/hub_pens.py`, placed by `Hub.luau`. They do not collide: an invisible guard on both sides of every
  garden keeps players out of it (before, one could jump a pen's side fence into the wedge). One that is not in
  `Assets.Props` is left out, with its guards.
- "Have the pen upgrade alongside your wing teleporter / trainer": the round pad beside a training gate (since
  2026-12-26 the pen's own sign, 4g) sells the next level of Pen Income, and the fence grows with it (`WorldConfig.PenLooks`; every look has the same size and openings, so nothing here moves).
- The plan `qa/hub_blueprint.png` shows the gardens and the wall; all 7 checks pass.

## 4f. 2026-12-25: more detail around the plaza

The owner: "make is so that the areas around the cutscenes / detail of the map and quality checking of them is much higher". Nothing on the
plaza moved; all 7 checks pass.
- A low stone railing behind the launch pad, with a pier at each end and an opening as wide as the flight way (`HubGroundRail`,
  `HubGroundRailEnd`, `HubGroundPier`), and stepped feet under the two big columns (`HubGroundFoot`).
- 29 groups of flowers, tufts and bushes at the edges, never on the ways between pens, pad and shops (`GREENS` in `Hub.luau`, folder
  GroundPlants, no collision; Performance Mode hides them). Models: `tools/art/hub_ground.py`.
- The land around the plaza is new: terraces with grass edges, waterfalls, a temple, columns, a statue and 105 trees of five kinds
  (`tools/art/hub_surround.py`, `HubSurround` and `HubSurroundTrees`; 118 parts, 136,000 triangles).
- `tools/art/hub_ground.py` can also make stone paths. They are not in the game: the owner took the path to the launch out on Day 20 (4d).
- Check after every change: `tools/map_check.py meshes` and `place` (faces that flicker, things that hang in the air).

## 4g. 2026-12-26: the pen's own sign, the training gate

The owner: "I dont like the pet income upgrade next to the teleporter, it doesnt really make sense and its hard to reach / upgrade, can we
instead just have it like have a sign on the pen like normal, and it upgrades it while the training section is seperate".
- The sign (`WorldConfig.PenSign`, plot-local `(9.8, -19.8)`, turned 14 degrees to the way in) stands before the front fence beside the
  opening, on the side away from the training gate. 8 wide; its ends stay 0.1 out of the opening and 7.8 clear of the neighbour's training
  gate. Its prompt reaches 14 studs, into the pen too, and ends before the training ring.
- The training gate keeps its place and its floor: 5.95 to each side and 3.4 to the front of `Train.Rig`. Its feathers may reach
  over that from 2 studs up. Looks: `tools/art/hub_portal.py`, which says FAULT when one takes more lawn.
- Neither collides. `tools/hub_layout_check.py` draws both and keeps the sign clear of the walks, the pens, the stations and the
  neighbours' gates (check 7); all 7 checks pass.

## 4h. 2027-01-02: the boards beyond the balustrade

The owner: "add a physical leaderboard to incite competition on the main map".
- `WorldConfig.Hub.Leaderboard = (48, 2, -119)`, turned like the stations; model `tools/art/hub_board.py`, placed by `buildLeaderboard` in `Hub.luau` (its
  numbers: `BOARD`), written on by `client/UI/LeaderBoards.luau`. 50 wide, its head 41 over the floor, on a bank of clouds in the open air: it takes no floor
  and nothing of it collides.
- Why there: a new player's camera stands at `(0, 10.4, -23)`, 15 degrees down. Everything on the floor that he sees at once is taken (the gift, the sleigh,
  the pad, the shop, the tree), every lawn has a pen's walk within 10 studs, and what stands higher than 42 over the floor at that distance is cut off at the top
  of his picture. Over the Wing Shop there is room for three boards between the launch lane and the torii's east column.
- From the spawn the Wing Shop's name hangs before the lower part of the boards, and on a phone the Gifts and Daily buttons lie over their upper part. So from farther
  than 66 studs the first player fills a gold card, his name and number between the two, and 2 and 3 stand under him; nearer, the best eight in rows. The player's own
  line is always at the foot.
- `tools/hub_layout_check.py` CHECK 8: beyond the rim, out of the launch lane, whole in the first picture, free of names and columns from the pad.
