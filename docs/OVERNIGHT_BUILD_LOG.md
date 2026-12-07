# Constellation V1 — Overnight Build Log

Run: unattended overnight build, Wave 0 -> M1 -> M2 -> M3 -> M4 (coordinator session started 2026-12-06 22:50 America/Toronto). Studio place: `Games/Constellation/Constellation.rbxl` (Edit, official Studio MCP). Grades of visual work are Claude self-grades against `References/` with a harsh written rubric (Gemini/Codex expired 2026-12-01), not external graders.

## Milestone status

| Milestone | Status | Key metrics |
|---|---|---|
| Wave 0 contracts | PASS 2026-12-06 23:2x | Gate 0: 0 fails (24 pets, 4/section, REF-104..151, 6 wings, 6 sections contiguous 0..2700, ground Z within 1 stud of the formula, 8 plots at spec coords, rarity/size chances sum 1, zone odds sum 1 at luck 1 and 10, SpawnPlan deterministic, 38 static storm clouds, 15 remotes, T1 full power = 300 studs, T6 Perfect reaches 2700); compile check 22 scripts 0 errors |
| M1 greybox flight + server spine | PASS 2026-12-07 01:10 (resumed after the usage-limit stop) | WorldBuilder 959 parts / 2500 budget, 39 MeshParts, stud textures uploaded; AutoTest "1:Perfect" on the real pad: AutoTestState=Done, 8 pickups, zone 2 (FinalS 465.8), 698 Stardust + 55 WP + 1 pet, 0 console errors/warnings; PerfClient avg 0.051 ms / p95 0.16 ms in flight, PerfServer max 0.059 ms; compile 55 scripts 0 errors; UIValidate 0 on our GUIs (pc 16:9, iPad 4:3, phone 16:9); 19 UI images uploaded; z-fight scan 24 tiny slab/trim end overlaps (to S3); wings attach on join (fixed); place saved. Open for Wave 2: touch sidebar off the top edge + 7-8 small touch targets on phones (S5), persistence only on the ProfileStore mock (no Studio API access) |
| M2 progression, pets, wings, UI | in progress | Chi-square gate PASS 01:13 on the Wave 1 LuckMath (19/19 cases, 1,000,000 seeded rolls each, chi/dof <= 2.0; 3 cases needed a second/third seed as designed: Zone1 L2.5, Zone6 L2.5, Size first seed 4.02); sums, clamp and luck monotonicity PASS. Wave 2 integrated 01:45-02:15: all 24 pets, 6 wings, 6 arch gates, 6 eggs, Shrine, WingShopArch, DailyChest, LaunchPad, Pedestal, rings/pickups/clouds inserted (`assets/models/inserted.json`); S4 self-grades 8.0 PASS except StarHamster 7.5 NEEDS_MESH_POLISH (self-graded, no outside grader); world rebuilt 1,870 parts / 2,500, 133 MeshParts, 0 warnings, z-fight scan 0 (3,960 faces); all 16 world shots in `qa/shots/`; pet lineups `qa/shots/lineup_P2_front.png`, `lineup_P3_front.png` face front with true colours; all 6 wing tiers sit on the back and grow per tier (`qa/shots/wing_tiers_sheet.png`); compile 69 scripts 0 errors; Play console 0 errors; UIValidate 0, offscreen 0, overlaps 0, small targets 0 on all 7 aspects; all 7 S5 screens open from the sidebar and close (`qa/screens/sheet.png`). Open: Shop/Index/Wing-card layout vs REF-182/184/185 (S5 fix round running) |
| M3 FTUE, retention, audio, soak | in progress | `check_sound_lengths.py` 38/38 OK after two caps were raised to the measured length (decision 42); `AcousticSimulationEnabled=false`; 2-player soak (`ExecuteMultiplayerTestAsync(2,"Soak")`) PASS 02:12: 72.9 s, 8 flights (zone 2, 8-10 pickups each), 12 hub actions incl. daily, egg, EquipBest, pedestals, collect, salute both ways; 0 errors, 0 warnings, ShadowScore 0/0, server avg 0.002 ms, max 0.176 ms; analytics 10 funnel / 10 custom / 11 economy, 0 failed. Perf 02:58 (3 AutoTest flights, a pet equipped on the third): client script time avg 0.18 ms, p95 0.31 ms, max 1.14 ms (gate <= 2.0 ms PASS); server avg 0.001 ms, max 0.084 ms (gate < 5 ms PASS); 0 console errors/warnings. Analytics trace ~03:00 (`ServerStorage.AnalyticsTrace`, TestSessionSeconds 660): F1 SpawnJoined, C EngagementBoost_480, C EngagementBoost_660, F2 FirstTimingLaunch, F8 Zone2Reached, F3 FirstLandingPetDrop, C FlightDistance. Screens 03:00: all 7 screens open on pc 16:9, iPad 4:3, phone 16:9 and 20:9 with UIValidate 0, offscreen 0, small targets 0 (`tools/screens_sweep.py`, `qa/screens/<device>/sheet.png`). Open: S5 tutorial / salute UI / rested welcome, S2 flight polish |
| M4 security, compliance, sign-off | in progress | Remote fuzz ~03:03 (`tools/gates/fuzz_remotes.luau`, Client DM after one AutoTest flight): 1,834 hostile calls (NaN, +-inf, +-1e18, 200k-char string, 60-deep table, Instances, NaN Vector3, wrong-typed payloads, every HubAction x 26 bad payloads, 300-call spam); 0 currency / WP / pet / tier / pity / run / zone gains, player still in game, ShadowScore 1,832 (rejects counted as designed), 0 server script errors in the console. Receipts ~03:09 (Studio `TestReceipt` seam on the real `handleReceipt` path): StarterBundle `qa1` -> PurchaseGranted, pets 0 -> 1, wing tier 1 -> 2, luck x2; the same `qa1` again -> PurchaseGranted with no second grant; `qa2` -> second grant; unknown product -> left unprocessed. RollHistory cap 50 and ReceiptOrder cap 100 trimmed on grant and on load (`PetGachaServer.luau:178`, `MonetizationServer.luau:250`, `ProfileManager.luau:305,316`), code-read only. PolicyService fail-closed ~03:10: with `workspace.DebugPolicyFail` the player stays `RandomItemsRestricted=true` at 5 s and 17 s; paid-random products (VIP, Luck Potion, Starter Bundle, Sky Event) are refused server-side while it is not false (`MonetizationServer.luau:311`); attribute removed again after the test. Flight after S2 Wave 3: 2 AutoTest flights zone 2, 8 pickups each, 0 console errors, client max 0.30 ms (`qa/flight/wave3_sheet.png`). |

