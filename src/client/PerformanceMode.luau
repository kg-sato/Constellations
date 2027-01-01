--!strict
-- PerformanceMode (2026-12-24, owner: "add a low quality mode for mobile players or a performance mode"; 2026-12-25: "Rework
-- performance mode to still include important sections and animations and just scale down on some of the backgrounds and
-- assets"): what the setting LowEffects ("Performance Mode") does on this device, at once and both ways.
--   STAYS   every section's own look (its walls, floor, gates, landmarks, the things that frame the way, its sky, weather and
--           lamps); rings, pickups and obstacles with their glow; all motion of the player, his wings and every pet; reveals and
--           films with their action, shake and camera; cards, buttons, rewards and the worlds behind them; every sound.
--   LESS    here: the small things between the landmarks and the plants on the lawn (REACH: near ones only, they fade),
--           particles that are thrown all the time (fewer), every second far cloud and the inner of a ring's two glow shells
--           (the attribute Extra). FXKit.SetLow: half the particles of a burst, half their shared budget. Elsewhere, by the
--           setting itself: rarity worlds and the Sky Tree take fewer steps (UITheme.Motion.low); far players' and far pens' pets
--           too, a far crowded pen shows its first four, 8 mutation outlines (PetVisualController); rarity marks end nearer (TierAura);
--           feathers and small wing acts of one other player, not three (WingMotion).
--   GOES    shadows (LightingFx.Shadows), bloom, sun rays, every blur and lens focus (here, ScreenManager, Cine/Film, Pets/WakeReveal,
--           Pets/AllOfThem): each is drawn over the whole picture again.
-- Reduce Shakes is the other switch (FXKit.calm): nothing here stops a motion.
-- A phone or tablet that draws under 40 frames a second for six seconds of plain play in the hub or in a flight gets it by itself, once, and
-- always in the hub, so that nothing changes before his eyes in a flight (2027-01-01; until then only the hub counted, half a minute of it);
-- after the player's own touch (PerfBy = "Player") never again. tools/performance_mode.py measures all of it,
-- tools/performance_scenery.py plays the scenery's rule offline.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Flight = (script.Parent :: Instance):WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit") :: ModuleScript) :: any
local LightingFx = require(Flight:WaitForChild("LightingFx") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}
local ctx: any = nil
local on = false

-- one property held down while the game's scripts go on writing it: what they want is kept, and comes back in drop --------
type Hold = { prop: string, want: any, conn: RBXScriptConnection }
local held: { [Instance]: Hold } = {}

local function hold(inst: any, prop: string, less: (any, any) -> any)
	local h: any = { prop = prop, want = inst[prop] }
	local mine, low = false, nil :: any
	local function put()
		mine = true
		inst[prop] = less(h.want, inst)
		low, mine = inst[prop], false -- read back: the engine rounds
	end
	h.conn = inst:GetPropertyChangedSignal(prop):Connect(function()
		local now = inst[prop]
		if not mine and now ~= low then
			h.want = now
			put()
		end
	end)
	held[inst] = h
	put()
end

local function fewer(rate: number, e: ParticleEmitter): number -- a small crowd keeps its look, of a big one a third stays
	local alive = rate * (e.Lifetime.Min + e.Lifetime.Max) / 2
	return if alive > 6 then rate * (6 + 0.35 * (alive - 6)) / alive else rate
end
local function unseen(): number
	return 1
end

-- the player walks about in the hub, or flies (state = "Flying"): no film, window, training or intro
local function plain(state: string): boolean
	local State, lp = ctx.State, Players.LocalPlayer
	local gui = lp:FindFirstChildOfClass("PlayerGui")
	local loading = gui and gui:FindFirstChild("LoadingScreen")
	return State.FlightState == state and (lp:GetAttribute("ActiveState") or "Hub") == state and State.CineBusy == nil
		and lp:GetAttribute("FilmName") == nil and lp:GetAttribute("FilmShot") == nil and (lp:GetAttribute("CineState") or "") == ""
		and lp:GetAttribute("Training") ~= true and lp:GetAttribute("UIModalOpen") ~= true and lp:GetAttribute("IntroPending") ~= true
		and not (loading and loading:FindFirstChild("Root"))
end

