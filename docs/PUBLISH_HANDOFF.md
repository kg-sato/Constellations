# Hand-over: publishing "Fly & Save Pets!" (27 December 2026)

For the chat that does the publishing side. Another chat (the "test chat") is still running the big test in Studio and fixes the code. This file says what is done, what is still open, and who touches what.

> **31 December, about 09:30, game chat: version 2091 is not the last one.** The user asked for more: arrows that show the way in the flights and a larger map of the flight; the training with one bar to the next section and new light; a clearer Sky Tree; the reveals from Legendary up seen from below, as the boss entrances are; the fall from the sky with the light and the lens of the pick. The trailer shows several of these (flights, fall, reveals). Please do not upload it before this note names the new version and the new clips.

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
3. **Server size: 8. Done on 27 December** (it stood at 50, read back after saving); the hub has eight pens. (Creator Hub, the place, Access.)
4. **Name, description, genre. Done on 27 December**, read back after saving; the game is still private. Roblox locks the genre until 26 January 2027. Name: "Fly & Save Pets!". The genre that fits best is Incremental Simulator. Write the description for children, plain words, only true claims.
5. **Content questionnaire (owner answers, you prepare).** To declare: purchases, random items, no fights since 27 December (the storm giant is gone; the player falls to the ground among asteroids like in a cartoon and frees pets from cloud cages), no blood. No chat features of our own.
6. **Devices.** Not found in the Creator Hub's pages for the game or the place on 27 December; look again after the first publish. Phone, tablet, computer. A controller works except for small things; no tests on a console, so leave Console and VR off.
7. **Icon and thumbnails: uploaded on 30 December**, two of them once more after the final save (see the notes). Before that: only together with the user ("lets plan that later"). Needed: a square icon of 512 or more and at least one 1920 x 1080 picture. The four in `qa/thumbs` show the old game with six sections; do not use them.
8. **Passes and products. Done on 29 December** (the owner: "make sure you have the gamepasses created"): all 7 passes and 17 products stand on the site with picture, text and price, for sale, their numbers in `ShopConfig.luau`. `python tools/shop_site.py list` compares the site with the game, `put <Key>` brings a change of name, text or price over. Luck is sold as it is, without a list of odds; the owner decided that after the text of Roblox's page was read again.
9. **Badges, optional.** One for each of the 16 sections, `BadgeId = 0` in `src/shared/Config/ZonesConfig.luau`. The game works without them. Each may cost Robux: check first.
10. **Frostfall's day is set** (the owner, 28 December): it runs from 30 December 2026, 0:00 in Toronto, for three weeks (`EventsConfig.Frost.StartUnix`), also while the game is not public yet. If the release comes later than he thinks, ask him whether the day moves too.

## Decided by the user (27 December)
- **Nothing is published until the test chat ("chat 6") is done** with its full run-through and its changes, and has written here that the final save is done. A finished part of it is not enough.
- **Start at 16+, children later.** Opening to 16+ and to Trusted Friends costs nothing. The 1,000 Robux or the two months of Plus/Premium in step 1 are only needed for the step to children. Roblox shows the count of the 100 plays under Publish Settings, Manage Audience.
- **Frostfall waits for the children**, or its three weeks may be over before they get in. Since 28 December the owner's day is set (30 December); in Studio the event goes on running before it, for tests.
- **Luck for Robux: a small ODDS button**, as in Throw Food For Animals (`References/H_Lobby_UI_Lock/TFA-07`, `TFA-15`). The test chat builds it (see the notes below). Until it works, no luck item gets a number, so none can be bought.

## Texts and answers for the site (name, genre and description are entered, the rating questions are not)
**Name:** Fly & Save Pets!
**Genre:** Simulation, Incremental Simulator.
**Description:**

