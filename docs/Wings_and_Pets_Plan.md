# Constellation: Wings and Pets Plan (2026-12-07)

The owner's verdict on 2026-12-07: the eggs are okay, but the wings and the pets need work. This plan says what is wrong with each, what we will build, in what order, and how each piece is checked. The last section lists what is already done.

## 1. What is wrong now

### Wings (6 tiers, voxel, one rigid mesh each)
Compared with the wing references REF-034 to REF-051 and the in-game capture `qa/vox/wings_t1_back.png`:
1. **Too wide and flat.** The pair spans about 60% of the screen behind the player and hides the launch path. The references are compact and swept up and back.
2. **A comb, not a wing.** The feathers are separate sticks with gaps on a 0.2-stud grid, so the edges are staircases. The references have three overlapping feather rows (coverts, secondaries, primaries), each feather a chunky faceted plank.
3. **No form shading.** Tier 1 is flat white with gold tips, so it reads as paper. There is no light top, dark underside or colour ramp from root to tip.
4. **No motion.** Both wings are one welded mesh, so standing, walking, launching and gliding look the same.
5. **All six tiers share one shape.** `wing()` only changes span, tip and palette. The references give each tier its own build: storm plates (T3), jet panels with thrusters (T4), floating moon shards with a ring (T5), and gold ribs with a nebula fill (T6).
6. GalaxyWings is 2,042 triangles, over the 2,000 budget.

### Pets (24 species)
Compared with REF-104 to REF-151 and `qa/vox/pet_chick_vs_bunny.png`:
1. **Two styles side by side.** Only Sky Chick is voxel. The other 23 are still the smooth low-poly meshes, so the roster does not match the voxel islands, wings and eggs.
2. **The voxel chick has the faults our vault audit caps at 4 out of 10** (`Pet Models and Icon Craft Audit (2026-11-24)` and the anti-inflation gate in `3D Model Grading`):
   - random speckle dithering, which makes noisy yellow static;
   - tall black block eyes with no shine shape;
   - staircase edges where the reference is a smooth round chick;
   - it is 2,626 triangles, over the 1,500 budget.
3. **No motion beyond bob and turn.** Each pet is one rigid mesh, so ears, wings and tails never move.
4. **Thunder Owl faces backwards** in the menu previews.

## 2. Style direction (recommended)
We keep the pixel / bit style the owner asked for, but use **clean voxel** rather than the raw voxel of the first samples. These rules come from the vault notes `Voxel Creature Power Proportions`, `Minecraft Mod Mob Quality` and the 2026-11-24 audit:
- Use bigger, deliberate cells, sized so the model reads at play distance.
- **No random speckle.** Every cell takes its colour from a painted 3 to 4 tone ramp: light on top and on leading edges, darker underneath, with colour in the shadows and no pure black or white.
- Add a bevel light on outer edges, like a hand-painted Minecraft mob face.
- **Eyes are set into the face**, with a 2 x 2 shine and a lighter muzzle or cheek patch so the face reads from 30 studs away. No protruding block eyes.
- Give each pet one oversized signature part (horn, mane, fins, crest), with glowing accents for Epic and above.
- Check every model as a solid black silhouette at 160 px.

## 3. Wings plan
1. **One feather kit, three layered rows.** Each feather is a chunky plank with a rounded or shaped tip. The three rows overlap with no gaps between feathers. The pair is swept about 25 degrees up and back, and the span is cut to about two thirds of today's.
2. **Split each wing into left and right parts.** The server still clones and welds the wings as today (`HubServer.AttachWing`). A small client animator moves the two wing welds:

   | When | Motion |
   |---|---|
   | Idle | slow 2.5 s breathing flap of about 4 degrees |
   | Walk | small bob |
   | Launch | two big flaps |
   | Flight | swept back about 35 degrees, with a slow glide flap |
   | Landing | spread wide to brake |

   Reduced Motion keeps the wings still.
