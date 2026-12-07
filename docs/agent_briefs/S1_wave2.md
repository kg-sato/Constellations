# S1 — Monetization, sky events, salute co-op (Wave 2)

Role: Subagent 1 "Server & Math", Wave 2. You now own every S1 file (CONTRACTS section 2), including the Wave 1 ones (`ProfileManager`, `RemoteValidator`, `HubServer`, `PetGachaServer`, `LuckChiSquareTest`): fix and extend them as needed, keeping the frozen APIs.

## Create
- `src/server/Systems/MonetizationServer.luau`
- `src/server/Systems/EventServer.luau`
- `src/server/Systems/SaluteServer.luau`

## Must read
`docs/CONTRACTS.md` (all; section 7 EventServer/MonetizationServer/SaluteServer signatures are frozen), `src/shared/Config/{ShopConfig,EventsConfig,ZonesConfig,PetsConfig}.luau`, `src/shared/LuckMath.luau`, your Wave 1 files, `docs/agent_briefs/S1_wave2_fixes.md` if it exists (integration bugs found in Studio Play: fix every item first); vault `Roblox Dev/Library/LihFolk/Skill - Roblox Monetization Compliance.md`, `Skill - Roblox Secure Remotes.md`, `Skill - Roblox DataStore Safety.md`; skills `roblox-monetization`, `roblox-player-psychology` (no dark patterns), `roblox-analytics`; GDD sections 3 (monetization), 5 (events/retention), Tech Spec monetization + events sections.

## MonetizationServer (CONTRACTS 7)
- `HasPass(player, key)`: entries with `Id ~= 0` checked once on join with `MarketplaceService:UserOwnsGamePassAsync` (pcall, 3 tries with backoff, cache per session; refresh on `PromptGamePassPurchaseFinished` when purchased). `Id == 0` = not owned. Studio test hook: when `RunService:IsStudio()` and `ServerStorage:GetAttribute("TestGrantAllPasses") == true`, every pass counts as owned (never in live servers). Set the `VIP` attribute.
- `PassPerk(player, key, field)`: `ShopConfig.PassPerks[key][field]` when owned, else nil. VIP's +1 pedestal: keep `MaxPedestals` attribute = saved MaxPedestals + 1 while VIP (cap 10) without saving the bonus.
- `PromptPurchase` HubAction (register with HubServer): `{Kind = "Pass"|"Product", Key}` -> whitelist the key, refuse `Id == 0` (`info.reason = "Coming soon"`), refuse `RandomLuck` items while `RandomItemsRestricted` is true (`"Not available in your region"`), else `PromptGamePassPurchase` / `PromptProductPurchase` from the server.
- `ProcessReceipt` (set once): idempotent and save-confirmed, per the Monetization Compliance note: unknown product -> NotProcessedYet; player not in server or data not loaded -> NotProcessedYet; `Receipts[PurchaseId]` already present -> PurchaseGranted; else grant (InstantOverdrive: charge 100; LuckPotion15: `PotionLuckExpiresUnix = max(now, current) + ShopConfig.LuckPotion.Seconds`; StarterBundle: WingTier/EquippedWingTier max 2 + `PetGachaServer.GrantPet(player, "CloudPuppy")` + potion; ServerSkyEvent: `EventServer.StartMajor(nil, 900)`), record `Receipts[id] = { ProductId, Unix }`, push `ReceiptOrder` and trim to `EventsConfig.ReceiptOrderCap` (drop the oldest receipts too), then `ProfileManager.SaveNow(player)` must return true before `PurchaseGranted` (false -> NotProcessedYet; the in-memory record makes the retry idempotent). Wrap everything in pcall; never error out of the callback. `RecomputeLuck` + `PushSnapshot` after grants; `AnalyticsManager.LogCustom(player, "Purchase_<Key>")`.

## EventServer (CONTRACTS 7, exact LuckFor semantics there)
- Reachable Surge (`EventsConfig.Surge`): every `CycleSeconds` pick a zone in `1 .. min(6, max(1, lowest BestZone among players) + 1)` and boost it for `ActiveSeconds`.
- Major Sky Events (`EventsConfig.Major` list, `MajorIntervalMin/Max`, `MajorDurationSeconds`, weighted pick by `Weight`): `ActiveMajor()`, `StartMajor(id?, seconds?)` (product/admin). During a Major every player's `RecomputeLuck` includes its `LuckAdd` (via `LuckFor(player, 0)`), and `LuckMath.RollMutation(rng, ActiveMajor())` applies the mutation chance (PetGachaServer already calls it).
- Creator Rewards engagement (`EventsConfig.PersonalBoosts` at 480 s and 660 s of session time): set `Runtime.PersonalBoostLuck/Until`, `RecomputeLuck`, `Notify(player, "Reward", {...})`, `AnalyticsManager.LogCustom(player, "EngagementBoost_480")` / `_660`.
- Broadcast `WorldEventUpdate` (CONTRACTS 4 shape) on every change and to each joining player; `GetState()`.
- One `task.spawn` loop at 1 Hz; no per-frame work.

## SaluteServer (CONTRACTS 7)
- HubAction `TriggerSalute {Target?}` (register with HubServer): per-player `EventsConfig.Salute.CooldownSeconds`; target = UserId in the same server within 25 studs, or the nearest player within 25 studs; fire `PlayerSaluted(source, false)` to the target. If the target salutes the source back within `WindowSeconds`, both get `Runtime.SaluteBuffUntil = now + BuffSeconds` (+ `SaluteBuffEndsUnix` attribute), `RecomputeLuck`, and `PlayerSaluted(other, true)` to both; `LogCustom(player, "SaluteBuff")`. `IsBuffed(player)`.

## Also
- `HasPass` must never yield (HubServer's 1 Hz tick calls it): answer from the join-time cache. MonetizationServer owns the VIP +1 pedestal (HubServer reads `MaxPedestals` from the attribute/data you maintain).
- Every remaining gap your Wave 1 reports listed, and anything in `S1_wave2_fixes.md`.
- `LuckChiSquareTest.Run` must finish in under ~60 s per call when called with `{ Zones = {z}, Lucks = {l} }` subsets (the coordinator runs it in slices).

Success = the three systems complete and wired, purchases idempotent and policy-safe, events visible through `WorldEventUpdate`, every fix item closed.
