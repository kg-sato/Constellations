# Constellation — Day 3 Stud-Blocky Pets Blueprint (All 24 Species)

## Mandatory Visual References (Inspect Before Building)
Read these three image files first:
1. `References/D_V1_24_Pets/stud_blocky_ref_1.png` — Chunky stud-textured Rainbow Gorilla: unmistakable blocky silhouette, visible Roblox stud pattern on broad surfaces, bold rectangular eyes & brow slabs.
2. `References/D_V1_24_Pets/stud_blocky_ref_2.png` — Crisp faceted geometric T-Rex: clean flat-shaded blocks/tapered wedges, sharp jaw & wedge teeth, angled sculpted brow, zero soft organic blobs.
3. `References/D_V1_24_Pets/stud_blocky_ref_3.png` — Layered geometric stud scaling & clean Roblox plastic/stud contrast.

**Hard Bans (Zero Exceptions):**
- **DO NOT use Roblox Studio AI `generate_mesh`** for pets. Delete all Day 2 `generate_mesh` smooth plastic pet assets from `ReplicatedStorage.Assets.Pets`.
- **DO NOT build tiny `~12`-voxel Day 1 cubes** (`wip_pets_v3.jpg`).
- **NO random per-pixel speckle dithering**, NO smooth Subdivision/clay sculpting, NO bulging round/anime decals, and NO black comic outlines.

---

## Global Stud-Blocky Craft Rules (Blender 4.3.2 -> Open Cloud -> `Assets.Pets.<Id>`)

### 1. Geometry & Stud Surfaces
- Construct every species strictly in headless Blender out of **crisp flat-shaded rectangular blocks, tapered prism boxes, stepped armor slabs, and clean angled wedges** (`flat shading` / sharp split normals so edges read crisp under Roblox lighting).
- Apply a **subtle baked Classic Roblox Stud relief texture** onto broad flat top/back/saddle/wing surfaces (matching `stud_blocky_ref_1.png`), while keeping faces, eyes, teeth, beaks, and glowing neon accents smooth.
- Keep each species **between `450` and `1,500` triangles** (`<= 2,200` tris allowed for Mythic/Secret species with multi-blade wings, crowns, and halos).

### 2. Color Ramps & Mutation Compatibility
- Paint clean 3–4 tone flat color-blocking matching `PetsConfig.Colors` (`Primary`, `Secondary`, `Accent`): bright lit top planes, saturated mid-tone sides, cool shaded undersides, crisp geometric stripes/plates.
- **No unlit black (`0,0,0`) or pure white (`255,255,255`) blocks** except small eye shine pixels and accent rims.
- Separate glowing Neon accent meshes (`EyeGlow`, `CoreGlow`, `TrimGlow`) cleanly from main body MeshParts so `Golden`, `Rainbow`, `Cosmic`, `Solar`, `Storm`, and `Eclipse` mutations tint cleanly without washing out eyes/faces.

### 3. Faces & Eyes (Anti-Uncanny Rule)
- Carve **recessed rectangular eye sockets** behind a slight brow/cheek overhang.
- Build **blocky rectangular or angled-trapezoid eyes**: crisp dark-navy/charcoal eye block + subtle iris stripe + crisp bright white square shine block in the upper corner (`stud_blocky_ref_1.png`, `stud_blocky_ref_2.png`).
- **Fierce species** (`SparkWolf`, `StormDragon`, `CraterGolem`, `LunarWolf`, `GalaxyShark`, `CosmicLion`, `NebulaDragon`) receive modeled **stepped jaw plates with sharp white wedge teeth/fangs**.

### 4. Scale, Pivot & Articulated Multi-Part Rig
- **Orientation & Root:** Front of every pet MUST face **`-Z` (`LookVector`)**. Bottom center sits at local `Y = 0` (`Root` invisible part `Size = 1,1,1`). Keep `DoubleSided = false` unless genuinely thin wing/fin cards, no inverted normals.
- **Base `1.0x Normal` Height / Length Target (Bigger & Stronger Presence Beside R15 Avatar):**
  - Common / Uncommon / Rare: **`3.2 – 3.8` studs**
  - Epic: **`4.2 – 4.6` studs**
  - Legendary: **`5.0 – 5.5` studs**
  - Mythic: **`5.6 – 6.2` studs**
  - Secret: **`6.4 – 7.0` studs**
