# S1a — Server data, security and pet RNG (Wave 1)

Role: Subagent 1 "Server & Math" (first of two S1 instances; S1b writes HubServer in parallel against the same contracts).

## You own (create)
- `src/server/Core/ProfileManager.luau`
- `src/server/Core/RemoteValidator.luau`
- `src/server/Systems/PetGachaServer.luau`
- `src/server/Tests/LuckChiSquareTest.luau`

## Must read
`src/server/ProfileStore.luau` (the real API: session start, Reconcile, AddUserId, OnSessionEnd, saving, mock/Studio behaviour), `src/server/Core/ProfileTemplate.luau`, `docs/CONTRACTS.md` sections 3-7, vault `Roblox Dev/Library/LihFolk/`: `Skill - Roblox DataStore Safety.md`, `Skill - Roblox Secure Remotes.md`, `Skill - Roblox Anti-Exploit Review.md`, `Skill - Roblox Monetization Compliance.md`, `Skill - Roblox System Builder.md`; skills `roblox-data`, `roblox-server-data`, `roblox-networking`, `roblox-luau-core`, `roblox-luau-patterns`, `roblox-luau-types`. GDD sections 2 and 6C/6D, Tech Spec sections 4, 5, 8, 9.

## ProfileManager (API exactly as CONTRACTS section 7)
- ProfileStore store `Constellation_Profiles_v1`; in Studio (`RunService:IsStudio()`) use `Constellation_Profiles_Studio` (isolated test store); keep ProfileStore's own mock fallback when API access is off. Key `Player_<UserId>`.
- Three distinct load outcomes: Ready (session started, Reconcile with ProfileTemplate, run migrations by `Schema`), Locked/Failed (no session): kick with a friendly message and NEVER write defaults over saved data. `AddUserId` (GDPR), end session on leave, kick on `OnSessionEnd` while in game.
- Sanitise on load: clamp numbers (finite, >= 0), drop OwnedPets whose species is unknown, cap RollHistory 50 / ReceiptOrder 100, string map keys.
- PlayerAdded: set EVERY attribute in CONTRACTS section 5 with safe defaults first (`DataLoaded=false`, `RandomItemsRestricted=true`, `PaidTradingAllowed=false`, `ActiveState="Hub"`), then after load `SyncAttributes`. PolicyService `GetPolicyInfoForPlayerAsync` with 3 retries (backoff), fail-closed; set `RandomItemsRestricted = true` if every attempt failed, else `policy.ArePaidRandomItemsRestricted == true` (true unless the policy confirms allowed) and `PaidTradingAllowed` from `IsPaidItemTradingAllowed`.
- Rested Bonus banking on load: `RestedSeconds = min(RestedSeconds + max(0, now - LastLogoutUnix), EventsConfig.Rested.CapSeconds)` when LastLogoutUnix > 0. `LastLogoutUnix` on release; `PlaytimeSeconds` += session time.
- `AddStardust/SpendStardust/AddWingPower` update data + attribute + push the snapshot key + log via `AnalyticsManager.LogSource/LogSink` (nil-safe). Spend refuses non-finite/negative/insufficient.
- `PushSnapshot(player, keys)` deep-copies only the snapshot keys (CONTRACTS section 6) and fires `ProfileSnapshot(snap, keys == nil)`. Batch: several PushSnapshot calls in one frame may be merged (defer one frame) to keep traffic low.
- `RecomputeLuck(player)` gathers parts: equipped pet Luck (`PetsConfig.EquipStatsFor`), overdrive (`EventsConfig.Overdrive.LuckAdd` while OverdriveRemaining > 0), sky event (`EventServer.LuckFor(player, 0)` nil-safe), daily (`DailyLuckAdd` while `DailyLuckExpiresUnix > now`), VIP (`MonetizationServer.PassPerk(player, "VIP", "LuckAdd")` nil-safe), potion (`ShopConfig.LuckPotion.LuckAdd` while `PotionLuckExpiresUnix > now`), salute (`Runtime.SaluteBuffUntil > now` -> `EventsConfig.Salute.LuckAdd`), personal boost (`Runtime.PersonalBoostLuck` while `Runtime.PersonalBoostUntil > now`), milestone (`LuckAddBonus`). Sets `EffectiveLuck`. Recompute every 1 s for all players (cheap) and on demand.
- `SaveNow(player)`: request a save and YIELD until it is confirmed (or ~10 s timeout) -> true/false. Find the right ProfileStore mechanism (e.g. a save signal) in the source; MonetizationServer awaits it before PurchaseGranted.
- `Runtime(player)` returns a per-session table (cleared on leave). `Loaded` / `Releasing` Signals (Shared/Signal).
- Autosave: rely on ProfileStore's autosave plus an extra save after important changes (dirty flag, >= 60 s apart). Shutdown handled by ProfileStore (verify it binds BindToClose; if not, add a parallel save inside 30 s).

