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
- Shop, first page, a wide banner during Frostfall (as TFA-15 and Steal an Egg's limited egg): the egg turns in the middle, the six creatures beside it with their percent below each (secret as a black shape until owned), ODDS button, prices: 1 egg, 3 eggs, 10 eggs. And the first card in Frostfall's own window. No stand of its own in the hub.
- Products `WinterEgg1`, `WinterEgg3`, `WinterEgg10` with `Id = 0` until the owner creates them; suggested 79, 199, 599 Robux.
- The server rolls (one table in EventsConfig, summed and checked by gate0), writes the pets and the receipt in one step, gives once per receipt, keeps room in the bag (a full bag: the pets wait in the Offline box as other gifts do).
- Hatching: the egg falls into the hub beside him, three cracks, light in the colour of the rarity from inside, it bursts, the creature stands there and does its move: 3.5 s, for 3 and 10 eggs a row that opens one after another, a click skips. Its own film, not the landing's reveal.
- The parked window `docs/parked/OddsCard.luau` is the source for the list; it shows only the egg's six lines.
