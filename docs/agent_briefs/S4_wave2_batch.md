# S4 batch — more meshes with the Wave 1 pipeline (Wave 2)

Role: one of several parallel "Pets, Wings & VFX" mesh builders. Your batch (the exact model list) is in the prompt that launched you. Other builders make other models at the same time.

## You own (create only these)
- `tools/art/specs/<Name>.py` (or the spec format the Wave 1 pipeline uses) for each model in your batch, plus at most one helper module `tools/art/ext_<batchId>.py` if you need shared shapes the library lacks.
- `assets/models/<kind>/<Name>.glb` (+ `.blend`), `assets/models/renders/<Name>_*.png`, and your own manifest fragment `assets/models/manifest_<batchId>.json` (same row format as `assets/models/manifest.json`; the coordinator merges fragments).
Never edit the shared builder library, `PetVisualController`, `assets/models/manifest.json`, or another batch's files. Library bug? Work around it in your ext module and report it.

## Must read
`docs/agent_briefs/COMMON.md`, `docs/agent_briefs/S4_wave1.md` (all rules: style, orientation, pivots, tri budgets, grading, upload), the Wave 1 pipeline in `tools/art/` (its README/docstrings and one finished spec end to end), `assets/models/renders/*_sheet.png` of the Wave 1 models (the quality bar the coordinator accepted, and the notes in `docs/agent_briefs/S4_wave2_notes.md` if it exists), your models' rows in `docs/Constellation_215_Reference_Checklist.md` and their reference images (Read tool), `src/shared/Config/{PetsConfig,WingsConfig,ZonesConfig}.luau` for names/colours/rarity, vault `Research/3D and Art/3D Model Grading.md` (Constellation reading: the "material" criterion means clean saturated SmoothPlastic cartoon colour blocking with crisp shape, not PBR depth).

## Per model
Build -> export -> `tools/art/audit_models.py` budget check -> 6-view + 160x160 silhouette sheet -> harsh self-grade against the rubric and the REF images (say it is a self-grade) -> fix until >= 8/10 or 3 attempts (else keep the best and mark `NEEDS_MESH_POLISH` with the reason) -> `python tools/oc_upload.py <glb> --name "Constellation_<Name>" --type Model` -> manifest row. Rarity must read in the mesh: Legendary/Mythic/Secret pets get visibly more craft (extra layered parts, crests, halos, flowing tails) than Commons. Every pet in a section shares that section's palette family (ZonesConfig colours) while keeping its own silhouette.

Success = every model in your batch exported, graded, uploaded and listed in your manifest fragment, with the sheets on disk for the coordinator's review.