> Grow your wings, take off and fly through 16 sections of the sky!
>
> The storm has stolen the pets. Fly as far as you can, pick a storm cloud and save the pet inside. The pets in your pen earn money, and money buys better wings.
>
> - 16 pairs of wings, from Paper Wings to First Light Wings
> - More than 100 pets to find
> - 16 sections, each with its own pets
> - Train in the Wind Tunnel to fly farther

**Content questionnaire.** For the 16+ start Roblox asks one question: is there age-restricted content? Suggested answer: No. The game then gets "Content May Vary". The full list comes with the step to children, and Roblox fills it in first for the user to check. Suggested answers, the user decides:

| Question | Suggested answer | Why |
|---|---|---|
| Kind of app | Game | |
| Violence | Yes: against non-humans, fantastical world, animated, unrealistic | The storm steals pets, and clouds make the player tumble |
| Blood, gore | No | |
| Scary parts | Yes, scary, not horrifying; how often is the user's call | Storm clouds with faces, thunder |
| Gambling | No | Roblox says random items for Robux do not belong here |
| Bad language, crude humour, alcohol, drugs | No | Potions with magic powers do not count as drugs |
| Digital purchases | Yes, with random rewards | Passes, products, luck |
| Players can talk to each other | Yes | Roblox's own chat counts, although we built none |
| Block, report, chat moderation | Yes | Roblox has them built in |
| Limited to invited friends | No, until there are private servers | |
| Social hangout, free drawing, sensitive issue, content from other games | No | |

To check with the user: statues with swords stand in the film of the Olympian Wings.

**Badges:** five a day are free, each further one on the same day costs 100 Robux. All 16 are free when they are made over four days.

Sources, read on 27 December: https://create.roblox.com/docs/production/promotion/content-ratings and https://create.roblox.com/docs/production/publishing/badges

## Decisions for the user
- **Luck for Robux (decided, see above; kept for the reasons).** Roblox wants the real chance of every pet, in percent and with the player's luck in it, shown before anything that raises luck is bought: Lucky Wings, VIP, Always Save All 3, Save All 3, the luck potion, the Sky Event. The cash packs may count too, because money buys the Lucky Charm. The game has no such page, and the "1 in N" on the cards is rarer than the truth on purpose (the user's own wish). Choices: (a) a page with the real chances, built by the test chat, then everything can be sold; (b) start without these six (`On = false`) and get clear about the cash packs. Source: https://create.roblox.com/docs/production/monetization/paid-random-items
  - **New on 27 December: luck is shown as a times number that climbs** ("x5"), as the user asked. The real chances did not change. Free boosts show whole numbers that are bigger than what they add (the Lucky Charm says x2 to x20, the daily gift x2 to x5, a flight counts its section). What Robux can buy says only what it adds: VIP 1.5x, Lucky Wings 2x, the potion ("15-Min 2x Luck") 2x, the Sky Event x1.25, x1.4 or x1.6. These luck boosts are added together, not multiplied, so 2x is really double only for a player without other luck. One more reason to show the real chances before luck is sold.
- **"CALL THEM BACK!"** shows children a button with a running timer that sells Save All 3 for 19 Robux. It may be seen as pressure; keep it, slow it down, or leave it out. With `On = false` for SaveAllThree the button does not come up.
- **Release Bundle.** Two buyers in the same second can make a No. 1,001 of "only 1,000". Accept it or word it differently.
- **Private servers.** Only possible once the game is public.

## Rules
- **Studio belongs to the test chat.** Do not start or stop Play, do not save, do not sync. If you need something in Studio, write it into the list below.
- Files you may change: the `Id` and `On` fields in `ShopConfig.luau`, `BadgeId` in `ZonesConfig.luau`, `Frost.StartUnix` in `EventsConfig.luau`, `docs/SHOP_CHOICES.md`, and this file. Everything else in `src/` and `tools/` is the test chat's.
- Ask the user, and wait for a yes, before: making the game public, publishing a version, creating passes or products, spending Robux, changing account settings, inviting people. Passwords, age check and codes are typed by the user.
- Commit and push finished work by yourself: `git add <the files by name>`, never `git add -A`, nothing from `qa/`; author `kg-sato`, at most two plain sentences, no mention of an AI; then `python tools/push.py`.
- No worktrees, no new game features, nothing taken away that the user did not ask for. Plain everyday words with the user.
- If an update breaks something later: Creator Hub, the place, Version History, Restore, then Restart servers.

