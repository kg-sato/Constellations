# The Winter Egg (27 December; the owner: "since you kept mentioning the odds section, lets design and add a winter egg once the new monster / pet models are finished")

The first thing in the game that is paid with Robux and rolled by chance, so it follows Roblox's page on paid random items to the letter: the exact chances in percent before the purchase, on the egg's own card, adding up to 100; nothing about luck changes them (no luck pass, potion, friend or event works on the egg, and the card says so); players for whom Roblox forbids such items (`RandomItemsRestricted`) never see it.

## What hatches: six creatures that exist nowhere else
| Id | Name | Rarity | Chance | Plan | Creature | Move / effect |
|---|---|---|---|---|---|---|
| RimeWolf | Rime Wolf | Epic | 45 % | dog | frost wolf with a mane of icicles, blue breath, a scarred brow | howls / ice needles rise round it |
| SnowOwlKnight | Frost Owl | Legendary | 28 % | bird | armoured snow owl, wings like shields of ice, spear beak | mantles, throws its wings open / ring of snow |
| KrampusRam | Krampus Ram | Mythic | 16 % | brute | horned winter demon-ram on two legs, chains of ice, a bell on its belt; grim but not gory | swings its chain / bells of blue fire |
| FrozenHydra | Frozen Hydra | Divine | 8 % | saur | three-headed ice hydra, cracked panes from deep blue to white | the heads breathe one after another / three frost beams |
| BlizzardTitan | Blizzard Titan | Celestial | 2.7 % | brute | giant of glacier blocks floating round a storm heart | lifts both arms, a storm turns round it / blizzard |
| AuroraWyrm | Aurora Wyrm | Secret | 0.3 % | serpent | long dragon of clear ice with the northern lights burning inside, antlers, wing veils | spirals up / the aurora fills the sky |

They come in size Normal and without a modifier, so the six numbers are the whole truth. They can be merged and used like any other. Earnings: like a pet of their rarity from the player's best section, as the other exclusives (Frost Mammoth, Snow Leopard) do it.

## Where and how
- Shop, first page, right under the Release Bundle (the owner, 27 December: "make it so that the limited capybara is on the top"), and the first card in Frostfall's own window. No stand of its own in the hub.
- The card follows Tap Simulator REBORN's Gingerbread Egg (`References/H_Lobby_UI_Lock/TSR-02`; the owner: "Like TSR, highlight the rarest pet to make it standout"). The order for the eye: the Aurora Wyrm, large, alive and alone in a frame of its own with light turning behind it, its name, rarity and percent; the turning egg; the three prices one under the other at the right end (1 egg, 3 eggs, 10 eggs). The five others stand small in a row. Everything in full colour: who pays sees everything that can come out.
- The six percents on this card are the notice Roblox wants before a purchase. There is no second list (the owner: "Odds are already being shown on the shop, no need for a second one"), so none of the six may be missing, cut or too small to read on a phone. The five small ones have no room for their names there: a tap says the name for two seconds in the line above them (not in the star's place: beside the Wyrm's picture and percent it would be a wrong notice).
- At the top the clock "Ends in 20d 4h". The egg and Frostfall end together (the owner: "Event and egg together"), `EventsConfig.Frost.Days` after the start: one number for the card, the event's window, its film and the server.
- Products `WinterEgg1`, `WinterEgg3`, `WinterEgg10` with `Id = 0` until the owner creates them; suggested 79, 199, 599 Robux.
- The server rolls (one table in EventsConfig, summed and checked by gate0), writes the pets and the receipt in one step, gives once per receipt. A full bag takes them all the same, as every pet that was paid for (the game has no box where pets wait).
- Hatching: a place of its own (the owner: "Go to a seperate location to make a whole setting / cutscene location for the eggs"), the top of the highest peak at night, built like the wing films (docs/WING_FILM_TEMPLATE.md) and, since 28 December, in the look of the icy section 8 (docs/FILM_KIT.md): studded plates, steps, a plinth of cubes, that section's own walls and light. He comes up, lays his hand on the egg, it answers three times, the light runs through the ground and up two wings of ice, the northern lights wake, it opens, and the creature stands before the sky with name, rarity and chance. Three eggs: the two others beside it open first. Ten: nine in a half circle, the rarest last in a picture of its own. The Aurora Wyrm is as white and mint as the ice: for it alone the ice goes night blue and violet light stands behind it. A click skips to the last picture. Always whole, however soon the next egg is bought.

## Where each part is (built 27 December)
- The chances: `EventsConfig.WinterEgg` (whole parts of 1,000; `WinterEggAt` rolls, `WinterEggPercent` prints). A change there changes the roll and the card together; the products' texts in `ShopConfig` name the chances too, and `tools/gates/gate0.luau` fails when they do not match.
- The creatures: the last six rows of `PetsConfig.Exclusives`.
- The server: `PetGachaServer.HatchEggs`, called by the three grants in `MonetizationServer` in the same step that writes the receipt; no purchase window when Frostfall is over or where paid random items are not allowed; a receipt that is already paid for always hatches. Checks: `tools/gates/shop_receipts.luau` (the lines "egg:") and `tools/egg_test.py` (real receipts in Play, and the pictures).
- The card: `UI/EggCard.luau`, the same in the Shop and in Frostfall's window. The published game shows it only when all three products have an Id. Its night sky: `WindowEgg` in `UI/WindowScene.luau`.
- The film: `Cine/SetsEgg.luau` on a set of `Cine/Sets` (slot "Egg"), models `tools/art/film_sets_egg.py` (pack `SetEgg`, loaded at the film's door), queued by `Cinematics` as the scene "Eggs". Test: `python tools/film_lab.py <worker> egg1 egg3 egg10` (`egg1_AuroraWyrm` = that creature).
