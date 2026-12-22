--!nonstrict
-- TrainingClient (Day 14): Flap Training (docs/DAY14_TRAINING_PLAN.md for the first design). It opens when the player's
-- Training attribute turns true and closes when it turns false. Every pen has a training station in front of it
-- (WorldBuilder/Plots; every position comes from WorldConfig.Train); the owner steps into its ring (or the offer card's
-- TRAIN / the Wing Shop teleport them there) and this module sends Train { On = true }. The trainee hangs from the
-- station's bar, the camera looks at them from the plaza and the hub HUD stays on.
-- Day 19, "Gust Rush" (owner: "Remake the training mechanic to be more cool and animated. Make it more rewarding
-- instead of a skill bar"): no timing bar and no grades. The player flaps with the FLAP button, a tap or click
-- anywhere, Space or gamepad A, and holding repeats at the top rate (ShopConfig.Training.FlapRate), so nobody has to
-- mash. A flap sends HubAction "Flap" with no payload: the server spaces the paid flaps on its own clock, counts the row
-- (the Lift), the GUST gauge and the Mega and Jackpot Gusts, and pays. This module predicts only what cannot be wrong
-- (the wing beat, its whoosh, the station's answer to the beat); the "+N" pops, the Lift, the GUST tube, the stars and a
-- Mega Gust's burst are drawn from the server's answer. Standing still pays what it always paid (the server's tick),
-- with a soft wing beat a second.
-- The station in the world is driven through one table, `rig` (below): a new fiction for it is a rewrite of that block.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ContextActionService = game:GetService("ContextActionService")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local HttpService = game:GetService("HttpService")

local Config = ReplicatedStorage:WaitForChild("Config")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))

local UI = script.Parent:WaitForChild("UI")
local Kit = require(UI:WaitForChild("ScreenKit"))
local TrainingUI = require(UI:WaitForChild("TrainingUI"))
local Impact = require(UI:WaitForChild("Impact"))
local FXKit = require(script.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(script.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))

local TrainingClient = {}

local T = ShopConfig.Training
local STEP = "ConstellationTraining"
local INTERVAL = 1 / T.FlapRate -- the server pays no flap sooner: sending faster only earns refusals
local C = UITheme.Colors
local GOLD = Color3.fromRGB(255, 214, 60)
local WHITE = Color3.new(1, 1, 1)

local lp = Players.LocalPlayer
local ctxRef, State = nil, nil
local hubRemote = nil
local active = false
local token = 0
local bag = {} -- connections of one visit
local held = {} -- what holds the flap down now: a KeyCode, "Mouse" or a touch's InputObject
local wantFlap = false -- a tap that waits for the rate
local lastSend, lastPaid, lastBeat = -1e9, -1e9, -1e9 -- os.clock() of the last flap sent, the last one paid, the last beat
local streak, gauge, stars = 0, 0, 0 -- the row, the GUST gauge and the Jackpot stars as the server last answered
local heat = 0 -- the Lift from 0 (x1) to 1 (LiftMax): everything that grows with the row reads this
local tip = nil -- the hint: 1 = how to flap (until the first paid flap), 2 = what the tube is for (until the first Mega Gust)
local lastStep = nil
local savedWalk, savedJump = nil, nil
local armed = true -- the ring starts training once a visit: step out of it to arm it again
local qaCount = { Flaps = 0, Megas = 0, Jackpots = 0, Refused = 0, Gain = 0 }

local function hub(action, payload)
	task.spawn(function()
		local ok, err = pcall(function()
			hubRemote = hubRemote or ctxRef.Remotes.Get("HubAction")
			hubRemote:FireServer(action, payload)
		end)
		if not ok then
			warn("[TrainingClient] HubAction " .. action .. " failed: " .. tostring(err))
		end
	end)
end

local function sfx(key, opts)
	if State and State.PlaySfx then
		State.PlaySfx(key, opts)
	end
end

local function humanoid()
	local c = lp.Character
	return c and c:FindFirstChildOfClass("Humanoid")
end

local function reduced()
	return State and State.Settings and State.Settings.ReducedMotion == true
end

local function myPlot(): number
	return tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
end

-- THE STATION IN THE WORLD ---------------------------------------------------------------------------------------------
-- Day 19: everything this module does to a pen's training station goes through the table `rig`, so another fiction for
-- the station is a rewrite of this block and of nothing else. The calls, and who makes them:
--   rig.add(plotModel)                 Start, once for every pen as it arrives: remember its parts
--   rig.idle(dt)                       Start's Heartbeat, every frame: the climb, and every pen's look twice a second
--   rig.hang(dt)                       Start's PreSimulation, every frame: every trainee's body hangs from their bar
--   rig.enter() / rig.leave()          enter / leave: the local player's training starts / ends at their own pen
--   rig.flap(heat)                     sendFlap: the player beat their wings (predicted, before the server answers)
--   rig.breath()                       step: the soft beat a second while nobody flaps
--   rig.gauge(fraction, heat)          refreshRush: the server's count: the GUST gauge (0 .. 1) and the Lift (0 = x1 .. 1 =
--                                      LiftMax)
--   rig.mega() / rig.jackpot()         megaFx: the server paid a Mega Gust / a Jackpot Gust
--   rig.focus()                        hubOnScreen: the world point the "+N" pops rise from (nil before a plot is assigned)
--   rig.stage()                        slot: the look the own Workshop shows, which the camera shot is aimed for
-- Screen feedback (pops, banner, camera punch, bloom, sounds), the camera shot and the avatar's wing beat stay outside.
-- The fiction (owner, 2026-12-21, board qa/canvas/9-training/v4-workshop-simple): the Workshop, two posts and a glowing
-- bar in front of every pen that grow with its owner's upgrades. The trainee jumps up to the bar and hangs from it, as the
-- board draws them; every flap pulls them up, the gauge is how far, and a full gauge (their head over the bar) is a Mega
-- Gust: the bar flares and a burst leaves it (a Jackpot's is gold). What it touches of WorldBuilder/Plots:
-- Plot_<i>.TrainRig, one Model a look (WorldConfig.Train.Stages): every client shows each pen the look its owner's
-- Workshop levels reach (Transparency) and moves TrainPad and TrainPrompt to that look's pad; the own look's <Look>Glow
-- flares. It reads the plot attributes PlotIndex and OwnerUserId and the owner's Workshop and EquippedWingTier. The climb
-- itself is the local Humanoid's HipHeight (the character is physics the client owns, so the other players see it rise
-- too). Its particles live on client-only parts in workspace (TrainGustFX, FX_TrainMega, FX_TrainJackpot, FX_TrainShock)
-- and come out of FXKit.Global.
local rig = {}
do
	local TR = WorldConfig.Train
	local pens = {} -- [plot Model] = that pen's Workshop
	local on = false -- the local player trains now
	-- the climb: the gauge (0 .. 1), the trainee's height over standing, its speed, and how low they can be: the height
	-- they reached, up to a dead hang (studs)
	local want, y, vy, low = 0, 0, 0, 0
	local flash, gold = 0, false -- a Mega Gust's flare on the bar (decaying); true while it is a Jackpot's
	local hipOf, baseHip = nil, 0 -- the Humanoid whose HipHeight carries the climb, and its own value
	local gustPart, gustEm = nil, {}
	local fx = nil -- the bursts: nil = not built yet, false = the build failed
	local refresh = 0 -- seconds to the next check of every pen's look

	local function penOf(plr)
		local plot = tonumber(plr:GetAttribute("AssignedPlotIndex")) or 0
		for _, r in pens do
			if r.Plot == plot then
				return r
			end
		end
		return nil
	end
	local function mine()
		return penOf(lp)
	end

	-- the middle of the bar of the look pen r shows
	local function barAt(r): Vector3
		return WorldConfig.PlotCFrame(r.Plot) * Vector3.new(TR.Rig.X, WorldConfig.PLOT_TOP_Y + TR.Stages[r.Stage].Bar, TR.Rig.Z)
	end

	-- THE HANGING BODY. The whole body leans a little toward the bar (wings and all: the lower feathers go back from the
	-- posts), the legs trail; the arms are worked out every frame so both hands stay on the bar, the elbows folding as the
	-- trainee comes up. Joint transforms do not replicate, so every client poses every trainee. Angles in radians, as
	-- BodyPose has them.
	local LEAN = math.rad(-10)
	local HANG = { Root = Vector3.new(LEAN, 0, 0), Neck = Vector3.new(-LEAN, 0, 0), LLeg = Vector3.new(-0.12, 0, -0.05), RLeg = Vector3.new(-0.04, 0, 0.05), LKnee = Vector3.new(-0.3, 0, 0), RKnee = Vector3.new(-0.5, 0, 0) }
	local hung = {} -- [Player] = their body on the bar: { Rig (BodyPose), Arms, Up, W }

	local function pitch(v: Vector3): number -- which way a limb points in the body's side plane: 0 = down, + = forward
		return math.atan2(-v.Z, -v.Y)
	end
	local function length(v: Vector3): number
		return math.sqrt(v.Y * v.Y + v.Z * v.Z)
	end

	-- a character's body for the bar: per arm its shoulder in HumanoidRootPart space (in the lean) and the two bones to the
	-- middle of the hand at rest (R6: one straight arm). nil = not a body with arms.
	local function bodyOf(char)
		local b = BodyPose.Bind(char)
		if not b then
			return nil
		end
		local at = {}
		for i, kind in b.kinds do
			at[kind] = i
		end
		if not at.Root then
			return nil
		end
		local function link(i, turn) -- the joint i with its first part held still
			return b.c0[i] * (b.qi[i] * turn * b.q[i]) * b.c1[i]
		end
		local chest = link(at.Root, CFrame.Angles(LEAN, 0, 0))
		if at.Waist then
			chest *= link(at.Waist, CFrame.identity)
		end
		local arms = {}
		for _, side in { "L", "R" } do
			local shoulder, elbow = at[side .. "Arm"], at[side .. "Elbow"]
			local hand = char:FindFirstChild(if side == "L" then "LeftHand" else "RightHand")
			if not shoulder then
				return nil
			end
			local arm = { Kind = side, S = chest * b.c0[shoulder].Position, A = nil, B = nil }
			if elbow and hand and hand:IsA("BasePart") then
				arm.A = b.q[shoulder] * (b.c1[shoulder] * b.c0[elbow].Position)
				arm.B = b.q[elbow] * (b.c1[elbow] * b.parts[elbow].CFrame:PointToObjectSpace(hand.Position))
			else
				arm.A = b.q[shoulder] * (b.c1[shoulder] * Vector3.new(0, 0.3 - b.parts[shoulder].Size.Y / 2, 0))
				arm.B = Vector3.zero
			end
			arms[side] = arm
		end
		-- Up: from the middle of the HumanoidRootPart to a bar the straight arms hold
		local a = arms.L
		local reach, off = 0.97 * (length(a.A) + length(a.B)), TR.Rig.Z - TR.Spot.Z - a.S.Z
		return { Rig = b, Arms = arms, Up = a.S.Y + math.sqrt(math.max(reach * reach - off * off, 0.04)), W = 0 }
	end

	-- both hands on the bar: the arms of body h, whose HumanoidRootPart is at `root`, as angles over HANG
	local reach = {}
	local function reachFor(h, root: CFrame, bar: Vector3)
		local to = root:PointToObjectSpace(bar)
		for side, arm in h.Arms do
			local v = to - arm.S
			local a, b = length(arm.A), length(arm.B)
			local d = math.clamp(length(v), math.abs(a - b) + 0.05, a + b - 0.01)
			local fold, bend = 0, 0 -- the shoulder's corner of the triangle (bone, bone, shoulder to bar), the elbow's turn
			if b > 0 then
				fold = math.acos(math.clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1))
				bend = math.pi - math.acos(math.clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1))
			end
			local turn = pitch(v) - LEAN - fold
			reach[side .. "Arm"] = Vector3.new(turn - pitch(arm.A), 0, 0)
			reach[side .. "Elbow"] = Vector3.new(bend + pitch(arm.A) - pitch(arm.B), 0, 0)
		end
		return reach
	end

	local function letGo(plr)
		local h = hung[plr]
		if h then
			hung[plr] = nil
			BodyPose.Release(h.Rig)
		end
	end

	function rig.hang(dt)
		for plr in hung do
			if not plr.Parent then
				letGo(plr)
			end
		end
		for _, plr in Players:GetPlayers() do
			local char = plr.Character
			local root = char and char:FindFirstChild("HumanoidRootPart")
			local r = if root and (if plr == lp then on else plr:GetAttribute("Training") == true) then penOf(plr) else nil
			local h = hung[plr]
			if h and (not r or h.Rig.char ~= char) then
				letGo(plr)
				h = nil
			end
			if r and root then
				h = h or bodyOf(char)
				hung[plr] = h
				if h then
					h.W = math.min(h.W + dt * 6, 1)
					BodyPose.Apply(h.Rig, HANG, h.W, reachFor(h, root.CFrame, barAt(r)))
				end
			end
		end
	end

	-- the look a pen shows: the last of Stages whose At its owner's levels reach, each stat counted to the cap of the
	-- equipped tier as the Workshop's effects count them (Flight/WorkshopFx); a free pen shows the first
	local function stageOf(m)
		local owner = Players:GetPlayerByUserId(tonumber(m:GetAttribute("OwnerUserId")) or 0)
		if not owner then
			return 1
		end
		local cap = WorkshopConfig.Cap(tonumber(owner:GetAttribute("EquippedWingTier")) or 1)
		local levels, total = WorkshopConfig.Levels(owner:GetAttribute("Workshop")), 0
		for _, stat in WorkshopConfig.Stats do
			total += math.min(levels[stat], cap)
		end
		local k = 1
		for i, st in TR.Stages do
			if total >= st.At then
				k = i
			end
		end
		return k
	end

	-- shows look k at pen r and puts the pad and the Upgrade prompt right of its posts (WorldBuilder/Plots builds them at
	-- the first look's)
	local function show(r, k)
		for i, look in r.Looks do
			look.Glow.Color = look.Color
			for _, d in look.Model:GetDescendants() do
				if d:IsA("BasePart") then
					d.Transparency = if i == k then 0 else 1
				end
			end
		end
		r.Stage, r.Hot = k, false
		local at = WorldConfig.PlotCFrame(r.Plot) * CFrame.new(TR.Rig.X - TR.Stages[k].Pad, WorldConfig.PLOT_TOP_Y, TR.Rig.Z - TR.PadFront)
		if r.Pad then
			r.Pad:PivotTo(at)
		end
		if r.Prompt then
			r.Prompt.CFrame = CFrame.new(at.Position + Vector3.new(0, TR.Upgrade.Y, 0))
		end
	end

	-- the updraft: wind streaks and a few feathers shot up from the spot past the trainee. power: 0.6 for a flap at Lift
	-- x1, 1 at full Lift, 2.4 and more for a Mega Gust
	local function gust(power)
		local r = mine()
		if not r or reduced() then
			return
		end
		if not gustPart then
			gustPart = Instance.new("Part")
			gustPart.Name = "TrainGustFX"
			gustPart.Size = Vector3.new(4.4, 4.4, 0.2)
			gustPart.Transparency = 1
			gustPart.Anchored, gustPart.CanCollide, gustPart.CanQuery, gustPart.CanTouch = true, false, false, false
			gustPart.Parent = workspace
			local streakTex, featherTex = FXKit.tex("vfx_streak"), FXKit.tex("vfx_feather")
			if streakTex then
				gustEm.Streak = FXKit.emitter(gustPart, { tex = streakTex, life = NumberRange.new(0.28, 0.42), size = FXKit.seq({ 0.35, 0.7, 0.2 }, 0.3), alpha = FXKit.fade(0.15),
					speed = NumberRange.new(26, 38), spread = Vector2.new(6, 6), dir = Enum.NormalId.Front, orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0),
					color = ColorSequence.new(Color3.fromRGB(230, 250, 255)), squash = FXKit.seq({ 1.6 }), shape = Enum.ParticleEmitterShape.Box })
			end
			if featherTex then
				gustEm.Feather = FXKit.emitter(gustPart, { tex = featherTex, life = NumberRange.new(0.6, 0.95), size = FXKit.seq({ 0.4, 0.3 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75),
					speed = NumberRange.new(10, 18), spread = Vector2.new(18, 18), dir = Enum.NormalId.Front, spin = NumberRange.new(-200, 200), accel = Vector3.new(0, -5, 0), drag = 1.5, light = 0, influence = 1,
					shape = Enum.ParticleEmitterShape.Box })
			end
		end
		gustPart.CFrame = CFrame.new(r.Spot + Vector3.new(0, 0.2, 0)) * CFrame.Angles(math.pi / 2, 0, 0) -- its front points up
		local k = power * FXKit.DeviceScale
		if gustEm.Streak then
			gustEm.Streak:Emit(FXKit.take(FXKit.Global, math.max(1, math.floor(12 * k))))
		end
		if gustEm.Feather then
			gustEm.Feather:Emit(FXKit.take(FXKit.Global, math.floor(5 * k + 0.5)))
		end
	end

	-- the bursts of a Mega Gust at the bar and on the spot (FXKit recipes: a layer is nil, and dropped, while its texture
	-- is not uploaded), and Aura, the sparkle round the bar that thickens with the Lift
	local function buildFx()
		local R, featherTex = FXKit.recipe, FXKit.tex("vfx_feather")
		local function feathers(n, color)
			if not featherTex then
				return nil
			end
			return { n = n, spec = { tex = featherTex, life = NumberRange.new(0.9, 1.5), size = FXKit.seq({ 0.55, 0.4 }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75), speed = NumberRange.new(10, 22),
				drag = 2, accel = Vector3.new(0, -8, 0), spin = NumberRange.new(-220, 220), light = 0, influence = 0, color = ColorSequence.new(color) } }
		end
		local built = {
			Mega = FXKit.burst(workspace, "TrainMega", FXKit.layers(R.ring(2, 13, 0.4), R.impact(6), R.twinkles(10), R.embers(12, 24), feathers(10, WHITE))),
			Jackpot = FXKit.burst(workspace, "TrainJackpot", FXKit.layers(R.ring(3, 20, 0.55), R.impact(9), R.stars(16, 26), R.confetti(24, GOLD, WHITE, 30), R.twinkles(12), feathers(20, GOLD))),
			Floor = FXKit.burst(workspace, "TrainShock", FXKit.layers(R.ring(2, 15, 0.5, true))),
		}
		if FXKit.T.twinkle then
			built.Aura = FXKit.emitter(built.Mega.part, { name = "Aura", tex = FXKit.T.twinkle, book = "loop", life = NumberRange.new(0.7, 1.2), size = FXKit.seq({ 0.5, 1.1, 0.3 }, 0.3),
				alpha = FXKit.fade(0, 0.15, 0.7), speed = NumberRange.new(3, 9), drag = 1.2, color = FXKit.hot(C.Cyan) })
		end
		fx = built
	end

	-- a Mega Gust: the bar flares white and a shockwave and sparks burst from it, a ring runs out over the spot and a hard
	-- updraft blows, with a light. A Jackpot is gold, with stars and confetti. Reduced Motion halves the particles
	-- (FXKit.play) and drops the light (FXKit.pulse).
	local function burst(jackpot)
		local r = mine()
		if not r then
			return
		end
		local color = if jackpot then GOLD else C.Cyan
		local bar = CFrame.new(barAt(r))
		if fx then
			local calm = reduced()
			FXKit.play(if jackpot then fx.Jackpot else fx.Mega, bar, color, 1, calm, FXKit.Global)
			FXKit.play(fx.Floor, CFrame.new(r.Spot + Vector3.new(0, 0.2, 0)), color, 1, calm, FXKit.Global)
		end
		FXKit.pulse(bar.Position, color, if jackpot then 30 else 20, 0.5)
		gust(if jackpot then 3.2 else 2.4)
		flash, gold = if jackpot then 1.6 else 1, jackpot
	end

	function rig.focus(): Vector3?
		local r = mine()
		-- the floor in front of the pad right of the posts: the pops cover neither the trainee nor the counter at any look
		return if r then WorldConfig.PlotCFrame(r.Plot) * Vector3.new(TR.Rig.X - TR.Stages[r.Stage].Pad, WorldConfig.PLOT_TOP_Y, TR.Rig.Z - TR.PadFront - 2) else nil
	end

	function rig.stage(): number
		local r = mine()
		return if r then r.Stage else 1
	end

	function rig.add(m)
		local model = m:FindFirstChild("TrainRig")
		if not model or pens[m] then
			return
		end
		local looks = {}
		for k, st in TR.Stages do
			local look = model:FindFirstChild(st.Look)
			local glow = look and look:FindFirstChild(st.Look .. "Glow")
			if not (glow and glow:IsA("BasePart")) then
				return
			end
			looks[k] = { Model = look, Glow = glow, Color = glow.Color }
		end
		local plot = tonumber(m:GetAttribute("PlotIndex")) or 0
		if not WorldConfig.Plots[plot] then
			return
		end
		local pad, prompt = model:FindFirstChild("TrainPad"), m:FindFirstChild("TrainPrompt")
		pens[m] = { Looks = looks, Stage = 1, Hot = false, Plot = plot, Spot = WorldConfig.TrainSpot(plot).Position,
			Pad = if pad and pad:IsA("Model") then pad else nil, Prompt = if prompt and prompt:IsA("BasePart") then prompt else nil }
		refresh = 0
	end

	-- twice a second every pen shows the look its owner's levels reach; at the own pen the climb runs here every frame (a
	-- soft spring from standing up to the bar, then to the gauge's height, so every flap is a pull and the gauge's reset
	-- after a Mega Gust is a glide back down to a dead hang) and the bar flares on a Mega Gust
	function rig.idle(dt)
		flash *= math.exp(-dt * 4)
		local r = mine()
		if on then
			local h, root = hung[lp], hipOf and hipOf.RootPart
			local base = 0 -- the dead hang, over standing (0 until the body is bound)
			if h and r and root then
				local stand = (if hipOf.RigType == Enum.HumanoidRigType.R15 then baseHip else 2) + root.Size.Y / 2
				base = math.max(TR.Stages[r.Stage].Bar - h.Up - stand, 0)
			end
			low = math.min(math.max(low, y), base)
			vy += (40 * (base + want * TR.Climb - y) - 9 * vy) * dt
			y = math.clamp(y + vy * dt, low, base + TR.Climb + 0.2)
			if y <= low then
				vy = math.max(vy, 0)
			end
			if hipOf and hipOf.Parent then
				hipOf.HipHeight = baseHip + y
			end
		end
		refresh -= dt
		if refresh <= 0 then
			refresh = 0.5
			for m, r in pens do
				if not m.Parent then
					pens[m] = nil
				else
					local k = stageOf(m)
					if k ~= r.Stage then
						show(r, k)
					end
				end
			end
		end
		if r then
			local look = r.Looks[r.Stage]
			local f = if on then math.min(flash, 1) else 0
			if f > 0.04 then
				r.Hot = true
				look.Glow.Color = look.Color:Lerp(if gold then GOLD else WHITE, f)
			elseif r.Hot then
				r.Hot = false
				look.Glow.Color = look.Color
			end
		end
	end

	function rig.enter()
		on, flash = true, 0
		want, y, vy, low = 0, 0, 0, 0
		hipOf = humanoid()
		baseHip = if hipOf then hipOf.HipHeight else 0
		if fx == nil then -- once: a failure only costs the particles
			local ok, err = pcall(buildFx)
			if not ok then
				fx = false
				warn("[TrainingClient] FX build failed: " .. tostring(err))
			end
		end
		local r = mine()
		if fx and r then
			fx.Mega.part.CFrame = CFrame.new(barAt(r)) -- the Aura sparkles from here before the first burst
		end
	end

	function rig.leave()
		on, flash = false, 0
		if hipOf and hipOf.Parent then
			hipOf.HipHeight = baseHip -- back on the ground (a respawned character has its own Humanoid and value)
		end
		hipOf = nil
		if fx and fx.Aura then
			fx.Aura.Enabled = false
		end
	end

	function rig.flap(h)
		vy += 2.5 + 1.5 * h -- a pull on every beat, whatever the gauge says
		gust(0.6 + 0.4 * h)
	end

	function rig.breath()
		vy += 0.8
	end

	function rig.gauge(fraction, h)
		want = fraction
		if fx and fx.Aura then
			local shine = on and h > 0 and not reduced()
			fx.Aura.Enabled = shine
			if shine then
				fx.Aura.Rate = (6 + 26 * h) * FXKit.DeviceScale
				fx.Aura.Color = FXKit.hot(C.Cyan:Lerp(GOLD, h))
			end
		end
	end

	function rig.mega()
		burst(false)
	end

	function rig.jackpot()
		burst(true)
	end
