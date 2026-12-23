# Wind Tunnel Implementation Plan

> **For agentic workers:** two workers build this at the same time: **tunnel-art** does Task 1, **tunnel-code** does Tasks 2 to 8 in order. Steps use checkbox (`- [ ]`) syntax for tracking. No commits: the coordinator commits.

**Goal:** Training becomes a small flight on the spot in a wind tunnel, and the three wing upgrades become gates the player flies through.

**Architecture:** The real character stays held on its spot at the pen, so the server and the other players see training as today. A copy of it (`Cine/FlightDouble`) flies in a set of its own far from the map. A pure rules module decides what comes and what counts, `Flight/WindTunnel` shows it, `UI/TunnelUI` is the screen, `TrainingClient` joins them to the remotes that exist already.

**Tech Stack:** Luau (Roblox), headless Blender 4.3.2 for the models, `python tools/ship.py` and probes in Studio under `tools/studio_lock.py`.

**Spec:** `docs/superpowers/specs/2026-12-22-wind-tunnel-training-design.md`

## Global Constraints
- The server code of `Train`, `Flap` and `WorkshopBuy`, `ShopConfig.Training`, `WorkshopConfig` costs and caps do not change. gate0's training rows stay as they are, except a check of the sign's wording in Task 6.
- A caught feather is one `HubAction "Flap"`, sent at most `FlapRate` (3) a second. Standing still sends nothing: the server pays the AFK rate by itself.
- Everything is blocky, solid and closed from every side, in the style of the game's block clouds. No thin or open models, no flat backgrounds.
- No text beyond: Wing Power, "+N", prices, levels, LEAVE, the two gust banners that exist today. No tutorial arrows, no names of winds.
- UI pieces enter by moving, not by scaling; buttons blend top to bottom (`Kit`), popups above the borders. Music never gets quieter.
- Reduced Motion: no camera swing, no shake, no turning rings.
- At most 160 moving parts, pooled for the session, no instance created per frame, `workspace:BulkMoveTo` for the scrolling.
- Phone first: one thumb, everything readable at 812 x 375, nothing under the notch or the leave button.

## Review Focus
- The answer to a purchase never comes (lag, kick): slow motion ends after 2 s, the flight goes on, nothing is shown as bought.
- The character dies, respawns or is moved off its spot in any phase (way in, flying, gates, film, way out): camera, HUD, walking and the avatar come back.
- A window is opened over the tunnel (gift, shop from the island): items stop, no hit counts, the flight goes on when it closes.
- The thumb lifts and lands elsewhere: the avatar does not jump there, only the drag moves it.
- Equipped wings change or arrive late while flying (`ConstellationWings` replaced): the copy wears the new pair, never none.

---

### Task 1 (tunnel-art): the models
**Files:** Create `tools/art/wind_tunnel.py`, `tools/wind_tunnel_swap.py`, `assets/models/WindTunnel/`. Read first: `tools/art/filmkit.py`, `tools/art/film_sets.py` (head), `tools/film_sets_swap.py`, `tools/art/storm_blocks.py`, `tools/art/film_clouds.py`.

**Interfaces, produces:** `ReplicatedStorage.Assets.WindTunnel.<Model>`, WorldPivot = the origin named here, parts `<Model>` painted, `<Model>_Tint`, `<Model>_Tint2` near white (the game colours them), `<Model>_Glow` Neon. The tunnel runs along Z, the player looks to -Z.

| Model | Size (studs) and origin | Tris |
|---|---|---|
| `RingA` big round cloud heaps in a wreath, `RingB` heavy wind-machine frame with vanes, `RingC` crystals and stars in a frame | open inside to radius 28, outside at most 42, at most 14 deep; origin the middle | 3500 each |
| `FanHouse`, `FanBlades` a giant toy propeller at the tunnel's end | radius 40, faces +Z; blades turn about Z through the origin | 5000 together |
| `GateFrame` one arch with a sign board over it, stands beside its two sisters without a gap | opening 14 wide x 24 high, 17 wide in all; origin the middle of the opening | 2500 |
| `GateDoorL`, `GateDoorR` block shutters that slide in from the sides, `GateLock` a fat padlock | together they fill the opening; origin = that of the frame when shut | 1500 together |
| `CrestSize` a pair of wings, `CrestSpeed` a lightning arrow, `CrestGlide` a big soft feather on a swirl | 9 wide, stands on the sign board; origin its foot | 1200 each |
| `Feather` a fat golden feather | 3.6 long, tip to +Y; origin the middle | 500 |
| `StormPuff` a grumpy dark storm cloud with a face and bolts | 12 wide, 8 high, face to +Z; origin the middle | 2500 |

- [ ] Write the build script; render every model from the front, side, back and the player's own view; fix what is thin, open, overlapping in one plane or hard to read at 200 studs.
- [ ] Compare a rendered picture of the whole tunnel (six rings, fan, three gates, feathers, two storm puffs) with the sketch `qa/canvas/9-training/v7-1-wind-tunnel.html` and with the films' clouds: same family, better made than the sketch.
- [ ] Upload and build the folder with `python tools/studio_lock.py tunnel-art -- python tools/wind_tunnel_swap.py`; log every id in `assets/uploads.json`. Expected: `OK` and all 14 names.
- [ ] Put the picture on the board as `qa/canvas/9-training/v8-tunnel-models.jpg` with its `.json`.

