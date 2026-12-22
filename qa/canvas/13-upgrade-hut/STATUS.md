# Sky Tree (upgrade hut): next steps

One line per ask: `- [ ] ask — status — next step`. Status is asked, in progress, review (done, waiting for the owner) or done (tick the box too). Canvas Studio shows this list in the feature's section and adds a "Needs edit" line when the owner marks a card.

- [ ] "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade there" — review — v2 is built and checked in Play: the screen is now a radial skill tree on the Pets screen's TSR window with the tilted 3D stat card (the Needs edit line below), the hut's boughs carry leaf canopies, and a buy now shows a short scene at the hut. The arrival scene is unchanged (v1-arrive cards). Owner: look at the v2 cards and mark what to change.
- [ ] The hut's look — review — v2 puts leaf canopies on the crown (blue, the wings) and on the tips of both side boughs (green for the pens, violet for the pets) in `tools/art/hub_shops.py` (HubSkyTree), re-uploaded through `tools/hub_props_swap.py` as asset 89823166982709 (v2-hut-hub-pc, v2-prop-views). Owner: say if the canopies should be fuller or another colour.
- [ ] Gating between branches (open question) — asked — No twig waits on another, so nothing that can be bought today is blocked. If the owner wants a real tree (for example Bag Size only after Lucky Charm 3), say which links; it changes `HubServer` BuyLevel too.
- [ ] Name and sign (open question) — asked — "SKY TREE" with "Upgrades!" or "N UPGRADES READY!" under it. Rename in `Hub.luau` (buildSkyTree), `WorldBillboards.luau` and the screen title in `HUDController.luau` SCREENS.
- [ ] Placement (open question) — asked — East of the Wing Shop, flush beside it. It is the only spot within 3 s of Spawn that passes every hub rule, and it leaves the hub one-sided (the west has only the Daily Gift). Moving it means freeing room (for example a smaller Wing Shop deck).
- [ ] Acting on every buy (open question) — review — v6: the first buy after the window opens gets the short film in the hub; the next ones in that opening, and any within 25 s of the last film, play in the window, so quick buying is never slowed (v6-film-buy-pc, v6-buy-pc). Owner: say if every buy should get the film, or none.
- [ ] The HUD toast on every buy (open question) — review — v2: a Sky Tree buy shows no HUD toast and no screen flash; the tree's bloom stays (`HUDController` asks `SkyTreeScreen.Quiet()`, true for a few seconds after a Sky Tree buy). A level bought anywhere else keeps both. Counted in Play: no new toast after the buys.

## What was built

