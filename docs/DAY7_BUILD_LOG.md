# Day 7 build log (2026-12-11 evening to 2026-12-12 night)

Owner's request for the day:

> Todays work, Fix the icon backgrounds, theres currently backgrounds for each of the HUD and UI icons, try without it and see how it looks / The reveal effects for the actual game look really choppy, look into how we can higher quality vfx with more complex looking particles etc / The animation where the pet saves the user a is a little wierd, rework the animation / cutscene / The pet models need work / Icons are too generic

And later:

> Commit before end of day to the github.

Fixed limits still hold: pay per run, wing costs and pet odds unchanged (gate0), Scale-only UI, the server in charge of currency, pickups, rolls and saves. No Studio AI meshes for pets.

**Where this was built.** All of Day 7 was written on a cloud machine without Studio. Everything below marked *checked* was checked there: Python models of the code, rendered sheets, a Luau block checker (`tools/luau_blocks.py`, 73 files, 0 problems) and a code review. Nothing has run in Studio yet. `tools/day7_install.py` uploads the new art, installs the pets, syncs the code and runs gate0, the compile check, the HUD captures and the reveal lengths on the dev PC in one go; section 6 lists what to look at after it.

## 1. Icon backgrounds off

### What the backgrounds were

Day 6 removed the grey fallback disc that showed behind every icon. What was left were the plates the UI draws on purpose: the candy tiles behind the six sidebar buttons, the Overdrive tile, the dark pill behind the luck text, the glass capsules behind the currency readouts and the small tiles behind the trash and lock buttons on the Pets screen. Four icon images (paw, check, plus, info) also had a disc painted into the PNG.

### What changed

- `UITheme.Flags.IconPlates = false` turns them all off. Set it to `true` to bring every plate back; nothing else needs to change.
- `candyButton` takes `Bare = true`: no fill, stroke or gloss, and the press animation keeps the button see-through. The icon grows to fill the button (sidebar: 1 x 0.8 of the tile, at y 0.4) and the label stroke is 1.4 times thicker so the text holds on the bright sky.
- **Overdrive:** the bolt is the button (0.72 of it). Without a tile there is nothing to carry the state colour, so the bolt does: dimmed slate while charging, full colour when ready, purple while active. The ready glow is a round halo instead of a rounded square. The gold fill that rose inside the tile is hidden; the % label shows the charge.
- **Luck:** the clover and the text, no pill. **Currencies:** no capsule, stronger text stroke. **Pets screen:** trash and lock are bare icons.
- A disabled bare button fades its icon (a disabled tile used to turn grey).
- The paw, check, plus and info PNGs lost their baked disc.

### How it looks

`qa/ui_bare_day7/before_after.png` is a mock, not a capture: `tools/mock_bare_hud.py` paints over the plates of a PC capture and draws the new icons in the bare layout. The mock shows the icons and labels hold up without the tiles on the hub floor. The real look in every screen shape comes from the install run (`qa/ui_bare_day7_studio/`).

## 2. Reveal effects: from moving parts to particles

### Why it looked choppy

The Day 6 reveal effects were mostly Neon parts moved or resized from script every frame: 26 speedline sticks re-placed each frame, rings that were scaled cylinders, lightning made of straight neon sticks, bursts of 40 plain star sparks. A part moved from script steps once per frame and pops when the frame rate dips, and plain sticks and discs look flat.

### What changed

New textures, all drawn by `tools/art/vfx_textures.py --day7` (`assets/textures/vfx/`, sheet `qa/vfx_day7/vfx_day7_sheet.png`, the three flipbooks also as GIFs):

| Texture | Kind | Used for |
|---|---|---|
| vfx_burst_fb | 4x4 flipbook | fireball behind the big bursts |
| vfx_smoke_fb | 4x4 flipbook | smoke after bursts and the orb shatter |
| vfx_shock_fb | 4x4 flipbook | flat shock rings |
| vfx_bolt | beam strip | Mythic lightning, Secret orb cracks |
| vfx_beam_soft | beam strip | gold pillar and sun rays |
| vfx_shard | sprite | the Secret orb's crystal shards |
| vfx_flare | sprite | the Nova core flash |
| vfx_speedline | sprite | fall speedlines |
| vfx_ember | sprite | embers that drift after bursts |

