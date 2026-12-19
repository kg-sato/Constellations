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
