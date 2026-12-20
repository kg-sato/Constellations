# Wing Workshop storyboards (v2, design 2026-12-19)

The owner's gate for the Wing Workshop (training remake): nothing is built in the game until these boards are OK.
Play each card, retime any beat with its slider, turn Guides off for a clean frame, switch the three wing selects on
v2-06 to see any tier of each family, and mark Needs edit on any beat.

Design: `docs/superpowers/specs/2026-12-19-wing-workshop-design.md`. Plan: `docs/superpowers/plans/2026-12-19-wing-workshop.md`
(Task 1). Rebuild the cards with `python tools/workshop_boards.py` (it reuses `tools/storyboard_cards.py` and `tools/storyboard_v2.py`).
Wing tiers and families are read from `WingsConfig.luau` and `WingMotion.luau` STYLE when the cards are built.

| # | Board | What happens | Length | Plan task that builds it |
|---|-------|--------------|--------|--------------------------|
| 01 | `v2-01-workshop-screen.html`: 1. The Wing Workshop screen (PC and phone) | Opens, Stat cards land, The effect track, The live frame, Hover UPGRADE, Phone 20:9, Phone: tap UPGRADE | 4.3 s | Task 7 (WorkshopScreen.luau; ScreenManager; TrainingUI's WORKSHOP button) |
| 02 | `v2-02-upgrade-wing-size.html`: 2. Upgrade beat: Wing Size (the wings grow) | Press UPGRADE, Step up, Spread, Grow, Fact: level, Fact: size, Fact: stamina, Back to the window, Only if it unlocks: an effect, Repeat buy or Reduced Motion | 3.9 s | Task 7 (WorkshopBeat.luau), Task 6 (AttachWing scaling), Task 8 (WingGrow sound) |
| 03 | `v2-03-upgrade-top-speed.html`: 3. Upgrade beat: Top Speed (the speed lines stretch) | Press UPGRADE, Set, Dash, Lines stretch, Fact: level, Fact: speed, Back to the window | 2.4 s | Task 7 (WorkshopBeat.luau), Task 8 (sound) |
| 04 | `v2-04-upgrade-glide.html`: 4. Upgrade beat: Glide (the shimmer and the clock) | Press UPGRADE, Lift, Spread flat, Shimmer and clock, Fact: level, Fact: seconds, Back to the window | 2.5 s | Task 7 (WorkshopBeat.luau), Task 8 (GlideShimmer sound) |
| 05 | `v2-05-glide-out.html`: 5. Glide-out in flight, then Aeolus' gust | Stamina hits 0, Glide: low chase, Glide: the face, Glide ends, Hand-over: the gust's shot 1, Continues: he looms | 4.4 s | Task 4 (FlightClient stamina-zero hand-over, LuckMath.FlightBudget glide, FlightServer distance) |
| 06 | `v2-06-effects.html`: 6. The five effects on a feather, a jet and a crystal wing | An effect unlocks, Feather Trail, Flap Burst, Wing Aura, Halo Wake, Mythic Plumage, All five, and the switches | 6.7 s | Task 6 (WorkshopFx.luau; WingMotion calls it, tier effects untouched) |
| 07 | `v2-07-station.html`: 7. The Wing Workshop station and the TRAIN popup | The forge, Parts and budget, Training on it: the climb, The wing stand, TRAIN popup: today, TRAIN popup: the station, Tap TRAIN | 7.0 s | Task 5 (tools/art/hub_workshop.py, Plots.luau, OfferCard.luau) |
| 08 | `v2-08-tailwind-and-locks.html`: 8. Tailwind in the Sky Tree, and "locked until tier N" | The split, Sky Tree: the branch's new name, The Tailwind card, At the cap: locked until tier 7, The tip, Buy tier 7, The caps rise | 7.0 s | Task 7 (SkyTreeScreen Tailwind label; WorkshopScreen locked state), Task 3 (caps on the server) |

Each beat's table gives the shot and camera, the character's pose and gaze, the wings, the UI on that beat, the
VFX and where they render (UI layer or world), the sound, and how the beat answers the owner.

## Calls made where the design left a choice

- Example player on every board: Galaxy Starlight Wings (tier 6, feather), so each stat's cap is 6; Wing Size 3, Top Speed 3, Glide 2 (8 of 36), Wing Power 48.2K. Costs are the plan's placeholder 100 × 4^(level - 1) until Task 3's sim.
- The Workshop window's right card is a live frame: a cut-out in the backdrop where the camera frames the pen's real wing stand, because effects (ParticleEmitters) don't render in a ViewportFrame. It keeps TSR's grid-left, card-right layout.
- One Wing Size level is only 2.5 %, so its beat swells the wings to ×1.3 for 0.15 s and settles, with the old size as a dashed outline. Top Speed's beat shows the new speed lines past the old (dashed) length; Glide's beat shows a clock ring round the player.
- Facts in each beat: level, then the value (Wing Size adds stamina as a third). The window slides off left and right for the beat and back after it, like the Sky Tree's buy scene.
- v2-05 shows Glide 12 (3.0 s) on Astral Glass Wings (tier 12, the only tier that reaches it) so the glide reads at full length; the facts use distance = glide seconds × top speed × 0.7 = +1,029 m.
- The glide-out hands over to the storm-gust board's first shot unchanged (sputter, thunder, letterbox), with the empty glide bar in place of the stamina bar.
- Effects per family: feathers, sparks, shards; Mythic Plumage is a glowing edge on all; Wing Aura uses the shop's feather-glow look the owner liked. They sit on top of the tier's own thin trail.
- The forge stands where the Star Climb mast stood (6.4 studs behind the vent); marble wings spread from its shoulders, and a gold bracket from its chimney holds the glowing feather (TrainTowerPrize) 14 studs over the vent, inside the prize star's gold setting; the HUD's gust tube keeps the prize star as its goal.
- Gauges are three quills in a gold rack (12 pips each). The wing stand's plinth takes the pen colour (the Tint), because forge 9 + stand 1 + quills 3 + sign 12 + root 1 would be 27 parts a pen with a separate Tint; 26 is the cap.
- The station sign reads WING WORKSHOP and its prompt opens the Workshop screen; the flap game and its +N / FLAP sign stay.
- The Tailwind card keeps the Training icon and values; level names (Updraft, Thermal...) come from ShopConfig.Training.Names. The lock's tip names the next wing tier, and the Wing Shop flow is unchanged.