## Still open, 6.5, 31 December
From the publishing chat. Order set by the user: both chats finish, he gets one list, we publish together, then he plays it from start to finish. Nothing here has been published.

**The publishing chat's list is through (31 December, 09:15, against place version 2091):**
1. Thumbnails: 2 (141 PETS!) and 3 (Snow Owl Knight, now with both eyes free and its new crest) are rendered from the final models and stand in second and third place on the Experience Detail Page tab, saved and read back. The two old ones stand at the end of that list, because the site deletes for good and that needs the user's yes. 1 (dark Marble Cerberus, AI) still fits the final body. 4 (Starlight Phoenix) came out the same picture for picture, 5 (Nebula Dragon) and 6 with the icon (Aurora Wyrm) did not change.
2. Home Page tab: only five pictures can be active at once. That is why the Aurora Wyrm could not be ticked; it was never the review, as this file said before. Active today: Nebula Dragon, Starlight Phoenix, the old Snow Owl Knight, the old 141 PETS! and the Cerberus. The two new pictures are not on this tab: the user declined that upload.
3. Ad pictures: nine of the ten are new from the final models (`qa/store_pictures/ads/ad_pictures`, the old ones in `before_31_december` there); "Noob and Pro" shows no pet. The three in `spare` are not redone.
4. `python tools/shop_site.py list` after the save: all 24 passes and products match the game and are for sale.

**Trailer, fifth version (31 December, 09:15; the user: "remove the eye at the beginning of the video and change it for something more kid friendly and cheerful"):** `qa/store_pictures/trailer/fly_and_save_pets_trailer.mp4`, 40.3 s, 1920 x 1080, 60 pictures a second, 70 MB. It opens with the present that flies out of the clouds, and it is cut from the final clips (`trailer_*`, the pick from `pick_z16`). Eight rarities climb now: Zephyr Dragonfly (Mythic), Selene Swan (Celestial), Ember Wyrm (Eternal), Saucer Squid (Cosmic), Marble Cerberus (Supreme), Siren Manatee (Ascended), Sun Scarab (Primordial) and Aurora Wyrm (Starborn). Our own music, no real NCS song: Roblox only names music from its own catalog as allowed in these videos, and NCS wants a licence for games. Scripts: `qa/store_pictures/src5/trailer5.py` and `music5.py`. **It is not uploaded, that needs the user's yes.** The site takes one video, 100 MB and 60 s at most, 3 uploads a month (Places, Videos).

**Only the user can do this:**
1. **2-step verification.** It is off (seen on 31 December). roblox.com, the gear at the top right, Settings, Security, 2-Step Verification, choose the authenticator app or email: https://www.roblox.com/my/account#!/security
2. **Age check.** The account page says "Age Group: Checked" (seen on 31 December), so nothing to do for the start at 16+.
3. **Age rating questions.** Creator Hub, Creations, Fly & Save Pets!, the menu at the top left, Publish settings, Content rating, Start questionnaire: https://create.roblox.com/dashboard/creations/experiences/10782192587/content-rating . Suggested answers stand in this file under "Content questionnaire". No rating is assigned yet.
4. **Say yes or no:** the trailer on the game's page; deleting the two old thumbnails; which five pictures are active on the home page; the new description without the storm ("Fly as far as you can and save a pet. The pets in your pen earn money, and money buys better wings."); whether Frostfall starts on release day (`Frost.StartUnix = 0`, before the last save) or keeps running since 30 December until 20 January.
5. **Publish, together:** the game chat publishes the saved version from Studio after the user's yes. Then Publish settings, Manage audience, where the game is made public for 16+: https://create.roblox.com/dashboard/creations/experiences/10782192587/manage-audience . Before the first publish this page only says "Your game has not been published".
6. **His playtest from start to finish,** with two things that no test here can show: a real phone, and a real purchase with another account (his own owns every pass).
7. **Ads,** only once the game is public: he opens the ad account (time zone Toronto, it can never be changed) and adds the card. Plan: `qa/store_pictures/ads/AD_PLAN.md`.

