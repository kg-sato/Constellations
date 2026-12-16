# Constellation: Day 17 design for sections 10-16 and the 132-pet roster

**Status (2026-12-16): design only. Nothing in this file is built, rendered or play-tested.** It was written against the
repo at commit `e738671` (the 13-rarity ladder, card backgrounds and section windows are already in
`PetsConfig.Rarities`, `PetsConfig.SectionWindows` and `LuckMath.ZoneSpecies`). Every number marked **seed** is a
starting value for `tools/playtest_sim.py`, not a tuned value.

Contents: 1. Sections 10-16 | 2. Pet roster (all 16 sections) | 3. Build waves | 4. Open risks | 5. Decisions the
owner should check | 6. How this file was checked

---

## 0. Fixed by the owner (not changed here)

- Rarity ladder, lowest to highest: Common, Uncommon, Rare, Epic, Legendary, Mythic, Sacred, Divine, Celestial, Eternal,
  Cosmic, Supreme, Secret. Secret is every section's chase pet.
- Windows: sections 1-4 Common..Mythic, 5-8 Uncommon..Mythic, 9-12 Epic..Celestial, 13-16 Legendary..Supreme, each plus Secret.
- Pet count: 8 per section in 1-12, 9 per section in 13-16. 132 pets, 36 of them exist and keep Id, Name, Section and Rarity.
- Art: small-cube voxel sculpts, fat and cute, real animals with jointed legs; higher rarities more fantastical; every
  pet reads by silhouette; no body plan more than twice in a section; no near-duplicates across the roster.

---

## 1. Sections 10-16

### 1.1 The whole ladder

| # | Name | ShortName | Corridor (studs) | Length | Sky | Light |
| :-: | :--- | :--- | :--- | :-: | :--- | :--- |
| 1 | Breeze Valley | BREEZE VALLEY | 0 - 450 | 450 | day blue, green meadow | bright |
| 2 | Rainbow Cloudlands | RAINBOW CLOUDLANDS | 450 - 975 | 525 | pastel pink | bright |
| 3 | Thunder Spire | THUNDER SPIRE | 975 - 1,575 | 600 | slate storm | dim |
| 4 | Starlight Orbit | STARLIGHT ORBIT | 1,575 - 2,325 | 750 | navy, white station | dark |
| 5 | Lunar Crater | LUNAR CRATER | 2,325 - 3,150 | 825 | indigo, grey moon | dark |
| 6 | Zodiac Nebula | ZODIAC NEBULA | 3,150 - 4,050 | 900 | purple nebula | dark |
| 7 | Mars Magma Core | MARS MAGMA CORE | 4,050 - 5,100 | 1,050 | dark red, lava | medium |
| 8 | Saturnian Ice Rings | SATURN ICE RINGS | 5,100 - 6,250 | 1,150 | navy, ice and gold | medium |
| 9 | Cyber Mothership | CYBER MOTHERSHIP | 6,250 - 7,500 | 1,250 | violet-black, neon green | dark |
| **10** | **Event Horizon** | EVENT HORIZON | 7,500 - 8,850 | 1,350 | black, amber ring, ultraviolet | darkest |
| **11** | **Mount Olympus** | MOUNT OLYMPUS | 8,850 - 10,300 | 1,450 | golden-hour sky, white marble | brightest so far |
| **12** | **Astral Pantheon** | ASTRAL PANTHEON | 10,300 - 11,850 | 1,550 | deep teal night, glass, rose-gold | dark |
| **13** | **Chrono Sanctum** | CHRONO SANCTUM | 11,850 - 13,500 | 1,650 | plum-to-amber dusk, sand and brass | medium, warm |
| **14** | **World Tree** | WORLD TREE | 13,500 - 15,250 | 1,750 | forest black-green, gold lanterns | dark |
| **15** | **Starsea Lagoon** | STARSEA LAGOON | 15,250 - 17,100 | 1,850 | glowing aqua | bright |
| **16** | **First Light** | FIRST LIGHT | 17,100 - 19,050 | 1,950 | pearl-lavender dawn, white and gold | brightest |

Story of the climb: sky (1-3), near space (4-6), the planets and the last built place (7-9), then out of the known
world: gravity (10), the gods' mountain (11), the hall of the constellations at the edge of the universe (12), and
beyond the edge: time (13), life (14), the first sea (15) and the first light (16). Sacred, Divine and Celestial
arrive in the "divine" block 9-12; Eternal, Cosmic and Supreme in the "beyond" block 13-16. Neighbours always differ
in brightness or hue: dark 9, darkest 10, bright 11, dark 12, warm dusk 13, dark green 14, bright aqua 15, white 16.

Each new section's accent is at least 25 (CIE76) from every other section's accent; the closest existing pair
(Thunder Spire and Saturnian Ice Rings) is 8.7.

### 1.2 Rules every new section follows

| Item | Rule | Why |
| :--- | :--- | :--- |
| Length | each section 100 studs longer than the last (1,050 / 1,150 / 1,250 for 7-9, then 1,350 ... 1,950) | the 7-9 growth step |
| `CORRIDOR_LENGTH` | 19,050 | sum of the above |
| Wing of the section | Speed +40 and StaminaSeconds +1.3 per tier (tiers 7-9: 290 / 17.2, 330 / 18.5, 370 / 19.8) | Speed x Stamina lands at 97.8 to 98.6 % of the section's end, as tiers 7-9 do (97.7 to 97.8 %) |
| `RefSpeed`, `RefFlightTime` | the wing's Speed and StaminaSeconds | as in sections 1-9 |
| `RingGapMult` | 1.35, 1.45, 1.6, 1.7, 1.85, 2.0, 2.1 | keeps the time between Star Rings at section 9's 0.18 s (55 x 1.2 / 370) as speed rises |
| `StormClouds` | 18 in every new section (not +1 a section) | at +40 speed a section the clouds already come faster; +1 as well would be 56 % more clouds a second at section 16 than at section 9 |
| Run pickup effect | alternates: 10 RunLuck, 11 Stardust, 12 RunLuck, 13 Stardust, 14 RunLuck, 15 Stardust, 16 RunLuck | section 9 is Stardust |
| RunLuck amount | +0.05 a step: 0.35, 0.40, 0.45, 0.50 (each x 2/3 in the config) | 0.25 at section 6, 0.30 at section 8 |
| Fog | `FogEnd` 1,900 to 2,300 | the GDD's sight rule wants more than 0.9 s of view: 731 studs at 812 studs/s (wing 16 with the 25 % bonus cap) |

Where each item goes in code (a missing row does not error: these tables wrap or clamp, so section 10 would silently
look like section 1 or 9):

