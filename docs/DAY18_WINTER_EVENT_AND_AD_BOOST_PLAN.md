# Constellation Day 18 plan: the winter event (Frostfall) and the 2x training ad boost (Tailwind)

**Status (2026-12-16): plan only. Nothing in this file is built, run in Studio or play-tested.** Written against commit
`a4dab62`. Every number marked **seed** is a starting value for `tools/playtest_sim.py`, not a tuned value. Web pages
were read on 2026-12-16 through a fetch tool that summarises pages; short quotes are as it returned them. Section 10
lists the sources (R = Roblox, S = Steal An Egg, P and G = other games, L = local notes). Section 1.5 lists what could
not be verified.

Owner: "Begin planning for a winter event that occurs every 30min that brings rewards, a merchant, aswell as unique
limited modifiers" and "Also plan a 2x training multipler for watching ads, similar to steal an egg".

Contents: 0. Read this first | 1. Research | 2. Winter event | 3. Tailwind (2x training) | 4. File by file | 5. Order of
work | 6. Risks | 7. Questions for the owner | 8. Skipped on purpose | 9. How this file was checked | 10. Sources

---

## 0. Read this first

### 0.1 The plan in twelve lines

Winter event:

1. A season ("Winter Skies") runs between two UTC dates in config. Inside it, **Frostfall** starts on every server at
   :00 and :30 UTC and lasts 5 minutes.
2. The HUD's event line counts down to it all season ("FROSTFALL IN 12:34"). At the start: a banner, an aurora sky, snow.
3. A flight **launched** during Frostfall is a frost run. It pays Snowflakes at landing, and each pet it rolls has a
   20 % chance of a winter modifier.
4. Three limited modifiers: Flurry x5, Blizzard x10, Borealis x25 (income). A pet still has one modifier. Size
   multiplies on top.
5. A Frost Gift waits at the merchant's cart once per Frostfall: Snowflakes, a little Stardust, Overdrive charge.
6. The merchant (the Frost Cart, at the old shrine spot west of the spawn) is open 10 minutes per cycle. It sells
   fixed items for Snowflakes: charms that put a winter modifier on a pet you pick, a luck potion, Overdrive charge
   and Tailwind.
7. Snowflakes are earned by playing. They are never sold for Robux, and nothing the cart sells is random.
8. The schedule is computed from the clock by one shared function. No new remote, no broadcast, nothing to sync.

Tailwind:

9. Tailwind = 2x Wing Power from Flap Training (the AFK tick and the flaps) for 5 minutes of training time. More
   Tailwind adds time. It never becomes x4.
10. Four ways to get it: one free a day, a rewarded video ad (13+, where Roblox serves ads; 6 a day), a small Robux
    product, the Frost Cart.
11. The ad reward is the same developer product the shop sells. The existing `ProcessReceipt` grants it, never the ad
    call.
12. Until the game is eligible for ads (2,000 visitors a month and checks on the owner's account), nobody sees an ad
    button and the other three ways carry the feature.

### 0.2 Rules for the builder

- Main checkout only. No worktrees. Never bring Studio to the front. Use `python tools/ship.py` and extend it.
- No new remote: `gate0` counts 15 ("remotes manifest"). New client requests are `HubAction` names.
- Do not touch wing costs, zone pay, ladder values, pet odds by rarity or reveal lengths (`CLAUDE.md` section 2).
- `SpawnPlan`, `CorridorMath` and `RemoteValidator` stay as they are.
- New FX go through `Flight/FXKit` and its `Global` budget. New sounds reuse existing `AudioConfig` keys.
- UI: `UITheme` / `ScreenKit`, Scale-only, `UIValidate` clean, a 20:9 phone in landscape and a 16:9 PC, touch targets
  of 44 px or more, bottom corners clear, no new persistent HUD element.
- Luau rules of `docs/CONTRACTS.md` section 12. Handlers never yield between a check and its write.
- Load the skills `roblox-monetization`, `roblox-networking`, `roblox-gui` and `roblox-analytics` before the matching part.
- Report every check as PASS, FAIL or UNVERIFIED. No scores.

### 0.3 What the code and the platform say that the brief did not

1. A pet has one `MutMod`. The event mutation and the variant are one roll (`LuckMath.RollMutation`). "Stacking with
   variants" would need a save change. This plan keeps one modifier per pet.
2. Major Sky Events already give "+luck and a 20 % event mutation" (`EventsConfig.Major`: 180 s every 15 to 30
   minutes). Frostfall must not be a fourth copy. Its own parts are the fixed clock, Snowflakes and the cart. It adds
   no luck.
3. The economy is frozen until the pre-launch balance pass, and the sim's average player buys wings 9 at about 60
   minutes (`WingsConfig` comment). Every number here is a seed, and the sim is the gate.
4. The game cannot show ads at launch. Eligibility needs an average of 2,000 unique visitors a month, an approved
   Maturity & Compliance Questionnaire, and 2-step verification plus a verified ID on the owner's account (R1, R8).
   No Studio test mode was found (R14).
5. Players under 13 and players in blocked regions never get rewarded ads (`AdAvailabilityResult.PlayerIneligible`,
   R3; Roblox policy since 2026-05-04, R9). About a third of age-checked daily users are under 13
   (`roblox-player-psychology`). An ad-only boost would shut them out.
6. Roblox's reward rules (R1): a developer product "which would normally be available to purchase with Robux inside
   an in-game shop", not random, not Robux, not inflating a currency, granted right after the ad.
7. The reward arrives as a receipt with `receiptInfo.ProductPurchaseChannel == Enum.ProductPurchaseChannel.AdReward`
   (R2, R5). `MonetizationServer` already has the one idempotent `ProcessReceipt`. Granting after
   `ShowRewardedVideoAdAsync` returns as well would pay twice.
8. Wing Power adds luck (`LuckMath.WingPowerLuck`), so anything that speeds Wing Power moves odds a little: twice the
   Wing Power is +0.036 luck. Day 14 raised this for the 2x Wing Power pass (`RandomLuck = false`). Still open: Q7.
9. The Training Shrine left the hub on Day 15. Its spot, the mirror of the Wing Shop at (-28, 2, -26), is free, and a
   walkway already runs there (`WorldBuilder/Hub.luau`, "west (Day 15, the shrine is gone)").
10. `vfx_snowflake` and a snow layer exist (`FXKit` `T.snow`, `CorridorVFXClient`). The event's snow needs no new
    particle art.
11. Trails are only a saved flag (`data.Trails`). Nothing draws a chosen trail. A "limited trail" is not a cheap
    reward, so it is not in this plan.
12. Analytics limits: 100 custom event names and 10 economy currencies per game. `src` uses 18 names and 2 currencies.
    This plan adds 16 names and 1 currency.
13. Roblox announced pre-roll ads on 2026-12-14 (R11): short video ads while a free game loads, phones first, no
    opt-out, creators get 70 %. Not part of this plan, but it changes the first seconds of a session (risk 13).

### 0.4 Decisions made by the planner

| # | Decision | One reason |
|---|---|---|
| W1 | Fixed clock: :00 and :30 UTC, the same on every server. | Players can learn it and tell friends. No cross-server messages. Steal An Egg's snowstorm is reported to run the same way. |
| W2 | 5 minutes active, cart open 10. | 6 to 12 frost runs fit. Time is left to shop after the last landing. |
| W3 | "Launched during Frostfall" decides, not "landed". | A launch at 4:59 still counts. One server stamp. |
| W4 | Frostfall adds no luck. | Major events and Surge already do, and luck is the paid-random surface. |
| W5 | One modifier per pet. Roll order: Major event, then winter, then variants. | No save change. A bought Server Sky Event keeps its 20 %. |
| W6 | Winter modifiers sit inside today's range (x5, x10, x25; today's top is x30). | Limited should mean rare and good-looking, not a power gap that late joiners can never close. |
| W7 | Snowflakes: a third currency, earned only. | An event currency leaves the wing ladder's Stardust alone. |
| W8 | The cart sells only fixed, visible items. Charms are the sure way to a limited modifier. | No loot box, no paid-random question, and bad luck has a ceiling. |
| W9 | The gift and the cart are in the world, not on the HUD. | HUD rule: at most 5 persistent elements. Players meet at the cart. |
| W10 | The schedule is a shared function of the clock. | Late joiners, restarts and all servers agree with zero messages. |
| T1 | Tailwind time runs only while training. | The player gets all 5 minutes they watched an ad for. |
| T2 | One developer product for the ad and for Robux. | It is Roblox's rule, and it is the fallback. |
| T3 | Everyone gets one free Tailwind a day. | Under 13, blocked regions, and the months before the game is eligible. |
| T4 | Ads are offered only on the training screen and the shop card. Never a pop-up, never in flight. | Opt-in at the moment of need. |
| T5 | The ad request is the HubAction `WatchAd` in `MonetizationServer`. | That module owns `ProcessReceipt` and `PromptPurchase`. |

---

## 1. Research

### 1.1 Roblox rewarded video ads (late 2026)

