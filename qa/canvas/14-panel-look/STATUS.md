# Panel look: next steps

One line per ask: `- [ ] ask — status — next step`. Status is asked, in progress, review (done, waiting for the owner) or done (tick the box too). Canvas Studio shows this list in the feature's section and adds a "Needs edit" line when the owner marks a card.

- [ ] "I dont like how much dark / 100% opacity backgrounds were using ... it makes it look unpolished" — review — Three looks behind one switch, `UITheme.PANEL_LOOK` in `src/shared/UI/UITheme.luau`; "glass" is on. Owner: compare v1-a (glass), v1-b (sky) and v1-c (dusk) on Shop, Pets and Daily, then v1-before-after; pick one or mark what to change.

## What was wrong (measured on 1080p captures)

| | Ours before (Day 22) | Tap Simulator REBORN |
|---|---|---|
| Window body | #1A2030, L 15 %, opaque (Pets) | #1C212F / #1C242C, L 14 %, opaque (TSR-04, TSR-05): the same |
| Window edge | pure black, 3 px, plus a turned plate #0E111B | navy-black #090B13, 3 px (TSR-04) |
| World around a window | shaded to olive grey #335B2F, L 27 % S 31 % (the hub itself is L 64 % S 55 %) | left bright: TSR-04 L 60-63 % S 46-60 %, TSR-01 L 57 %, UI-08 L 56 % |
| World behind the full-screen shop | olive #2C5529, L 25 % S 35 % | navy #25263B to #2C2E38, L 17-20 %, hue 230-237 (TSR-02, TSR-03) |
| Dark pixels (L under 20 %) in the Pets window | 43 % | 34 % (TSR-05) |
| TSR's bright window | none | Pet Index (UI-08): frame #13A3FF (S 100 % L 54 %), white boxes |

Why ours read as unpolished: the panel colour matched TSR's. But we darkened the world with black, which turned the green hub olive grey, so a dark box sat on a dark world with nothing bright around it. Black edges and a black-ish plate added more black. TSR keeps the world bright around its dark windows, and its brighter windows use a saturated blue frame.

## The looks (`UITheme.Looks`; "tsr" is the before)

Body colour and the world around the Pets window, measured on the v1 captures:

- **a glass** (default): a bright blue panel, 30 % see-through over the blurred world, with a white top light and rim and navy edges. Wells, pills and boxes are see-through blues, with no back plate. The world gets a 10 % navy tint. Body #3887B0 (L 45 %), world L 57 % S 35 %, dark pixels 7 %.
- **b sky**: an opaque bright sky blue, like TSR's Pet Index frame, with mid-blue wells. The world is left untouched. Body #2F78BC (L 46 %), world L 64 % S 55 %, dark pixels 7 %.
- **c dusk**: a saturated royal blue, 10 % see-through, with a lighter top and a soft light edge. The world gets a 12 % navy tint. Body #1E346D (L 27 %), world L 52 % S 31 %, dark pixels 8 %.

The switch paints the window panel, its edge and plate, the boxes, wells, pills and veils, the bar tracks, idle tabs and disabled buttons, the list rows, the HUD squares, the offer card and the tint over the world. It covers Shop, Pets, Daily, Playtime Gifts, Index, Wings and Settings, plus the section and pet popups. The Index's unreached-section cover stays dark, as the owner asked on Day 21.

## Checks (Play, 2026-12-18)

- ui_probe ran 28 times: all three looks on the 7 windows on PC 16:9, and glass on the 7 windows on a 20:9 phone. Every result is identical to the before look's. Each window has 1 lowContrast, the title's shadow label, which was already there before. Wings has validate 1 while it is open, also there before. The Shop has 2 overlaps on PC and 3 small targets on the phone, both there before. Nothing is offscreen or clipped.
- UIValidate after closing: Screens 0, RevealUI 0, HUD 0, on PC and phone.
- Script errors in Play: 0, in each of 3 runs.

## Known limits

