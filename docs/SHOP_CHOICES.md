# What the Shop sells: your choice

**1 January 2027: everything is cheaper and some passes have new names** (the owner: "Lower the cost of all things", "a really cheap 2x training that becomes 4x ... until like 16x", "2x final training and 2x final luck"). The prices and names that count are in `src/shared/Config/ShopConfig.luau` and on the site (`python tools/shop_site.py list` compares them); the ones below are those of December. Training is four passes now, 9, 29, 79 and 149 Robux; the Shop shows the next one.

**29 December 2026: all 24 are on the Roblox site, for sale, with their numbers in the game** (made by `tools/shop_site.py`). The game is private, so nobody can buy yet. To stop selling one: `On = false` on its line and take it off sale on the site.

Tick what you want to keep. Everything below already works in the game, but nothing can be bought until you make it on the Roblox site and its number is in the game (see "How to make one", further down). To take something out of the shop, set `On = false` on its line in `src/shared/Config/ShopConfig.luau`, or just say which.

"Pass" = bought once, kept for ever. "Product" = can be bought again, except the bundles, which are one per player.

## New (1 January 2027): the Olympus Potion

- [ ] **Olympus Potion, 99 Robux, product** (`OlympusPotion`). One of the three clouds of the next rescue is golden and holds a pet rolled with 1,000 times the luck; the same potion Frostfall sells for Snowflakes, but all year. Bought twice, it works for two rescues. It stands on the Shop's first page where the Giant Cash Pack stood (the owner: "Let users buy an olympus potion too instead of having the cash bundle there"); the cash packs keep their own page. It is a random item by Roblox's rules, so nobody is sold one where those are not allowed. Until it is made on the site (`Id = 0`) its button is grey. Click: Monetization > Developer Products > Create.

## New (27 December 2026): the Winter Egg

Three products, for sale only while Frostfall runs, on their own card. They are paid random items by Roblox's rules, and the game does what those rules ask: the true chances stand on the card and behind the ODDS button before the purchase, 100 percent together, and nothing about luck changes them. So they may be made now, and the game's questionnaire on the site must say that it has paid random items.

- [ ] **Winter Egg, 79 Robux, product** (`WinterEgg1`). One egg. Click: Monetization > Developer Products > Create.
- [ ] **3 Winter Eggs, 199 Robux, product** (`WinterEgg3`). Three for the price of two and a half. Click: Monetization > Developer Products > Create.
- [ ] **10 Winter Eggs, 599 Robux, product** (`WinterEgg10`). Ten for the price of seven and a half. Click: Monetization > Developer Products > Create.

## New (23 December 2026)

- [ ] **Release Bundle, 499 Robux, product.** The Angel Capybara, only 1,000 in the whole game and each with its own number, a Big Cash Pack and 2 hours of 2x Training. Why: the only way to get this pet, ever. For collectors and first-week fans; on top of the Shop from day one until the last one is gone. Click: Monetization > Developer Products > Create.
- [ ] **Lucky Wings, 349 Robux, pass.** 2x luck on every flight. Why: luck is on sale in nearly every game like ours, often at several prices. For everybody who hunts rare pets; always in Gamepasses. Click: Monetization > Passes > Create.
- [ ] **Sky Magnet, 199 Robux, pass.** Rings and pickups count from farther away: worked out over 150 flights, about a quarter more rings and 60% more coins. Why: you feel it on the very next flight. Up to the fifth wings a flight pays 10 to 80% more with it, after that only 3 to 5%. For players who keep just missing rings; always in Gamepasses. Click: Monetization > Passes > Create.
- [ ] **2x Bundle, 349 Robux, product.** 2x Money and 2x Wing Power for ever, 448 when bought one by one. Why: a real saving of 22% on the two passes that help every minute. For players who own neither; first card in Gamepasses, and it goes away for someone who owns one of them. Click: Monetization > Developer Products > Create.
- [ ] **Explorer Bundle, 199 Robux, product.** The next pair of wings, a Big Cash Pack and 1 hour of 2x Training. Why: on the second day a player knows what new wings are worth. Offered from the second visit on, in the big turning picture. Click: Monetization > Developer Products > Create.
- [ ] **Giant Cash Pack, 249 Robux, product.** Fifteen Cash Packs in one. Why: the most money for the price. For players saving for wings; always in Boosts, marked "Best value". Click: Monetization > Developer Products > Create.
- [ ] **Party Boost, 149 Robux, product.** 2x Money and 2x Training for everyone on the server for 15 minutes, and everyone reads who gave it. Why: people buy it to be thanked. For friends playing together; always in Boosts. Click: Monetization > Developer Products > Create.
- [ ] **2x Time-Away Bonus, 49 Robux, product.** Doubles the money that came in while the player was gone. Why: a small price at the moment they see the amount. Only in the window for time away, not on the Shop's page. Click: Monetization > Developer Products > Create.

## Changed (same price as before)