| Topic | What Roblox says | Source |
|---|---|---|
| Format | A full-screen video of 6 to 30 seconds. The player chooses to watch. The reward comes after a full view. | R1 |
| API, client | `AdService:GetAdAvailabilityNowAsync(Enum.AdFormat.RewardedVideo)` returns a table. `result.AdAvailabilityResult == Enum.AdAvailabilityResult.IsAvailable` means an ad can play. "The IsAvailable result is only good for a single ad play." Call it close to the moment the ad would show. | R1, R2 |
| API, server | `AdService:CreateAdRewardFromDevProductId(productId)`, then `AdService:ShowRewardedVideoAdAsync(player, reward, placementId?)`. It yields and returns an `Enum.ShowAdResult`. | R1, R2 |
| How the reward is granted | Through `MarketplaceService.ProcessReceipt` for that developer product. The receipt's `ProductPurchaseChannel` is `Enum.ProductPurchaseChannel.AdReward`: "rewarded to the user when they watched a video ad to completion". | R1, R2, R5 |
| Availability results | `IsAvailable`, `DeviceIneligible`, `ExperienceIneligible`, `InternalError`, `NoFill` ("You might have hit the ad frequency limit"), `PlayerIneligible` ("might be under 13 or located in a blocked region"), `PublisherIneligible`. | R3 |
| Show results | `ShowCompleted`, `AdNotReady`, `AdAlreadyShowing`, `InternalError`, `ShowInterrupted` ("should not receive a reward"), `InsufficientMemory`. | R4 |
| Who sees ads | 13 and older, in supported markets (the markets are not listed). Since 2026-05-04 rewarded formats are prohibited for under 13, and so is any rewarded ad that is not Roblox's own format. | R3, R8, R9 |
| Devices | Phones and tablets at the start (2025-07), Windows PC since 2025-08-26, consoles planned. Not re-checked for late 2026. | R7 |
| Game eligibility | Public and unrestricted. An average of at least 2,000 unique visitors a month. A Maturity and Compliance (or Content Rating) Questionnaire approved by Roblox. No free-form user creation, strong language, romance or private social hangouts. | R1, R8 |
| Creator eligibility | 13+, in good standing, 2-step verification on, ID verified. | R1, R8 |
| Setup | Creator Hub: Monetization > Ads > Settings > Rewarded Video > "Serving enabled", then pick the reward developer product (it must belong to this universe). Each placement gets an id to pass to `ShowRewardedVideoAdAsync`. R8 also names a checkbox in Studio's Game Settings > Monetization. | R1, R8 |
| Reward rules | A developer product "which would normally be available to purchase with Robux inside an in-game shop". Not Robux. "Not be a randomized item." "Not inflate currency or unbalance the game's economy." Issued "immediately after the rewarded video ad has finished playing". | R1 |
| Placement rules | A clear user action starts the ad. The reward and the task are disclosed before each ad. No ad as a progress gate. The offer must not take over the screen or hide avatar motion. No "free Robux" style rewards. Keep the character safe while the ad plays. | R1 |
| Frequency | Roblox publishes no cap; `NoFill` hints at one. Its playbook asks whether the game's own cap allows at least 2 to 3 prompts a session (or the same per day), and gives targets: opt-in 10 to 20 % or more, 2 to 4 or more ads per viewer per day, 0.5 or more impressions per DAU. | R3, R6 |
| Reward example | Roblox's own example of a good prompt: a shop prompt to watch an ad for 2x egg growth for 5 minutes. Its advice: consumable, repeatable rewards (boosts, currency, extra lives). | R6 |
| Likely purchasers | Setting "Exclude your most likely purchasers from Rewarded Video Ads". Recommended only when the reward can also be bought. | R1 |
| Money | Earnings = EPM x impressions / 1,000. Roblox gives no EPM. The creator's share is 70 % (R11 gives it for pre-roll ads and says Rewarded Video has the same). Two developers reported EPM of R$410 and R$469 in December 2025 and a third about R$300 in January 2026: 0.3 to 0.5 Robux a view. Roblox expected rewarded video to be up to 3 % of a game's earnings in the first months. | R1, R7, R8 replies, R11 |
| Testing | No Studio test mode was found. In 2025 a form gave test universes unpaid test ads. A request of 2026-04 for fake ads in Studio has no answer. Experiments can show a placement to a share of players first. | R7, R10, R14 |
| Known trouble | One live game got `ExperienceIneligible` for everyone while the Creator Hub said eligible; switching "Serving enabled" off and on fixed it. Resubmitting the questionnaire pauses eligibility during review. | R13, R8 |

### 1.2 Steal An Egg

| Finding | Evidence | Status |
|---|---|---|
| The game: universe 10563114921, 418,215 playing and 13.3 B visits on 2026-12-16. | S3 | verified (Roblox API) |
| It has ad-only developer products, all not for sale: `[AD] RVB Control` ("No reward assignment - hides the RV Billboard", 2026-09-04), `[AD] 2x Cash Reward` ("2X your current earnings/second for (30) seconds", 2026-09-04), `[AD] 4x Cash Reward` (same text, 2026-09-04), `[AD] 2x Egg Growth (5 Min)` (2026-09-23), `[AD] HUD Reward` (no text, 2026-11-20). | S1, S7 | verified (Roblox API) |
| So: ads are offered from a billboard in the world (with a control group that hides it) and from a HUD button, and the rewards are timed x2 boosts of 30 seconds to 5 minutes. | reading of the product names | inference |
| Roblox's playbook example (watch an ad for 2x egg growth for 5 minutes) matches that product. | R6 | the game is not named there |
| A 2x **treadmill (training)** boost exists as an item: "2x Treadmill Booster", 5, 10 or 30 minutes, from event shops and a boss chest. More boosters add time, they do not multiply. | S6, S4 | fan wiki, not verified |
| An ad that gives the 2x treadmill boost. | - | **not found** (1.5) |
| Paid x2 products beside it: "DOUBLE Your SPEED x512 > x1K" for 489 R$ (a 12-step ladder that starts at 3 R$), the x2 Growth pass 467 R$, the x2 Money pass 299 R$, timed "Speed 5 Minutes / 30 Minutes / 1 Hour / 4 Hours" for 90 / 120 / 250 / 499 R$. | S1, L1 | verified |
| Snowstorm: every 30 minutes at :00 and :30, 5 minutes long. Snow covers the map, a timer stands on a machine in the world, and the storm opens event content (bunkers, a boss). | S4 | fan guide of 2026-12-09, not verified |
| Event merchants with event currencies and fixed prices: Gunner's Workbench (Scrap: a "Wanted" mutation 200, one-time skins 600 and 1,200) and Flint (Candy Canes: the Candycane mutation, x3 income, applied for sure, 3,000). A Christmas egg costs 1,500 Cursed Bells; a grand pet comes at 500,000 bells earned in total. | S4, S5 | fan guides, not verified |
| A wandering dealer: "Slick Rick comes and goes whenever he pleases" (event of 2026-11-14). Weekly events start on Saturdays at 15:00 UTC. Winter: "A Strange Chill" 12-05, "Wrath of Krampus" 12-12 to 12-16, part 2 on 12-19. | S2 | verified (Roblox events API) |
| An event countdown at the top centre of the HUD ("WRATH OF KRAMPUS 05:14"). | L1 (`shop_0_full_screen.jpg`) | seen in the owner's frame |

### 1.3 Two other simulators

