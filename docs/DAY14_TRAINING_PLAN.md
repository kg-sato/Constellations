# Constellation Day 14 plan: the training minigame (Flap Training)

Written 2026-12-15 by the planner. The planner wrote nothing in the repo and ran nothing in Studio.
Repo: `C:/Users/kgsat/Documents/Roblox/Games/Constellation`. All paths are inside it.
Owner: "begin creating the training part of our games, it could be a minigame similar to the other popular games currently but on the flying concept."
Line numbers were read at about 14:40. The Day 14 UI pass was editing `LaunchUI`, `HUDController`, `WorldBillboards`, `Toasts`, `Sidebar`, `UITheme` and `PromptUI` at the same time, so find code by function name, not by line.

## 0. Read this first

### 0.1 The design in ten lines

1. The Training Shrine prompt opens a one-button minigame. The player flaps their wings in an updraft at the shrine.
2. The meter is the launch timing bar. The marker rises and falls once a second. A tap on green is a PERFECT flap.
3. Each good flap pays Wing Power, slams the wings down and raises the streak. A streak raises LIFT, the pay multiplier (x1 to x2).
4. Every 10th flap of a streak flies a ring: a bonus worth 5 seconds of the shrine.
5. AFK still pays exactly what it pays today, every second, with no taps. Taps come on top.
6. Average taps pay about 2.5 times AFK. Perfect play pays 6 times AFK. That is the hard ceiling, bot or human.
7. The server owns the meter (it is the server clock), allows one flap a cycle and computes all pay. The client only draws.
8. Bottom bar: "NEXT: +6% FLIGHT TIME 1,204 / 1,485". It shows what Wing Power already buys today. No new reward was added.
9. Equipment is the existing Training ladder. An UPGRADE button in the minigame buys the next level with Stardust.
10. No new remote, no saved key, no new currency, no world rebuild, no change to any frozen economy number.

### 0.2 Rules for the builder

- Main checkout only. No worktrees. Never bring Studio to the front. Use `python tools/ship.py` and extend it.
- No new remote: `gate0` counts 15 (`tools/gates/gate0.luau`, "remotes manifest"). The flap is a new `HubAction`.
- No saved key. Streak, lift and stats live in `HubServer`'s per-session state.
- Do not touch wing costs, zone pay, ladder values or costs, or pet odds. `CLAUDE.md` section 2 freezes them.
- The world is not rebuilt. The shrine, its prompt and its sign stay as they are.
- New FX go through `Flight/FXKit` and its `Global` budget. New sounds reuse existing `AudioConfig` keys.
- Luau rules of `docs/CONTRACTS.md` section 12: token guards on delayed calls, `Activated`, no `wait()`.

### 0.3 What the brief got wrong or left out

1. The launch does not judge timing on the server. `FlightServer.onLaunch` takes the client's "Perfect" and only shadow-scores a Perfect rate over 80 % (`src/server/Systems/FlightServer.luau`, `timingFrom` and the `timingHist` block). Training must not copy that.
2. Wing Power is worth little per unit. `LuckMath.powerSteps` gives +5 % flight time for every 10 times as much Wing Power, capped at +25 % at 10M, and +0.12 luck for every 10 times, capped at +1.0 at 21.5B (`src/shared/LuckMath.luau:225-233`). So 6 times the training rate is only +0.78 steps: +3.9 % flight time and +0.09 luck.
3. Seconds at the shrine delay wings today. The offline sim port (section 7.3) puts wings 6 at 25:42 for a player who never trains and at 34:52 for one who trains 15 s after every flight. The minigame does not change that. It only makes those seconds pay more Wing Power.
4. The client cannot know the 2x Wing Power pass. Only `VIP` is a player attribute. `ScreenKit.trainRate()` leaves the pass out. The plan adds a `TrainRate` attribute.
5. Remote events and attribute changes are not ordered against each other. The plan never needs an order: the meter needs no start message, the counter reads the `WingPower` attribute and the floating numbers read the flap's own answer.
6. `HubAction` shares one rate limit, 12 a second (`src/server/Core/RemoteValidator.luau`, `SCHEMAS.HubAction`). Every action answers through `HubActionResult`. A failed action plays `UIError` and shows a toast unless it is listed in `QUIET_ACTIONS` (`AudioController.luau:36`) and `SILENT` (`HUDController.luau:36`).
7. A new `FlightState` value would have side effects: `HubAmbience.refresh` turns the hub ambience off, `TutorialClient.stepDone` counts step 0 as done, `OfferCard` counts a hub return, `CorridorVFXClient.onFlightState` runs its run-ended cleanup. The plan keeps `FlightState` "Hub" and uses the `Training` attribute.
8. `WingMotion` already has a hook for a held wing mode: `State.CineWings` (`src/client/Flight/WingMotion.luau`, `localMode`). The plan adds one mode, "train".
9. Players collide with each other. No collision group exists in `src/`. Eight trainees on one spot would shove. The plan gives each plot its own slot.
10. `LaunchUI.ShowResult` pops at (0.6, 0.27), on top of the bar's green band. At launch that is fine, the bar is finished. In training it would hide the target every second. The plan moves the pop in the training phase.
11. `ProfileManager.AddWingPower` logs no sku (`src/server/Core/ProfileManager.luau:591-604`). Flap, AFK and flight Wing Power would be one number in analytics. The plan adds an optional sku.
12. `Train` has no cooldown and `setTraining` resets its state on every call. A meter that starts on "Train on" could be restarted at will to move its phase. The plan locks the meter to the server clock, so toggling changes nothing.
13. `tools/offer_probe.py` checks "training started at the shrine" and then parks the player. The minigame holds the player until the server's 1 Hz tick ends training. Add a 1.5 s wait there.
14. Wing Power adds luck (`LuckMath.WingPowerLuck`), so the 2x Wing Power pass raises luck indirectly. `ShopConfig` marks that pass `RandomLuck = false`. This plan makes the link visible on the NEXT bar. Not changed here. See 11.

### 0.4 Decisions made by the planner

| # | Decision | One reason |
|---|---|---|
| P1 | Timing meter, not a plain "tap for x2". | The game's core verb is already a timing bar. Training it teaches the launch (Perfect = x1.15 reach). |
| P2 | Reuse the launch bar itself: `LaunchUI` gets a phase "Train". | Same look, same bands, no second bar to keep in step. |
| P3 | The meter is the server clock modulo 1 s. No start time, no seed. | Nothing to sync, nothing to reset, all trainees flap on one beat. |
| P4 | The flap carries the client's server-time stamp. The server bounds it and treats it as a hint. | Fair to players with lag. It cannot mint flaps (section 2). |
| P5 | AFK tick unchanged. Flap pay is added on top. | "AFK still pays something" with zero change to today's path. |
| P6 | Pay ceiling 6 times AFK. | Clearly better than AFK. Worth at most +3.9 % flight time (0.3 point 2). |
| P7 | The hub HUD is switched off while training, as in the launch scene (`FlightClient.setHubHud`). | The HUD is being reworked today. A self-contained screen cannot collide with it. |
| P8 | A Miss ends the streak. A Good keeps it. | A streak is the 10 minute game. Good is a third of every cycle, so it is easy to keep. |
| P9 | NEXT bar shows the next whole percent of flight time, then of luck. | It is true today and needs no new economy. |
| P10 | Equipment = the Training ladder, bought by the existing `BuyLevel`. | No new currency, no new action. |
| P11 | Trainees stand on the plaza in front of the shrine, one slot per plot. | Clear camera line, no roof, no shoving. |

