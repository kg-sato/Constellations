# Wing Workshop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Training earns Wing Power that buys three wing stats (Wing Size, Top Speed, Glide) and cosmetic wing effects at a remade station, capped by wing tier, while the Sky Tree's Training branch becomes Tailwind.

**Architecture:** A new `WorkshopConfig` holds the stats, caps, costs and effect unlocks; the server owns levels, spending and the flight budget (glide included); the client adds the Workshop screen, the upgrade beat, the glide-out, wing scaling and per-family effects. The TrainTower is replaced by a Blender-built Workshop station that keeps the flap game's rig names.

**Tech Stack:** Roblox Luau (Studio MCP sync through `tools/ship.py`, no Rojo), Python tools, headless Blender 4.3.2, `tools/oc_upload.py`.

**Spec:** `docs/superpowers/specs/2026-12-19-wing-workshop-design.md`

## Global Constraints
- Money buys the Sky Tree (pens and pets); Wing Power buys the Workshop (wings and flight). No Workshop reward pays money, luck or pets.
- The ladder key `Training` stays in data; only its shown name becomes "Tailwind". No second "Training" label anywhere a player reads.
- Each stat has 12 levels; a stat's cap equals the equipped wing tier (1-12).
- Level 12 values: Wing Size 1.30x wings and +20 % stamina; Top Speed +20 % (added to SpeedPct; the existing `MAX_SPEED * 1.25` cap stays); Glide 3 s, slowing to about 40 % speed.
- Effect unlocks at total levels 3 / 9 / 18 / 27 / 36: FeatherTrail, FlapBurst, WingAura, HaloWake, MythicPlumage; each can be switched off; other players see them; they never replace a tier's own trail or tip particles.
- `WingPowerLifetime` counts all Wing Power ever earned; the Wing Power luck bonus reads it; `WingPowerReachMult` is removed.
- Balance: a full Workshop (at cap) adds at most about one wing tier's distance against today's flight with its reach bonus; section clear times move by at most about 15 %; wing costs, pet odds and per-section pay stay.
- Popups that point at training show the station model turning in a ViewportFrame, not an icon.
- Project rules: Scale-only UI, UIValidate and `tools/gates/ui_probe.luau` at 0 new hits, phone 20:9 checked; check `studio.playing()` and take `qa/.play_lock` before any Play; never bring Studio to the front; commits by `kg-sato` with explicit paths, at most 2 sentences, no AI trailer; no push.

## Review Focus
- A buy request for a stat at its cap, a stat name that doesn't exist, or with too little Wing Power: refused by the server, balance unchanged (Task 3 gate rows).
- A player who sells or loses access to a wing tier is never in this game, but an equipped tier lower than a trained level (a pass-granted tier later removed, a data edit) must still fly with the stored levels clamped to the cap, not crash (Task 3).
- A glide-out finish that lands past the old budget: accepted by the server; a client claiming more glide than its level: rejected (Task 4 gate row).
- Old saves with a Wing Power balance and no `WingPowerLifetime`: lifetime set once on load, luck unchanged across a spend (Task 2).
- Reduced Motion and repeat buys: the upgrade beat shortens to the fact and a tap skips after the first time per stat (Task 7).

---

### Task 1: Storyboards (owner gate)

**Files:**
- Create: `tools/workshop_boards.py` (on the `tools/storyboard_cards.py` engine, as `tools/storyboard_v2.py` does)
- Create: `qa/canvas/9-training/v2-01-workshop-screen.html` … `v2-08-tailwind-and-locks.html`, `qa/canvas/9-training/v2-index.md`
- Modify: `qa/canvas/9-training/STATUS.md` (status and next step only)

- [ ] **Step 1:** Write the boards: v2-01 the Workshop screen on PC and phone; v2-02 to v2-04 the upgrade beat for each stat (the character acts and looks, the camera follows, one fact per beat); v2-05 the glide-out in flight and the hand-over to Aeolus's gust; v2-06 the five effects on a feather, a jet and a crystal wing; v2-07 the station concept with the flap game parts and the TRAIN popup showing the station model; v2-08 the Sky Tree's Tailwind label and the "locked until tier N" state.
- [ ] **Step 2:** Run `python tools/workshop_boards.py`. Expected: every board written and a smoke run "8/8 cards ran every beat without a script error".
- [ ] **Step 3:** Set the 9-training STATUS line to review; commit `tools/workshop_boards.py qa/canvas/9-training`.
- [ ] **Step 4:** Stop. Tasks 5-8 wait for the owner's OK on the boards; Tasks 2-4 may start.