end
-- END OF THE STATION ----------------------------------------------------------------------------------------------------

-- the Upgrade prompt over the own pen's Workshop pad is built switched off (WorldBuilder/Plots): only its owner's client
-- turns it on, and it goes off while the minigame runs (the UPGRADE button is on the training screen then)
local function syncPrompts(): boolean
	local plots = workspace:FindFirstChild("Plots")
	local m = plots and plots:FindFirstChild("Plot_" .. myPlot())
	local found = false
	for _, d in (if m then m:GetDescendants() else {}) do
		if d:IsA("ProximityPrompt") then
			d.Enabled = not active
			found = true
		end
	end
	return found
end

-- the player's own spot under the Workshop's bar, facing the plaza, and the shot from there (WorldConfig.Train)
local function slot(): (CFrame?, Vector3?, Vector3?)
	local plot = myPlot()
	if not WorldConfig.Plots[plot] then
		return nil, nil, nil
	end
	local cam, look = WorldConfig.TrainShot(plot, rig.stage())
	return WorldConfig.TrainSpot(plot), cam, look
end

-- where the station's focus is on screen (the "+N" pops rise from there)
local function hubOnScreen(): Vector2?
	local at, cam = rig.focus(), workspace.CurrentCamera
	if not at or not cam then
		return nil
	end
	local p, on = cam:WorldToScreenPoint(at)
	return if on then Vector2.new(p.X, p.Y) else nil