### Task 2 (tunnel-code): the rules
**Files:** Create `src/client/Flight/TunnelRules.luau` (pure: no services, no instances), `tools/gates/tunnel_test.luau` (run as `tools/gates/film_test.luau` is).

**Interfaces, produces:**
- `Rules.WIND = { 95, 118, 141, 164, 187, 210 }` studs a second by gear; `Rules.REACH = 17`, `Rules.RISE = 11` how far the avatar goes sideways and up.
- `Rules.New(first: boolean, seed: number) -> Run` with `Run.Gear, Run.Queue, Run.Gauge, Run.Idle`
- `Rules.Next(run) -> { Seconds: number, Feathers: { { T, X, Y } }, Storms: { { T, X, Y } } }` one phrase: a string of 8 to 10 feathers 0.26 to 0.3 s apart on a line, wave, spiral or zigzag
- `Rules.Catch(run)`, `Rules.Hit(run)`, `Rules.Touch(run, now)` (any input), `Rules.Due(run, now) -> boolean` (send one Flap now), `Rules.Answer(run, ok, info)` (the server's Flap answer)
- `Rules.Caught(dx, dy, sizeLevel) -> boolean`, `Rules.Struck(dx, dy) -> boolean`
- `Rules.Offer(levels, tier, power) -> { { Stat, Level, Cost, State = "open" | "poor" | "tier" | "done" } }?`, `Rules.Gate(x) -> 1 | 2 | 3`

- [ ] Write the test with these assertions:
```lua
local r = Rules.New(true, 7)
for _ = 1, 9 do -- the first 20 s of a first visit
	assert(#Rules.Next(r).Storms == 0)
end
local s = Rules.New(false, 7)
for _ = 1, 400 do
	local p = Rules.Next(s)
	assert(#p.Feathers >= 8 and #p.Feathers <= 10)
	assert(#p.Storms <= (if s.Gear <= 2 then 2 else 4))
	for _, c in p.Storms do for _, f in p.Feathers do -- who follows the feathers is never hit
		assert(math.abs(c.T - f.T) > 0.5 or math.sqrt((c.X - f.X) ^ 2 + (c.Y - f.Y) ^ 2) >= 8)
	end end
	for _, i in p.Feathers do assert(math.abs(i.X) <= Rules.REACH and math.abs(i.Y) <= Rules.RISE) end
	s.Gear = s.Gear % 6 + 1
end
local q = Rules.New(false, 1); Rules.Touch(q, 0)
for _ = 1, 40 do Rules.Catch(q) end
assert(q.Queue == 12)
local sent = 0
for i = 0, 300 do if Rules.Due(q, i / 100) then sent += 1 end end
assert(sent <= 10) -- 3 a second over 3 s, and the first
q.Gear = 1; Rules.Hit(q); assert(q.Gear == 1 and q.Queue == 0)
Rules.Answer(q, true, { Gauge = 0, Mega = true }); assert(q.Gear == 2)
q.Gear = 6; Rules.Answer(q, true, { Gauge = 0, Mega = true }); assert(q.Gear == 6)
Rules.Due(q, 100); assert(q.Idle) -- no input for 8 s
Rules.Touch(q, 100.1); assert(not q.Idle)
assert(Rules.Caught(4.6, 0, 0) and not Rules.Caught(4.8, 0, 0) and Rules.Caught(6.1, 0, 12))
assert(Rules.Struck(4, 0) and not Rules.Struck(4.2, 0))
assert(Rules.Offer({ WingSize = 0, TopSpeed = 0, Glide = 0 }, 1, 129) == nil)
local o = Rules.Offer({ WingSize = 1, TopSpeed = 0, Glide = 0 }, 1, 130)
assert(o[1].State == "tier" and o[2].State == "open" and o[2].Cost == 130)
assert(Rules.Gate(-9) == 1 and Rules.Gate(0) == 2 and Rules.Gate(9) == 3)
```
- [ ] Run it: fails (no module). Write the module. Run it: passes.

### Task 3: the world
**Files:** Create `src/client/Flight/WindTunnel.luau`.

**Interfaces, consumes:** Task 2; Task 1's folder (until it is in the place, stand-ins of plain blocks at the same sizes); `FlightDouble.Take()`, `D.Put(cf, lens)`, `D.Body(dt)`, `D.Swap()`; `CameraController.SetCutsceneShot({ ..., Drive = fn() -> CFrame, fov })` as `Cine/Sets` uses it; `FXKit`.
**Produces:** `WindTunnel.Open(o)` with `o = { Run, SizeLevel, Calm, OnCatch(at), OnHit(), OnGate(offer) }`, `Step(dt, aimX, aimY)`, `Gust(jackpot)`, `Offer(list)`, `Bought(stat, level)`, `Refused()`, `Pause(on)`, `Close()`, `Middle() -> Vector2` (the avatar on screen), `Load()` (preload).

- [ ] The set stands at a free place of its own (check `SLOTS` in `Cine/Sets.luau` and the reveal's); rings every 34 studs over 480, the fan behind them; six skies out of `Cine/Sets` SKIES with a light and ring colours of their own, changed behind the gust's burst.
- [ ] The avatar lies in the game's own flying pose, banks into its turns, beats its wings harder with the gear; camera behind it at `(0.55 x, 0.6 y + 5, 21)`, looking at `(0.75 x, 0.7 y + 1.5, -30)`, fov 70 rising to 82 with the gear.
- [ ] Items: feathers turn slowly and swoop in from 7 studs; storm puffs swell and lean toward the player's side but never move into the string; a hit throws the avatar back 6 studs with one roll, loose feathers fly off, one gear down.
- [ ] Gates: they come once `Offer` was called, across the whole tunnel, shutters closed on every gate that is not `open`; 0.35 s before the crossing `OnGate(offer)` is called; time runs at 0.25 until `Bought`, `Refused` or 2 s; `Bought` = 1.75 s: the camera swings to the front quarter, the wings grow (Size), streaks race along them (Speed) or the body floats up on spread wings (Glide), the level stands beside them in `Sculpt` letters; a shut gate gives a soft bump of cloud blocks.
- [ ] `Close()` leaves no part, connection, light or sky behind: count `workspace:GetDescendants()` before the first and after the tenth visit, the same number.

### Task 4: the screen
**Files:** Create `src/client/UI/TunnelUI.luau`; delete `src/client/UI/TrainingUI.luau` when Task 5 no longer needs it.
**Produces:** `Mount(gui, { Leave, Upgrade })`, `Show(on)`, `Power(n)`, `Bar(gauge, queue, need)`, `Stats(offerOrLevels)`, `Gain(pay, at)`, `Burst(jackpot, pay)`, `Hint(on)`, and TrainingUI's upgrade card (`SetUpgrade`) as it is.

- [ ] Wing Power on top; three tiles on the left (icon, level, a fill toward the price, a glow when it can be paid); the bar of 15 feathers at the foot; LEAVE; the first visit's hand (`qte_hand`) that drags left and right until the player steers. Look it over at 1280x720 and 812x375 against `References/` TSR and the shop.

### Task 5: joining it up
**Files:** Modify `src/client/TrainingClient.luau` (`enter`, `leave`, `step`, `onResult`, `rig.hang`), `src/client/HUDController.luau` (columns hidden while `Training`, the dynamic island stays).

- [ ] Way in: the ring as today, the wind lifts the avatar off the ground beside the bar (first visit 2.5 s to the tunnel, later 0.8 s, `FilmSpeed.Rate()` counts), `CloudCover.Close`, the set, `CloudCover.Open`. Way out the same way back.
- [ ] Steering: `ControlModule:GetMoveVector`, arrows, gamepad stick (`SteerSpeed`, `InvertY`) move the aim; a drag moves it by the drag's way; a mouse moves it to the pointer. `UIModalOpen` freezes the flight.
- [ ] `Flap` goes out when `Rules.Due`; the answers feed `Rules.Answer`, `TunnelUI` and `WindTunnel.Gust`. When a bar is full and `Rules.Offer` is not nil, the gates come.
- [ ] Other trainees float on a column of wind at their bar, wings beating, instead of hanging.
- [ ] `QATrain = "auto"` steers itself along the feathers and through the first open gate; `QATunnelGate` = a stat names the gate.

### Task 6: upgrades and films
**Files:** Modify `src/client/TrainingClient.luau`, `src/client/Cine/WorkshopBeat.luau`, `src/client/UI/WorldBillboards.luau:390` ("/ FEATHER").

- [ ] `OnGate` sends `WorkshopBuy { Stat }`; the server's yes calls `Bought`, its no `Refused` and closes the gate.
- [ ] A stat's level 1: cloud, the tunnel pauses, `WorkshopFilm` whole, cloud, the tunnel goes on. A buy that lifts the pen to its next look plays that film on the way out (`State.WorkshopHold` keeps the old look until then).

### Task 7: the probe
**Files:** Create `tools/tunnel_shots.py` in place of `tools/train_shots.py`; update `tools/workshop_e2e.py` and `tools/offer_probe.py` where they use the FLAP button.

- [ ] It runs on PC and phone with real input: way in, 30 s of flying, a storm hit, a gust, all three gates, a shut gate, 10 s of standing still, a window opened and closed, leaving, dying while flying, ten visits. Every check prints PASS or FAIL with its numbers.
- [ ] Pay: 60 s of `auto` at gear 6 against `ShopConfig.TrainCeiling()`: at most 6 x the AFK rate, at least 80 % of today's 3 flaps a second.
- [ ] A clip of a whole visit for the board: `qa/canvas/9-training/v9-wind-tunnel-pc.mp4` and `-phone.mp4` with `.json`.

### Task 8: hand-over
- [ ] `python tools/ship.py Training Tunnel WorkshopBeat HUDController WorldBillboards --ui` is green; the log of a visit has no errors or warnings; report changed files, what was checked and what was not.
