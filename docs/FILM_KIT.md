# Turning a film's set into the look of the game (28 December 2026)

Owner: "audit the cutscenes / backgrounds and setting to match the look of the rest of our main game". Samples: films 5, 6 and 16, `tools/art/wing_sets_moon.py`, `_stars.py`, `_dawn.py` and `src/client/Cine/SetsMoon.luau`, `SetsStars`, `SetsDawn`; pictures `qa/progress/look_pilot.jpg`, `look_w06_w16.jpg`.
Shots, times, poses, places, names of models and parts stay. Only surfaces, tones and light change. Work in your own scratch folder; others use the same names.

## 1. Which section is it?
The film's tier n = section n (for call back, gift, bundle and egg take the one whose place is nearest; my guess: 1, 2, 11, 8). Look at `qa/progress/look_game.jpg` and `qa/day4_walls/<Wall>_views.png`.

## 2. Backgrounds: clone the section's own models (no upload, textures shared)
`w.Prop(name, cf, scale)` also finds everything of `Assets.CorridorProps`: the walls ValleyCliff CumulusWall StormWall OrbitHull CraterRim NebulaCrag MagmaCliff GlacierRing MothershipHull AccretionWall OlympusCliff PantheonColonnade DuneCanyon TrunkWall ReefWall RadiantWall (sections 1 to 16, in this order), `ArchGate_n`, and the props in `WakeSets.luau` DRESS.
- A wall is 260 wide, about 270 high, 75 deep, about 8,000 triangles; its pivot is its middle, its front looks to -Z. Round a place: `CFrame.lookAt(at, middle)` at scale 0.6 to 0.9, its foot sunk into the ground, 62 degrees apart (see WALLS in SetsMoon). Three to four in a picture, not more.
- What only one shot sees goes into a list for `w.Show(list, on)`.
- Throw out what it replaces: your own rims, rocks, hills, far clouds as stone.

## 3. Your models: cubes over the old builder
In `wing_sets_<x>.py`: `import film_kit as F`, then one line for the tones and one over each model:

    F.section(11, marble="Marble", shade=("MarbleD", "Marble"))   # old paint = tone of the section, or foot and head
    @T.model
    @F.cubed(1.25, fine={"Face": .6}, keep=("glass",))
    def OlympusColumn(): ...                                       # untouched

- Cube size: 0.5 to 0.75 for what he touches or what is under 12 studs, 1.25 for things of 20 to 50 studs, 2 to 2.5 for rocks and buildings, 5 and more far off. Nearest to the lens decides.
- Tones: open `tools/art/section_walls.py`, find `@wall(n,`; the names in its `Wall({...})` are the tones. `F.tone("Red", (220, 40, 60))` adds one.
- `keep` = paints or parts that stay smooth: glass, crystal, gems, water, cloth that waves. Glow parts stay by themselves. Do not cube block clouds or the figures of docs/MIX_LOOK.md.
- Parts keep their names and origins, so the film moves them as before. What is thinner than a cube gets one cube thick.
- Floors: `F.Set(name, studs=2 * cube)` with `F.land` (plates, steps, `F.slabs` = rows of uneven slabs as in the sections, `F.crater`); studs come by themselves on level tops. A plain old floor can also go through `F.cubed(2, studs=4)`.
- New pieces: `F.cliff wall pillar arch ring ball stairs tree isle blocks` on `m.cubes(cell, lo, hi)`; every mask of filmkit works there too.
- Build and look: `python tools/art/turn.py tools/art/wing_sets_<x>.py only=A,B views` -> `qa/lab/models/<Pack>_<Model>.jpg`. A mesh may have 20,000 triangles; cubed models mostly need fewer than before.
- Double faces: since 28 December, 02:10, `F.cubed` and `m.cubes` lay no two faces over each other (before, they did inside the solid, where nobody sees it). A pack built earlier loses them when it is built again; check: `python tools/map_check.py meshes FilmSets/Set<Pack>.glb` ends with "0.0 square studs lie double".

## 4. Light
`local AIR = Sets.Section(n, { ClockTime = 16 })`, then `Light = AIR.Light, Haze = AIR.Haze, Grade = AIR.Grade`. Values in the table go before the section's: the sun's hour, or Ambient if the place is a hall. Nothing black: a corner keeps the colour of the section. If a white sun washes the tones out: less Brightness, and a stronger tone of the section in Ambient and OutdoorAmbient.
A place that changes from night to day (SetsDawn): the models wear the section's daylight, the film lays a colour over the parts and walls (Part.Color, white = the section's own look) and takes it off.
Sky: the section's own. A neighbour's (`Sky = n`) only if the own one disturbs the big thing; turn it with `Lighting.FilmSky.SkyboxOrientation` in Late, another turn for every cut if needed (SetsMoon).

## 5. Look without Studio (half a minute)
`python tools/film_preview.py SetsOlympus 11` plays the film's own code and photographs it in the section's light: `qa/lab/preview_SetsOlympus.jpg` and the triangles of every picture (at most 120,000). Repeat until it is right; particles, beams and poses are missing there, the painted sky is there. The fifteen wing films and SetsGift, SetsBundle, SetsCallBack, SetsEgg run in it (pets and eggs are plain blocks of their size; say which section's light: `python tools/film_preview.py SetsGift 2`).

## 6. Into the game, once
`python tools/studio_lock.py <you> -- bash -c "python tools/studio.py sync Sets<X> && python tools/film_sets_swap.py <Pack>"`, then `python tools/film_lab.py <you> <tier> <tier>_s <tier>_r fresh` and the tier with `dev=phone_20x9`. 0 errors, 60 fps, "built in" under 10 ms, `python tools/flash_check.py`.
Put the sheet beside `look_game.jpg`: same edges, same tones, same haze? Then the old models that nothing names any more go out of the script.

## 7. Light, flicker, feet and distance: measured, not guessed (1 January 2027)
Owner: "There z fighting in alot of the cutscene areas", "some parts have the shading and some dont", "pets floating midair ... extremely rigid", "the user is literally clipping into them".
- **The soft light is a step of the build.** `tools/art/relight.py` runs inside `film_sets.py`, `film_kit.py`, `worldkit.py`. It was a command of its own before: whoever built a pack again forgot it, and Gift, Fusion and Hall stood flat beside
  the others; the rare reveal worlds never had it. A pack whose script paints its own light is marked (`relight.mark`), so nothing is lit twice. What shines (names with `Glow`) is left alone.
- **No two faces in one plane.** `tools/art/unflicker.py` runs after the light and lifts the smaller of two such faces by 0.03 studs. In the code: two pieces that lie over each other get heights of their own (RevealSet's flagstones, HeroShots.Run, the puddles at 0.165 to 0.215).
- **Into the place:** `python tools/world_light.py bake <pack ...>` (uploads what changed), then `python tools/studio_lock.py <you> -- python tools/world_light.py put`: every copy gets the new mesh where it stands.
- **Measure a film as it plays:** `python tools/film_lab.py <you> <case> scan=1`, `python tools/studio_lock.py --side <you> -- python tools/film_scan.py meshes`, `python tools/film_scan.py report <case>`: faces in one plane, the kind of light on every part, feet, touching, living.
- **All 141 pets on their feet, without Studio:** `python tools/pet_stand.py` (and `python tools/gait_film.py check` for the walk) after any change to Pets/PetGait or PetBody.
- **He never touches a pet in the reveals:** RevealWorlds/LastPictures, Takes and GreetWays keep him an arm's length from its real box, at every size.
