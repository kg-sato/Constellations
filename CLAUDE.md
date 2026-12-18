# Constellation (`Games\Constellation\`)

Diagonal floating sky-to-space wing flight + pet collection simulator in Roblox Studio. Loads alongside `..\..\CLAUDE.md`.

## 1. Current Truth & Pending Handoffs
- **Active Art Direction (supersedes Day 1–3 baseline docs):**
  - **Map & Flight:** `4,050`-stud 6-section diagonal sky corridor (`Breeze Valley -> Rainbow Cloudlands -> Thunder Spire -> Starlight Orbit -> Lunar Crater -> Zodiac Nebula`), `6` Ground Biomes removed, cloud sea + floating landmarks/props below/along the route, automatic Launchpad camera scene, and Icarus freefall mid-air rescue cutscenes.
  - **Hub (Day 19):** Native Studio Classic Studs: `200 x 4 x 200` toned stud-grass floor at `(0, 0, -10)`, marble paths, `8` edge `44 x 2 x 44` Base Plots in two columns. Wing Shop `(22.5, -50)` and Daily Gift `(-22.5, -50)` are open striped-awning pavilions beside the runway (1.1 s from Spawn), each under a two-sided sign board; the temple is the back landmark only.
  - **Wings:** `6` stepped-voxel wing tiers (`Inner` + `Outer` segments hinged at shoulder and wrist with spring physics, glide/flare/tuck/ride/hover/hop poses, tier sparkles; Cycles feather cards dropped on Day 3).
  - **Pets:** All `24` V1 pets sculpted in Blender via `tools/art/sculpt.py` (`tools/art/pets5/`) as realistic small-cube animals with true anatomy, jointed limbs, and small eyes (`6,000`–`12,000` tri caps, `tools/art/pet_seats.py` `SeatY` rider mounts, `MOUNT_MIN_SEAT` rarity scaling in reveals, and Day 8 `PetStyles` species idles/tricks/auras). **No Studio AI meshes (`generate_mesh`) for pets.**
  - **UI & VFX:** **Hybrid UI Lock (`References/H_Lobby_UI_Lock/LOCK_GUIDE.md`):** Pets & Shop **layout/structure** follows **Tap Simulator REBORN** (`TSR-02`, `TSR-03`, `TSR-05`: left `~68%` pet grid + full-height right `~30%` Selected Pet Stat Card; inline horizontal Shop category tabs + 2/3 left Featured Hero Deal / 1/3 right promo stack + multi-column pass rows — never float detached right-edge tabs), while the **fundamental visual look/skin/materials** follow **Throw Food For Animals** (`TFA-01..TFA-25`: straight dark-charcoal panels with `1px` crisp inner bevel, colored diagonal-striped glossy headers with red `X`, crisp rarity/offer gradients, glossy lime/gold/red CTAs, translucent dark-glass HUD squares — zero dark purple polka dots, zero tilted frames, hide top tutorial pill while any modal is open). Lobby lock rules (`LOBBY-01..08`, `TFA-19..23`): halved LaunchPad cyan bloom, toned stud floor + symmetrical fenced plots, clear overhead 3D station signage. Scale-only layout validated with `src/shared/UI/UIValidate.luau`, `31` custom glossy icons, Day 7/8 `FXKit`, and Rare–Secret `RevealStage.luau`. Keep bottom corners clear for mobile thumbstick/jump controls.
- **Live Place vs. Stale Local File:**
  - **TeamCreate Cloud Place ID `85351115603442`** is the live Studio place.
  - Local `Constellation.rbxl` is stale (`2026-12-07`; MCP `save_place` updates the cloud place, not local `.rbxl`).
- **Days 7 and 8 are installed (2026-12-14):**
  - Both ran in Studio on the PC: `gate0` PASS, 83 scripts compile with 0 errors, reveal lengths match Day 6, 80 pets hold 60 fps.
  - For every later change, use `python tools/ship.py` (sync, `gate0`, compile, Play smoke test; flags for uploads, captures and `--save`). Extend it; do not write another per-day install script.

## 2. Launch Blockers & Guardrails
- **Review Artifact Guardrail:**
  - The original `"Constellation V1 Review"` artifact is **public** (frozen at Day 4), while the separate **private copy** (`read: owner`) holds Day 5+. See `..\..\Roblox Dev\Projects\Constellation\Hub.md` or Claude memory `reference-constellation-review-artifact.md` for artifact IDs/links.
  - Before any republish, call `get_artifact`, check `read`, and ask the user before updating the public artifact.
