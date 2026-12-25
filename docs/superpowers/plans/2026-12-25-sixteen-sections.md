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