- Glass shows what is behind the window. The player's own avatar shows as a soft darker shape (v1-a-glass-pets-pc), and other players will show too in a full server.
- Under glass and dusk, the world is less saturated (S 35 %) than the hub (S 55 %), because of the navy tint and the vignette.
- The HUD squares, the offer card and the popups are built once, so they take the default look. Switching looks live is a Studio QA aid (the QAPanelLook attribute) and only repaints windows opened after the switch.
- [x] Panel look choice — done — owner kept glass (2026-12-18)
- [ ] "I dont really like the blue look of our game… it just doesnt really look like glass… Can you make all of our UI have that 3D look similar to the tree aswell as side pet UI? I want to see how it would look" (2026-12-19) — review — v3: the 3D slab look is on for every window, the HUD squares and the popups: violet faces with a light top bevel, a dark edge and a deeper side wall under the window. Owner: compare v3-<screen>-pc and v3-<screen>-phone, and glass (left) against slab (right) in v3-pets-vs-glass, v3-shop-vs-glass and v3-daily-vs-glass. Back to glass is one line: `UITheme.PANEL_LOOK = "glass"` in `src/shared/UI/UITheme.luau`
- [ ] "You cant scroll in setitngs" (2026-12-19) — review — Fixed in `SettingsScreen.luau`: the list's canvas now follows its rows (AutomaticCanvasSize did not count the aspect-sized rows). Play, 2026-12-19: on PC the canvas is 1558 px over a 626 px window, 3 mouse-wheel ticks moved it 300 px and it reaches the bottom (931); on the 20:9 phone 1213 px over 197 px, wheel 300, bottom 1015. A scripted mouse drag does not become a touch swipe in the emulator, so the swipe is unverified: owner, swipe the list on a phone
- [ ] "add shop and wings screens to the 3D look too. Also, make sure to look at TSR references again, see how theyre shop pets pop out and become 3D to add emphasis. Make sure ours does too for all the menus that have pets" (2026-12-19) — review — v3: Shop and Wings cards take the slab bevel and depth. Pets on Pets (grid tiles and side card), Shop offers and the Index (grid and detail) stand on their cards in a thick ink outline with a soft shadow (`Kit.popOut`); Daily and Gifts call it from their own screens. Owner: check v3-shop-vs-tsr02, v3-pets-vs-tsr02, v3-shop-pc, v3-wings-pc and v3-index-pc. The Shop's front pet is bigger and its head goes through the card's top edge (v3-shop-pc, v3-shop-phone); it now hides most of the Rare pet beside it. Not done: reveal popups show a 3D world model with no outline
- [ ] "see how they darken the background so the shop is more visible, we should do that too" (2026-12-19) — review — v3: a dark TSR-strength backdrop behind every window (TSR-02 margins measure RGB about 21-40 / 41-47 / 50-62, max 63). Measured on the v3 captures outside each window: PC mean 27-29 / 40-41 / 45-53, 99th percentile at most 42 / 47 / 58, max at most 44 / 49 / 60; phone mean 26-28 / 41 / 52 (Sky Tree 14 / 36 / 56), max at most 46 / 48 / 65 (run of 16:45). It fades in over 0.2 s and out over 0.12 s; the HUD is dimmed under it. Owner: check any v3-*-pc card
- [ ] "The TSR text have a subtle glow to them to make them look more refined. Try to add that too." (2026-12-19) — review — v3: every outlined word from 16 px gets a narrow dark band (3-6 px, 40 % dark) right outside its outline, drawn by a copy of the label one layer behind it, because Roblox draws only a label's first text stroke; small words get none. Light left at 2 / 5 / 10 / 15 / 20 px out: our Pets money labels 0.44-0.48 / 0.55-0.64 / 0.76-0.77 / 0.86 / 0.93-0.94 (before 0.59-0.66 / 0.77-0.84 / 0.85-0.87 / 0.91-0.94 / 0.93-0.97), TSR-02's offer title 0.56 / 0.76 / 0.66 / 0.78 / 0.73. TSR's wide banner halo (0.34 / 0.35 / 0.40 / 0.47 / 0.67) was tried as two 22-24 px bands and drew lumpy dark rings round titles, so titles get the narrow band too. Owner: compare v3-text-glow-vs-tsr02 and the titles on any v3-*-pc card
- [ ] "The shadows and buttons for the layout of the 3D menu arent aligned. This was a issue witht the pets menu too" (2026-12-19) — review — Kit.card3D is one turned slab now: its face, side wall and shadow are copies of one shape under one turned frame, and the rows and buttons sit straight on the face (the perspective picture is gone). Measured in Play by CARDCHECK in tools/panel_look_shots.py: side and shadow against the face differ by 0° turn, 0 px width, 0 px height and 0 px centre on the Pets and Sky Tree cards, PC and phone, and sit 16.3 / 27.7 px straight below on the PC Pets card. Nothing crosses the face's inner bevel; left / right gaps: PC Pets 16 / 16 px, PC Sky Tree 16.7 / 16.7, phone Pets 4 / 4, phone Sky Tree drawer 1.7 / 1.7. Window slabs: side wall 0 px off centre, 20.4 px below on PC. Owner: compare v3-card3d-pets-pc, v3-card3d-pets-phone, v3-card3d-tree-pc and v3-card3d-tree-phone (before left, now right)
- [ ] "also our pets menu no longer really looks 3D it just looks tilted?" (2026-12-19) — review — The card now has a visible thickness (9 stacked copies of the face in its own colour, darker toward the back: 32 px deep on the PC Pets card, 37 on the Sky Tree card, 18 on the Index card), a soft contact shadow, a bright top-left bevel, a light-to-dark wash and a sheen every 6.5 s; CARDCHECK still 0 px on Pets, Index and Sky Tree, PC and phone. Unlike TSR-05 it has no perspective. Owner: check v4-card3d-pets-pc / -phone (v3 left, v4 right), v4-card3d-tree-pc / -phone and v4-card3d-vs-tsr05
