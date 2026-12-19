# Sky Tree (upgrade hut): next steps

One line per ask: `- [ ] ask — status — next step`. Status is asked, in progress, review (done, waiting for the owner) or done (tick the box too). Canvas Studio shows this list in the feature's section and adds a "Needs edit" line when the owner marks a card.

- [ ] "Make another hut similar to the wing upgrades thats basically a skill tree to upgrade there" — review — Built and checked in Play. The Sky Tree hut stands beside the Wing Shop. Its prompt plays a short arrival scene, then opens a skill-tree screen where all five upgrades are bought. Owner: look at the v1 cards (hut, arrival, tree on PC and phone, a buy, the crown) and mark what to change.
- [ ] The hut's look — review — From the plaza the tree's branches read bare: the feather boughs sit behind and beside the trunk, not on the branches (v1-hut-hub-pc, v1-prop-views). If it should look leafy, the next step is feather leaf clusters on the branch tips in `tools/art/hub_shops.py` (HubSkyTree), then a re-upload through `tools/hub_props_swap.py`.
- [ ] Gating between branches (open question) — asked — No twig waits on another, so nothing that can be bought today is blocked. If the owner wants a real tree (for example Bag Size only after Lucky Charm 3), say which links; it changes `HubServer` BuyLevel too.
- [ ] Name and sign (open question) — asked — "SKY TREE" with "Upgrades!" or "N UPGRADES READY!" under it. Rename in `Hub.luau` (buildSkyTree), `WorldBillboards.luau` and the screen title in `HUDController.luau` SCREENS.
- [ ] Placement (open question) — asked — East of the Wing Shop, flush beside it. It is the only spot within 3 s of Spawn that passes every hub rule, and it leaves the hub one-sided (the west has only the Daily Gift). Moving it means freeing room (for example a smaller Wing Shop deck).
- [ ] Acting on every buy (open question) — asked — The screen covers the world, so the hero acts only on arrival (Part A). Acting per buy would need the avatar inside the card.
- [ ] The HUD toast on every buy (open question) — asked — HUDController still shows "<Name> level N!" and the screen flash after each buy, on top of the tree's own bloom (v1-buy-a-pc, v1-buy-phone). Say if the toast should stay quiet while the Sky Tree is open.

## What was built

| Piece | Where |
|---|---|
| Hut prop (sculpted stud tree: bark trunk with roots, a glowing vine, a hand rune, three feather boughs as the three groups, fruit lamps, deck) | `tools/art/hub_shops.py` (HubSkyTree), uploaded as asset 85597571742191, `ReplicatedStorage.Assets.Props.HubSkyTree` |
| Placement | `WorldConfig.Hub.SkyTree = (62.68, 2, -87.67)`, built by `Hub.luau` buildSkyTree with its own footprint (`local TREE`), prompt "Upgrade" |
| Moving parts | `HubAmbience.luau`: the side boughs sway (RIGS HubSkyTree) and feather leaves drift off the crown |
| Screen | `src/client/UI/SkyTreeScreen.luau`, registered in `HUDController.luau` SCREENS as "SkyTree" |
| Prompt and sign | `WorldBillboards.luau`: the prompt plays the arrival scene and opens the screen; the sign counts the upgrades the player can buy now |
| Layout gate | `tools/hub_layout_check.py` knows the Sky Tree (its footprint, the gate column's real turned plinth, flush neighbours on one row) |
| Captures | `tools/sky_tree_shots.py` (Play) and `--canvas` (these cards) |

Economy unchanged: every price, effect and level count is `ShopConfig.Ladders`; every buy is HubAction "BuyLevel", checked by the server.

## Checks (2026-12-18, Play in Studio)

- 0 script errors over a session with 9 buys (seven set up through the remote, Pen Income 3 and Pen Space filmed on PC, Lucky Charm 2 on phone).
- UIValidate 0 on Screens and HUD, PC 16:9 and phone 20:9.
- UI probe on the phone: 0 small tap targets, 0 overlapping buttons, 0 offscreen, 0 clipped. The one low-contrast line is the shared title shadow in ScreenManager, not this screen.
- Price bubbles: 0 overlapping and 0 moved off their node's height, on PC before and after the buys and on the phone.
- Arrival scene ran every beat: look 0.00 s, touch 0.66 s, climb 1.38 s, end 2.28 s.
- Hub: `tools/hub_layout_check.py` all checks PASS; z-fight scan n=0.

## Fixed after the first Play captures

- Lucky Charm's price was hidden under Bag Size's: both aimed into the same gap. The bubbles are now placed together, every bubble beside its own node.
- On a phone the 49 level dots were 49 tiny tap targets. There a tap on a twig's column now selects it and shows its next level.
- The one-level Pen Space column was too short to tap on a phone (36 px). Every column is now at least 0.3 of the tree's height.
- The arrival's over-the-shoulder shot sat inside the hero's wings. It now rides above the wing tips and wider.
- The count-up after a buy spilled onto the next twig. It now takes the price bubble's spot.
