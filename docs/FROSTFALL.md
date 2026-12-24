# Frostfall, the two-week event

Asked for by the owner on 2026-12-24: "a 2 week limited event with rewards(1 sepecific one I want made is something similar to the heavenly potion in sols rng which dramatically boosts the games luck). I also want a event that occurs every 30 min because of the LTM." Earlier, about the same event: "a winter event that occurs every 30min that brings rewards, a merchant, aswell as unique limited modifiers". The look is ours: blocky cartoon, block clouds, soft light, wings and mythology.

## What a player sees

For two weeks **Boreas, the winged god of the north wind**, comes to every server at every full and half hour and stays five minutes. The sky turns, it snows, and every flight pays **Snowflakes** (10, and 1 more for each ring or coin caught, up to 20; at most 150 a visit). Pets saved then can be **Flurry**, **Blizzard** or **Borealis**. Each visit brings one free gift of 25 Snowflakes. Beside the Daily Gift stands Boreas' winged sleigh with a snowman merchant. Snowflakes buy:

| Reward | Snowflakes | What it does |
|---|---|---|
| **Olympus Potion** | 300 | He drinks it at once. One of the three clouds of the next rescue holds a pet rolled with x1,000 luck: a Mythic for sure and 1 in 10 a Secret in sections 1 to 4, 2 in 9 in sections 5 to 8, always a Secret from section 9. Until then he glows gold. |
| **Frost Mammoth** | 1,500 | The event's own pet, once a season. It earns like a Divine of the player's best section. |
| **Frozen Pet** | 100 | A pet of the best section, always with one of the three modifiers. |
| **2x Luck** | 40 | 10 minutes, once a visit. |

Snowflakes are never sold for Robux, because the potion and the frozen pet are random.

## The switch

`EventsConfig.Frost.StartUnix` in `src/shared/Config/EventsConfig.luau` starts the two weeks (UTC seconds). 0 = not yet: nothing of the event shows on live servers. In Studio it always runs. All other numbers stand beside it. Test hooks, Studio only: `workspace:SetAttribute("FrostShift", seconds)` moves the event's clock (server and client), `ServerStorage:SetAttribute("TestFrost", 5000)` gives the first player that many Snowflakes.

## The contract (built, on the server)

- `EventsConfig.FrostState(now)` gives `{ Live, Cycle, Active, StartsAt, EndsAt, NextAt, SeasonEnds }`; clients ask with `workspace:GetServerTimeNow()`. `EventsConfig.FrostHad(reward, FrostBought[Id], state)` says whether a reward is sold out for this player.
- His visit is the sky event `"Frost"`: `WorldEventUpdate.activeEvent == "Frost"` with `endsAtUnix`, like Solar, Storm and Eclipse. A sky event that runs when he comes waits and goes on after him.
- Saved and in the profile snapshot: `Snowflakes`, `FrostGift` (the `Cycle` whose gift was taken), `FrostBought` (`[Id] = Cycle`), `GodLuck` (0 or 1). The player attribute `GodLuck` shows every client who has drunk the potion.
- HubActions: `FrostGift` answers `{ Snowflakes }`. `FrostBuy { Id = "Olympus" | "Mammoth" | "Frozen" | "Luck" }` answers `{ Id }` and `Minutes` (Luck) or `Pet` (Mammoth, Frozen: the same table as a playtime gift's pet). A refusal answers `{ reason }`.
- Landing: the rewards table of the reveal has `Snowflakes` (nil when none were paid). In the rescue offer the potion's cloud has `God = true`.
- Files: `EventServer` (visits), `FrostServer` (pay, gift, shop), `FlightServer` (a flight that began during a visit counts), `PetGachaServer` (modifiers, `rollGod`, `GrantFrozen`), `LuckMath` (`GodTable`, `EventMod`). Checks: `tools/gates/gate0.luau`; the economy: `python tools/playtest_sim.py 120 30 --frost` (wings come at most 8 % sooner, a first potion after about 75 minutes).

## Who builds what (2026-12-24, four helpers at the same time; nobody touches another's files)

- **A, Boreas:** `Flight/EventSky.luau`, `Flight/EventArrival.luau`, `Cine/EventFrost.luau` (new), `Cine/EventFilm.luau`, `tools/section_sky.py`, `tools/film_lab.py`, `tools/art/boreas.py` (new).
- **B, the sleigh and the potion:** `tools/art/frost_props.py` (new), `tools/hub_props_swap.py`, `tools/hub_layout_check.py`, `Config/WorldConfig.luau`, `WorldBuilder/Hub.luau`, `UI/WorldBillboards.luau`, `Flight/HubAmbience.luau`, `Cine/PotionFilm.luau` (new), `Flight/GodGlow.luau` (new), `Cinematics.luau`, `Pets/WakeReveal.luau` (the golden cloud only), the four pictures `icon_snowflake`, `icon_olympus`, `icon_frozen`, `icon_frost`.
- **C, the pet and the modifiers:** `tools/art/pets11/`, `tools/art/stud_pets.py`, `tools/art/limb_contract.py`, `assets/models/SculptPets/`, `Config/PetsConfig.luau`, `Pets/PetStyles.luau`, `Pets/PetGait.luau`, `Pets/RevealWorlds/LastPictures.luau`, `PetVisualController.luau`, `Pets/PetVFX.luau`, `UI/PetsScreen.luau`.
- **D, the window and the HUD:** `UI/FrostScreen.luau` (new), `HUDController.luau`, `UI/Sidebar.luau`, `UI/LuckBanner.luau`, `UI/WindowScene.luau`, `UI/RevealUI.luau`.
- **The coordinator:** everything on the server but `Hub.luau`, the sounds, the one big test.
