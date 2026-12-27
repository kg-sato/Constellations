# Hand-over: publishing "Fly & Save Pets!" (27 December 2026)

For the chat that does the publishing side. Another chat (the "test chat") is still running the big test in Studio and fixes the code. This file says what is done, what is still open, and who touches what.

## The game
- Folder `C:\Users\kgsat\Documents\Roblox\Games\Constellation`, branch `main`, public repo `github.com/kg-sato/Constellations`. Read its `CLAUDE.md` first.
- Live place: cloud place `85351115603442` (Team Create). On the site it is still called "Constellation", has no description, no icon, and is not public.
- What it is: a child of 8 to 12, mostly on a phone, trains wings, launches, flies through 16 sky sections, frees three pets from a storm cloud, keeps one, and the pets in the pen earn money for better wings. Theme: wings, flying, mythology; one blocky cartoon look. About 90 minutes of active play to the last wings.
- Full checklist with every state: `docs/RELEASE_AUDIT.md` (part G is the site). The shop's list and where to click: `docs/SHOP_CHOICES.md`.

## Done
- Loading screen: the Angel Capybara circles the title and jumps at the player. Filmed in Studio on PC and phone shape. On GitHub; it is in the open Studio session but **not yet in the cloud save**.
- The whole server and client code read through for the release: no blocker. Every message from a player is checked by the server, test doors are shut outside Studio, purchases are given once and only once, the live game has its own empty save store.
- 22 findings: 19 repaired in the game or its tests, 1 accepted, 2 wait for the user (list: "Found" in `docs/RELEASE_AUDIT.md`). For example: a pet was lost when a server shut down during the choice, gifts could be farmed by rejoining, a controller could not pick a pet, 20 texts, new wing prices so that every section takes the planned time.
- Tested in Studio and fine: all 120 effects of passes, products, bundles and Sky Tree; the purchase logic; Frostfall and Boreas; daily rewards, gifts and chests (one click on the daily chest is tested again); time away; warp launch and airship (41 checks); training upgrades (30 checks); all 15 wing films; the reveals of all 15 rarities; falls, take-offs, ways home, sky events.

## Still running or open (test chat)
- Screen shapes, speed, memory, walking, pens, bag, sound, two players on one server, all of Reduced Motion, and full playthroughs on PC and phone shape. **Until these are through, the verdict is: not ready to publish.**
- Three things only the real site can show: saving on the real store, a real purchase, a real phone. They need the first private publish and up to 10 invited testers.
- The last save to the cloud. The test chat does it at the end. **Publish only after that.**

## Your part: the site
In this order. "Owner" = only the user may do or decide it.

1. **Account (owner).** Age check, 2-step verification, and either 1,000 Robux for the game (refundable) or two months in a row of Plus/Premium. Source: https://create.roblox.com/docs/production/publishing/publish-games-and-places
2. **Who can play at first. Tell the user this early.** A new public game is open only to age-checked players of 16 and more. Younger ones get in after 100 different plays by very active, age-checked players within 60 days plus a safety check, or for a 50,000 Robux fee that can be asked back after 90 days. The game is made for 8 to 12, so this decides the launch plan. Source: https://create.roblox.com/docs/production/publishing/kids-and-select
3. **Server size: set it to 8.** It stands at 60, and the hub has eight pens. (Creator Hub, the place, Access.)
4. **Name, description, genre.** Name: "Fly & Save Pets!". The genre that fits best is Incremental Simulator. Write the description for children, plain words, only true claims.
5. **Content questionnaire (owner answers, you prepare).** To declare: purchases, random items, mild cartoon fights against storm clouds, no blood. No chat features of our own.
6. **Devices.** Phone, tablet, computer. A controller works except for small things; no tests on a console, so leave Console and VR off.
7. **Icon and thumbnails: only together with the user** ("lets plan that later"). Needed: a square icon of 512 or more and at least one 1920 x 1080 picture. The four in `qa/thumbs` show the old game with six sections; do not use them.
8. **Passes and products.** 7 passes and 14 products, all still with `Id = 0`, so nothing can be bought. The user ticks what to sell in `docs/SHOP_CHOICES.md`. Put pictures, names, texts (`Desc`) and prices from `src/shared/Config/ShopConfig.luau`, leave everything Unlisted on the Shop page, and write each number behind `Id =`. For whatever is not sold at the start, set `On = false`.
9. **Badges, optional.** One for each of the 16 sections, `BadgeId = 0` in `src/shared/Config/ZonesConfig.luau`. The game works without them. Each may cost Robux: check first.
10. **Release day.** Frostfall (two weeks) starts with the first player who is not the owner's friend, a tester too. Ask for the day and put it into `EventsConfig.Frost.StartUnix` (Unix time, UTC).

## Decisions for the user
- **Luck for Robux.** Roblox wants the real chance of every pet, in percent and with the player's luck in it, shown before anything that raises luck is bought: Lucky Wings, VIP, Always Save All 3, Save All 3, the luck potion, the Sky Event. The cash packs may count too, because money buys the Lucky Charm. The game has no such page, and the "1 in N" on the cards is rarer than the truth on purpose (the user's own wish). Choices: (a) a page with the real chances, built by the test chat, then everything can be sold; (b) start without these six (`On = false`) and get clear about the cash packs. Source: https://create.roblox.com/docs/production/monetization/paid-random-items
- **"CALL THEM BACK!"** shows children a button with a running timer that sells Save All 3 for 19 Robux. It may be seen as pressure; keep it, slow it down, or leave it out.
- **Release Bundle.** Two buyers in the same second can make a No. 1,001 of "only 1,000". Accept it or word it differently.
- **Private servers.** Only possible once the game is public.

## Rules
- **Studio belongs to the test chat.** Do not start or stop Play, do not save, do not sync. If you need something in Studio, write it into the list below.
- Files you may change: the `Id` and `On` fields in `ShopConfig.luau`, `BadgeId` in `ZonesConfig.luau`, `Frost.StartUnix` in `EventsConfig.luau`, `docs/SHOP_CHOICES.md`, and this file. Everything else in `src/` and `tools/` is the test chat's.
- Ask the user, and wait for a yes, before: making the game public, publishing a version, creating passes or products, spending Robux, changing account settings, inviting people. Passwords, age check and codes are typed by the user.
- Commit and push finished work by yourself: `git add <the files by name>`, never `git add -A`, nothing from `qa/`; author `kg-sato`, at most two plain sentences, no mention of an AI; then `python tools/push.py`.
- No worktrees, no new game features, nothing taken away that the user did not ask for. Plain everyday words with the user.
- If an update breaks something later: Creator Hub, the place, Version History, Restore, then Restart servers.

## Notes between the two chats
Write here what the other side has to know (newest first).
- 27 December, test chat: nothing yet.
