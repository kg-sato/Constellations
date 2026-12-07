# S3 — World art pass from Studio screenshots (Wave 2)

Role: Subagent 3 "World & Architecture", Wave 2. Your Wave 1 builders are in the place; the coordinator captured Studio screenshots of the result. Now raise the world to the reference look.

## You own
Same as Wave 1 (`src/server/WorldBuilder/**`, `assets/textures/**`).

## Must read
`docs/agent_briefs/S3_wave1.md` (all rules still apply, including the chunked-yield correction: build per group in a container outside the DataModel, parent, `task.wait()`), your Wave 1 code, `docs/agent_briefs/S3_wave2_fixes.md` (coordinator findings: z-fight scan output, build report, problems seen in screenshots — fix every item first), the screenshots `qa/shots/*.png` (hub, pad, plots, stations, zone1..6, ground1..6; view each with the Read tool) side by side with the references for the same place (`References/A_Map_Studs`, `B_Hub_Wings_Props`, `C_Sections_1_6`; checklist rows), vault `Research/3D and Art/Soft Pastel Cartoon Look (2026-11-16).md`, `Research/Roblox Engine/Fog haze and volumetric light in Roblox.md`, skill `roblox-lighting`.

## Goals
- For each screenshot write down (in your report) the 3 biggest gaps against its references, then close them: landmark silhouettes per section (Breeze Valley windmill hills and grass islands, Rainbow Cloudlands rainbow arches and candy clouds, Thunder Spire stormy spires with lightning crystals, Starlight Orbit planets and ring arcs, Lunar Crater moon rocks and craters, Zodiac Nebula star clusters and constellation lines), richer hub stations (Wing Shop arch, Training Shrine, Daily Chest stand, egg stands with section colours), plot dressing (fence, banner, glow ring under each pedestal), ground biome props (trees, rocks, crystals) — all within the part budget (whole world < 2,500 parts + meshes) and the style split (studs only on floor/plots/ground slabs).
- Lighting/atmosphere readable at Graphics Quality 1 and 10: bright sky, soft fog per zone (`ZonesConfig.Lighting`), Atmosphere density < 0.35, no blown-out PointLights (>= 4 studs from surfaces), no dark/gothic palette.
- Use uploaded meshes when the coordinator has inserted them (`ReplicatedStorage.Assets.Props.*`, `CorridorProps.ArchGate_<z>`, `Eggs.*`), primitives otherwise.
- Zero z-fighting (coplanar same-facing overlaps) — the coordinator re-runs `tools/gates/zfight_scan.luau` after your build.

Success = every gap you listed is addressed in the builders, the build report stays clean, and the next screenshots read clearly closer to the references.