### Task 2: WorkshopConfig, profile fields and Wing Power as a currency

**Files:**
- Create: `src/shared/Config/WorkshopConfig.luau`
- Modify: `src/server/Core/ProfileTemplate.luau`, `src/server/Core/ProfileManager.luau`, `src/shared/LuckMath.luau`, `tools/gates/gate0.luau`

**Interfaces:**
- Produces: `WorkshopConfig.Stats = { "WingSize", "TopSpeed", "Glide" }`, `WorkshopConfig.MaxLevel = 12`, `WorkshopConfig.Cap(wingTier: number): number`, `WorkshopConfig.Value(stat: string, level: number): { Scale: number?, StaminaPct: number?, SpeedPct: number?, GlideSeconds: number? }`, `WorkshopConfig.Cost(stat: string, nextLevel: number): number`, `WorkshopConfig.Effects = { { Id = "FeatherTrail", At = 3 }, … }`, `WorkshopConfig.Unlocked(totalLevels: number): { string }`.
- Produces: profile `Workshop = { WingSize = 0, TopSpeed = 0, Glide = 0 }`, `WorkshopFxOff = {}`, `WingPowerLifetime = 0`; `ProfileManager.SpendWingPower(player: Player, n: number, sku: string): boolean`; `ProfileManager.AddWingPower` also adds to `WingPowerLifetime`.
- Produces: `LuckMath.WingPowerLuck(lifetimeWingPower: number): number` (same curve, fed the lifetime total); `LuckMath.WingPowerReachMult` deleted.

- [ ] **Step 1: gate0 rows (fail first).** `Workshop stats 3`, `MaxLevel 12`, `Cap(t) == t for t = 1..12`, `Value("WingSize", 12).Scale == 1.30`, `.StaminaPct == 20`, `Value("TopSpeed", 12).SpeedPct == 20`, `Value("Glide", 12).GlideSeconds == 3`, values and costs strictly rising over levels 1-12, `Effects` at 3/9/18/27/36, `Unlocked(36)` has 5 ids, and `LuckMath.WingPowerReachMult == nil`.
- [ ] **Step 2:** Run `python tools/ship.py WorkshopConfig LuckMath --no-smoke`. Expected: gate0 FAIL on the new rows.
- [ ] **Step 3:** Write `WorkshopConfig` with linear per-level values (2.5 % scale, 1.67 % stamina, 1.67 % speed, 0.25 s glide) and placeholder costs `Cost = 100 * 4 ^ (nextLevel - 1)` until Task 3's sim replaces them (mark it `shortcut:`). Add the profile fields, the load migration (`WingPowerLifetime = WingPower` when the field is missing), `SpendWingPower`, and switch `ProfileManager.luau:693` to the lifetime total. Remove `WingPowerReachMult` and its uses (FlightBudget is reworked in Task 4; until then pass 1).
- [ ] **Step 4:** Run `python tools/ship.py WorkshopConfig LuckMath ProfileTemplate ProfileManager --no-smoke`. Expected: gate0 PASS, compile 0 errors.
- [ ] **Step 5:** Commit those files.

### Task 3: Buying levels on the server, and the cost sim

**Files:**
- Modify: `src/server/Systems/HubServer.luau` (actions), `tools/playtest_sim.py`, `src/shared/Config/WorkshopConfig.luau` (costs), `tools/gates/gate0.luau`

**Interfaces:**
- Consumes: Task 2's config and profile API.
- Produces: `HubAction "WorkshopBuy" { Stat: string }` → `{ ok: boolean, why: string?, Stat, Level, WingPower }`; `HubAction "WorkshopFx" { Id: string, On: boolean }`; event `WorkshopUpgrade` to the buyer `{ Stat, Level }`; player attribute `Workshop` "<size>,<speed>,<glide>" for other clients.