## 1. The design

### 1.1 What the popular games do

| Game | Training loop | What we take |
|---|---|---|
| Snipe for Baddies (owner's recording, `References/H_Snipe_UI/B_564.jpg`, `sheet_17-40-02.jpg`) | Stand at a dummy. Big "RANGE: 8,614" at the top, "+29" floats, pink LEAVE, "NEXT: OCEAN 2,858 / 8,800" bar, a purple hand "x2" button, "NEW EQUIPMENT: THATCH DUMMY +6/shot UPGRADE" card. | Counter, floats, LEAVE, NEXT bar, equipment upgrade. |
| Snipe For Animals guides (web, December 2026) | The avatar locks on and keeps firing by itself. A hand button doubles training. Better dummies give more Range a shot. Range opens areas. | AFK base plus an active boost. |
| Steal An Egg treadmill (`References/I_Steal_an_Egg/shop_5_treadmill.jpg`, web guide of August 2026) | Stand on the treadmill, Speed rises every second. Upgrades raise the rate. Trails multiply it. | AFK per second, an upgrade ladder, a multiplier (our wings). |
| Our own launch bar (`src/client/UI/LaunchUI.luau`) | A 1.0 s marker, five bands, Perfect within 0.06 s of the top. | The active mechanic. |

The web guides name the game "Snipe For Animals". The owner's video says "Snipe for Baddies". The screens match. Whether they are one game was not confirmed.

### 1.2 The loop

| Time | What the player does and sees |
|---|---|
| 0 to 10 s | Presses Train. The camera swings to the front. Taps when the marker is on green: wings slam, "PERFECT!", "+2", the counter ticks. Flap 10 flies the first ring. |
| 10 to 60 s | Streak 5 gives LIFT x1.1. The first "+1% FLIGHT TIME" lands at 59 Wing Power, about 25 s in for a new player. The UPGRADE button shows the price. |
| 1 to 10 min | Holds the streak to LIFT x2 (50 flaps). A ring every 10 s. A NEXT step every 1 to 3 minutes. Buys Training levels (each early level doubles everything). Pops Overdrive for x4. |
| AFK | Stands there. The wings beat softly by themselves. Pay is today's rate. |

Why it fits the brief: wings, an updraft, lift and rings. One button. Readable from the bar alone. Mashing earns nothing extra, timing does.

### 1.3 Rules and numbers (`ShopConfig.Training`)

| Name | Value | Meaning |
|---|---|---|
| `Period` | 1.0 s | One meter cycle: bottom, top, bottom. Same as the launch bar. The top is at every half second of server time. |
| `PerfectOffset` | 0.06 s | Tap within this of the top: Perfect (the green band). Same as `LaunchUI.PERFECT_OFFSET`. |
| `GoodOffset` | 0.16 s | Within this: Good (lime and yellow). Anything else: Miss. |
| `PerfectPay` / `GoodPay` | 2 / 1 | Pay in seconds of the AFK rate. |
| `LiftStep`, `LiftPer`, `LiftMax` | 5, 0.1, 2 | Lift = 1 + 0.1 for every 5 flaps of the streak, at most 2 (streak 50). It multiplies flap and ring pay. |
| `RingEvery`, `RingPay` | 10, 5 | Every 10th flap of a streak adds 5 seconds of the AFK rate, times Lift. |
| `StreakGap` | 3 cycles | No flap for more than 3 cycles ends the streak, quietly. |
| `MaxLag`, `Future` | 0.4 s, 0.05 s | How far a flap's stamp may be behind or ahead of the server clock. |
| `Names` | 16 names | Wind names for Training level 0 to 15: Still Air, Breeze, Gust, Updraft, Thermal, Crosswind, Gale, Squall, Jet Stream, Cyclone, Tempest, Monsoon, Typhoon, Hurricane, Solar Wind, Star Wind. |

AFK rate (unchanged) = `LadderValue("Training")` x wings `WingPowerMult` x 4 in Overdrive x 2 with the pass.
One flap = AFK rate x pay x Lift. One flap a cycle. A Miss pays 0 and sets the streak to 0.
Ceiling a second = 1 (AFK) + `PerfectPay` x `LiftMax` + `RingPay` x `LiftMax` / `RingEvery` = 1 + 4 + 1 = 6 times AFK.

### 1.4 Pay examples

| Player | AFK a second | Perfect flap, Lift 1 to 2 | Ceiling a second |
|---|---|---|---|
| New: wings 1, Training 0 | 1 | +2 to +4 | 6 |
| 5 min: wings 3, Training 3 | 17.6 | +35 to +70 | 106 |
| 20 min: wings 5, Training 8 | 810 | +1,620 to +3,240 | 4,860 (19,440 in Overdrive) |
| End: wings 6, Training 15 | 31,200 | +62,400 to +124,800 | 187,200 (1.5M with Overdrive and the pass) |

## 2. Server authority

### 2.1 Contract

| Name | Shape |
|---|---|
| `HubAction("Train", { On: boolean })` | Unchanged payload and answer. Now idempotent: "on" while on changes nothing. |
| `HubAction("Flap", { T: number })` | `T` = the client's `workspace:GetServerTimeNow()` at the tap. |
| `HubActionResult("Flap", true, info)` | `info = { Grade = "Perfect" / "Good" / "Miss", Gain: number, Streak: number, Ring: boolean }` |
| `HubActionResult("Flap", false, info)` | `info.reason` = "Bad request", "Not training", "Late" or "Too fast". Nothing changed. |
| Player attribute `Training` | Unchanged. The client's minigame follows it, whoever switched it. |
| Player attribute `TrainRate` (new) | Wing Power a second the AFK tick pays now, with Overdrive and the pass. 0 when not training. |

### 2.2 What the server checks, in order

1. `RemoteValidator`: 12 `HubAction` a second per player, action on the whitelist, payload shape, finite numbers up to 1e15. Unchanged code.
2. `T` is a number and not NaN.
3. The player is training (`st.training`, set only by a `Train` that passed the hub and distance checks), `ActiveState` is "Hub", and the server sees the character within `StationRadius` 14 of the shrine. Checked on every flap.
4. Freshness: `now - MaxLag <= T <= now + Future`, where `now` is the server's own clock. Outside: "Late", not graded.
5. One flap a cycle: `cycle = floor(T / Period)` must be greater than the last cycle this player claimed. Else "Too fast". The cycle number is the consumable id.
6. Grade from `T`'s distance to that cycle's top. Streak, Lift, ring and pay come from server state and `ShopConfig`. The rate is recomputed on the server each flap.
7. Pay goes through `ProfileManager.AddWingPower`. The streak ends when more than `StreakGap` cycles were skipped.
8. Suspicion, no punishment: from 60 flaps in one visit, a Perfect share above 97 % adds one shadow-score reject ("TrainPerfectRate"), once per visit. Same policy as the launch.

### 2.3 What is only cosmetic on the client

The marker, the grade word shown at the tap, the predicted streak, wing and body motion, the camera, sounds, particles, floats, the NEXT bar. The counter reads the `WingPower` attribute. The floats use `Gain` from the answer. A wrong guess corrects itself within one ping.

### 2.4 The honest ceiling

The stamp is a hint, not proof. A cheat can send a perfect stamp every cycle. The server cannot tell that from a skilled human. What it guarantees:

- No more than one paid flap a second, whatever is sent. 300 calls in 3 s pay at most 4 flaps.
- No flap away from the shrine, outside the hub or without training on.
- Pay never above the ceiling of 1.3, 6 times AFK.
- Toggling Train cannot move the meter (it is the clock) and resets the streak.

The economy is budgeted for that ceiling (section 7).

## 3. File by file

| # | File | Change | Size |
|---|---|---|---|
| 1 | `src/shared/Config/ShopConfig.luau` | `Training` table, `TrainPhase`, `TrainGrade`, `TrainLift` (3.1) | +35 |
| 2 | `src/shared/LuckMath.luau` | `NextPowerStep` (3.2) | +16 |
| 3 | `src/shared/Remotes.luau` | `Flap = true` in `HubActions` | 1 |
| 4 | `src/server/Systems/HubServer.luau` | `trainRate`, idempotent `setTraining`, `actions.Flap`, tick, state fields, end-of-visit analytics (3.3) | +80 |
| 5 | `src/server/Core/ProfileManager.luau` | `AddWingPower(player, n, sku: string?)`, sku passed to `logEconomy` | 2 |
| 6 | `src/client/UI/LaunchUI.luau` | phase "Train", `SetReadouts`, training layout (3.4) | +25 |
| 7 | `src/client/UI/TrainingUI.luau` (new) | the view (section 4) | about 170 |
| 8 | `src/client/TrainingClient.luau` (new) | the controller (3.5) | about 200 |
| 9 | `src/client/ClientBootstrap.client.luau` | add `"TrainingClient"` to `ORDER` after `"DynamicHUDController"` | 1 |
| 10 | `src/client/Flight/WingMotion.luau` | wing mode "train" (3.6) | +9 |
| 11 | `src/client/HUDController.luau` | `SILENT.Flap = true`; LuckBanner `CanShow` and OfferCard `Busy` also check the `Training` attribute | 3 |
| 12 | `src/client/AudioController.luau` | `QUIET_ACTIONS.Flap = true` | 1 |
| 13 | `src/client/Cinematics.luau` | `gateOpen` returns false while `Training` is true | 1 |
| 14 | `tools/gates/gate0.luau`, `tools/gates/fuzz_remotes.luau` | checks of 8.1; "Flap" in the fuzz `actions` list | +11 |
| 15 | `tools/gates/econ_sim.luau`, `tools/playtest_sim.py` | flap skills (7.2) | +25 |
| 16 | `tools/train_probe.py` (new), `tools/ship.py`, `tools/offer_probe.py` | probe of 8.2; step `"train"` and flag `--train`; the 1.5 s wait of 0.3 point 13 | about 130 |
| 17 | `docs/CONTRACTS.md`, `docs/DAY14_BUILD_LOG.md` | names of section 10; results | |

Not changed: `RemoteValidator`, `ProfileTemplate`, `WorldBuilder/*`, `WorldBillboards`, `OfferCard`, `WingShopScreen`, `FlightServer`, `EventsConfig`, `WingsConfig`. The prompt, the offer card's TRAIN and the Wing Shop's TRAIN button all send `Train { On = true }` as today, and the minigame opens from the attribute.

### 3.1 `ShopConfig`

```lua
-- Day 14: the Training Shrine minigame (HubAction "Flap"). The meter is the launch bar: bottom -> top -> bottom in
-- Period seconds, locked to the server clock; the top is the Perfect point. Pay is in seconds of the shrine's AFK rate.
-- Most a second: 1 (AFK tick) + PerfectPay x LiftMax + RingPay x LiftMax / RingEvery = 6 x AFK (gate0 checks it).
ShopConfig.Training = {
	Period = 1.0,
	PerfectOffset = 0.06, -- seconds from the top; keep equal to LaunchUI.PERFECT_OFFSET / GOOD_OFFSET
	GoodOffset = 0.16,
	PerfectPay = 2,
	GoodPay = 1,
	LiftStep = 5,
	LiftPer = 0.1,
	LiftMax = 2,
	RingEvery = 10,
	RingPay = 5,
	StreakGap = 3,
	MaxLag = 0.4,
	Future = 0.05,
	Names = { "Still Air", "Breeze", "Gust", "Updraft", "Thermal", "Crosswind", "Gale", "Squall", "Jet Stream", "Cyclone",
		"Tempest", "Monsoon", "Typhoon", "Hurricane", "Solar Wind", "Star Wind" }, -- Training level 0..15
}

-- the meter cycle a server time falls in, and its signed distance from that cycle's top (negative = early, rising)
function ShopConfig.TrainPhase(t: number): (number, number)
	local period = ShopConfig.Training.Period
	local x = t / period
	local cycle = math.floor(x)
	return cycle, (x - cycle - 0.5) * period
end

function ShopConfig.TrainGrade(offset: number): string
	local a = math.abs(offset)
	return if a <= ShopConfig.Training.PerfectOffset then "Perfect" elseif a <= ShopConfig.Training.GoodOffset then "Good" else "Miss"
end

function ShopConfig.TrainLift(streak: number): number
	local T = ShopConfig.Training
	return math.min(T.LiftMax, 1 + T.LiftPer * math.floor(streak / T.LiftStep))
end
```

Marker for `LaunchUI.SetMarker`: `1 - math.abs(offset) / (Period / 2)`.

### 3.2 `LuckMath.NextPowerStep`

```lua
-- Day 14 (Training HUD "NEXT" bar): the next Wing Power total that adds a whole percent of flight time (to +25 %),
-- then of luck (to +100 %). Returns the kind, the percent reached there, the total needed and the step before it.
function LuckMath.NextPowerStep(wingPower: number): (string?, number?, number?, number?)
	local steps = powerSteps(wingPower)
	local flight = math.floor(5 * steps + 1e-9)
	if flight < 25 then
		return "Flight", flight + 1, 100 * (10 ^ ((flight + 1) / 5) - 1), 100 * (10 ^ (flight / 5) - 1)
	end
	local luck = math.floor(12 * steps + 1e-9)
	if luck < 100 then
		return "Luck", luck + 1, 100 * (10 ^ ((luck + 1) / 12) - 1), 100 * (10 ^ (luck / 12) - 1)
	end
	return nil
end
```

Steps: +1 % at 59, +2 % at 152, +3 % at 299, +4 % at 531, +5 % at 900, +10 % at 9,900, +15 % at 99,900, +20 % at 999,900, +25 % at 9,999,900. Then luck from +61 % at 12.1M to +100 % at 21.5B. Each flight step needs 1.58 times the total of the one before. Each luck step needs 1.21 times.

### 3.3 `HubServer`

`PlayerState` gets `trainCycle: number` (0 at load, never reset), `trainStreak: number`, `flapAcc: number`, `trainStats: { [string]: number }`. Fill them in `onLoaded` next to `trainAcc`.

```lua
-- Wing Power a second at the Training Shrine: the Training ladder x the wings x Overdrive x the 2x pass (tick and Flap)
local function trainRate(player: Player, data: any): number
	local wing = WingsConfig.List[math.clamp(data.EquippedWingTier, 1, #WingsConfig.List)]
	local odMult = if data.OverdriveRemaining > 0 then EventsConfig.Overdrive.WingPowerMult else 1
	local passMult = if hasPass(player, "DoubleWingPower") then ShopConfig.PassPerks.DoubleWingPower.WingPowerMult else 1
	return (ShopConfig.LadderValue("Training", data.Levels)) * wing.WingPowerMult * odMult * passMult
end

local function setTraining(player: Player, st: PlayerState, on: boolean)
	if st.training == on then
		return
	end
	if not on then
		logTrainEnd(player, st) -- section 6
	end
	st.training = on
	st.trainAcc, st.flapAcc, st.trainStreak = 0, 0, 0
	st.trainStats = { Start = os.clock(), Perfect = 0, Good = 0, Miss = 0, Rings = 0, Best = 0, Gain = 0, Flagged = 0 }
	local data = pm.GetData(player)
	player:SetAttribute("TrainRate", if on and data then trainRate(player, data) else 0)
	player:SetAttribute("Training", on)
end

-- Day 14: one wing beat at the Training Shrine. p.T = the client's workspace:GetServerTimeNow() at the tap. The stamp
-- only picks the grade inside a bounded window; the meter, the one-beat-a-cycle rule and the pay are the server's.
actions.Flap = function(player: Player, p: any): (boolean, Info?)
	local st = state[player]
	local t = p and p.T
	if not st or type(t) ~= "number" or t ~= t then
		return fail("Bad request")
	end
	if not st.training or not inHub(player) or not nearStation(player, WorldConfig.Hub.Shrine) then
		return fail("Not training")
	end
	local T = ShopConfig.Training
	local now = workspace:GetServerTimeNow()
	if t < now - T.MaxLag or t > now + T.Future then
		return fail("Late") -- stale or future stamp: not graded, nothing changes
	end
	local cycle, offset = ShopConfig.TrainPhase(t)
	if cycle <= st.trainCycle then
		return fail("Too fast") -- one beat a meter cycle: spam earns nothing
	end
	if cycle - st.trainCycle > T.StreakGap then
		st.trainStreak = 0
	end
	st.trainCycle = cycle
	local grade = ShopConfig.TrainGrade(offset)
	local stats = st.trainStats
	stats[grade] += 1
	local gain, ring = 0, false
	if grade == "Miss" then
		st.trainStreak = 0
	else
		st.trainStreak += 1
		stats.Best = math.max(stats.Best, st.trainStreak)
		local lift = ShopConfig.TrainLift(st.trainStreak)
		local pay = (if grade == "Perfect" then T.PerfectPay else T.GoodPay) * lift
		ring = st.trainStreak % T.RingEvery == 0
		if ring then
			pay += T.RingPay * lift
			stats.Rings += 1
		end
		st.flapAcc += trainRate(player, pm.GetData(player)) * pay
		gain = math.floor(st.flapAcc)
		if gain >= 1 then
			st.flapAcc -= gain
			stats.Gain += gain
			pm.AddWingPower(player, gain, "TrainFlap")
		end
	end
	return true, { Grade = grade, Gain = gain, Streak = st.trainStreak, Ring = ring }
end
```

```lua
-- one visit to the shrine, for analytics; under 5 s nothing is logged, so toggling cannot burn the call budget
local function logTrainEnd(player: Player, st: PlayerState)
	local s = st.trainStats
	local seconds = if s and s.Start then os.clock() - s.Start else 0
	if seconds < 5 then
		return
	end
	local flaps = s.Perfect + s.Good + s.Miss
	custom(player, "TrainSeconds", math.floor(seconds + 0.5))
	if flaps > 0 then
		custom(player, "TrainFlaps", flaps)
		custom(player, "TrainBestStreak", s.Best)
	end
	if flaps >= 5 then
		custom(player, "TrainPerfectPct", math.floor(100 * s.Perfect / flaps + 0.5))
	end
end
```

`custom(player, name, value)` is a three-line helper beside `funnel`: it calls `AnalyticsManager.LogCustom` when the module is loaded.

Other edits in the file:

- Tick (`tickPlayer`, the block under "Training Shrine"): replace the inline rate with `local rate = trainRate(player, data)`, add `setIf(player, "TrainRate", rate)`, and pass the sku: `pm.AddWingPower(player, whole, "TrainAfk")`.
- `onLeave` calls `setTraining(player, st, false)` first, so the visit is logged.
- `actions.BuyLevel`, after the commit: when `key == "Training"` and the player is training, `custom(player, "TrainUpgrade", level + 1)`.
- The shadow rule of 2.2 point 8 goes after `stats[grade] += 1`: use `ctx.Get("RemoteValidator").Reject(player, "HubAction", "TrainPerfectRate")` and guard it with `stats.Flagged`.

### 3.4 `LaunchUI` (extend only)

- `SetPhase`: accept "Train". When the phase enters or leaves "Train", call `layout(UITheme.metrics(gui))`. When it leaves "Train", set `perfectStreak = 0`, so training never lights the launch card's "FLAWLESS?" sticker.
- `updateVisibility`: in "Train" the timing cluster and the tap catcher show. The power card, LAUNCH, STEP OFF and the tap caption do not.
- The catcher's `Activated`: fire `LaunchPressed` in "Timing" and in "Train". `FlightClient.onLaunchPressed` ignores it (its own phase is "Hub").
- `LaunchUI.SetReadouts(texts: { string }?)`: five texts, bottom band to top band, shown beside the marker. `nil` restores the launch's "+15%" set. `SetMarker` reads the active set. Training passes `{ "MISS", "MISS", "x1", "x1", "x2" }` built from the config and calls `SetReadouts(nil)` when it leaves.
- `layout`, only in "Train": the bar's centre and the result pop move to the places of section 4. Everything else in `layout` is untouched.
- `ShowResult(timing, signedOffset, streak)` is used as it is: "PERFECT!" with "x7 STREAK!", "GOOD!" or "MISS!" with "TOO EARLY" or "TOO LATE".

### 3.5 `TrainingClient` (new controller)

`Init(ctx)`: require `UI/LaunchUI` and `UI/TrainingUI`, mount the view hidden, connect the `Training` attribute, `Signals.HubActionResult`, `LaunchUI.LaunchPressed` and `CharacterAdded`. No yields.

Enter (the `Training` attribute turns true, `FlightState` is "Hub"; otherwise send `Train { On = false }`):

1. `active = true`, new token.
2. Hold the avatar like `FlightClient.lockMove`: save and zero WalkSpeed and jump. Glide over 0.25 s (XZ only) to its slot and face the plaza. Slot = `Hub.Shrine + Vector3.new(face * 7, 0, (plot - 4.5) * 2.8)`, `face = 1` for a shrine at negative X, `plot` = attribute `AssignedPlotIndex`. Every slot is within 12.1 studs of the shrine point (server limit 14).
3. `HUDController.Gui().Enabled = false`. `GuiService.TouchControlsEnabled = false`. The shrine's `ProximityPrompt.Enabled = false` (find it once by attribute `Station == "Shrine"`).
4. Camera: section 5. Wings: `State.CineWings = "train"`.
5. `LaunchUI.SetReadouts(...)`, `LaunchUI.SetPhase("Train")`, `TrainingUI.Show(true)`. Fill the view from the attributes `WingPower`, `Stardust`, `TrainRate`, `OverdriveCharge`, `OverdriveRemaining` and from `State.Profile.Levels`; connect their change signals in one bag.
6. Bind keys with `ContextActionService` at high priority: Space and ButtonA = flap, X and ButtonB = leave, ButtonX = upgrade.
7. Bind one render step "ConstellationTraining" (`Camera.Value - 1`, inside `PerfStats.Wrap`).

Render step: `cycle, offset = ShopConfig.TrainPhase(workspace:GetServerTimeNow())`; `LaunchUI.SetMarker(...)`. When the marker passes the top: the tick sound (section 5), and if no tap came for 2 cycles the soft AFK wing beat. When no tap came for more than `StreakGap` cycles: show streak 0.

Tap (`LaunchPressed`, Space, ButtonA), only while active and no window is open:

1. `now = workspace:GetServerTimeNow()`; `cycle, offset = TrainPhase(now)`.
2. Already tapped in this cycle: do nothing but a small marker wobble. Never send two flaps for one cycle.
3. `grade = TrainGrade(offset)`. Show it at once: `LaunchUI.ShowResult(grade, offset, guessedStreak)`, wing beat (`State.TrainFlapAt = os.clock()`, `State.TrainAmp` = 1 Perfect, 0.7 Good, 0.25 Miss), sounds.
4. `HubAction("Flap", { T = now })`.

Answer: `ok` gives the float "+Gain", the streak and Lift line, and on `Ring` the ring moment. "Not training" leaves. "Late" and "Too fast" show nothing.

Leave, one function, safe to call twice. Called by LEAVE, X, ButtonB, the `Training` attribute turning false, `CharacterAdded`, and `FlightState` leaving "Hub": send `Train { On = false }` if the attribute is still true (again after 1 s if it stayed true), unbind the step and keys, `LaunchUI.SetPhase("Hidden")` if its phase is "Train", `LaunchUI.SetReadouts(nil)`, hide the view, camera `SetMode("Default")`, walk and jump back, `State.CineWings = nil`, `State.TrainFlapAt = nil`, HUD gui on, touch controls on, prompt on, drop the connections, `task.delay(0.3, LuckBanner.Wake)`.

Studio seam (only when `RunService:IsStudio()`): LocalPlayer attribute `QATrain` = "P" (tap at the top), "G" (0.1 s late), "M" (at the bottom), "spam" (20 flaps a second with fresh stamps) or "" (off). The client publishes `QATrainLast` (JSON of the last answer) and `QATrainCount` (JSON: Perfect, Good, Miss, Refused, Gain).

### 3.6 `WingMotion`

In `target`, a new branch:

```lua
	elseif mode == "train" then -- Day 14, the Training Shrine: each flap is a hard downstroke, then open for the next
		local amp = if State then tonumber(State.TrainAmp) or 1 else 1
		if since < 0.18 then
			return -45 * amp, 20 * amp, 14 * amp, 12
		elseif since < 0.4 then
			return 10, 25 * amp, -8, 10
		end
		return 20 + 4 * wave(t, 0.35), -8, 10, 4
```

In `step`, the line that sets `since`: for "train" use `now - (tonumber(State.TrainFlapAt) or -10)`. `localMode` needs no change: it already returns `State.CineWings`. Reduced Motion keeps the wings still, as everywhere.

## 4. UI layout

ScreenGui "TrainingUI", DisplayOrder 21 (over `LaunchUI` 20, so its buttons win over the tap catcher; under Toasts 30). Scale only, built with `UITheme` builders, must pass `UIValidate`. Sizes are layout units u (shares of the screen height). Buttons multiply by `mt.M` on touch, read-only pieces by `mt.Soft` (`UITheme.metrics`). Positions are centres as shares of the screen (x of the width, y of the height).

| Piece | Desktop centre | Desktop size (u) | Phone 800 x 360 centre | Phone size (u) | Built with |
|---|---|---|---|---|---|
| Counter: wing icon and "11,434", cyan. Under it one line: "+3 / FLAP   LIFT x1.3   RING IN 6" | (0.5, 0.075) | 0.60 x 0.105 | (0.5, 0.085) | 0.81 x 0.142 | `UITheme.iconLabel`, `UITheme.countTo` |
| Result pop (the `LaunchUI` result, moved) and the first-time hint | (0.5, 0.215) | 0.50 x 0.11 | (0.5, 0.24) | 0.675 x 0.149 | `LaunchUI.ShowResult`; hint = one `UITheme.label` |
| Meter (the `LaunchUI` bar, moved) | (0.70, 0.47) | bar 0.085 x 0.50 | (0.76, 0.44) | bar 0.115 x 0.50 | `LaunchUI` phase "Train" |
| Floating gain "+29" | (0.5 +- 0.05, 0.40), rises 0.10 | 0.22 x 0.07 | the same | x Soft | `UITheme.floatUp` |
| Upgrade block: line "LV 3 UPDRAFT  x8 to x16", button "UPGRADE 9K" | left edge 0.016 u, y 0.47 | 0.40 x 0.135 | left edge 0.012 u, y 0.40 | 0.70 x 0.19 (button 0.128 tall = 46 px) | `UITheme.candyButton` in a holder, `Kit.setButton` |
| LEAVE, pink | (0.5, 0.865) | 0.30 x 0.08 | (0.5, 0.835) | 0.476 x 0.128 (46 px) | `UITheme.candyButton`, Kind "Pink" |
| NEXT bar: left "NEXT: +6% FLIGHT TIME", right "1,204 / 1,485" | (0.5, 0.955) | 0.95 x 0.055 | (0.5, 0.948) | 1.28 x 0.074 | `UITheme.progressBar`, Kind "Cyan" |
| Overdrive (extra E1) | left edge 0.016 u, y 0.62 | 0.34 x 0.07 | left edge 0.012 u, y 0.62 | 0.55 x 0.128 | pill or `candyButton`, Kind "Purple" |

Rules:

- Every tap target is at least 46 px: LEAVE, UPGRADE, Overdrive. Text is at least 12 px tall.
- The meter's x is at least the counter's right edge plus 0.045 of the width. On a 16:9 phone that moves it to about 0.81.
- The upgrade button reads "UPGRADE 9K" in lime when Stardust covers it, "3.2K / 9K" in slate and disabled when not, "MAX" at level 15. When it turns affordable it pops once and plays `Notify`.
- Counter numbers print in full with commas below a billion, then `UITheme.fmtShort`.
- Hint, until the first good flap and again after 3 misses in a row: "TAP WHEN THE MARKER IS ON GREEN" (desktop: "PRESS SPACE ...", gamepad: "PRESS A ..."). Desktop LEAVE reads "LEAVE (X)".
- On a NEXT step: the bar flashes, the label pops "FLIGHT TIME +6%!" for 1.5 s, then the new target shows.
- At both caps the bar is full and reads "ALL WING POWER BONUSES MAXED".
- Colour is never the only signal: the readout beside the marker says "x2", "x1" or "MISS".
- Toasts still show (upgrade bought, errors). They stack under the counter and may cover the result pop for a moment.
- The chat window, when a phone player opens it, can cover the upgrade block. The launch power card has the same limit.
- Check every pair of pieces on `pc_16x9`, `phone_20x9` and one 16:9 phone. Reflow, do not shrink.

## 5. Camera, avatar, wings, effects, sound

| Part | Minimum version | Hook |
|---|---|---|
| Camera | `CameraController.SetMode("Cutscene")` and one shot: Focus = the slot, Yaw = `face * math.rad(62)`, Distance 19, Height 5, LookHeight 3, Fov 62, Rate 5. The avatar faces the plaza, the shrine fills the back. Back to "Default" on leave. | `SetCutsceneShot` |
| Reduced Motion | No camera change, no shake, no FOV punch, wings still. The meter, the numbers and the sounds still run. | `State.Settings.ReducedMotion` |
| Avatar | Held on its slot, standing. | `lockMove` pattern |
| Wings | Mode "train": lifted and open, a hard downstroke on each flap scaled by the grade, a soft beat every cycle when AFK. | `State.CineWings`, `State.TrainFlapAt`, `State.TrainAmp` |
| Perfect | Wing sound of the tier plus `CoinGain` (its `Climb` raises the pitch along a streak). "+N" in green. | `WingFlap` tiers 1 to 3 at pitch 1.25 / 1.12 / 1.0, `WingJet` tier 4, `WingCrystal` tier 5, `WingFlapBig` tier 6 at 0.86 (the `STYLE` table in `WingMotion`) |
| Good | Wing sound plus `TimingGood` at volume 0.4. "+N" in lime. | |
| Miss | `TimingMiss` at volume 0.4, no wing sound, the wings twitch. | |
| Ring (every 10th flap) | `RingChime`, "RING! +N" in gold at 1.3 times the size, `Impact.Hit(0.35, gold)`. | `client/UI/Impact.luau` |
| NEXT step | `Notify`, `Impact.Hit(0.5, cyan)`. | |
| Meter tick | `TimingTick` at volume 0.2 at the top of the first 8 cycles of a visit and of the 4 cycles after a miss. Silent otherwise. | as `FlightClient.stepTiming` |

All sounds are existing keys. No new asset. `python tools/check_sound_lengths.py` stays green.

## 6. Analytics

Server side only, through `AnalyticsManager`. A visit shorter than 5 s logs nothing, so toggling cannot burn the call budget (120 + 20 per player a minute).

| Event | When | Value |
|---|---|---|
| Economy source `WingPower`, sku `TrainFlap` | every paid flap (batched by `AnalyticsManager`, flushed every 45 s) | Wing Power, with the balance `AddWingPower` returned |
| Economy source `WingPower`, sku `TrainAfk` | every AFK tick (batched) | Wing Power |
| Custom `TrainSeconds` | training ends, visit of 5 s or more | seconds |
| Custom `TrainFlaps` | same, when flaps > 0 | graded flaps |
| Custom `TrainPerfectPct` | same, when flaps >= 5 | 0 to 100 |
| Custom `TrainBestStreak` | same, when flaps > 0 | best streak |
| Custom `TrainUpgrade` | `BuyLevel` of "Training" while training | new level |

Questions these answer: do players tap or sit (TrainFlap against TrainAfk), how long a visit lasts, how hard the timing is (Perfect share, best streak), whether the in-game UPGRADE button is used.

## 7. Balance

### 7.1 Flap pay by skill (Monte Carlo of the rules of 1.3, AFK tick included)

| Player | Perfect / Good / Miss | 15 s visit | 60 s | 10 min |
|---|---|---|---|---|
| Masher (the first tap of a cycle lands at the bottom) | 0 / 0 / 100 | 1.00 | 1.00 | 1.00 |
| Random taps | 12 / 20 / 68 | 1.44 | 1.44 | 1.44 |
| Casual | 25 / 40 / 35 | 1.93 | 1.94 | 1.95 |
| Average | 45 / 40 / 15 | 2.50 | 2.61 | 2.65 |
| Keen | 70 / 25 / 5 | 3.09 | 3.51 | 3.72 |
| Expert | 85 / 14 / 1 | 3.43 | 4.41 | 5.05 |
| Perfect or bot | 100 / 0 / 0 | 3.64 | 4.95 | 5.89 |

Values are multiples of the AFK rate. The hit shares are assumptions, not measured.

Reasoning:

- "Clearly better than AFK": an average player earns 2.5 times AFK from the first visit.
- "AFK still pays": the tick is untouched.
- Skill and time both count: Lift needs 50 flaps, so long visits and clean timing pay most.
- The ceiling is safe: 6 times the rate is +0.78 power steps, at most +3.9 % flight time and +0.09 luck (0.3 point 2). Flight time stops at +25 % however much is trained.
- One number turns the timing game into a plain clicker if the owner wants that: `GoodOffset = 0.5` makes every tap at least Good.

### 7.2 What to change in the sim

`tools/gates/econ_sim.luau`, inside `play`, after `pass` (it calls `pass`):

```lua
	-- Day 14: seconds at the shrine with taps (skill.flapPerfect / flapGood are the hit shares; nil = AFK as before)
	local function trainFor(seconds)
		if skill.flapPerfect == nil then
			pass(seconds, false, true)
			return
		end
		local T = Shop.Training
		local streak = 0
		for _ = 1, math.floor(seconds / T.Period) do
			local x = rng:NextNumber()
			if x < skill.flapPerfect + skill.flapGood then
				streak += 1
				local lift = Shop.TrainLift(streak)
				local pay = (if x < skill.flapPerfect then T.PerfectPay else T.GoodPay) * lift
				if streak % T.RingEvery == 0 then
					pay += T.RingPay * lift
				end
				wp += trainRate() * pay
			else
				streak = 0
			end
			pass(T.Period, false, true)
		end
	end
```

Replace `pass(skill.train, false, true)` in the hub loop with `trainFor(skill.train)`. `tools/playtest_sim.py`, `SKILLS`: add

```python
    "flapper": dict(ring=0.50, pickup=0.40, cloud=0.15, perfect=0.40, miss=0.15, watch=0.8, train=15, flapPerfect=0.45, flapGood=0.40),
    "flapper_keen": dict(ring=0.50, pickup=0.40, cloud=0.15, perfect=0.40, miss=0.15, watch=0.8, train=15, flapPerfect=0.70, flapGood=0.25),
```

The four old skills make no new random call, so their results must come out identical. That is the regression check. `--set "C.Shop.Training.PerfectPay = 3"` tunes the minigame like any other number.

### 7.3 Expected effect on the time to each wing tier

The planner could not run the real sim (it needs Studio). These numbers come from a Python port of `econ_sim.luau` with the config of 2026-12-15, 600 players, 60 minutes, medians. Python's random numbers differ from Roblox's, so read them as estimates. The port is at `C:/Users/kgsat/AppData/Local/Temp/claude/s/756668846217/scratchpad/econ_port.py` (not in the repo, may be cleaned up).

| Simulated player | wings 3 | wings 4 | wings 5 | wings 6 | section 6 | Wing Power at 30 min |
|---|---|---|---|---|---|---|
| Never trains ("average") | 4:37 | 8:23 | 14:22 | 25:42 | 8:50 | 0.86M |
| Trains 15 s after each flight, AFK (today's "trainer") | 5:59 | 11:32 | 19:36 | 34:52 | 12:24 | 1.37M |
| Same, average taps (2.5x) | 5:59 | 11:31 | 19:47 | 34:30 | 12:20 | 2.94M |
| Same, keen taps (3.1x) | 5:59 | 11:29 | 19:33 | 34:32 | 12:20 | 3.54M |
| Same, perfect or bot (3.6x) | 5:57 | 10:58 | 19:37 | 35:11 | 12:19 | 4.13M |
| Trains 60 s after each flight, AFK | 8:09 | 16:36 | 28:48 | 50:44 | 18:12 | 0.59M |
| Same, perfect or bot (4.95x) | 8:08 | 15:12 | 27:33 | 49:20 | 16:47 | 2.65M |

Reading:

- For the 15 s trainer the minigame moves wings 3, 5 and 6 by about 1 %, which is inside the noise. The largest change in the table is wings 4 for perfect taps, 5 % sooner. Wing Power at 30 minutes is 2 to 3 times higher. Luck at 30 minutes rises by about 0.06.
- For a heavy trainer (60 s a flight) with perfect taps, wings 4 come about 8 % sooner and wings 6 about 3 % sooner.
- Nobody who trains catches the player who never trains. That gap exists today (0.3 point 3). It is not made by this plan.

Accept in the real sim: old skills identical; "flapper" within 10 % of "trainer" on every wing tier; no skill reaches wings 6 sooner than "average".

```
python tools/playtest_sim.py 60 30 --skill average --skill trainer --save d14_before        (before step T1)
python tools/playtest_sim.py 60 30 --skill average --skill trainer --skill flapper --skill flapper_keen --save d14_after
```

## 8. Tests

### 8.1 Edit-mode gates (`gate0`)

- Remotes manifest still 15. `Remotes.HubActions.Flap == true`.
- `ShopConfig.Training`: `PerfectOffset < GoodOffset < Period / 2`; ceiling `1 + PerfectPay * LiftMax + RingPay * LiftMax / RingEvery <= 6`; 16 names for 16 ladder values.
- `TrainPhase(1000.5)` gives cycle 1000 and offset 0. `TrainGrade(0.06)` is "Perfect", `TrainGrade(-0.16)` "Good", `TrainGrade(0.17)` "Miss".
- `TrainLift(0) == 1`, `TrainLift(5)` is 1.1, `TrainLift(500) == LiftMax`.
- `NextPowerStep(0)` gives "Flight", 1, 58.49, 0. `NextPowerStep(1e7)` gives "Luck". `NextPowerStep(1e12)` gives nil.
- `compile_check`: 0 errors with the two new client modules.

### 8.2 What a Studio playtest must prove (`python tools/train_probe.py`, new, modelled on `tools/offer_probe.py`)

Set-up: new save, `ServerStorage.TestWing = "3:0:100000"` (wings 3, Wing Power 0, Stardust 100,000), Training level 0. AFK rate 2.2 a second.

| # | Case | Pass when |
|---|---|---|
| 1 | Enter by the prompt, by the offer card's TRAIN and by `HubServer.RunAction(p, "Train", { On = true })` | `Training` true; `TrainRate` 2.2; camera Scriptable; WalkSpeed 0; HUD gui off; TrainingUI on; `LaunchUI.GetPhase() == "Train"`; prompt hidden |
| 2 | `QATrain = "P"` for 10 cycles | 10 answers "Perfect", Streak 1 to 10, `Ring` true on the 10th only; the gains sum to 60 (27.4 seconds of 2.2, floored); `WingPower` rose by 60 plus 20 to 27 of AFK ticks |
| 3 | `QATrain = "G"` | "Good", half the Perfect pay, the streak keeps rising |
| 4 | `QATrain = "M"` | "Miss", Gain 0, Streak 0; `WingPower` still rises by the AFK tick only |
| 5 | `QATrain = "spam"` for 3 s | at most 4 paid flaps; the rest "Too fast" or dropped by the rate limit; `ShadowScore` rises; gain within the ceiling |
| 6 | Forged stamps from a client snippet: `T = now - 5`, `T = now + 10`, `T = 0/0`, `T = "x"`, no payload | "Late", "Late", no answer (the validator drops NaN), "Bad request", "Bad request"; no Wing Power from them |
| 7 | Flap while not training; flap after the server parked the character 60 studs away | "Not training"; no Wing Power; the client leaves within 1.5 s of the park |
| 8 | Train off and on 10 times in 2 s, then "P" | no more than one paid flap a second; streak back at 0 after each toggle |
| 9 | Overdrive: set charge 100, activate, "P" | Gain is 4 times case 2; `TrainRate` 8.8 |
| 10 | `ServerStorage.TestGrantAllPasses = true`, "P" | Gain is 2 times case 2 |
| 11 | UPGRADE with enough Stardust; then with too little | level 1, `TrainRate` 4.4, the next flap pays double; the button is slate and sends nothing |
| 12 | Leave by LEAVE, by X, by the server (park), by respawn | `Training` false; camera Custom; WalkSpeed 28; jump back; HUD gui on; `GuiService.TouchControlsEnabled` true; `LaunchUI` phase "Hidden"; `State.CineWings` nil; prompt back; no "ConstellationTraining" step bound |
| 13 | Launch after training | the launch card shows its own "+15%" readouts and no "FLAWLESS?" sticker from training |
| 14 | Reduced Motion on | camera stays Custom; the meter and the pay still work |
| 15 | Captures on `pc_16x9`, `phone_20x9` and a 16:9 phone | `UIValidate` clean; no two pieces overlap; LEAVE and UPGRADE at least 46 px; text at least 12 px |
| 16 | 60 s of "P" with `PerfStats` | `PerfClientAvgMs` within 0.1 ms of the hub's; server average under 5 ms; console 0 errors |

Also run: `python tools/ship.py --sweep --leak --train`; the fuzz gate with "Flap" in its list (still no gain, player still in game); `python tools/offer_probe.py` with the added wait; the robot for 10 minutes (it never trains, so it must behave as before).

Nobody can check by script: how the timing feels on a real phone, the sound mix at one flap a second, the camera angle.

## 9. Order of work

| # | Step | Files | Minutes | Done when |
|---|---|---|---|---|
| T0 | Baseline sim run (`d14_before`) | - | 5 | saved |
| T1 | Config, `NextPowerStep`, whitelist, gate0 checks | 1, 2, 3, 14 | 25 | `gate0` PASS |
| T2 | Server: `trainRate`, `setTraining`, `Flap`, tick, sku, analytics | 4, 5 | 45 | a server snippet in Play: flaps pay, spam does not (cases 5 to 8 by hand) |
| T3 | `LaunchUI` phase "Train" | 6 | 25 | the bar runs in "Train"; the launch scene looks as before on PC and phone |
| T4 | `TrainingUI`: counter, NEXT bar, LEAVE, upgrade block, floats, hint | 7 | 50 | captures on PC and phone, `UIValidate` clean |
| T5 | `TrainingClient`: enter, leave, hold, HUD off, meter, tap, answers, camera, sounds, `QATrain`; `WingMotion` "train"; the four guards | 8, 9, 10, 11, 12, 13 | 60 | cases 1 to 4 and 12 by hand |
| T6 | Probe, ship step, fuzz list, offer probe wait, sim change and the two sim runs | 14, 15, 16 | 45 | all cases PASS or listed as FAIL; sim accepted |
| T7 | Build log, CONTRACTS, save | 17 | 15 | `ship.py --train --save` all ok |

Total about 4 h 30. Cut line: T1 to T6 are the minimum version. If time runs out, drop in this order: the 16:9 phone capture, the shadow rule (2.2 point 8), the upgrade block (the Shop still sells the ladder), the hint.

Extras, each independent, best first:

| # | Extra | Cost |
|---|---|---|
| E1 | Overdrive in the minigame: a purple "OVERDRIVE!" button at charge 100 (`ActivateOverdrive`), a "x4 1:32" pill while it runs | 20 min |
| E2 | Hover: the body rises with Lift (1.5 to 6 studs) and drops on a Miss. `BodyPose.Apply(rig, BodyPose.Get("ride", rig), 1, { RootMove = Vector3.new(0, h, 0) })` in PreSimulation, `BodyPose.Release` on leave; camera LookHeight follows | 30 min |
| E3 | World effects: an updraft emitter under the avatar whose rate follows the Training level; a floor `FXKit.recipe.ring` on a Perfect; a camera-facing ring, stars and paper on a ring bonus | 30 min |
| E4 | Other players see trainees flap: in `WingMotion.step`, a player whose `Training` attribute is true gets mode "hover" | 10 min |
| E5 | The robot trains: every fifth hub return, 20 s with `QATrain = "P"` in `tools/gates/playtest_bot.luau` | 20 min |
| E6 | Gusts: every 20 to 30 s the next 5 beats pay double ("TAILWIND x2"), from a server seed per visit | 45 min |
| E7 | Tempo: the cycle shortens with the streak. Needs a per-player schedule in every answer | 60 min |
| E8 | Best streak saved and shown on a board at the shrine. Needs a saved key: ask the owner first | 60 min |
| E9 | Hub HUD stays up as in Snipe. Needs the tap catcher under the HUD and a full overlap pass | 90 min |

## 10. New names for `docs/CONTRACTS.md`

- HubAction `Flap { T: number }` and its answer (2.1). `Train` is idempotent.
- Player attribute `TrainRate`.
- `ShopConfig.Training`, `ShopConfig.TrainPhase`, `TrainGrade`, `TrainLift`. `LuckMath.NextPowerStep`.
- `ProfileManager.AddWingPower(player, n, sku?)`, skus `TrainFlap` and `TrainAfk`.
- Client controller `TrainingClient`; `UI/TrainingUI` (`Mount`, `Show`, `SetPower`, `SetRate`, `SetUpgrade`, `Gain`, `Hint`, `Step`).
- `LaunchUI` phase "Train" and `LaunchUI.SetReadouts`.
- `WingMotion` mode "train"; `State.TrainFlapAt` (os.clock of the last beat), `State.TrainAmp` (0 to 1).
- Studio only, on the LocalPlayer: `QATrain`, `QATrainLast`, `QATrainCount`.
- Custom events `TrainSeconds`, `TrainFlaps`, `TrainPerfectPct`, `TrainBestStreak`, `TrainUpgrade`.

## 11. For the owner to decide or judge

- Timing game (planned) or plain tapping. One number switches it: `GoodOffset = 0.5`.
- Hub HUD hidden while training (planned) or visible as in Snipe (extra E9).
- A Miss ends the streak (planned). Softer would be: a Miss halves it.
- The ceiling of 6 times AFK. Wing Power is cheap to give (0.3 point 2), so this can go up without moving wing times.
- Training costs progress today (0.3 point 3). If training should also speed players up, that belongs to the balance pass. One idea for it: ring bonuses pay a few seconds of pen income.
- Monetization check: the 2x Wing Power pass raises luck through Wing Power (0.3 point 14). Decide whether it needs `RandomLuck = true` and the Odds button under GDD 6D.
- By eye and ear, on a real phone: whether the 0.06 s Perfect window feels fair, the sound at one flap a second, the camera angle, LEAVE's size.

## 12. Not verified by the planner

- Nothing was run in Studio. Every layout number, camera number and wing angle is a first value to film and tune.
- The sim numbers of 7.3 come from an offline Python port, not from `tools/playtest_sim.py`.
- The hit shares of 7.1 are assumptions. No player was measured.
- How exact `workspace:GetServerTimeNow()` is on a phone on mobile data. `MaxLag` 0.4 s is a first value; set it from measured pings.
- Where the dais, braziers and banners of the `HubShrine` mesh stand. The slots are on the plaza in front of the platform for that reason. Check the view from each of the 8 slots.
- That the default camera resumes cleanly after the cutscene shot (Cinematics does the same, so it should).
- The `LaunchUI` changes against the Day 14 edits that were in progress while this was written.
- Whether "Snipe For Animals" (web guides) and "Snipe for Baddies" (the owner's video) are one game.

## 13. Sources

- Owner's frames: `References/H_Snipe_UI/B_494.jpg`, `B_564.jpg`, `B_739.jpg`, `grid.jpg`, `sheet_17-04-24.jpg`, `sheet_17-40-02.jpg`; `References/I_Steal_an_Egg/shop_4_speed_double.jpg`, `shop_5_treadmill.jpg`, `NOTES.md`.
- https://allthings.how/snipe-for-animals-guide-how-luck-rolls-and-range-training-work/ (updated 2026-12-02): the avatar locks on and keeps firing, LEAVE, a "2X TRAIN" button, dummies bought at a sign, Range gates areas.
- https://roonby.com/2026/12/03/snipe-for-animals-range-guide-how-to-upgrade-range-and-train-faster/ (2026-12-03): the purple hand x2 button, Range per shot by dummy, the progress bar to the next area.
- https://allthings.how/steal-an-egg-how-to-get-speed-quickly/ (updated 2026-08-20): stand on the treadmill, Speed rises by itself, upgrades raise the rate, Trails multiply it.
- A guide to the timing bar of "Kick a Lucky Block" came up in search but its page returned 404. Not read, not used.
- `Workspace:GetServerTimeNow` and the rule "a client time stamp is context, never proof": `.claude/skills/roblox-networking/references/full.md` section 3a, which cites https://create.roblox.com/docs/reference/engine/classes/Workspace#GetServerTimeNow.
- Code read: `docs/Constellation_GDD.md`, `docs/CONTRACTS.md`, `docs/DAY12_PLAN.md`, `docs/DAY11_ROADBLOCKS.md`, `src/shared/Config/{ShopConfig,WingsConfig,ZonesConfig,EventsConfig,PetsConfig,WorldConfig}.luau`, `src/shared/{Remotes,LuckMath,SpawnPlan}.luau`, `src/server/Systems/HubServer.luau`, `src/server/Core/{RemoteValidator,ProfileManager,AnalyticsManager}.luau`, `src/client/UI/{LaunchUI,ScreenKit,WorldBillboards,OfferCard,Currency,PromptUI}.luau`, `src/client/{HUDController,FlightClient,CameraController,Cinematics,ClientState,AudioController}.luau`, `src/client/Flight/{WingMotion,BodyPose,FXKit,HubAmbience}.luau`, `src/shared/UI/UITheme.luau`, `tools/playtest_sim.py`, `tools/gates/{econ_sim,gate0,fuzz_remotes}.luau`, `tools/{ship,offer_probe}.py`.