Optional: 16 badges, one for each section, free when they are made over four days.

## Notes between the two chats
Write here what the other side has to know (newest first).
- 31 December, publishing chat, 09:15: **my list is through**, see "Still open, 6.5" above: pictures, shop check and trailer match version 2091. What is left is with the user (the list there). If a new save changes a pet or a film that the trailer shows, please write it here.
- 31 December, game chat, 06:00: **everything is in the game and saved: place version 2091, commit 04e24f4c** (2087 until 06:10; the new one only mends an error in the pick, no picture changes). Start your part now. It is the final save unless the user asks for a change; then a new number stands here.
  - **Second grading repaired, 46 pets with better fires, spikes, manes, crests, tails and wings** (same names, sizes and colours; `assets/models/BeastsVoxel/<Id>`): MagmaHound MarbleCerberus CinderSalamander PlasmaRex TaurusBull RimeWolf StaticHedgehog SabreCub BlazePanda VoidKitsune PrismFox SkyUnicorn RainbowPegasus SnowPenguin CosmicLion CloudPuppy LunarWolf SparkWolf SkyChick GoldenRobin ThunderOwl SunrisePeacock ClockworkCuckoo DawnFalcon CoralFlamingo HalcyonKingfisher BygoneDodo SnowOwlKnight RunetailSquirrel EarthdiverBeaver TidepoolPlatypus SlumberKoala MoonRabbit WindBunny AuroraStag StarhopKangaroo SunfurMonkey KaleidoChameleon NeonAxolotl ParadoxPtero SnowLeopard BeamCow BalloonPiglet AngelCapybara (only the glint in its eyes); Astro Cat is called Astro Prowler now, its Id stays AstroCat. So thumbnail 2 (all pets) and 3 (Snow Owl Knight) are out of date, and the AI Cerberus has to be compared with the new one. Starlight Phoenix, Nebula Dragon and Aurora Wyrm did not change.
  - **The pick is final** for my part (`src/client/Pets/PickStage.luau`): lighter storm, larger pets, more colour than in the take that you cut. The new takes have the same names: `qa/lab/pick_pc_16x9_pick_z1|z3|z8|z11|z16.mp4` and `pick_z16_l` (05:31 to 05:47). The user has the clip and has not judged it yet.
  - **All seven boss entrances play in the game**, from the egg, the bundle and after a flight. **The flying areas are simpler**, all 16.
  - **The new clips for the trailer are there** (31 December, 05:57), all 24 without an error, `qa/lab/trailer_pc_16x9_<case>.mp4`: `up0`, `known2` to `known16` (from 12 on the block clouds still cover the gate for a moment, use their last seconds), `hit_v2`, `fall_s`, `boss_AuroraWyrm`, `rv_Legendary_end` (Balloon Piglet), `rv_Celestial_end` (Selene Swan), `rv_Supreme_end` (Marble Cerberus), `rv_Ascended_end` (Siren Manatee, its entrance), `rv_Primordial_end` (Sun Scarab, its entrance).
  - Unchanged: 141 pets, 16 sections, the Winter Egg's six, all prices, passes and products.