## Autonomous decisions (owner asleep; overturn any in the morning)

From the Wave 0 worktree session (charming-payne-21237a):
1. MaxPedestals starts at 4 (GDD "Start 4 -> Max 10"), not 2 (master prompt 3.4).
2. 1 Active Equip Slot (GDD); pedestals carry the rest.
3. Zone pet pool = for each rarity, the pet of that rarity from the deepest section <= landing zone; odds = global base chances restricted to rarities in the pool, flattened by luck, renormalised (`LuckMath.GetZoneTable`).
4. Luck flattening `w * (1 + (L-1) * (tier-1)/6)`, normalised; `EffectiveLuck = 1 + sum(parts)`, cap 10.
5. Wing tiers: Speed 60/100/140/180/220/250, StaminaSeconds 5/6.5/7.5/8.6/9.5/10, cost 0/250/3k/25k/150k/800k Stardust.
6. Wing Power = soft reach bonus up to +25% (`LuckMath.WingPowerReachMult`).
7. Added HubActions `BuyUpgrade` (bag 50->100, +1 pedestal) and `ClaimChest` (1h/6h/24h); `BuyEgg` = Stardust egg per reached zone (`ShopConfig.Eggs`).
8. Pass/product ids are 0 (not created yet): skipped server-side, button disabled; morning human check.
9. Ground slabs: centre Y = -40, 2 studs thick (top -39); `CorridorMath.landingPoint`.
10. UIValidate wants ScaledSize strokes with Thickness <= 1, so Section 4 "3-4 px" strokes become scaled fractions tuned by screenshot.
11. Mesh route: Blender .glb -> `tools/upload_asset.py --upload --user 872430111` (uploads pre-approved) -> `insert_asset` by the coordinator.