end

-- a Mega Gust (the server said so): the station bursts (rig), the screen takes one camera punch and a bloom lift, the
-- wings beat their hardest. A Jackpot is gold and gets the fanfare. Impact and FXKit.kick drop their own motion under
-- Reduced Motion.
local function megaFx(jackpot)
	local color = if jackpot then GOLD else C.Cyan
	if jackpot then
		rig.jackpot()
	else
		rig.mega()
	end
	FXKit.kick(if jackpot then 1 else 0.6, 0.35, color)
	Impact.Hit(if jackpot then 1 else 0.55, color)
	State.TrainFlapAt, State.TrainAmp = os.clock(), 1.35
	sfx("LaunchWhoosh", { Volume = 0.5 })
	if jackpot then
		sfx("Fanfare", { Volume = 0.7 })
		sfx("LaunchThump", { Volume = 0.55 })
	else
		sfx("RingChime", { Volume = 0.6 })
	end
end

local function tipText()
	if tip == 2 then
		return "FILL THE TUBE FOR A MEGA GUST!"
	elseif tip ~= 1 then
		return nil
	end
	if string.match(UserInputService:GetLastInputType().Name, "^Gamepad") then
		return "HOLD A TO FLAP!"
	elseif UserInputService.TouchEnabled then
		return "TAP OR HOLD TO FLAP!"
	end
	return "CLICK OR HOLD SPACE TO FLAP!"