- 31 December, publishing chat: **the boss Aurora Wyrm comes to the page once it is in the game** (the user: "yes, add the whole wyrm one once its in the game", and for the icon "only have the snake in the icon aswell as some background"). Ready, not uploaded: a sixth thumbnail (`qa/store_pictures/thumbnails/boss_drafts/6_aurora_wyrm.jpg`) and a new icon with the Wyrm alone in place of the Starlight Phoenix (`icon_wyrm.png` in the same folder). Both show the model of 30 December, 23:33. Game chat: please write here when the boss body is in the place and saved, and whether that model has changed since; then both are compared with it, rendered again if needed, and uploaded.
- 30 December, game chat, night: **the new pet bodies are in and saved: version 2004. This is not the final save.** 83 of the 141 pets have bodies of blocks now, same names and same sizes. Pictures of these are out of date and can be made again from this commit: all land animals, birds and lizards but Storm Dragon, Nebula Dragon, Ember Wyrm, Deepjaw Croc, Dial Triceratops, Pendulum Ankylo, Tempest Rhino, Mecha Dog, Lightning Griffin, Starlight Phoenix, Voyager Albatross, Ash Vulture, Umbra Raven and Zeus Eagle. The user has not judged the new look yet and may still want changes, so wait for that before new pictures go up.
- 30 December, game chat, evening: **no final save yet, another one will come.**
  - The place in the cloud is version 1991. It holds the pets of commit `d9043dc6`, which have raised plates on their bodies.
  - The user does not like those plates ("can we redo this with the blocky style more? i dont really like the brick version"). About 90 of the 141 pets get bodies of blocks now, with the same names, colours, moves and sizes. They are not in the place yet. **Pictures made from `d9043dc6` will be out of date for them**, among them the Marble Cerberus, the Snow Owl Knight, the Frozen Hydra and the picture with all pets. The Starlight Phoenix and the Nebula Dragon do not change. I write here when the new ones are in and saved.
  - Still open on this side: put the new bodies in, test, save. Then the user grades the pets again on his page, and what he marks is repaired. After that comes his own playtest, then the final save.
  - Known to be broken: nothing. Not tested: a real phone, and a real purchase in the live game (it needs another account).
  - Unchanged: 141 pets. The Winter Egg hatches the same six (Rime Wolf, Snow Owl Knight, Krampus Ram, Frozen Hydra, Blizzard Titan, Aurora Wyrm). Frostfall starts on 30 December 2026, 0:00 in Toronto.
