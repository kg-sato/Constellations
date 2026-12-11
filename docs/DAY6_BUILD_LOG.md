# Day 6 build log (2026-12-10, afternoon)

Owner's request for the day:

> I want the pets model quality to be better aswell as increase the quality of the UI

And during the work, after seeing the first new pets in the game:

> The pets artstyle is better but they look not animalistic enough, They should look more realistic

Fixed limits still hold: pay per run, wing costs and pet odds unchanged (gate0), Scale-only UI, the server in charge of currency, pickups, rolls and saves. No Studio AI meshes for pets.

## 1. Pets: from brick assemblies to sculpted animals

### What was wrong

The Day 4 pets were a few dozen large bevelled boxes each, with a stud grid on every face (`tools/art/stud_pets.py`). Beside the owner's own references they read as toy-brick robots: no taper, no curve, small faces, and in the bright hub the flat colours washed out. The owner's stud-blocky references (`References/D_V1_24_Pets/stud_blocky_ref_1..3`) are something else: stepped block sculptures with round bodies and tapered snouts and limbs.

### Decision: keep the block style, change how a pet is made

A new tool, `tools/art/sculpt.py`, rasterises smooth shapes (ellipsoids, rounded boxes, tapered capsules) onto one lattice of small cubes per pet and meshes each part's cubes per colour. The species are in `tools/art/pets5/`, the runner is `tools/art/sculpt_pets.py`, the output is `assets/models/SculptPets/`, and the sheets are in `qa/pets_v5/`.

- **Same contract, same installer.** A sculpted pet exports the same GLB nodes, JSON fields and joints as a Day 4 pet, and every build is checked against the Day 4 pet of the same id (same parts, parents, kinds and motions). `tools/stud_pets_swap.py --sculpt` installs them; without the flag the Day 4 pets go back in.
- **Shading in the mesh.** Each cube face takes a tone by direction and is darkened in two steps inside creases, counting the cubes of every part of the pet. A new colour ramp keeps the lit tone saturated and shifts the shadow hue (yellow toward orange, blue toward violet), because the old ramp lightened toward white and Roblox's daylight washed that out.
- **Studs are an accent.** Only shapes marked for it (a saddle, an armour plate, a crown) carry studs, four cubes to a stud, and only where a whole stud fits, so no stud is cut by a step. Day 4 had studs on every surface.
- **Faces are stamped.** A bitmap is painted onto the surface it meets, so eyes follow a round head and sit flush; the eye cubes move to the Face piece that mutations do not tint.
- **No flicker.** A Glow or Face piece that never moves against its parent replaces the parent's cubes where they overlap; faces between two such parts are dropped.
- **Triangle caps raised.** Common and Uncommon 6,000, Rare and Epic 8,000, Legendary 9,500, Mythic and Secret 12,000 (Day 4: 1,500, and 2,200 for Mythic and Secret). A stepped sculpture needs more faces than a few boxes. The cost is measured in section 3.

### Two samples first

Rebuilding 24 pets is expensive, so two samples (Sky Chick and Cosmic Lion) were built, uploaded and looked at in the game beside Day 4 pets before the other 22 were started. Four parallel builders then made the rest from a written brief, and every sheet was reviewed; faces of three pets were sent back once.

### First set: mascots (set aside the same day)

The first full set followed the Day 1 concept pictures: big heads, big pixel eyes with white shines, blush. It is committed (`42cb271`) and its sheets are in `qa/pets_v5a/`. The owner saw it in the game and asked for more animalistic, more realistic pets.

### Second set: real animals in small cubes

Every species was rebuilt against a second brief:

- real anatomy and proportions (a quadruped's head is a quarter to a third of its body, not half of the pet);
- limbs with joints (elbow and wrist in front, stifle and the backward hock behind), toes, hooves, talons;
- species-true heads (a wolf's long muzzle and stop, a horse's long face with the eyes on the sides, an owl's facial disc, a shark's underslung jaw);
- small eyes in the right place, two or three cubes across, with one highlight; no blush, no smiles;
- markings taken from the animal (a fox's socks and tail tip, a wolf's pale underside, barred owl chest, feather rows, belly scutes);
- a natural stance;
- the blueprint's crowns, halos, armour and glow kept, but sized so the animal reads first.

Each species function starts with a comment giving the real proportions it is built to. Species that are not animals follow the same spirit: Cloud Slime is a living drop of jelly, Orbit Drone looks engineered (its emoji face became a sensor readout), Crater Golem has a silverback's build, Alien Jelly is a real jellyfish.

- **Sizes.** The blueprint size sets a pet's larger side. A real animal is slimmer than the mascot it replaces, so the long, low ones came out small beside the player. Seven are grown to keep their presence: Prism Fox 1.35, Spark Wolf 1.4, Storm Dragon 1.3, Galaxy Shark 1.3, Cosmic Lion 1.4, Nebula Dragon 1.2, Rainbow Pegasus 1.1 (`petkit.GROW`).
- **Where the rider stands.** In the reveal the rarest pet catches the player, who lands on it. The cutscene used the top of the pet's whole box. On a real animal that is the wing tips, the halo or the crown, and the rider would stand in the air. `tools/art/pet_seats.py` measures each pet's seat: the highest level over the middle of its back where the body is still a third of its width across (so not a fin or a spine), or the top of the head for an upright creature such as the owl. The installer writes it as the attribute `SeatY`, `CutsceneClient.petTop` uses it, and the hero framing was rewritten round it (the pet's box now rises above the rider's feet).
- **A bigger mount in the reveal.** The first clips with the new pets showed a problem the model sheets could not: a real lion or dragon is about the player's size, and the rider standing on its back covered half of it in the close-up that is meant to show the pet. Day 4 already scaled a small mount up to a 5-stud footprint (at most 1.5 times), but a slim animal is long enough to pass that test. The reveal now also scales the mount by the height of its back, to a least height that grows with rarity: 3.4 studs for Common and Uncommon, 3.8 for Rare and Epic, 4.4 for Legendary, 5.0 for Mythic and 5.6 for Secret, at most 2 times (`MOUNT_MIN_SEAT` in `CutsceneClient`, applied in `PetVisualController.SpawnAerialPet`). The Cosmic Lion is shown at 1.46 times, the Storm Dragon at 2 times and the Nebula Dragon at 1.89 times; the Sky Chick stays at the 1.5 times it had. Size tiers keep their ratio, so a Colossal is still 2.5 times a Normal. This changes the reveal only: the pet that follows the player afterwards has its real size. Two things follow from a bigger mount: the other pets now hover above its highest point instead of beside the rider's shoulders, and the summary camera backs off until a mount wider than the rider's wings fits beside the rewards card.
- **How the pets are photographed.** The in-game lineup (`tools/pets_probe.py`) showed every pet head-on. A real quadruped seen head-on is a narrow sliver, so the lineup now turns each pet 38 degrees, the three-quarter view of the model sheets, on a darker floor so white pets stand out. The Mythic row photo was re-staged the same way.

## 2. UI: art and depth

### What was wrong

- The icons were recoloured stock emoji with a dark outline. Beside the owner's icon references (`References/F_UI_Icons_Thumbs/REF-186..193`) they looked generic.
- Every icon sat on a round coloured disc. That disc is the fallback for a missing image and was never meant to stay (see the bug below).
- Panels were one flat navy; cards had no depth; pets were small in their cells; the HUD numbers were hard to read over the bright hub.

### Changes

- **31 drawn icons** (`assets/ui/gen_ui_art.py`): the 16 old ones redrawn and 15 new ones (settings, check, plus, star, pedestal, crown, potion, chest, sound, music, info, skip, speed, stamina, chevron). They are drawn from signed distance fields with one light direction, an outline in a dark shade of each part's own colour, a gloss and a drop shadow, to match the references. Sheets: `qa/ui_art/`. The old glyph-only icons (gear, pedestal, chest, star, check) now resolve to drawn ones.
- **The disc bug.** An icon's fallback disc was meant to hide when its image loads. Measured in Studio: the images were loaded and the discs still showed, on all 20 icons on screen, since Day 2. `IsLoaded` does not reliably fire its changed signal, and `ContentProvider:PreloadAsync` answers Failure for an image given as an id string but Success for the same image given as the ImageLabel. The theme now asks the fetch once per image with the label and hides every disc waiting on it.
- **Depth kit** (`UITheme`): a soft drop shadow under an element (9-slice, placed from the element's measured box), an inner shade that makes a card or a well look recessed, a slow sunburst behind a featured item, and a quiet star pattern on panels. Each helper does nothing until its texture is uploaded. Used on: the modal's slab (shadow), every panel (stars), every card well (shade), pet cells in Pets, Index and Odds (dots, a light behind the pet, shade), the pet detail card, wing cards and shop cards (rays), and the sidebar buttons (shadow).
- **Pets fill their cells.** Pet pictures were fitted to the model's bounding sphere, which left a pet at about a third of its cell. They are now fitted to its box for the view angle and framed as a closer portrait (0.74 of the fitting distance), aimed a little above centre. The turning preview on the detail card is fitted as an upright cylinder.
- **Pet detail card:** each stat row carries its icon, and UNEQUIP is orange instead of the grey that read as disabled.
- **HUD:** each currency readout sits on a dark glass capsule as wide as its number.
- **Pet Index:** cells are taller, so the four pets fill the room under the tabs.
- **Shop:** VIP has a crown and the luck potion a flask.
- **UI probe:** a soft shadow's blur may fade past the screen edge, so shadow images are marked `Bleed` and the off-screen rule skips them. Nothing a player reads or taps is exempt.
- **Phone pet card:** on a phone the pet's stats card is a wide overlay with the pet on its left. The square of light rays followed the card's width there and reached 3 points past the top of a 375-point screen (the mid-game captures flagged four states). On that layout the light now follows the card's height and sits behind the pet.

## 3. Checks

All in Studio, on the dev PC.

| Check | Result |
|---|---|
| gate0 (pay per run, wing costs, pet odds, pickup counts) | PASS |
| Compile | 81 scripts, 0 errors |
| UI sweep, 7 screen shapes | 84 of 84 states clean |
| Phone menus | 25 of 25 states clean |
| Soak | 3 of 3 runs pass, 8 of 8 flights, 0 errors; server max 0.157 ms |
| Script cost in the hub | client scripts average 0.125 ms a frame (p95 0.310; Day 5: 0.134, p95 0.286) |

**Reveal lengths:** Common 4.86 s (Day 5: 4.90), Secret 13.73 s (Day 5: 13.75).

**First run on a fresh profile:** the first pet is shown 17.4 s after the character spawned (Day 5: 16.87).

**Pet cost:** the 24 pets come to 141,934 triangles (Day 4: 32,400). With 80 pets in view the scene holds 653,063 triangles and Studio stays at 60 fps on the dev PC.

## 4. Known gaps

- Not tried on a phone. The phone results above come from the device simulator.
- Nobody has played the Day 6 build by hand yet.
- In the reveal the mount is shown up to 2 times the size of the pet the player owns afterwards.
- The review cut (stills and video), the review page pictures and the published review page are not redone for Day 6.