- **Articulated `Motor6D` Parts (`PetVisualController.luau`):** Export separated articulated sub-meshes instead of one rigid lump:
  - Always include `Body` + `Head` (so pets bob, nod, and turn toward the player).
  - Add `WingL` + `WingR` on winged/flying pets; `EarL` + `EarR` on eared pets; `Tail` on quadrupeds/dragons/birds/shark; `LegFL/FR/BL/BR` (or paired `LegL`/`LegR` / `Tentacles`) and `Halo`/`Ring` where specified so pets breathe, flap, wag, trot, and swoop heroically in the Icarus rescue cutscene!

---

## Complete 24-Pet Blueprint (`PetsConfig.List`)

### Section 1 — Breeze Valley
| Pet (`Id` / `Name`) | Rarity / Size / Motion | Parts Rig | Exact Stud-Blocky Silhouette & Signature Details | Palette & Neon Accents |
| :--- | :--- | :--- | :--- | :--- |
| **`SkyChick`**<br>Sky Chick | Common<br>`3.2` studs<br>Ground | `Body`, `Head`, `WingL`, `WingR`, `Tail` | Plump boxy egg-torso + wide stepped chest bib, chunky 3-tuft stepped crest on top of head, sturdy wedge orange beak + webbed blocky feet, cute stubby stud-textured wings & flared 3-wedge tail feathers. Bold rectangular glossy eyes with rosy cheek squares. | Sunny gold-yellow `Primary` (`255,226,92`), cream chest `Secondary` (`255,250,235`), warm tangerine beak/feet `Accent` (`255,150,40`). |
| **`WindBunny`**<br>Wind Bunny | Uncommon<br>`3.5` studs<br>Ground | `Body`, `Head`, `EarL`, `EarR`, `Tail`, `Feet` | Upright chunky sitting bunny silhouette with broad lower haunches, fluffy boxy cottonball tail, oversize tall beveled block ears angled back with recessed pastel inner ear plates + subtle wind-swirl rune badge on chest, stud-textured back. | Mint-pastel `Primary` (`200,255,225`), crisp white belly/muzzle/tail `Secondary` (`255,255,255`), soft coral inner ears & nose `Accent` (`255,160,190`). |
| **`CloudPuppy`**<br>Cloud Puppy | Rare<br>`3.6` studs<br>Ground | `Body`, `Head`, `EarL`, `EarR`, `Tail`, `Legs` | Heroic boxy corgi/samoyed puppy stance: puffed layered blocky cloud-ruff collar around neck, floppy heavy beveled ears, curled blocky cloud-puff tail, crisp dark nose cube & happy open blocky smile, stud-textured saddle patch on back. | Cloud white `Primary` (`250,250,255`), sky-blue cloud ruff & collar plates `Secondary` (`190,225,255`), warm cocoa nose/paws `Accent` (`90,70,60`). |
| **`GoldenRobin`**<br>Golden Robin | Epic<br>`4.3` studs<br>Flying | `Body`, `Head`, `WingL`, `WingR`, `Tail` | Sleek chest-forward songbird hunter stance: fierce arched brow ridge, glowing ember crest feathers sweeping back, golden armor gorget across chest, broad layered 2-row stepped blocky wings with tipped primary blades & spread tail fan. | Vibrant golden-amber `Primary` (`255,170,40`), sunlit yellow chest/wing bars `Secondary` (`255,220,90`), glowing Neon sunset-orange `Accent` tips & eyes (`255,90,40`). |