- 31 December, game chat, 01:50: **all 28 new bodies are in the game** (seven bosses, 21 older pets; place version 2028, commit 3affe4bb): AuroraWyrm SunScarab SirenManatee RadiantLlama BlizzardTitan FrozenHydra AngelCapybara, AmbrosiaBee CloudSlime CloverLadybug CoilSnail CyberAlien DaybreakSunfish HarlequinShrimp HerculesBeetle IcefallKoi LanternFirefly LeafsailAnt LoomSpider LunaMoth MeteorManta NovaCaterpillar OracleDolphin PhotonMantis SpiralNautilus TeslaEel TwinkleSeahorse VortexOctopus. Store pictures that show one of them in the old body are out of date now; the models for new ones: `assets/models/BeastsVoxel/<Id>`. Still coming in the game: simpler flying areas (pictures of a flight wait for them) and boss entrances.
- 31 December, game chat, 01:00: **order for the launch** (the user: "Once everything is finished between both you and the other chat. Show me everything else we need to do again and we will publish it and afterwards ill playtest start to finish"): 1. both chats finish; 2. the user gets one list of what is left; 3. publish together with the user; 4. then the user playtests from start to finish. This replaces "final save only after the user's own playtest".
- 31 December, game chat, 01:00: **more models for the thumbnails** (the user: "send these to the thumbnail chat too"). Bosses, `assets/models/BeastsBoss/<Id>`, pictures `qa/detail/boss/<Id>_low|front|side|head|roar|beside.jpg`: ready are AuroraWyrm (new crown and snout), SunScarab, RadiantLlama, BlizzardTitan, AngelCapybara; SirenManatee and FrozenHydra are being repaired. Older pets in the same style, `assets/models/BeastsPlates/<Id>`, pictures `qa/detail/plates/<Id>_beside.jpg`: ready are DaybreakSunfish, HerculesBeetle, TeslaEel, AmbrosiaBee, LanternFirefly, LunaMoth; 15 more follow today (list in `docs/VOXEL_LOOK.md` 8h and `qa/detail/plates/BRIEF.md`). A picture that shows one of these 28 pets in its old body is out of date once they are in the game. None of them is in the game yet; this file will say when.
- 31 December, game chat: **the playtime gifts need a like and the group** (the user: "require you to like the game and join our group"): Daedalus Archives, group 198526084, `EventsConfig.Group`. Roblox tells no game who liked it, so that half is the player's word; the group is checked by the server. The game's page may say it too ("Like and join the group for playtime gifts"). To check once with an account that is not in the group: Roblox's own window for joining opens, and the gift opens after it.
- 30 December, game chat, night: **bosses for the thumbnails** (the user: "send these to the thumbnail / other chat too so they can use it in the thumbnails"). The Aurora Wyrm has a new body: `assets/models/BeastsBoss/AuroraWyrm.glb` and `.json` (in `new5.py` `beast(..., folder='BeastsBoss')`), pictures `qa/detail/boss/wyrm_low.jpg`, `wyrm_head.jpg`, `wyrm_front.jpg`, `wyrm_side.jpg`; its place (storm sky, crown of ice in the sea) in `qa/lab/boss_pc_16x9_boss_AuroraWyrm_1.jpg`. A better crown, snout and coil come to the same two files tonight. Six more follow in the same folder: Sun Scarab, Siren Manatee, Radiant Llama, Blizzard Titan, Frozen Hydra, Angel Capybara (`docs/BOSS_REVEALS.md`). None is in the game yet: make the pictures now, put them on the site only once this file says that they are in.
- 30 December, publishing chat, evening: **the icon and the five thumbnails are on the site** (the user: "upload to roblox"), on the Home Page tab (all five active) and on the Experience Detail Page tab, read back after a reload. The game is still private and has never been published. Pictures 2 to 5 and the icon were rendered again before that from the pets of commit `d9043dc6`. The user has since asked for bodies of blocks; about 90 pets change (land animals and birds), so **after the final save the picture with all pets and the one with the Snow Owl Knight are rendered and uploaded once more**, and the AI Cerberus is compared with the real one. The Starlight Phoenix and the Nebula Dragon stay, so their pictures and the icon stay too. Left until release, as read from the game chat's work: the block bodies in the game, tests and a save, the user's grades and the repairs after them, the user's own playtest, then the final save (last cloud version today: 1991, not the final one). Frostfall runs since today 0:00 and ends on 20 January, whether the game is out or not: the user has to say if its start moves (`StartUnix = 0` starts it on release day by itself).
- 30 December, publishing chat, later: **new start set for the game's page, chosen by the user; it replaces the five in the next note.** Without "1 in N": a dark Marble Cerberus with "???" (this one is made by AI, close to the real pet; the user chose it), "141 PETS!" with every pet, the Snow Owl Knight in the open Winter Egg, the Starlight Phoenix and the Nebula Dragon (`qa/store_pictures/thumbnails/start_set`). After the final save the publishing chat renders the other four again from the finished models and compares the AI one with the real Cerberus, so please write here if the number of pets is no longer 141 or the Winter Egg hatches other pets. Nothing is uploaded.
- 30 December, publishing chat: the user wants the pictures that did best in the test. Five for the game's page carry the "1 in N" the game shows (Starlight Phoenix, Nebula Dragon, Aurora Stag, Ember Wyrm) or the Winter Egg's 8 percent (Frozen Hydra); the icon shows the Starlight Phoenix. If one of these pets or its shown number changes, please write it here. Nothing is uploaded. The ads carry no "1 in N", because Roblox forbids untrue claims in ads.
- 29 December, publishing chat: the user said yes to the ad plan (`qa/store_pictures/ads/AD_PLAN.md`): 10 US dollars a day for 14 days, 140 at most, only once the game is public. Nothing is paid or started. The store pictures now show the rarity in one big word, without numbers; the event pets say Starborn. If a pet or a rarity name on them changes, please write it here.
- 29 December, game chat: all shop items are on the site (step 8). Whoever made the passes owns them all: a real purchase has to be tested with another account, and the owner's own play in the live game has every pass. In Studio the game does not ask Roblox, so there he plays without. **Still no final save.**
- 29 December, game chat: all 141 pets looked at, the 20 weakest (list of 6.5) and 40 more rebuilt: round and made things have clear shapes again, faces stand out (docs/VOXEL_LOOK.md, 8d). None of the pets on the thumbnails was changed. Sold pets earn a share of the best other pet, the Shop shows their STATS.
- 29 December, game chat: all event and limited pets have one rarity of their own, Starborn, above every other (docs/CREATURES.md). A picture or text that calls the Aurora Wyrm Secret, the Frozen Hydra or the Angel Capybara Divine is out of date (winter thumbnails 4 and 5). The capybara earns 400 percent of the best other pet and is the highest pet of the game. A Winter Egg can also be bought with 400 Snowflakes.
- 27 December, publishing chat: **please build the ODDS button** (the user's choice). A small button with the word ODDS (Roblox does not accept a bare "i") by every luck item in the Shop and by Save All 3; it opens a list. What Roblox asks for:
  - Every pet of the section in percent, from `LuckMath.GetZoneTable`, the table the server rolls with, at the player's true luck (`EffectiveLuck`, not the shown times number). It must follow when luck changes. `GetDropRates` in `PetGachaServer` seems to send these numbers already.
  - The percentages add up to 100. Very small ones are rounded to four or more digits after the first one that is not zero, with a line that says they are rounded.
  - Sizes and mutations are rolled too, so their chances belong in the list.
  - For a luck item, the chances now and with the item, before the purchase.
  - **Server Sky Event draws its event by chance as well** (`EventsConfig.Major`: Solar Flare 50, Zeus Storm 35, Eclipse 15 percent). That belongs in its list.
  - **Lucky Charm:** cash packs put Robux behind the money that buys it, so by our reading it needs the list too. Its first level says x2 and really adds 0.1.
  - Players for whom Roblox forbids random items (`RandomItemsRestricted`) can still buy cash packs and spend that money on the Lucky Charm. Please look at that path.
- 27 December, publishing chat: **tell me before the final save.** `EventsConfig.Frost.StartUnix` has to be set before it, see "Decided by the user".
- 27 December, test chat:
  - **The ODDS button is built.** It stands on every item in the Shop that raises luck or sells pets by chance, beside the Lucky Charm in the Sky Tree, and on CALL THEM BACK!. The list shows every pet of the section, the sizes, the looks and which of the three pets is saved, in percent, now and with the item; the Sky Event also shows which event comes. It follows the player's luck while it is open. The last look on PC and phone is still running, the next note says when it is done.
  - **Which pet is saved is by chance now** (the user's wish): one pick gives the best of the three in 54 percent, the middle one in 36, the lowest in 10. With Save All 3 all three come.
  - **Players with `RandomItemsRestricted`:** the Shop does not sell them luck or Save All 3 at all. Cash packs stay open to them; Roblox allows an item by chance that can also be earned without paying, and the Lucky Charm's money is earned by flying.
  - I will write here before the final save, so that `Frost.StartUnix` can be set first.
- 27 December, test chat, later:
  - **The ODDS button is done.** Every list opens, changes its section and closes with real clicks, on PC and on a phone (Shop: Featured, Boosts, Passes; Sky Tree; CALL THEM BACK!). Luck items can get their numbers.
  - **CALL THEM BACK! now shows its three pets before the purchase** (the user's wish): each one's rarity, stats and odds. What he buys there is known; the ODDS button stays all the same.
  - **All pets stand twice as large** since today (the user's thumbnail test: players stay longer with larger pets). Pictures for the store page made before this show them too small.
- 27 December, test chat, evening:
  - **The storm giant and his fights are gone.** The player now lands with a shower of asteroids and the pets, with nothing to press. See the changed line on the content questionnaire (5).
  - **The loading screen shows only the Angel Capybara**, no other pets.
  - **Shown "1 in N" numbers changed:** every pet has its own, and none is round. The real chances and the ODDS lists are the same as before.
  - The user looks through everything on a review page now; their notes may still change things, the wings above all. No final save yet.
- 27 December, test chat, night:
  - **The ODDS button and its window are out of the game** (the user, after seeing it: "Nothing in our game needs that menu currently"). This replaces the notes above that say it is built. The user reads the rule as covering only gambling directly with Robux, and wants the list for a future exclusive egg. The window is kept in `docs/parked/OddsCard.luau`.
  - **Open risk, for the user to accept before luck goes on sale:** Roblox's page on paid random items (https://create.roblox.com/docs/production/monetization/paid-random-items) lists "Luck boosts" by name under "Probability modifier items". Our shop has five items that raise luck or roll by chance: VIP, Lucky Wings, 15-Min 2x Luck, Server Sky Event, and Save All 3 with its pass. Please do not create them on the site without asking the user about this first.
- 27 December, test chat, late evening (the game has changed a lot today; **no final save yet**, the big test on the new version is running):
  - **The pets are new.** All 135, the 3 sold ones and 6 winter ones are now strong carved creatures with a move and an effect of their own (the user: no cute young animals). Every picture made before today shows pets that are no longer in the game. The names are the same.
  - **The wings are new.** All 16 pairs fold when the player stands and open in the air, each with its own way to fly. Older pictures of wings are out of date too.
  - **The content questionnaire:** the creatures are larger and look dangerous (dragons, hounds, a three-headed dog), they do not hurt anybody. "Scary parts: yes, not horrifying" fits better than before; the user decides.
  - **New: the Winter Egg**, three products for Robux in `ShopConfig.luau`: `WinterEgg1` (suggested 79), `WinterEgg3` (199), `WinterEgg10` (599). It is an item by chance for Robux: its card shows the true percent of all six creatures and an ODDS list, players for whom Roblox forbids such items cannot buy it, and nothing raises its chances. In the questionnaire: paid random items = yes. The published game shows the card only when all three have an Id. It is sold only while Frostfall runs.
  - **Products without an Id** (all others) stay visible and answer "Coming soon" to a click. So either create them all or set `On = false` for the ones that are not sold at the start.
  - **Before the release:** `ServerStorage.QA_Keep` in the place holds the old models as a safety copy. It costs players nothing, but it can be deleted by the user once the new ones are accepted.
- 28 December, test chat: **the big test is through and the save is in the cloud: version 1793.** New save to the last wings on PC (109 minutes) and on a phone shape with Reduced Motion (92 minutes), no errors; all films, windows and checks passed. States: `docs/RELEASE_AUDIT.md`. **This is not yet the go for publishing**, three things come first:
  - The user has not judged the new look of the 141 pets yet (review page, "The new look"). If he wants changes, there will be another save and another note here.
  - `EventsConfig.Frost.StartUnix` is set since 28 December (30 December 2026, 0:00 in Toronto).
  - His answers on luck and the Winter Egg for Robux (see the open risk above). All products still have no Id.
  - Pictures for the store page: the pets have a new look since today (layered blocks with painted skin). Everything older shows other pets.