This session:
12. Save key `WingTier` (tech spec spelling, same as the attribute) instead of the master prompt's `WingsTier`; added `EquippedWingTier` so EquipWing can fly a lower owned tier.
13. Fixed `tools/studio.py sync`: it emitted JSON arrays (`["Shared"]`) inside Luau, so every sync failed to parse.
14. Subagent 4 (Blender pets/wings) and Subagent 5 (UI kit + launch UI) start in Wave 1 next to S1-S3: both are long independent art tracks with no file overlap, so starting them early buys overnight hours. The wave gates are unchanged.
15. Button press feedback tweens Size to 0.92 (UIMotion), not UIScale: UIScale mis-scales ScaledSize strokes (vault UI Kit finding). Same 0.92 squash as Section 4.
16. Timing bar = 1.0 s ping-pong (0.5 s up, 0.5 s down). Green = Perfect (x1.15), Lime/Yellow = Good (x1.0), Orange/Red = Miss (x0.8); rising = TOO EARLY, falling = TOO LATE.
17. Extra HubActions: DeletePet, LockPet, EquipBest, Train, SetFtueStep, ReturnToHub, PromptPurchase, RequestSnapshot, SetSettings. Extra server -> client remotes: LaunchRejected, PickupResult, Notify, HubActionResult (feedback the master manifest left implicit).
18. World state for other players (plot owners, pedestal pets, equipped pet, wing) replicates through attributes and is rendered client-side (simulator norm, cheap server).
19. WorldBuilder modules run once in Edit (baked into the saved place), never at runtime.
20. Commits are made as kg-sato with plain two-sentence messages and no Claude trailer (the owner's standing rule overrides the attribution reminder); staged by explicit path only.
21. Stop-hook gate armed until 10:00 as a safety net against stopping early; disarmed when M4 is signed off.
22. `requests` is not installed in any Python on this PC, so `tools/upload_asset.py` cannot run; wrote `tools/oc_upload.py` (same Open Cloud calls, standard library only, key from `ROBLOX_API_KEY`, never printed). Replaces decision 11's uploader.
23. Wave 1 runs six subagents: S1 split into S1a (ProfileManager, RemoteValidator, PetGachaServer, LuckChiSquareTest) and S1b (HubServer) for throughput, plus S2, S3, S4, S5. Briefs in `docs/agent_briefs/`.
24. Frozen Wave 1 contract additions (`CONTRACTS.md` 11b): flight reward formula (landing-zone Stardust/Wing Power per stud x multipliers, pickup Stardust paid at once), `LastRun*` attributes, a client AutoTest hook for unattended flight gates, the RevealUI API, `UIAssetIds.luau` (coordinator-owned upload ids with procedural fallbacks), ProximityPrompt `Station` attributes and `Sign` billboards, and PetVisualController ViewportFrame preview functions for the UI.
25. Plot bases are raised slabs whose top is not coplanar with the hub floor (plots overlap the floor edge at X = +-85); `tools/gates/zfight_scan.luau` checks the whole place after every world build (self-test found the 4 planted overlaps).
26. Controls: WASD/arrows or left stick steer, Space/ButtonA launch and tap, Shift/ButtonB dives early (lets a strong wing still farm a near section's pets).
27. `Constellation.rbxl` is listed in `.gitignore` (binary; the world is rebuilt by `WorldBuilder` and assets by `tools/insert_assets.py`).
28. Early M1 smoke test (before the world existed, temp pad + floor in Play only): all 6 server and 6 client modules load, 0 console warnings, AutoTest "1:Perfect" flew 8 pickups to zone 2 (FinalS 465.8) and paid 723 Stardust + 55 Wing Power + 1 pet. Studio Play has no API access for this unpublished place, so ProfileStore runs on its mock (no real saves in Play; morning check on a published test server).
29. A read-only reviewer audited the Wave 1 server code (12 findings, 2 High: landing-farm loop and pickup claims not tied to the character's position). FlightServer items went back to S2 at once; HubServer/ProfileManager items are `docs/agent_briefs/S1_wave2_fixes.md`; the coordinator fixed ServerBootstrap (WaitForChild timeouts, no Start after a failed Init).
30. CONTRACTS amended: the server `ActiveState` goes Hub -> Flying -> Landing -> Hub; "Launching" exists only client-side (the launch check is synchronous).
31. Wave 2 pipelined early for independent tracks: S1 Wave 2 (Monetization/Event/Salute) started while S3/S5 Wave 1 still ran (server-only files), and S4 Wave 2 runs as 4 parallel mesh batches (P1 pets S2-S3 + seam fix, P2 pets S4-S5, P3 pets S6 + 6 wings, W gates/eggs/hub props). The M1 and M2 gates are unchanged.
32. Made the art pipeline parallel-safe: `tools/art/jsonlock.py` (lock + atomic replace, self-check 2 x 40 increments = 80) now guards build_info/audit/grades/uploaded/manifest JSON; batches keep specs in `tools/art/batch_<id>.py`.
34. Resumed after the usage reset (01:00): stop gate re-armed to 10:00; the stopped Wave 2 agents are relaunched fresh from their briefs (none had finished files).
35. `ui_probe` skips Roblox-owned ScreenGuis (legacy `Chat`, `TouchGui`, `Freecam`, `BubbleChat`): their 100+ offset/anchor findings are engine UI, not ours.
36. Coordinator fixed `HubServer` wing attach: `CharacterAdded` fires before the character is parented, so the old guard skipped `AttachWing` on every join; it now waits up to 5 s for parent + torso.
37. S2 fix round verified in Play (01:40): AutoTest Done, 9 pickups, zone 2, ShadowScore 0, 0 console errors with the new server position checks, so the client-driven flight does replicate and the strict path stays on.
38. S1 Wave 2 verified in Play (01:55) with `ServerStorage.TestGrantAllPasses`: VIP true, MaxPedestals 5, Pedestal_5 unlocked, luck 1.25; `TestReceipt` LuckPotion15 (luck +1), repeat (granted, no double effect), InstantOverdrive (charge 100), StarterBundle (WingTier 2 + CloudPuppy), ServerSkyEvent; `TestSessionSeconds=480` boost applied. The hook attribute is cleared from the saved place.
39. S6 (audio, analytics, soak) started during Wave 2 instead of Wave 3: its files overlap no running agent.
40. Gate_1 (the hub launch gate) keeps S3's primitive torii: the ~190-stud `ArchGate_1` mesh stood upright on the hub, hung its floating rock feet over the launch pad and filled the hub view. Gates 2-6 use the meshes. `ArchGate_1` stays uploaded and inserted for later use.
41. Added `HubServer.RunAction(player, action, payload)` (server-only, no remote) as S6 asked, so the soak drives real hub actions.
42. Sound caps: `EventStart` 2.5 -> 2.7 s (measured 2.64) and `RevealLegendary` 4.5 -> 5.0 s (measured 4.94). Both are stingers where the full tail is wanted; the gate exists to catch wrong ids, and both ids are right.
43. HUD touch VIEW ODDS height 0.07 -> 0.076 so it is 44 px on a 20:9 phone (was 43).
44. Zone 2 (Rainbow Cloudlands) ground 215,240,255 -> 242,172,220 cotton-candy pink (REF-012/064): the near-white slab blew out under bloom and hid the reveal pets in the flight video.
45. `build_world.luau` swaps in fresh clones of ReplicatedStorage.Config/Shared before building: Edit-mode `require` caches by instance, so a synced ZonesConfig was ignored.
46. Studio-only QA seams: LocalPlayer attribute `QAOpenScreen` (HUDController opens/closes a screen; mouse clicks miss under device emulation) and ServerStorage attribute `AnalyticsTrace` (last 40 funnel/custom names). Both are guarded by `RunService:IsStudio()`.
47. `ui_probe.luau` no longer counts content inside a ScrollingFrame as off-screen (scrolled shop cards were false positives).
48. Perf gate read from our PerfStats script-time attributes (`PerfClient*`, `PerfServer*`), as in M1; Studio frame time includes the editor and isn't comparable to a published client.
33. Mesh insert step now sets `MeshPart.Color` white (S4 meshes carry vertex colours that multiply with Color); facing -Z verified in a Studio screenshot (`qa/shots/pets_front_m1.png`).

## Morning follow-ups (NEEDS_POLISH, pending moderation, deferred)

**Run stopped at ~00:50 by the account usage limit.** All agents were stopped cleanly; the until-gate was disarmed; place saved. To resume, in a fresh session:
1. Run S3's WorldBuilder: `python tools/studio.py sync server` then `python tools/studio.py luau tools/gates/build_world.luau`, then `tools/gates/zfight_scan.luau`, `python tools/shots.py`.
2. Upload the UI pack: `python tools/ui_upload.py`, then `python tools/studio.py sync shared`.
3. Re-run the M1 flight test on the real pad (`tools/gates/m1_start.luau` Server, poll `m1_poll.luau` Client) and expect `AutoTestState=Done`.
4. Relaunch the stopped Wave 2 work from its briefs (none of it finished): S2 fix round (FlightServer landing farm + position checks, see decision 29), S1 Wave 2 (`S1_wave2.md` + `S1_wave2_fixes.md`), S4 batches P1/P2/P3/W (`S4_wave2_notes.md`; partial `tools/art/batch_*.py` files may exist), S3 Wave 2 (`S3_wave2.md`), S5 Wave 2 (`S5_wave2.md`, plus S5's contract requests: BandAt return order, `UIModalOpen`/`HudFlightAreaPct` attributes, ScreenManager/HUDController APIs), then Wave 3 (`S6_wave3.md`) and M4.
- Resume steps 1-4 above were all done on 2026-12-07 after the reset (see M1/M2 rows).
- NEEDS_MESH_POLISH: `StarHamster` 7.5 (open-front glass helmet). Fixed since: `Pickup_SparkOrb` (rebuilt by batch W), `FeatherStarter` (rebuilt by P3), the belly "seam" (Studio weld markers, welds now only on wings).
- Legendary/Mythic/Secret pets are at self-grade 8.0, below the vault's 8.5 target for those rarities.
- Glass bubbles (StarHamster, AstroCat) would need a second transparent part; the single-mesh contract doesn't allow it.
- Windmills are static (no spin).

## Morning human checklist

- Verify live Cloud DataStore rejoin and a real Robux test purchase on a published test server.
- Create the Game Passes / Developer Products / Badges in Creator Hub and paste their ids into `ShopConfig.luau` and `ZonesConfig.luau` (all 0 now, buttons disabled).
- Real-phone touch ergonomics check (launch slider, timing tap, steering, sidebar).
- Ear-check the SFX and the -6 dB music ducking mix.
