# Pets screen and unlock popups: plan (2026-12-18)

North star (`docs/NORTH_STAR.md`): the UI is Tap Simulator REBORN's, layout and look; the art, names and theme (wings, flying, mythology) are ours. Live mocks: `qa/canvas/3-pets-screen/v4-plan.html`, `qa/canvas/12-unlock-popups/v1-plan.html`.

## 1. What TSR does (measured on `TSR-05`, 1920 x 1080)

| Piece | Measured | Share of screen |
| :--- | :--- | :--- |
| Grid panel | x 240..1211, y 257..937; navy `#1C212F`, edge `#080A10` 3 px | 0.506 W x 0.63 H |
| Back plate | `#0E111B`, shows 17 px left of the panel and under it, turned about -4 degrees | - |
| Title "Pets" | x 276..433, y 225..282, baseline 0.7 degrees: **upright**, 56 % of it above the panel's top edge | cap height 0.053 H |
| X | 67 x 71 px, turned **+8.4 degrees**, centre on the panel's top right corner | 0.066 H |
| Header pills | `#131827`, centred on the panel's top edge (frame-breaking) | - |
| Hero tile | 260 x 267 px, 2 x 2 cells; 3 heroes fill 6 of 7 columns, column 7 holds 2 small tiles | 0.24 H |
| Small tile | 122 px, pitch 138 px, 7 columns, round corners, mutation-coloured edge | 0.113 H |
| Equip Best | y 860..935, **upright**, hangs over the panel's bottom left corner | 0.07 H |
| Tool and counter pills | `#131827`, sit on the panel's bottom edge over the last tile row | - |
| **Stat card** | left edge 654 px, right edge 755 px (**x1.154**), 450 px wide, both sides upright; top edge rises **6.2 degrees**, bottom falls **7.0**; black edge 6 px, thicker right and under; a thin light line inside | 0.234 W, 0.61..0.70 H |
| Card rows | the name follows the top edge, Equip / Delete the bottom edge, rows between turn step by step; the pet stands upright and breaks the edge | - |
| Card gap | 71 px between panel and card; the card starts 5 % above the panel and ends 2 % under it | 0.037 W |

So TSR tilts only the X, the stat card (a perspective turn) and the back plate. The title and Equip Best are upright and break the frame. `TSR-01` / `TSR-04` confirm it: dark navy box over a darker turned plate, gradient title top left, X turned on the corner, "NEW" tags turned.

## 2. Target layout

One layout for PC and phone: `[ grid panel ][ gap ][ stat card ]`, no phone overlay card.

| | PC 16:9 | Phone 20:9 |
| :--- | :--- | :--- |
| Window | panel 0.54 W x 0.70 H, top bar 0.085 H | 0.97 of the safe area, top bar 52 px |
| Stat card | height = window height, width = 0.60 of it (0.27 W) | same rule (about 0.23 W) |
| Panel top | raised to the middle of the top bar: title, sort pill and X straddle it | same |
| Grid | 7 or 8 columns of 118 px or more; one cell a pet, a lime frame and a tick on those in the pen; over it the pen row (0.17 of the body): one place a pen space | 58 px or more; the pen row (60 px) scrolls away with the grid |
| Bottom bar | Place Best, a tool pill (trash, auto, lock), a counter pill (pen, bag); hangs 45 % over the panel's bottom edge | inside the panel, 46 px tall |

Inside the card (shares of its middle height): name 0.05, stars 0.115, pet 0.15..0.47 (1.12 of the width, so wings break the edge), rarity pill 0.505, stats 0.54..0.775, buttons 0.835 and 0.925. A phone's card is about 190 x 310 px: its buttons keep a full 46 px tap, so it drops the star row, the size badge and the stat labels (icon and value only).

The gap between panel and card is 0.022 W; the X hangs 30 % of its width over the panel's corner into that gap, and on a full-width phone window only as far as the screen edge allows.

## 3. The stat card's 3D construction (`Kit.card3D`, `assets/ui/gen_card3d.py`)

Roblox UI has no 3D transform, and a turned frame cannot be a trapezoid. TSR's card is a drawn trapezoid with turned rows, so ours is too:

1. **Three pictures**, drawn flat and warped with one perspective map (tilt 6.2, thickness 0.032 of the width, both arguments of the script): `ui_card3d_back` (dark edge + the slab's right and bottom walls, tinted with the rarity's deep shade), `ui_card3d_face` (white face; a `UIGradient` is the rarity fill; a second copy is the sheen), `ui_card3d_detail` (inside line, top gloss, corner shade, a faint wing pair).
2. **Fan layout.** Rows sit in the face's middle box. A row at height `v` turns by `lerp(-6.2, 7.04, v)` degrees, which is exactly the line through the card's vanishing point. Off-centre pieces slide along that line.
3. **Depth cues.** The back picture slides against the mouse (2 px), the whole card leans to it (0.8 degrees), the pet's viewport is wider than the face, badges sit on the edge.

