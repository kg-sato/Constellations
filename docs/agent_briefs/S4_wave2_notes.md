# S4 Wave 2 notes (coordinator, after the M1 Studio check, 2026-12-07)

## Wave 1 result in Studio
- All 15 Wave 1 meshes are inserted as `ReplicatedStorage.Assets.<Folder>.<Name>` (log: `assets/models/inserted.json`). Studio screenshot: `qa/shots/pets_front_m1.png`.
- Facing is correct: built toward Blender -Y, the pets face Roblox -Z. Keep that convention.
- Vertex colours render correctly once `MeshPart.Color` is white; the coordinator's insert step now sets it. Do not bake tints into `Color`.
- This is the quality bar the coordinator accepted: chunky readable silhouettes, big glossy eyes, saturated cartoon colour blocking, clean SmoothPlastic.

## Defects to fix
- **Seam line (batch P1 owns this):** SkyChick, CloudPuppy, WindBunny and GoldenRobin each show a thin dark vertical line down the front centre of the body (belly) in Studio. It is probably split normals or duplicate verts on the mirror plane (x = 0), or two coplanar halves meeting there. P1 diagnoses it, fixes it in `tools/art/artlib.py` (P1 is the only batch allowed to edit artlib, and only for this fix; keep every existing function signature), rebuilds those 4 pets, regrades and republishes them, and says in its report what caused it. Every other batch treats artlib as read-only and simply rebuilds with it.
- `Pickup_SparkOrb` (batch W) and `FeatherStarter` (batch P3) are NEEDS_MESH_POLISH: SparkOrb's lightning veins need real geometry (raised zig-zag ridges or inset bolt shapes); FeatherStarter needs layered feather rows (3 overlapping tiers, scalloped tips) instead of a flat oval.

## Parallel-safe pipeline (the coordinator changed these for you)
- Your specs live in your own file `tools/art/batch_<id>.py`: `import models as M`, define builders with `@M.spec(folder, kind, grounded, budget, refs)` (same signature as in models.py), reuse `M.<helpers>` (eyes, belly, facing, rim_gold...), and end with
  `if __name__ == "__main__": argv = sys.argv[sys.argv.index("--") + 1:]; M.run(argv)`.
  Build: `"<blender.exe>" -b --factory-startup -P tools/art/batch_<id>.py -- <Name> [<Name> ...]`. Never edit `models.py`.
- `models.run`, `audit_models.py`, `publish.py` now update the shared JSON files under a lock (`tools/art/jsonlock.py`), so parallel batches never lose rows.
- Always pass explicit names: `python tools/art/audit_models.py assets/models/<Folder>/<Name>.glb ...`, `python tools/art/grade_views.py <Name> ...`, `python tools/art/publish.py <Name> ...`. Never run them without names in a batch: that would touch every model.
- Record grades only through `python tools/art/set_grade.py <Name> <grade> <PASS|NEEDS_MESH_POLISH> "<notes>"` (never edit grades.json by hand). Say it is a self-grade.
- Upload rule unchanged: audit OK and grade >= 7 (`publish.py` skips the rest).

## Folders / names (CONTRACTS 9)
`Assets.Pets.<SpeciesId>`, `Assets.Wings.<WingId>` (attachCFrame via `attach_origin`, as FeatherStarter does), `Assets.CorridorProps.ArchGate_<1..6>` (mid-air gate the player flies through at each section boundary, centre pivot, opening axis = flight axis; the opening frames the 130 x 70-stud flight window (`CorridorMath.HALF_WIDTH` 65, `HALF_HEIGHT` 35), so build it ~144 wide x 84 tall inside, chunky frame; section palette + REF from `ZonesConfig` `GateRef`; the gate tilts with the 20-degree climb in the world builder, so build it upright), `Assets.Eggs.Egg_<1..6>` (grounded, ~6 studs tall, section palette), `Assets.Props.Shrine` / `WingShopArch` / `DailyChest` (grounded, bottom-centre pivot; Shrine ~14 studs, WingShopArch ~24 studs wide walk-through arch, DailyChest ~6 studs).