- [ ] **Step 1: gate0 / Play-path rows (fail first).** A server test calls the action handler with: an unknown stat → `why = "stat"`; level at cap (tier 1, level 1) → `why = "cap"`; too little Wing Power → `why = "power"`, balance unchanged; a good buy → level +1, balance − cost, lifetime unchanged; stored levels above the equipped tier's cap fly clamped (`WorkshopConfig.Cap`).
- [ ] **Step 2:** Run it; expected FAIL (action missing).
- [ ] **Step 3:** Add the two actions (server-validated, rate-limited like `BuyLevel`), the event and the attribute.
- [ ] **Step 4:** Extend `tools/playtest_sim.py` with the Workshop: buy the cheapest capped level whenever affordable. Pick a cost curve per tier band so: level n of a stat costs about the Wing Power a player earns in 2-4 minutes of play at wing tier n; section clear times stay within 15 % of the current sim; full Workshop at each tier adds at most the gap to the next tier against today's flight with its reach bonus. Write the costs into `WorkshopConfig` and the before/after table into `qa/workshop_sim.md`.
- [ ] **Step 5:** Run the sim and `python tools/ship.py HubServer WorkshopConfig --no-smoke`. Expected: the sim's 15 % and one-tier checks print PASS; gate0 PASS.
- [ ] **Step 6:** Commit.

### Task 4: Flight budget with speed, stamina and glide

**Files:**
- Modify: `src/shared/LuckMath.luau` (`FlightBudget`), `src/server/Systems/FlightServer.luau:685` and its distance checks, `src/client/FlightClient.luau:448` and the stamina-zero hand-over, `tools/gates/gate0.luau`

**Interfaces:**
- Produces: `LuckMath.FlightBudget(wingTier, powerPct, timing, workshop: { WingSize: number, TopSpeed: number, Glide: number }, speedPct) -> (maxSpeed, baseMaxS, staminaSeconds, glideSeconds)`; levels are clamped to the tier cap inside.
- Glide distance = `glideSeconds * maxSpeed * 0.7` (speed eases from 100 % to 40 %), added before the corridor cap.

- [ ] **Step 1: gate0 rows (fail first).** For tier 6, power 1, Good: `FlightBudget(…, {0,0,0}, 0)` equals today's no-Wing-Power budget; `{12,12,12}` at tier 6 is clamped to `{6,6,6}`; glide adds `glideSeconds * maxSpeed * 0.7` up to the corridor cap; a client glide claim above its level is rejected by FlightServer's distance check.
- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3:** Implement. On the client, stamina 0 starts the glide-out (speed easing to 40 %, the glide shimmer), then calls the after-fall hand-over function (one function in FlightClient, added by the after-fall remake; the gust starts when the glide ends).
- [ ] **Step 4:** `python tools/ship.py LuckMath FlightServer FlightClient` (with smoke). Expected: gate0 PASS, 0 console errors; a Play flight with Glide 3 shows the glide and the server accepts the landing distance.
- [ ] **Step 5:** Commit.

### Task 5: The Workshop station model and the TRAIN popup

**Files:**
- Create: `tools/art/hub_workshop.py`
- Modify: `src/server/WorldBuilder/Plots.luau:113-164`, `src/client/TrainingClient.luau` (rig table 95-117 only if a name moves), `src/client/UI/OfferCard.luau` (Train offer), `assets/uploads.json`, `tools/gates/gate0.luau` (rows 408-436 if names move)

- [ ] **Step 1:** Build the forge in Blender (pattern of `tools/art/hub_train.py`): the vent stays in front; a chimney carries the glowing-feather climb target about 5.5 studs over the vent; the prize star and Star1Glow-Star5Glow, Glow, Tint, Fan keep their names; a `WingStand` part with a `WingMount` Attachment shows the owner's wings; three stat gauges named `GaugeWingSize`, `GaugeTopSpeed`, `GaugeGlide`. At most 26 parts per pen, nothing collidable.
- [ ] **Step 2:** Upload with `tools/oc_upload.py`, log the ID, swap `Util.Asset(ctx, "Props", "TrainTower")` for `"Workshop"`.
- [ ] **Step 3:** OfferCard's Train offer shows the station model turning in a ViewportFrame with the menu-pet outline, in place of the icon.
- [ ] **Step 4:** `python tools/hub_layout_check.py` PASS, z-fight scan clean, `python tools/ship.py Plots OfferCard TrainingClient` gate0 PASS (26-part row) and 0 errors; `python tools/train_shots.py` flap game still runs on the new rig.
- [ ] **Step 5:** Commit.

