# Constellation: Wing Reference Brief (draft, 2026-12-07)

What references we need for the six wing tiers, so each tier gets its own look while all of them share one formula, and each tier is clearly cooler than the last. Written after the wing spike (`qa/wingspike/board_1.png`, `board_2.png`, commit 4266935).

## Owner direction (2026-12-07)
- Wings are a separate art style from the voxel pets and map. They must look like real feathered wings, not blocks.
- The **baked shell** spike (8) has the best mesh and texture.
- The **Roblox AI** spikes (2, 3) have the best overall look: a **top wing and a bottom wing** on each side.
- Every tier is unique but does not break the formula, and the tiers get exponentially cooler.

## 1. The formula (every tier keeps these)
1. **Silhouette: top + bottom wing per side.** A big top wing swept up and out, and a smaller bottom wing swept down and out, both growing from one shoulder joint on the upper back. From behind, each side reads as a sideways "V", and the pair as an "X".

   ```
          \\\\            ////        top wings: long, up and out
            \\\\  (  )  ////
               \\ |  | //            shoulder joint on the upper back
               // |  | \\
             ///  |  |  \\\         bottom wings: about 55-65% of the top length, down and out
   ```
2. **Build: baked shell.** A high-detail model of the real shapes (each feather, plate or crystal) is baked onto a low-poly shell with one 1024 colour map. Cutout edges only where the tips separate. Under 2,000 triangles a pair. No normal or roughness maps.
3. **Readable shading.** Darker gaps between feather rows, a light leading edge and tips in the tier's secondary colour. The in-game shots must not look washed out (spikes 7 and 8 were too pale in Roblox lighting).
4. **Same rig.** Four moving parts: TopL, TopR, BottomL, BottomR. The bottom wings flap a little behind the top ones, so the pair ripples.
5. **Palette from `WingsConfig.Colors`** (Primary, Secondary, Trail), unchanged.
6. **Size grows with tier:** span 12 studs at T1 up to 16 at T6.
7. **Must pass:** a 160 px black silhouette that reads as wings, the back view in flight not hiding the launch path, and the phone 20:9 view.

## 2. The escalation ladder
Each tier keeps everything from the tier below and adds one new layer:

| Tier | Adds | Glow | Moving extras |
|---|---|---|---|
| T1 Starter Feathers | the formula itself | none | flap only |
| T2 Prism Feathers | colour: an iridescent pastel gradient, see-through tips | soft sheen | shimmer sparkles |
| T3 Thunderbolt Wings | shape: jagged bolt-cut feather tips | glowing cyan veins | spark crackles |
| T4 Aero Jet Wings | material: armoured feather plates in metal | glowing trim lines | shoulder thrusters fire in flight |
| T5 Lunar Crystal Wings | structure: crystal feathers float apart with gaps | glowing crystal cores | shards bob; a moonstone ring orbits |
| T6 Galaxy Starlight Wings | living surface: moving nebula inside a gold rib frame, plus a third small middle pair | full glow | stars drift inside the wings; constellation sparkles |

## 3. Per-tier reference needs

### T1 Starter Feathers (free; Breeze Valley)
- Look: soft white angel wings with gold feather tips. Clean, friendly, a little plain on purpose.
- Feathers: rounded tips, three clear rows on the top wing, two on the bottom.
- References: white angel wings with gold tips, back view on a plain background; one feather close-up with soft painted shading.

### T2 Prism Feathers (250; Rainbow Cloudlands)
- Look: the T1 shape, with feathers that shift pastel pink to sky blue along each row and see-through rainbow tips.
- References: iridescent or opal feathers, pastel rainbow wings, back view; one close-up of a sheen across feathers.

### T3 Thunderbolt Wings (3,000; Thunder Spire)
- Look: storm-blue feathers whose tips are cut into zigzag bolt shapes, with glowing cyan veins along each feather shaft.
- References: lightning or storm bird wings (thunderbird), electric-vein textures, back view; one bolt-tip feather close-up.

### T4 Aero Jet Wings (25,000; Starlight Orbit)
- Look: still feathers in layout, but each feather is a white armour plate with cyan trim, and a thruster nozzle sits at each shoulder joint.
- References: mech or sci-fi feather wings (armour-plate wings), jet thruster nozzles, back view; one close-up of plate joins and trim.

### T5 Lunar Crystal Wings (150,000; Lunar Crater)
- Look: pale silver-blue crystal feathers with small gaps between them, as if held by magic, and a thin moonstone ring behind the back.
- References: crystal or ice shard wings with floating pieces, moonstone and halo rings, back view; one close-up of a translucent crystal feather.

### T6 Galaxy Starlight Wings (800,000; Zodiac Nebula)
- Look: a gold rib frame shaped like feathers, filled with a moving purple nebula and stars, with a third small middle pair of wings. Biggest and brightest.
- References: galaxy or nebula wings with a gold frame, cosmic seraph wings with three pairs, back view; one close-up of the nebula fill and gold ribs.

## 4. What makes a reference usable
- A **back view** with both sides visible, symmetric, on a plain background. Bonus: front and 3/4 views.
- Shows the **top + bottom** layout, or adapts cleanly to it.
- Stylized painted realism, like spike 8. Not photoreal, not voxel, not faceted low-poly.
- No text or watermark. A third-party image is used only as a style guide and never shipped.

## 5. How we get them (proposal)
1. I gather two or three real examples per tier (ArtStation, Sketchfab, the Roblox catalog, game art) into a board.
2. I make one clean hero image per tier, a back view in the formula, with the local FLUX model in ComfyUI. It's free and runs on this PC.
3. The owner picks or corrects the hero image per tier. That image becomes the build reference (and the Roblox AI guide image, if used).
4. These replace `REF-034/035`, `037/038`, `040/041`, `043/044`, `046/047` and `049/050` (front and back). The trail references stay as they are.

## Open
- Is T4's armour-plate take right, or should T4 change theme?
- Is the third middle pair for T6 only, or should T5 get it too?