### Section 2 — Rainbow Cloudlands
| Pet (`Id` / `Name`) | Rarity / Size / Motion | Parts Rig | Exact Stud-Blocky Silhouette & Signature Details | Palette & Neon Accents |
| :--- | :--- | :--- | :--- | :--- |
| **`CloudSlime`**<br>Cloud Slime | Common<br>`3.3` studs<br>Ground | `Body`, `PuffL`, `PuffR`, `Crown` | **NO eyeballs in hair!** Chunky beveled cube-slime body resting on a tiered stepped cloud base (`stud_blocky_ref_1` proportions), 2 detached small orbiting cloud-cube puffs flanking the sides, small cute blocky star hairpin on top, wide cheerful pixel smile & inset dark-navy square eyes cleanly on the front face. | Gradient pastel pink->lavender `Primary` (`255,170,220`), baby-blue lower cloud skirt `Secondary` (`150,210,255`), pure cloud-white puffs `Accent` (`255,255,255`). |
| **`PrismFox`**<br>Prism Fox | Uncommon<br>`3.6` studs<br>Ground | `Body`, `Head`, `EarL`, `EarR`, `Tail` | Alert seated fox silhouette: sharp angled diamond snout, tall pointed wedge ears with glowing crystal tips, layered blocky cheek-ruffs, huge oversized bushy 3-segment wedge tail tipped in glowing cyan prism crystal, stud-textured back armor strip. | Warm coral-orange `Primary` (`255,128,100`), electric cyan-aqua crystal ear/tail tips `Secondary` (`90,230,240`), cream chest/snout `Accent` (`255,255,255`). |
| **`SkyUnicorn`**<br>Sky Unicorn | Rare<br>`3.8` studs<br>Ground | `Body`, `Head`, `Tail`, `Mane`, `Legs` | Proud trotting boxy steed silhouette: crisp stepped blocky snout, thick **faceted golden spiral horn** protruding cleanly above brow, chunky 3-tone pastel stepped mane cascading along neck + matching tail, golden hoof caps, subtle stud saddle blanket. | Crisp alabaster `Primary` (`255,255,255`), pastel rose/sky stepped mane & hooves `Secondary` (`255,180,230`), metallic/glowing gold horn `Accent` (`255,210,60`). |
| **`RainbowPegasus`**<br>Rainbow Pegasus | Legendary<br>`5.2` studs<br>Flying | `Body`, `Head`, `WingL`, `WingR`, `Tail`, `Legs` | Commanding airborne winged-horse build: heroic raised chest with sculpted **gold breastplate & star medallion**, armored crown-horn, huge sweeping **dual-row rainbow-gradient stepped blocky wings** angled dramatically out & up, flowing stepped pastel tail, golden hoof boots. | Radiant white `Primary` (`255,255,255`), sky-blue crest & armor trim `Secondary` (`160,220,255`), neon rainbow wing blades & pink/gold accents (`255,120,200`). |

