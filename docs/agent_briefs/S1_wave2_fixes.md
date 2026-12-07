# S1 Wave 2 fixes (from the M1 integration test and a static server review, 2026-12-07)

M1 Play test: every server module loads, the flight loop pays out (Perfect launch -> 8 pickups -> zone 2 landing -> 723 Stardust, 55 Wing Power, 1 pet), no console warnings. Studio has no API access for this place ("Roblox API services unavailable"), so ProfileStore runs on its mock store in Play.

Fix every item; keep the frozen APIs. Line numbers are from the Wave 1 files.

1. **Equip during flight (Medium)** `HubServer.luau` ~541-609: `EquipPet`, `UnequipPet`, `EquipBest` (and `EquipWing`) must refuse unless `ActiveState == "Hub"` (`fail("Land first")`). A run reads the pet speed bonus at launch but Wing Power/luck at landing, so swapping mid-flight stacks two pets.
2. **Pet record deletion on load (Medium)** `ProfileManager.luau` ~215-228: never delete pets whose species is unknown to `PetsConfig`, and never rewrite unknown `SizeTier`/`MutMod` strings. Keep the saved records untouched; skip/fallback only when reading (snapshot, income, equip, follower). A config rename must not wipe inventories.
3. **Migration/repair outside pcall (Low)** `ProfileManager.luau` ~360-363, 411-421: run migration + reconcile + repair in `pcall` on a `deepCopy` of the data; assign only on success; on failure `EndSession()` and kick with the load-failed message, so a throwing step never leaves an open session with `DataLoaded=false`.
4. **Equip spam (Low)** `HubServer.luau` ~529-564: return early when the requested wing tier / pet is already equipped; add a ~0.5 s per-player cooldown on equip actions (wing rebuilds replicate to every client).
5. **Station distance (Low)** `HubServer.luau` ~508-527 and ~821-840: `BuyWing` and `ClaimChest` must use the same `xzDist(...) <= WorldConfig.StationRadius` check as `Train`/`BuyEgg` (stations are at `WorldConfig.Hub.*`; S3 builds them there).
6. **1 Hz loops (Low)** `ProfileManager.luau` ~587-589, 651-664 and `HubServer.luau` ~1135-1185: iterate over `table.clone(...)` of per-player tables, and keep every `HasPass`/`PassPerk`/`LuckFor` call non-yielding (your MonetizationServer answers from the join cache; EventServer.LuckFor is a table read).
7. **Leaked connections (Low)** `HubServer.luau` ~1029-1035: store each player's `CharacterAdded`/`CharacterAppearanceLoaded` connections in that player's state and disconnect them on `PlayerRemoving`.
8. Remove the "Launching" assumption anywhere in your files: server `ActiveState` is Hub -> Flying -> Landing -> Hub (CONTRACTS 5/7 amended).

Coordinator already fixed in your files (keep these): `HubServer` `onCharacter` now waits for the character to be parented before `AttachWing` (CharacterAdded fires before parenting, so wings never attached on join). Also fixed: `ServerBootstrap` now waits with timeouts and skips `Start` for a module whose `Init` failed (do not edit it). FlightServer items (landing farm, position checks, Perfect-rate shadow score) went to S2.