- **Speedlines** are particles on four emitter slabs round the player. The emitter's time scale follows the fall speed, so the slow-motion beats and the catch slow the lines and freeze them smoothly instead of moving sticks.
- **Bursts** are layered: a flare flash, a flipbook fireball, a flat shock ring, then 60 to 120 sparks (Day 6: 40) and embers that drift down. Legendary and up get the larger counts.
- **Lightning and cracks** are bolt-textured Beams that strike over 0.06 s, crawl and flicker, with a side fork. The Secret orb bursts into tumbling crystal shards and embers.
- **Gold pillar and rays** use soft-edged beams with light flowing along them.
- **Budget:** one reveal can emit at most 700 particles in total, so a stray extra call can never flood the screen.
- **Safe before upload:** every effect checks its texture id and keeps the Day 6 version while the id is missing, so nothing changes until `tools/vfx_upload.py` has run.

### Checked

The textures were rendered and looked at frame by frame. The Luau was reviewed; the fixes are in section 5.

## 3. The pet catch

### What was weird

The pet popped in small, grew while it flew, and met the player with no contact: the rider kept falling at full speed until the frame the pet was under them, then stopped dead, 0.9 studs above or below the seat depending on the frame rate. Rider and pet never moved together, and the rider stood stiffly on every pet.

### What changed (`CutsceneClient`, `PetVisualController`)

- **One continuous catch.** The fall slows in the 0.25 s before contact and the rider braces. The pet dives in at full size from a top corner, passes the rider and swings up under them, and stops at the seat as contact comes.
- **Contact with weight.** Rider and mount dip together (about 1.4 studs on a Legendary) and rise on a spring, and the mount pitches about the seat (-12 to +6 degrees) so the rider stays on its back.
- **Riding pose.** On four-legged pets the rider sits astride; on tall or round pets (jelly, slime, golem, rabbit) they stand. The pose is set from each pet's measured seat height and shape.
- **Same frame.** The reveal pets, the rider and the camera now move in the same render step (the pets used to move on the next Heartbeat and juddered a frame against the rider), and the hero backdrop effects step with them.
- **Timing smoothed.** Beats wait on the frame instead of a timer, and time-scale changes ease instead of jumping. Reduced Motion and skipped reveals get the pet under the rider with no dive, dip or pitch.

### Checked

`tools/catch_day7_model.py` replays the catch maths with the constants read from the code (`qa/catch_day7/report.txt`, `timeline.png`). On a Legendary Cosmic Lion at 60 fps, the biggest jump of the rider between two frames near contact went from 0.24 studs to 0.10, the rider's speed at contact from 18 studs/s to 0.5, and the gap between rider and seat from 0.93 studs to 0.09. The spring gives the same positions at 30 and 60 fps. The reveal has the same 25 waits with the same lengths in the same order, so the beat lengths are unchanged (Common 4.80 s, Secret 13.52 s, sum of beats).

**Reveal length.** Because beats now end on the frame instead of a timer that overshot, a full reveal can come out slightly shorter than Day 6 measured (Common 4.86 s, Secret 13.73 s), at most about 0.3 s. The server's auto-return waits for the reveal length, so a shorter reveal is safe. `tools/reveal_time.py day7` measures it in the install run.

The review also found that an aborted or replaced reveal could clear the new reveal's stage and pose, leave its Skip connection and render step behind, or still play the Nova and burst after the catch was cut short. All four are fixed, and a catch with no dive (Reduced Motion, skipped) no longer dips.

## 4. Pet models

### What changed

All 24 pets were rebuilt with the Day 6 sculpt kit, on a finer cube grid (each pet gets the finest grid that fits its triangle cap), with a smoothing pass that rounds the stair steps, thicker legs, wings and fins so they read from a distance, and eyes 15% larger. Seats were measured again (`tools/art/pet_seats.py`) because the catch now uses them for the riding pose. The build scripts also run on the `bpy` package for Blender 5 (Eevee instead of the removed Eevee Next; `PET_RENDER=CYCLES` for Cycles).

Sheets: `qa/pets_v6/` (each pet from 6 sides, lineups per section, before and after per section and for all 24, silhouettes).

### Checked

Every pet passes the Day 4 part contract (same parts, parents, kinds and motions) and is within its triangle cap. Rebuilding two pets gives the same counts, so the build is repeatable.

