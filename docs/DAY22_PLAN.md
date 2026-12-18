# Day 22 plan (2026-12-18)

The owner's Day 22 feedback, each item with the steps that get there. Motion is planned on the canvas first
(`qa/canvas/10-motion-storyboards/`), then built, then checked in Play.

| Ask (owner's words, short) | Steps | Where |
|---|---|---|
| "remove the whole target thing and make it something better" | Remove the star gate under the fall. Instead, a dive through the section's sky: speed streaks, petals (sky sections) or stars (space), wisps, then a white "whoomp" flash and the thud. | `Pets/WakeReveal.luau` `buildDeck` |
| Cage "either removed, or polished" | Cloud cages become floating bubble traps: shimmering ForceField sphere, shine, soft shadow, wobble, poke on tap, gold when picked. Pop: swell, droplets, ring, small bubbles, pop sound. | `Pets/RescueCages.luau` |
| "double clicking also chooses it" | A second click or tap on the same bubble within 0.38 s saves it at once (`OnDouble`). | `RescueCages`, `WakeReveal` |
| "where is the saving aspect? The whole cutscene has not been made" | Save cutscene (1.45 s): side shot, crouch, leap at the rarest saved bubble, pop with both hands (all saved bubbles pop, rarity flash, camera kick), the freed pets appear, hop back, then the reveal. Unsaved bubbles pop grey 0.35 s later, show their real 1 in N, and the pets run off. Reduced motion: no leap. | `WakeReveal` result flow |
| Wing upgrade cutscene "really bad" | "Wing Forge": world dims, old wings burst into voxel cubes, a vortex, the new tier's cubes build the new wings segment by segment, a huge flap with shockwave, title with stat chips, hover, land. | `Cine/Scenes.luau` `Wings` |
| "a storyboard for every single transition, cutscene, animation" | Inventory every animation in the code; one animatic card each (beats, timings, camera, VFX, SFX, UI, status, critique, planned change) on the canvas, retimable by sliders. | `tools/storyboard_cards.py`, `docs/storyboards/`, `qa/canvas/10-motion-storyboards/` |
| Shop: theme is "wings, flying, and mythology, not constellations"; black borders and top outline on the big left card; pets not the high-quality ones; better passes; one-time products (20k cash, 2x training, 2x luck); "Remove the upgrades section" | Replace the constellation card art with feathers / wings / mythic motifs; find and remove the dark border source; use the real sculpted pet models; rework pass cards; add one-time Developer Products with server-side grants (IDs stay 0 until Creator Hub); remove Upgrades. | `UI/ShopScreen.luau`, `ShopConfig`, receipt handler |
| "I also still cant scroll through the index" | Find what eats the scroll (covers, canvas size) and fix for wheel, drag and touch; prove it in Play. | `UI/IndexScreen.luau` |
| Daily rewards and gifts "arent polished"; top and left buttons "dont match" | Rebuild both reward screens to the shop's look with claim animations; one shared style for the top and left HUD buttons. | `DailyScreen`, `PlaytimeScreen`, `Sidebar`, `HUDController` |
| Section unlocked / pet unlocked popups "look terrible" | Remake fully: no ugly outline, text colours matching their backgrounds, polished entrance and exit. | popup owners (found by grep) |
| Pets screen: "Where is the tilted / 3d Pets look? Where is the creative UI showing stats?" | Measure TSR-02/03/05; plan the layout and the 3D side stat card on the canvas (`qa/canvas/3-pets-screen/v4-plan.html`); then build: rounded tiles, a separate tilted 3D stat card beside the window with a turning pet, gradient outlined text, animated meters and count-ups; no shadow behind the hint; not squished. | `UI/PetsScreen.luau`, `UI/ScreenManager.luau` |

## Order

1. Remakes of the bad motion first: fall dive, bubbles, save cutscene, double-click (main session); Wing Forge (worker).
2. Storyboards for everything else on the canvas (worker); the owner reviews and edits there.
3. UI: Pets screen + unlock popups, Shop, Index + rewards + HUD buttons (three workers in parallel, one Play lock `qa/.play_lock`).
4. Play captures of each, put on the canvas; fix what the captures show; save the place; commit locally.

## Open questions for the owner

- Playtime gifts, island chests and the tutorial grant still give Overdrive charge, which no longer exists.
- New one-time products need real Developer Product IDs from Creator Hub before they can be bought.
