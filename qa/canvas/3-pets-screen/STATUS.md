# Pets screen: next steps

One line per ask: `- [ ] ask — status — next step`. Status is asked, in progress, review (done, waiting for the owner) or done (tick the box too). Canvas Studio shows this list in the feature's section and adds a "Needs edit" line when the owner marks a card.

- [ ] "Where is the tilted / 3d Pets look? Where is the creative UI showing stats?": Tap Simulator REBORN layout, rounded tiles, a separate tilted 3D stat card with a turning pet — review — Built and captured in Play. Owner: check v4-card3d-pc, v4-card3d-fox-pc, v4-card3d-empty-pc, v4-card3d-phone and v4-card3d-vs-tsr05; tune tilt, thickness and timings with the sliders on v4-plan
- [ ] Pets menu "so squished vertically" — review — Owner: check v4-pets-pc and v4-pets-phone
- [ ] Day 24: "I just dont really like the colors coloring of the pet baackgrounds and some of the text ... Look at how TSR does it ... Their buttons are especially clean" — review — TSR kit (UITheme.TSRButton, Kit.tsrTile, Kit.TEXT, Kit.tsrPill) applied to tiles, tile text, the stat card and every button; built and captured in Play (0 script errors, UIValidate 0, ui_probe 0 on PC and phone). Owner: check v5-pets-pc, v5-pets-phone and v5-vs-tsr05 (ours left, TSR right); the measurements are below

## Day 24 measurements (TSR-05 at 1920x1080, UI-08 at 894x504 scaled x2.14, TSR-01/02/04; ours = qa/canvas/14-panel-look/v1-a-glass-pets-pc.png)

| Part | TSR | Ours before Day 24 |
|---|---|---|
| Hero tile (red Secret) | 2 px #060606 edge; saturated bezel #DA1C1C about 9 px; white line about 45 % (#E25E5E on red) 9-13 px in; face #881010 top, #D82F2F middle, #EB8484 behind the pet, #801010 foot; faint rays | linear top-lit #F75196 to #B61D59 (Mythic), light line at the very edge, no dark edge, no bezel |
| Small tiles | 2 px dark teal #013445 edge; UI-08 hues at full saturation #01A8FD / #0ED306 / #B801E1 / #FAB708 | pastel-to-mid gradients, 4 px edge |
| Tile value | white or lime #61FF00, outline dark teal #003546 about 12 % of the glyph | pale green gradient #A2ED78 to #72D95F on black |
| Tile name / odds | white on #003546; odds #FF392D on black #000C0C | lavender-white #E4E4FC on black; odds pink gradient |
| Equip Best / Equip | #D3FF00 to #6DFF00 (6 steps), edge #080A10 4-5 px, 7 px under it, no light line, no gloss, white text outlined #080A10 | #4CE02E to #22B81E, lip #136F0F, black edge + white inner line + gloss band |
| Price / + (TSR-02) | #D2FF00 to #66FF00, edge #0C5800 3-4 px, 10 px under it | (Shop used LimeTSR) |
| Delete | #FF0C4D / #FE0A5C to #FE0476, edge #780000 5-9 px (7 px under), text outlined #7A0000 | #EA6576 to #C52544, lip #761528, black edge |
| X | #FD6A5F (shine #FD837B) to #F13432, lip #BC121A 9-11 px, edge #70000A 5-7 px, glyph #FFF4F2 on #7E020E | #ED6C7C to #C62744, lip #721425, black edge + gloss |
| Day pills (TSR-04) | blue #0AB4FF to #1892FF, gold #FFD500 to #FFA700, orange #FF9300 to #FF7C00, edge #080A10, white text | - |
| Selected tab (TSR-02) | #D2FF00 to #64FF00, edge #111318; idle text #9C9C9C on track #0D121D | lime candy on a dark track |
| Pills (teams, search, counters) | flat #131825 / #131827, edge #080A10 2-3 px, white text with no outline | navy gradient pills with a black outline and gloss |
| Title "Pets" | #0EE2F1 to #15C2F6, 2 px #000A12 outline, #153F6D shadow 6 px under | #80DDFD to #68C6FD, black 4 px |
| Stat card (red) | 6 px black edge, rim #CB1414, line #E58A8A; face #4B0B0C top, #DD2626 middle, #3B0608 foot; rows #7D0D0D; labels #E4FCFC no outline; values #FCE454 thin black; level bar #D1FF00 to #73FF00 | rarity gradient #58D267 (Uncommon); labels #CCCCE4 on black; values green gradient on black |
| Popup (TSR-01) | title #FFC900 to #FFB500 on black 3 px, upright; NEW #FF3844 to #FF1077; "Dec 13" pill #0F121E with a white 3 px edge; Visit #D2FF00 to #65FF00 with a #0C0F19 foot | gold gradient turned -3 degrees on brown; black plate turned behind the box |
| Pet Index (UI-08) | pale well #E0F6FA; tiles flat saturated with a dark hue edge; white boxes #FDFDFE with dark words #0C243C, sub #6C849C, "4/4 found" #48E06D; rewards box #09B7FE with white tiles; CLAIMED grey #BAC8CD to #8B9298 | blue glass boxes, every word white on black or a gradient |

Why ours did not match: (1) text was pastel gradient fills on pure black, TSR's is flat white or one saturated colour on one dark teal ink; (2) tiles were lit from the top with the light line at the edge, TSR's have a bright bezel, a light line inside it and a face dark at the top and foot with the light behind the pet; (3) buttons had a white inner line, a gloss band and a black edge, TSR's are neon faces on a deep edge of their own hue with a thicker foot and nothing inside; (4) TSR's Pet Index is light boxes with dark words, ours was one more set of blue boxes.
- [ ] "I really liked the background halo / feather glow effect in the shop and the wing ones look excellent too. Make sure to put more effort into those and implement them elsewhere too. Make those background effects for high rarity pets in the pets menu aswell as index" (2026-12-19) — review — One halo kit (Kit.halo: bloom, turning rays, ring, ripples and drifting feathers, more of each and its own colours per rarity from Legendary to Secret, the storyboard's T3-T5) sits behind Legendary-and-up pets on the Pets and Index tiles and cards, and behind the Shop's medals and the Wings cards; only on-screen halos move, at most 16, 20 times a second. Owner: check v6-halos-pets-pc / -phone, v6-halos-card-pc / -phone, v6-halos-shop-* and v6-halos-wings-*
