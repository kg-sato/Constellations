# Frostfall, the three-week event

Asked for by the owner on 2026-12-24: "a 2 week limited event with rewards(1 sepecific one I want made is something similar to the heavenly potion in sols rng which dramatically boosts the games luck). I also want a event that occurs every 30 min because of the LTM." Earlier, about the same event: "a winter event that occurs every 30min that brings rewards, a merchant, aswell as unique limited modifiers". The look is ours: blocky cartoon, block clouds, soft light, wings and mythology.

## What a player sees

For three weeks **Boreas, the mighty north wind** (a broad, bearded wind spirit with great wings, a red scarf and a crooked golden wreath, in the pets' blocks; friendly), comes to every server at every full and half hour and stays five minutes. The sky turns, it snows, and 60 in 100 pets saved then are frosty: **Flurry**, **Blizzard** or **Borealis**. Beside the Daily Gift stands Boreas' winged sleigh with a snowman merchant. There the player **trades frosty pets in for money and Snowflakes** (the owner, 1 January 2027: "the earning snowflakes thing doesnt quite make sense. it should be like trading in pets with the snow / frozen modifier and you could sell those for money and snowflakes. make the rewards / shop for that more expensive"; until then flights and rings paid them). Each visit also brings one free gift of 25 Snowflakes.

What a frosty pet brings (`EventsConfig.Frost.Trade`, `src/shared/FrostTrade.luau`, the same rule on the server and on its card):

- **Snowflakes** = its look (Flurry 10, Blizzard 30, Borealis 150) x its size (Big 1.3, Large 1.6, Huge 2, Massive 2.5, Gigantic 3, Gargantuan 3.6, Titan 4.3, Colossal 5) x its rarity's rung in its section (the lowest 1, the rarest 4, even steps between). A pet in the pen with the Snowflake perk makes all of it more (Frost Mammoth and Blizzard Titan 25 percent, Aurora Wyrm 50; the best one counts).
- **Money** = one minute of what it earns in the pen by itself, as much as a pet pays that finds the bag full; twice that with 2x Money.
- Not for trade: favourites, pets in the pen or on the airship, numbered pets and those that are only sold. At most 32 in one trade, all of them or none.

Snowflakes buy:

| Reward | Snowflakes | What it does |
|---|---|---|
| **Olympus Potion** | 1,500 | He drinks it at once. Several add up, one goes with each rescue. Also 99 Robux in the Shop (`OlympusPotion`). One of the three clouds of the next rescue holds a pet rolled with x1,000 luck: his own luck in that flight times 1,000, so with an average player's luck the rarest pet of the section a little more than every second time and otherwise almost always the rarity below it (`gate0` prints it for every section). Until then he glows gold. |
| **Frost Mammoth** | 7,500 | The event's own pet, once a season. It earns 200 percent of the player's best other pet, twice that while an event is on, and brings 25 percent more Snowflakes for the pets he trades in. |
| **Snow Leopard** | 3,750 | The second pet that exists nowhere else, once a season. It earns 150 percent of the player's best other pet, twice that while an event is on. |
| **Winter Egg** | 2,000 | One of the egg's six Starborn pets, at the chances on its card, as often as he can pay (docs/WINTER_EGG.md). Bought on the egg's card, not among the rewards below it. |
| **Frozen Pet** | 500 | A pet of the best section, always with one of the three modifiers. |
| **Freeze a Pet** | 1,250 | He picks one of his own pets without a modifier, and it gets one of the three for good: Flurry 70 %, Blizzard 25 %, Borealis 5 %. |
| **Snow Trail** | 1,000 | Snow falls from his wings in the hub and in flight, for everybody to see. Bought once, his for good; the card then switches it on and off, and so does Settings, Wing Effects, also after the event. |
| **2x Money**, **2x Training** | 400 each | 20 minutes, once a visit. |
| **Save All 3** | 250 | His next landing saves all three pets (the same as the Shop's for Robux and as on days 4 and 6 of the Daily Rewards). Once a visit. |
| **2x Luck** | 150 | 10 minutes, once a visit. |

The first time he stands in the hub while the season runs, a film of 8 seconds shows him all this: Boreas' sleigh races in out of the sky, the snowman pulls the sheet off the mammoth, a frozen pet and the potion, and the name comes down with the days left. Once a season; a newcomer sees it after his first landing.

What a good visit brings (`python tools/frost_sim.py`: five flights in the five minutes, an average player's luck with half the hoops, one pet a landing, every frosty one traded, the gift with it):

| Section | Luck | Frosty pets | Snowflakes: middle (1 in 10 under .. 1 in 10 over), mean | Money | A week of two visits a day |
|---|---|---|---|---|---|
| 2 | x18 | 3.0 | 122 (60 .. 340), 167 | 2.99e+04 | 2,337 |
| 8 | x240 | 3.0 | 121 (61 .. 341), 166 | 1.38e+08 | 2,324 |
| 16 | x2900 | 3.0 | 107 (56 .. 297), 146 | 8.42e+11 | 2,046 |

Good visits it takes to buy one, in sections 2 / 8 / 16 (a week of two visits a day is 14):

| Reward | Price | Visits |
|---|---|---|
| Olympus Potion | 1,500 | 9.0 / 9.0 / 10.3 |
| Frost Mammoth | 7,500 | 44.9 / 45.2 / 51.3 |
| Snow Leopard | 3,750 | 22.5 / 22.6 / 25.7 |
| Frozen Pet | 500 | 3.0 / 3.0 / 3.4 |
| Freeze a Pet | 1,250 | 7.5 / 7.5 / 8.6 |
| Snow Trail | 1,000 | 6.0 / 6.0 / 6.8 |
| 2x Money | 400 | 2.4 / 2.4 / 2.7 |
| 2x Training | 400 | 2.4 / 2.4 / 2.7 |
| 2x Luck | 150 | 0.9 / 0.9 / 1.0 |
| Save All 3 | 250 | 1.5 / 1.5 / 1.7 |
| Winter Egg | 2,000 | 12.0 / 12.0 / 13.7 |

So one good visit buys 2x Luck, two a Save All 3; a week of two visits a day brings a potion, or an egg and something small. Both event pets and two eggs take about 90 good visits in section 8, four to five a day for the three weeks; two visits a day for three weeks bring the leopard, an egg and something small.

What a pass already gives for good (2x Money, Multi Pet) is not sold to its owner.

Snowflakes are never sold for Robux, because the potion, the egg and the two that freeze are random. The potion itself is a product of its own since 1 January 2027, marked as a random item (`RandomLuck`), so it is not for sale where Roblox does not allow those.

## The switch

**Since 31 December it starts on release day again** (the owner, asked whether Frostfall starts on the day he publishes: "yes"; `EventsConfig.Frost.StartUnix = 0`; from 28 to 31 December the day was 30 December). So while only the owner and his friends are in the live game, nothing of the event shows there: it begins with the first other player. Its clock stands in the top bar all the time, on the pill with the boosts: when Boreas comes again and how long he stays (the owner, 29 December; until then a line at the lower edge of the hub).

Frostfall starts on release day (the owner, 2026-12-24) and does it by itself: the first player on a live server who is neither the game's owner nor a friend of theirs starts the event, for all servers at once (`released` in `FrostServer`; the DataStore `Constellation_Frostfall_v1` keeps the second under `Start`, and the workspace attribute `FrostStart` shows it to everybody). Until then it runs for whoever tests the game (`FrostStart` = 0). A server that has no answer from the store yet has no `FrostStart`, and Frostfall is off there (2027-01-02: it came back in every new server after its end). A date in `EventsConfig.Frost.StartUnix` (UTC seconds, `src/shared/Config/EventsConfig.luau`) goes before that: for a second season, or if a tester who is no friend of the owner started it too early. In Studio it always runs. All other numbers stand beside it. Test hooks, Studio only: `workspace:SetAttribute("FrostShift", seconds)` moves the event's clock (server and client), `ServerStorage:SetAttribute("TestFrost", 5000)` gives the first player that many Snowflakes.

## The contract (built, on the server)

- `EventsConfig.FrostState(now)` gives `{ Live, Cycle, Active, StartsAt, EndsAt, NextAt, SeasonEnds }`; clients ask with `workspace:GetServerTimeNow()`. `EventsConfig.FrostHad(reward, FrostBought[Id], state)` says whether a reward is sold out for this player.
- His visit is the sky event `"Frost"`: `WorldEventUpdate.activeEvent == "Frost"` with `endsAtUnix`, like Solar, Storm and Eclipse. A sky event that runs when he comes waits and goes on after him.
- Saved and in the profile snapshot: `Snowflakes`, `FrostGift` (the `Cycle` whose gift was taken), `FrostBought` (`[Id] = Cycle`), `GodLuck` (how many potions wait for a rescue), `FrostSeen` (the `Cycle` in which the opening film played for him; `FrostHad` with `Once = "Season"` reads it), `Trails.Snow` (nil, or true / false once the Snow Trail is his). The player attributes `GodLuck` and `SnowTrail` show every client who has drunk the potion and whose wings snow.
- HubActions: `FrostTrade { Uids }` (1 to 32 of his own pets) answers `{ Pets, Snowflakes, Stardust }`. `FrostGift` answers `{ Snowflakes }`. `FrostBuy { Id, Uid }` (an Id of `EventsConfig.Frost.Rewards`; `Uid` = the pet to freeze, for `Freeze` only) answers `{ Id, Name }` and `Minutes` (the boosts) or `Pet` (the two event pets, Frozen, Freeze: the same table as a playtime gift's pet), or `Hatched` (the egg: the species that hatched). `FrostTrail { On }` switches the Snow Trail, after the event too. `FrostSeen` (no payload) marks the opening film as seen. A refusal answers `{ reason }`.
- Landing: in the rescue offer the potion's cloud has `God = true`.
- Files: `EventServer` (visits), `FrostServer` (trade, gift, shop), `FrostTrade` (what a pet is worth, for server and window), `FlightServer` (a flight that began during a visit gives his modifiers), `PetGachaServer` (modifiers, `rollGod`, `GrantFrozen`), `LuckMath` (`GodTable`, `EventMod`). Checks: `tools/gates/gate0.luau`; the economy: `python tools/frost_sim.py` (what a visit brings) and `python tools/playtest_sim.py 120 30 --frost`.

## Where each part is

- **Boreas:** `Flight/EventArrival.luau` (`PLAN.Frost` = how he comes; `M.Boreas` = he himself: his poses, what he can do, where he hovers, the snow, the white lawns), `Flight/EventSky.luau` (his sky, his farewell), `Cine/EventFrost.luau` (his two scenes, by turns), models `tools/art/boreas.py`, sky `tools/section_sky.py Frost`. In the hub he hovers 19 studs tall behind the launch pad, left of its sign; during his two scenes before the player (`Boreas.Seat`). In flight he goes along 420 from the camera, larger, for parts are drawn only to 500 studs on the lowest quality level.
- **The sleigh stand:** `WorldBuilder/Hub.luau` (`buildFrostStall`), `WorldConfig.Hub.FrostStall`, models `tools/art/frost_props.py` (since 30 December the Winter Egg stands large in its middle, the potion in the snow before it); its wings and the waving snowman `Flight/HubAmbience.luau`. The server takes the stand out of the world while no season runs.
- **The opening film:** `Cine/FrostIntro.luau`: `Play` = the film, on a copy of the stand's model at `WorldConfig.Hub.FrostStall`; `Start` = its moment (called by `Cinematics.luau`: in the hub, no window, no other film, no other sky event, not in a newcomer's first minute). It tells the server at its start, so a skipped one counts as seen.
- **The Winter Egg** (27 December, for Robux, since 29 December for Snowflakes too; docs/WINTER_EGG.md): the first card on the Rewards page of the event's window and the second on the Shop's first page, `UI/EggCard.luau`; it goes away with the event.
- **The potion:** `Cine/PotionFilm.luau` (the scene), `Flight/GodGlow.luau` (the gold on him until his next rescue, for everybody to see), `gild` in `Pets/StormClouds.luau` (the golden cloud, in the fall and in the reveal) and the golden throne in `Pets/PickStage.luau` (the pick).
- **Frost Mammoth, Snow Leopard and the modifiers:** `tools/art/pets11/frost.py`, `PetsConfig.Exclusives`, `Pets/PetStyles.luau` (`S.FrostMammoth`, `S.SnowLeopard`), `Pets/PetGait.luau`, `PetVisualController.luau` (`MUT_STYLE`), `Pets/PetVFX.luau`; into the place with `python tools/stud_pets_swap.py --sculpt SnowLeopard`.
- **The Snow Trail:** `Flight/WorkshopFx.luau` ("Snow"); to look at it without buying: the player attribute `QAWorkshopFx = "Snow"`.
- **Window and HUD:** the sleigh's prompt opens `UI/FrostScreen.luau`, as wide as the Shop, with two tabs: Trade Pets (`stock` = what he can trade, `dress` = a card, `weigh` = the bar with what he gets) and Rewards (a list that scrolls: `ROWS` = what stands side by side, `CARDS` = how each looks, `pick` = which pet to freeze); `HUDController.luau` (`showFrost`, `successText`), `UI/LuckBanner.luau`, `UI/WindowScene.luau` (`WindowFrost`).
- **Checks:** `tools/gates/frostfall.luau` (rules and odds, in Edit), `tools/frost_e2e.py` (one Play: a whole visit as a player meets it, a trade and every reward bought, the window's pictures, with real clicks), `tools/frost_trade_test.py` (a trade and the Shop's potion with real clicks on PC and phone), `tools/shop_preview.py <folder> frost_` (the window's pages without Studio), `tools/film_lab.py <name> event_Frost_v1 event_Frost_v2 potion frostintro frostintro_r frostintro_k rv_Mythic_ramp_god` (the scenes; without a version the lab draws one by luck; `_r` Reduced Motion, `_k` skipped). In a Play that a tool starts the opening film never comes by itself (`workspace.FrostShift` is set there); clear that attribute on the server and it comes after four seconds in the hub, if the save has a landed section and has not seen this season.
