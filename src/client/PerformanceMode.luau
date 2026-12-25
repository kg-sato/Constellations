--!strict
-- PerformanceMode (2026-12-24, owner: "add a low quality mode for mobile players or a performance mode"): what the setting
-- LowEffects ("Performance Mode") takes away on this device, at once and both ways. From here:
--   no shadows (LightingFx.Shadows), no bloom, no sun rays, no blur behind a window; half the particles of every burst and a
--   third of their shared budget (FXKit.SetLow); worlds and endless loops in windows stand (UITheme.setStill); emitters that
--   run all the time throw about a third; the flight's lamps and the rings' glow shells are off; of the flight's scenery only
--   what looks big from where the camera is.
-- The rest reads the setting itself: other players' pets (PetVisualController), a film's blur and focus (Cine/Film,
-- Pets/WakeReveal) and all that asks FXKit.calm.
-- A phone or tablet that draws under 40 frames a second for ten seconds of plain play in the hub gets it by itself, once;
-- after the player's own touch (PerfBy = "Player") never again. tools/performance_mode.py measures all of it.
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
local function dark(): boolean
	return false
end
local function unseen(): number
	return 1
end

-- the player walks about in the hub: no film, window, training or intro
local function plainHub(): boolean
	local State, lp = ctx.State, Players.LocalPlayer
	local gui = lp:FindFirstChildOfClass("PlayerGui")
	local loading = gui and gui:FindFirstChild("LoadingScreen")
	return State.FlightState == "Hub" and (lp:GetAttribute("ActiveState") or "Hub") == "Hub" and State.CineBusy == nil
		and lp:GetAttribute("FilmName") == nil and lp:GetAttribute("FilmShot") == nil and (lp:GetAttribute("CineState") or "") == ""
		and lp:GetAttribute("Training") ~= true and lp:GetAttribute("UIModalOpen") ~= true and lp:GetAttribute("IntroPending") ~= true
		and not (loading and loading:FindFirstChild("Root"))
end

-- the flight's scenery ---------------------------------------------------------------------------------------------------
local REACH, NEAREST = 8, 200 -- a piece is drawn up to 8 times its own length away, and always within 200 studs
local FADE = 0.5 -- seconds a piece takes to appear
type Piece = { part: BasePart, at: Vector3, reach: number, hid: boolean, i: number }
local pieces: { Piece } = {}
local pieceOf: { [Instance]: Piece } = {}
local coming: { [Piece]: number } = {} -- what fades in, and how much of it is still missing
local turn, lastEye = 0, Vector3.zero

-- where the picture is taken from; nil while a reveal or a film in the hub plays: they hide scenery of their own
local function eyeNow(): Vector3?
	local cam, state = workspace.CurrentCamera, ctx.State.FlightState
	return if not cam or state == "Revealing" or (state == "Hub" and not plainHub()) then nil else cam.CFrame.Position
end

local function see(p: Piece, eye: Vector3, cut: boolean)
	if (p.at - eye).Magnitude > p.reach * (if p.hid then 1 else 1.1) then
		if p.part.LocalTransparencyModifier < 0.01 then -- (else a scene has it)
			p.part.LocalTransparencyModifier, p.hid = 1, true
		end
	elseif p.hid then
		p.hid = false
		if cut then
			p.part.LocalTransparencyModifier = 0
		else
			coming[p] = 1
		end
	end
end

local function stepPieces(dt: number)
	for p, u in coming do
		u = math.max(0, u - dt / FADE)
		p.part.LocalTransparencyModifier, coming[p] = u, if u > 0 then u else nil
	end
	local n, eye = #pieces, eyeNow()
	if n == 0 or not eye then
		return
	end
	local cut = (eye - lastEye).Magnitude > 100
	lastEye = eye
	for _ = 1, if cut then n else math.ceil(n * math.min(1, dt * 2)) do -- every piece twice a second
		turn = turn % n + 1
		see(pieces[turn], eye, cut)
	end
end

-- everything in the world, as it comes and goes ---------------------------------------------------------------------------
local function take(inst: Instance)
	if held[inst] or pieceOf[inst] then
		return
	elseif inst:IsA("ParticleEmitter") then
		hold(inst, "Rate", fewer)
	elseif inst:IsA("BasePart") then
		if inst.Name == "GlowShell" or inst:FindFirstAncestor("GroundPlants") then
			hold(inst, "LocalTransparencyModifier", unseen)
		elseif inst:FindFirstAncestor("FloatingDecor") then
			local s, eye = inst.Size, eyeNow()
			local p: Piece = { part = inst, at = inst.Position, reach = math.max(NEAREST, REACH * math.max(s.X, s.Y, s.Z)), hid = false, i = #pieces + 1 }
			pieces[p.i], pieceOf[inst] = p, p
			if eye then
				see(p, eye, true)
			end
		end
	elseif inst:IsA("Light") and (inst:FindFirstAncestor("SkyCorridor") or inst:FindFirstAncestor("ClientCorridorVFX")) then
		hold(inst, "Enabled", dark)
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
		if p.hid or coming[p] then
			p.part.LocalTransparencyModifier, coming[p] = 0, nil
		end
	end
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

local function apply(low: boolean)
	if low == on then
		return
	end
	on = low
	FXKit.SetLow(low)
	LightingFx.Shadows(not low)
	UITheme.setStill(low)
	for _, name in { "ConstellationBloom", "ConstellationSunRays", "ModalBlur" } do
		local e = Lighting:FindFirstChild(name)
		if e and e:IsA("PostEffect") then
			e.Enabled = not low
		end
	end
	watch()
end

-- by itself ---------------------------------------------------------------------------------------------------------------
local WAIT, SPAN, SLOW = 20, 10, 1 / 40 -- seconds of plain play first; seconds measured; a frame longer than this is slow

local function watchFrames(allSlow: boolean?)
	local State = ctx.State
	local age, t, n, slow = 0, 0, 0, 0
	local conn: RBXScriptConnection
	conn = RunService.Heartbeat:Connect(function(dt: number)
		local s = State.Settings
		if not State.Profile.Settings then
			return -- the player's own choice is not here yet
		elseif s.LowEffects or s.PerfBy == "Player" then
			conn:Disconnect()
			return
		elseif not plainHub() then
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
		if slow * 2 > n then -- the median frame, not one hitch
			s.LowEffects, s.PerfBy = true, "Auto"
			State.Signals.SettingsChanged:Fire(s)
			ctx.Remotes.Get("HubAction"):FireServer("SetSettings", { LowEffects = true, PerfBy = "Auto" })
			State.Toast("Info", { Text = "Performance Mode on. Change it in Settings.", Life = 6 }) -- 44 letters at most (Shared/UI/Sculpt)
		end
		t, n, slow = 0, 0, 0
	end)
end

function M.Init(c: any)
	ctx = c
	c.State.Signals.SettingsChanged:Connect(function(s: any)
		apply(s.LowEffects == true)
	end)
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
