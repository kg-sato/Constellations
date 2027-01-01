# Frostfall, the three-week event

Asked for by the owner on 2026-12-24: "a 2 week limited event with rewards(1 sepecific one I want made is something similar to the heavenly potion in sols rng which dramatically boosts the games luck). I also want a event that occurs every 30 min because of the LTM." Earlier, about the same event: "a winter event that occurs every 30min that brings rewards, a merchant, aswell as unique limited modifiers". The look is ours: blocky cartoon, block clouds, soft light, wings and mythology.

## What a player sees

For three weeks **Boreas, the mighty north wind** (a broad, bearded wind spirit with great wings, a red scarf and a crooked golden wreath, in the pets' blocks; friendly), comes to every server at every full and half hour and stays five minutes. The sky turns, it snows, and every flight pays **Snowflakes** (10, and 1 more for each ring or coin caught, up to 20; at most 150 a visit). Pets saved then can be **Flurry**, **Blizzard** or **Borealis**. Each visit brings one free gift of 25 Snowflakes. Beside the Daily Gift stands Boreas' winged sleigh with a snowman merchant. Snowflakes buy:

| Reward | Snowflakes | What it does |
|---|---|---|
| **Olympus Potion** | 300 | He drinks it at once. One of the three clouds of the next rescue holds a pet rolled with x1,000 luck: a Mythic for sure and 1 in 10 a Secret in sections 1 to 4, 2 in 9 in sections 5 to 8, always a Secret from section 9. Until then he glows gold. |
| **Frost Mammoth** | 1,500 | The event's own pet, once a season. It earns 200 percent of the player's best other pet, twice that while an event is on, and brings 25 percent more Snowflakes. |
| **Snow Leopard** | 750 | The second pet that exists nowhere else, once a season. It earns 150 percent of the player's best other pet, twice that while an event is on. |
| **Winter Egg** | 400 | One of the egg's six Starborn pets, at the chances on its card, as often as he can pay (docs/WINTER_EGG.md). Bought on the egg's card, not among the rewards below it. |
| **Frozen Pet** | 100 | A pet of the best section, always with one of the three modifiers. |
| **Freeze a Pet** | 250 | He picks one of his own pets without a modifier, and it gets one of the three for good: Flurry 70 %, Blizzard 25 %, Borealis 5 %. |
| **Snow Trail** | 200 | Snow falls from his wings in the hub and in flight, for everybody to see. Bought once, his for good; the card then switches it on and off, and so does Settings, Wing Effects, also after the event. |
| **2x Money**, **2x Training** | 80 each | 20 minutes, once a visit. |
| **Save All 3** | 50 | His next landing saves all three pets (the same as the Shop's for Robux and as on days 4 and 6 of the Daily Rewards). Once a visit. |
| **2x Luck** | 40 | 10 minutes, once a visit. |

The first time he stands in the hub while the season runs, a film of 8 seconds shows him all this: Boreas' sleigh races in out of the sky, the snowman pulls the sheet off the mammoth, a frozen pet and the potion, and the name comes down with the days left. Once a season; a newcomer sees it after his first landing.

A player makes about 100 Snowflakes a visit, so 200 an hour: an egg takes him two hours, the leopard not quite four, the mammoth seven and a half. What a pass already gives for good (2x Money, Multi Pet) is not sold to its owner.

Snowflakes are never sold for Robux, because the potion, the egg and the two that freeze are random.

## The switch

**Since 31 December it starts on release day again** (the owner, asked whether Frostfall starts on the day he publishes: "yes"; `EventsConfig.Frost.StartUnix = 0`; from 28 to 31 December the day was 30 December). So while only the owner and his friends are in the live game, nothing of the event shows there: it begins with the first other player. Its clock stands in the top bar all the time, on the pill with the boosts: when Boreas comes again and how long he stays (the owner, 29 December; until then a line at the lower edge of the hub).

Frostfall starts on release day (the owner, 2026-12-24) and does it by itself: the first player on a live server who is neither the game's owner nor a friend of theirs starts the event, for all servers at once (`released` in `FrostServer`; the DataStore `Constellation_Frostfall_v1` keeps the second under `Start`, and the workspace attribute `FrostStart` shows it to everybody). Until then nothing of the event shows on live servers. A date in `EventsConfig.Frost.StartUnix` (UTC seconds, `src/shared/Config/EventsConfig.luau`) goes before that: for a second season, or if a tester who is no friend of the owner started it too early. In Studio it always runs. All other numbers stand beside it. Test hooks, Studio only: `workspace:SetAttribute("FrostShift", seconds)` moves the event's clock (server and client), `ServerStorage:SetAttribute("TestFrost", 5000)` gives the first player that many Snowflakes.

## The contract (built, on the server)

- `EventsConfig.FrostState(now)` gives `{ Live, Cycle, Active, StartsAt, EndsAt, NextAt, SeasonEnds }`; clients ask with `workspace:GetServerTimeNow()`. `EventsConfig.FrostHad(reward, FrostBought[Id], state)` says whether a reward is sold out for this player.
- His visit is the sky event `"Frost"`: `WorldEventUpdate.activeEvent == "Frost"` with `endsAtUnix`, like Solar, Storm and Eclipse. A sky event that runs when he comes waits and goes on after him.
- Saved and in the profile snapshot: `Snowflakes`, `FrostGift` (the `Cycle` whose gift was taken), `FrostBought` (`[Id] = Cycle`), `GodLuck` (0 or 1), `FrostSeen` (the `Cycle` in which the opening film played for him; `FrostHad` with `Once = "Season"` reads it), `Trails.Snow` (nil, or true / false once the Snow Trail is his). The player attributes `GodLuck` and `SnowTrail` show every client who has drunk the potion and whose wings snow.
- HubActions: `FrostGift` answers `{ Snowflakes }`. `FrostBuy { Id, Uid }` (an Id of `EventsConfig.Frost.Rewards`; `Uid` = the pet to freeze, for `Freeze` only) answers `{ Id, Name }` and `Minutes` (the boosts) or `Pet` (the two event pets, Frozen, Freeze: the same table as a playtime gift's pet), or `Hatched` (the egg: the species that hatched). `FrostTrail { On }` switches the Snow Trail, after the event too. `FrostSeen` (no payload) marks the opening film as seen. A refusal answers `{ reason }`.
- Landing: the rewards table of the reveal has `Snowflakes` (nil when none were paid). In the rescue offer the potion's cloud has `God = true`.
- Files: `EventServer` (visits), `FrostServer` (pay, gift, shop), `FlightServer` (a flight that began during a visit counts), `PetGachaServer` (modifiers, `rollGod`, `GrantFrozen`), `LuckMath` (`GodTable`, `EventMod`). Checks: `tools/gates/gate0.luau`; the economy: `python tools/playtest_sim.py 120 30 --frost` (wings come at most 8 % sooner, a first potion after about 75 minutes).

## Where each part is

- **Boreas:** `Flight/EventArrival.luau` (`PLAN.Frost` = how he comes; `M.Boreas` = he himself: his poses, what he can do, where he hovers, the snow, the white lawns), `Flight/EventSky.luau` (his sky, his farewell), `Cine/EventFrost.luau` (his two scenes, by turns), models `tools/art/boreas.py`, sky `tools/section_sky.py Frost`. In the hub he hovers 19 studs tall behind the launch pad, left of its sign; during his two scenes before the player (`Boreas.Seat`). In flight he goes along 420 from the camera, larger, for parts are drawn only to 500 studs on the lowest quality level.
- **The sleigh stand:** `WorldBuilder/Hub.luau` (`buildFrostStall`), `WorldConfig.Hub.FrostStall`, models `tools/art/frost_props.py` (since 30 December the Winter Egg stands large in its middle, the potion in the snow before it); its wings and the waving snowman `Flight/HubAmbience.luau`. The server takes the stand out of the world while no season runs.
- **The opening film:** `Cine/FrostIntro.luau`: `Play` = the film, on a copy of the stand's model at `WorldConfig.Hub.FrostStall`; `Start` = its moment (called by `Cinematics.luau`: in the hub, no window, no other film, no other sky event, not in a newcomer's first minute). It tells the server at its start, so a skipped one counts as seen.
- **The Winter Egg** (27 December, for Robux, since 29 December for Snowflakes too; docs/WINTER_EGG.md): the first card in the event's window and the second on the Shop's first page, `UI/EggCard.luau`; it goes away with the event.
- **The potion:** `Cine/PotionFilm.luau` (the scene), `Flight/GodGlow.luau` (the gold on him until his next rescue, for everybody to see), `gild` in `Pets/StormClouds.luau` (the golden cloud, in the fall and in the reveal) and the golden throne in `Pets/PickStage.luau` (the pick).
- **Frost Mammoth, Snow Leopard and the modifiers:** `tools/art/pets11/frost.py`, `PetsConfig.Exclusives`, `Pets/PetStyles.luau` (`S.FrostMammoth`, `S.SnowLeopard`), `Pets/PetGait.luau`, `PetVisualController.luau` (`MUT_STYLE`), `Pets/PetVFX.luau`; into the place with `python tools/stud_pets_swap.py --sculpt SnowLeopard`.
- **The Snow Trail:** `Flight/WorkshopFx.luau` ("Snow"); to look at it without buying: the player attribute `QAWorkshopFx = "Snow"`.
- **Window and HUD:** the sleigh's prompt opens `UI/FrostScreen.luau` (a list that scrolls: `ROWS` = what stands side by side, `CARDS` = how each looks, `pick` = which pet to freeze); `HUDController.luau` (`showFrost`, `successText`), `UI/LuckBanner.luau`, `UI/WindowScene.luau` (`WindowFrost`); a flight's Snowflakes stand over its money in `Cine/HomecomingFilm.luau`.
- **Checks:** `tools/gates/frostfall.luau` (rules and odds, in Edit), `tools/frost_e2e.py` (one Play: a whole visit as a player meets it, every reward bought, the window's pictures, with real clicks), `tools/film_lab.py <name> event_Frost_v1 event_Frost_v2 potion frostintro frostintro_r frostintro_k rv_Mythic_ramp_god` (the scenes; without a version the lab draws one by luck; `_r` Reduced Motion, `_k` skipped). In a Play that a tool starts the opening film never comes by itself (`workspace.FrostShift` is set there); clear that attribute on the server and it comes after four seconds in the hub, if the save has a landed section and has not seen this season.