### Task 6: Wing scaling and Workshop effects

**Files:**
- Modify: `src/server/Systems/HubServer.luau` (`AttachWing` 470-580)
- Create: `src/client/Flight/WorkshopFx.luau`
- Modify: `src/client/Flight/WingMotion.luau` (call into WorkshopFx; tier effects untouched)

**Interfaces:**
- Produces: `WorkshopFx.Apply(character: Model, wing: Model, fx: { string }, family: "feather" | "jet" | "crystal", trailColor: Color3): () -> ()` (returns cleanup). Family comes from the tier's `STYLE` beat.

- [ ] **Step 1:** Play-path check (fail first): with WingSize 12 on tier 12, the attached wing's measured span is `17.6 * 1.30` ± 2 %, and the wing's Motor6D joints still animate (WingMotion poses play).
- [ ] **Step 2:** Scale the wing model in `AttachWing` (`Model:ScaleTo`, then weld) from `WorkshopConfig.Value("WingSize", level).Scale`; re-attach on a Wing Size buy.
- [ ] **Step 3:** WorkshopFx draws the five effects per family (feathers, sparks or shards; Mythic Plumage as a glowing edge on all), tinted with the tier's Trail colour, added on top of the tier's own effects, skipped under Reduced Motion, and read from the player's attribute for other players.
- [ ] **Step 4:** Captures `qa/canvas/9-training/v3-effects-*.jpg` on a feather, a jet and a crystal tier; 0 errors.
- [ ] **Step 5:** Commit.

### Task 7: Workshop screen, upgrade beat, Tailwind rename, training HUD

**Files:**
- Create: `src/client/UI/WorkshopScreen.luau`, `src/client/Cine/WorkshopBeat.luau`
- Modify: `src/client/UI/ScreenManager.luau` (register), `src/client/UI/TrainingUI.luau` (next-upgrade bar, Workshop button), `src/client/UI/SkyTreeScreen.luau` (Training branch shown as "Tailwind"), `src/client/UI/OfferCard.luau`, `src/client/UI/ScreenKit.luau` (`Kit.trainUpgrade` text only)

- [ ] **Step 1:** WorkshopScreen per board v2-01 in the 3D slab look: three stat cards (level, now and next value, cost, UPGRADE, or "LOCKED UNTIL TIER N"), the effect track with toggles; opened by the station prompt and the training HUD.
- [ ] **Step 2:** WorkshopBeat per boards v2-02 to v2-04: about 2.5 s at the station, skippable by a tap after the first time per stat, Reduced Motion shows only the fact.
- [ ] **Step 3:** The Tailwind label in the Sky Tree, its card, the offer card and the upgrade card; the training HUD's next bar shows the cheapest uncapped Workshop level.
- [ ] **Step 4:** Probe and UIValidate at 0 on PC and phone (screen closed, open, locked level, beat playing); a grep over `src/client` finds no shown string "Training" for the ladder; captures `qa/canvas/9-training/v3-*`.
- [ ] **Step 5:** Commit.

### Task 8: Sound and the end-to-end pass

- [ ] **Step 1:** Upgrade-beat sounds through `AudioController` (new ones uploaded and logged).
- [ ] **Step 2:** Play paths: train, buy each stat, hit the cap, buy a wing tier and see the cap rise, toggle an effect, glide-out landing accepted, old-save migration, other players see the effects.
- [ ] **Step 3:** `python tools/ship.py <all changed> --save`: gate0 PASS, compile 0, smoke ok, 0 console errors; STATUS lines in 9-training to review.
- [ ] **Step 4:** Commit.