-- the flight's scenery ---------------------------------------------------------------------------------------------------
local REACH = 14 -- a thing is drawn up to 14 times its own length away: 4 degrees of the picture
local LANDMARK = 50 -- studs: a thing this long is always there
local GLIMPSE = 0.6 -- what the wings would pass within so many seconds of coming into reach is not drawn at all: it would only pop
local FADE, LOOKS = 0.5, 6 -- seconds a thing takes to come or go; how often a second each is looked at
local WHOLE = { "Beat", "SectionWalls", "SectionFloor" } -- (WorldBuilder/Corridor) what makes a section: always there
type Piece = { part: BasePart, at: Vector3, thing: { reach: number }, hid: boolean, i: number }
local pieces: { Piece } = {}
local pieceOf: { [Instance]: Piece } = {}
local thingOf: { [Instance]: { reach: number } } = setmetatable({}, { __mode = "k" }) :: any -- parts of one model come and go together
local fading: { [Piece]: number } = {} -- how much of it is gone
local turn, lastEye = 0, Vector3.zero

-- where the picture is taken from; nil while a reveal or a film in the hub plays: they hide scenery of their own
local function eyeNow(): Vector3?
	local cam, state = workspace.CurrentCamera, ctx.State.FlightState
	return if not cam or state == "Revealing" or (state == "Hub" and not plain("Hub")) then nil else cam.CFrame.Position
end

local function small(inst: Instance): boolean
	if not inst:FindFirstAncestor("FloatingDecor") then
		return inst:FindFirstAncestor("GroundPlants") ~= nil
	end
	for _, name in WHOLE do
		if inst:FindFirstAncestor(name) then
			return false
		end
	end
	return true
end

local function see(p: Piece, eye: Vector3, speed: number, cut: boolean)
	local reach = p.thing.reach
	local away = reach < GLIMPSE * speed or (p.at - eye).Magnitude > reach * (if p.hid then 1 else 1.1)
	if away == p.hid or (away and not fading[p] and p.part.LocalTransparencyModifier > 0.01) then -- (a scene has it)
		return
	end
	p.hid = away
	if cut then
		p.part.LocalTransparencyModifier, fading[p] = if away then 1 else 0, nil
	else
		fading[p] = fading[p] or (if away then 0 else 1)
	end
end

local function stepPieces(dt: number)
	for p, u in fading do
		u = math.clamp(u + (if p.hid then dt else -dt) / FADE, 0, 1)
		p.part.LocalTransparencyModifier, fading[p] = u, if u == (if p.hid then 1 else 0) then nil else u
	end
	local n, eye, run = #pieces, eyeNow(), ctx.State.Run
	if n == 0 or not eye or (run and run.WarpTo) then -- (the warp launch would be a cut in every frame: once, where it ends)
		return
	end
	local cut = (eye - lastEye).Magnitude > 100
	lastEye = eye
	for _ = 1, if cut then n else math.ceil(n * math.min(1, dt * LOOKS)) do
		turn = turn % n + 1
		see(pieces[turn], eye, if run then run.MaxSpeed else 0, cut)
	end
end