## RemoteValidator (API exactly as CONTRACTS section 7)
- A schema table per client->server remote in CONTRACTS section 4: arg count, `typeof`, number ranges, finite check (`x ~= x`, `math.huge`), string max bytes + `utf8.len` valid + charset (`^[%w_%-]+$` for ids), payload tables (max 16 keys, depth <= 2, keys strings <= 32, values finite numbers / strings <= 48 / booleans / string arrays <= 32 items).
- Per-player sliding-window rate limits at ~1.5-2x legit max: LaunchRequest 2/s, UpdateFlightTelemetry 20/s, PickupClaim 25/s, FlightEnded 2/s, HubAction 12/s, GetDropRates 4/s.
- Order: rate limit -> shape/typeof -> finite/strings -> call handler (handlers do state checks + atomic mutate). `Reject` shadow-scores: per-player counter attribute `ShadowScore`, throttled `warn` (max 1 per player per 10 s), never kick in V1 (log only). Handler errors are pcall-caught and logged, never crash the connection.
- `BindFunction` for `GetDropRates` (returns nil on reject).

## PetGachaServer (API exactly as CONTRACTS section 7, incl. GrantPet)
- `RollLanding`: count = `MultiPetTier` + (`MonetizationServer.HasPass(player,"MultiPet")` and 2 or 0); luck = `EffectiveLuck` + extraLuck clamped to `EventsConfig.LuckCap`; per roll: pity (non-expiring `PityCounter`; at `EventsConfig.PityMax` restrict to `PityMinRarityTier`+ if the zone table has any, then reset; reset also on any natural Legendary+), `guaranteedMinTier` applies to the first roll only, then clears profile `GuaranteedMinTier`; `LuckMath.GetZoneTable` + `LuckMath.Roll` (ONE server `Random`), `RollSize`, `RollMutation(rng, EventServer.ActiveMajor())` nil-safe. Uid `"p" .. counter`. IsNew = species not in `UnlockedIndexIds` (unlock it, add to newIndexIds). AutoDeleted when `AutoDeleteRarities[rarity]` and not IsNew (not stored). Bag full (`#OwnedPets >= BagCapacity`): not stored, convert to Stardust (rarity IncomeMult x 60) and set `BagFull = true` on the RolledPet. Push RollHistory (cap 50). Legendary+ -> `Notify` to all players `"RareDrop"` `{ Name = player.DisplayName, SpeciesId, Rarity }`. `AnalyticsManager.LogFunnel(player, "FirstLandingPetDrop")`. Update `PetCount`, `PityCounter` attributes, push snapshot keys.
- `RollEgg` via `ctx.Get("HubServer").RegisterAction("BuyEgg", ...)` in Init: zone must be in `ClaimedMilestones[tostring(zoneId)]`, cost `ShopConfig.Eggs[zoneId].Cost` via `SpendStardust`, 1 roll, result in HubActionResult info `{ Pets, NewIndexIds, ZoneId }`.
- `GetDropRates` RemoteFunction via `RemoteValidator.BindFunction`: key `"Zone<n>"`/`"Egg<n>"` -> `{ rates, pityRemaining, pityMax, luck, rollHistory }` from the SAME `LuckMath.GetZoneTable` the roll uses (single source).
- `GrantPet` for daily day-7 / bundles.

## LuckChiSquareTest (ModuleScript, NOT auto-run)
`Run(opts?) -> string`: for zones 1..6 x luck {1, 2.5, 10} plus the size table: 1,000,000 seeded rolls each with `LuckMath.Roll`, chi-square vs expected counts, dof = k-1, report `chi/dof` per case and PASS when <= 2.0; also assert every table sums to 1 (|err| < 1e-9), luck is clamped to [1, LuckCap], higher luck never lowers the top tier. Yield (`task.wait()`) every ~100k rolls; set `workspace:SetAttribute("ChiSquareReport", report)` and `ChiSquarePass` (bool) at the end. Must not depend on Studio services beyond `workspace`.

Success = all four files complete, every CONTRACTS API present with the exact names, every requirement above traceable in your report.