- [ ] **VIP, 299 Robux, pass.** 1.5x luck and one more pen space. Why changed: it gave less than passes that cost less. Click: Monetization > Passes > Create.
- [ ] **Starter Bundle, 79 Robux, product.** A Mythic pet, the next pair of wings and a Cash Pack, until the player has the fourth wings (was a Rare pet, the second wings and a luck potion, and gone after about two minutes of play). Why: the cheapest big step in the game. For new players; first in the big turning picture. Click: Monetization > Developer Products > Create.
- [ ] **Cash Pack, 29 Robux, product.** 20K, more in later sections, and now never less than 5 minutes of what the pen earns. Why changed: after half an hour of play it was worth less than a second. Click: Monetization > Developer Products > Create.
- [ ] **Big Cash Pack, 99 Robux, product.** Five Cash Packs, never less than 25 minutes of the pen. Why: cheaper money than the small one. Click: Monetization > Developer Products > Create.

## Unchanged

- [ ] **Always Save All 3, 399 Robux, pass.** All 3 pets on every landing. Why: every landing shows two pets the player could not keep. Click: Monetization > Passes > Create.
- [ ] **2x Money, 249 Robux, pass.** Doubles all money earned. Why: easy to understand, and useful from the first minute to the last. Click: Monetization > Passes > Create.
- [ ] **2x Wing Power, 199 Robux, pass.** Doubles Wing Power from flying and training. Why: the quickest way to longer flights. Click: Monetization > Passes > Create.
- [ ] **Auto-Launch, 149 Robux, pass.** Built on 25 December 2026. A switch on the launch screen: it launches, steers, picks a pet and starts again until the player switches it off. It earns no ring streaks and never a perfect start, so flying by hand still pays more. Click: Monetization > Passes > Create.
- [ ] **Save All 3, 19 Robux, product.** All 3 pets of this one landing. Why: a small price at the most exciting moment. Click: Monetization > Developer Products > Create.
- [ ] **15-Min 2x Training, 49 Robux, product.** Double Wing Power from training for 15 minutes. Why: a cheap try of the pass. Click: Monetization > Developer Products > Create.
- [ ] **15-Min 2x Money, 49 Robux, product.** Double money for 15 minutes. Why: a cheap try of the pass. Click: Monetization > Developer Products > Create.
- [ ] **15-Min 2x Luck, 49 Robux, product.** Twice the luck for 15 minutes. Why: for a last good try before leaving. Click: Monetization > Developer Products > Create.
- [ ] **Server Sky Event, 99 Robux, product.** Event pets and luck for the whole server for 15 minutes. Why: the buyer is the hero of the server. Click: Monetization > Developer Products > Create.

## How to make one on the site

1. Go to create.roblox.com, open Creations and then the game.
2. A product: Monetization > Developer Products > Create developer product. A pass: Monetization > Passes > Create pass.
3. Add a picture (at most 512 x 512, nothing important in the corners, because it is shown as a circle), then type the name, the text and the price. The texts are in `ShopConfig.luau` behind `Desc`. A pass gets its price afterwards, in its own settings.
4. Point at its picture, click the three dots and choose Copy Asset ID. Put that number behind `Id =` on the line with the same name in `ShopConfig.luau`, or send it over.
5. Leave everything on the page Monetization > Shop as Unlisted. What is Listed there can be bought outside the game, where our server cannot check that there are Angel Capybaras left or that a player does not have the bundle already.

The game shows the price from the site, so a price can be changed there at any time.

## The 1,000 Angel Capybaras

The count is real and kept by the server. Every sale takes the next number, all servers see the same count, and the shop shows how many are left. At zero the button says SOLD OUT and no purchase window opens. If two people pay for the last one at the same moment, both get their pet, so a No. 1,001 is possible; nobody pays for nothing. If the count cannot be read, the bundle is not for sale until it can. Please never add more later: "only 1,000" has to stay true. Once it is sold out, also switch the product off on the Roblox site: cheat tools can open a purchase window past the game.

In the pen it earns 250 percent of its owner's best other pet, so it never falls behind what they find themselves, and all other pets there earn 25 percent more beside it ("Everyone's Friend"). The STATS button on its card shows this before the purchase. It cannot be deleted, not even by its owner.

## Left out, and why

- More bag space: the game gives 300 spaces for game money within half an hour.
- More pen space: the pen stops at 10, so a pass would be worth nothing later.
- A Wing Power pack: early it skips half the game, later it is worth almost nothing.
- Countdown timers and "only 3 left today" signs: only true numbers are shown.
- Next idea: buying a pass as a gift for a friend. Tap Simulator REBORN sells every pass that way.

## What other games charge

Looked up on 23 December 2026 in Roblox's own public lists of each game's passes and products.

- Tap Simulator REBORN: Lucky 249, Super Luck 799, Secret Hunter 1,999, starter packs 9 to 99, and a pet of which "only 1,000 will ever exist".
- Pet Simulator 99: Lucky 275, Ultra Lucky 800, VIP 400, Auto Farm 175, starter packs 79, 399 and 799. Its older sister sold a Magnet for 300.
- Bubble Gum Simulator Infinity: Double Luck 199, Double Currency 199, VIP 149, limited pets 249 to 899.
- Steal a Brainrot: 2x Money 299, VIP 375, cash packs 59 to 2,499, luck for the whole server 249 to 2,999.
- Grow a Garden: Horse Shoe Magnet 537, bundles 595 to 699. Adopt Me: single pets 99 to 1,000, VIP 480.
- Roblox on luck and chances: https://create.roblox.com/docs/production/monetization/paid-random-items (read 23 December 2026).
- Roblox on misleading offers: https://about.roblox.com/community-standards (read 23 December 2026). It bans "deceptive, sensational, duplicative, or otherwise misleading content".