Tuning: move the sliders in the mock, then `python assets/ui/gen_card3d.py <tilt> <thick>`, upload, paste the printed `Kit.CARD3D` line.

## 4. Animation

| Moment | What moves | Time |
| :--- | :--- | :--- |
| Open | window springs 0.86 to 1; back plate swings -7 to -1.4 degrees; X wiggles to +8.4; card slides in from the right (+8 %, 6 degrees) | 0.30 s, card +0.08 s late, 0.36 s Back |
| Tiles arrive | 8 a frame, each pops 0.6 to 1 | 0.30 s |
| Tile hover | spring to 1.07 | about 0.15 s |
| Tile press | spring to 0.94, then select | about 0.1 s |
| Select | white edge, tile pops 0.88 to 1 | 0.22 s |
| Card flip-in | on a new pet the card snaps to 6 % width with the new content and springs open (Back overshoot); a light sweeps it | 0.30 s, sheen 0.8 s |
| Stat fill | three meters fill one after another; rows slide in from the right | 0.5 s each, 0.07 s apart |
| Count-up | Money / s counts from 0 | 0.75 s |
| Idle | card bobs 0.4 % and leans to the mouse; rays turn; stat icons rock 7 degrees; sheen every 4.5 s; pet turns | 3.2 s bob, 70 s a turn |
| Button press | existing candy press (spring 0.94, face sinks) | - |
| Close | window to 0.88 | 0.12 s |

Reduced Motion: end states only, no loops.

## 5. Stat displays (not plain rows)

One dark glass box, three rows, each with a rocking icon, a small label, a gradient value and a meter:

- **Money / s**: counts up; the meter fills to this pet's share of your best earner ("BEST" when it is the best).
- **Odds**: "1 in N" in gold; a luck meter on a log scale (1 in 2 = empty, 1 in 1M = full).
- **Size**: three pips (Normal, Giant, Colossal) lit up to the pet's size; the value is the size and its multiplier.

Above them: star row in a dark capsule, rarity pill in the rarity's colour, size and modifier badges on the pet's corners.

## 6. Unlock popups (`RevealUI`)

Both use the TSR plate: a navy box over a darker turned plate, the one border (dark outside, light inside), text filled with a gradient of the plate's own colour family and outlined with its deep shade.

**Section unlocked** (was a bare crest, a gold ribbon and three lime pills):
- banner in the section's colours with turning rays; a winged crest (our wings icon behind a round medal with the section numeral);
- title "Section Unlocked!" gold gradient, turned -3 degrees, breaking the top left corner; a turned "NEW!" tag top right;
- the section's name in a white-to-accent gradient with an accent-dark outline;
- rewards as dark chips with an accent dot, popping in 0.3 s apart.
- In: back plate 0.30 s (swing -12 to -3 degrees), box +0.05 s, crest drops with a bounce 0.45 s, wings unfold, title stamps from 1.6x. Out: shrink to 0.85 and rise, 0.16 s.

**Pet unlocked** (was bare text with a dark-brown outline, an orange tag and a black pill):
- a name plate in the pet's rarity fill with clipped rays and a light inside line, over a darker turned plate;
- rarity tag (dark pill, the mutation / size / rarity words in their own colours) breaking the top left edge, turned -4 degrees;
- the pet's name white with the rarity's deep shade as outline;
- odds capsule breaking the bottom edge, gold gradient "1 in N";
- "NEW!" tag turned +8 degrees on the top right corner, with a feather burst.
- In: plate pops (Epic and up slam from 1.45x), tags pop 0.08 / 0.14 / 0.20 s later, sheen sweep. Out: shrink 0.12 s.

## 7. Built (2026-12-18) and what still differs from TSR-05

Files: `ScreenManager.luau` (TSR chrome, side card by aspect), `ScreenKit.luau` (`Kit.card3D`), `PetsScreen.luau`, `RevealUI.luau` (name plate, section card, `QAMilestone` seam), `DynamicHUDController.luau` (`buildArrival` only), `UITheme.luau` (`Gradients.Navy`), `assets/ui/gen_card3d.py`, `tools/pets_ui_shots.py`.

Still different from TSR-05:
- The card's rows turn with the card but do not shrink toward its far edge (no foreshortening inside a row).
- TSR's pet covers the card's full width and both edges; ours is as big as its model's turning circle allows.
- TSR's hero tiles carry bigger names and red odds text; ours have a small name and the money a second.
- TSR's back plate shows about 17 px and is turned about 4 degrees; ours shows less (1.4 degrees).
- No search, filter icons, Teams pill, "+N %" badge or "+" buttons: the game has no such features. One sort pill instead.
- The stats are our own (money share, odds, size ladder) where TSR has a level bar and slot pills.
- The trash icon is our grey can, not a red one.
