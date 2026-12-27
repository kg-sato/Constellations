# The 16 wings on the folding skeleton: one type a tier (27 December, after the owner's big change)

Why Magma Core works (`tools/art/wild_wings.py`): the skeleton comes first (every bone 3 to 6 rough basalt chunks on a glowing core, thick arm, hooked claws 0.5 to 0.75 studs long); a membrane in three steps from dark red over orange to a gold hem with near-black bones on it; a torn outline (skins cut in up to 26 %, sagging, drops at the hem; it fills 71 % of its hull, the weak ones 85 to 93 %); light with a cause (24 % of its surface glows, the others 0.3 to 7 %); few big shapes (5 fingers, 6 skins a side, 8,780 triangles); a third of it is really dark.

**The owner's example (qa/tmp/wing_example.png, link in BIG_CHANGES_1227.md) goes before the table:** twelve pairs, each ONE simple, clear silhouette that is recognised from far away: swept blades, a hooked bat wing, a round leaf-like wing, four glossy petals, a long level glider wing, plumes on a bare arm, a three-lobed butterfly. "It doesnt have to be the exact x / large top small under / tiny part wings i thought of in the beginning, it could be more creative." So no pair needs a second small wing below; every tier gets its own outline, own number of parts and own way to fold. The table gives material and theme; the outline must differ as much as in that picture.

| Tier | Pair | Type | Skeleton and skin | Moving parts |
|---|---|---|---|---|
| 1 | Paper | paper glider, keeps its theme | folded paper on slats, reads as the humble first pair | creases open and close |
| 2 | Rainbow | young fairy dragon | 3 fingers, pearl bones, round soft hem, one skin running through the rainbow | the hem ripples |
| 3 | Thunderbolt | storm wyvern | 3 zigzag fingers, navy skin torn in bolt shapes, electric yellow edge; no real lightning | light runs along the bones, softly |
| 4 | Aero Jet | glider | telescoping steel spars, taut white and coral sailcloth | slides shut, wrist jets flare |
| 5 | Lunar Crystal | keeps its theme | crystal panes on the new skeleton | panes catch light one after another |
| 6 | Galaxy | keeps its theme | night-sky skin, gold arm | stars drift in the skin |
| 7 | Magma Core | dragon, the measure | basalt bones, burning skin | embers, glowing cracks |
| 8 | Frost Phoenix | ice drake | frosted bones, cracked ice panes from deep blue to white, icicle hem | panes stack when tucked |
| 9 | Cyber Mecha | machine dragon | piston arm, 4 fingers, energy skin of hexagons | the skin switches on cell by cell |
| 10 | Void Raven | shadow wraith | black hooked bones, ragged skin, violet light inside the tears | shards drift off the hem |
| 11 | Olympian | golden drake | bronze-dark arm with gold plates, ivory skin with gold veins, spear-like fingers | plates shift over each other |
| 12 | Astral Glass | stained-glass dragon | keeps its panes, darker leads, a hinge at each lead | light runs pane to pane |
| 13 | Sandglass | desert sphinx | broad stepped outline, dark copper bones, amber skin | sand streams off the hem in flight |
| 14 | World Tree | forest elder dragon | widest, heaviest arm, ironwood and gold knots, 5 forked fingers, emerald to gold-green skin | sap light rises in the ribs |
| 15 | Starsea | sea leviathan | long scimitar edge, navy plates with pearl rims, night-blue skin with stars, torn turquoise hem | a second violet skin trails behind |
| 16 | First Light | seraph dragon | three real wings a side, white-gold armour, skins from white-hot to violet | they open one after another, blades of light beyond the claws |

Growth in power: fingers 3, then 4, then 5; one skin up to tier 13, two at 15, three wings a side at 16; the share that glows rises from about 10 to 30 %. Drafts and measuring script: `qa/tmp/wings_late_drafts/` (keep `limb()`, `claw()`, `plume()` with `inlay()`, First Light's colours; drop the feather fans).

## Outline, fold and flight of each pair (coordinator, 27 December; goes before both tables above where they differ)

One pair, one outline that a child can draw from memory. Material, theme and colours stay as in the table above and in `WingsConfig.luau`; a later tier is always cooler than the one before: larger, more parts, more light, more depth. Magma Core is the quality bar for every single one.

| Tier | Pair (Id) | Outline | Folds like | Flies like |
|---|---|---|---|---|
| 1 | Paper (FeatherStarter) | two small folded paper darts, crisp creases, one patch of tape; the smallest pair | pleats that close like a paper fan | hummingbird: small and very fast, he works hard for it |
| 2 | Rainbow (PrismFeathers) | fairy butterfly, two round lobes a side, soft scalloped hem | petals, two a side | moth |
| 3 | Thunderbolt (ThunderWings) | four swept-back blades a side with zigzag edges, a skin between their roots only | fan | falcon |
| 4 | Aero Jet (AeroJets) | long, narrow and level: sailplane with bent-up tips, sailcloth between steel spars | telescope and elbow, flat on the back | jet |
| 5 | Lunar Crystal (LunarShards) | one large crescent moon a side, horns up and down, made of crystal panes | panes slide over each other to a thin sickle | owl |
| 6 | Galaxy (GalaxyWings) | round and full as a cloak, one unbroken edge, night sky inside with a spiral of stars | umbrella that wraps the shoulders like a cape | glider |
| 7 | Magma Core | dragon | umbrella | dragon |
| 8 | Frost Phoenix (SaturnWings) | bare frosted arm that carries a fan of broad ice blades, the last three very long, like a phoenix' tail | blades lie down one over the other | owl, slower than 5, with long follow-through |
| 9 | Cyber Mecha (CyberWings) | hard angles: a machine arm with three folding panels of energy cells, like a fighter that transforms | panels fold in steps, one after another | falcon, short thrusts and a long hold |
| 10 | Void Raven (HorizonWings) | ragged raven cloak: high hooked shoulders above the head, long torn strips down to the calves, holes with violet light | drops shut like a cloak | dragon, silent and heavy |
| 11 | Olympian (OlympianWings) | tall and upright, a lyre: gold arm curves up and out, ivory skin in three stately folds, gold plates in rows | upper half folds down behind the lower | owl |
| 12 | Astral Glass (AstralWings) | stained-glass butterfly, two large pointed lobes a side with leads and coloured panes | petals along the leads | moth |
| 13 | Sandglass (ChronoWings) | stepped like a pyramid turned on its side, three terraces a side, amber skin between dark copper beams | terraces slide into each other | glider with a strong stroke every third beat, or falcon |
| 14 | World Tree (CanopyWings) | two giant leaves on branches, forked ribs, a few small leaves at the tips; the widest and heaviest | leaf folds along its middle rib | dragon |
| 15 | Starsea (TideWings) | manta ray: one long scimitar sweep, wave-shaped trailing edge, a second thin violet skin behind it | rolls in from the tip like a wave | glider, a wave that runs from root to tip |
| 16 | First Light (FirstLightWings) | seraph dragon, three wings a side: large, middle, small; blades of light beyond the claws | the three close over each other like a shield | moth, the three one after another |

Rules for all: no spikes for feathers, no thin sticks, no cones; broad shapes with depth, a dark, a middle and a light tone, light with a cause; closed solids; no letters of real runic alphabets, no crosses with bent arms, no wheel with bent rays (last section of CREATURE_BRIEF.md). Compare with the wings of hit games (Dragon Adventures, Creatures of Sonaria, Blox Fruits, Adopt Me's neon dragons, wing accessories of the Roblox shop) before you draw and again before you report, and say where ours is better and where not.