-- everything in the world, as it comes and goes ---------------------------------------------------------------------------
local function take(inst: Instance)
	if held[inst] or pieceOf[inst] then
		return
	elseif inst:IsA("ParticleEmitter") then
		hold(inst, "Rate", fewer)
	elseif inst:IsA("BasePart") then
		if inst:GetAttribute("Extra") then
			hold(inst, "LocalTransparencyModifier", unseen)
		elseif small(inst) then
			local s, eye, model, run = inst.Size, eyeNow(), inst.Parent :: Instance, ctx.State.Run
			local long, thing = math.max(s.X, s.Y, s.Z), thingOf[model] or { reach = 0 }
			thingOf[model], thing.reach = thing, math.max(thing.reach, if long < LANDMARK then REACH * long else math.huge)
			local p: Piece = { part = inst, at = inst.Position, thing = thing, hid = false, i = #pieces + 1 }
			pieces[p.i], pieceOf[inst] = p, p
			if eye then
				see(p, eye, if run then run.MaxSpeed else 0, true)
			end
		end
	end
end

local function drop(inst: Instance)
	local h, p = held[inst], pieceOf[inst]
	if h then
		held[inst] = nil
		h.conn:Disconnect();
		(inst :: any)[h.prop] = h.want
	elseif p then
		local other = pieces[#pieces]
		pieces[p.i], other.i = other, p.i
		pieces[#pieces], pieceOf[inst] = nil, nil
		if p.hid or fading[p] then
			p.part.LocalTransparencyModifier, fading[p] = 0, nil
		end
	end
end

-- Flight/HubAmbience asks before it shows something again that it had hidden
function M.Holds(inst: Instance): boolean
	local p = pieceOf[inst]
	return p ~= nil and p.hid
end

-- the switch --------------------------------------------------------------------------------------------------------------
local conns: { RBXScriptConnection } = {}
local round = 0

local function watch()
	round += 1
	for _, c in conns do
		c:Disconnect()
	end
	table.clear(conns)
	if not on then
		for inst in held do
			drop(inst)
		end
		for inst in pieceOf do
			drop(inst)
		end
		return
	end
	table.insert(conns, workspace.DescendantAdded:Connect(take))
	table.insert(conns, workspace.DescendantRemoving:Connect(drop))
	table.insert(conns, RunService.Heartbeat:Connect(ctx.PerfStats.Wrap("PerformanceMode", stepPieces)))
	local mine = round
	task.spawn(function()
		for i, d in workspace:GetDescendants() do
			if i % 2000 == 0 then
				task.wait()
				if mine ~= round then
					return
				end
			end
			if d:IsDescendantOf(workspace) then
				take(d)
			end
		end
	end)
end

local function effects() -- a phone never has the sun's rays: a pass over the whole picture for a faint shine
	for _, name in { "ConstellationBloom", "ConstellationSunRays", "ModalBlur" } do
		local e = Lighting:FindFirstChild(name)
		if e and e:IsA("PostEffect") then
			e.Enabled = not on and not (FXKit.Phone and name == "ConstellationSunRays")
		end
	end
end

local function apply(low: boolean)
	if low == on then
		return
	end
	on = low
	FXKit.SetLow(low)
	LightingFx.Shadows(not low)
	UITheme.setLow(low)
	effects()
	watch()
end

-- by itself ---------------------------------------------------------------------------------------------------------------
local WAIT, SPAN, SLOW = 8, 6, 1 / 40 -- seconds of plain play first; seconds measured; a frame longer than this is slow

local function watchFrames(allSlow: boolean?)
	local State = ctx.State
	local age, t, n, slow, due = 0, 0, 0, 0, false
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		local s = State.Settings
		if not State.Profile.Settings then
			return -- the player's own choice is not here yet
		elseif s.LowEffects or s.PerfBy == "Player" then
			conn:Disconnect()
			return
		end
		local hub = plain("Hub")
		if hub and due then
			s.LowEffects, s.PerfBy = true, "Auto"
			State.Signals.SettingsChanged:Fire(s)
			ctx.Remotes.Get("HubAction"):FireServer("SetSettings", { LowEffects = true, PerfBy = "Auto" })
			State.Toast("Info", { Text = "Performance Mode on. Change it in Settings.", Life = 6 }) -- 44 letters at most (Shared/UI/Sculpt)
			return
		elseif due or not (hub or plain("Flying")) then
			return
		elseif age < WAIT then
			age += math.min(dt, 0.25)
			return
		end
		t, n = t + math.min(dt, 0.25), n + 1 -- (a phone that comes back from its pocket has one frame of minutes)
		if dt > SLOW or allSlow then
			slow += 1
		end
		if t < SPAN then
			return
		end
		due = slow * 2 > n -- the median frame, not one hitch
		t, n, slow = 0, 0, 0
	end)
end

function M.Init(c: any)
	ctx = c
	c.State.Signals.SettingsChanged:Connect(function(s: any)
		apply(s.LowEffects == true)
	end)
	effects()
	apply(c.State.Settings.LowEffects == true)
end

function M.Start()
	if RunService:IsStudio() then -- never by itself here; the attribute QAPerfAuto plays a phone whose every frame is slow
		Players.LocalPlayer:GetAttributeChangedSignal("QAPerfAuto"):Once(function()
			FXKit.Phone = true
			watchFrames(true)
		end)
	elseif FXKit.Phone then
		watchFrames()
	end
end

return M
