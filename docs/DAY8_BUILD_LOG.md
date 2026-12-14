# Day 8 build log

Built in the cloud on top of main 159aa20 (Day 7). Nothing here has run in Studio yet: there is no Luau runtime in the
cloud, so every Luau file was checked with `python3 tools/luau_blocks.py` (75 files, 0 problems) and a read-only code
review. Pay per run, wing costs and pet odds are untouched (gate0 still covers them).

Install on the PC (`apply_day8.ps1` does not exist on disk — run manually): ensure the Day 8 commits are on `main`, open Cloud Place `85351115603442` in Studio Edit mode, then run `python tools/day7_install.py` (if Day 7 assets/pets are not yet installed) followed by `python tools/day8_install.py` (icon upload, texture upload, sync, gate0, compile check, HUD shots, reveal lengths, pet cost, and local asset-ID commit). Push only after explicit owner OK.

Every Day 8 effect looks up its texture through UIAssetIds and keeps its Day 7 look while the id is nil, so the game
is safe to sync before the uploads finish.

## 1. Effect textures (2cf14b8)
- `tools/art/vfx_textures.py --day8` draws 18 textures into `assets/textures/vfx/` (manifest now 27 entries):
  twinkle, flame and lightning 4x4 flipbooks (Loop); wisp, dust, bubble, feather, petal, snowflake, heart, gear,
  rune ring, vortex, nebula, raindrop; soft trail, god ray and rainbow Beam strips. Drawn white where they are tinted.
- Checked: contact sheet and GIFs in `qa/vfx_day8/`. The Day 7 PNGs are byte-identical.
- Weakest: the flame flipbook reads a little soft at small sizes.

## 2. Effects across the game (955f7fd)
- New `src/client/Flight/FXKit.luau`: texture lookup, emitter specs, pooled layered bursts (flare, fireball, ring,
  sparks, embers, smoke) and a shared budget of 900 particles a second, 300 alive.
- Rebuilt on it: CorridorVFXClient (collect, gate, storm cloud, landing, launch, sputter, speed lines, wind ribbons,
  air specks, pickup twinkles, zone ambience with a deep layer, a rainbow arc in zone 2, sheet lightning in zone 3),
  EventSky (bolt Beams), HubAmbience (plaza twinkles, shop feathers, shrine rune circle, chest glitter, pad ring),
  WingMotion (trails, tip sparkles, shed feathers), FlightClient (pad twinkle, blast-off burst), TutorialClient.
- Review fix: three particle sizes were over Roblox's 100 cap (gate ring, sheet lightning, event flare); now under it.
  The gate's outer ring therefore tops out at 100 studs across.
- Studio checks: sync FXKit with the rest (HubAmbience, WingMotion and EventSky wait for it with no timeout); speed
  line and rain direction (VelocityParallel); raindrop squash; disc emitters lie flat; rainbow arc bends the right
  way; tutorial path scrolls forward; ambience stays inside the gate ring; gate ring size against the opening.

## 3. Pets: own idle, trick and aura (4dd2e8a)
- New `src/client/Pets/PetStyles.luau`: for all 24 species an idle layer, a signature trick every 8 to 18 s with its
  own burst, and an aura that fits the species, denser for rarer pets (1.2 to 10 particles a second, Common to Secret).
- PetVisualController attaches a style to followers, pedestals and (on request) reveal pets; `PlayPetTrick(model)`.
- Limits: full effect nearer than 60 studs, half idle with no aura or tricks to 120 (150 for other players' pets),
  nothing beyond. About 450 aura particles alive in all, at most 3 tricks at once. Mutated pets get half the aura;
  flying pets a third of it and no tricks. Reduced Motion: pets stand still, no tricks or auras (review fix).
- Studio checks: strict type check, accent colours, ground tricks stay on the pedestal, floor rings flat, the golem's
  ground pound, frame time with 80 pets (`pets_perf.py`), auras next to mutation auras.

## 4. Icons (14cef76)
- Redrawn in `assets/ui/gen_ui_art.py` to match the lock, trash, gift and index icons (thick outline, top-lit
  gradient, one gloss, nothing floating): luck (clover), pets (fox), paw, wings, egg, timer, wing upgrade, shop
  (storefront with an awning), lightning (Overdrive bolt). Both pet icons were done, since "pet icon" could be either.
- The wing upgrade arrow is now green: gold on gold merged into one shape at 32 px.
- Checked: `qa/ui_art/day8_icons_before_after.png` (256, 64 and 32 px on navy and sky, next to the reference icons).
  The other 22 icons are byte-identical.
- Weakest at 32 px: wings (wide, so short in its frame) and wing upgrade (feather rows blur).
- Studio checks: the HUD shots from the install run on PC and phone.

## 5. Rarer reveals (f722a8d, 5ce8be4)
- New layers in `src/client/Pets/RevealStage.luau`, called from `CutsceneClient` per tier; none of them waits, so no
  beat and no reveal length changes:
  - Rare: a turning summoning circle under the mount for the hold.
  - Epic: the sky spirals in behind the rider during the swoop, a small nova at the catch, a bigger circle.
  - Legendary: god rays pour down behind the catch through the slow-mo, a gold implosion, a gold circle and a ring of
    flames round the mount's feet.
  - Mythic: a magenta circle under the first rune ring, an implosion onto the triple nova, the summoning circle under
    the sanctuary for the hold, and electric sparks crackling round the rider every 0.5 s; each lightning strike ends
    in a flipbook spark.
  - Secret: cosmic clouds and stars fill the void behind the rider, the sky pulls into the orb, the shatter throws out
    twinkling stars, god rays join the rainbow beams, a cyan circle under the mount.
  - Every tier: escort pets play their signature trick one after another in the hero close-up (the ridden hero has
    none, since its pose belongs to the catch).
- The reveal particle budget went from 700 to 950. Layers are called through a guarded helper: a broken layer logs a
  warning and the beat goes on.
- Review fixes: god ray attachments were placed before parenting (rays landed off-screen); the implosion now sits
  behind the catch, more transparent, with no spin under Reduced Motion, and its wisps stop at the centre; the spark
  loop stops at once when a new reveal starts.
- Studio checks: `reveal_time.py day8` must match `day7.json`; play Epic, Legendary, Mythic and Secret by hand and
  look for anything covering the pet or the rider, the circles lying flat under the mount, god rays behind the pet.