### Section 3 — Thunder Spire
| Pet (`Id` / `Name`) | Rarity / Size / Motion | Parts Rig | Exact Stud-Blocky Silhouette & Signature Details | Palette & Neon Accents |
| :--- | :--- | :--- | :--- | :--- |
| **`SparkWolf`**<br>Spark Wolf | Uncommon<br>`3.7` studs<br>Ground | `Body`, `Head`, `Jaw`, `Tail`, `Legs` | Aggressive prowling wolf build: lowered shoulders, jagged stepped lightning-bolt cheek tufts, **modeled upper/lower jaw with crisp wedge fangs**, sharp glowing yellow bolt insignia plates mounted on hips & tail, stud-textured back ridge. | Storm cobalt blue `Primary` (`60,150,255`), ice-blue ruff & underbelly `Secondary` (`200,230,255`), Neon electric-yellow bolt plates & eyes (`255,230,40`). |
| **`ThunderOwl`**<br>Thunder Owl | Rare<br>`3.7` studs<br>Flying | `Body`, `Head`, `WingL`, `WingR`, `Tail` | Barrel-chested armored sentinel owl (**verified facing `-Z`!**): oversized horned ear-tufts crackling like lightning bolts, carved gold chest shield plates, fierce glowing cyan eyes behind bold gold spectacles/brows, layered stepped storm-blue wings & flared tail blades. | Deep storm-navy `Primary` (`40,60,130`), metallic gold beak/brows/chest armor `Secondary` (`255,200,60`), Neon cyan eye-rings & wingtips (`60,230,255`). |
| **`LightningGriffin`**<br>Lightning Griffin | Epic<br>`4.4` studs<br>Flying | `Body`, `Head`, `WingL`, `WingR`, `Tail`, `Legs` | Mythical hybrid warrior pose: eagle head with hooked sharp gold wedge beak + feathered crest, lion hindquarters with blocky clawed paws, thick **stepped sky-blue + gold-trimmed wings** spread in attack stance, tufted lightning-tip tail. | Royal azure `Primary` (`70,150,255`), bright gold beak/armor/chest crest `Secondary` (`255,205,60`), crackling white/cyan Neon trim (`255,255,255`). |
| **`StormDragon`**<br>Storm Dragon | Mythic<br>`5.8` studs<br>Flying | `Body`, `Head`, `Jaw`, `WingL`, `WingR`, `Tail` | **Heroic armored storm wyrm**: broad chest with dark slate & electric-cyan armor plates, sweeping swept-back jagged lightning horns, **snarling jaw with white fangs**, glowing yellow lightning spine spikes down back to spear-tipped tail, colossal jagged faceted storm wings with Neon veins + floating lightning crown. | Electric cyan-teal scales `Primary` (`60,220,240`), gunmetal/cloud steel armor `Secondary` (`200,210,225`), Neon lightning-gold horns, spines & eyes (`255,240,80`). |

### Section 4 — Starlight Orbit
| Pet (`Id` / `Name`) | Rarity / Size / Motion | Parts Rig | Exact Stud-Blocky Silhouette & Signature Details | Palette & Neon Accents |
| :--- | :--- | :--- | :--- | :--- |
| **`OrbitDrone`**<br>Orbit Drone | Uncommon<br>`3.4` studs<br>Flying | `Body`, `Ring`, `ThrusterL`, `ThrusterR` | Sleek sci-fi octagonal/boxy satellite core (no plain smooth sphere): beveled armored white chassis with stud top plate, tilted glowing **cyan gyroscopic orbit ring** spinning around waist, flanking articulated thruster pods, glowing wide cyber-visor bar with blinking pixel eyes & antenna mast. | Satin spacesuit white `Primary` (`245,248,255`), Neon cyan visor/rings/jets `Secondary` (`60,230,255`), dark titanium joints `Accent` (`40,50,70`). |
| **`StarHamster`**<br>Star Hamster | Rare<br>`3.5` studs<br>Flying | `Body`, `Head`, `Jetpack`, `Ring` | Chunky chubby space-explorer hamster standing upright in a **stepped retro spacesuit collar + thruster jetpack**: huge puffed blocky cheeks, round mouse-block ears, cute pixel eyes behind an **angular open-rim cyan holo-visor shield** (no opaque solid helmet blocking the face), small floating star backpack trail. | Warm ginger-orange fur `Primary` (`255,160,70`), cream belly/cheeks/suit `Secondary` (`255,240,215`), translucent/Neon starlight-blue visor rim & thrusters (`170,230,255`). |
| **`MechaDog`**<br>Mecha Dog | Epic<br>`4.3` studs<br>Ground | `Body`, `Head`, `EarL`, `EarR`, `Tail`, `Legs` | Heavy tactical cyber-hound: blocky white & cobalt armored fuselage with exposed hydraulic leg pistons, heavy angular **glowing cyan visor eyes**, articulated radar-fin ears, twin dorsal jet vents, rigid segmented laser-blade tail. (Verify spawns 100% cleanly in world + UI!) | Ceramic white armor `Primary` (`245,248,255`), cobalt mecha frame `Secondary` (`40,90,220`), Neon cyber-cyan optics & core vents (`60,230,255`). |
| **`AstroCat`**<br>Astro Cat | Mythic<br>`5.7` studs<br>Flying | `Body`, `Head`, `Tail`, `Ring`, `WingL/R` | Regal floating space-feline: sleek dark-nebula spacesuit with white star-patterned chest plates & gold trim, sharp pointed cat ears with neon tips, **haloed translucent energy helm ring** orbiting around head (never hiding face), wide glowing cyber-cat eyes, hovering twin holographic thrusters/fins & curved cosmic tail. | Deep twilight indigo `Primary` (`70,60,120`), bright spacesuit white plates `Secondary` (`250,250,255`), Neon aqua-cyan halo, eyes & jet fins (`90,240,255`). |