| Piece | Where |
|---|---|
| Hut prop (sculpted stud tree: bark trunk with roots, a glowing vine, a hand rune, three feather boughs as the three groups, leaf canopies on the crown and bough tips since v2, fruit lamps, deck) | `tools/art/hub_shops.py` (HubSkyTree), uploaded as asset 89823166982709 (v1: 85597571742191), `ReplicatedStorage.Assets.Props.HubSkyTree` |
| Placement | `WorldConfig.Hub.SkyTree = (62.68, 2, -87.67)`, built by `Hub.luau` buildSkyTree with its own footprint (`local TREE`), prompt "Upgrade" |
| Moving parts | `HubAmbience.luau`: the side boughs sway (RIGS HubSkyTree) and feather leaves drift off the crown |
| Screen | `src/client/UI/SkyTreeScreen.luau`, registered in `HUDController.luau` SCREENS as "SkyTree"; v2: radial tree, `Kit.card3D` stat card, Part E scene "SkyTreeBuy" |
| Prompt and sign | `WorldBillboards.luau`: the prompt plays the arrival scene and opens the screen; the sign counts the upgrades the player can buy now |
| Layout gate | `tools/hub_layout_check.py` knows the Sky Tree (its footprint, the gate column's real turned plinth, flush neighbours on one row) |
| Captures | `tools/sky_tree_shots.py` (Play) and `--canvas` (these cards) |

Economy unchanged: every price, effect and level count is `ShopConfig.Ladders`; every buy is HubAction "BuyLevel", checked by the server.

## v2 (2026-12-18): a radial tree in the TSR style

The owner's canvas mark called the v1 screen "way too linear": five straight poles of small dots. Skill trees in shipped games branch out from a centre instead:

- Sorcerer King's tech tree starts from one central node, with a branch per category in its own colour ([dev journal](https://forums.sorcererking.com/541522/dev-journal-116-the-tech-tree-in-the-room)).
- Path of Exile's passive tree is radial, and PolyShift groups its skills as a hub with satellite clusters ([PolyShift devlog](https://chawon.itch.io/polyshift/devlog/849962/development-log-3-skills-and-the-skill-tree)).
- Talent trees (Torchlight 2, WoW) unlock in tiers along each branch ([Tuts+ primer](https://code.tutsplus.com/lets-spec-into-talent-trees-a-primer-for-game-designers--gamedev-6691a)).
- Roblox developers advise hiding far-off nodes on big trees, and warn that heavy glow hurts readability ([big skill trees](https://devforum.roblox.com/t/skill-tree-design-for-big-skill-trees/3586195), [skill tree GUI feedback](https://devforum.roblox.com/t/looking-for-feedback-on-skill-tree-gui/3055625)).

What v2 shows (the economy is unchanged: the tree still sells only the five ladders' levels):

- A gold hub medallion at the root (with the owned/total level count on big screens).
- Three thick boughs in the group colours (pens green, wings blue, pets violet) that fork into the five upgrade tiles. Each tile is a TSR rarity tile with the upgrade's icon and a name plate as wide as its word.
- From each tile a short curved chain of level nodes:
  - the last owned level, filled in the bough's colour;
  - the next level, big and pulsing, with its price;
  - one or two locked levels;
  - a "+N" cap for the rest. The cap is left off only on a panel too short for it; the tile's chip and the card still count the levels.
- The layout is fitted to each window size. A few fan shapes are tried, and the first one wins that has no overlaps, nothing off the panel and no name plate shorter than its word. The screen's `Layout` attribute names any fault that is left.
- The right card is the Pets screen's tilted 3D stat card (`Kit.card3D`). It is filled from the shared TSR kit in `ScreenKit` (tile, pills, text styles and the Lime buy button).
- A buy plays a short scene at the hut (Part E), then the bloom and the count-up in the window. There is no HUD toast or screen flash.

## v2 checks (2026-12-18 and 19, Play in Studio, capture runs 3 to 7; the cards are from run 7)

- 0 script errors in each run.
- UIValidate 0 on Screens and HUD, PC 16:9 and phone 20:9.
- UI probe on PC and on the phone: 0 small tap targets, 0 small text, 0 overlapping buttons, 0 offscreen, 0 clipped, 0 low contrast.
- Price and cap pills: 0 overlapping, 14 on PC (before and after the buys) and 11 on the phone.
- Layout faults (the screen's `Layout` attribute): PC 1099x683 px, shape 1, 0 faults. Phone 471x197 px, shape 2, 0 faults; three of the five +N caps do not fit there and are left off.
- Part E on PC: touch 0.01 s, climb 0.48 s, flash 1.02 s, end 1.6 s plus the capture hold. The window came back, with 0 HUD toasts. On the phone the window came back too.
- Arrival scene unchanged: look 0.00 s, touch 0.67 s, climb 1.38 s, end 2.28 s.
- Hut prop: Blender CHECK PASS (10,668 tris). Hub build 141 parts, 0 warnings. `tools/hub_layout_check.py` all PASS. z-fight scan n=0.
- `tools/ship.py SkyTreeScreen --no-smoke`: sync, tables, gate0 and compile OK (113 scripts, 0 errors).
- A quick second buy stays in the window. Runs 6 and 7 pressed Training 14.3 s after the beat ended (the client's own clock): no new scene, the window stayed open, 0 toasts (v2-buy-a-pc). In runs 4 and 5 the press came 25 to 34 s after the beat, because MCP calls took 3 to 5 s each that night. Those buys played their own short scene, as the 25 s rule says.

## Fixed after the v2 captures

- The capture hold on the flash tripped Cinematics' watchdog (Seconds + 3), and a cut scene does not reopen the window. `Buy.Seconds` now counts the hold.
- The beat's camera sat just behind a hero who bought from the prompt, about 14 studs out, so their back filled the frame. It now stays 10 studs behind the hero and swings wider.
- On the phone the +N caps left the panel. A chain now drops its cap only when no turn of it fits.
- Rounding flagged the hub itself as off the panel on PC, so every shape counted one fault. The bounds check now allows half a pixel.
- After a buy inside the window, a slide tween's last frame could land after the chain snapped back into its slots. In run 6 Training 4/15 then showed "5" and "6", with its owned node shrunk into the tile, until the window was rebuilt. The slide's tweens are now cancelled before the snap; run 7 shows 4 and 5.
- The capture script now reads back every QA flag and gives each Studio call a time limit (two calls hung for minutes). It waits for the "NEW WINGS!" offer card to close before the hut shot. It presses the quick second buy right after the window returns and logs the client's own gap since the beat (QA attribute `QASkyTreeBeatEnd`). The quick-buy card is written only when that run shows no new scene.

## v1 checks (2026-12-18, Play in Studio)

- 0 script errors over a session with 9 buys (seven set up through the remote, Pen Income 3 and Pen Space filmed on PC, Lucky Charm 2 on phone).
- UIValidate 0 on Screens and HUD, PC 16:9 and phone 20:9.
- UI probe on the phone: 0 small tap targets, 0 overlapping buttons, 0 offscreen, 0 clipped. The one low-contrast line is the shared title shadow in ScreenManager, not this screen.
- Price bubbles: 0 overlapping and 0 moved off their node's height, on PC before and after the buys and on the phone.
- Arrival scene ran every beat: look 0.00 s, touch 0.66 s, climb 1.38 s, end 2.28 s.
- Hub: `tools/hub_layout_check.py` all checks PASS; z-fight scan n=0.

## v1: fixed after the first Play captures

- Lucky Charm's price was hidden under Bag Size's: both aimed into the same gap. The bubbles are now placed together, every bubble beside its own node.
- On a phone the 49 level dots were 49 tiny tap targets. There a tap on a twig's column now selects it and shows its next level.
- The one-level Pen Space column was too short to tap on a phone (36 px). Every column is now at least 0.3 of the tree's height.
- The arrival's over-the-shoulder shot sat inside the hero's wings. It now rides above the wing tips and wider.
- The count-up after a buy spilled onto the next twig. It now takes the price bubble's spot.
- [ ] Needs edit: v1 · the Sky Tree screen on a 20:9 phone (v1-tree-phone.json): The tree is way too linear. Look at the structural design of skill trees in other games. The UI itself also needs work. Make it in the TSR style of UI. Have the 3D side panel look too — review — v2 rebuilds the screen as a radial skill tree in the TSR style: a central hub, three colour-coded boughs that fork into the five upgrades, each upgrade a TSR tile with a short curved chain of levels (owned, next with its price, the next locked ones and a +N cap), and the Pets screen's tilted 3D stat card on the right (v2-tree-pc, v2-tree-phone; research and layout under "v2" below). Owner: mark what to change.
- [ ] "The sky tree screen isnt expanded enough, there arent enough upgrades and it looks too small. It should have ~50 upgrades by the end" (2026-12-19) — review — v3b (phone first): the tree fills the whole panel and fades softly into it at the edges; on a phone the card is a drawer that slides in when a node is tapped, so the tree opens with 10 levels in view (v3: 5) at 44 px taps, its price bubble in view; PETS branches are lilac with a dark rim, the card's level row shows levels owned and a far node can be centred; owner: review v3b-tree-pc, v3b-tree-phone and v3b-node-phone
- [x] "Keep 10" (2026-12-19) — done — phone Sky Tree opens with 10 nodes; no phone-only layout
- [ ] "Actually, make it a hover / drag type tree so you can zoom out and zoom in aswell as pan so we can add more later too" (2026-12-19) — review — v4 makes the tree a map: the wheel zooms about the cursor, a drag pans with a fling and a rubber band, pinch zooms on touch, the top bar has zoom out, zoom in and whole-tree buttons, zoomed out the branch names stand big, and on PC a hovered node lifts with a small card and its path lit gold; the branches come from ShopConfig through an automatic layout, shown on a 100-level test tree; owner: review v4-tree-pc, v4-hover-pc, v4-zoomed-out-pc, v4-tree-phone and v4-big-tree-test
- [ ] Needs edit: v4 big tree test (v4-big-tree-test.jpg): The design of thisw uppgrade tree looks too linear as they are all approaching in straight lines and do not really relate back to the final idea of our game. It would be great if there was a wing motif or something similar in the design of this — review — v6: a real skill tree again. Its boughs are painted, curved and tapering, they grow out of the gold heart and spread like the bones of two wings, with the level nodes on them; no straight line is left. The wing itself is behind it: see the next line. Owner: check v6-tree-pc, v6-tree-phone, v6-looks, v6-buy-pc
- [ ] "For the tree, I meant it more as if the skill tree upgrades also upgraded the background wings, not that each upgrade became a feather." (2026-12-21) — review — v6: behind the nodes stands one big pair of wings that every level improves: it grows, gets brighter and takes on the next look from the shoulders outwards, and every seventh level it folds up and bursts open as a new pair (fledgling, white feathers, prism, thunder, magma, crystal, galaxy, Olympian). A buy sends its light down the bough into the heart and out along the wings. Owner: check v6-tree-pc, v6-tree-phone, v6-looks, v6-buy-pc
- [ ] "remake most if not all of the animations ... paced way too fast and arent cinematic enough" (the Sky Tree) — review — v6: walking up to the tree is a film of 4 s (dusk falls, the three lights climb the bark, the wings of your tree open behind it at night), and a bought level is one of 2.75 s (the light runs out along its bough, the wings stand over the whole hub, the light sinks into the hero's hand and arrives in the window's wings). A tap skips both. The first level of a group and every new look of the wings have the big film of the v7-film cards. Owner: check v6-film-arrive-pc, v6-film-buy-pc
- [ ] "Think a whole action movie scene setup, not a short film" (the Sky Tree: a group's first level, and a level that changes the wings) — review — v7: the big buy film. The hero walks out onto a floating island under the tree, takes the medal of the upgrade and presses it into the gold heart; the light runs out along the bough and he rides the gust up in front of the giant wings. A first level is 10 s; a level that brings a new look is 13 s: the old wings close round the tree, burst open as the next pair and the whole sky changes with them. A tap skips it, and right after another one it is a 4 s cut. Owner: check v7-film-tree-pc, v7-film-evolve-pc, v7-film-looks-pc, v7-film-short-pc, v7-film-tree-phone (sound and a real phone are not checked)