| Game | Event loop | Merchant | Limited things | Source |
|---|---|---|---|---|
| Pet Simulator 99, Christmas RNG (2026-12-12) | Roll an event egg. Every roll pays the event currency (RNG Coins). Weather moves to a new zone every 10 minutes (2x roll speed, 3x coins, 3x golden and rainbow, 3x shiny). A Mega Chest drops into the hub every 5 minutes for the whole server. | The Dice Merchant sells timed luck dice for the event currency (+100 % for 1 minute, +150 % for 5 minutes, one-roll dice). A Pet Merchant buys spare pets. | Event-only Huge and Titanic pets with printed odds (1 in 26 M to 1 in 200 B) and serial numbers. Leaderboard prizes. | P1 (the developer's own post) |
| Grow a Garden | Weather starts at random for the whole server (Night and Meteor Shower run 10 minutes; some come hourly) and puts mutations on crops: Wet x2, Chilled x2, Moonlit x2, Shocked x100, Celestial x120. Admins start special weather before updates. | Traveling merchants are reported to appear by the seed shop about every 4 hours and to stay 30 minutes, with rotating stock. | Event-only seeds, pets and mutations each week, claimed while online. | G1 (guide, 2026-04-03); merchant timing from search summaries only (G2); L2 |

### 1.4 What we take, and what we do not

Take:

1. A fixed half-hour clock that everyone can learn (Steal An Egg).
2. A server-wide gift at a known place (Pet Simulator 99's Mega Chest).
3. An event currency and a merchant with fixed prices, who also sells a modifier you apply yourself (Steal An Egg's
   Candycane).
4. Weather that adds a modifier roll on top of the normal loop (Grow a Garden).
5. A countdown that is always on the HUD (Steal An Egg).
6. Timed x2 boosts as the ad reward; more boosts add time (Roblox's playbook; Steal An Egg).

Not taken: loot boxes for Robux, event currency for Robux, paying for missed days, spend leaderboards.

### 1.5 Not verified

1. How Steal An Egg's ad button looks, where it sits, its cooldown, its daily cap and whether its boosts stack. No
   video or wiki page that shows it was found, and the owner's frames show the shop, not an ad prompt. The plan
   follows Roblox's rules and playbook, not a copy of that screen.
2. Whether Steal An Egg gives a 2x treadmill boost for an ad. Its product list has ad products for cash and egg
   growth only; `[AD] HUD Reward` has no description.
3. Steal An Egg's ad products are not for sale. That does not match the letter of Roblox's rule (R1). Whether Roblox
   accepts it is unknown. This plan sells the product.
4. Which markets and devices can see rewarded ads in late 2026.
5. Any way to test a real ad in Studio or before the game is eligible.
6. Roblox's own frequency limit behind `NoFill`.
7. What `receiptInfo.CurrencySpent` holds for an ad receipt, and whether `ProductPurchaseChannel` is always present.
   The `MarketplaceService` page read today does not list the receipt's fields.
8. EPM for this game. The R$300 to R$469 are forum posts by three developers.
9. The vault note "Ads and Rewarded Video" (October 2026) says the docs recommend rewards worth 3 to 10 Robux. The
   docs page read today has no such line.
10. Every Steal An Egg detail marked "fan guide", and Grow a Garden's merchant timing.
11. The platform facts about Experience Events in 2.12 come from a vault note of October 2026 and were not re-read.
12. Nothing in sections 2 to 5 has been built, simulated or looked at in the game.

---

## 2. The winter event

### 2.1 Cycle and timing (`EventsConfig.Winter`)

| Name | Value (seed) | Meaning |
|---|---|---|
| `Id` | "Winter2026" | The season id. Saved winter fields belong to one id. |
| `StartUnix`, `EndUnix` | set by the owner (Q1); 0 = off | The season, in UTC. Outside it nothing winter happens. |
| `CycleSeconds`, `OffsetSeconds` | 1800, 0 | Frostfall starts whenever UTC time is a multiple of 30 minutes: :00 and :30 everywhere. |
| `ActiveSeconds` | 300 | Frostfall itself: frost runs, snow, sky, the gift. |
| `MerchantSeconds` | 600 | The Frost Cart is open this long from each start. |
| `WarnSeconds` | 60 | One minute before, the HUD line turns ice blue and a chime plays. |
| `ModifierRollChance` | 0.20 | Chance per rolled pet on a frost run (the same as `EventsConfig.ModifierRollChance`). |

One shared function. The server calls it with `os.time()`, every client with `workspace:GetServerTimeNow()`
(`HUDController.updateEvents` already compares the two clocks).

```lua
-- Day 18: where the half-hour winter cycle stands at a UTC time. Cycle is the id every claim and limit is saved against.
function EventsConfig.WinterState(now: number): { Live: boolean, Cycle: number, Active: boolean, Shop: boolean,
	StartsAt: number, EndsAt: number, ShopEndsAt: number, NextAt: number }
```

- `Live` = inside the season. `Cycle = floor((now - OffsetSeconds) / CycleSeconds)`. `StartsAt = Cycle * CycleSeconds
  + OffsetSeconds`. `Active` = `Live` and `now < StartsAt + ActiveSeconds`. `Shop` = `Live` and `now < StartsAt +
  MerchantSeconds`. `NextAt = StartsAt + CycleSeconds`.
- Studio only (`RunService:IsStudio()`): the workspace attribute `WinterClockOffset` (seconds, set by the server, so
  clients read the same value) is added to `now`. `tools/winter_probe.py` uses it to start a Frostfall in 10 seconds.

Draft config (all seeds):

```lua
EventsConfig.Winter = {
	Id = "Winter2026", Name = "FROSTFALL", Color = Color3.fromRGB(150, 220, 255),
	StartUnix = 0, EndUnix = 0, -- the season, UTC; 0 = off (the owner sets both)
	CycleSeconds = 1800, OffsetSeconds = 0, ActiveSeconds = 300, MerchantSeconds = 600, WarnSeconds = 60,
	ModifierRollChance = 0.20,
	Modifiers = { { Id = "Borealis", Weight = 5 }, { Id = "Blizzard", Weight = 25 }, { Id = "Flurry", Weight = 70 } },
	Snow = { PerRun = 10, PerClaim = 1, MaxClaimBonus = 10, MaxPerCycle = 150 },
	Gift = { Snowflakes = 25, BaseStardust = 60, PenMinutes = 1, OverdrivePct = 5 },
	-- in stock when (Cycle - (Phase or 0)) % (Every or 1) == 0; PerVisit resets each cycle
	Stock = {
		{ Id = "FlurryCharm", Name = "Flurry Charm", Kind = "Charm", Mod = "Flurry", Price = 150, PerVisit = 1 },
		{ Id = "Tailwind", Name = "Tailwind", Kind = "Tailwind", Price = 40, PerVisit = 2 },
		{ Id = "SnowGlobe", Name = "Snow Globe", Kind = "Potion", Minutes = 5, Price = 60, PerVisit = 1, Every = 2, Phase = 0 },
		{ Id = "HotCocoa", Name = "Hot Cocoa", Kind = "Overdrive", Pct = 50, Price = 50, PerVisit = 1, Every = 2, Phase = 1 },
		{ Id = "BlizzardCharm", Name = "Blizzard Charm", Kind = "Charm", Mod = "Blizzard", Price = 600, PerVisit = 1, Every = 4 },
		{ Id = "BorealisCharm", Name = "Borealis Charm", Kind = "Charm", Mod = "Borealis", Price = 4000, PerSeason = 1 },
	},
}
```

Uptime: 5 of 30 minutes (16.7 %). Major Sky Events are up about 11.8 % of the time.
A frost run loop takes 25 to 46 s (pad 4.5, flight 7.5 to 23.7, wake reveal 9 to 14 for most rolls, return 3.5). So 6 frost runs
(section 12) to 12 (section 1) fit into one Frostfall.

### 2.2 What the player sees

| When | Hub | Flight | HUD and sound |
|---|---|---|---|
| All season | The Frost Cart stands west of the spawn, shutters down. Its sign: "FROST CART / Opens in 12:34". | - | Event line: "FROSTFALL IN 12:34" (white). No new HUD element. |
| 1 minute before | The cart's lantern blinks. | - | The line turns ice blue. One soft chime (`Notify`). |
| 0:00 | The sky swaps to the winter sky (aurora over snow cloud). Snow falls. The cart opens and the Frost Yeti waves. A Frost Gift box drops beside it for each player who has not claimed this cycle. | Snow in the corridor. Star Rings glint ice blue. | Banner (`LuckBanner`): "WINTER EVENT FOR EVERYONE! / FROSTFALL / SNOWFLAKES  \|  x5 - x25 PETS / 5:00 LEFT!". Line: "FROSTFALL 4:57". |
| 0:00 to 5:00 | Players claim the gift at the cart and shop. | Every launch is a frost run. The reveal summary adds "+18 Snowflakes". A pet with a winter modifier shows its word and a snowflake mark. | Tap the line to teleport to the cart. |
| 5:00 | Sky and snow fade back over 3 s. Unclaimed gifts melt. | Runs already in the air still count. | Line: "FROST CART 4:59" (the cart's time left). |
| 10:00 | The cart closes. | - | Line: "FROSTFALL IN 19:59". |
| Last 7 days | The sign adds "LEAVES IN 3 DAYS". | - | - |
| After the season | The cart is gone (the server parks the model). | - | The line is as it was before Day 18. |

Reduced Motion or Fewer Effects: no falling snow and no sky flash. The banner, the line and the rewards stay.

### 2.3 How it fits with what already runs

| System | Rule |
|---|---|
| Surge (60 s every 180 s) | Unchanged, in parallel. A frost run that lands in the Surge zone gets both: Surge's luck and x2 Stardust, and Frostfall's Snowflakes and modifier roll. Snowflakes are not doubled. |
| Major Sky Events (natural) | `EventServer` starts none from 180 s (`MajorDurationSeconds`) before a Frostfall until it ends. The Major waits; its timer is checked each second as today. So the two normally never overlap, and each has its own sky. |
| Server Sky Event product (15 minutes, stacks to 2 hours) | It can overlap. Then the Major event's sky stays (the buyer paid for it), snow still falls, and the roll order is Major (20 %), then winter (20 % of the rest: 16 %), then variants. The bought event's chance is never cut. |
| Overdrive, potions, daily luck, Salute, personal boosts | Unchanged. Frostfall adds no luck, so the luck cap (10) is no closer. |
| Pity, rare-drop banners, auto-delete | Unchanged. They read the rarity. The modifier only changes the "1 in N". |
| FTUE | While the tutorial still hides HUD chrome (`TutorialClient` through `HUDController.SetChromeHidden`), a new player gets the snow and the sky only: no banner, no cart prompt, no Snowflake row on the summary. Frost runs still pay in the background. |
| Flap Training | Unchanged. The cart sells Tailwind (section 3). |
| Playtime gift pets (`RollGift`) | They roll a winter modifier only if Frostfall is active at that second. |

### 2.4 Rewards

Snowflakes (seeds; the server pays all of them):

| Source | Pay | Limits |
|---|---|---|
| Frost run landing | 10, plus 1 per Star Ring or pickup flown through (at most +10) | Only "paid" landings (the existing farm guard: a plausible flight time, at least `MIN_PAID_FRAC` of the reach, one per 8 s). At most 150 per cycle. |
| Frost Gift | 25, plus Stardust `EventsConfig.Gift({ BaseStardust = 60, PenMinutes = 1 }, ...)` and +5 Overdrive charge | Once per cycle, at the cart, in the hub. After the first gift ever, each gift needs one landed flight since the last one. |

- A player who flies the whole Frostfall earns 155 to 175 Snowflakes. One who flies three runs and takes the gift earns
  about 70. Planning value: 150 per attended Frostfall.
- A frost run also gives the 20 % winter modifier roll per pet (2.5). Nothing else changes: the same Stardust, the
  same Wing Power, the same rarity odds.
- Stardust added by the event: the gift only. It is the 1 h Island Chest's base with 1 pen-minute instead of 3. Two
  gifts an hour are 2 pen-minutes; the playtime row pays about 12 pen-minutes in an hour.

### 2.5 The limited modifiers

| Id and name | Income | Flying-pet stats | Shown "1 in N" x | Share of winter rolls | Chance per pet on a frost run | Colour (seed) | Look |
|---|---|---|---|---|---|---|---|
| `Flurry` | x5 | x1.4 | x4 | 70 % | 14 % | 205, 220, 255 | Matt blue-white glaze, white outline, slow snowflakes falling round the pet. |
| `Blizzard` | x10 | x1.7 | x7 | 25 % | 5 % | 70, 160, 255 | Clear blue ice (Glass), pale outline, fast snow blowing sideways. |
| `Borealis` | x25 | x2.1 | x10 | 5 % | 1 % | 80, 255, 190 | Bright mint body whose glow slides from green through cyan to violet and back; ribbons of light rising. |

Where they sit among today's modifiers, by income: Golden 3, Emerald 4, **Flurry 5**, Ruby 6, Solar 6, Diamond 8,
**Blizzard 10**, Rainbow 12, Storm 12, **Borealis 25**, Midnight 30, Eclipse 30.

Rules:

1. **One modifier per pet**, as today (`MutMod`). A pet is winter, or sky event, or a variant, or plain.
2. **Roll order.** The Major event's mutation (20 % while one runs), else the winter roll (20 % on a frost run, then
   which one by weight), else the variants, else none. The winter roll draws from the `Random` only on a frost run, so
   normal runs roll exactly as before.

```lua
function LuckMath.RollMutation(rng: Random, activeEvent: string?, frost: boolean?): string
	if activeEvent and PetsConfig.Mutations[activeEvent] and rng:NextNumber() < EventsConfig.ModifierRollChance then
		return activeEvent
	end
	if frost and rng:NextNumber() < EventsConfig.Winter.ModifierRollChance then
		return pickWinter(rng) -- by EventsConfig.Winter.Modifiers weights
	end
	-- the variants, as today
end
```

3. **Size multiplies**, as today. A Colossal Borealis earns 15 x 25 = 375 times a Normal plain pet of its kind. The
   size roll is independent.
4. **Merging** keeps the modifier (three matching pets with the same modifier; today's rule).
5. **True chances.** The Odds screen prints these, and `gate0` checks that each column sums to 1.

| | Normal run | Frost run | Frost run during a Major event |
|---|---|---|---|
| Major event mutation | 0 (20 % during a Major) | 0 | 20 % |
| Flurry / Blizzard / Borealis | 0 | 14 % / 5 % / 1 % | 11.2 % / 4 % / 0.8 % |
| Variants (Golden to Midnight), together | 31.6 % | 25.28 % | 20.22 % |
| None | 68.4 % | 54.72 % | 43.78 % |

6. **Shown "1 in N"** (`LuckMath.ShownOneIn`; the owner's Day 16 and 17 rule: rarity x size x modifier). A Common
   Normal Flurry of section 1 shows "1 in 20". A Secret Colossal Borealis shows "1 in 1B". The true N stays on the
   saved pet and decides the banners, as today.
7. **Limited** means:
   - rolled only on frost runs, inside the season;
   - sold as charms only while the cart is open, inside the season;
   - after `EndUnix`, neither. The three rows stay in `PetsConfig.Mutations` for ever, so saved pets keep their name,
     look and income. (A removed row would only hide the modifier: `readablePets` shows an unknown one as None. It
     would never delete a pet.)
   - A later winter may bring them back or add new ones. That is the owner's call then.
8. **Names.** No pet, section, rarity, size or modifier uses "Flurry", "Blizzard" or "Borealis" (searched `src` and
   `docs`, the Day 17 roster included). "Aurora", "Frost", "Snow", "Glacier" and "Crystal" are taken by pets.
9. **Reading without colour** (GDD 6C). Every winter modifier word carries the snowflake icon in front of it: reveal
   card, pet card, pen sign, banner. Rows with `Limited = "Winter"` get it.

Expected income of one rolled pet from its modifier, against today's 2.37 (variants only): frost run 3.35 (+41 %).
For comparison: Solar 3.10 (+31 %), Storm 4.30 (+81 %), Eclipse 7.90 (+233 %). With flights spread evenly over time,
Frostfall adds about +6.8 % and the three Major events together about +9.2 %. Players will bunch their flights into
Frostfall, so the sim must measure it (2.7).

### 2.6 The merchant: the Frost Cart

- **Who:** a Frost Yeti (the existing `Assets.Pets.FrostYeti`, at Colossal scale, with a scarf) behind a sled cart. No
  new character.
- **Where:** `WorldConfig.Hub.WinterCart = Vector3.new(-28, 2, -34)` (seed). That is the old shrine side, the mirror of
  the Wing Shop, 8 studs north of the walkway that runs there, facing +Z toward it. `gate0` must check it is clear of
  the plots, the runway, the plaza planters and the walkway, and `zfight_scan` must pass after the rebuild.
- **When:** open while `WinterState.Shop` (10 minutes from each Frostfall start). Closed otherwise, with the countdown.
- **Currency:** Snowflakes only.
- **Buying:** in the hub, within `StationRadius` (14) of the cart (the Wing Shop's rule). The cart's prompt opens the
  window. The HUD line teleports there.

Stock (seeds). "Per visit" limits reset each cycle. The stock is the same on every server.

| Item | What it does | Price | Limit | In stock |
|---|---|---|---|---|
| Flurry Charm | Puts Flurry on one pet you pick. | 150 | 1 per visit | every visit |
| Tailwind | +5 minutes of 2x training (section 3). | 40 | 2 per visit | every visit |
| Snow Globe | +5 minutes of the +100 % luck potion (adds to `PotionLuckExpiresUnix`). | 60 | 1 per visit | every second visit (:00) |
| Hot Cocoa | +50 Overdrive charge. | 50 | 1 per visit | the other visits (:30) |
| Blizzard Charm | Puts Blizzard on one pet you pick. | 600 | 1 per visit | every 4th visit: every 2 hours, at even UTC hours |
| Borealis Charm | Puts Borealis on one pet you pick. | 4,000 | 1 per season | every visit; shown as the season goal with a progress bar |

Charm rules:

1. The pet must be yours and of a known species. It may be in the bag, in the pen or equipped. Locked pets are
   allowed (a charm only improves a pet).
2. It must have no modifier, or one with a lower income multiplier than the charm's. The confirm card shows the swap
   ("GOLDEN x3 > FLURRY x5") and the pen income before and after. An equal or stronger modifier is refused.
3. A charm changes `MutMod` only. Size, rarity and the saved "1 in N" stay.
4. The window shows "RARE STOCK IN 1:23:00" for the Blizzard Charm, so players can plan for it.

Items that would do nothing are refused before the spend: Hot Cocoa at 100 charge, Snow Globe at the luck cap,
Tailwind at a full bank.

Pacing at 150 Snowflakes per attended Frostfall:

- a Flurry Charm per visit; a Blizzard Charm every 4 visits; the Borealis Charm after about 27 visits;
- charms for a whole pen and the flying pet (11 pets): 1,650 + 6,600 + 4,000 = 12,250 Snowflakes. That is about 82
  attended Frostfalls, or roughly an hour a day over a six-week season. Better pets found later need new charms, so
  the sink does not end;
- one visit's consumables (2 Tailwind and a Snow Globe or Hot Cocoa) cost 130 to 140, the Flurry Charm 150. Together
  that is more than one Frostfall earns, so the player chooses.

End of season: at the first load after `EndUnix`, leftover Snowflakes turn into Stardust (1 Snowflake = 1 second of
the pen's income, at most 30 minutes) with one toast, and the winter fields reset. No currency disappears silently.

### 2.7 Economy check

| Currency | New source | New sink |
|---|---|---|
| Snowflakes | frost runs (at most 150 a cycle), the gift (25 a cycle) | the cart; the end-of-season exchange |
| Stardust | the gift (small); stronger pets (modifier rolls and charms) raise pen income | none |
| Wing Power | Tailwind (section 3) | none |
| Overdrive | gift +5, Hot Cocoa +50 | - |
| Luck | Snow Globe: 5 potion minutes every second visit | - |

What must be measured before any number is called final (`tools/playtest_sim.py`; skills casual, average and keen; 60
and 180 minutes; 30 players; event on against event off):

1. The median time to each wing tier moves by no more than 12 % (the Day 13 tolerance). If it moves more, lower
   `ModifierRollChance` first, then the three multipliers.
2. No new wall (240 s with no buy, section or goal) and no new skip.
3. Snowflakes per attended cycle by skill: target 70 (casual) to 160 (keen).
4. The share of pen income that comes from winter pets after 3 hours: reported, no target yet.

The sim needs two new knobs for this: `frost` (the share of Frostfalls a skill attends) and a charm rule (buy the best
charm the player can pay for, for the best pet).

Why the seeds are thought to be safe (reasoning, not measurement):

- the gift pays less Stardust than the 1 h chest;
- the top winter modifier is under today's top, and a frost run's roll is weaker than a Zeus Storm's;
- charms are capped by Snowflakes; in the first hour (two Frostfalls) that is one or two Flurry Charms, on pets that
  are replaced within minutes;
- nothing here is sold for Robux.

### 2.8 Save data, attributes, snapshot

New fields in `ProfileTemplate`. They are flat, so `sanitize` checks their types as it does today.

| Field | Default | Meaning |
|---|---|---|
| `Snowflakes` | 0 | The event currency. |
| `WinterSeason` | "" | The season id the fields below belong to. On load, another id or a finished season exchanges the leftovers and resets them. |
| `WinterGiftCycle` | 0 | Cycle of the last Frost Gift. |
| `WinterGiftFlights` | 0 | `TotalFlights` at that claim. The next gift needs a higher number. |
| `WinterSnowCycle`, `WinterSnowEarned` | 0, 0 | Snowflakes from frost runs in that cycle (the 150 cap). |
| `WinterBuyCycle` | 0 | The cycle the per-visit counts belong to. |
| `WinterBought` | {} | [item id] = bought this visit. |
| `WinterSeasonBought` | {} | [item id] = bought this season. |

- `MAP_FIELDS` += `WinterBought`, `WinterSeasonBought`.
- Pets: no new field. `MutMod` takes "Flurry", "Blizzard", "Borealis".
- Snapshot keys += `Snowflakes`, `WinterGiftCycle`, `WinterGiftFlights`, `WinterBuyCycle`, `WinterBought`,
  `WinterSeasonBought`.
- Player attribute += `Snowflakes` (`DATA_ATTRIBUTES`).
- `ProfileManager.AddSnowflakes(player, n, sku)` and `SpendSnowflakes(player, n, sku)`: copies of the Stardust pair
  (attribute, snapshot, economy log with the currency "Snowflakes").
- Workspace attribute `WinterClockOffset` (Studio only). Cart model attribute `Station = "WinterCart"`.
- No schema bump. Every field has a default, and `reconcile` fills old saves.

### 2.9 Remotes and actions

No new remote: 15 stay. The schedule needs no message, because both sides compute it.

| Name | Shape |
|---|---|
| `HubAction("ClaimWinterGift")` | Payload nil. Result `{ Snowflakes, Stardust, OverdrivePct, Cycle }`. Reasons: "Frostfall is not on", "Already claimed", "Go to the Frost Cart", "Fly once to earn the next gift". |
| `HubAction("BuyWinter", { Item: string, Uid: string? })` | `Uid` for charms. Result `{ Item, Left, Snowflakes, Uid?, MutMod? }`. Reasons: "The Frost Cart is closed", "Not in stock this visit", "Sold out for this visit", "Not enough Snowflakes" (with `Cost`), "Go to the Frost Cart", "Pick a pet", "That pet's modifier is already as strong", "Boost is full", "Overdrive is already full", "Luck is already at its cap". |
| `HubAction("TeleportTo", { Station = "WinterCart" })` | The existing action with one more station. |
| `PetDropReveal` rewards table | += `Snowflakes: number` (0 on a normal run). `Boosts` += `{ Text = "FROST RUN", Kind = "Sky", Icon = "icon_snowflake" }`. |
| `RolledPet.MutMod` | May be a winter id. `Chance` and `OneIn` include the winter roll. |
| `PetGachaServer.RollLanding(player, zoneId, extraLuck, guaranteedMinTier, frost: boolean?)` | One more optional argument. |
| `EventServer.Winter(): state` | The server's `WinterState(os.time())`. `FlightServer`, `HubServer` and `PetGachaServer` ask it, so the server clock has one owner. |
| `Remotes.HubActions` | += `ClaimWinterGift`, `BuyWinter` (and section 3's `ClaimTailwind`, `WatchAd`). |

### 2.10 Server authority

Frost run:

1. At launch (`FlightServer`, after its own checks): `run.Frost = EventServer.Winter().Active`. The client is never asked.
2. At landing: Snowflakes only if `run.Frost` and the landing is `paid` (today's guard). The amount comes from
   `run.Pickups`, which counts validated claims only. Then the cycle cap, from the saved pair `WinterSnowCycle` /
   `WinterSnowEarned`.
3. `RollLanding(..., run.Frost)`: the server's one `Random` rolls the modifier.

Gift, in order: data loaded; `Winter().Active`; in the hub; near the cart; `WinterGiftCycle ~= Cycle`; `TotalFlights >
WinterGiftFlights` unless it is the first gift ever. Then write the cycle and the flight count first and pay second,
with no yield between.

Buy, in order: data loaded; `Winter().Shop`; in the hub and near the cart; the item exists and is in this cycle's
stock; the per-visit count (reset when `WinterBuyCycle ~= Cycle`) and the per-season count are under their limits; the
effect is possible (charm: pet owned, known, weaker modifier; the "would do nothing" cases of 2.6);
`SpendSnowflakes` succeeds. Then the effect and the counts, no yield, one `commit`.

| Attack | Why it fails |
|---|---|
| Set the phone's clock forward | The client clock is never used. `GetServerTimeNow` only draws the countdown. |
| Claim the gift on two servers in one cycle | The cycle id is saved in the profile, and a profile is open on one server at a time. |
| Stand AFK for gifts all day | Each gift needs a landed flight since the last one. |
| Land at 0 studs over and over for Snowflakes | Unpaid landings pay none; one paid landing per 8 s; 150 per cycle. |
| Fake ring claims | `PickupClaim` is already checked against the plan and the reach. The bonus stops at +10. |
| Buy with a forged item id, price or count | Only the id travels. Price, stock and limits are server config. Unknown ids and wrong types are refused. |
| Charm a pet twice, or somebody else's pet | The uid must be in the caller's `OwnedPets`; the weaker-modifier rule; the per-visit limit. |
| Spam the actions | `HubAction` is limited to 12 a second per player, and every action is limited or idempotent. |
| Ask for a winter modifier after the season | `Live` is false: no roll, no charm. |
| Merge to copy a charm | A merge needs three pets with the same modifier and returns one. |

### 2.11 UI pieces

| Piece | Where | Notes |
|---|---|---|
| Event line | `HUDController.updateEvents` | A third source for the one line: "FROSTFALL IN 12:34", "FROSTFALL 4:57", "FROST CART 4:59". Lines take turns as today (the two-way turn becomes a list). In season the line is a button: a tap teleports to the cart. |
| Start banner | `LuckBanner.Event` | Takes the winter entry (Name, Color, a ready third line) and the icon `icon_snowflake`. Shown once per Frostfall, only in the hub with no window open (`CanShow`). |
| Sky | `Flight/EventSky` | `LOOKS.Winter`, `ATMO.Winter`, `SKYBOX.Winter`: six faces painted by `tools/event_sky.py` (green and violet aurora curtains on deep blue, snow cloud on the horizon). Priority: Major event, then winter, then the section. Until the faces exist: the section's sky with a cold colour grade. |
| Snow | `Flight/HubAmbience`, `CorridorVFXClient` | The existing `vfx_snowflake` layer: in the hub during Frostfall, in every section on a frost run. Inside the `FXKit.Global` budget. Off when `FXKit.calm()`. |
| Rings | `CorridorVFXClient` | An ice-blue tint on a frost run (colour only). |
| Cart sign and prompts | `WorldBillboards` | `Sign`: "FROST CART" with "Opens in 12:34", "OPEN 6:12" or "LEAVES IN 3 DAYS". `Prompt` Station "WinterCart" opens the window. The gift box has a `Prompt` Station "WinterGift". Both are built switched off; the client switches them on after the FTUE gate. |
| Gift claim | `Cinematics` `Pop` | The existing gift pop with three tiles: Snowflakes, Stardust, Overdrive. |
| Frost Cart window | new `client/UI/WinterShopScreen.luau`, registered in `HUDController.SCREENS` | Ice-blue header (one header colour per menu). The player's Snowflakes and "CLOSES IN 6:12" in the header. Six cards in 3 x 2 (2 x 3 on a narrow phone): icon, name, one effect line, price with the snowflake icon, "1 / 1 THIS VISIT", and a button: BUY, SOLD OUT, "NEXT VISIT" or "IN 1:23:00". The Borealis card is wide, with a bar "2,450 / 4,000". |
| Charm picker | inside that window | The player's pets that can take the charm, best pen income first, drawn with `Kit.petPicture` and the Pets screen's card. Then a confirm card with before and after. |
| Reveal | `RevealUI` | The modifier word is drawn from config already. Add the snowflake icon for `Limited` modifiers, and a "+N Snowflakes" row on the summary. |
| Odds | `OddsScreen.bonusLines` | A block "WINTER (frost runs only)" with the three true chances and "until <end date>". While a Major event runs it prints the 11.2 / 4 / 0.8 column. |
| Pets, index, pen signs, banners | `PetsScreen`, `IndexScreen`, `WorldBillboards`, `LuckBanner` | They print `PetsConfig.MutLabel` already. `PetsScreen.SHORT_MUT` += FL, BL, BO. |
| Modifier looks | `PetVisualController.MUT_STYLE`, `PetVFX` `AURA` | Three rows each. Borealis needs one small addition: a hue range for the existing colour cycle (green to violet, not the full circle). The 24-Highlight cap stays. |
| Sounds | `AudioConfig` | Reuse `Notify`, `RingChime`, `CoinGain`. |

New art. Each piece has a fallback, so code does not wait for art: the winter sky (6 faces), the cart and the gift box
(`tools/art`; fallback primitives), the icons `icon_snowflake`, `icon_charm`, `icon_tailwind`, `icon_ad` (fallbacks:
`icon_star`, `icon_wingpower`, text).

### 2.12 Analytics and telling players

Goal to judge the event by: session length (the share of sessions that span a :00 or :30) and D7. Guardrail: the wing
times of 2.7.

Custom events (`AnalyticsManager.LogCustom`):

| Event | Value | When |
|---|---|---|
| `WinterGift` | Snowflakes paid | each gift claim |
| `WinterFrostRun` | Snowflakes paid | each paid frost-run landing |
| `WinterModRoll` | 1, 2 or 3 for Flurry, Blizzard, Borealis | each winter modifier rolled |
| `WinterBuy_<Item>` | price | each purchase (6 names) |

Economy events: currency "Snowflakes" (the third of 10). Sources `FrostRun`, `FrostGift`. Sinks `Cart_<Item>`,
`SeasonEnd`. Stardust source `FrostGift` (TimedReward).
Read with them: session length and D1 / D7 for players who joined before and after the season start; the Snowflake
sink to source ratio (far under 1 after week two means the stock is too thin).

Telling players (owner's tasks; platform facts from the vault note L2, not re-read today): a Roblox Experience Event
for the season start, so the game page shows it and "Notify Me" works; one update announcement of at most 60
characters, for example "Winter Skies: Frostfall every 30 min, 3 limited pet looks".

### 2.13 Tests

| # | Check | How | Pass |
|---|---|---|---|
| W-1 | `WinterState` at the edges: 1 s before a start, at it, at +299, +300, +599, +600; before and after the season; with the offset | `gate0` | exact values |
| W-2 | Mutation chances sum to 1 in all four cases (Major on / off x frost on / off) and match the table in 2.5 | `gate0` | within 1e-9 |
| W-3 | 200,000 frost rolls give 14 / 5 / 1 % and the variants x 0.8; normal rolls are unchanged | `LuckChiSquareTest` | p > 0.01 |
| W-4 | Config: whole-number income multipliers, prices above 0, every stock `Kind` has a handler, cart spot clear, actions whitelisted, 15 remotes | `gate0` | PASS |
| W-5 | Gift: a second claim in a cycle is refused; refused outside Frostfall, away from the cart, without a flight since the last | `ServerSoakTest` through `HubServer.RunAction` | the reasons of 2.9 |
| W-6 | Buy: closed cart, item not in this cycle, over the visit limit, over the season limit, too poor, charm on a stronger pet, charm on a pet not owned | same | refused, nothing changed |
| W-7 | Frost stamp: a launch at 4:59 pays; a launch at 5:01 does not; a 0-stud landing pays none; the 150 cap holds | `tools/winter_probe.py` with the offset and `AutoTest` | attributes and snapshot |
| W-8 | Fuzz: both actions with wrong types, long strings, NaN, 33-item arrays | `fuzz_remotes.luau` | no error, no state change |
| W-9 | Two clients on one server: countdowns within 1 s of each other; each claims once. (Two servers agree by W-1; one look after publish.) | multi-client run as `tools/soak_catch.py` | observed |
| W-10 | Rejoin in the middle of a cycle: the claim and the visit counts are still there | Play, leave, rejoin (Studio store) | observed |
| W-11 | Overlap: `StartMajor` during Frostfall: the sky stays the Major's, rolls follow column 3 | probe with forced rolls | observed, and W-2 |
| W-12 | A fresh profile that joins during Frostfall: no banner, no cart prompt, FTUE timing unchanged | `tools/ftue_time.py` | the same times as before, within noise |
| W-13 | Screens on a 20:9 phone and a 16:9 PC: line, banner, window, picker, sign; `UIValidate`; touch sizes | `tools/screens_sweep.py`, `ui_probe` | no overlap, no cut text |
| W-14 | Looks: each modifier on a pale, a dark and a bright pet, in the pen and on its card | `tools/pets_probe.py` captures | concrete defects listed, no score |
| W-15 | Performance: hub with snow, 8 players, 80 pen pets with modifiers | `PerfStats`, `tools/pets_perf.py` | client at or under 2.0 ms a frame, 60 fps held |
| W-16 | Season end (`EndUnix` in the past): no roll, no charm, cart parked, leftovers exchanged once | Studio with the offset | observed |
| W-17 | Economy: the four measures of 2.7 | `tools/playtest_sim.py` | inside the stated bounds |
| W-18 | Analytics: the events show in `ServerStorage.AnalyticsTrace` | Studio | the names of 2.12 |

---

## 3. Tailwind: 2x training

### 3.1 What it is

`trainRate` in `HubServer` gets one more factor: x2 while `TrainBoostSeconds > 0`. That doubles the AFK tick and every
flap, because both read `trainRate`. Wing Power from flights is not touched. The owner asked for a 2x training
multiplier; this is that and no more.

It multiplies with what is there: Training ladder x wings x Overdrive (4) x the 2x Wing Power pass (2) x Tailwind (2).
Two Tailwinds never multiply: the second adds time.

### 3.2 Numbers (seeds, `ShopConfig.Tailwind`)

| Name | Value | Meaning |
|---|---|---|
| `Mult` | 2 | |
| `Seconds` | 300 | One Tailwind: 5 minutes of training time. |
| `BankSeconds` | 1800 | The most that can be banked. A source that would pass it is refused before it starts ("Boost is full"). |
| `AdsPerDay` | 6 | Ad views per player per UTC day (30 minutes). |
| `AdGapSeconds` | 30 | Between two ads. |
| `FreePerDay` | 1 | One free Tailwind per UTC day, for everyone. |
| `Placements` | `{ Train = 0, Shop = 0 }` | Placement ids from the Creator Hub, so the two buttons report apart. |
| Product `Tailwind5` | 9 R$ (fallback price; the owner sets it, Q7) | The developer product: +300 s. Sold in the Shop and used as the ad reward. |
| Frost Cart | 40 Snowflakes, 2 a visit | In season only (2.6). |

The time runs only while the player is training (`st.training`), and not while an ad plays. It is saved as seconds
left, like `OverdriveRemaining`.

What it is worth: twice the Wing Power is +0.30 of a power step: +1.5 % flight time (cap +25 %) and +0.036 luck (cap
+1.0). Five boosted minutes add, on top of the same amount unboosted: 300 to 1,800 Wing Power for a new player (AFK to
perfect taps), and 243 K to 1.46 M at 20 minutes of progress (rates from Day 14's table). Wing Power is a stat, not a
currency, and the gain is bounded. That is how the reward meets "not inflate currency or unbalance the game's economy".

### 3.3 Flow

A player with an ad available (13+, supported market and device, game eligible):

1. The training screen opens. The client calls `AdService:GetAdAvailabilityNowAsync(Enum.AdFormat.RewardedVideo)` in a
   `pcall`, once. (The same when the Shop's Tailwind card comes into view.)
2. The Tailwind button shows the best offer, in this order: FREE (today's free one is unused), WATCH AD (available,
   under 6 today, bank not full), the Robux price. In the ad state it reads "WATCH AD" with a film icon and, under it,
   "2x TRAINING - 5 MIN". It is registered with `AdService:RegisterAdOpportunityAsync(button, placementId)`, so the
   dashboard counts the offers.
3. Tap: `HubAction("WatchAd", { Placement = "Train" })`.
4. Server (`MonetizationServer`): the checks of 3.6. It sets the player attribute `WatchingAd`, answers `{ Started =
   true }`, and in its own thread calls `CreateAdRewardFromDevProductId(Tailwind5.Id)` and
   `ShowRewardedVideoAdAsync(player, reward, placementId)` inside a `pcall`.
5. Roblox plays the ad (6 to 30 s). Meanwhile the AFK tick keeps paying, the Tailwind and Overdrive clocks stand
   still, and the flap streak is kept (the server moves `trainCycle` to "now" when the ad ends).
6. The call returns a `ShowAdResult`. Nothing is granted here. `WatchingAd` goes off. Any result but `ShowCompleted`
   gives a quiet toast "No ad right now", and the button checks again in 60 s.
7. After a full view Roblox calls `ProcessReceipt` with the product and `ProductPurchaseChannel = AdReward`. The
   existing `handleReceipt` runs `GRANTS.Tailwind5`: `TrainBoostSeconds += 300` (up to the bank) and, for the ad
   channel, the day's count +1. (Grants get the receipt as a third argument; the others ignore it.) The receipt id is
   recorded and saved as for every product, so a repeated receipt pays once.
8. The snapshot arrives. The button becomes a chip "x2 4:59", an "x2" tag rides after the POWER number, the "+N" pops
   double, and there is one `Impact.Hit`.
9. If the bank has room and the day's cap allows it, the client checks availability again and offers the next ad.

Free claim: `HubAction("ClaimTailwind")` gives +300 s and sets `TailwindFreeDay` to today. In the hub, from anywhere.
Robux: the existing `PromptPurchase { Kind = "Product", Key = "Tailwind5" }`, and the same grant. It is refused while
the bank cannot take 300 s more (as the Starter Bundle is refused when its wing is owned).

### 3.4 When no ad can play

| Availability | Meaning | What the player sees |
|---|---|---|
| `IsAvailable` | An ad is ready, for one play. | WATCH AD. |
| `PlayerIneligible` | Under 13 or a blocked region. | No ad wording anywhere, ever. The free one, then the Robux price and "FREE AGAIN IN 13:02". In season the cart sells it. |
| `DeviceIneligible`; show result `InsufficientMemory` | The device cannot. | The same. |
| `ExperienceIneligible`, `PublisherIneligible` | The game or the owner's account is not eligible. True for everyone until the game has 2,000 monthly visitors. | The same. The server logs it once per server, so the owner can see it. |
| `NoFill` | No ad now, or Roblox's own frequency limit. | The same. Check again after 5 minutes. |
| `InternalError`, or the call throws | Unknown. | The same. One more check after 60 s. |
| Day's cap reached | Ours. | "MORE ADS TOMORROW" under the Robux price. |
| Bank full | Ours. | Chip "x2 30:00 MAX". No offer. |

The client's availability answer only chooses which button is drawn. It grants nothing. Lying about it gains nothing:
the free claim is one a day for everyone, and the ad path pays only on Roblox's receipt.

### 3.5 Policy checklist

| Rule (source) | How the plan meets it |
|---|---|
| The player chooses; a clear action starts the ad (R1) | One labelled button. Never automatic, never on join, never in flight. |
| The reward and the task are disclosed before each ad (R1) | The button reads "WATCH AD / 2x TRAINING - 5 MIN". |
| The reward comes immediately after the ad, as promised (R1) | It is granted in `ProcessReceipt`; the chip appears with the snapshot. If no receipt arrives within 10 s of `ShowCompleted`: a toast "Your boost is on its way" and the event `AdNoReceipt`. Roblox delivers unprocessed receipts again. |
| A developer product normally sold for Robux in the shop (R1) | `Tailwind5` is a Shop card. |
| Not Robux, not random (R1, R12) | A fixed 300 s. |
| Does not inflate currency or unbalance the economy (R1) | Wing Power is a stat; at most +1.5 % flight time per doubling; 30 minutes a day from ads. |
| No ad as a progress gate (R1) | Nothing needs Tailwind. Free and earned ways exist. |
| Does not take over the screen or hide the avatar (R1) | A side button. No pop-up. |
| The character is safe during the ad (R1) | Ads start only in the hub, which has no hazards. The clocks pause. |
| No rewarded ads for under 13; no ad system of our own (R9) | Only `AdService`. `PlayerIneligible` players get no ad wording and no stand-in ad. |
| No misleading rewards (R1) | Plain text only. |
| Paid random items (R12) | The ad path is not a purchase. The Robux product speeds Wing Power, which adds a little luck. Q7 decides whether it is marked `RandomLuck`. |
| Frequency (R6) | 6 a day, 30 s apart. Roblox's playbook asks for at least 2 to 3 a session. |

Owner's tasks before the first ad can show: verify the ID and switch on 2-step verification on the account; get the
Maturity & Compliance Questionnaire approved (do not resubmit it later without need: that pauses ads); reach an average
of 2,000 unique visitors a month; create the product `Tailwind5` and paste its id; Monetization > Ads > Settings:
"Serving enabled" and the reward product; create the two placements and paste their ids; decide "Exclude your most
likely purchasers" (advice: on, because the reward can be bought).

### 3.6 Server checks for `WatchAd`, in order

1. `RemoteValidator` (rate, whitelist, payload shape).
2. Data loaded.
3. `Tailwind5.Id ~= 0` and the placement name is known.
4. `ActiveState == "Hub"`.
5. No ad is running for this player.
6. 30 s since the last one.
7. Under 6 today (the saved day and count; the day is `os.time() // 86400`).
8. `TrainBoostSeconds + 300 <= 1800`.

Then: mark busy, set `WatchingAd`, start the thread. On leave the mark and the attribute are cleared (the result is
`ShowInterrupted`: no reward, as Roblox says).
The grant counts the view from the receipt's channel. If that field is missing, the server counts it from its own mark
"an ad was shown to completion for this player in the last 60 s".

| Attack | Why it fails |
|---|---|
| Fire `WatchAd` without watching | No receipt, no grant. |
| Replay a receipt | `Receipts[PurchaseId]` (today's rule). |
| Say "no ad available" to get something free | Nothing is given for that. The daily free one is everyone's. |
| Pass the day's cap by hopping servers | The day and the count are saved. |
| Bank more than 30 minutes | Refused before the ad or the prompt starts; the grant also clamps. |
| Stop the clock | It runs on the server tick while training. |

### 3.7 Data and contract

| Field | Default | Meaning |
|---|---|---|
| `TrainBoostSeconds` | 0 | Tailwind time left, in training seconds. |
| `AdDay`, `AdViewsToday` | 0, 0 | The UTC day number, and the ad views counted in it. |
| `TailwindFreeDay` | 0 | The UTC day of the last free claim. |

- Snapshot keys += all four. `sanitize` clamps `TrainBoostSeconds` to the bank.
- Player attributes: `TrainBoostSeconds` (whole seconds, set by the tick) and `WatchingAd` (bool). The existing
  `TrainRate` already carries the doubled rate.
- `ShopConfig.Products` += `{ Key = "Tailwind5", Id = 0, Name = "Tailwind: 2x Training (5 min)", PriceRobux = 9, Desc =
  "Double Wing Power from training for 5 minutes of training.", RandomLuck = <Q7> }`.
- `HubAction("ClaimTailwind")`: result `{ Seconds, NextUnix }`. Reasons: "Already claimed today", "Boost is full".
- `HubAction("WatchAd", { Placement = "Train" | "Shop" })`: result `{ Started = true }`. Reasons: "No ad right now",
  "More ads tomorrow", "Boost is full", "Land first".
- `HubServer` tick: the Tailwind clock runs down while training and not `WatchingAd`; the Overdrive clock also stands
  still while `WatchingAd`.

### 3.8 UI

| Piece | Where | Notes |
|---|---|---|
| Tailwind button | `TrainingUI`: a new cluster at the right edge, middle height (where Snipe keeps its one right-side button) | A candy button with the x2 wing icon. States: FREE (lime); WATCH AD with the reward line (purple, film icon); "R$ 9" with the live price (green); chip "x2 4:59" while it runs (a tap adds more when an offer exists); "x2 30:00 MAX". 44 px or more on a phone. Clear of LEAVE and the NEXT bar. |
| Active tag | the POWER counter in `TrainingUI` | A small "x2" tag after the number: Snipe's own way to show a live multiplier. |
| Pen sign | `WorldBillboards` (Station "Train") | The owner's "+N / FLAP" sign doubles by itself. Add "x2 READY 10:00" under it while time is banked. |
| Pops | `TrainingUI.Gain` | They draw the server's `Gain` already, so they double by themselves. |
| Shop card | `ShopScreen` | "TAILWIND x2 - 5 MIN", the live Robux price (`GetProductInfoAsync`), and the FREE or WATCH AD state beside it. |
| Cart card | `WinterShopScreen` | Section 2.6. |
| Pinwheel | `TrainingClient.stepRigs` | Spins twice as fast while its owner's Tailwind runs (a look only). |
| While the ad plays | - | Roblox draws the ad. Our screen changes nothing under it. |
| First time | `TrainingUI.Hint` | One line when the free one is ready for the first time: "FREE: 2x TRAINING FOR 5 MINUTES". No arrow, no pop-up. |

`HUDController.SILENT` and `AudioController.QUIET_ACTIONS` += `WatchAd`: its failures are quiet, and the button shows
the state.

### 3.9 Analytics

Goal to judge it by: training time per daily player, and the ad opt-in rate. Guardrails: D1, session length, payer
conversion.

| Event | Value | When |
|---|---|---|
| `AdShown` | 1 | `ShowCompleted` |
| `AdFailed` | the `ShowAdResult` value (2 to 6) | any other result |
| `AdReward_Tailwind5` | 1 | an ad receipt granted (in place of `Purchase_Tailwind5`, which stays for Robux) |
| `AdNoReceipt` | 1 | completed, but no receipt within 10 s |
| `TailwindFree` | 1 | a free claim |
| `TrainBoosted` | seconds trained with Tailwind in that visit | with `TrainSeconds`, at the end of a training visit |

- Roblox's dashboard (Monetization > Ads > Analytics) gives Requested, Filled, Ad Opportunities, Impressions,
  Rewarded, Fill Rate, Opt-In Rate, Frequency and EPM. Roblox's targets: opt-in 10 to 20 %, 2 to 4 ads per viewer per
  day, 0.5 impressions per daily player.
- Roll it out with an Experiment: a share of players first, with the "Rewarded Video Ads" metric set.
- Honest size: at 0.3 to 0.5 Robux a view, 1,000 daily players with half of them eligible, 15 % opting in and 3 views
  each earn about 70 to 100 Robux a day. The feature is for session length and for players who never pay, not for income.

### 3.10 Tests

Real ads cannot run in Studio or before eligibility. So the ad path gets two Studio-only seams:

- the LocalPlayer attribute `QAAdAvailable`: an `AdAvailabilityResult` name the client uses in place of the call;
- the ServerStorage attribute `TestAd`: a `ShowAdResult` name. The server skips `AdService`, waits 2 s and returns
  that result; for `ShowCompleted` it feeds a receipt with the ad channel through the existing `TestReceipt` path.

| # | Check | How | Pass |
|---|---|---|---|
| T-1 | `trainRate` doubles with Tailwind in every mix of Overdrive and the pass; the "6 x AFK" ceiling check still holds | `gate0` | exact |
| T-2 | The clock runs only while training, stops during `WatchingAd`, survives a rejoin | Studio probe | the expected seconds, within 1 |
| T-3 | Free claim: once per UTC day; refused at a full bank | `ServerSoakTest` | the reasons |
| T-4 | Receipt: the Robux channel and the ad channel each grant 300 s once; the same `PurchaseId` again grants nothing and answers PurchaseGranted; the ad channel counts the day | `TestReceipt` seam | as stated |
| T-5 | `WatchAd` refusals: in flight, the 7th of the day, under 30 s, full bank, product id 0 | soak | reasons, no state change |
| T-6 | Each `TestAd` result: only `ShowCompleted` leads to a grant; `WatchingAd` always clears; leaving in the middle leaves no busy mark | Studio | observed |
| T-7 | Each `QAAdAvailable` value draws the right button; `PlayerIneligible` shows no ad word on the training screen or in the shop | captures, phone and PC | observed |
| T-8 | The streak survives an ad; no Overdrive time is lost | Studio | streak and seconds the same before and after |
| T-9 | Fuzz `WatchAd` and `ClaimTailwind` | `fuzz_remotes.luau` | no error |
| T-10 | Sim: skill "trainer" with 30 boosted minutes a day against none | `playtest_sim.py` | wing times within 12 % |
| T-11 | **After the game is eligible** (it cannot be done before): one real ad on a phone and one on a PC; the receipt arrives; the dashboard shows the request, the opportunity and the reward | live check by the owner | UNVERIFIED until then |

---

## 4. File by file

Sizes are rough estimates.

| # | File | Change | Lines |
|---|---|---|---|
| 1 | `src/shared/Config/EventsConfig.luau` | `Winter` table, `WinterState` | +55 |
| 2 | `src/shared/Config/PetsConfig.luau` | three `Mutations` rows with `Limited = "Winter"` | +5 |
| 3 | `src/shared/Config/ShopConfig.luau` | `Tailwind` table, product `Tailwind5` | +12 |
| 4 | `src/shared/Config/WorldConfig.luau` | `Hub.WinterCart` | +2 |
| 5 | `src/shared/LuckMath.luau` | `RollMutation`, `MutationChance`, `RollChance` take `frost`; the winter pick by weight | +25 |
| 6 | `src/shared/Remotes.luau` | four names in `HubActions` | 1 |
| 7 | `src/server/Core/ProfileTemplate.luau` | 13 fields (2.8, 3.7) | +16 |
| 8 | `src/server/Core/ProfileManager.luau` | `AddSnowflakes`, `SpendSnowflakes`, snapshot keys, attribute, `MAP_FIELDS`, `sanitize` clamps, the season change on load | +45 |
| 9 | `src/server/Systems/EventServer.luau` | `Winter()`, the Major deferral, parking the cart out of season | +30 |
| 10 | `src/server/Systems/FlightServer.luau` | `run.Frost` at launch; Snowflakes and the `frost` flag at landing; the rewards table | +25 |
| 11 | `src/server/Systems/PetGachaServer.luau` | `frost` through `RollLanding`, `RollGift`, `rollPets` | +10 |
| 12 | `src/server/Systems/HubServer.luau` | `ClaimWinterGift`, `BuyWinter` (stock effects, charm), `ClaimTailwind`, the `TeleportTo` station, the `trainRate` factor, the tick (Tailwind clock, `WatchingAd` pauses), the end-of-visit event | +150 |
| 13 | `src/server/Systems/MonetizationServer.luau` | `GRANTS.Tailwind5` (reads the channel), the `WatchAd` action, the busy map, the full-bank refusal in `PromptPurchase`, the `TestAd` seam | +80 |
| 14 | `src/server/WorldBuilder/Hub.luau` | `buildWinterCart` (cart, keeper, gift box, sign, two prompts), added to the stations | +70 |
| 15 | `src/client/HUDController.luau` | the event line (three sources, tap to teleport), the banner trigger, `SCREENS.WinterShop`, the FTUE gate, `SILENT` | +60 |
| 16 | `src/client/UI/LuckBanner.luau` | `Event` takes a ready third line and an icon | +6 |
| 17 | `src/client/UI/WinterShopScreen.luau` (new) | window, cards, charm picker, confirm | about 260 |
| 18 | `src/client/UI/WorldBillboards.luau` | cart sign, two prompts, the pen sign's "x2 READY" | +40 |
| 19 | `src/client/UI/RevealUI.luau` | Snowflake row, the limited icon | +15 |
| 20 | `src/client/UI/OddsScreen.luau` | the winter block | +12 |
| 21 | `src/client/UI/PetsScreen.luau` | `SHORT_MUT` | 1 |
| 22 | `src/client/UI/TrainingUI.luau`, `src/client/TrainingClient.luau` | the Tailwind button, chip and tag; the availability check; the opportunity registration; `QAAdAvailable` | +120 |
| 23 | `src/client/UI/ShopScreen.luau` | the product card with its FREE / WATCH AD state | +35 |
| 24 | `src/client/Flight/EventSky.luau`, `src/client/Flight/HubAmbience.luau`, `src/client/CorridorVFXClient.luau` | the winter look and its priority; snow in the hub; snow and the ring tint on a frost run | +70 |
| 25 | `src/client/PetVisualController.luau`, `src/client/Pets/PetVFX.luau` | three `MUT_STYLE` and `AURA` rows; the hue range | +20 |
| 26 | `src/client/AudioController.luau` | `QUIET_ACTIONS.WatchAd` | 1 |
| 27 | `src/shared/UI/UIAssetIds.luau` (coordinator) | four icons | +4 |
| 28 | `src/server/Tests/LuckChiSquareTest.luau`, `src/server/Tests/ServerSoakTest.luau` | W-3, W-5, W-6, T-3, T-5 | +90 |
| 29 | `tools/gates/gate0.luau`, `tools/gates/fuzz_remotes.luau`, `tools/gates/econ_sim.luau`, `tools/playtest_sim.py` | W-1, W-2, W-4, T-1; the fuzz list; the `frost` and Tailwind knobs | +110 |
| 30 | `tools/event_sky.py`, `tools/art/*` | the winter sky; the cart and gift meshes | art |
| 31 | `tools/winter_probe.py` (new), `tools/ship.py` | the probe of W-7, W-11, W-16, T-2, T-6; a step and the flag `--winter` | about 150 |
| 32 | `docs/CONTRACTS.md`, `docs/DAY18_BUILD_LOG.md` | the names of 2.8, 2.9 and 3.7; the results | |

Not changed: `SpawnPlan`, `CorridorMath`, `RemoteValidator`, `ZonesConfig`, `WingsConfig`, the 15 remotes, pet odds by
rarity, wing costs, zone pay, ladder values, the reveal lengths.

---

## 5. Order of work

Six phases of about a day each. Each ends with `python tools/ship.py` and a build-log entry that marks every check
PASS, FAIL or UNVERIFIED.

| Phase | Work | Done when |
|---|---|---|
| 1. Numbers | Files 1 to 7 and 29. Run the sim with and without both features. Fix the seeds. | `gate0` PASS (W-1, W-2, W-4, T-1). Sim tables saved (W-17, T-10). The owner's answers to Q1, Q2 and Q6 applied. |
| 2. Tailwind | Files 8 (four fields), 12 (training parts), 13, 22, 23, 26, with the two seams. It needs nothing from the winter event. | T-2 to T-9 PASS in Studio. T-11 listed UNVERIFIED. |
| 3. Winter server | Files 8 to 12 and 28. | W-3, W-5 to W-8 and W-10 PASS. Playable with toasts only. |
| 4. Winter look | Files 15, 16, 19, 20, 21, 24, 25. The sky faces painted and uploaded. | W-11 to W-15 PASS on phone and PC captures. |
| 5. The cart | Files 4, 14 (rebuild `Hub`, z-fight scan, save the place), 17, 18, 27. The cart art. | Buying works from prompt to snapshot. W-13 for the window. W-9. |
| 6. Check and hand over | Files 31 and 32. The full sweep W-1 to W-18 and T-1 to T-10. Multi-client soak. The items the owner must look at, listed. | Build log complete. Season dates set. Nothing marked FAIL. |

Phases 2 and 3 do not depend on each other, and phase 2 can ship alone. Art (sky, cart, icons) can start on day 1
beside the code, because every piece has a fallback.

---

## 6. Risks

1. **Ads cannot be tested for real before launch.** No Studio test mode was found, and the game is not eligible. The
   ad path ships behind seams, and T-11 stays UNVERIFIED until a live check. The feature is complete without any ad.
2. **Eligibility is the owner's.** ID check, 2-step verification, questionnaire approval, 2,000 monthly visitors.
   Until then every player is a "no ad" player.
3. **Policy drift.** Roblox changed its ad rules three times in 2026 (March, May, December). Re-read R1 and R9 on the
   day the ad switch is turned on.
4. **The ad competes with the sale.** The product must be for sale (R1). A developer reported about 95 % less income
   when an ad replaced a R$19 product (R10 replies). Use "Exclude likely purchasers" and watch payer conversion in the
   experiment.
5. **Wing Power adds luck.** Strictly read, the Robux Tailwind and the 2x Wing Power pass are probability modifiers
   (R12). Q7.
6. **Economy.** All numbers are seeds. The ladder is about an hour long today, so +41 % on frost-run pets may move wing
   times past 12 %. Phase 1 measures before anything else is built.
7. **Charms change the endgame.** A pen of charmed pets earns up to 5 times (Flurry) to 25 times what plain pets earn.
   That is the intended long sink, but it is new permanent income, and the sim cannot see weeks. After launch, watch
   the Snowflake sink ratio and the pen income of week-old accounts.
8. **First session.** A Frostfall can start in a new player's first 3 minutes. The gate in 2.3 hides the UI. W-12 must
   show that the FTUE timing is unchanged.
9. **One HUD line, more to say.** With a Major event, a Surge, a personal boost and Frostfall all on, each gets 4 s in
   turn, so a line may wait 12 s. Check it on a phone.
10. **Season dates.** The game is not launched (ids are 0; live saves and purchases are untested). A winter event
    built now may go live late in winter. The season is two numbers in config, and the theme is winter, not Christmas,
    so it holds to the end of February. A later season can copy the config block.
11. **Overlap with a bought Server Sky Event.** The winter chance drops to 16 % and the sky is the Major's. The Odds
    screen must print the live numbers.
12. **Art load.** Six sky faces, a cart, a gift box, four icons, three looks. All have fallbacks. Without the sky the
    event is snow and a colour grade.
13. **Pre-roll ads (R11).** On phones from 2026-12-15; in games that need changes to their join flow from 2027-02-15. Our
    first-join clocks (the 90 s hazard grace, the playtime gifts, the 480 s boost) start at join, and a pre-roll may
    eat some of those seconds. Not handled here. One check with `PlayerEmulator` before launch.
14. **Highlights.** At most 24 modifier pets show their full tint (an existing shortcut). More modified pets in pens
    make untinted ones likelier in a full server.
15. **Receipt memory.** Up to 6 ad receipts a day fill the 100-receipt list faster. Roblox does not send acknowledged
    receipts again, so trimming stays safe.
16. **Shown "1 in N".** The owner's Day 16 rule now also prints on limited modifiers. The Odds screen keeps the true
    numbers. If the game ever sells a paid roll, the printed N must be true, as the code comment already says.
17. **Card contrast.** Flurry is pale like Diamond, and Borealis is bright mint. Day 17's risk 2 (a recolour can land
    on its card's colour) applies. W-14.
18. **Clock.** All of it trusts `os.time()` on Roblox servers. If two servers differ by a few seconds, two friends see
    the start a few seconds apart. No reward depends on that.

---

## 7. Questions for the owner

Each has the planner's pick. The plan above is written with the picks.

| # | Question | Pick |
|---|---|---|
| Q1 | The season: the name "Winter Skies", start on the ship day, end on 2027-02-28 at 15:00 UTC? | Yes. Two dates to give. |
| Q2 | Strength: x5 / x10 / x25, inside today's range? Or stronger than Eclipse and Midnight (x30)? | Inside the range. |
| Q3 | May the cart sell the limited modifiers as charms, with one Borealis a season? Or should they be roll-only? | Sell them. |
| Q4 | May a charm replace a weaker modifier, or go on plain pets only? | Replace a weaker one, with a confirm. |
| Q5 | The gift needs one flight since the last gift. Or free for everyone who stands in the hub? | One flight. |
| Q6 | Tailwind limits: 5 minutes each, 6 ads a day, a 30-minute bank, 1 free a day? | Yes. |
| Q7 | The Robux Tailwind: its price (seed 9 R$). And should it, and the 2x Wing Power pass, be marked as luck items (`RandomLuck = true`: blocked where paid random items are restricted, with an Odds button beside them), because Wing Power adds luck? | 9 R$. Mark both: the safe reading. |
| Q8 | Tailwind time runs only while training. Or 5 real minutes, like a potion? | Only while training. |
| Q9 | The merchant: the Frost Yeti at the old shrine spot, open 10 of every 30 minutes. Or open all season, with new stock at each Frostfall? | 10 of every 30. |
| Q10 | Is the owner's Roblox account ID-verified with 2-step verification, and is the Maturity questionnaire approved? | Needed before any ad can show. |

---

## 8. Skipped on purpose

- Limited winter pets and a "Limited" tab in the index (each pet is about a sculpt day).
- A Robux product that starts Frostfall for the server (it would be a paid random item).
- Snowflakes for Robux, a season pass, leaderboards, quests.
- Trails and other cosmetics (nothing draws a chosen trail today).
- Cross-server messages, and live config without a publish (the season dates need a publish).
- New corridor pickups (`SpawnPlan` is untouched; Snowflakes are paid at landing).
- A second Tailwind product (30 minutes), and Tailwind in the daily or playtime rows.
- Our own ad funnel events from the client (Roblox's dashboard counts the offers through
  `RegisterAdOpportunityAsync`).
- Join with Reward (closed beta, R1) and the no-code ad plugin (in test, R10).
- Snow on the hub floor and winter dressing of the pens.

---

## 9. How this file was checked

Met, by reading or arithmetic:

- every code fact in sections 0.3, 2 and 3 was read in the repo at `a4dab62`: the configs, `LuckMath`, `EventServer`,
  `PetGachaServer`, `FlightServer.land`, `HubServer` (training, gifts, tick), `MonetizationServer`, `ProfileManager`,
  `ProfileTemplate`, `AnalyticsManager`, `Remotes`, `TrainingClient`, `TrainingUI`, `EventSky`, `HUDController` (event
  line), `PetVisualController` (modifier looks), `OddsScreen`, `WorldBuilder/Hub.luau`, `gate0`;
- the chance table of 2.5 and the numbers of 2.1, 2.4, 2.5, 2.6 and 3.2 were computed by script: column sums 1.0000;
  +41.1 %, +6.8 %, +9.2 %; loops of 24.6 to 46.0 s; 12,250 Snowflakes and 81.7 cycles; +1.51 % and +0.036;
- the three modifier names, "Frostfall" and "Snowflake" as a currency were searched in `src` and `docs`;
- the ad API names and enum items were read on Roblox's reference pages on 2026-12-16;
- Steal An Egg's products, events and player count were read from Roblox's public APIs on 2026-12-16.

Unverified:

- everything in 1.5;
- every seed (no sim was run);
- the cart spot (-28, 2, -34): read from `Hub.luau` and `WorldConfig`, not looked at in Studio;
- the line counts in section 4;
- how the three looks read on real pets and cards;
- that `GetServerTimeNow` and `os.time()` agree to the second on live servers (the HUD already relies on it).

---

## 10. Sources

Roblox (read 2026-12-16):

- R1: Creator Hub, "Rewarded video ads". https://create.roblox.com/docs/production/promotion/rewarded-video-ads (the page shows no date)
- R2: `AdService` reference. https://create.roblox.com/docs/reference/engine/classes/AdService
- R3: `Enum.AdAvailabilityResult`. https://create.roblox.com/docs/reference/engine/enums/AdAvailabilityResult
- R4: `Enum.ShowAdResult`. https://create.roblox.com/docs/reference/engine/enums/ShowAdResult
- R5: `Enum.ProductPurchaseChannel`. https://create.roblox.com/docs/reference/engine/enums/ProductPurchaseChannel
- R6: Creator Hub, "Rewarded Video Optimization Playbook". https://create.roblox.com/docs/production/promotion/rewarded-video-optimization
- R7: DevForum, "More Creators Can Now Use Rewarded Video Ads", 2025-07-24, updated 2025-08-26. https://devforum.roblox.com/t/more-creators-can-now-use-rewarded-video-ads/3838678
- R8: DevForum, "Rewarded Video ads are now available to all ads eligible creators", 2025-11-11, updated 2026-02-18. https://devforum.roblox.com/t/rewarded-video-ads-are-now-available-to-all-ads-eligible-creators/4063278
- R9: DevForum, "New Advertising Policies & Standards", 2026-03-20, updates to 2026-12-04. https://devforum.roblox.com/t/new-advertising-policies-standards/4527365
- R10: DevForum, "Boost your game earnings with Rewarded Video enhancements", 2026-05-20. https://devforum.roblox.com/t/boost-your-game-earnings-with-rewarded-video-enhancements/4645335
- R11: DevForum, "Pre-Roll Ads: A New Way to Earn on Roblox", 2026-12-14. https://devforum.roblox.com/t/pre-roll-ads-a-new-way-to-earn-on-roblox/5032249
- R12: Creator Hub, "Paid random items". https://create.roblox.com/docs/production/monetization/paid-random-items
- R13: DevForum bug report, 2026-07-29. https://devforum.roblox.com/t/rewarded-video-ads-cannot-be-shown-in-my-live-experience-the-api-returns-experienceineligible-but-the-creator-hub-says-it-is-eligible/4763102
- R14: DevForum feature request, "AdService implementation update", 2026-04-14. https://devforum.roblox.com/t/adservice-implementation-update/4576730

Steal An Egg:

- S1: Roblox developer-products API, 144 products, 2026-12-16. https://apis.roblox.com/developer-products/v2/universes/10563114921/developerproducts?limit=400
- S2: Roblox virtual-events API, 2026-12-16. https://apis.roblox.com/virtual-events/v1/universes/10563114921/virtual-events?limit=25
- S3: Roblox games API, 2026-12-16. https://games.roblox.com/v1/games?universeIds=10563114921
- S4: fan guide, snowstorm, 2026-12-09. https://www.u7buy.com/blog/steal-an-egg-snowstorm-guide/
- S5: fan guide, Wrath of Krampus, 2026-12-12, edited 12-15. https://stealegg.com/en/updates/wrath-of-krampus/
- S6: fan wiki, speed multipliers, 2026-10-12. https://speedstealaneggroblox.wiki/multipliers/speed-steal-an-egg-how-speed-multipliers-work
- S7: fan index of the same product list, checked 2026-12-16. https://stealaneggindex.com/shop

Other games:

- P1: BIG Games, "Christmas RNG! Pet Simulator 99 Update 106", 2026-12-12. https://www.biggames.io/post/pet-simulator-99-update-106
- G1: Beebom, "All Grow a Garden Weather Events", updated 2026-04-03. https://beebom.com/grow-a-garden-weather-events/
- G2: search summaries only, pages not opened: https://beebom.com/grow-a-garden-traveling-merchants-guide/ and https://progameguides.com/roblox/grow-a-garden-traveling-merchant-location-and-timings

Local:

- L1: `References/I_Steal_an_Egg/NOTES.md` and `shop_0_full_screen.jpg` (the owner's research of 2026-12-14).
- L2: the vault, `Roblox Dev/Library/LihFolk`: "Ads and Rewarded Video", "Live Ops Events and Updates", "Case Study -
  Grow a Garden" (October 2026).
- Skills in `.claude/skills`: `roblox-monetization`, `roblox-player-psychology`, `roblox-game-design`,
  `roblox-growth-design` (LiveOps), `roblox-analytics`.
- Repo docs: `docs/DAY14_TRAINING_PLAN.md`, `docs/DAY17_SECTIONS_PETS_DESIGN.md`, `docs/CONTRACTS.md`,
  `docs/Constellation_GDD.md`.