### Section 5 — Lunar Crater
| Pet (`Id` / `Name`) | Rarity / Size / Motion | Parts Rig | Exact Stud-Blocky Silhouette & Signature Details | Palette & Neon Accents |
| :--- | :--- | :--- | :--- | :--- |
| **`AlienJelly`**<br>Alien Jelly | Rare<br>`3.8` studs<br>Flying | `Body` (Bell), `Core`, `Tentacle1..6` | **Complete rebuild (zero smooth plain sphere!):** Faceted octagonal crystal-block medusa bell with glowing internal geometric energy cube (`Core`), **stepped translucent dome rim**, expressive **bright glowing blocky eyes & mischievous brow** on the front face, and **6 articulated segmented glowing tentacles** waving cleanly in `PetVisualController`. | Translucent Neon alien-lime bell `Primary` (`140,255,80`), glowing electric-cyan tentacle tips & core `Secondary` (`60,230,255`), crisp white spots & eye shine `Accent` (`255,255,255`). |
| **`MoonRabbit`**<br>Moon Rabbit | Epic<br>`4.4` studs<br>Ground | `Body`, `Head`, `EarL`, `EarR`, `Halo`, `Tail` | **Verified facing `-Z`!** Mystical lunar hare perched regally: upright blocky body clad in silver-blue crescent shoulder armor, **huge floating glowing golden crescent moon crest** hovering between tall faceted ears, studded chest brooch, soft glowing orb tail. | Silver-moonlight pearl `Primary` (`235,240,255`), ice-periwinkle cape & ear trim `Secondary` (`160,200,255`), Neon lunar-gold crescent & eyes (`255,220,90`). |
| **`CraterGolem`**<br>Crater Golem | Legendary<br>`5.4` studs<br>Ground | `Body`, `Head`, `ArmL`, `ArmR`, `Core`, `Crown` | **Verify spawns cleanly!** Towering broad-shouldered colossus (`stud_blocky_ref_1` Gorilla proportions): massive chiseled regolith torso cracked open by a **blazing glowing blue crystal chest core**, asymmetrical massive smashing fists, floating shoulder boulders with cyan rune bands, jagged **ice-crystal spire crown**. | Moon-slate stone `Primary` (`150,150,165`), deep basalt plates `Secondary` (`60,160,255`), blazing Neon glacier-cyan chest core, eyes & shoulder shards (`140,230,255`). |
| **`LunarWolf`**<br>Lunar Wolf | Mythic<br>`5.9` studs<br>Ground | `Body`, `Head`, `Jaw`, `Tail`, `Crescent` | Towering mystic alpha hound: chiseled silver-grey armored wolf with **giant golden moon-crescent horns** curving upward behind its head, heavy purple-and-gold chest collar, snarling fangs & glowing golden eyes, sweeping double-tailed moon-mist plumes trailing behind. | Moonlit silver `Primary` (`200,205,235`), royal shadow-violet armor `Secondary` (`70,60,150`), gleaming gold horns, trim & blazing eyes (`255,230,120`). |

