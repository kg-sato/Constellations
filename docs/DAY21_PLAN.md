# Day 21 plan (owner feedback, 2026-12-18)

Owner answers: loading screen shows only "Fly & Save Pets!" (no slogan, no tips); the tutorial goes completely (no
arrows, no guide; the first cutscene stays and play starts from there); Charge becomes an in-flight burst; hitting an
obstacle plays a short tumble cutscene.

| # | Owner note | Change | Owner |
|---|---|---|---|
| 1 | Remove the loading subtext | Tips and stage/percent lines removed; only the title and the flier | main |
| 2 | "1 in ???" always there | Teasers show only after the wake-up blink ends | rescue |
| 3 | Remove the guaranteed text | No "GUARANTEED" anywhere in the UI; real odds shown | rescue |
| 4 | Silhouette, not the made-up model | Each trapped pet is its own species model blacked out | rescue |
| 5 | Reveal for larger pets (like TFA) | Large+ sizes get their own reveal beat | rescue |
| 6 | Island too large, too low | Smaller capsule, closer to the top edge | main |
| 7 | Black borders without the white middle | One border style: dark outer stroke + thin light inner stroke (UIStroke BorderStrokePosition) | main |
| 8 | Popups too small / off-style | Upgrade/new-wings/confirm popups bigger and restyled to the new border | main |
| 9 | Wing shop: not animated, stops at 3 | Strip scrolls to the last wing; wings flap in their cards | main |
| 10 | HUD button hidden until tutorial / no tutorial | Tutorial removed; every HUD button shows from the start | main |
| 11 | Shop card borders, plain glow, advertised pets | Rounded clipping (CanvasGroup), themed abstract card art, advertised pets animate | main |
| 12 | Heavy shadows (tops of UIs) | Window and title shadows lighter and smaller | main |
| 13 | Index too short; sections | Taller window; scroll shows every section name; unknown pets black until found | main |
| 14 | Pets: shadow, slant, empty card, Bag | No Bag (one inventory list), rounded upright cards, stat card as a 3D side panel, own animated stat style | main |
| 15 | Hover status effects | Hovering/tapping an island icon shows its name, effect and time left | main |
| 16 | Charge rework | Golden rings fill Charge in flight; tap to dash (speed burst + stamina refill + whoosh) | flight |
| 17 | Flight ends with stamina left; ring rewards | The run ends exactly at 0 stamina; golden rings pay money with on-screen feedback | flight |
| 18 | Bullseye landing | The target discs and neon rings go | flight |
| 19 | Save 1 of 3 UI | New clean rescue bar | rescue |
| 20 | Obstacle cutscene | ~1.2 s slow-mo tumble and recover | flight |

Verification: `python tools/ship.py` (gate0, compile, smoke) after each group, then Play captures on PC and phone
(pets, index, shop, wings, HUD island, popups, loading) and a flight run for 16-20. Economy note: the golden-ring
payout is a new number for the balance pass.