| Item in this file | Table / file |
| :--- | :--- |
| Name, ShortName, studs, pickup, colours, lighting | `ZonesConfig.List` (draft rows in 1.11) |
| 4 corridor props, landmarks, mega | `Corridor.luau`: `K` (by name), then `THEMES`, `ACCENTS`, `LANDMARKS`, `MEGAS` (indexed `(zone.Id - 1) % #TABLE + 1`) |
| Side wall | `Corridor.luau` `WALLS`, `WALL_TALL`; `WakeSets.luau` `WALLS`; mesh from `tools/art/section_walls.py` |
| Gate | asset `CorridorProps.ArchGate_<id>` (`buildGate`); fallback `GATES` wraps after 6 |
| Framing beat | a new `zone.Id` branch in `Corridor.buildBeats` (sections 7-9 fall into the section 6 `else` branch today) |
| Storm cloud look | `Corridor.buildCloud`: `zone.Id >= 6` gives `VoidRift` |
| Cloud sea | `Corridor.luau` `SEA` (used only while the wall asset is missing) |
| Sky | `tools/section_sky.py` (6 faces), `EventSky.SECTIONS` (Name, Clock, Look), `SkyMotion.CLOUDS` |
| Ambient particles in flight | `CorridorVFXClient` (`amb`, `twinkles`, `motes`, `streaks`, `deep` per zone id) |
| Wake backdrop | `WakeSets.luau` `DRESS`, `BED`, `AMBIENT` (`clampId` clamps to `#DRESS`: section 10 would wake in section 9's hangar) |
| Wings | `WingsConfig.List`, `WingsConfig.MAX_SPEED`, `tools/art/voxel_wings.py` |
| Pet income, index reward | `PetsConfig.SectionIncome` (9 entries), `EventsConfig.IndexReward.Stardust` (9 entries) |

Prop sizes below are `R`, the rough bounding radius used in the `K` table. Every new prop is a `voxProp(name,
fallback, tilt)`, so the section is flyable with the fallback primitive before its mesh exists. Ring props double as
the framing-beat ring. They are fitted with `meshProp(m, name, cf, r)`, which scales the largest bounding size to
`2r`: to clear the flight window (`CorridorMath.HALF_WIDTH` 100, `HALF_HEIGHT` 42, corner 108.5 studs from the axis)
a beat ring needs its **inner** radius above 109. See risk 9: today's rings are fitted at 101 and 113.5.

Wake rows use the `WakeSets.DRESS` shape `{ asset, x, y, z, yaw, scale, kind, drift }` and are modelled on the section
7 rows; scales assume each new prop is authored at its `R`. Tune them with `tools/wake_sets_probe.py`. Ring props that
should turn in the wake set need their name added to the `row[1] == "ArmillaryRing"` spin rule in `WakeSets.place`.

---

### 1.3 Section 10: Event Horizon

- **ShortName:** `EVENT HORIZON` (13 characters)
- **Fantasy:** the mothership's last jump drops you at the rim of a black hole: a burning gold ring fills the sky, and
  rocks, wreckage and light all bend toward it.
- **Why it follows section 9:** the mothership was the last built place. Its warp gate opens on raw gravity, the first
  step out of "space travel" into the unknown. It is the darkest section, so the next one can be the brightest.
- **Corridor:** 7,500 to 8,850 (1,350 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 4,3,10 | 70,30,110 with a thin amber rim 255,170,70 | 34,20,60 | 150,90,255 (ultraviolet) | 255,160,60 dust lanes, Neon, 0.65 transparent; no cloud meshes (twinkle dome) | 1.3 | 24,18,40 / 255,184,64 |

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `LensRing` | 24 | `holoRing`, 0.35 | a thin gold ring of light pulled into an oval, with a fainter second ring just behind it (a lensed echo); dark centre |
| `StretchRock` | 16 | `asteroid`, 0.6 | an asteroid drawn out into a long teardrop with glowing amber cracks along the stretch |
| `WreckShard` | 18 | `satellite`, 0.35 | a torn plate of mothership hull: dark violet metal, its green neon dying to amber (the tie to section 9) |
| `PhotonOrb` (accent) | 10 | `comet`, 0.4 | a small white-gold orb with a short curved streak, as if caught in orbit |

- **THEMES row:** `StretchRock, LensRing, WreckShard, StretchRock, PhotonOrb, WreckShard, LensRing, StretchRock, WreckShard, StretchRock, LensRing, PhotonOrb`. **ACCENTS:** `PhotonOrb`.
- **Side wall:** `AccretionWall` (`WALL_TALL` 1.5): the accretion disc seen edge-on. Long level bands of dark rubble and
  dust running along the corridor (orbit lanes), amber Neon seams between the bands, a few stretched boulders breaking the skyline.
- **Run pickup:** `GravitonCore`, "Graviton Core", RunLuck `0.35 * 2 / 3`: a small black ball with a tilted gold ring.
- **Gate (`ArchGate_10`):** one thick gold ring drawn into an oval with a thinner lensed copy offset behind it and
  rubble caught orbiting its rim. No pillars. (The shattered clocks of REF-208 moved to section 13.)
- **Framing beat:** odd = a `LensRing` round the tunnel, tilted at random (copy the section 6 ring branch, no spin);
  even = a pair of `StretchRock` leaning in toward the axis.
- **Landmarks:** `{ K.LensRing, "U" }`, `{ K.WreckShard, "L" }`. **Mega:** `BlackHoleMega` (R 60, fallback `ringedPlanet`,
  side `"R"`): a black ball (not Neon) inside a flat tilted disc that runs from white-gold at the inner edge to
  red-violet outside, with a thin ring of light arcing over the top.
- **Storm cloud look:** `VoidRift` (today's default from section 6 up) fits; no new asset.
- **Ambient particles:** `streaks(10, 40, RGB(255,220,140), RGB(255,150,60), 0.14, 7, 70, 0.5, Vector3.new(40, 12, 0))`:
  light pulled sideways toward the mega (a motion layer, so it is off under Reduced Motion); `twinkles(10, 14,
  violet to white, 0.4, 0)`; `deep(10, 3, T.dust, amber to violet, 28, 40, 0.86, 6, 0)`.
  Wake row: `{ "vfx_spark", 7, Vector3.new(40, 1, 32), Vector3.new(0, 0.5, -8), RGB(255, 190, 80), 0.4, 4, 2.5, 0.5, 0.15 }` (amber sparks rising).
- **Cloud sea row:** `{ RGB(255, 160, 60), 0.65, true, "WispyRibbon" }`.
- **Sky painting:** hero = the black hole with its ring, 15 degrees right of the flight line at 35 degrees elevation;
  stars near it drawn as short arcs. Floor pair `(30,14,50)`, `(8,4,16)`. `EventSky`: Name `EventHorizon`, Clock 14,
  Look tint 236,226,255, brightness -0.05, contrast 0.16, saturation 0.06.
- **Wake backdrop:** a slab of broken hull drifting at the rim.
  - Dress: `{ "WreckShard", -14, 0, -20, 20, 0.6, "g" }`, `{ "WreckShard", 17, 0, -24, 200, 0.75, "g" }`,
    `{ "StretchRock", -21, 0, -12, 30, 0.5, "g" }`, `{ "StretchRock", 20, 0, -10, 160, 0.45, "g" }`,
    `{ "StretchRock", 12.5, 0, 8, 100, 0.26, "g" }`, `{ "PhotonOrb", -12, 0.6, 8.5, 0, 0.3, "g" }`,
    `{ "BlackHoleMega", 0, 150, -420, 0, 2.2, "s" }`, `{ "LensRing", -110, 90, -230, 25, 1.4, "s" }`,
    `{ "LensRing", 120, 70, -260, -30, 1.1, "s" }`, `{ "StretchRock", -70, 70, -130, 10, 1.6, "s", 0.6 }`,
    `{ "StretchRock", 60, 95, -160, 50, 2, "s", 0.6 }`, `{ "WreckShard", -120, 120, -200, 80, 2.2, "s", 0.4 }`.
  - Bed: a hull plate (disc 10 wide in 24,18,40, inner disc 7.6 wide a little lighter); a gold Neon rim ring that
    breathes (as section 8's); six amber crack lines (as section 7's); a ring of nine rubble cubes that hang 0.3 to
    0.9 studs above the plate, weightless.
- **Wing tier 10:** `HorizonWings`, "Event Horizon Wings", Speed 410, StaminaSeconds 21.1. Black-glass feathers with a
  thin gold light edge; each wing carries one arc of a gold Neon ring, so the pair reads as a broken accretion ring
  behind the back; Mid pair ultraviolet; a small black orb with a ring at the root (as tier 8's planet).

---

### 1.4 Section 11: Mount Olympus

- **ShortName:** `MOUNT OLYMPUS` (13)
- **Fantasy:** you burst out of the dark into golden light above a sea of cloud: white marble temples on mountain-top
  islands, laurel and cypress, and columns that throw lightning.
- **Why it follows section 10:** through the black hole lies the realm of the gods, the first "divine" place of the
  ladder (Sacred, Divine and Celestial pets). Darkest section into brightest.
- **Corridor:** 8,850 to 10,300 (1,450 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 110,150,235 (only near the zenith) | 255,220,150 | 255,236,200 | 190,220,90 (laurel) | 255,232,190 | 2.9 | 244,240,230 / 255,206,70 |

Told apart from Breeze Valley by the warm gold sky and cloud sea (section 1 is blue over green), white rock and
marble instead of grass islands, dark cypress instead of round trees.

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `TempleIsle` | 26 | `bigIsland`, 0 | a chunk of pale rock carrying a small round temple (a ring of columns under a gold dome) and one cypress |
| `ColumnRow` | 16 | `ruinPillar`, 0.05 | three fluted marble columns with gold capitals on a broken step, one fallen |
| `BoltPillar` | 15 | `lightningRod`, 0.05 | one tall column with a gold orb finial that arcs a Neon bolt down to the cloud (blinks with the `StormFlash` tag, as `TeslaCoil` does) |
| `LaurelCloud` (accent) | 14 | `cloud`, 0 | a small golden cumulus puff with a laurel wreath floating over it |

- **THEMES row:** `TempleIsle, LaurelCloud, ColumnRow, BoltPillar, LaurelCloud, TempleIsle, ColumnRow, LaurelCloud, BoltPillar, TempleIsle, ColumnRow, LaurelCloud`. **ACCENTS:** `LaurelCloud`.
- **Side wall:** `OlympusCliff` (`WALL_TALL` 1.35): a white mountain face stepped in terraces, colonnades on the
  ledges, thin falls of gold light (Neon strips), cypress and olive trees, a snow cap on the skyline.
- **Run pickup:** `AmbrosiaCup`, "Ambrosia Cup", Stardust `1.1e7 * 2 / 3` (seed): a small gold cup of glowing nectar.
- **Gate (`ArchGate_11`):** a temple front: four marble columns each side of the opening on three steps, a triangular
  pediment over the top with a gold lightning bolt in relief (Neon), gold ornaments on the three corners.
- **Framing beat:** odd = a pair of `BoltPillar` with a bolt arcing over the tunnel (copy section 3's `TeslaCoil` /
  `TeslaArc` branch, bolt in white-gold); even = a pair of `ColumnRow` leaning in and a gold `LayeredDeck` puff below.
- **Landmarks:** `{ K.TempleIsle, "L" }`, `{ K.BoltPillar, "R" }`. **Mega:** `OlympusPeak` (R 60, fallback `stormPeak`,
  side `"L"`): a mountain rising through the cloud with a ring of cloud round its middle and a great temple with a
  blazing gold brazier on top.
- **Storm cloud look:** reuse `StormAnvil` with its `BoltBranch` (sections 1-3), light in white-gold: a small
  thunderhead. Needs the `buildCloud` choice to read a table instead of `zone.Id >= 6`.
- **Ambient particles:** laurel leaves on the `T.petal` texture, 190,215,110 to 255,226,130, rate 10 (copy the section
  1 petal layer); `twinkles(11, 16, gold, 0.5, 0)`; `deep(11, 2, T.dust, 255,236,200, 22, 34, 0.88, 8, 0)`; far sheet
  lightning as section 3, white-gold and rarer.
  Wake row: `{ "vfx_petal", 4, Vector3.new(44, 1, 34), Vector3.new(-6, 15, -8), RGB(200, 220, 120), 0.55, 7, 2, -0.5, 0.1 }` (leaves falling).
- **Cloud sea row:** `{ RGB(255, 232, 190), 0, false, "LayeredDeck" }`. `SkyMotion.CLOUDS.MountOlympus = 255,232,190`.
- **Sky painting:** hero = a low sun behind a distant temple mountain at 30 degrees elevation, towers of gold cumulus
  either side. Floor pair `(255,232,196)`, `(240,200,150)`. `EventSky`: Name `MountOlympus`, Clock 9.5, Look tint
  255,250,236, brightness 0.03, contrast 0.04, saturation 0.08.
- **Wake backdrop:** a temple terrace.
  - Dress: `{ "ColumnRow", -15, 0, -22, 20, 0.6, "g" }`, `{ "ColumnRow", 16, 0, -24, 200, 0.7, "g" }`,
    `{ "BoltPillar", -22, 0, -34, 0, 0.6, "g" }`, `{ "BoltPillar", 23, 0, -33, 0, 0.55, "g" }`,
    `{ "VoxTree", -11, 0, -12, 40, 0.9, "g" }`, `{ "Planter", 11, 0, -9, 15, 1, "g" }`,
    `{ "ColumnRow", 12.5, 0, 8, 100, 0.26, "g" }`, `{ "OlympusPeak", -130, 60, -340, 25, 1.7, "s" }`,
    `{ "TempleIsle", 120, 85, -210, -30, 1.5, "s" }`, `{ "TempleIsle", -60, 110, -180, 60, 1.1, "s" }`,
    `{ "FlatCumulus", -70, 45, -120, 0, 2.2, "s", 1 }`, `{ "FlatCumulus", 60, 70, -150, 0, 2.6, "s", 1 }`,
    `{ "LayeredDeck", 0, 30, -200, 0, 2.4, "s", 0.8 }`.
  - Bed: a round marble dais (disc 9.6 wide in 244,240,230, cream inner disc 7.4 wide); a gold Neon inlay ring that
    breathes; a wreath of 14 small laurel-leaf parts round the bed (the `ring` helper); six white feathers (`feathers`).
- **Wing tier 11:** `OlympianWings`, "Olympian Wings", Speed 450, StaminaSeconds 22.4. Broad white eagle wings (bird
  anatomy as tiers 1-3, larger primaries), a band of gold laurel leaves across the coverts, gold primary tips, a Neon
  bolt inlaid along the arm; Mid pair gold.

---

### 1.5 Section 12: Astral Pantheon

- **ShortName:** `ASTRAL PANTHEON` (15)
- **Fantasy:** a glass temple at the edge of the starry universe: the floor is a star chart, the roof is open, and the
  signs of the zodiac stand overhead as line drawings of light.
- **Why it follows section 11:** Olympus is where the gods live; the Pantheon is their observatory above it, where the
  constellations (the game's name) are kept. It closes the "divine" block and is the last place inside the universe.
- **Name:** the GDD roadmap calls it "Celestial Pantheon". Celestial is now a rarity, so it is renamed.
- **Corridor:** 10,300 to 11,850 (1,550 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 3,18,34 | 24,120,130 | 18,84,104 | 255,170,140 (rose-gold) | 40,170,170 mist shelf, Neon, 0.6 transparent; no cloud meshes | 1.6 | 200,236,236 (frosted glass) / 255,214,150 |

Told apart from the navy sections (4, 5, 8) by teal instead of blue, clear glass instead of white hulls or rock, and
rose-gold metal; from Zodiac Nebula (6) by having no purple and no nebula cloud.

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `StarChartDisc` | 22 | `holoRing`, 0.3 | a round floor-plate of frosted teal glass with a rose-gold rim and a star map in white Neon lines and dots on top |
| `SignRing` | 22 | `holoRing`, 0.35 | an open rose-gold ring with twelve star studs and, standing on its top, one zodiac animal as a line drawing (white Neon sticks and star balls). Four variants are enough: Ram, Bull, Crab, Scorpion |
| `GlassObelisk` | 14 | `monolith`, 0.08 | a tall clear-glass prism (0.3 transparent) with a rose-gold cap and base and a thin white Neon core |
| `StarLantern` (accent) | 10 | `beacon`, 0.1 | an eight-point star of white Neon in a small rose-gold cage |

- **THEMES row:** `GlassObelisk, StarChartDisc, SignRing, StarLantern, GlassObelisk, StarChartDisc, StarLantern, SignRing, GlassObelisk, StarChartDisc, StarLantern, GlassObelisk`. **ACCENTS:** `StarLantern`.
- **Side wall:** `PantheonColonnade` (`WALL_TALL` 1.5): a curved wall of tall frosted-glass columns on a stepped base
  under a rose-gold beam; in the gaps, constellation line drawings; star-chart floor steps below; back plane dark teal glass.
- **Run pickup:** `ZodiacSeal`, "Zodiac Seal", RunLuck `0.40 * 2 / 3`: a rose-gold coin with a white star pattern.
- **Gate (`ArchGate_12`):** a rose-gold crown ring round the tunnel with twelve glass points, each tipped by a white
  Neon star (REF-214); it turns slowly (`Util.SpinBlades`, as the armillary ring).
- **Framing beat:** odd = a `SignRing` round the tunnel, the next sign each time; even = a pair of `GlassObelisk` leaning in.
- **Landmarks:** `{ K.StarChartDisc, "D" }` (you fly over a giant star map), `{ K.GlassObelisk, "R" }`. **Mega:**
  `PantheonDome` (R 60, fallback `ruinTemple`, side `"U"`): an open-roofed round glass temple with rose-gold ribs and
  a slowly turning orrery inside.
- **Storm cloud look:** `VoidRift`.
- **Ambient particles:** `twinkles(12, 26, white to rose to aqua, 0.5, 0)`; `motes(12, 10, RGB(255,220,200),
  RGB(150,240,235), 0.2, 0)`; `deep(12, 2, T.dust, teal, 30, 40, 0.88, 4, 0)`; shooting stars as section 5.
  Wake row: `{ "vfx_star4", 5, Vector3.new(40, 12, 30), Vector3.new(0, 8, -10), RGB(255, 220, 200), 0.35, 5, 0.4, 0, 0.3 }`.
- **Cloud sea row:** `{ RGB(40, 170, 170), 0.6, true, "LayeredDeck" }`.
- **Sky painting:** hero = a wheel of twelve constellation line drawings round one rose-gold pole star at 35 degrees
  elevation, a faint chart grid over the rest. Floor pair `(14,64,84)`, `(4,24,40)`. `EventSky`: Name
  `AstralPantheon`, Clock 12.5, Look tint 226,244,248, brightness -0.03, contrast 0.12, saturation 0.06.
- **Wake backdrop:** the star-chart floor.
  - Dress: `{ "GlassObelisk", -13, 0, -19, 15, 0.6, "g" }`, `{ "GlassObelisk", 15, 0, -22, 200, 0.75, "g" }`,
    `{ "GlassObelisk", 0, 0, -35, 90, 0.9, "g" }`, `{ "StarLantern", -20, 0, -11, 0, 0.5, "g" }`,
    `{ "StarLantern", 19, 0, -9, 0, 0.45, "g" }`, `{ "StarLantern", 12, 0, 8, 0, 0.3, "g" }`,
    `{ "GlassObelisk", -12.5, 0, 8, 130, 0.26, "g" }`, `{ "PantheonDome", 0, 90, -340, 0, 1.6, "s" }`,
    `{ "SignRing", -100, 100, -220, 25, 1.4, "s" }`, `{ "SignRing", 110, 120, -240, -25, 1.2, "s" }`,
    `{ "StarChartDisc", -50, 60, -160, 15, 1.3, "s" }`, `{ "StarRing", 70, 140, -150, -40, 1.1, "s" }`.
  - Bed: a star-chart plate (disc 9.6 wide in 14,64,84, inner disc 7.4 wide a little lighter); one constellation
    drawn round the body in white Neon (six thin bars, seven dots); a rose-gold rim ring that breathes; twelve small
    glass prisms on the rim at the clock positions.
- **Wing tier 12:** `AstralWings`, "Astral Glass Wings", Speed 490, StaminaSeconds 23.7. Feathers of frosted teal glass
  with rose-gold quills; one constellation drawn across the coverts of each wing (white Neon nodes and lines); Mid
  pair clear glass with a rainbow edge line.

---

### 1.6 Section 13: Chrono Sanctum

- **ShortName:** `CHRONO SANCTUM` (14)
- **Fantasy:** outside the universe, time is a place: a dusk desert where golden sand falls upward through giant
  hourglasses, gears turn in the sky and the bones of ancient beasts arch over the route.
- **Why it follows section 12:** the Pantheon stood at the edge of the starry universe. One step past the edge and you
  are outside time. First of the "beyond" block: Eternal, Cosmic and Supreme appear. Its pets are animals time forgot.
- **Corridor:** 11,850 to 13,500 (1,650 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 50,34,66 | 255,176,96 | 214,150,110 | 64,224,200 (verdigris turquoise) | 255,206,150 | 2.2 | 226,186,120 (sand) / 190,120,60 (copper) |

The only desert and the only brass section. Mars (7) is dark red with orange lava; this is pale sand under an amber
dusk with a cool turquoise accent.

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `HourglassIsle` | 24 | `bigIsland`, 0 | a brass-framed hourglass standing on a chunk of sand rock, its sand a thin gold Neon stream |
| `CogRing` | 20 | `holoRing`, 0.35 | an open brass gear (a ring with twelve teeth, no spokes) with turquoise jewels and verdigris patches; turns slowly |
| `FossilRib` | 20 | `moonArch`, 0.05 | a dune chunk with a curved row of giant ivory ribs and a horned skull half buried |
| `SundialStone` (accent) | 12 | `moonRock`, 0.3 | a small stone disc with a copper pointer and turquoise hour marks |

- **THEMES row:** `HourglassIsle, SundialStone, FossilRib, CogRing, SundialStone, HourglassIsle, FossilRib, SundialStone, CogRing, HourglassIsle, FossilRib, SundialStone`. **ACCENTS:** `SundialStone`.
- **Side wall:** `DuneCanyon` (`WALL_TALL` 1.4): a sandstone canyon wall in warm level bands (layers of time) with
  giant fossils in it (a spiral shell, ribs), half gears sticking out, sand-falls (pale Neon strips) and one clock face carved high up.
- **Run pickup:** `SandOfTime`, "Sand of Time", Stardust `1.05e8 * 2 / 3` (seed): a tiny brass hourglass of glowing sand.
- **Gate (`ArchGate_13`):** two giant ivory tusks crossing into a pointed arch over the tunnel, a brass clock face hung
  at the apex with turquoise Neon hands that turn, shattered clock pieces floating round the feet (REF-208).
- **Framing beat:** odd = a `CogRing` round the tunnel, turning (copy the section 6 ring branch with `SpinBlades`);
  even = a pair of `FossilRib` arching in from both sides.
- **Landmarks:** `{ K.HourglassIsle, "L" }`, `{ K.FossilRib, "D" }`. **Mega:** `GrandHourglass` (R 60, fallback
  `ruinTemple`, side `"R"`): a colossal hourglass leaning 15 degrees whose sand flows up, with a ring of numeral
  stones orbiting its waist.
- **Storm cloud look:** reuse `PlasmaMine` (section 4's spinning mine with debris) tinted brass: it reads as a spinning cog.
- **Ambient particles:** gold sand rising: `motes(13, 26, RGB(255,214,140), RGB(255,240,200), 0.22, -0.6)`; a sparse
  layer of small turning gears on `T.gear` (rate 2, size 2 to 3, brass; plain motes while the texture is missing);
  `deep(13, 3, T.dust, 255,210,150, 26, 38, 0.86, 6, 0)`.
  Wake row: `{ "vfx_dust", 5, Vector3.new(40, 1, 30), Vector3.new(0, 0.4, -8), RGB(255, 214, 140), 0.6, 6, 1.2, 0.3, 0.45 }` (sand rising).
- **Cloud sea row:** `{ RGB(240, 190, 120), 0, false, "LayeredDeck" }` (a dune sea). `SkyMotion.CLOUDS.ChronoSanctum = 255,206,150`.
- **Sky painting:** hero = a huge low sun crossed by two clock hands at 25 degrees elevation, dune silhouettes and
  veils of sand below it. Floor pair `(226,170,110)`, `(150,96,70)`. `EventSky`: Name `ChronoSanctum`, Clock 17,
  Look tint 255,240,222, brightness 0, contrast 0.08, saturation 0.06.
- **Wake backdrop:** a sundial plaza in the dunes.
  - Dress: `{ "HourglassIsle", -16, 0, -24, 20, 0.55, "g" }`, `{ "CogRing", 17, 0, -24, 80, 0.5, "g" }`,
    `{ "FossilRib", 0, 0, -36, 0, 0.8, "g" }`, `{ "SundialStone", -20, 0, -11, 30, 0.5, "g" }`,
    `{ "SundialStone", 19, 0, -9, 160, 0.45, "g" }`, `{ "SundialStone", 12, 0, 8.5, 70, 0.3, "g" }`,
    `{ "FossilRib", -12.5, 0, 8, 10, 0.22, "g" }`, `{ "GrandHourglass", 120, 110, -360, -15, 1.7, "s" }`,
    `{ "HourglassIsle", -120, 75, -210, 30, 1.4, "s" }`, `{ "CogRing", -60, 110, -170, 20, 1.6, "s" }`,
    `{ "CogRing", 70, 130, -190, -30, 1.2, "s" }`.
  - Bed: a sundial (disc 9.8 wide in 226,186,120, inner disc 7.4 wide); twelve turquoise hour blocks round the rim;
    a copper pointer blade standing behind the head; two rings of sand ripples; a turquoise Neon inlay ring that breathes.
- **Wing tier 13:** `ChronoWings`, "Clockwork Wings", Speed 530, StaminaSeconds 25.0. Each feather is a clock hand: a
  blued-steel blade with a brass spine; coverts are overlapping gear segments; one gear with a turquoise Neon jewel
  at each shoulder; Mid pair glass blades filled with glowing sand.

---

### 1.7 Section 14: World Tree

- **ShortName:** `WORLD TREE` (10)
- **Fantasy:** a tree bigger than galaxies: you fly up between its glowing branches, where every hanging lantern-fruit
  holds a tiny universe and the leaves shed green starlight.
- **Why it follows section 13:** after time comes life. The tree is rooted in the sands of time and universes hang on
  it as fruit, so you are now climbing above universes themselves.
- **Corridor:** 13,500 to 15,250 (1,750 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 4,26,22 | 40,170,110 | 24,110,80 | 255,214,110 (lantern gold) | 60,190,120 canopy mist, Neon, 0.55 transparent | 1.8 | 70,150,80 (moss) / 120,80,50 (bark) |

Told apart from Breeze Valley (bright day, grass) by being a night forest, and from Cyber Mothership (neon green on
violet, hard panels) by brown bark, round organic shapes and warm gold light.

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `BranchBridge` | 26 | `bigIsland`, 0.05 | a curved length of giant branch with a moss top, clusters of glowing leaves and two or three hanging lantern-fruits |
| `VineHoop` | 24 | `holoRing`, 0.3 | an open wreath of braided vine with leaves, flowers and three lanterns |
| `LeafIsle` | 20 | `grassIsland`, 0 | a giant curled leaf carrying a small moss garden with glowing mushrooms and ferns |
| `LanternFruit` (accent) | 12 | `balloon`, 0.1 | a glowing gold fruit (a Neon core in a glass skin) with a tiny pinwheel galaxy of white dots inside, a stem and two leaves |

- **THEMES row:** `BranchBridge, LanternFruit, LeafIsle, VineHoop, LanternFruit, BranchBridge, LeafIsle, LanternFruit, VineHoop, BranchBridge, LeafIsle, LanternFruit`. **ACCENTS:** `LanternFruit`.
- **Side wall:** `TrunkWall` (`WALL_TALL` 1.65): the trunk itself: tall ridged plates of bark with glowing sap veins
  (gold-green Neon), steps of shelf fungus, hanging roots and vines, knot-holes with lantern light inside, moss ledges.
- **Run pickup:** `WorldSeed`, "World Seed", RunLuck `0.45 * 2 / 3`: a glowing gold-green acorn with one leaf.
- **Gate (`ArchGate_14`):** two branches grow in from the sides and braid into a round wreath round the tunnel, with
  leaves and flowers on it and three large lantern-fruits hanging from its top.
- **Framing beat:** odd = a `VineHoop` round the tunnel; even = a pair of `BranchBridge` reaching in from the sides.
- **Landmarks:** `{ K.BranchBridge, "R" }`, `{ K.LeafIsle, "D" }`. **Mega:** `WorldTreeCrown` (R 60, fallback
  `bigIsland`, side `"L"`): the main trunk rising out of the mist into a crown disc dotted with hundreds of lantern lights.
- **Storm cloud look:** `VoidRift` (or `CryoShard` tinted thorn-green; no new mesh either way).
- **Ambient particles:** glowing leaves on `T.petal`, 170,255,120 to 255,226,130, rate 12, light emission 0.7;
  fireflies: `twinkles(14, 18, RGB(200,255,120) to RGB(255,240,150), 0.45, 0)`; `deep(14, 3, T.dust, 60,180,120, 26, 38, 0.86, 5, 0)`.
  Wake row: `{ "vfx_petal", 5, Vector3.new(44, 1, 34), Vector3.new(0, 16, -8), RGB(170, 255, 120), 0.55, 8, 1.6, -0.35, 0.1 }`.
- **Cloud sea row:** `{ RGB(40, 160, 100), 0.55, true, "LayeredDeck" }`.
- **Sky painting:** hero = the crown of the tree at 40 degrees elevation: a dome of lantern dots with branch lines
  running in to it. Floor pair `(16,70,50)`, `(4,24,18)`. `EventSky`: Name `WorldTree`, Clock 13, Look tint
  230,250,236, brightness -0.03, contrast 0.12, saturation 0.1.
- **Wake backdrop:** a mossy hollow on a branch.
  - Dress: `{ "LeafIsle", -15, 0, -22, 20, 0.6, "g" }`, `{ "LeafIsle", 16, 0, -25, 200, 0.7, "g" }`,
    `{ "LanternFruit", -10, 0, -12, 0, 0.5, "g" }`, `{ "LanternFruit", 11, 0, -14, 0, 0.6, "g" }`,
    `{ "VoxTree", -23, 0, -31, 90, 1.3, "g" }`, `{ "VoxTree", 24, 0, -33, 0, 1.2, "g" }`,
    `{ "LanternFruit", 12, 0, 8, 0, 0.3, "g" }`, `{ "Hedge", -13, 0, 7, 75, 0.8, "g" }`,
    `{ "WorldTreeCrown", -140, 120, -400, 20, 1.8, "s" }`, `{ "BranchBridge", 40, 100, -230, 70, 1.6, "s" }`,
    `{ "BranchBridge", -70, 80, -170, -20, 1.2, "s" }`, `{ "VineHoop", 90, 120, -190, -30, 1.3, "s" }`,
    `{ "LanternFruit", -30, 60, -110, 0, 1.2, "s", 0.3 }`, `{ "LanternFruit", 50, 75, -130, 0, 1.5, "s", 0.3 }`.
  - Bed: a moss nest (disc 9.6 wide in 70,150,80, lighter inner disc 7.2 wide); a ring of ten mushrooms (a stalk and
    a cap disc; the caps Neon 170,255,130 and breathing); eight fern blades near the camera's right (as section 1's
    tall grass); one big curled leaf across the legs as a blanket.
- **Wing tier 14:** `CanopyWings`, "World Tree Wings", Speed 570, StaminaSeconds 26.3. A bark-brown branch for the arm;
  leaf-shaped feathers from deep green at the root to glowing lime-gold at the tips; small lantern beads (gold Neon)
  hanging along the trailing edge of the top pair; Mid pair translucent gold maple-seed blades.

---

### 1.8 Section 15: Starsea Lagoon

- **ShortName:** `STARSEA LAGOON` (14)
- **Fantasy:** above the crown of the tree lie the waters the first stars were born in: a warm glowing lagoon in the
  sky where coral reefs float, stars sink like pearls and waterfalls pour upward.
- **Why it follows section 14:** the tree's crown drinks from this sea; all life, and every star, came out of it. One
  step from the origin. It is the only fully bright aqua section, so it cannot be mistaken for the ice rings.
- **Corridor:** 15,250 to 17,100 (1,850 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 16,110,150 | 170,255,235 | 90,220,215 | 255,120,110 (coral) | 220,255,248 (sea foam) | 2.5 | 250,236,200 (pearl sand) / 255,232,150 |

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `ReefIsle` | 22 | `candyIsle`, 0.05 | a chunk of pale sand rock overgrown with branching coral in coral-pink, lilac and yellow, and a few anemones |
| `TideRing` | 24 | `holoRing`, 0.3 | an open ring of water (aqua glass, 0.45 transparent) studded with glowing pearls, foam on its top |
| `ShellSpire` | 15 | `spire`, 0.08 | a giant spiral shell standing upright, pearl-white with a gold lip, a pearl glowing in its mouth |
| `PearlStar` (accent) | 9 | `comet`, 0.4 | a five-armed star of pearl with a gold glow, inside a bubble |

- **THEMES row:** `ReefIsle, PearlStar, ShellSpire, TideRing, PearlStar, ReefIsle, ShellSpire, PearlStar, TideRing, ReefIsle, ShellSpire, PearlStar`. **ACCENTS:** `PearlStar`.
- **Side wall:** `ReefWall` (`WALL_TALL` 1.45): a reef cliff: terraces of table coral, tube sponges, giant clams with
  glowing pearls, kelp ribbons, sand ledges, and waterfalls that run upward (aqua-white Neon strips with foam at the top).
- **Run pickup:** `StarPearl`, "Star Pearl", Stardust `9.5e8 * 2 / 3` (seed): a glowing pearl in an open gold-rimmed shell.
- **Gate (`ArchGate_15`):** a ring of water round the tunnel held between two giant facing clam shells at its lower
  corners, coral growing over its top, pearls along it.
- **Framing beat:** odd = a `TideRing` round the tunnel; even = a pair of `ShellSpire` leaning in.
- **Landmarks:** `{ K.ReefIsle, "D" }`, `{ K.ShellSpire, "L" }`. **Mega:** `GreatPearl` (R 60, fallback `planet`,
  side `"R"`): a colossal open clam holding a moon-sized glowing pearl, with water falling upward from its lip.
- **Storm cloud look:** reuse `PlasmaMine` tinted violet-black: it reads as a sea urchin.
- **Ambient particles:** bubbles rising on `T.bubble` (rate 16, size 0.5 to 1.2, acceleration +2; sparkles while the
  texture is missing); `twinkles(15, 20, white to aqua, 0.5, 0)` for the shimmer; `deep(15, 3, T.dust, 210,255,245, 26, 38, 0.88, 5, 0)`.
  Wake row: `{ "vfx_star4", 5, Vector3.new(40, 1, 30), Vector3.new(0, 0.5, -8), RGB(210, 255, 245), 0.3, 6, 1, 0.25, 0.3 }` (pearl sparks rising).
- **Cloud sea row:** `{ RGB(120, 240, 230), 0.5, true, "LayeredDeck" }`. `SkyMotion.CLOUDS.StarseaLagoon = 220,255,248`.
- **Sky painting:** hero = a rippling water surface seen from below with a net of light on it and one bright pearl
  glow at 40 degrees elevation. Floor pair `(90,220,210)`, `(30,150,170)`. `EventSky`: Name `StarseaLagoon`, Clock
  11, Look tint 236,255,250, brightness 0.02, contrast 0.04, saturation 0.1.
- **Wake backdrop:** a sandbar in the lagoon.
  - Dress: `{ "ShellSpire", -13, 0, -19, 15, 0.6, "g" }`, `{ "ShellSpire", 16, 0, -22, 200, 0.75, "g" }`,
    `{ "ReefIsle", -21, 0, -12, 30, 0.5, "g" }`, `{ "ReefIsle", 20, 0, -10, 160, 0.45, "g" }`,
    `{ "ReefIsle", 0, 0, -35, 90, 0.7, "g" }`, `{ "PearlStar", 12, 0, 8, 10, 0.4, "g" }`,
    `{ "PearlStar", -12.5, 0, 7.5, 130, 0.3, "g" }`, `{ "GreatPearl", 110, 120, -380, -20, 1.7, "s" }`,
    `{ "TideRing", -90, 90, -230, 20, 1.3, "s" }`, `{ "ReefIsle", -130, 70, -200, 30, 1.6, "s" }`,
    `{ "ReefIsle", 60, 60, -140, 50, 1.2, "s", 0.4 }`, `{ "TideRing", 30, 140, -170, 60, 1, "s" }`.
  - Bed: a sandbar (disc 9.6 wide in 250,236,200, lighter inner disc 7.4 wide); a ring of shallow water round it
    (aqua Neon, 0.5 transparent, breathing); twelve shells and coral nubs in pink, lilac and yellow; five small stars.
- **Wing tier 15:** `TideWings`, "Starsea Wings", Speed 610, StaminaSeconds 27.6. Wings like a ray's fins: translucent
  aqua membranes between pearl-white ribs, a frilled coral-pink edge, a glowing pearl at each rib tip; Mid pair
  ribbons of water (aqua glass).

---

### 1.9 Section 16: First Light

- **ShortName:** `FIRST LIGHT` (11)
- **Fantasy:** the top of everything: a white-gold dawn that never ends, where the first star is being lit. Islands
  of pale stone circle a newborn sun, and every colour is still one beam being split for the first time.
- **Why it follows section 15:** the sea was only reflecting a light; this is its source. The end of the ladder and
  the origin of every constellation below.
- **Corridor:** 17,100 to 19,050 (1,950 studs).

| Sky top | Horizon | Fog | Accent | Cloud tint | Brightness | Ground top / trim |
| :--- | :--- | :--- | :--- | :--- | :-: | :--- |
| 200,190,255 | 255,248,225 | 255,244,224 | 255,255,250 (white) | 255,248,236 | 3.0 | 250,246,236 (pearl stone) / 255,214,110 |

Told apart from Mount Olympus (saturated gold sky, Greek buildings) by a pale pearl-lavender sky, no buildings at
all (only crystal, rings and smooth stone), and thin spectrum lines on every edge. Told apart from Rainbow Cloudlands
by using straight split beams, never rainbow arches, on a white base instead of pink.

| Corridor prop | R | Fallback, tilt | What it is |
| :--- | :-: | :--- | :--- |
| `DawnShard` | 18 | `cosmicCrystal`, 0.12 | a tall pearl-white crystal with a gold core; its edges carry four thin Neon lines in the colours of `RAINBOW` |
| `HaloRing` | 24 | `holoRing`, 0.35 | a thin perfect gold ring crossed by a fainter white one; turns slowly |
| `FirstIsle` | 22 | `grassIsland`, 0 | a smooth pale islet of rounded stones with one tiny tree in gold leaf and a pool of light on top |
| `LightSeed` (accent) | 9 | `beacon`, 0.2 | a small white-gold orb with three short rays: a baby star |

- **THEMES row:** `DawnShard, LightSeed, FirstIsle, HaloRing, LightSeed, DawnShard, FirstIsle, LightSeed, HaloRing, DawnShard, FirstIsle, LightSeed`. **ACCENTS:** `LightSeed`.
- **Side wall:** `RadiantWall` (`WALL_TALL` 1.5): immense pearl crystal columns of different heights (like basalt
  columns, but pale and half clear) with gold seams, wide shafts of white-gold Neon rising between them, thin spectrum edge lines.
- **Run pickup:** `FirstSpark`, "First Spark", RunLuck `0.50 * 2 / 3`: a white-gold four-point star in a thin rainbow ring.
- **Gate (`ArchGate_16`):** a sunburst: a gold ring round the tunnel with sixteen pearl-crystal rays, long and short in
  turn, each tipped in one section's accent colour, section 1's green to section 16's white: the whole ladder meets here.
- **Framing beat:** odd = a `HaloRing` round the tunnel, turning; even = a pair of `DawnShard` leaning in with one
  thin Neon beam crossing above the tunnel between their tips.
- **Landmarks:** `{ K.FirstIsle, "L" }`, `{ K.DawnShard, "R" }`. **Mega:** `NewbornSun` (R 60, fallback `planet`,
  side `"U"`): a white-gold Neon sun with a soft glow sprite behind it (as the `WarnGlow` billboard), three thin gold
  rings orbiting it and sixteen tiny coloured stars on those rings.
- **Storm cloud look:** `VoidRift`: a dark rift reads well in a white world ("the last shadows").
- **Ambient particles:** `twinkles(16, 30, FXKit.cs(pastel spectrum), 0.6, 0)`; white-gold ribbons on `T.wisp` (copy
  section 4's aurora layer, rate 2); rising gold-white `motes(16, 12, ..., 0.2, -0.4)`; `deep(16, 2, T.dust, 255,248,236, 24, 36, 0.9, 5, 0)`.
  Wake row: `{ "vfx_twinkle_fb", 6, Vector3.new(38, 14, 30), Vector3.new(0, 8, -10), RGB(255, 244, 200), 0.6, 3, 0.4, 0, 0.2 }`.
- **Cloud sea row:** `{ RGB(255, 246, 226), 0, false, "FlatCumulus" }`. `SkyMotion.CLOUDS.FirstLight = 255,248,236`.
- **Sky painting:** hero = the newborn sun at 35 degrees elevation inside one thin halo circle, with sixteen thin
  spectrum rays. Floor pair `(255,246,226)`, `(250,224,190)`. `EventSky`: Name `FirstLight`, Clock 8.5, Look tint
  255,250,240, brightness 0.04, contrast 0.02, saturation 0.02.
- **Wake backdrop:** the first island, the moment before sunrise. The pets here are pale (Supreme is pearl), so the
  set is the dark one: ground at about 70 % value and the sun low behind the pets as a rim light.
  - Dress: `{ "DawnShard", -13, 0, -19, 15, 0.6, "g" }`, `{ "DawnShard", 15, 0, -22, 200, 0.8, "g" }`,
    `{ "DawnShard", -22, 0, -31, 40, 0.9, "g" }`, `{ "FirstIsle", 22, 0, -32, 0, 0.5, "g" }`,
    `{ "LightSeed", -10, 0.8, -11, 0, 0.5, "g" }`, `{ "LightSeed", 11, 0.8, -9, 0, 0.45, "g" }`,
    `{ "DawnShard", 12.5, 0, 8, 100, 0.24, "g" }`, `{ "LightSeed", -12, 0.6, 8.5, 0, 0.3, "g" }`,
    `{ "NewbornSun", 0, 45, -320, 0, 1.3, "s" }`, `{ "HaloRing", 0, 45, -300, 0, 2.4, "s" }`,
    `{ "FirstIsle", -130, 80, -210, 30, 1.5, "s" }`, `{ "FirstIsle", 120, 100, -190, -30, 1.2, "s" }`,
    `{ "HaloRing", 80, 130, -160, 40, 1.1, "s" }`.
  - Bed: a smooth pearl stone slab (disc 9.6 wide in 250,246,236 dimmed to 70 %, inner disc 7.4 wide); a gold Neon
    inlay ring that breathes; sixteen small crystal nubs on the rim, one in each section's accent colour (as the
    gate); six white feathers.
- **Wing tier 16:** `FirstLightWings`, "First Light Wings", Speed 650, StaminaSeconds 28.9. Pearl-white crystal
  feathers with gold quills; each primary is a prism whose tip carries one spectrum colour, so the span shows the
  whole spectrum in order; a small halo ring behind the shoulders (an extra build, as tier 8's planet); Mid pair
  solid white-gold Neon light blades.

---

### 1.10 Wing tiers 10-16

All keep tier 6's third (Mid) pair, as tiers 7-9 do. Span: +0.4 a tier as today (16.4 at tier 9, so 16.8 to 19.2);
check the chase camera from tier 13 up. `WingsConfig.MAX_SPEED` becomes 650.

| Tier | Id | Name | Speed | StaminaSeconds | Speed x Stamina / section end | WingPowerMult (seed) | Cost (seed) | Primary / Secondary / Trail |
| :-: | :--- | :--- | :-: | :-: | :--- | :-: | :-: | :--- |
| 10 | `HorizonWings` | Event Horizon Wings | 410 | 21.1 | 8,651 / 8,850 (97.8 %) | 23 | 1.15e11 | 16,12,28 / 255,184,64 / 150,90,255 |
| 11 | `OlympianWings` | Olympian Wings | 450 | 22.4 | 10,080 / 10,300 (97.9 %) | 31 | 4.1e11 | 248,244,236 / 255,206,70 / 255,236,150 |
| 12 | `AstralWings` | Astral Glass Wings | 490 | 23.7 | 11,613 / 11,850 (98.0 %) | 42 | 1.5e12 | 190,236,236 / 255,170,140 / 255,236,220 |
| 13 | `ChronoWings` | Clockwork Wings | 530 | 25.0 | 13,250 / 13,500 (98.1 %) | 57 | 5.3e12 | 196,140,70 / 64,224,200 / 255,214,140 |
| 14 | `CanopyWings` | World Tree Wings | 570 | 26.3 | 14,991 / 15,250 (98.3 %) | 78 | 1.9e13 | 40,150,90 / 255,214,110 / 170,255,130 |
| 15 | `TideWings` | Starsea Wings | 610 | 27.6 | 16,836 / 17,100 (98.5 %) | 106 | 6.9e13 | 120,235,225 / 255,232,150 / 190,255,245 |
| 16 | `FirstLightWings` | First Light Wings | 650 | 28.9 | 18,785 / 19,050 (98.6 %) | 144 | 2.5e14 | 252,248,238 / 255,214,110 / 255,246,210 |

WingPowerMult continues the x 1.36 step of tiers 7-9 (9, 12.5, 17). Cost continues the tier 8 to 9 ratio (x 3.6):
both are seeds for the sim, which set today's costs.

### 1.11 `ZonesConfig` draft rows

Same shape as the existing rows. `StardustPerStud` continues x 2.7 a section and `WingPowerPerStud` x 1.38 (the 7-9
steps); Stardust pickups are about 12 % of a full run's distance pay (10.7 % at section 7, 13.3 % at section 9). All
economy values are seeds. `Breakthrough` is left empty: the owner decides the rewards (pen spaces are already at
their cap of 10).
`GateRef` / `ShatterRef` / `GroundRef` reuse the three mood references each section has in the checklist (REF-207 to
REF-215 for 10-12); 13-16 have none yet.

```lua
	{
		Id = 10, Name = "Event Horizon", ShortName = "EVENT HORIZON", StartS = 7500, EndS = 8850,
		RefSpeed = 410, RefFlightTime = 21.1, StormClouds = 18, RingGapMult = 1.35, StardustPerStud = 2200, WingPowerPerStud = 1.25,
		Pickup = { Id = "GravitonCore", Name = "Graviton Core", Ref = "REF-208", Effect = "RunLuck", Amount = 0.35 * 2 / 3 },
		GateRef = "REF-208", ShatterRef = "REF-208", GroundRef = "REF-207",
		Colors = { Accent = c(150, 90, 255), GroundTop = c(24, 18, 40), GroundTrim = c(255, 184, 64), Sky = c(6, 4, 14), Fog = c(34, 20, 60) },
		Lighting = { ClockTime = 0, Ambient = c(70, 50, 110), OutdoorAmbient = c(80, 60, 125), FogEnd = 1900, Brightness = 1.3, AtmosphereDensity = 0.2, AtmosphereColor = c(120, 70, 190), AtmosphereDecay = c(20, 10, 50) },
		Breakthrough = {}, BadgeId = 0,
	},
	{
		Id = 11, Name = "Mount Olympus", ShortName = "MOUNT OLYMPUS", StartS = 8850, EndS = 10300,
		RefSpeed = 450, RefFlightTime = 22.4, StormClouds = 18, RingGapMult = 1.45, StardustPerStud = 6000, WingPowerPerStud = 1.7,
		Pickup = { Id = "AmbrosiaCup", Name = "Ambrosia Cup", Ref = "REF-210", Effect = "Stardust", Amount = 1.1e7 * 2 / 3 },
		GateRef = "REF-211", ShatterRef = "REF-211", GroundRef = "REF-210",
		Colors = { Accent = c(190, 220, 90), GroundTop = c(244, 240, 230), GroundTrim = c(255, 206, 70), Sky = c(240, 206, 160), Fog = c(255, 236, 200) },
		Lighting = { ClockTime = 9.5, Ambient = c(170, 160, 140), OutdoorAmbient = c(215, 205, 180), FogEnd = 2000, Brightness = 2.9, AtmosphereDensity = 0.27, AtmosphereColor = c(255, 232, 190), AtmosphereDecay = c(255, 200, 120) },
		Breakthrough = {}, BadgeId = 0,
	},
	{
		Id = 12, Name = "Astral Pantheon", ShortName = "ASTRAL PANTHEON", StartS = 10300, EndS = 11850,
		RefSpeed = 490, RefFlightTime = 23.7, StormClouds = 18, RingGapMult = 1.6, StardustPerStud = 16000, WingPowerPerStud = 2.4,
		Pickup = { Id = "ZodiacSeal", Name = "Zodiac Seal", Ref = "REF-214", Effect = "RunLuck", Amount = 0.40 * 2 / 3 },
		GateRef = "REF-214", ShatterRef = "REF-214", GroundRef = "REF-213",
		Colors = { Accent = c(255, 170, 140), GroundTop = c(200, 236, 236), GroundTrim = c(255, 214, 150), Sky = c(8, 40, 60), Fog = c(18, 84, 104) },
		Lighting = { ClockTime = 21.5, Ambient = c(90, 130, 140), OutdoorAmbient = c(100, 150, 160), FogEnd = 2000, Brightness = 1.6, AtmosphereDensity = 0.2, AtmosphereColor = c(40, 140, 150), AtmosphereDecay = c(8, 40, 60) },
		Breakthrough = {}, BadgeId = 0,
	},
	{
		Id = 13, Name = "Chrono Sanctum", ShortName = "CHRONO SANCTUM", StartS = 11850, EndS = 13500,
		RefSpeed = 530, RefFlightTime = 25.0, StormClouds = 18, RingGapMult = 1.7, StardustPerStud = 43000, WingPowerPerStud = 3.3,
		Pickup = { Id = "SandOfTime", Name = "Sand of Time", Ref = "", Effect = "Stardust", Amount = 1.05e8 * 2 / 3 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(64, 224, 200), GroundTop = c(226, 186, 120), GroundTrim = c(190, 120, 60), Sky = c(120, 84, 110), Fog = c(214, 150, 110) },
		Lighting = { ClockTime = 18.4, Ambient = c(150, 120, 110), OutdoorAmbient = c(190, 150, 125), FogEnd = 2100, Brightness = 2.2, AtmosphereDensity = 0.28, AtmosphereColor = c(255, 190, 130), AtmosphereDecay = c(150, 90, 90) },
		Breakthrough = {}, BadgeId = 0,
	},
	{
		Id = 14, Name = "World Tree", ShortName = "WORLD TREE", StartS = 13500, EndS = 15250,
		RefSpeed = 570, RefFlightTime = 26.3, StormClouds = 18, RingGapMult = 1.85, StardustPerStud = 115000, WingPowerPerStud = 4.5,
		Pickup = { Id = "WorldSeed", Name = "World Seed", Ref = "", Effect = "RunLuck", Amount = 0.45 * 2 / 3 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(255, 214, 110), GroundTop = c(70, 150, 80), GroundTrim = c(120, 80, 50), Sky = c(10, 52, 40), Fog = c(24, 110, 80) },
		Lighting = { ClockTime = 22.5, Ambient = c(90, 140, 110), OutdoorAmbient = c(100, 160, 120), FogEnd = 2100, Brightness = 1.8, AtmosphereDensity = 0.26, AtmosphereColor = c(60, 180, 120), AtmosphereDecay = c(10, 60, 40) },
		Breakthrough = {}, BadgeId = 0,
	},
	{
		Id = 15, Name = "Starsea Lagoon", ShortName = "STARSEA LAGOON", StartS = 15250, EndS = 17100,
		RefSpeed = 610, RefFlightTime = 27.6, StormClouds = 18, RingGapMult = 2.0, StardustPerStud = 310000, WingPowerPerStud = 6.2,
		Pickup = { Id = "StarPearl", Name = "Star Pearl", Ref = "", Effect = "Stardust", Amount = 9.5e8 * 2 / 3 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(255, 120, 110), GroundTop = c(250, 236, 200), GroundTrim = c(255, 232, 150), Sky = c(40, 170, 200), Fog = c(90, 220, 215) },
		Lighting = { ClockTime = 11, Ambient = c(120, 180, 180), OutdoorAmbient = c(150, 215, 210), FogEnd = 2200, Brightness = 2.5, AtmosphereDensity = 0.3, AtmosphereColor = c(140, 240, 230), AtmosphereDecay = c(30, 140, 170) },
		Breakthrough = {}, BadgeId = 0,
	},
	{
		Id = 16, Name = "First Light", ShortName = "FIRST LIGHT", StartS = 17100, EndS = 19050,
		RefSpeed = 650, RefFlightTime = 28.9, StormClouds = 18, RingGapMult = 2.1, StardustPerStud = 840000, WingPowerPerStud = 8.6,
		Pickup = { Id = "FirstSpark", Name = "First Spark", Ref = "", Effect = "RunLuck", Amount = 0.50 * 2 / 3 },
		GateRef = "", ShatterRef = "", GroundRef = "",
		Colors = { Accent = c(255, 255, 250), GroundTop = c(250, 246, 236), GroundTrim = c(255, 214, 110), Sky = c(214, 206, 255), Fog = c(255, 244, 224) },
		Lighting = { ClockTime = 6.3, Ambient = c(190, 185, 200), OutdoorAmbient = c(235, 228, 235), FogEnd = 2300, Brightness = 3.0, AtmosphereDensity = 0.3, AtmosphereColor = c(255, 246, 226), AtmosphereDecay = c(255, 214, 170) },
		Breakthrough = {}, BadgeId = 0,
	},
```

Other per-section seeds: `PetsConfig.SectionIncome` continues x 2.5: `3100, 7800, 19500, 49000, 122000, 305000,
760000`. `EventsConfig.IndexReward.Stardust` continues x 12: `1e12, 1.2e13, 1.4e14, 1.7e15, 2e16, 2.5e17, 3e18` (see
risk 8: these pass what the number formatter prints).

---

## 2. Pet roster

### 2.1 Rules used to design it

**Names.** No new pet name uses a rarity word, a mutation word (Solar, Storm, Eclipse, Golden, Emerald, Ruby,
Diamond, Rainbow, Cosmic) or a size word (Giant, Colossal). No animal is used twice among the new pets, and no new
pet repeats an existing pet's animal. Ids are the name without spaces. Longest name: "Singularity Serpent", 19
characters (the longest existing is 17).

**Roles.** Two of each role in every section of 8; in the sections of 9 one role has three (13 Stardust, 14 Luck, 15
Speed, 16 WingPower). Totals: 33 Stardust, 33 Speed, 33 Luck, 33 WingPower. The 16 Secrets are 4 of each role.

**Rarity marks.** What makes a higher rarity "more fantastical", so a rarity can be read from the model. Every new
pet's Look line already contains its mark.

| Rarity | The mark every pet of that rarity carries, on top of its animal |
| :--- | :--- |
| Common, Uncommon | a plain animal with one theme prop; glow only in the eyes or one small gem |
| Rare, Epic | one glowing feature (tips, markings) or one costume piece |
| Legendary | a theme or element part that changes the outline (balloons, a storm cloud, a planet, a clock house) |
| Mythic | a crown, armour, or an element mane or tail |
| Sacred | one thin gold halo over the head (in section 9: a hologram ring) |
| Divine | the halo, and wings, fins or a collar of light |
| Celestial | star dots joined by lines on the body, and one star orbiting it (motion `orbit`) |
| Eternal | one endless loop: a ring or ribbon round the pet that never stops turning (motion `spin` / `stream`) |
| Cosmic | a "window to space" (a dark patch full of stars on a wing, a leaf or the back) and one or two orbiting planets |
| Supreme | a crown and two halos; body pearl-white or obsidian only; thin rainbow lines on its edges |
| Secret | its own set piece, different in every section |

**Card contrast.** The Primary colour must stand off the rarity's card background all the way down the card. Rule
used: CIE76 distance of at least 30 between Primary and 11 samples down the gradient. Lowest new pet: 49.7. Six
existing pets are under 30 (risk 2).

| Rarity | Card background, top to bottom | Primary must not be | What the new pets use |
| :--- | :--- | :--- | :--- |
| Common | 96,100,110 to 40,42,48 | mid grey, black | any bright colour |
| Uncommon | 46,140,56 to 16,52,22 | green | red, cream, pink, amber, pale grey |
| Rare | 34,96,190 to 12,30,80 | blue, navy | orange, mint, sand, pale green |
| Epic | 110,46,190 to 40,14,80 | purple, navy | orange, yellow, red, pink, aqua, pale grey |
| Legendary | 214,140,24 to 90,46,6 | gold, orange, brown | blue, teal, violet, pink, blue-grey |
| Mythic | 196,36,104 to 80,10,40 | pink, red | green, gold, white, blue-grey, tan |
| Sacred | 246,224,170 to 150,108,46 (light) | white, cream, gold | dark colours only: navy, black, deep teal, deep green |
| Divine | 255,128,36 to 120,32,8 | orange, red, brown | blue, teal, green, lime, mint |
| Celestial | 66,58,200 to 14,10,60 | blue, indigo, purple | gold, orange, pink, coral, white |
| Eternal | 206,22,44 to 70,0,14 | red, dark colours | white, lime, pale gold, mint |
| Cosmic | 190,40,230 to 40,120,220 | purple, blue, magenta | amber, lime, red |
| Supreme | six-colour rainbow | any saturated colour | pearl white, or obsidian with gold |
| Secret | 8,10,18 to 0,70,70 | black, dark teal | bright or pale colours |

**Sizes** (blueprint size in studs: the larger of height and length, the `SPEC` value in `tools/art/stud_pets.py`).
Above Mythic a pet grows only 0.1 stud a rarity: the marks carry the rarity, not bulk (a Colossal is 2.5 x and the
pen is 44 studs). Classes in the table: XS under 3.5, S under 4.0, M under 4.8, L under 5.5, XL under 6.0, 2XL under
6.6, 3XL from 6.6.

| Rarity | Sections 1-4 | 5-8 | 9-12 | 13-16 |
| :--- | :-: | :-: | :-: | :-: |
| Common | 3.3 | | | |
| Uncommon | (existing) | 3.6 | | |
| Rare | (existing) | 4.3 | | |
| Epic | 5.0 | (existing) | 5.3 | |
| Legendary | 5.3 | (existing) | 5.7 | 5.8 |
| Mythic | 5.8 | (existing) | 6.3 | 6.3 |
| Sacred | | | 6.4 | 6.4 |
| Divine | | | 6.5 | 6.5 |
| Celestial | | | 6.6 | 6.6 |
| Eternal | | | | 6.7 |
| Cosmic | | | | 6.8 |
| Supreme | | | | 7.0 |
| Secret | 6.7 | 6.8 | 7.2 | 7.4 |

**Body plans and gaits.** The Body plan column names one of these. "No body plan more than twice in a section" is
counted on these names; every section has at least five different ones.

| Body plan | Rig parts (the names the game animates) | `PetGait.SPECIES` row { home, pen gait, run gait, legs in the air } | Status |
| :--- | :--- | :--- | :--- |
| Quad | `LegFL/FR/HL/HR` + `Shin*` (`chunk.post_leg`, knee) | ground, walk, trot, gallop ("bound" in the table = run gait bound) | exists |
| Hoofed quad | as Quad; add the Id to `HORSE` (knee forward, hock back) | ground, walk, trot, gallop | exists |
| Winged quad | Quad + `WingL` / `WingR` | both, walk, trot, fly | exists |
| Stumpy quad | four one-part post legs (no shin) | ground, walk, walk, float (home air for the two floaters) | exists |
| Hopper | four one-part legs, flat hind feet | ground, hop4, hop4, gallop | exists |
| Biped waddler | `LegL` / `LegR` | ground, waddle, waddle, gallop | exists |
| Biped hopper | `LegL` / `LegR` | ground, hop2, hop2, gallop | exists (Sky Chick's run gait) |
| Biped wader | `LegL` / `LegR`, long | ground, stomp, stomp, gallop | exists; check the stomp gait's 5 degree roll on long legs |
| Biped stomper | `LegL` / `LegR` + `ArmL` / `ArmR` (motion `pound`) | ground, stomp, stomp, gallop | exists |
| Flyer | `LegL` / `LegR` + `WingL` / `WingR` | air, waddle, waddle, fly | exists |
| Buzz flyer | `WingL` / `WingR` (+ a hind pair), legs sculpted on the Body | hover, walk, walk, float | exists; wings beat about 3 times a second at most (`PetGait.Step`), so the bee, firefly and hummingbird want a faster "buzz" option |
| Hover floater | no legs: tentacles, thrusters, props | hover, walk, walk, float | exists |
| Hover swimmer | `Tail` (+ fins) | hover, walk, walk, swim | exists |
| Serpent | `Body` + `Tail` > `Tail2` > `Tail3` in a chain | hover, walk, walk, swim | gait exists; needs the chained tail (check that `PetStyles` swishes each link with a lag) |
| Legless | `Body` only | bounce: ground, bounce, bounce, float. slide: ground, walk, walk, float | exists (on the walk gait a legless pet slides with a small bob: `PetGait` squashes only on hop gaits; check it) |
| Scuttler | six to ten one-part legs | ground, scuttle, scuttle, float | **new gait** `scuttle`: `PetGait.New` reads only `Leg[FH]?[LR]` today |

Counts over the 132: Stumpy quad 22, Quad 18, Flyer 17, Hover swimmer 14, Hover floater 10, Biped waddler 7, Hoofed
quad 7, Scuttler 7, Buzz flyer 6, Winged quad 6, Legless 5, Biped stomper 4, Hopper 3, Serpent 2, Biped hopper 2,
Biped wader 2. 95 pets have leg parts; 37 fly, float, swim or slide without them (7 of those exist today).

**Silhouette test.** `stud_pets.py ... lineup` already renders `silhouettes.png`. A pet passes when its black
silhouette at 64 px cannot be taken for any other pet of its section or of the two neighbouring sections. The
"Signature silhouette feature" column is what must survive that test.

### 2.2 The roster

Flying = the `PetsConfig` field (hovers instead of walking). Colours are RGB. New pets need `Refs = {}` (nothing in
`src` reads `Refs`).

#### Section 1: Breeze Valley (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SkyChick` | Sky Chick | EXISTING | Common | 1 | Stardust | false | 255,226,92 | 255,250,235 | 255,150,40 | Biped waddler (runs with hop2) | XS 3.2 | wide flat beak + down tuft on a square head | Duckling: big square head on a fat egg body, stub wings, two thick orange feet. |
| `CloverLadybug` | Clover Ladybug | NEW | Common | 1 | Luck | true | 232,58,52 | 40,34,44 | 120,230,70 | Buzz flyer | XS 3.3 | half-dome shell split into two raised wing cases + a four-leaf clover on a stalk | Fat red ladybug with black spots, big eyes and ball antennae, hovering on clear wings with a clover growing from its back. |
| `WindBunny` | Wind Bunny | EXISTING | Uncommon | 1 | Speed | false | 200,255,225 | 255,255,255 | 255,160,190 | Hopper | S 3.5 | thick upright ears + cotton tail | Mint ball of a bunny, crouched on big haunches, wind marks on its flanks. |
| `CloudPuppy` | Cloud Puppy | EXISTING | Rare | 1 | Stardust | false | 250,250,255 | 190,225,255 | 90,70,60 | Quad | M 4.3 | cloud collar + curled plume tail | Fat samoyed puppy, pale blue muzzle and paws, floppy ears, sky-blue collar with a gem. |
| `GoldenRobin` | Golden Robin | EXISTING | Epic | 1 | WingPower | true | 255,170,40 | 255,220,90 | 255,90,40 | Flyer | L 4.9 | ember crest + fan tail | Round robin, orange face and breast on a golden body, gold collar with its gem. |
| `BalloonPiglet` | Balloon Piglet | NEW | Legendary | 1 | WingPower | true | 255,170,196 | 255,236,240 | 90,200,255 | Stumpy quad (home air, floats like StarHamster) | L 5.3 | bunch of three balloons above a round pig | Pink piglet with a curly tail and tiny feather wings, lifted by three balloons tied round its belly, trotters dangling. |
| `ZephyrDragonfly` | Zephyr Dragonfly | NEW | Mythic | 1 | Speed | true | 60,215,170 | 215,250,255 | 255,235,120 | Buzz flyer | XL 5.8 | four long wings in an X + a long tail of beads | Chubby emerald dragonfly with huge bubble eyes, glassy wings with glowing veins and a bead tail that ends in a pinwheel of wind. |
| `SunrisePeacock` | Sunrise Peacock | NEW | Secret | 1 | Luck | false | 255,196,70 | 250,248,240 | 60,215,230 | Biped waddler (tail part uses motion fan) | 3XL 6.7 | huge upright tail fan, wider than the bird is tall | White peacock with a gold crest; its fan is a sunrise of gold feathers with glowing cyan eye-spots that opens and closes. |

#### Section 2: Rainbow Cloudlands (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CloudSlime` | Cloud Slime | EXISTING | Common | 2 | Luck | false | 255,170,220 | 150,210,255 | 255,255,255 | Legless (bounce) | XS 3.3 | jelly drop sitting on its own cloud | Fat drop of jelly with a big happy face, a star hairpin, two small clouds beside it. |
| `GumdropFrog` | Gumdrop Frog | NEW | Common | 2 | Speed | false | 130,240,190 | 255,170,210 | 255,240,130 | Hopper | XS 3.3 | eyes on top of the head + a mouth as wide as the body | Mint jelly frog with a pink belly and lemon sugar spots, crouched on big back feet. |
| `PrismFox` | Prism Fox | EXISTING | Uncommon | 2 | Speed | false | 255,128,100 | 90,230,240 | 255,255,255 | Quad (bound) | S 3.6 | crystal-tipped ears + tail as large as the body | Coral fox with white cheeks and chest, dark socks, a tail that ends in a crystal. |
| `SkyUnicorn` | Sky Unicorn | EXISTING | Rare | 2 | Luck | false | 255,255,255 | 255,180,230 | 255,210,60 | Hoofed quad | M 4.4 | fat gold horn + cloud mane | Round white pony, soft pink muzzle, cloud mane and tail in three pastels. |
| `SherbetMacaw` | Sherbet Macaw | NEW | Epic | 2 | WingPower | true | 255,96,84 | 255,214,70 | 70,190,255 | Flyer | L 5.0 | big hooked beak + three tail feathers longer than the body | Scarlet macaw with yellow and blue wing bands, a white face patch and an ice-cream-scoop crest. |
| `RainbowPegasus` | Rainbow Pegasus | EXISTING | Legendary | 2 | WingPower | true | 255,255,255 | 160,220,255 | 255,120,200 | Winged quad (home air, gallops on air) | L 5.2 | rainbow feather wings + crown horn | Chubby white pony, every wing feather one rainbow colour, gold breastplate with the star. |
| `KaleidoChameleon` | Kaleido Chameleon | NEW | Mythic | 2 | Stardust | false | 120,225,110 | 70,200,235 | 255,226,90 | Stumpy quad | XL 5.8 | tail curled in a tight spiral + head casque + turret eyes | Lime chameleon banded in cyan and yellow, prism-crystal spines down its back, one eye always looking the other way. |
| `SpectrumGlider` | Spectrum Glider | NEW | Secret | 2 | Stardust | true | 190,170,255 | 255,120,200 | 110,230,255 | Winged quad (membranes are the WingL / WingR parts) | 3XL 6.7 | square glide membrane stretched between front and back legs | Lilac sugar glider with a dark back stripe and huge eyes; its membranes are stained-glass panes from pink to cyan, a ribbon tail of light, a small star halo. |

#### Section 3: Thunder Spire (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `StaticHedgehog` | Static Hedgehog | NEW | Common | 3 | Stardust | false | 246,226,184 | 72,68,100 | 255,230,40 | Stumpy quad | XS 3.3 | ball of quills standing straight up | Cream hedgehog whose dark quills stand on end with yellow sparking tips, small round ears, pink nose. |
| `CoilSnail` | Coil Snail | NEW | Common | 3 | Luck | false | 255,196,120 | 190,120,70 | 60,230,255 | Legless (slide) | XS 3.3 | shell = a stacked cone of rings with a ball on top (a tesla coil) | Peach snail with eye stalks, carrying a copper tesla-coil shell whose top ball glows cyan. |
| `SparkWolf` | Spark Wolf | EXISTING | Uncommon | 3 | Speed | false | 60,150,255 | 200,230,255 | 255,230,40 | Quad | S 3.7 | spiky electric tuft + bolt marks | Blue wolf cub with a pale mask and chest ruff, bolts on forehead, flanks and tail, tongue out. |
| `ThunderOwl` | Thunder Owl | EXISTING | Rare | 3 | Luck | true | 40,60,130 | 255,200,60 | 60,230,255 | Flyer | M 4.2 | fat ear tufts + huge square eyes | Round navy owl, gold-rimmed pale face, striped bib with the bolt gem. |
| `LightningGriffin` | Lightning Griffin | EXISTING | Epic | 3 | WingPower | true | 70,150,255 | 255,205,60 | 255,255,255 | Winged quad | L 5.0 | eagle head on a lion body + feather wings | Chubby griffin: white eagle head with a blue cap, gold beak and talons, blue lion back. |
| `TempestRhino` | Tempest Rhino | NEW | Legendary | 3 | Speed | false | 104,128,184 | 216,230,250 | 70,230,255 | Stumpy quad | L 5.3 | horn = a tall lightning rod + a storm-cloud hump on the back | Storm-blue rhino calf whose metal rod horn crackles cyan, with a dark cloud saddle that rains on its back. |
| `StormDragon` | Storm Dragon | EXISTING | Mythic | 3 | WingPower | true | 60,220,240 | 200,210,225 | 255,240,80 | Winged quad | XL 5.8 | lightning crown and spines + bat wings | Chubby turquoise dragon with a silver belly and horns, blue bat wings with neon veins. |
| `TeslaEel` | Tesla Eel | NEW | Secret | 3 | Stardust | true | 255,232,70 | 44,52,120 | 90,240,255 | Serpent | 3XL 6.7 | long ribbon body with a fin crest along its whole length, swimming in the air | Fat yellow eel with a navy back, cyan glowing spots down its flank, whisker barbels, three electric rings round its body and a storm-cloud collar. |

#### Section 4: Starlight Orbit (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RadarBat` | Radar Bat | NEW | Common | 4 | WingPower | true | 176,160,255 | 240,244,255 | 60,230,255 | Flyer | XS 3.3 | two huge round dish ears | Lavender bat with white radar-dish ears, short wings, a tiny antenna and a happy fanged smile. |
| `CometTadpole` | Comet Tadpole | NEW | Common | 4 | Speed | true | 140,230,255 | 255,255,255 | 255,226,90 | Hover swimmer | XS 3.3 | round glowing head + one wiggling tail | Ice-blue tadpole with big eyes whose tail ends in a yellow comet spark. |
| `OrbitDrone` | Orbit Drone | EXISTING | Uncommon | 4 | Stardust | true | 245,248,255 | 60,230,255 | 40,50,70 | Hover floater | XS 3.4 | level orbit ring with four nodes + thruster pods | Chubby round robot, white shell, a dark screen with a happy cyan face. |
| `StarHamster` | Star Hamster | EXISTING | Rare | 4 | Stardust | true | 255,160,70 | 255,240,215 | 170,230,255 | Stumpy quad (home air, floats) | M 4.2 | ball body in an open space helmet + jetpack | Almost a ball: golden hamster with full cheeks, gold neck ring that spins. |
| `MechaDog` | Mecha Dog | EXISTING | Epic | 4 | Speed | false | 245,248,255 | 40,90,220 | 60,230,255 | Quad | L 4.9 | antenna ears + visor screen face | Robot dog of hard boxes: white shells on a cobalt frame, bolts. |
| `PlanetOtter` | Planet Otter | NEW | Legendary | 4 | Luck | true | 64,128,178 | 240,232,214 | 60,230,255 | Hover floater | L 5.3 | floating on its back, hugging a ringed planet on its tummy | Steel-blue sea otter with a cream face and chest, drifting belly-up in zero gravity with a small cyan ringed planet in its arms. |
| `AstroCat` | Astro Cat | EXISTING | Mythic | 4 | Luck | true | 70,60,120 | 250,250,255 | 90,240,255 | Quad (home both, floats) | XL 5.7 | thick halo + tail curling up to a big star | Indigo tuxedo cat, wide head, huge ears, cyan ring eyes, gold collar and tiara. |
| `VoyagerAlbatross` | Voyager Albatross | NEW | Secret | 4 | WingPower | true | 255,204,84 | 250,250,255 | 60,200,255 | Flyer | 3XL 6.7 | very long straight wings like solar panels + a dish crest | Albatross wrapped in gold foil like a space probe, white head and wing arms: blue solar-panel wings with glowing cells, a dish antenna on its head, a long sensor-boom tail. |

#### Section 5: Lunar Crater (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DustArmadillo` | Dust Armadillo | NEW | Uncommon | 5 | Speed | false | 232,200,170 | 150,130,150 | 140,230,255 | Stumpy quad | S 3.6 | banded shell arch + long ears + cone tail | Sand-pale armadillo whose shell bands are cratered moon rock, ready to roll into a ball. |
| `SlumberKoala` | Slumber Koala | NEW | Uncommon | 5 | Luck | false | 176,160,214 | 240,240,250 | 255,226,120 | Stumpy quad | S 3.6 | big round fluffy ears + a crescent moon hugged like a pillow | Lilac-grey koala half asleep with a big black nose, holding a glowing gold crescent. |
| `AlienJelly` | Alien Jelly | EXISTING | Rare | 5 | Luck | true | 140,255,80 | 60,230,255 | 255,255,255 | Hover floater | M 4.3 | dome with a frilled brim + six tentacles | Fat lime dome with a cute face, a glowing brow gem and a cyan light band. |
| `LunaMoth` | Luna Moth | NEW | Rare | 5 | WingPower | true | 190,245,170 | 255,250,225 | 255,150,200 | Buzz flyer | M 4.3 | four wings with two long trailing tails + feather antennae | Pale green luna moth with a fluffy cream body, pink wing edges and moon-shaped eye-spots that glow. |
| `MoonRabbit` | Moon Rabbit | EXISTING | Epic | 5 | Stardust | false | 235,240,255 | 160,200,255 | 255,220,90 | Hopper | L 4.8 | gold crescent over the ears | Pale rabbit sitting up, blue ear tips, paws and scarf, a moon on its brow. |
| `CraterGolem` | Crater Golem | EXISTING | Legendary | 5 | Stardust | false | 150,150,165 | 60,160,255 | 140,230,255 | Biped stomper | L 5.4 | massive arms down to the knuckles + ice crown | Huge gorilla-like rock baby with glowing cracks, a crystal core on its chest, craters on its back. |
| `LunarWolf` | Lunar Wolf | EXISTING | Mythic | 5 | Speed | false | 200,205,235 | 70,60,150 | 255,230,120 | Quad (bound) | XL 5.9 | gold crescent horns + two plumes | Pale moon wolf with a deep mane and violet armour trimmed in gold. |
| `SeleneSwan` | Selene Swan | NEW | Secret | 5 | WingPower | true | 248,250,255 | 150,190,255 | 255,226,130 | Flyer | 3XL 6.8 | S-curved neck + raised wings that meet in a crescent | White swan whose lifted wings form a crescent of moonlit blue feathers, a gold crown mark on its brow, riding a ring of tide water. |

#### Section 6: Zodiac Nebula (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `TwinkleSeahorse` | Twinkle Seahorse | NEW | Uncommon | 6 | Luck | true | 255,124,150 | 150,90,220 | 255,214,90 | Hover floater | S 3.6 | upright S body + curled tail + crown fins | Coral seahorse with violet fins and a trumpet snout, star freckles down its belly. |
| `DipperPelican` | Dipper Pelican | NEW | Uncommon | 6 | Stardust | true | 250,240,246 | 255,176,70 | 150,90,230 | Flyer | S 3.6 | pouch beak as big as its body (a ladle) | White pelican with a gold-orange pouch full of glowing stars and violet wing tips. |
| `NovaCaterpillar` | Nova Caterpillar | NEW | Rare | 6 | WingPower | false | 255,150,80 | 255,90,190 | 255,250,230 | Legless (slide) | M 4.3 | a row of six round segments arched like an inchworm + two ball antennae | Chubby orange caterpillar whose magenta spots swirl like a nebula, a white star on each segment, glowing antennae and a leaf it is always nibbling. |
| `MeteorManta` | Meteor Manta | NEW | Rare | 6 | Speed | true | 110,240,200 | 255,250,240 | 255,120,90 | Hover swimmer | M 4.3 | flat diamond body + two head horns + whip tail | Mint manta ray with a white belly and star spots, a red-orange meteor trail for a tail. |
| `GalaxyShark` | Galaxy Shark | EXISTING | Epic | 6 | Speed | true | 110,60,200 | 255,90,200 | 255,255,255 | Hover swimmer | L 5.0 | blunt head with a wide toothy grin + thick fins | Short fat shark with big eyes, glowing fin tips, three gill slits, stars on its back. |
| `CosmicLion` | Cosmic Lion | EXISTING | Legendary | 6 | Stardust | false | 255,195,60 | 120,60,200 | 255,120,230 | Quad (bound) | L 5.4 | huge star-point mane + small crown | Round gold lion in a purple star mane with glowing tips, flank stars, a star on the tail tuft. |
| `StarlightPhoenix` | Starlight Phoenix | EXISTING | Mythic | 6 | WingPower | true | 255,70,190 | 255,200,60 | 255,255,255 | Flyer | 2XL 6.0 | three long tail plumes + halo behind the head | Fat phoenix chick with a king's wings: magenta body, gold breast with a white star. |
| `NebulaDragon` | Nebula Dragon | EXISTING | Secret | 6 | Luck | true | 100,50,180 | 255,200,70 | 255,110,240 | Winged quad | 3XL 6.8 | floating crown under a halo + star-filled bat wings + mace tail | Chubby royal dragon, purple with a gold belly and horns, the cosmic heart on its chest. |

#### Section 7: Mars Magma Core (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CinderSalamander` | Cinder Salamander | NEW | Uncommon | 7 | Speed | false | 255,186,40 | 44,34,40 | 255,96,30 | Stumpy quad | S 3.6 | long low body + a flame on the tail tip | Amber salamander with black blotches, a wide head and big eyes, a little flame burning on its tail. |
| `AshVulture` | Ash Vulture | NEW | Uncommon | 7 | WingPower | true | 206,196,190 | 70,56,60 | 255,90,50 | Flyer | S 3.6 | hunched shoulders + bald head in a fluffy ruff | Ash-grey vulture chick with charcoal wings, an ember-red bald head and glowing wing tips. |
| `BlazePanda` | Blaze Panda | NEW | Rare | 7 | Luck | false | 236,110,50 | 255,240,220 | 255,214,80 | Quad | M 4.3 | ringed bushy tail as long as the body | Rust-red panda with a cream face mask and dark legs; the rings of its tail glow like embers. |
| `DuneCamel` | Dune Camel | NEW | Rare | 7 | Stardust | false | 236,180,112 | 150,84,60 | 255,130,40 | Hoofed quad | M 4.3 | two humps + long curved neck | Sand camel calf with long lashes; its red-rock humps smoke and glow at the top. |
| `MagmaHound` | Magma Hound | EXISTING | Epic | 7 | Speed | false | 60,40,45 | 255,120,40 | 255,220,80 | Quad (bound) | L 5.1 | flame mane round the neck + ember tail tip | Basalt hound pup: dark rock blocks with glowing lava cracks, hot ears and paws. |
| `LavaTortoise` | Lava Tortoise | EXISTING | Legendary | 7 | Stardust | false | 90,60,50 | 255,100,30 | 255,200,60 | Stumpy quad | XL 5.5 | volcano-cone shell with a glowing crater | Chunky tortoise with clay skin; lava streams down its stepped shell. |
| `PlasmaRex` | Plasma Rex | EXISTING | Mythic | 7 | WingPower | false | 200,50,40 | 255,170,60 | 255,240,120 | Biped stomper | 2XL 6.1 | huge head + row of oversized back plates | Fat baby T-rex: red scales, orange belly, toothy grin, tiny arms, glowing plasma plates. |
| `EmberWyrm` | Ember Wyrm | EXISTING | Secret | 7 | Luck | true | 40,20,30 | 255,90,30 | 255,230,90 | Winged quad | 3XL 6.9 | flame wings + swept-back horns | Chubby black fire dragon with a glowing lava belly, ember eyes and a flame crest. |

#### Section 8: Saturnian Ice Rings (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RingletSeal` | Ringlet Seal | NEW | Uncommon | 8 | Luck | false | 255,240,196 | 236,214,160 | 255,210,90 | Stumpy quad (flippers are the four legs) | S 3.6 | a ring balanced on the tip of its nose | Butter-cream harp-seal pup with big black eyes and soft spots, balancing a tiny gold Saturn ring. |
| `HollyCardinal` | Holly Cardinal | NEW | Uncommon | 8 | WingPower | true | 228,44,52 | 44,36,48 | 240,250,255 | Flyer | S 3.6 | tall pointed head crest + black face mask | Red cardinal with an orange beak, snow on its crest and icicle tips on its tail. |
| `GlacierOx` | Glacier Ox | NEW | Rare | 8 | Stardust | false | 184,118,72 | 250,236,214 | 150,230,255 | Quad | M 4.3 | dome of shaggy hair down to the ground + down-curved horns | Caramel musk ox calf with a cream saddle and horns, icicles hanging in its long coat, a snow cap on its head. |
| `IcefallKoi` | Icefall Koi | NEW | Rare | 8 | Speed | true | 255,112,50 | 252,252,255 | 255,214,90 | Hover swimmer | M 4.3 | fan fins + long veil tail | Orange and white koi with gold scales and an ice-crystal back fin, swimming up through the air. |
| `SnowPenguin` | Snow Penguin | EXISTING | Epic | 8 | Stardust | false | 40,60,110 | 245,250,255 | 255,200,60 | Biped waddler | L 5.2 | striped scarf with a long swinging end | Round navy penguin chick on gold feet, white face and bib, a snowflake pin. |
| `FrostYeti` | Frost Yeti | EXISTING | Legendary | 8 | WingPower | false | 235,245,255 | 120,200,255 | 70,90,160 | Biped stomper | XL 5.6 | huge furry arms to the ground + shoulder crystals | Fluffy white yeti cub with an ice-blue face, small dark-blue horns. |
| `CrystalWhale` | Crystal Whale | EXISTING | Mythic | 8 | Luck | true | 120,210,255 | 230,250,255 | 255,215,90 | Hover swimmer | 2XL 6.2 | crystal back fins + level gold ring round the middle | Floating baby whale cut from cyan crystal, pale grooved belly, gold flukes. |
| `AuroraStag` | Aurora Stag | EXISTING | Secret | 8 | Speed | false | 200,230,255 | 90,255,220 | 200,120,255 | Hoofed quad (bound) | 3XL 7.0 | huge branching crystal antlers | White fawn-faced stag; antlers glow from aurora cyan to violet, aurora spots on its flanks. |

#### Section 9: Cyber Mothership (8 pets, 4 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `HoverBot` | Hover Bot | EXISTING | Epic | 9 | Luck | true | 230,235,245 | 60,255,140 | 150,80,255 | Hover floater | L 5.3 | ball body + headphone ears + hover ring under it | Round white robot ball with a dark visor, two glowing green eyes, an antenna. |
| `NeonAxolotl` | Neon Axolotl | NEW | Epic | 9 | Stardust | false | 255,150,200 | 120,255,170 | 255,255,255 | Stumpy quad | L 5.3 | six feathery gill stalks round the head | Pink axolotl with a wide smile, neon-green glowing gills like antennae and a see-through tail fin. |
| `CyberAlien` | Cyber Alien | EXISTING | Legendary | 9 | Stardust | false | 120,240,140 | 60,40,120 | 60,255,200 | Biped waddler | XL 5.7 | huge head + two ball antennae | Little green alien in a violet space suit, big shiny black eyes, a glowing star badge. |
| `LaserPanther` | Laser Panther | EXISTING | Mythic | 9 | Speed | false | 30,30,50 | 170,80,255 | 60,255,150 | Quad (bound) | 2XL 6.3 | huge curling ringed tail | Dark panther cub with violet laser chevrons, a green line down its spine, green ring eyes. |
| `CircuitCobra` | Circuit Cobra | NEW | Sacred | 9 | Luck | false | 44,34,92 | 90,255,150 | 176,96,255 | Legless (slide) | 2XL 6.4 | spread hood over a coiled body | Dark indigo cobra coiled on itself; its hood is a violet hologram screen, green circuit lines run down its scales, a holo ring floats over its head. |
| `PhotonMantis` | Photon Mantis | NEW | Divine | 9 | Speed | false | 150,255,96 | 226,232,244 | 90,230,255 | Stumpy quad (four one-part walking legs; ArmL / ArmR are the blades) | 2XL 6.5 | two raised blade arms + triangle head on a long neck | Lime and chrome mantis with cyan laser blades for arms, big compound eyes, light wings on its back and a holo ring. |
| `BeamCow` | Beam Cow | NEW | Celestial | 9 | WingPower | false | 250,250,252 | 40,38,60 | 90,255,150 | Hoofed quad | 3XL 6.6 | a cow under a small saucer, joined by a cone of light | White and black cow with a gold bell and an antenna headband; a mini saucer orbits over its back holding it in a green beam, star dots joined by lines on its patches. |
| `SaucerSquid` | Saucer Squid | EXISTING | Secret | 9 | WingPower | true | 90,70,180 | 60,255,160 | 255,255,255 | Hover floater | 3XL 7.1 | flying-saucer cap + six tentacles | Violet squid wearing a spinning saucer with green rim lights and a glass dome. |

#### Section 10: Event Horizon (8 pets, 8 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `LureAngler` | Lure Angler | NEW | Epic | 10 | Luck | true | 236,120,56 | 60,34,60 | 255,226,110 | Hover swimmer | L 5.3 | lure rod arching over a huge underbite | Round burnt-orange anglerfish with a big toothy underbite; its lure is a tiny gold star. |
| `GravitonHippo` | Graviton Hippo | NEW | Epic | 10 | Stardust | false | 176,186,214 | 255,196,214 | 255,184,64 | Stumpy quad | L 5.3 | barrel body with two small moons orbiting it | Moon-grey hippo calf with a pink mouth and tiny ears; so heavy that a gold ring and two moons circle its belly. |
| `VortexOctopus` | Vortex Octopus | NEW | Legendary | 10 | Stardust | true | 124,76,232 | 255,120,210 | 255,236,150 | Hover floater | XL 5.7 | eight arms curled into one flat spiral disc | Violet octopus with a big round head; its arms spiral out like a galaxy, pink suckers below, star dots on top. |
| `SingularitySerpent` | Singularity Serpent | NEW | Mythic | 10 | Speed | true | 255,222,120 | 26,20,40 | 150,90,255 | Serpent | 2XL 6.3 | a snake wound round a black ball with a ring | Pale gold serpent coiled twice round a small black hole with a glowing ring, ultraviolet eyes. |
| `UmbraRaven` | Umbra Raven | NEW | Sacred | 10 | WingPower | true | 34,28,58 | 110,70,220 | 255,190,70 | Flyer | 2XL 6.4 | thick beak + wing tips breaking into loose cubes + halo | Blue-black raven with an ultraviolet sheen, gold ring eyes and a gold halo; its wing tips crumble into drifting cubes. |
| `QuasarPangolin` | Quasar Pangolin | NEW | Divine | 10 | Luck | false | 64,84,206 | 150,200,255 | 255,236,150 | Stumpy quad | 2XL 6.5 | overlapping scale plates + thick tail (curls into a ball) | Cobalt pangolin whose scales have glowing white-gold edges, small light wings and a halo; a beam shines from its tail tip. |
| `SpiralNautilus` | Spiral Nautilus | NEW | Celestial | 10 | WingPower | true | 255,168,110 | 250,240,226 | 255,226,120 | Hover swimmer | 3XL 6.6 | big spiral shell + a face of short tentacles | Orange-striped nautilus with a pearl shell lip and face; a spiral galaxy turns on its shell and one star orbits it. |
| `VoidKitsune` | Void Kitsune | NEW | Secret | 10 | Speed | false | 246,242,255 | 150,90,255 | 255,200,80 | Quad (bound; the tail fan is 3 parts (Tail, TailL, TailR), three tails each) | 3XL 7.2 | nine tails in a fan | White nine-tailed fox with ultraviolet flame tips and a star in each tail tip; a small black orb with a gold ring floats between the tails. |

#### Section 11: Mount Olympus (8 pets, 8 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AmbrosiaBee` | Ambrosia Bee | NEW | Epic | 11 | Stardust | true | 255,206,60 | 60,44,40 | 255,250,235 | Buzz flyer | L 5.3 | striped ball body + an amphora carried below | Fat honey bee with a fuzzy collar and small wings, carrying a tiny gold amphora that drips glowing nectar. |
| `HeraldRooster` | Herald Rooster | NEW | Epic | 11 | Speed | false | 226,88,58 | 255,214,90 | 250,250,245 | Biped waddler | L 5.3 | tall comb + sickle tail plume + winged sandals | Terracotta-red rooster with a gold comb and sweeping gold tail plume, and little white-winged sandals on its feet. |
| `HalcyonKingfisher` | Halcyon Kingfisher | NEW | Legendary | 11 | Luck | true | 40,196,230 | 255,150,70 | 250,250,255 | Flyer | XL 5.7 | dagger beak half as long as the body + spiky crest | Turquoise kingfisher with an orange breast, a white collar and wave marks on its wings. |
| `HerculesBeetle` | Hercules Beetle | NEW | Mythic | 11 | WingPower | false | 206,196,84 | 44,40,50 | 255,240,200 | Scuttler (6 legs) | 2XL 6.3 | giant pincer horn (one above, one below) | Olive-gold Hercules beetle with black horns and a laurel crown, carrying a broken marble column on its back. |
| `HopliteBoar` | Hoplite Boar | NEW | Sacred | 11 | Stardust | false | 52,40,46 | 214,112,62 | 70,160,255 | Quad | 2XL 6.4 | helmet crest (a mohawk) + two tusks | Black boar banded in terracotta like a Greek vase, ivory tusks, a bronze helmet with an azure crest and a gold halo. |
| `ZeusEagle` | Zeus Eagle | NEW | Divine | 11 | WingPower | true | 70,120,225 | 250,250,255 | 255,236,110 | Flyer | 2XL 6.5 | broad spread wings + a bolt held in the talons | Storm-blue eagle with a white head and tail, wings edged in light, a gold beak, a lightning bolt in its talons, a halo and a collar of rays. |
| `OracleDolphin` | Oracle Dolphin | NEW | Celestial | 11 | Luck | true | 255,214,224 | 255,250,245 | 255,206,70 | Hover swimmer | 3XL 6.6 | leaping arc body + beak + laurel crown | Pearl-rose dolphin with a gold laurel crown, star dots joined by lines on its back and one star orbiting it. |
| `MarbleCerberus` | Marble Cerberus | NEW | Secret | 11 | Speed | false | 246,242,234 | 80,170,255 | 255,206,70 | Quad (bound; heads are Head, HeadL, HeadR) | 3XL 7.2 | three heads side by side | White marble three-headed puppy with azure lightning manes, gold collars with one gem each and a bolt-shaped tail. |

#### Section 12: Astral Pantheon (8 pets, 8 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PiscesTwins` | Pisces Twins | NEW | Epic | 12 | Luck | true | 120,230,220 | 255,170,190 | 255,240,170 | Hover swimmer (second fish is a part with motion orbit) | L 5.3 | two fish circling nose to tail | An aqua fish and a pink fish, slim with forked tails, tied by a ribbon of light and always circling each other. |
| `StarclawCrab` | Starclaw Crab | NEW | Epic | 12 | Stardust | false | 255,108,86 | 255,226,200 | 120,240,255 | Scuttler (8 legs + 2 claw arms) | L 5.3 | wide flat shell + two big raised claws + eye stalks | Coral-red crab (the Crab sign) with star dots joined by lines on its shell and glowing claw tips. |
| `ScorpioScorpion` | Scorpio Scorpion | NEW | Legendary | 12 | Speed | false | 96,76,214 | 40,36,90 | 255,70,64 | Scuttler (8 legs + 2 claw arms) | XL 5.7 | tail arched over the back + two claws | Indigo scorpion with cute round eyes and a bead tail that ends in one glowing red star. |
| `TaurusBull` | Taurus Bull | NEW | Mythic | 12 | WingPower | false | 246,246,252 | 44,64,156 | 255,206,80 | Hoofed quad | 2XL 6.3 | wide gold horns + shoulder hump | White bull calf with gold horns and nose ring, a midnight-blue star blanket and a crown of seven stars over its shoulder hump. |
| `PolarisBear` | Polaris Bear | NEW | Sacred | 12 | Luck | false | 32,46,112 | 120,170,255 | 255,240,170 | Biped stomper | 2XL 6.4 | upright bear cub with a long tail ending in a star | Midnight-navy bear cub walking upright like a teddy bear, sky-blue muzzle and paws; seven stars shine along its back and long tail, the tip star brightest, a gold halo. |
| `CapricornSeagoat` | Capricorn Seagoat | NEW | Divine | 12 | Speed | true | 40,196,176 | 240,250,248 | 170,120,255 | Hover swimmer (front legs paddle (decor parts, not Leg*)) | 2XL 6.5 | goat front half + coiled fish tail | Goat with a white fleece front, violet horns and a beard, whose teal body ends in a coiled fish tail; fins of light and a halo. |
| `AriesRam` | Aries Ram | NEW | Celestial | 12 | WingPower | false | 255,206,70 | 255,240,212 | 255,110,120 | Quad | 3XL 6.6 | fleece ball body + curled horns | Ram with a golden fleece, cream face and rose spiral horns; star dots joined by lines across the fleece and one star orbiting. |
| `ZenithGiraffe` | Zenith Giraffe | NEW | Secret | 12 | Stardust | false | 255,168,104 | 250,250,255 | 120,230,255 | Hoofed quad | 3XL 7.2 | neck twice as tall as the body | Peach-orange giraffe whose spots are glowing white stars joined into constellations up its neck, star-tipped horns, a ring of stars round its head. |

#### Section 13: Chrono Sanctum (9 pets, 9 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ClockworkCuckoo` | Clockwork Cuckoo | NEW | Legendary | 13 | Luck | false | 60,190,200 | 250,244,230 | 255,236,170 | Biped hopper | XL 5.8 | little clock house on its back + pendulum tail | Teal cuckoo with a cream breast wearing a wooden cuckoo-clock house; its tail is a swinging brass pendulum. |
| `BygoneDodo` | Bygone Dodo | NEW | Mythic | 13 | Stardust | false | 150,172,206 | 250,240,220 | 255,206,90 | Biped waddler | 2XL 6.3 | big hooked beak + round body + curly tail tuft | Slate-blue dodo with tiny wings, a small gear crown, a brass pocket watch on a chain and a tail tuft of glowing sand. |
| `PendulumAnkylo` | Pendulum Ankylo | NEW | Sacred | 13 | WingPower | false | 22,108,118 | 200,140,70 | 64,224,200 | Stumpy quad | 2XL 6.4 | armoured dome back + club tail | Deep-teal ankylosaur with brass studs on its armour; its tail club is a brass pendulum bob that swings tick-tock, gold halo. |
| `DialTriceratops` | Dial Triceratops | NEW | Divine | 13 | Stardust | false | 110,228,170 | 250,246,230 | 60,150,255 | Quad | 2XL 6.5 | round neck frill + three horns | Mint triceratops whose frill is a clock face with twelve blue gems and two hands, a halo and rays round the frill. |
| `SabreCub` | Sabre Cub | NEW | Celestial | 13 | Speed | false | 255,214,140 | 255,250,240 | 64,224,200 | Quad (bound) | 3XL 6.6 | two long fangs + bobtail | Cream-gold sabre-tooth cub with ivory fangs, turquoise hourglass marks joined by star lines and one star orbiting. |
| `MillenniumCrane` | Millennium Crane | NEW | Eternal | 13 | Luck | false | 250,250,252 | 36,36,52 | 255,214,110 | Biped wader | 3XL 6.7 | long legs + long neck + tail bustle | White crane with black wing tips and a gold crown, standing on one leg inside a ribbon of sand that loops round it without end. |
| `ParadoxPtero` | Paradox Ptero | NEW | Cosmic | 13 | WingPower | true | 255,160,70 | 250,240,214 | 160,255,110 | Flyer | 3XL 6.8 | long head crest + skin wings | Amber pterosaur with an ivory belly and a tall crest; its wing skins are windows to a starry sky and two small planets orbit it. |
| `EpochMammoth` | Epoch Mammoth | NEW | Supreme | 13 | Stardust | false | 44,36,52 | 255,206,90 | 64,224,200 | Stumpy quad | 3XL 7.0 | curled tusks + trunk + a clock tower on its back | Obsidian-black woolly mammoth with gold tusks curved like clock hands, a small clock tower on its back, a crown and two halos. |
| `RelicPlesio` | Relic Plesio | NEW | Secret | 13 | Speed | true | 90,230,210 | 255,226,130 | 255,255,240 | Hover swimmer | 3XL 7.4 | long neck + four flippers + back humps | Turquoise plesiosaur with a golden-sand belly and flippers, carrying an hourglass whose sand falls upward. |

#### Section 14: World Tree (9 pets, 9 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SapdropGecko` | Sapdrop Gecko | NEW | Legendary | 14 | Speed | false | 40,150,235 | 255,236,200 | 255,196,70 | Stumpy quad | XL 5.8 | round toe pads + huge eyes + a fat tail ending in a big drop | Electric-blue gecko with a cream belly, splayed legs and round toe pads; its fat tail ends in a glowing drop of amber sap with a tiny leaf inside. |
| `DewdropCapybara` | Dewdrop Capybara | NEW | Mythic | 14 | Luck | false | 206,164,110 | 250,236,200 | 120,230,255 | Stumpy quad | 2XL 6.3 | barrel body + square muzzle + a ball balanced on its head | Calm tan capybara with a leaf crown holding a glowing dewdrop, moss and small glowing mushrooms on its back and two tiny birds riding it. |
| `FruitbeakToucan` | Fruitbeak Toucan | NEW | Sacred | 14 | WingPower | true | 30,34,60 | 255,170,40 | 120,220,90 | Flyer | 2XL 6.4 | beak as large as the body | Blue-black toucan with a white bib and a huge orange beak striped green, gold halo. |
| `BlossomSloth` | Blossom Sloth | NEW | Divine | 14 | Luck | true | 130,200,124 | 240,232,206 | 255,150,200 | Hover floater | 2XL 6.5 | hanging upside down under a floating branch | Moss-green sloth with a cream face and long claws, hanging under a flowering branch, a halo and a collar of petals. |
| `SunfurMonkey` | Sunfur Monkey | NEW | Celestial | 14 | Speed | false | 255,190,70 | 120,180,255 | 255,250,200 | Biped waddler | 3XL 6.6 | long curled tail + round ears | Gold-furred monkey with a blue face holding a star-fruit; star dots joined by lines along its tail and one star orbiting. |
| `LanternFirefly` | Lantern Firefly | NEW | Eternal | 14 | Luck | true | 190,255,90 | 50,60,70 | 255,240,150 | Buzz flyer | 3XL 6.7 | glowing bulb for a tail, bigger than its head | Firefly with dark wing cases and a big lime lantern tail, circled by a ring of light that never stops turning. |
| `LeafsailAnt` | Leafsail Ant | NEW | Cosmic | 14 | Stardust | false | 236,72,60 | 160,255,90 | 255,230,120 | Scuttler (6 legs) | 3XL 6.8 | a leaf held up like a sail, bigger than the ant | Red leafcutter ant carrying a huge lime leaf; the leaf is a window to a starry sky and a seed-planet orbits it. |
| `CrownQuetzal` | Crown Quetzal | NEW | Supreme | 14 | WingPower | true | 246,250,244 | 40,200,130 | 255,206,90 | Flyer | 3XL 7.0 | two tail streamers three times the body's length | Pearl quetzal with an emerald crest and tail streamers, a gold crown and two halos, rainbow lines on its feather edges. |
| `RunetailSquirrel` | Runetail Squirrel | NEW | Secret | 14 | Stardust | false | 255,160,60 | 255,244,220 | 140,255,170 | Quad (bound) | 3XL 7.4 | tail bigger than the body, curled over the back | Orange-gold squirrel with leaf-twig horns; its tail burns like a green comet full of glowing runes, and it holds an acorn that is a tiny world. |

#### Section 15: Starsea Lagoon (9 pets, 9 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `BubblePuffer` | Bubble Puffer | NEW | Legendary | 15 | WingPower | true | 124,232,222 | 250,250,245 | 170,120,255 | Hover floater | XL 5.8 | spiky ball | Aqua pufferfish blown up round, violet spike tips, tiny fins, riding in a bubble. |
| `TidepoolPlatypus` | Tidepool Platypus | NEW | Mythic | 15 | Stardust | false | 60,150,196 | 255,176,70 | 255,240,170 | Stumpy quad | 2XL 6.3 | duck bill + flat paddle tail | Teal-blue platypus with an orange bill and webbed feet, a small coral crown, glowing tide lines on its flanks and a pearl held on its tail. |
| `DeepjawCroc` | Deepjaw Croc | NEW | Sacred | 15 | Speed | false | 20,110,82 | 200,230,150 | 90,240,255 | Stumpy quad | 2XL 6.4 | long toothy snout + ridged tail | Dark emerald crocodile with a pale belly, rows of cyan glowing dots down its back, gold halo. |
| `LanceSwordfish` | Lance Swordfish | NEW | Divine | 15 | Speed | true | 70,130,255 | 236,244,255 | 255,240,150 | Hover swimmer | 2XL 6.5 | sword bill as long as the body + tall sail fin | Cobalt swordfish with a silver belly and a glowing sail fin, fins of light and a halo. |
| `CoralFlamingo` | Coral Flamingo | NEW | Celestial | 15 | WingPower | false | 255,130,160 | 255,236,230 | 255,214,110 | Biped wader | 3XL 6.6 | S neck + one-leg stance | Pink flamingo whose tail and crest are branching coral; star dots joined by lines on its wings and one star orbiting. |
| `WishingStarfish` | Wishing Starfish | NEW | Eternal | 15 | Luck | false | 255,236,170 | 255,255,245 | 90,240,255 | Legless (slide) | 3XL 6.7 | five-armed star | Pale gold starfish with a happy face in the middle and cyan dots, turning cartwheels inside a ring of water that never stops. |
| `HarlequinShrimp` | Harlequin Shrimp | NEW | Cosmic | 15 | Speed | false | 150,240,96 | 255,140,50 | 255,255,255 | Scuttler (6 legs + 2 club arms) | 3XL 6.8 | two club arms + stalk eyes + fan tail | Lime mantis shrimp with orange legs and clubs; a patch of starry sky on its back and two pearl-planets orbiting. |
| `SunrayLionfish` | Sunray Lionfish | NEW | Supreme | 15 | Stardust | true | 250,246,238 | 255,206,90 | 255,120,110 | Hover swimmer | 3XL 7.0 | fan of long spines all round the body | Pearl lionfish with gold stripes and coral-tipped spines, a crown and two halos, rainbow lines on its fin rays. |
| `SirenManatee` | Siren Manatee | NEW | Secret | 15 | Luck | true | 190,240,255 | 255,170,200 | 255,236,150 | Hover floater | 3XL 7.4 | round paddle tail + shell crown | Pale aqua manatee dressed as a mermaid: shell crown, pearl necklace and a long pink veil tail. |

#### Section 16: First Light (9 pets, 9 new)

| Id | Name | Status | Rarity | Sec | Role | Flying | Primary | Secondary | Accent | Body plan | Size | Signature silhouette feature | Look |
| :--- | :--- | :--- | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `DaybreakSunfish` | Daybreak Sunfish | NEW | Legendary | 16 | Stardust | true | 190,214,244 | 250,250,255 | 120,160,255 | Hover swimmer | XL 5.8 | tall disc body with one fin up and one fin down | Silver-blue ocean sunfish, round as a coin, with periwinkle fin tips, a sleepy smile and a rim of morning light round its edge. |
| `EarthdiverBeaver` | Earthdiver Beaver | NEW | Mythic | 16 | Stardust | false | 186,128,82 | 250,224,180 | 130,230,110 | Stumpy quad | 2XL 6.3 | flat paddle tail + two big front teeth | Brown beaver with a cream belly and a crown of sprouts, carrying a clump of the first earth with a glowing seedling on its tail. |
| `LoomSpider` | Loom Spider | NEW | Sacred | 16 | Luck | false | 40,34,92 | 120,100,220 | 255,206,90 | Scuttler (8 legs) | 2XL 6.4 | eight legs + round abdomen + a web held between the front legs | Dark indigo spider with violet bands and big cute eyes, weaving a web of gold thread, gold halo. |
| `NectarHummingbird` | Nectar Hummingbird | NEW | Divine | 16 | Speed | true | 30,200,150 | 236,250,246 | 190,80,255 | Buzz flyer | 2XL 6.5 | needle beak + blurred wings | Emerald hummingbird with a violet throat and white belly, hovering on wings of light with a halo. |
| `DawnFalcon` | Dawn Falcon | NEW | Celestial | 16 | WingPower | true | 255,150,110 | 250,246,236 | 255,226,120 | Flyer | 3XL 6.6 | pointed swept wings + a sun disc over the head | Dawn-coral falcon with a white breast and dark eye stripes, a sun disc over its head, star lines on its wings and one star orbiting. |
| `StarhopKangaroo` | Starhop Kangaroo | NEW | Eternal | 16 | Speed | false | 160,240,225 | 255,246,226 | 255,214,110 | Biped hopper | 3XL 6.7 | thick tail + pouch with a joey looking out | Mint kangaroo with a cream belly and gold ear and tail tips, star dots on its flanks, a joey holding a star; a ring of light loops round its tail without end. |
| `SunbaskIguana` | Sunbask Iguana | NEW | Cosmic | 16 | WingPower | false | 170,250,90 | 255,170,50 | 255,246,190 | Stumpy quad | 3XL 6.8 | spine crest down the back + throat flap | Lime iguana with orange spines; its throat flap is a little sun, a starry patch on its back and two planets orbiting. |
| `RadiantLlama` | Radiant Llama | NEW | Supreme | 16 | Luck | false | 252,250,246 | 255,206,90 | 255,120,200 | Hoofed quad | 3XL 7.0 | long neck + thick wool + ear tassels | Pearl llama with cloud wool, rainbow ear tassels, a gold bell, a crown and two halos. |
| `SunScarab` | Sun Scarab | NEW | Secret | 16 | WingPower | false | 255,196,50 | 40,30,60 | 255,250,200 | Scuttler (6 legs; the ball is a part with motion spin) | 3XL 7.4 | a beetle pushing a ball twice its own size | Gold scarab with dark legs rolling the first sun: a glowing ball with rays that turns as it walks. |

---

## 3. Build waves

| Wave | Sections | New pets | New gait | Section art |
| :-: | :--- | :-: | :--- | :--- |
| 1 | 1-9 (fill each to 8) | 36 (4 a section) | none | none: the sections exist |
| 2 | 10-12 | 24 (8 a section) | `scuttle` | 3 sections |
| 3 | 13-16 | 36 (9 a section) | none (reuses `scuttle`) | 4 sections |

**Per pet, in every wave** (the same list for each of the 96):

1. `tools/art/stud_pets.py` `SPEC` row: rarity, size, section and the three colours from the table.
2. An `@species` builder on `tools/art/chunk.py` in `tools/art/pets11/s<section>.py` (files exist for sections 1, 7,
   8 and 9; the others are new files).
3. `PetsConfig.List` row, and `PetsConfig.Footprint` from the built JSON.
4. `PetGait.SPECIES` row from the body plan table. A missing row falls back to `ANY` (ground, walk, trot), so a hover
   pet would walk. Hoofed quads also go in `HORSE`.
5. `PetStyles` `S.<Id>` and `Fallback.BUILD.<Id>` (36 entries each today, one per species).
6. Install and upload, then render `lineup`: the silhouette test, and the pet on its rarity card.

**Per new section** (waves 2 and 3): 4 corridor props, 1 wall, 1 gate, 1 mega, 1 pickup mesh, 6 sky faces and 1 wing
tier, then the table rows listed in 1.2. With fallbacks in place a section can be flown before its meshes exist.

### Wave 1: sections 1-9, 36 pets (playable now)

- **Body plans:** Stumpy quad 10, Flyer 7, Buzz flyer 3, Legless 3, Hover swimmer 3, Hover floater 2, Quad 2, Hoofed
  quad 2, Biped waddler 1, Hopper 1, Winged quad 1, Serpent 1. Every one runs on a gait that exists.
- **Builder features needed:**
  - insect wings: two pairs on `flap` (ladybug, dragonfly, luna moth);
  - a balloon bunch on `sway` (piglet); a tail fan on the existing `fan` motion (peacock);
  - glide membranes built as the `WingL` / `WingR` parts (glider);
  - a chained tail `Tail` > `Tail2` > `Tail3` (Tesla Eel) and a static coil with a hood (cobra);
  - legless sliders on the walk gait (snail, cobra, caterpillar);
  - flippers as the four legs (seal); long necks as part of the Head (swan, camel);
  - blade arms on `snap` or `pound` (mantis); a small saucer on `orbit` (cow);
  - the rarity-mark helpers, first needed by section 9: `halo`, `light_wings`, `constellation` (a stamp of star dots
    and lines into a glow piece) and `orbit_star`. Write them once in a shared file (like `round.py`): the 21
    Sacred, Divine and Celestial pets of waves 2 and 3 reuse them.
- **Suggested order:** sections 1-4 (16 pets: what a new player meets first), then 5-8 (16), then section 9 (4: the
  first Sacred, Divine and Celestial pets in the game, so the first live test of those cards and reveals).
- **What changes in play when it lands:**
  - every section 1-9 owns each rarity of its window. Today `LuckMath.ZoneSpecies` borrows a missing rarity from the
    deepest earlier section that has it (section 5 rolls section 4's Uncommon), and a rarity nobody has yet is
    simply absent (section 1 has no Legendary, Mythic or Secret; section 9 no Sacred, Divine or Celestial);
  - sections 1-5 get their first Secret, and sections 1-4 their first Legendary or Mythic where missing. See risks
    5 and 6 before shipping it.

### Wave 2: sections 10-12, 24 pets

- **Body plans:** Hover swimmer 5, Quad 4, Flyer 3, Scuttler 3, Stumpy quad 2, Hoofed quad 2, Hover floater 1,
  Serpent 1, Buzz flyer 1, Biped waddler 1, Biped stomper 1.
- **New gait `scuttle`** (Hercules Beetle, Starclaw Crab, Scorpio Scorpion now; four more pets in wave 3):
  - `PetGait.New` matches legs with `^Leg([FH]?[LR])$`. Add middle pairs (for example `LegM1L`, `LegM2L`) and a leg
    class for six to ten one-part legs;
  - one `GAITS.scuttle` row: short quick steps, two alternating leg sets (every second leg on each side), almost no
    bob, a small roll;
  - builder: an N-legs-a-side helper next to `walkers.legs`.
  - Cheap fallback if the gait slips: name only the front and hind pairs `LegF*` / `LegH*` and sculpt the middle
    legs onto the Body. The pet then walks on the existing walk gait with four moving legs.
- **Other builder features:** claw arms on `snap` (crab, scorpion); three heads `Head`, `HeadL`, `HeadR` on `nod`
  (Cerberus); a nine-tail fan as three tail parts (kitsune); a second body on `orbit` (Pisces Twins); a goat front
  on a fish tail (Capricorn); a serpent coiled round a ball (reuses wave 1's chain); a faster "buzz" wing beat for the
  bee (`PetGait.Step` tops out near 3 beats a second).
- **Code with the sections:** `ZonesConfig` rows 10-12 and `CORRIDOR_LENGTH` 11,850; `WingsConfig` tiers 10-12 and
  `MAX_SPEED` 490; every table in 1.2; `Build.luau` `PART_BUDGET` (risk 7).

### Wave 3: sections 13-16, 36 pets

- **Body plans:** Stumpy quad 8, Flyer 4, Hover swimmer 4, Scuttler 4, Quad 3, Hover floater 3, Biped hopper 2, Biped
  waddler 2, Biped wader 2, Buzz flyer 2, Legless 1, Hoofed quad 1.
- **New gaits:** none. `scuttle` is reused (ant, mantis shrimp, spider, scarab); `hop2` (cuckoo, kangaroo) and
  `stomp` (crane, flamingo) exist.
- **Builder features needed:** the three top marks, each used four times:
  - Eternal: a loop part round the pet on `spin` or `stream` (sand ribbon, light ring, water ring);
  - Cosmic: a "window to space" (a flat dark glow piece with star dots, set into a wing, leaf or back) and planets on `orbit`;
  - Supreme: crown, two halos and thin rainbow edge lines (a glow piece with the six card colours).
  - Also: long necks (plesiosaur, llama, crane, flamingo); a joey in a pouch (kangaroo); a ball on `spin` pushed in
    front (scarab); clock hands on `spin` (triceratops frill, mammoth's tower); pendulum tails on `swish` (cuckoo,
    ankylosaur); a pet hanging under its own prop (sloth).
- **Code with the sections:** rows 13-16, `CORRIDOR_LENGTH` 19,050, `MAX_SPEED` 650, the tables in 1.2.

---

## 4. Open risks

1. **Name clashes with the new rarities.**
   - "Cosmic" now means three things: a rarity, the top variant (`PetsConfig.Mutations.Cosmic`, the navy recolour)
     and part of a pet's name (Cosmic Lion, a Legendary). A Cosmic Lion with the Cosmic variant carries the word twice
     and is still not Cosmic rarity.
   - Fix in display, without touching saves: keep the variant's Id `Cosmic` and change only its display `Name`
     (suggested: "Midnight", which no pet or section uses and which describes the navy recolour); show the rarity
     only as its own coloured plate with a glyph, never as a word in front of the name.
   - Existing doubles of the same kind are untouched: Golden Robin, Rainbow Pegasus, Storm Dragon with the variant
     or event of the same word. Existing names are fixed, so they stay.
   - New names avoid every rarity, variant and size word (checked by script). "Celestial Pantheon" became "Astral
     Pantheon". The GDD's finale pets "Cosmic Sovereign" and "Eternal Pegasus" are not used (rarity words, and a
     second pegasus).
2. **A pet's colours on its card.** New pets are designed against their card (lowest distance 49.7). But:
   - six existing pets sit close to their card colour: Thunder Owl on Rare (3.4), Galaxy Shark on Epic (5.1), Ember
     Wyrm on Secret (13.0), Lava Tortoise (21.3) and Cosmic Lion (21.7) on Legendary, Snow Penguin on Epic (25.2);
   - variants recolour the whole model, so any pet can land on its own card colour: Ruby on Mythic, Divine or
     Eternal; Golden on Legendary or Sacred; Emerald on Uncommon; Cosmic (navy) on Rare, Celestial or Secret.
   - Fix: do not rely on colour alone. Give the pet picture on every card a pale rim light or a soft dark-and-light
     outline (one change in the card's viewport), then check the six pets above.
3. **Rarity colours that are close in small text:** Divine (255,140,40) beside Legendary (255,196,40); Eternal
   (255,52,68) beside Mythic (255,64,140); Celestial (124,128,255) between Rare and Epic. The colours are fixed, so
   every rarity plate needs its own glyph or pip count (GDD 6C already asks for this). The star row in
   `ScreenKit` is capped at 7 stars, so it no longer tells the top seven rarities apart.
4. **Per-section tables fail silently.** `THEMES`, `ACCENTS`, `LANDMARKS`, `MEGAS`, `SEA` and `GATES` index with
   `(zone.Id - 1) % #TABLE + 1`; `WakeSets.clampId` clamps to `#DRESS`; `WALLS`, `WALL_TALL`, `AMBIENT`, `BED`,
   `EventSky.SECTIONS`, `SectionIncome` and `IndexReward.Stardust` are read by id. Add a section without a row and it
   quietly looks like section 1 or 9, or pays nothing. Add one `gate0` check: every one of these tables has
   `#ZonesConfig.List` rows.
5. **Rules that say "Legendary and up" no longer fit the windows.** In `PetGachaServer`, `RARE_DROP_TIER` is
   Legendary: those pets are broadcast and can never be auto-deleted; pity (`EventsConfig.PityMinRarityTier` 5) is
   "no Legendary+ for 400 rolls". In sections 13-16 every roll is Legendary or better: every landing is broadcast,
   nothing can be auto-deleted (the bag fills) and pity can never fire. In 9-12 only Epic can be deleted. Make all
   three relative to the section's window (for example: the lowest two rungs can be deleted, the top three are
   broadcast, pity guards the top half).
6. **Wave 1 changes the early game.**
   - `ClaimIndexReward` needs every pet of the section. Once sections 1-5 have a Secret (base weight 1 in 10,000),
     a new player's first index clear, which gives a pen space, is out of reach, and sections that players have
     seen as complete show 4 of 8. Suggest: a section counts as cleared without its Secret; the Secret is a bonus.
   - Section 1 starts rolling Legendary (about 1.6 %), Mythic and Secret pets with their long reveals in the first
     minutes. The index bonus (`IndexStardustPctPerPet` 1.5 % a pet) goes from 54 % at 36 pets to 198 % at 132.
     Each cleared section after the first gives +10 % speed: 16 sections make that +150 %.
   - The Index screen was built for 4 pets a section (the server comment still says "All 4 pets"): check its
     grid with 8 and 9.
   - Run `tools/playtest_sim.py` and the first-session timing (`tools/ftue_time.py`) before shipping wave 1.
7. **Corridor size.** 19,050 studs at 20 degrees ends about 6,500 studs above the hub and 17,900 studs away.
   `PART_BUDGET` is 3,600 for nine sections (3,364 parts used). Decor is placed per stud of corridor and the
   corridor grows 2.54 x, so expect roughly 7,500 to 8,500 parts (an estimate, not measured). Build time grows
   (one `task.wait()` a section). A full run to the end is about 29 s of flight before the reveal.
8. **Speed.** Wing 16 is 650 studs/s, 812 with the 25 % bonus cap. Hit tests are swept, so items are not skipped,
   but steering, streaming-in of decor and server checks have never run above 462. `PetsConfig.EquipStatsFor`
   already caps pet speed with the note that faster "gets too hard to steer". If a test fails, the fallback is +25
   a tier (545 at tier 16) with longer stamina; every `Speed x Stamina` target in 1.10 still holds.
   Money: the seeds reach 3e18 Stardust. `UITheme.fmtShort` stops at Qa (1e15), `LuckMath.FormatOneIn` at T, and
   whole numbers above 9e15 are no longer exact in a double. Add suffixes and avoid +1 steps on such totals.
9. **Ring beats and the wider window.** `meshProp` fits a prop's largest size to `2r`. The armillary ring is fitted
   at `r = 101` and the truss ring at 113.5, but since Day 5 the window is 100 x 42 (corner 108.5 from the axis),
   so those rings cross the playable window's edge. Not looked at in the game: check it once, then fit the six new
   ring props (and the old two) so the inner radius clears 109.
10. **First Light is white on white.** A white world, pearl Supreme pets and bloom: `LandingGround` already notes
    that pale ground "glowed to white". The wake set is designed dark for this (1.9), but the corridor, the landing
    isle and the pet cards in that section need a look in the game.
11. **Pet size.** Sizes reach 7.4 studs and a Colossal is 2.5 x. `PedestalPlan` and the pen fit use
    `PetsConfig.Footprint`; the largest today is Ember Wyrm at 11.98. Keep every new Footprint at 12 or less: watch
    the peacock's fan, the albatross's wings, the quetzal's streamers, the kitsune's tails and the manta.
12. **Look-alikes and borrowed names.** Kept clear on purpose: the hedgehog is cream and slow (not a fast blue
    hedgehog); there is no yellow electric rodent; the kitsune has violet flames and a black orb; the
    plesiosaur has no famous name. Myth names: "Zeus Eagle" comes from the owner's reference list;
    every other creation-story pet has a plain name and no pattern copied from a living culture. Whether "Sacred"
    and "Divine" beside Greek gods are fine for Roblox moderation was not checked.
13. **Roster shape.** 19 of the 96 new pets are birds and 20 are stumpy quads. Each has its own outline
    feature, but none has been rendered: the silhouette claim is unproven until `lineup` runs. Pairs to look at
    first: Zeus Eagle and Dawn Falcon; Millennium Crane and Coral Flamingo; Starclaw Crab, Scorpio Scorpion and
    Harlequin Shrimp; Icefall Koi and Pisces Twins; Tesla Eel and Singularity Serpent. Two pairs share a
    main colour inside a section and rely on outline alone: Moon Rabbit and Selene Swan (5), Hover Bot and Beam Cow (9).
14. **Storm cloud look.** `buildCloud` gives `VoidRift` to every section from 6 up. Sections 11, 13 and 15 name a
    reused mesh instead (no new art); it needs that choice to come from a table.

---

## 5. Decisions made here that the owner should check

1. Sections 10-12 follow the GDD roadmap (Event Horizon, Mount Olympus, the Pantheon), with the Pantheon renamed
   "Astral Pantheon". Sections 13-16 are new: Chrono Sanctum, World Tree, Starsea Lagoon, First Light.
2. The shattered clocks of the Event Horizon gate reference (REF-208) moved to Chrono Sanctum, so time belongs to
   one section only.
3. Reference-list hero pets kept: Void Kitsune and Singularity Serpent (10), Zeus Eagle (11). "Storm Cerberus" is
   "Marble Cerberus" (Storm is an event mutation). "Cosmic Sovereign / Eternal Pegasus" are dropped.
4. Wing speed keeps climbing +40 a tier to 650 (risk 8 has the slower alternative).
5. Storm clouds stay at 18 a section from section 10, and ring gaps widen with speed.
6. Above Mythic a pet grows 0.1 stud a rarity (largest 7.4); the rarity marks in 2.1 carry the rarity instead.
7. Each new rarity has one fixed mark (halo, light wings, constellation, loop, space window, crown).
8. Section 9's three new rungs are comic on purpose (a cobra with a screen hood, a laser mantis, an abducted cow).
9. The zodiac lives in section 12 (Ram, Bull, Crab, Scorpion, Sea-goat, Fish, the Bear and the Giraffe); section 6
   keeps its name and gets animals that nebulae are named after instead (seahorse, pelican, manta, a cocoon
   caterpillar). The crab is "Starclaw Crab", not "Cancer Crab", because of the word.
10. Section 13's pets are prehistoric animals; section 16's are animals from creation stories.
11. The only new gait is `scuttle`, in wave 2; it has a no-gait fallback.
12. Suggested: rename the Cosmic variant's display name to "Midnight" (risk 1), and count an index section as
    cleared without its Secret (risk 6).

---

## 6. How this file was checked

Met:

- 132 pets: 8 in each of sections 1-12, 9 in each of 13-16; every section holds exactly its window, with the lowest
  rarities doubled as asked (1-4 two Commons, 5-8 two Uncommons and two Rares, 9-12 two Epics).
- The 36 existing rows equal `PetsConfig.List` at `e738671` (Id, Name, Rarity, Section, Role, colours, Flying), their
  sizes equal `SPEC`, and their body plans equal `PetGait.SPECIES`.
- 96 new Ids and names are unique; no banned word; no animal used twice.
- Roles: 2 each in sections of 8; 2, 2, 2, 3 in sections of 9; 33 each overall; Secrets 4 each.
- No body plan more than twice in a section; at least five plans in every section.
- Every new Primary is at least 49.7 from its card background; each new section accent is at least 25 from every
  other accent.
- Wing arithmetic and corridor sums in 1.1 and 1.10.

Unverified (nothing here was built):

- every silhouette, every colour on a real card, every wake row and prop scale;
- all economy seeds (no sim run);
- the checks marked "check" in the body plan table (legless slide, serpent chain, wader gait);
- flight at more than 462 studs/s;
- the ring-and-window overlap of risk 9 (read from code, not looked at in the game).