- **Creator Hub `0`-ID Checklist:** All GamePass, DevProduct, and Badge IDs remain `0` placeholders; live DataStore saves, real Robux purchases, and real-phone touch verification remain open.
- **Economy Pacing:** Day 1 flagged a 3–13 minute full wing-ladder clear; pay per run, wing costs, and pet odds (`gate0`) are **intentionally frozen** until Day 7/8 visuals are installed and verified, followed by a pre-launch balance pass.

## 3. Authoritative Docs & Active Tools
- **Recent Build Logs & Spatial Spec (Ground Truth):** `docs/HUB_SPATIAL_BLUEPRINT.md` (mandatory hub zoning, clearances & sightline rules), `docs/DAY4_BUILD_LOG.md` through `docs/DAY8_BUILD_LOG.md` (plus `DAY2_BUILD_LOG.md`, `DAY3_BUILD_LOG.md`, `CONTRACTS.md`).
- **Original Baseline Specs:** `docs/Constellation_GDD.md`, `docs/Constellation_V1_Tech_Spec.md`, `docs/Constellation_215_Reference_Checklist.md`, `docs/Constellation_Claude_Master_Prompt.md` (superseded where noted in Section 1).
- **Reference Images (`References/`):** `A_Map_Studs`, `B_Hub_Wings_Props`, `C_Sections_1_6`, `D_V1_24_Pets`, `E_Cutscenes_VFX`, `F_UI_Icons_Thumbs`, `G_Future_7_12`, `H_Lobby_UI_Lock` (`47` locked UI/Lobby PNGs + `LOCK_GUIDE.md`).
- **Vault Hub:** `..\..\Roblox Dev\Projects\Constellation\Hub.md`.
- **Active Tools (`tools/`):** `luau_blocks.py` (Luau block checker), `hub_layout_check.py` (top-down hub spatial validator + `qa/hub_blueprint.png`), `hub_shots.py` (Edit-mode hub captures), `hub_topdown.py` (top-down picture of the hub drawn from the built parts), `canvas_board.py` (puts the review cards in `qa/<folder>` on the Canvas Studio board at `127.0.0.1:4177`, in rows, without the studio's demo cards; refresh an open canvas page after it runs), `studio.py` (sync & checks), `studio_win.py wake|show|big|rest` (background wake/restore without stealing focus), `oc_upload.py` (Open Cloud uploads), `soak_catch.py` (multi-client soak test), `ship.py` (one run for sync, checks, captures and place save).

## 4. Durable Constellation Rules
- **No Git Worktrees:** Always work directly in `Games\Constellation` (`main`). Never call `git worktree add` or `isolation: "worktree"`.
- **Never Steal Studio Focus:** Never call `tools/studio_window.py 3|9` or `SetForegroundWindow`. Use `python tools/studio_win.py wake` (`WM_ACTIVATE`, 60 fps in background) and `studio_win.py show` (`SW_SHOWNOACTIVATE`).
- **No Numerical Self-Grades:** Never assign numerical scores (e.g. X/10) or run blind-grader score loops. Compare captures directly against target references and report concrete visual/UX defects plus factual gate outputs (`PASS`/`FAIL`/`UNVERIFIED`).
- **Git Identity & Push Policy:** Auto-commit finished work locally as `kg-sato` using explicit `git add <paths>` (never `git add -A`), max 2 plain sentences per commit message, and **NO** Claude/AI co-author trailers. Always ask the user before `git push` or public publish.
- **Hub Spatial Placement Gate:** Before and after any hub/plot/station edit (`WorldConfig.luau`, `Hub.luau`, `Plots.luau`), follow `docs/HUB_SPATIAL_BLUEPRINT.md` (zero obstacles in Spawn-to-Launch corridor, no `0.5–10` stud pinch gaps, no solid back walls blocking Plot-to-Spine paths, perimeter-backed or open-flank stations) and run `python tools/hub_layout_check.py` + visually inspect `qa/hub_blueprint.png`.
- **Server Authority & UI Validation:** Server owns `FlightServer` launch budgets, clock-checked `PickupClaim`, pet RNG drops + `ScaleTo()`, `Overdrive` cutscene pause, `ProfileStore.luau`, `BadgeService`, and `AnalyticsService`. Keep Scale-only UI validated with `UIValidate.luau` and `0` script errors in Studio console.
