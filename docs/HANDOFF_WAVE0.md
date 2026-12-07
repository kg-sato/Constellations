# Wave 0 hand-off (from worktree session charming-payne-21237a, 2026-12-06)

Move these files into `C:\Users\kgsat\Documents\Roblox\Games\Constellation\` (same relative paths), then delete this worktree copy:
- `src/shared/Config/PetsConfig.luau`, `ZonesConfig.luau`, `WingsConfig.luau`, `EventsConfig.luau`, `ShopConfig.luau`
- `src/shared/CorridorMath.luau`, `src/shared/LuckMath.luau`
- `tools/studio.py` (coordinator Studio wrapper: `luau`, `eval`, `sync` src -> Studio Rojo-style, `call`)
Do NOT copy this folder's `.git` (empty init). The real repo is already initialised in the main `Games\Constellation` (remote `https://github.com/kg-sato/Constellations.git`, public, empty; `.gitignore` keeps `References/` out).

State left behind:
- Studio is open on `Games\Constellation\Constellation.rbxl` (new empty place, Edit mode, MCP connected; `STUDIO_PLACE=Constellation.rbxl`).
- PowerShell 5.1 mangles JSON args to `tools/studio_live.py`; use `tools/studio.py` or Git Bash.

Still to write for Wave 0: `Shared/SpawnPlan`, `Shared/Remotes` (manifest), `Shared/Signal`, `Shared/PerfStats` (client per-frame CPU for the 2 ms gate; `perf_probe.luau` only measures whole-frame dt), `Shared/AudioConfig` stub, `Shared/UI/UITheme` v0, `server/Core/ProfileTemplate`, `server/Core/AnalyticsManager` stub, `ServerBootstrap.server.luau`, `client/ClientBootstrap.client.luau` + `ClientState.luau`, `docs/CONTRACTS.md`; then Gate 0 (sync, counts 24/6/6/8, odds sum 1), `save_place`, commit, push.

Autonomous decisions already taken (log them in OVERNIGHT_BUILD_LOG.md):
1. MaxPedestals starts at 4 (GDD "Start 4 -> Max 10"), not 2 (master prompt 3.4).
2. 1 Active Equip Slot (GDD), pedestals carry the rest.
3. Zone pet pool = for each rarity, the pet of that rarity from the deepest section <= landing zone; odds = global base chances restricted to rarities in the pool, flattened by luck, renormalised (`LuckMath.GetZoneTable`).
4. Luck flattening: `w * (1 + (L-1) * (tier-1)/6)`, normalised; `EffectiveLuck = 1 + sum(parts)`, cap 10.
5. Wing tiers: Speed 60/100/140/180/220/250, StaminaSeconds 5/6.5/7.5/8.6/9.5/10, cost 0/250/3k/25k/150k/800k Stardust.
6. Wing Power = soft reach bonus up to +25% (`LuckMath.WingPowerReachMult`).
7. Added HubActions `BuyUpgrade` (bag 50->100, +1 pedestal) and `ClaimChest` (1h/6h/24h); `BuyEgg` = Stardust egg per reached zone (`ShopConfig.Eggs`).
8. Pass/product ids are 0 (not created yet): skipped server-side, button disabled; morning human check.
9. Ground slabs: centre Y = -40, 2 studs thick (top -39); `CorridorMath.landingPoint`.
10. UIValidate wants ScaledSize strokes with Thickness <= 1, so Section 4 "3-4 px" strokes become scaled fractions tuned by screenshot.
11. Mesh route: Blender .glb -> `tools/upload_asset.py --upload --user 872430111` (ROBLOX_API_KEY is set; uploads pre-approved) -> `insert_asset` by the coordinator.
