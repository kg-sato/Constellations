# S3 Wave 2 fixes (coordinator, after running your Wave 1 build in Studio, 2026-12-07 01:20)

Build report (Edit, `tools/gates/build_world.luau` with the uploaded textures `assets/textures/uploads.json`):
Hub 165 parts, Plots 248, Corridor 444 (38 MeshParts: StormCloud clones), Biomes 102, Lighting ok; world 959 / 2500 parts. One warning: `Lighting.Technology could not be set to Future` (plugin security; leave Technology alone and drop that attempt so the report is clean).
The M1 flight test on your pad and ground slabs passed (landing on Biome_2 worked).

Fix first:
1. **Z-fighting (24 hits)**: `GroundBiomes.Biome_<1..6>` vs `GroundBiomes.BiomeDecor_<n>.Trim`, 4 each, area 0.3 studs^2, normals +-Z: the trim end faces are coplanar with the slab end faces. Inset the trims 0.05-0.1 studs from the slab ends (or extend them past) so no faces share a plane.
2. **Hub runway arch** (seen in `qa/shots/hub.png`, `stations.png`): two brown poles + flat green beam read as a plain goalpost. Make it a proper launch gateway (REF from B_Hub_Wings_Props / A_Map_Studs) or remove it in favour of the S4 meshes.
3. The stations are small and plain next to the references (Training Shrine = thin cyan pillar, Wing Shop = small white roof): S4 batch W is building `Assets.Props.Shrine`, `WingShopArch`, `DailyChest`, `Assets.Eggs.Egg_<z>` and `Assets.CorridorProps.ArchGate_<z>` right now. Clone them when present (`ReplicatedStorage.Assets`), keep your primitives as fallbacks, and size the station plinths for them (Shrine ~14 studs tall, WingShopArch ~24 wide walk-through, DailyChest ~6, eggs ~6 tall, ArchGate opening ~144 x 84 framing the 130 x 70 flight window, tilted with the 20-degree climb).
4. Then the Wave 2 brief goals (`S3_wave2.md`). Screenshots present now: `qa/shots/{hub,pad,plots,stations,zone1,zone3,ground1}.png`; the coordinator will capture the rest after your next build.