3. **One build per tier, from its references:**

   | Tier | Wings | Build |
   |---|---|---|
   | T1 | FeatherStarter | warm-white rounded feathers with gold tips |
   | T2 | PrismFeathers | pastel layered feathers; the outer row is see-through with a rainbow sheen |
   | T3 | ThunderWings | jagged storm plates with gaps and glowing cyan bolt accents |
   | T4 | AeroJets | rigid white jet panels with two glowing thruster vents, no feathers |
   | T5 | LunarShards | separate floating moon-crystal shards with a moonstone ring |
   | T6 | GalaxyWings | a gold rib frame with a glowing purple nebula fill and stars |

4. **Budget.** Each pair stays under 2,000 triangles.
5. **Trails.** Check each tier's flight trail against REF-036, 039, 042, 045, 048 and 051, and tune any that miss.

## 4. Pets plan
1. **Five body kits, reused by rescaling, recolouring and adding parts.** This follows the owner's rule for modifiers: reuse models instead of generating separate ones.

   | Kit | Pets | Count |
   |---|---|---|
   | Bird | Sky Chick, Golden Robin, Thunder Owl, Starlight Phoenix | 4 |
   | Four-legged | Wind Bunny, Cloud Puppy, Prism Fox, Sky Unicorn, Rainbow Pegasus, Spark Wolf, Lightning Griffin, Storm Dragon, Mecha Dog, Astro Cat, Moon Rabbit, Lunar Wolf, Cosmic Lion, Nebula Dragon | 14 |
   | Floating | Cloud Slime, Orbit Drone, Star Hamster (in its bubble), Alien Jelly | 4 |
   | Heavy | Crater Golem | 1 |
   | Swimmer | Galaxy Shark | 1 |

   Each species adds its own parts to its kit: ears, horns, manes, tails, wings, fins, visor, bubble or crystals.
2. **Separate moving parts.** Each model is split into Body, Head, Ears, Wings and Tail parts. The existing `poseRig` in `PetVisualController` gains breathing, an ear flick, a wing flap for birds and winged pets, and a tail sway. Each pet plays a short action every 3 to 6 seconds.
3. **Rarity craft.**
   - Commons are clean and cute.
   - Epics get a glowing accent.
   - Legendary, Mythic and Secret pets get a larger signature part and glowing cores, so they look like a chase.
4. **Budget and scale.** Each pet stays under 1,500 triangles. Stand each pet next to the player at its in-game size to check proportions.
5. **Fix Thunder Owl's facing** while it is rebuilt.
6. **Modifiers.** Golden, Rainbow and Cosmic keep working through the existing recolour path, with no new models.

## 5. Order (about one phase per day)

| Day | Work |
|---|---|
| 1 | Wing kit and the left/right split with the client animator. Samples: T1 FeatherStarter and T6 GalaxyWings. Pet kits, with samples Sky Chick v3 (Common) and Cosmic Lion (Legendary). Show the owner. |
| 2 | After the owner's OK on the samples: wings T2 to T5, then the Bird and Floating pets (8). |
| 3 | The Four-legged pets (14), Crater Golem and Galaxy Shark. |
| 4 | In-game pass: idle motion, hatch and reveal captures, phone screen check, triangle budget scan, asset ID log, save and commit. |

## 6. How each piece is checked
- **Grading.** Every model gets a harsh self-grade on the vault rubric (`3D Model Grading`). The renders are 6 views on a neutral stage plus a 160 px black silhouette. The grade is labelled as a self-grade, since Gemini and Codex are no longer available.
- **Automatic fail (4 or below):** protruding block eyes, random speckle, single-cell staircase wings, or a silhouette that cannot be read.
- **Targets.** 8 for every model, and 8.5 for Legendary and above. Rework until a model reaches it.
- **In game.** Back view of the wings at three camera distances, a flight capture, and the phone 20:9 view.
- **Studio.** Compile check, console clean after a playtest, the place saved.

## 7. What is already done

