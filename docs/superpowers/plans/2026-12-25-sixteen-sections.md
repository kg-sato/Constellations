# Sixteen sections, new rarities, odds that climb (2026-12-25)

The owner's words: "create 2-3 more rarities and increase the sections to 16. Also rework the index/ possible pets you can get so that
secrets arent in every area and that the rarer pets have higher odds without modifying the rng numbers. Boost chances for mutations as
you go up and increase natural/base pets as you increase too. Make these linear. I also want to brainstorm of some feature thats
unlocked at section 10". Also: no prestige or restart, ever ("players lose all the satisfaction of getting pets for the first time").

The base is `docs/DAY17_SECTIONS_PETS_DESIGN.md`: sections 13 to 16 (1.6 to 1.9), wings 13 to 16 (1.10), config rows (1.11), the
36 pets (2.2), risks (4). Where this file says something else, this file wins.

## Decisions
1. **Two new rarities above Secret:** `Ascended` (tier 14, shown 1 in 10M) and `Primordial` (tier 15, shown 1 in 25M). Eternal, Cosmic
   and Supreme exist with all their art but had no pets; they get pets now. So a player meets five rarities for the first time after section 8.
2. **The rarest pet of each section (its chase pet).** Secret only in 4, 8 and 12.
   | Section | Pet | Rarity now |
   |---|---|---|
   | 1, 2 | SunrisePeacock, SpectrumGlider | Sacred |
   | 3, 5 | TeslaEel, SeleneSwan | Divine |
   | 4, 8, 12 | VoyagerAlbatross, AuroraStag, ZenithGiraffe | Secret (as before) |
   | 6, 7 | NebulaDragon, EmberWyrm | Celestial |
   | 9, 10 | SaucerSquid, VoidKitsune | Eternal |
   | 11 | MarbleCerberus | Cosmic |
   | 13, 14 | RelicPlesio, RunetailSquirrel | Ascended |
   | 15, 16 | SirenManatee, SunScarab | Primordial |
   All other pets keep their rarity. 132 pets in the Index: 8 a section in 1 to 12, 9 in 13 to 16.
3. **A section rolls exactly the rarities of its own pets** (`PetsConfig.InWindow` = the section has a pet of that rarity). The owner's Day 17
   floors stay: Common in 1 to 4, Uncommon from 5, Epic from 9, Legendary from 13. `RareTier` stays the lowest rarity + 4, never under Legendary.
4. **Index clear** needs every pet of the section but its chase pet (it was: but its Secret).
5. **True chances up, shown numbers untouched** (`Chance`; `Shown` stays): Common .55, Uncommon .26, Rare .12, Epic .05, Legendary .022 (.016),
   Mythic .008 (.0035), Sacred .005 (.002), Divine .003 (.0011), Celestial .0018 (.000625), Eternal .0011, Cosmic .0007, Supreme .00045,
   Secret .0003 (.0001), Ascended .0002, Primordial .0001. IncomeMult: Ascended 450, Primordial 500.
6. **Linear climb, two numbers:** base rarity: a section's weight for a rarity is Chance x (1 + 0.2 x (section - 1) x rank / (n - 1)), rank = its place in
   the section (0 = the lowest); it is not luck, so the luck pill does not change. Mutations: together 47 % in section 1 (as today) and
   2 points more in every section, 77 % in section 16, the six kinds in today's proportions.
7. **Wings 13 to 16** as in 1.10; prices by the simulator (`tools/playtest_sim.py`), so that sections 13 to 15 take about as many flights as 9 to 11 and no wait
   passes about 5 minutes. Wing Workshop: 16 levels, on the same straight lines.
8. Section 10's feature is only talked about with the owner; nothing of it is built before he or she says which one.

