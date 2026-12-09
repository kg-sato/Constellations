# Constellation: Day 4 issues (owner notes, 2026-12-09)

These are the owner's notes after the Day 3 review. They describe problems only. Nothing here is built yet.
Build state: `main` at `be59af3`, pushed. Day 3 record: `docs/DAY3_BUILD_LOG.md`. Review kit: the private "Constellation V1 Review" artifact.

## 1. Pet reveal cutscene: better and longer
- **Owner:** the cutscene where you get your pets needs to be a little better, and it needs to last longer.
- **Today:**
  - The pets catch you in the freefall at the end of a flight.
  - It has Common, Legendary, Mythic and Secret beats, then a hover summary.
  - Code:
    - `src/client/CutsceneClient.luau`: freefall, catch, hero shot and summary.
    - `src/client/Pets/RevealStage.luau` and `src/client/Pets/PetVFX.luau`.
    - The spec is `docs/DAY3_CUTSCENE_SPEC.md`.
- **Wanted:**
  - Each reveal should hold longer and build up more before the pet is shown.
  - The pet should feel like the payoff.
  - The owner gave no exact length, so measure today's beat lengths first and propose new ones.

## 2. Visual effects: better quality
- **Owner:** the visual effects need to be better as well.
- **Today:**
  - Reveal effects are in `src/client/Pets/PetVFX.luau`.
  - Flight effects are in `src/client/CorridorVFXClient.luau`, `src/client/Flight/LightingFx.luau` and `src/client/Flight/EventSky.luau`.
- **Wanted:** richer, higher-quality effects, most of all in the pet reveal (issue 1) and in each sky section (issue 5).

## 3. Pet and wing models: too generic, not enough detail
- **Owner:** the current models need work. They look too generic and do not have enough detail yet.
- **Today:**
  - 24 pets made of blocky parts, built in Blender (`DAY3_PETS_BLUEPRINT.md`).
  - Six wing tiers made of stepped blocks.
  - Every model is under its triangle limit.
- **Wanted:**
  - Each pet should have its own silhouette and features, so no two read as the same template with a recolour.
  - Pets and wings both need more surface detail.
  - Keep the stud-blocky style from `References/D_V1_24_Pets/` unless the owner says otherwise.
- **Pets to look at first** (from the Day 3 review list):
  - Rare and Epic pets look small under the rider.
  - Storm Dragon's belly plates are light steel. The blueprint asks for dark slate.

## 4. Beginner loop: too slow for the first 30 seconds
- **Owner:**
  - The beginner loop needs better quality.
  - It takes too long today and would hurt retention in the first 30 seconds.
- **Today:**
  - The first-time tutorial is `src/client/TutorialClient.luau`. It has six steps (`LAST_STEP = 6`), written against GDD section 6A (0-180 s).
  - Each step waits for the player's own action, never for a timer.
  - Time from spawn to first launch on a fresh profile has not been measured. The review video's 0:42 first-flight chapter is an edited montage, so it does not give that time.
- **Wanted:**
  - Within the first 30 seconds a new player should be flying and seeing the hook (flight, then pets).
  - Cut or delay any step that comes before the first launch and is not needed for it.
- **Check:** time a fresh profile from spawn to first launch and to first pet, before and after the change.

## 5. Sections: unique skies, more effects, and wide enough to fill the screen
- **Owner:**
  - Each area does not have enough unique sky or visual effects.
  - The areas are not wide enough to feel immersive. Each area should cover about 90% of the screen.
- **Today:**
  - There is one shared `Sky`: the engine default day sky with no custom images (`src/server/WorldBuilder/Lighting.luau`).
  - The six sections differ only in props, landmarks, the cloud sea and lighting tweaks.
  - The flight corridor is 130 studs wide (`CorridorMath.HALF_WIDTH = 65`). Pickups spawn within 0.55-0.7 of that half-width (`src/shared/SpawnPlan.luau`).
  - The world is built in `src/server/WorldBuilder/Corridor.luau`.
- **Wanted:**
  - Each of the six sections gets its own sky (skybox or sky dome, colour grade and atmosphere).
  - Each section gets its own ambient effects.
  - Section scenery should fill about 90% of the screen during flight, so little empty or default sky shows.
- **Check:**
  - Capture the flight camera in every section, on PC and on a phone.
  - Measure how much of each frame is section scenery or sky versus empty sky.
- **Choose deliberately:**
  - Making the corridor wider changes where pickups spawn and how steering feels.
  - Pay per run must stay the same, and `gate0` checks that.
  - Wing costs and pet odds must not change.

## Standing rules that still apply
- Server authority, the triangle limits and Scale-only UI stay.
  - Check UI on the phone aspect with `day3_ui_sweep.py`.
  - Leave the device simulator on `hd_1080` afterwards.
- No Studio AI `generate_mesh` for pets. No Cycles photographic feather cards for wings.
- Report concrete changes and measured gate results only, with no numeric self-grades.
- The game `CLAUDE.md` still describes the Day 1 layout (ground slabs, 0-2,700 studs, smooth low-poly). The Day 3 and Day 4 docs override it.