### V1 build (2026-12-06 to 2026-12-07, 50 commits)
- **Wave 0:** frozen contracts for the configs, corridor and luck math, spawn plan, remotes, bootstraps, profile schema and UI theme.
- **Wave 1:**
  - flight, pets, UI and world builder code;
  - the first uploaded meshes;
  - Milestone 1 passed: an unattended flight lands with no errors.
- **Wave 2:**
  - all pets, wings, gates, eggs and hub props placed;
  - the world rebuilt with the mesh gates;
  - the new UI screens, audio and analytics;
  - the monetization, sky event and salute servers with save-confirmed receipts.
- **M3 / M4:**
  - flight feel polish;
  - the first-play tutorial;
  - shop, index and wing shop rework;
  - the top-rarity pet rebuild;
  - windmills;
  - pre-launch media: 59 photos, 4 thumbnails and a 25 s trailer;
  - the full 2,700-stud route flown with no errors;
  - every Studio gate passing.

### Art pass (2026-12-07)
- **Pixel style:** voxel islands with jagged undersides, Roman columns, Fluent icons (MIT licence), and voxel wings and eggs.
- **Pet modifiers:** Golden 2.5% at 2x income, Rainbow 0.5% at 4x, Cosmic 0.1% at 6x. They are recolours of the same model, with a glow overlay on up to 24 world pets. These odds are waiting for the owner's review.
- **Cutscenes:**
  - staged reveal sets: a gold temple for Legendary, a rune arena for Mythic, and a crystal cocoon for Secret;
  - a 3D egg hatch, checked on PC and phone.
- **Still open:**
  - egg odds UI does not yet show size and modifier chances;
  - some models are over the triangle budget;
  - Thunder Owl's facing.

### Day 1 samples (2026-12-07, waiting for the owner's OK)
Self-grades are harsh self-grades on 6 views, a 160 px silhouette and in-game captures (Gemini and Codex are no longer
available). None reaches the 8 / 8.5 target yet; the owner's direction comes first.

| Model | Build | Tris | Asset ID | Self-grade |
|---|---|---|---|---|
| FeatherStarter (T1) | pixel-art sprite: 5 covert lobes, 2 secondaries, 3 fanned primaries, gold tips, recessed backing | 1,484 | 107858357054658 | 6.5 |
| GalaxyWings (T6) | gold S-frame with spikes and curl, 5 crystal shards on clean pixel slopes, star sparkles | 1,774 | 128210312342178 | 6.5 |
| Sky Chick v3 (Common) | clean voxel bird kit: Body + WingL + WingR, flush eyes with shine, blush | 1,366 | 80661939795656 | 7.5 |
| Cosmic Lion (Legendary) | clean voxel four-legged kit: Body + Tail, octagonal faceted galaxy mane | 1,416 | 106330898250770 | 7.5 |

- **Wings:** each pair is now about 8 to 9 studs wide (was 12 to 14.4) and sits from the lower back to above the head.
  The halves are joined to the wing Root with Motor6D "Flap" (`HubServer.AttachWing`), and
  `src/client/Flight/WingMotion.luau` flaps them: idle 4 degrees, walk 6, launch two big flaps, flight swept back 30
  degrees with a glide flap (checked in a playtest flight), landing spread. Reduced Motion keeps them still.
- **Pets:** `PetVisualController` hinges WingL / WingR / Tail parts: a short wing flutter every 4 s and a slow tail sway.
- **Tools:** `voxlib` clean mode (tone bands from the normal's height only, no AO), multi-part export with per-part
  centres, `vox_swap.py` places multi-part imports by those centres (Open Cloud turned the assembly 8 degrees), and
  grading sheets now show the in-game colours of Vox models.
- **Evidence:** `assets/models/renders/<Name>_sheet.png`, `qa/vox/v3_*.png` (T1 and T6 from behind, flight, phone 20:9,
  both pets in game). Console clean after two playtest flights; place saved.