| Pet | Rarity | Day 6 tris | Day 7 tris | Cap |
|---|---|---|---|---|
| CloudSlime | Common | 5,830 | 5,608 | 6,000 |
| SkyChick | Common | 3,298 | 5,294 | 6,000 |
| OrbitDrone | Uncommon | 4,756 | 5,582 | 6,000 |
| PrismFox | Uncommon | 2,514 | 5,124 | 6,000 |
| SparkWolf | Uncommon | 2,402 | 5,170 | 6,000 |
| WindBunny | Uncommon | 3,428 | 5,528 | 6,000 |
| AlienJelly | Rare | 7,712 | 7,510 | 8,000 |
| CloudPuppy | Rare | 5,816 | 7,130 | 8,000 |
| SkyUnicorn | Rare | 3,326 | 6,622 | 8,000 |
| StarHamster | Rare | 4,910 | 7,244 | 8,000 |
| ThunderOwl | Rare | 4,846 | 7,126 | 8,000 |
| GalaxyShark | Epic | 3,618 | 6,476 | 8,000 |
| GoldenRobin | Epic | 6,056 | 7,136 | 8,000 |
| LightningGriffin | Epic | 6,542 | 7,124 | 8,000 |
| MechaDog | Epic | 3,726 | 6,926 | 8,000 |
| MoonRabbit | Epic | 3,482 | 7,006 | 8,000 |
| CosmicLion | Legendary | 7,132 | 8,878 | 9,500 |
| CraterGolem | Legendary | 9,420 | 9,244 | 9,500 |
| RainbowPegasus | Legendary | 8,856 | 8,536 | 9,500 |
| AstroCat | Mythic | 6,300 | 10,616 | 12,000 |
| LunarWolf | Mythic | 7,190 | 10,986 | 12,000 |
| StarlightPhoenix | Mythic | 9,298 | 11,004 | 12,000 |
| StormDragon | Mythic | 10,870 | 10,690 | 12,000 |
| NebulaDragon | Secret | 10,606 | 11,042 | 12,000 |
| **All 24** | | **141,934** | **183,602** | |

**Cost.** The set is 29% heavier. Day 6 measured 653,063 triangles with 80 pets in view at 60 fps; the same scene with the Day 7 pets works out to about 792,000. That has not been measured: `tools/pets_perf.py` does it in Studio.

**Honest limit.** At lineup size the change is small: the pets keep the Day 6 style and read smoother and sturdier rather than different. If the owner wants a different look (another style, more detail on the faces, new poses), that is a new design pass, not a rebuild.

## 5. Icons less generic

The icons that were stock symbols now use the game's own motifs (stars, wings, the sky animals, constellations), drawn in `assets/ui/gen_ui_art.py`:

| Icon | Day 6 | Day 7 |
|---|---|---|
| Shop | shopping cart | winged crate with a gold star |
| Pets | paw print | sky fox face with a star |
| Index | open book | book with a star chart |
| Daily | calendar | night-blue gift with a moon tag and a constellation |
| Gift | gift box | pink gift sealed with a gold star |
| Wings | wings on a disc | wings with a star gem and constellations |

Kept as they were, because a player has to read them at a glance and the common symbol is the clearest: trash, lock, close, settings, timer, check, plus, info, sound and music. Sheets: `qa/ui_art/`.

**Review fixes (same session).** Besides the catch fixes in section 3: the bare Overdrive bolt was not growing (the icon keeps a 1:1 shape, so only the smaller side counted), speedline fades flattened the particles' fade-in and fade-out, and the emitter time scale was written every frame. All fixed in the review commit ("Harden the reveal and catch code after review").

## 6. Checks

| Check | Where | Result |
|---|---|---|
| Luau block and bracket check, 73 files | cloud | 0 problems |
| Catch model, 30/60/144 fps | cloud | smooth contact, same beat lengths (section 3) |
| Pets: contract, caps, repeatable build | cloud | 24 of 24 pass |
| Code review (reveal, catch, HUD) | cloud | 12 findings: 10 fixed, 2 noted (a small allocation per frame in fades; the reveal length note in section 3) |
| gate0, compile, HUD captures, reveal lengths | dev PC | `tools/day7_install.py`, results in `qa/day7_install.log` |

### To look at after the install run

1. **HUD without plates:** `qa/ui_bare_day7_studio/pc_16x9.png` and `phone_20x9.png`. If it does not look better, set `UITheme.Flags.IconPlates = true` in `src/shared/UI/UITheme.luau` and sync.
2. **One reveal by hand,** Legendary or higher: the pet should dive in at full size, catch the player with a dip and rise, and the player should sit on a four-legged pet. The speedlines should slow smoothly in the slow-motion beats, and bursts should show smoke, embers and a shock ring.
3. **Reveal lengths** in `qa/reveal_time/day7.json`: Common about 4.8 s, Secret about 13.5 s.
4. **Pets in the hub:** look at a few close up, and run `python tools/pets_perf.py` for the 80-pet cost.

## 7. Known gaps

- Nothing has run in Studio yet (see the top of this log).
- The pet triangle cost at 80 pets is worked out, not measured.
- Not tried on a phone.
- The place is not saved to Roblox by the install script; save it once the checks look right.
- The Day 6 review cut and review page are still not redone.