end

-- the Lift chip, the GUST tube, its prize (what the next Mega Gust adds: more when it is the Jackpot one) and the stars,
-- all from the server's last answer; the station hears the same numbers
local function refreshRush()
	local lift = ShopConfig.TrainLift(streak)
	heat = math.clamp((lift - 1) / math.max(T.LiftMax - 1, 1e-9), 0, 1)
	local bonus = T.MegaPay + (if stars == T.JackpotEvery - 1 then T.JackpotPay else 0)
	TrainingUI.SetRush(lift, (streak % T.LiftStep) / T.LiftStep, gauge / T.GaugeFlaps, stars, (tonumber(lp:GetAttribute("TrainRate")) or 0) * bonus * lift)
	rig.gauge(gauge / T.GaugeFlaps, heat)
end

local function refreshUpgrade()
	local n, _, rate, button, kind, off = Kit.trainUpgrade()
	TrainingUI.SetUpgrade(rate .. " POWER", button, kind, off, string.upper(T.Names[n + 2] or ""))
end

-- Wing Workshop (board v2-07): the NEXT bar fills toward the cheapest Workshop level the equipped tier allows
-- ("NEXT UPGRADE: GLIDE 3", 1.2K / 1.6K) and flashes once when the Wing Power reaches its price
local function refreshPower()
	local wp = tonumber(lp:GetAttribute("WingPower")) or 0
	TrainingUI.SetPower(wp)
	local stat, level, cost = WorkshopConfig.Next(WorkshopConfig.Levels(lp:GetAttribute("Workshop")), tonumber(lp:GetAttribute("EquippedWingTier")) or 1)
	if not stat or not level or not cost then
		lastStep = nil
		TrainingUI.SetNext("WORKSHOP: ALL STATS AT THEIR CAP", wp, nil, nil)
		return
	end
	local key = stat .. level .. (if wp >= cost then "ready" else "")
	if lastStep and lastStep ~= key and wp >= cost and active then -- the price was just reached: the bar flashes
		sfx("Notify")
		if not reduced() then
			Impact.Hit(0.5, C.Gold)
		end
		TrainingUI.Hint("WORKSHOP UPGRADE READY!")
		local tok = token
		task.delay(1.5, function()
			if token == tok and active then
				TrainingUI.Hint(tipText())
			end
		end)
	end
	lastStep = key
	TrainingUI.SetNext("NEXT UPGRADE: " .. string.upper(WorkshopConfig.Names[stat]) .. " " .. level, wp, cost, nil)
