# The Winter Egg (27 December; the owner: "since you kept mentioning the odds section, lets design and add a winter egg once the new monster / pet models are finished")

The first thing in the game that is paid with Robux and rolled by chance, so it follows Roblox's page on paid random items to the letter: the exact chances in percent before the purchase, on the egg's own card and in a list behind a button with the word ODDS, adding up to 100; nothing about luck changes them (no luck pass, potion, friend or event works on the egg, and the card says so); players for whom Roblox forbids such items (`RandomItemsRestricted`) never see it.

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
- Shop, first page, a wide banner during Frostfall (as TFA-15 and Steal an Egg's limited egg): the egg turns in the middle, the six creatures beside it with their percent below each (all six in full colour, the Secret too: who pays sees everything that can come out; coordinator, 27 December), ODDS button, prices: 1 egg, 3 eggs, 10 eggs. And the first card in Frostfall's own window. No stand of its own in the hub.
- Products `WinterEgg1`, `WinterEgg3`, `WinterEgg10` with `Id = 0` until the owner creates them; suggested 79, 199, 599 Robux.
- The server rolls (one table in EventsConfig, summed and checked by gate0), writes the pets and the receipt in one step, gives once per receipt. A full bag takes them all the same, as every pet that was paid for (the game has no box where pets wait).
- Hatching: the egg falls into the hub beside him, three cracks, light in the colour of the rarity from inside, it bursts, the creature stands there and does its move: 3.5 s, for 3 and 10 eggs a row that opens one after another, a click skips. Its own film, not the landing's reveal.
- The list behind ODDS is made from the parked window `docs/parked/OddsCard.luau`; it shows only the egg's six.

## Where each part is (built 27 December)
- The chances: `EventsConfig.WinterEgg` (whole parts of 1,000; `WinterEggAt` rolls, `WinterEggPercent` prints). A change there changes the roll, the card and the list together; the products' texts in `ShopConfig` name the chances too, and `tools/gates/gate0.luau` fails when they do not match.
- The creatures: the last six rows of `PetsConfig.Exclusives`.
- The server: `PetGachaServer.HatchEggs`, called by the three grants in `MonetizationServer` in the same step that writes the receipt; no purchase window when Frostfall is over or where paid random items are not allowed; a receipt that is already paid for always hatches. Checks: `tools/gates/shop_receipts.luau` (the lines "egg:") and `tools/egg_test.py` (real receipts in Play, and the pictures).
- The card: `UI/EggCard.luau`, the same in the Shop and in Frostfall's window. The published game shows it only when all three products have an Id. The list: `UI/OddsCard.luau`. Their night sky: `WindowEgg` in `UI/WindowScene.luau`.
- The film: `Cine/EggFilm.luau`, queued by `Cinematics` as the scene "Eggs". Test: `python tools/film_lab.py <worker> egg1 egg3 egg10` (`egg1AuroraWyrm` = that creature).
