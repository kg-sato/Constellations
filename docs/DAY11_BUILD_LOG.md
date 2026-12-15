# Day 11 build log (2026-12-14 to 2026-12-15)

The owner's Day 11 brief: fatter, cuter pets like Steal an Egg; stronger modifiers; a script that playtests the game
and lists the roadblocks the owner met in Snipe for Baddies; remade pet index, daily rewards, shop (Steal an Egg look)
and announcements (Snipe for Baddies / Throw Food for Animals rarity banners); more settings.

## Done
- **Pets**: all 24 rebuilt fat and cute (`tools/art/pets11/`, shared fixes in `tools/art/sculpt.py` and
  `tools/art/chunk.py`), uploaded and installed in the place (asset ids in `assets/uploads.json`, log
  `qa/pets_install_d11.log`), new seats, new `PetsConfig.Footprint`. Contact sheets `qa/pets_v5/`.
- **Modifiers**: Golden x3, Rainbow x8, Cosmic x25; event Solar x6, Storm x12, Eclipse x30; stronger aura.
- **Balance**: new ladders and wing costs (`ShopConfig`, `WingsConfig`, `LuckMath`); chests and daily rewards pay
  their base or minutes of pen income, whichever is more (`EventsConfig.Gift`); index sections pay Stardust too.
- **Playtest robot**: `tools/playtest_bot.py` plays the real game and writes `qa/playtest/<name>.md`;
  `tools/playtest_sim.py` runs many simulated players through the config. Roadblock report: `docs/DAY11_ROADBLOCKS.md`.
- **"1 in N"**: on the reveal card, the landing summary ("Best 1 in N"), index cells and detail, the bag card, pen signs.
- **Windows**: Shop (one list with jump tabs; upgrades bought from anywhere), Index (all sections in one list),
  Daily (grand reward + six days + three chests; a tap on the ready day claims), Settings (14 settings incl. Pets
  Normal Size; the side button is now SETTINGS). Unlock card (Wing / Level / Shrine; the Level card buys on the spot),
  LuckBanner and toasts remade. The luck chip and VIEW ODDS hide while a window is open.
- **Sounds**: the three stone impacts swapped for softer sounds (`assets/audio/PICKS.md`).
- **Tools**: `tools/ui_shots.py` (pictures of any window, banner, card or toast on any device);
  `tools/art/limb_contract.py` checks sizes only with `--same-size`; `tools/offer_probe.py` reads the new card title.

## Checks run on the final code
- sync, gate0, compile, smoke, window sweep, HUD, reveal timing, leak: all ok (`qa/ship.log`).
- Pets: tricks 48 of 48 pass; gaits 21 of 24 pass (AstroCat walk, LunarWolf and CosmicLion run slide 0.05 to 0.08
  studs, rule 0.05); limb contract 24 of 24.
- Robot 30 minutes: no script errors, 0 % slow frames, worst frame 24 ms, memory 3.23 to 3.35 GB.
- Pictures: `qa/d11a` (PC windows), `qa/d11b` (banners, cards, toast), `qa/d11c` and `qa/d11d` (phone, iPad),
  `qa/day4_reveal/d11_pc_16x9_*.jpg` (reveal with the new pets).
- A code check of the server changes found the x2 Stardust pass counted twice on gifts: fixed.

## Not verified
- Nobody has listened to the new sounds or the banner sounds.
- Fuzz, soak and flight gates were not run tonight.
- On phones the daily day cards and index cells use small text (12 px minimum); rarity words are short (COM, UNC).

## Decided by Claude
- Chests claimable anywhere in the hub; index sections also pay Stardust; Pets Normal Size setting; MORE renamed
  SETTINGS; a tap on the ready day card claims; the right HUD column hides under open windows; the start stays fast.

## Open for the owner
- New pets stop after 15 minutes because each landing only draws the deepest section's pets (see the report).
- No leaderboard exists in the game.
