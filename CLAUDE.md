# Constellation (`Games\Constellation\`)

Diagonal floating sky-to-space wing flight + pet collection simulator in Roblox Studio. Loads alongside `..\..\CLAUDE.md`.

## 1. Authoritative Docs & References
- **Game Design Spec (Locked + Vault Rules):** `docs/Constellation_GDD.md`
- **Engineering & Studio Spec (Locked + Safety/UI/Perf Gates):** `docs/Constellation_V1_Tech_Spec.md`
- **Multi-Subagent Build Prompt:** `docs/Constellation_Claude_Master_Prompt.md`
- **Asset Reference Checklist (`215/215` LOCKED):** `docs/Constellation_215_Reference_Checklist.md`
- **Reference Images (`215/215` Ready):** `References/` (`A_Map_Studs`, `B_Hub_Wings_Props`, `C_Sections_1_6`, `D_V1_24_Pets`, `E_Cutscenes_VFX`, `F_UI_Icons_Thumbs`, `G_Future_7_12`)
- **Vault Hub:** `..\..\Roblox Dev\Projects\Constellation\Hub.md`

## 2. Locked Art & Layout Rules (For Claude + Blender MCP)
- **Visual Style Split (Strict):**
  - **Native Studio Classic Studs (`Plastic` + Stud Top Surface/Texture):** `220 x 4 x 220` Hub Floor at `(0, 0, 0)`, `8` edge `44 x 2 x 44` Base Plots (`X = ±85`, `Z = -55, -3, +49, +101`), and `6` flat `160`-stud-wide Ground Biome slabs (`Y = -40`, `Z = -90` to `-2,627`).
  - **Blender MCP Smooth Low-Poly Meshes (`SmoothPlastic`, zero realistic PBR normal/roughness maps):** All `24` V1 Pets (`< 1,500` tris), `6` Buyable Wing tiers (`< 2,000` tris), `6` Arch Gates & `FloatingDecor` clusters (`< 2,500` tris), Star Rings/Pickups/Storm Clouds (`< 500` tris), Launch Pad, Pedestal, Training Shrine, Wing Shop Arch.
- **Mesh Hygiene:** Face `-Z` forward. Grounded props use bottom-center pivot (`Y = 0`); mid-air props use geometric center. Decorative `FloatingDecor` parts set `CanCollide = false`, `CanTouch = false`, `CanQuery = false`, `CastShadow = false`, `RenderFidelity = Performance`, with `Workspace.StreamingEnabled = true`.

## 3. Core Gameplay & UI Guardrails
- **V1 Map Bounds:** `6` Sections (`Breeze Valley -> Rainbow Cloudlands -> Thunder Spire -> Starlight Orbit -> Lunar Crater -> Zodiac Nebula`), `0 – 2,700` studs along `20°` climb (`5–10s` flights, `250 studs/sec` cap). Sections `7–12` (including Mount Olympus `11–12`) are deferred to Updates 1–2.
- **UI Architecture:** Scale-only positioning/sizing validated with `src/shared/UI/UIValidate.luau` + `src/shared/UI/UIMotion.luau`. No hardcoded dark Gothic/Steampunk themes—match bright colorful Sky/Space simulator style in `References/F_UI_Icons_Thumbs/`. Keep bottom corners clear for mobile thumbstick/jump controls.
- **Server Authority & Economy:** Server owns `FlightServer` launch budgets, clock-checked `PickupClaim`, tightened Pet RNG drops (`Common 55%` .. `Secret 0.05%`), physical `ScaleTo()` size rolls (`1x / 1.75x / 2.5x`), `Overdrive` pause during cutscenes, `BadgeService` section breakthroughs, and Day-1 `AnalyticsService` funnel/economy logs.