### Section 6 — Zodiac Nebula
| Pet (`Id` / `Name`) | Rarity / Size / Motion | Parts Rig | Exact Stud-Blocky Silhouette & Signature Details | Palette & Neon Accents |
| :--- | :--- | :--- | :--- | :--- |
| **`GalaxyShark`**<br>Galaxy Shark | Epic<br>`4.5` studs<br>Flying | `Body`, `Head`, `Jaw`, `FinL`, `FinR`, `Tail` | **Verified facing `-Z`!** Aggressive flying space-shark torpedo: broad wedge hammer/great-white snout with sharp glowing teeth under fierce brow plates, soaring armored pectoral wings/fins tipped in Neon magenta, tall curved dorsal fin carrying starry nebula stripes & articulated sweeping crescent tail fin. | Deep cosmic purple `Primary` (`110,60,200`), vibrant Neon magenta fin edges & gill vents `Secondary` (`255,90,200`), bright starlight teeth & belly stripes `Accent` (`255,255,255`). |
| **`CosmicLion`**<br>Cosmic Lion | Legendary<br>`5.4` studs<br>Ground | `Body`, `Head`, `Jaw`, `Mane`, `Tail` | **Complete heroic rebuild:** Massive proud king-of-the-heavens stud-blocky lion (`stud_blocky_ref_1` shoulder power + stepped plates). Dramatic **3-layer spiked purple/magenta cosmic mane wedges** radiating around a fierce carved gold face, **modeled jaw with fangs**, heavy **gold stud-embossed chest & paw armor**, glowing nebula star-tuft tail. | Sovereign gold armor & face `Primary` (`255,195,60`), deep royal nebula purple mane & torso `Secondary` (`120,60,200`), Neon magenta star-mane tips & eyes (`255,120,230`). |
| **`StarlightPhoenix`**<br>Starlight Phoenix | Mythic<br>`6.0` studs<br>Flying | `Body`, `Head`, `WingL`, `WingR`, `Tail` | Majestic hovering cosmic firebird (never perched on ground): swept-back triple-plume golden crown crest, ornate gold chest shield, **colossal 2-layer stepped blocky wings** blending magenta -> crimson -> blazing gold tips, long **3-ribbon flowing stepped comet tail** with floating diamond star tips (`ref_throw_food_for_animals.png` silhouette clarity). | Brilliant star-magenta `Primary` (`255,70,190`), radiant gold crest, beak & wing tips `Secondary` (`255,200,60`), bright star-white glowing core & eyes (`255,255,255`). |
| **`NebulaDragon`**<br>Nebula Dragon | Secret<br>`6.8` studs<br>Flying | `Body`, `Head`, `Jaw`, `WingL`, `WingR`, `Tail`, `Crown` | **Apex centerpiece Secret creature:** Towering stud-blocky cosmic dragon dwarfing the avatar. Stepped **gold crown & colossal swept-back constellation horns**, fierce sculpted snout with fangs & blazing cyan/magenta eyes, armored gold belly plates & shoulder pauldrons, **massive multi-blade cosmic wings** stamped with glowing constellation star-lines & gold leading edges, glowing cosmic heart core, and spiked mace-tail. | Deep royal-void indigo `Primary` (`100,50,180`), heavy metallic gold horns, armor & wing frames `Secondary` (`255,200,70`), blazing Neon magenta/cyan constellation lines & core (`255,110,240`). |

---

## Mandatory Verification Checklist for Priority 3
1. Export all 24 `.glb` assemblies + textures cleanly, upload via Open Cloud (`tools/oc_upload.py` or batch pipeline), and install into `ReplicatedStorage.Assets.Pets`.
2. **Lineup & Size Audit:** Capture 6 section lineup sheets + 1 full 24-pet comparison strip **standing beside an R15 avatar at `1.0x Normal` scale** (`check_e_sheet.jpg` format), plus `Normal / Giant / Colossal` comparison shot on `NebulaDragon` and `CosmicLion`.
3. **160 px Silhouette & `-Z` Check:** Verify every pet reads clearly as a solid black `160 px` silhouette AND faces `-Z` forward in both world placement AND `PetsScreen` / `IndexScreen` `ViewportFrame`s (`SkyChick` through `NebulaDragon`).
4. **Mutation Tint Check:** Verify `Golden`, `Rainbow`, and `Cosmic` recolors on at least 3 species (`CloudSlime`, `AlienJelly`, `CosmicLion`) so glowing eyes and face geometry remain cleanly legible.