end

-- one flap: the beat, its whoosh and the station's answer play at once (they cannot be wrong); what it earns comes back
-- from the server (onResult)
local function sendFlap(now)
	lastSend, lastBeat = now, now
	State.TrainFlapAt = now
	State.TrainAmp = 0.8 + 0.4 * heat
	rig.flap(heat)
	sfx("WingFlap", { Pitch = 0.95 + 0.3 * heat, Volume = 0.3 })
	hub("Flap")
end

-- the FLAP button, a tap, a click or a key went down on `src`: flap as soon as the rate allows, and keep flapping while
-- it is held
local function press(src)
	if active and lp:GetAttribute("UIModalOpen") ~= true then
		held[src] = true
		wantFlap = true
	end
end

local function step()
	if not active then
		return
	end
	local now = os.clock()
	-- holds that ended without their event (a touch the system cancelled, a mouse button let go outside the window)
	for src in held do
		if typeof(src) == "Instance" and (src.UserInputState == Enum.UserInputState.End or src.UserInputState == Enum.UserInputState.Cancel) then
			held[src] = nil
		end
	end
	if held.Mouse and not UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton1) then
		held.Mouse = nil
	end
	if lp:GetAttribute("UIModalOpen") == true then
		table.clear(held)
		wantFlap = false
	end
	-- Studio QA seam: QATrain = "auto" flaps at the top rate with no hands, "spam" sends ten a second (the server must
	-- refuse all but FlapRate of them; ten stays under RemoteValidator's 12 HubActions a second)
	local qa = if RunService:IsStudio() then lp:GetAttribute("QATrain") else nil
	if (wantFlap or next(held) ~= nil or qa == "auto" or qa == "spam") and now - lastSend >= (if qa == "spam" then 0.1 else INTERVAL) then
		wantFlap = false
		sendFlap(now)
	end
	if now - lastBeat >= 1 then -- nobody flaps: a soft beat a second, a breath on the station
		lastBeat = now
		State.TrainFlapAt, State.TrainAmp = now, 0.35
		rig.breath()
	end
	if streak > 0 and now - lastPaid > T.ComboGap then -- the row ended, quietly (the server counts it the same way)
		streak = 0
		refreshRush()
	end
end

local leave -- forward

-- the server's answers. Flap: info = { Gain, Pay, Streak, Lift, Gauge, Mega, Jackpot, Stars } (HubServer actions.Flap)
local function onResult(action, ok, info)
	if not active then
		return
	end
	if action == "Flap" then
		info = if type(info) == "table" then info else {}
		if ok then
			local before = ShopConfig.TrainLift(streak)
			streak = tonumber(info.Streak) or streak
			gauge, stars = tonumber(info.Gauge) or 0, tonumber(info.Stars) or 0
			lastPaid = os.clock()
			local pay = tonumber(info.Pay) or tonumber(info.Gain) or 0
			local mega, jackpot = info.Mega == true, info.Jackpot == true
			if mega then
				TrainingUI.Burst(jackpot, pay) -- before the refresh: it holds the tube full and, on a Jackpot, the stars lit
			end
			refreshRush() -- sets heat
			if mega then
				megaFx(jackpot)
			else
				TrainingUI.Gain(pay, heat, hubOnScreen())
				sfx("CoinGain", { Volume = 0.16 + 0.1 * heat }) -- no Pitch: quick repeats climb the scale (AudioConfig Climb)
				if ShopConfig.TrainLift(streak) > before then -- a step up the Lift: a note that rises with it
					sfx("TimingGood", { Volume = 0.3, Pitch = 0.85 + 0.65 * heat })
				end
			end
			local nextTip = if mega then nil elseif tip == 1 then 2 else tip
			if nextTip ~= tip then
				tip = nextTip
				TrainingUI.Hint(tipText())
			end
			qaCount.Flaps += 1
			qaCount.Megas += if mega then 1 else 0
			qaCount.Jackpots += if jackpot then 1 else 0
			qaCount.Gain += tonumber(info.Gain) or 0
		else
			qaCount.Refused += 1
			if info.reason == "Not training" then
				leave()
			end
		end
		if RunService:IsStudio() then
			lp:SetAttribute("QATrainLast", HttpService:JSONEncode({ ok = ok, info = info }))
			lp:SetAttribute("QATrainCount", HttpService:JSONEncode(qaCount))
		end
	elseif action == "BuyLevel" then
		refreshUpgrade()
		refreshRush()
	end
end

local function sink(fn)
	return function(_, inputState)
		if inputState == Enum.UserInputState.Begin then
			fn()
		end
		return Enum.ContextActionResult.Sink
	end
end

-- Space / gamepad A: down starts the hold, anything else (up, cancelled by an unbind) ends it
local function flapKey(_, inputState, input)
	if inputState == Enum.UserInputState.Begin then
		press(input.KeyCode)
	else
		held[input.KeyCode] = nil
	end
	return Enum.ContextActionResult.Sink
end

local function enter()
	if active then
		return
	end
	local at, camPos, look = slot()
	if not State or State.FlightState ~= "Hub" or not at or not camPos then
		hub("Train", { On = false })
		return
	end
	active = true
	token += 1
	streak, gauge, stars, heat, lastStep, tip = 0, 0, 0, 0, nil, 1
	lastSend, lastPaid, lastBeat, wantFlap = -1e9, -1e9, -1e9, false
	table.clear(held)
	qaCount = { Flaps = 0, Megas = 0, Jackpots = 0, Refused = 0, Gain = 0 }
	-- hold the avatar in the middle of its ring, under the bar
	local h = humanoid()
	if h then
		savedWalk = h.WalkSpeed
		savedJump = if h.UseJumpPower then h.JumpPower else h.JumpHeight
		h.WalkSpeed = 0
		h.JumpPower, h.JumpHeight = 0, 0
	end
	local char = lp.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if char and root then
		char:PivotTo(at.Rotation + Vector3.new(at.X, root.Position.Y, at.Z))
	end
	-- the hub HUD stays on and keeps its clicks: the training screen has no full-screen catcher (a tap counts as a flap
	-- only when no button took it), so no gui needs to be raised over another
	pcall(function()
		GuiService.TouchControlsEnabled = false
	end)
	syncPrompts()
	local cam = ctxRef.Get("CameraController")
	if cam and not reduced() then
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot({ Focus = at.Position, Yaw = 0, Distance = 10, Height = 5, Pos = camPos, Look = look, Fov = 70, Rate = 5 })
	end
	State.CineWings = "train"
	State.TrainFlapAt, State.TrainAmp = os.clock(), 0.35
	rig.enter()
	TrainingUI.Show(true)
	TrainingUI.Hint(tipText())
	refreshPower()
	refreshUpgrade()
	refreshRush()
	table.insert(bag, lp:GetAttributeChangedSignal("WingPower"):Connect(refreshPower))
	table.insert(bag, lp:GetAttributeChangedSignal("Workshop"):Connect(refreshPower))
	table.insert(bag, lp:GetAttributeChangedSignal("EquippedWingTier"):Connect(refreshPower))
	table.insert(bag, lp:GetAttributeChangedSignal("Stardust"):Connect(refreshUpgrade))
	table.insert(bag, lp:GetAttributeChangedSignal("TrainRate"):Connect(refreshRush))
	if State.Signals.ProfileChanged then
		table.insert(bag, State.Signals.ProfileChanged:Connect(refreshUpgrade))
	end
	-- a click or a touch no button took flaps, and flaps on while it is held (the FLAP button calls press itself)
	table.insert(bag, UserInputService.InputBegan:Connect(function(input, processed)
		local t = input.UserInputType
		if not processed and (t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch) then
			press(if t == Enum.UserInputType.Touch then input else "Mouse")
		end
	end))
	table.insert(bag, UserInputService.InputEnded:Connect(function(input)
		held[if input.UserInputType == Enum.UserInputType.MouseButton1 then "Mouse" else input] = nil
	end))
	table.insert(bag, UserInputService.WindowFocusReleased:Connect(function()
		table.clear(held)
	end))
	ContextActionService:BindActionAtPriority("TrainFlap", flapKey, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
	ContextActionService:BindActionAtPriority("TrainLeave", sink(function()
		leave()
	end), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.X, Enum.KeyCode.ButtonB)
	ContextActionService:BindActionAtPriority("TrainUpgrade", sink(function()
		hub("BuyLevel", { Key = "Training" })
	end), false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.ButtonX)
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Camera.Value - 1, step)
end

-- one function, safe to call twice: by LEAVE, X / ButtonB, the attribute turning false, a respawn or leaving the hub
leave = function()
	if not active then
		return
	end
	active = false
	armed = false -- the trainee still stands in the ring
	token += 1
	table.clear(held)
	wantFlap = false
	streak, heat = 0, 0
	rig.leave()
	if lp:GetAttribute("Training") == true then
		hub("Train", { On = false })
		local tok = token
		task.delay(1, function()
			if token == tok and not active and lp:GetAttribute("Training") == true then
				hub("Train", { On = false })
			end
		end)
	end
	pcall(function()
		RunService:UnbindFromRenderStep(STEP)
	end)
	for _, name in { "TrainFlap", "TrainLeave", "TrainUpgrade" } do
		ContextActionService:UnbindAction(name)
	end
	for _, c in bag do
		c:Disconnect()
	end
	table.clear(bag)
	TrainingUI.Show(false)
	local cam = ctxRef.Get("CameraController")
	if cam then
		cam.SetMode("Default")
	end
	local h = humanoid()
	if h and savedWalk ~= nil then
		h.WalkSpeed = savedWalk
		if h.UseJumpPower then
			h.JumpPower = savedJump or 50
		else
			h.JumpHeight = savedJump or 7.2
		end
	end
	savedWalk, savedJump = nil, nil
	State.CineWings, State.TrainFlapAt, State.TrainAmp = nil, nil, nil
	pcall(function()
		GuiService.TouchControlsEnabled = true
	end)
	syncPrompts()
end

-- the own ring: stepping in starts training (once; step out to arm it again). Not during a scene: the Workshop's
-- upgrade beat stands the player on the spot.
local function ringCheck()
	if active or not State or State.FlightState ~= "Hub" or lp:GetAttribute("Training") == true or State.CineBusy then
		return
	end
	local plot = myPlot()
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	local h = humanoid()
	if not WorldConfig.Plots[plot] or not root or not h or h.Health <= 0 then
		return
	end
	local spot = WorldConfig.TrainSpot(plot).Position
	local d = ((root.Position - spot) * Vector3.new(1, 0, 1)).Magnitude
	if d > WorldConfig.Train.Ring + 0.8 then
		armed = true
	elseif d <= WorldConfig.Train.Ring and armed and math.abs(root.Position.Y - spot.Y) < 8 and lp:GetAttribute("UIModalOpen") ~= true then
		armed = false
		hub("Train", { On = true })
	end
end

function TrainingClient.Init(ctx)
	ctxRef = ctx
	State = ctx.State
	local pg = lp:WaitForChild("PlayerGui")
	TrainingUI.Mount(pg, {
		Leave = function()
			leave()
		end,
		Upgrade = function()
			hub("BuyLevel", { Key = "Training" })
		end,
		Workshop = function() -- WORKSHOP: off the spot into the Wing Workshop; closing it starts training again
			leave()
			Kit.Open("Workshop", { Train = true })
		end,
		FlapDown = press, -- the FLAP button: src = the touch's InputObject, "Mouse" or "QA"
		FlapUp = function(src)
			held[src] = nil
		end,
	})
	lp:GetAttributeChangedSignal("Training"):Connect(function()
		if lp:GetAttribute("Training") == true then
			enter()
		else
			leave()
		end
	end)
	State.Signals.HubActionResult:Connect(onResult)
	lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(syncPrompts)
	State.Signals.FlightStateChanged:Connect(function(newState)
		if newState ~= "Hub" then
			leave()
		end
	end)
	lp.CharacterAdded:Connect(function()
		leave()
	end)
end

function TrainingClient.Start(_ctx)
	if lp:GetAttribute("Training") == true then
		enter()
	end
	task.spawn(function() -- the own plot's prompts: retry until the plot and its index have arrived
		for _ = 1, 60 do
			if syncPrompts() then
				return
			end
			task.wait(1)
		end
	end)
	task.spawn(function() -- the stations: Plots is persistent, but it may arrive after this starts
		local plots = workspace:WaitForChild("Plots", 60)
		if not plots then
			return
		end
		for _, m in plots:GetChildren() do
			rig.add(m)
		end
		plots.ChildAdded:Connect(function(m)
			task.wait(1)
			rig.add(m)
		end)
		RunService.PreSimulation:Connect(rig.hang) -- after the Animator, as BodyPose needs
		local acc = 0
		RunService.Heartbeat:Connect(function(dt)
			rig.idle(dt)
			acc += dt
			if acc >= 0.1 then
				acc = 0
				ringCheck()
			end
		end)
	end)
end

return TrainingClient