## To tell the owner
- The shown "1 in N" is not the true chance (the owner's decision of Day 16) and no screen shows the true chances any more (the Odds window went on Day 18).
  VIP and potions sell luck for Robux, so Roblox's rule for paid random items asks for the true chances in the game: a point before publishing.

## Order
A. Config, LuckMath, gate0, chi-square test, econ_sim (main chat). B. Looks of the two rarities. C. Sections: corridor models, walls, gates, skies, UI scenes,
arrivals, falls, wake sets, particles, sounds. D. 36 pets. E. Wings 13 to 16 with their shop films. F. Prices in the simulator, one big test, save, push.
Jobs for helpers follow the rules in `2026-12-24-owner-list.md` ("Rules for every job").

## Jobs (2026-12-25, afternoon)
The rules for every job are those of `2026-12-24-owner-list.md`, "Rules for every job". On top of them:
- The rows of sections 13 to 16 are already in `ZonesConfig`, `WingsConfig`, `EventsConfig`, `Corridor.luau`, `WakeSets`, `EventSky`, `SkyMotion`, `CorridorVFXClient`, `WingMotion` (merged from the unused work of Day 18, `qa/tmp/handoff/`). The main chat puts in the 36 pets, music, prices and gates.
- Owner's words for this round: "create 2-3 more rarities and increase the sections to 16" and "Make sure all of the wing models are up to standerds too".
- Wings: a real wing first, the theme only as a motif in colour, material, edge and light. Magma Core (7) and Astral Glass (12) are the bar.

| Tier | Id | Name | The wing | Motif |
|---|---|---|---|---|
| 13 | ChronoWings | Sandglass Wings | a falcon's long, sharp wing | blades of amber glass that run from dark bronze at the root to glowing sand at the tip, copper arm, turquoise light along the edges |
| 14 | CanopyWings | World Tree Wings | a luna moth: broad upper wing, long curled tail below | leaf-green membrane, its veins are gold, deep green rim, small lights where veins meet |
| 15 | TideWings | Starsea Wings | a manta's or flying fish's fin: long bent rays, a scalloped rear edge | clear aqua membrane from deep teal to foam white, pearl beads on the ray ends |
| 16 | FirstLightWings | First Light Wings | the largest and richest: a bird of paradise, three layers of feathers, long streaming tips | dawn: rose at the root through peach and gold to a white-hot edge; must not look like the white and gold Olympian Wings (11) |

The five flattest of the first twelve in the game (`qa/progress/wings/all_twelve.png`): 1 Paper, 2 Rainbow, 4 Aero Jet, 9 Cyber Mecha, 11 Olympian. The owner accepted their shapes, so the outline and the idea stay; the surface gets what 7 and 12 have (painted gradients, veins or shafts, trimmed edges, a second layer, depth).

## Numbers set (2026-12-25, night; owner: "the time it takes for each section is linear until 10, then they get a boost via the new feature and then it scales linearly again")
- Sections 13 to 16 are 3,150, 4,000, 5,300 and 6,700 studs long (corridor 31,000): with trained wings a player passes two or three sections beyond his pair's own, so shorter ones were gone in minutes. Props and beats stand 1.9 times as far apart there (`Corridor.luau` stride).
- Speeds 13 to 16: 520, 550, 580, 610 (cap 610). Seconds and prices of all wings: `WingsConfig`, fitted with `tools/pace.py`.
- Average player, minutes in each section, with a feature at section 10 that is worth three times the money (it is not built yet): 0.4, 2.8, 3.4, 4.1, 3.5, 4.8, 7.3, 6.1, 8.0, then 3.6, 6.3, 6.2, 7.8, 8.1, 7.8, 11.7. Last wings after 92 minutes (casual 117, keen 67). Without the feature sections 10 to 16 take 4.7, 10.7, 8.3, 6.7, 16.8, 10.7, 22.4 and the last wings come after 121.
- Two runs of `econ_sim` at once disturb each other (they share one folder in the place).
- Training has 16 levels, one for each pair of wings, the same step each.
- First arrival in 13 to 16 gives luck (+0.35, +0.4, +0.4, +0.5), and 5 % speed in 14, like sections 8 to 12.

## Second wave of jobs
- P: surfaces of wings 1, 2, 4 (`motif_wings.py`, `motif_wings_b.py`). Q: surfaces of 9, 11 (`motif_wings_c.py`). The outline and the idea stay.
- One shop film for each of the wings 13 to 16 (`Cine/Sets*.luau` + `tools/art/wing_sets_*.py`, docs/SET_FILMS.md), once their models are in.

## Wings that bend (owner, 2026-12-25 evening: "Increase how animated our wings look and its quality")
Until now a pair is eight stiff plates (Top/Bottom x Inner/Outer x L/R) on Motor6Ds. Tried in Studio that evening with Rainbow Wings (`qa/tmp/bones/pilot.py`, `test.py`, `share.py`, `scale.py`): a glb with bones uploads through `tools/oc_upload.py` and comes in as skinned MeshParts, painted colours kept.
- Bone names must be unique in the whole file (two armatures with the same names get each other's places).
- The import puts all bones under a `RootPart`; they work just as well inside the MeshPart they belong to (same world place, `b.CFrame = part.CFrame:ToObjectSpace(b.WorldCFrame)`), and a second MeshPart of the same Model (a glow piece) follows them by name.
- `part.Size *= k` and `Model:ScaleTo` move the bones along by themselves; never scale them again.
- Curls of 20 degrees a bone look right on soft feathers.
Jobs: G = bones into all 16 pairs (every feather, shard or blade its own), and `WingMotion` moves them on top of what it does now. P (1, 2, 4), Q (9, 10, 11), T (3, 5, 6, 8) = richer models, outline and idea kept, on the level of Magma Core (7) and Astral Glass (12).
