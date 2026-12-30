--!strict
-- RevealDouble (2026-12-21, docs/FILM_PLAN.md film 2): the player's double for the pet reveal: a copy of the character with its
-- clothes and its wings, posed by hand at the film's own slot, so the real character stays where the game left it.
--   New(space, folder, calm) -> D?      nil while the player has no character
--   D.Model, D.Rig, D.Root, D.Height    Height = the ground to the top of the head, studs
--   D.At(cf)                 its feet and its facing (LookVector), set space
--   D.Act(name, seconds?, add?)   a reaction of BodyPose.REACTIONS (seconds 0 = in the middle of it at once, for a cut), a pose
--                            of ACTS below or of BodyPose, or a pose table; add = angles on top
--   D.Mark(kind, at?)        little marks of blocks, as a cartoon draws them: "shock" lines, "sweat", "hearts", "stars"; round the
--                            head, or where the function `at` says (a world point)
--   D.Gaze(point | fn | nil)      the head and the chest follow a set point
--   D.Wings("fold" | "open" | "beat", now?)   now = there at once, for a cut
--   D.Tremble(k)             0..1: the whole body shakes (a held breath, a storm to lean into)
--   D.Face(name)             "calm" | "awe" | "laugh" | "wince" on a head that has FaceControls (nothing on a painted face)
--   D.Step(dt)  before the camera: the place;   D.Pose(dt)  in PreSimulation: the joints
--   D.HeadAt() D.HandAt(left?) -> world points      D.Destroy()
local Players = game:GetService("Players")

local Client = (script.Parent :: Instance).Parent :: Instance
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose") :: ModuleScript) :: any

local WingRig = require(Client:WaitForChild("Flight"):WaitForChild("WingRig") :: ModuleScript) :: any

local M = {}

local V = Vector3.new
local D1 = math.rad(1)

local function P(p: { [string]: any }): { [string]: any }
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * D1
		end
	end
	return p
end
local function d(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0)
end

-- the reveal's own acting, in degrees (BodyPose's sign: + swings a hanging limb forward, tips a standing part back)
local ACTS: { [string]: any } = {
	-- the slow lean toward the cloud, one hand coming up to it
	leanIn = P({ RootDrop = d(0.1), Waist = d(-24, -12), Neck = d(10, 6), LArm = d(28, 0, -14), RArm = d(66, 0, 6), LElbow = d(38), RElbow = d(26), LLeg = d(22, 0, -5), RLeg = d(-16, 0, 6), LKnee = d(-34), RKnee = d(-10) }),
	touch = P({ RootDrop = d(0.12), Waist = d(-28, -20), Neck = d(12, 14), LArm = d(24, 0, -18), RArm = d(88, 0, 4), LElbow = d(46), RElbow = d(8), LLeg = d(26, 0, -5), RLeg = d(-20, 0, 6), LKnee = d(-38), RKnee = d(-10) }),
	-- a knock: thrown back on the heels, hands flung wide
	flinch = P({ RootDrop = d(0.12), Waist = d(20), Neck = d(-12, 0, 6), LArm = d(66, 0, -62), RArm = d(50, 0, 66), LElbow = d(40), RElbow = d(36), LLeg = d(34, 0, -8), RLeg = d(-10, 0, 8), LKnee = d(-30), RKnee = d(-26) }),
	-- crossed forearms against the blast, the feet dug in
	brace2 = P({ RootDrop = d(0.3), Waist = d(-26), Neck = d(-6), LArm = d(84, 0, 24), RArm = d(92, 0, -26), LElbow = d(104), RElbow = d(100), LLeg = d(48, 0, -14), RLeg = d(-30, 0, 14), LKnee = d(-58), RKnee = d(-34) }),
	-- the held breath: hands half raised at the waist, the face free over them
	hush = P({ RootDrop = d(0.12), Waist = d(-9), Neck = d(6, 0, 5), LArm = d(18, 0, -14), RArm = d(22, 0, 14), LElbow = d(76), RElbow = d(72), LLeg = d(16, 0, -8), RLeg = d(-8, 0, 8), LKnee = d(-26), RKnee = d(-18) }),
	-- a look over both hands (one alone beside the brow would be a salute)
	peek = P({ RootDrop = d(0.08), Waist = d(-2, 8), Neck = d(4, -4, 10), LArm = d(70, -1, 43), RArm = d(70, 1, -43), LElbow = d(76), RElbow = d(76), LLeg = d(14, 0, -4), RLeg = d(-6, 0, 6), LKnee = d(-22), RKnee = d(-14) }),
	-- the mouth open, the arms fallen open at the sides, looking up at it
	awe = P({ Waist = d(9), Neck = d(20), LArm = d(12, 0, -26), RArm = d(12, 0, 26), LElbow = d(28), RElbow = d(28), LLeg = d(-4, 0, -6), RLeg = d(4, 0, 6), LKnee = d(-5), RKnee = d(-5) }),
	reach = P({ RootDrop = d(0.06), Waist = d(-6, -8), Neck = d(16), LArm = d(24, 0, -18), RArm = d(112, 0, 6), LElbow = d(26), RElbow = d(14), LLeg = d(14, 0, -6), RLeg = d(-14, 0, 6), LKnee = d(-14), RKnee = d(-8) }),
	-- the laugh: bent back from the waist, both hands on the belly; the close shots see it from the side, so no arm rises to the face
	laugh = P({ Waist = d(16), Neck = d(20), LArm = d(10, 0, 14), RArm = d(10, 0, -14), LElbow = d(74), RElbow = d(74), LLeg = d(6, 0, -7), RLeg = d(6, 0, 7), LKnee = d(-14), RKnee = d(-14) }),
	-- hands on the thighs, bent to the pet's height
	coo = P({ RootDrop = d(0.2), Waist = d(-30, -10), Neck = d(20, 6), LArm = d(52, 0, -8), RArm = d(52, 0, 8), LElbow = d(20), RElbow = d(20), LLeg = d(44, 0, -10), RLeg = d(44, 0, 10), LKnee = d(-62), RKnee = d(-62) }),
	-- hands on the hips
	proud = P({ Waist = d(7), Neck = d(6), LArm = d(-10, 0, -46), RArm = d(-10, 0, 46), LElbow = d(14, 0, 86), RElbow = d(14, 0, -86), LLeg = d(0, 0, -11), RLeg = d(0, 0, 11), LKnee = d(-3), RKnee = d(-3) }),
	-- in the air: lifted off the feet
	lifted = P({ Waist = d(8), Neck = d(12), LArm = d(66, 0, -72), RArm = d(66, 0, 72), LElbow = d(22), RElbow = d(22), LLeg = d(22, 0, -12), RLeg = d(-16, 0, 12), LKnee = d(-48), RKnee = d(-34) }),
}
M.ACTS = ACTS

-- how far its wings may go before the left and the right one pass through each other, by wing tier, in degrees: the arm back when
-- folded, up when open, up and down in a beat. tools/wing_reach.py prints this table from the wing files. (Wrapped round him, as they
-- were until 2026-12-23, the wide new ones stood in the cloud and before the lens.)
local REACH = {
	{ 26, 26, 32, -20 }, { 32, 26, 30, -26 }, { 36, 26, 28, -24 }, { 26, 26, 32, -24 }, { 48, 26, 26, -20 }, { 36, 26, 22, -26 },
	{ 54, 26, 28, -32 }, { 38, 26, 24, -20 }, { 36, 26, 24, -30 }, { 42, 20, 16, -32 }, { 36, 22, 18, -32 }, { 52, 26, 24, -32 },
	{ 38, 26, 20, -28 }, { 32, 26, 26, -26 }, { 30, 26, 26, -26 }, { 34, 22, 16, -32 },
}
local LAG = { Top = 0, Mid = 0.07, Bottom = 0.14 }

-- FaceControls values (0..1) of a dynamic head
local FACES: { [string]: { [string]: number } } = {
	calm = {},
	awe = { JawDrop = 0.75, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1, LeftOuterBrowRaiser = 1, RightOuterBrowRaiser = 1, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1 },
	laugh = { JawDrop = 0.6, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 1, RightCheekRaiser = 1, LeftEyeClosed = 0.4, RightEyeClosed = 0.4 },
	wince = { LeftEyeClosed = 0.85, RightEyeClosed = 0.55, LeftBrowLowerer = 1, RightBrowLowerer = 1, LeftLipStretcher = 0.8, RightLipStretcher = 0.8, JawDrop = 0.15 },
}

-- the marks: what each shape is made of (across, up, wide, high, colour; in blocks of 0.13 studs), and for each shape of a mark its
-- place round the head (across, up, toward the lens; studs), its size and its lean, `t` seconds after it began
local PINK, SUN, PALE = Color3.fromRGB(255, 92, 128), Color3.fromRGB(255, 214, 74), Color3.fromRGB(255, 244, 248)
local HEART = { { -2, 2.5, 2, 1, PINK }, { 2, 2.5, 2, 1, PINK }, { 0, 1, 7, 2, PINK }, { 0, -0.5, 5, 1, PINK }, { 0, -1.5, 3, 1, PINK }, { 0, -2.5, 1, 1, PINK }, { -2, 1.5, 1.1, 1.1, PALE } }
local STAR = { { 0, 0, 5.4, 1.6, SUN }, { 0, 0, 1.6, 5.4, SUN }, { 0, 0, 3.2, 3.2, SUN } }
-- the strokes of fright and the drop of sweat are drawn (2026-12-29: of bare glowing blocks they were a yellow bar and a blue cross): round
-- shapes in a dark edge, light above and deep below, with a glint. A shape: across, up, wide, high (studs), its turn in degrees, how round, its two tones
local INK = Color3.fromRGB(38, 24, 66)
local LIGHT, DEEP = Color3.fromRGB(255, 246, 168), Color3.fromRGB(255, 158, 26)
local ICE, BLUE = Color3.fromRGB(176, 238, 255), Color3.fromRGB(34, 124, 236)
local LINE = { { 0, 0.1, 0.2, 0.5, 0, 1, LIGHT, DEEP }, { 0, -0.29, 0.15, 0.15, 0, 1, LIGHT, DEEP } }
local LINE_GLINT = { { -0.035, 0.19, 0.05, 0.2, 0, 1, PALE, PALE } }
local DROP = { { 0, 0.127, 0.18, 0.18, 45, 0.16, ICE, BLUE }, { 0, 0, 0.36, 0.36, 0, 1, ICE, BLUE } } -- a circle, and a square on its corner for the point
local DROP_GLINT = { { -0.085, 0.03, 0.07, 0.13, 18, 1, PALE, PALE }, { 0.07, -0.09, 0.09, 0.05, -35, 1, ICE, ICE } }
local EDGE = 0.045 -- studs of the dark edge
local FIELD = 6 -- studs across of the unseen board they are drawn on
local function inOut(t: number, life: number): number -- there in a blink, gone in one
	return math.clamp(math.min(t / 0.09, (life - t) / 0.12), 0, 1)
end
local MARKS: { [string]: any } = {
	shock = { Life = 0.6, Drawn = LINE, Glint = LINE_GLINT, N = 3, At = function(t: number, i: number, clear: number)
		local a = (i - 2) * 0.72
		local pop = math.min(t / 0.16, 1)
		local r = clear + 0.12 + 0.45 * (1 - (1 - pop) ^ 3)
		return math.sin(a) * r, 0.1 + math.cos(a) * r, 0, inOut(t, 0.6) * (1 + 0.3 * math.sin(math.pi * pop)), -a
	end },
	sweat = { Life = 0.8, Drawn = DROP, Glint = DROP_GLINT, N = 1, At = function(t: number, _i: number)
		return 0.74 + 0.06 * t, 0.3 - 0.8 * t * t, 0, inOut(t, 0.8), -0.1 -- runs down beside the temple
	end },
	hearts = { Life = 1.7, Shape = HEART, N = 3, At = function(t: number, i: number)
		local s = t - 0.25 * (i - 1)
		return (if i == 3 then 0 else 1.8 * i - 2.65) + 0.16 * math.sin(s * 5 + i), 0.7 + 1.35 * s, 0.4, if s <= 0 then 0 else inOut(s, 1.15) * (0.7 + 0.12 * i), 0.22 * math.sin(s * 5 + i)
	end },
	stars = { Life = 2.6, Shape = STAR, N = 4, At = function(t: number, i: number)
		local a = 4.2 * t + i * math.pi / 2
		return 1.05 * math.cos(a), 0.85 + 0.1 * math.sin(2 * a), 0.6 * math.sin(a), 0.8 * inOut(t, 2.6), 2 * t
	end },
}
local BLOCK = 0.13

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- a copy of the character even though Roblox marks it as not to be copied
local function copyOf(char: Model): Model?
	local fixed = {}
	for _, x in char:GetDescendants() do
		if not x.Archivable then
			x.Archivable = true
			table.insert(fixed, x)
		end
	end
	local was = char.Archivable
	char.Archivable = true
	local c = char:Clone()
	char.Archivable = was
	for _, x in fixed do
		x.Archivable = false
	end
	return c
end

function M.New(space: CFrame, folder: Instance, calm: boolean): any
	local char = Players.LocalPlayer.Character
	local src = char and char:FindFirstChild("HumanoidRootPart")
	if not (char and src and src:IsA("BasePart")) then
		return nil
	end
	local model = copyOf(char)
	local root = model and model:FindFirstChild("HumanoidRootPart")
	local hum = model and model:FindFirstChildOfClass("Humanoid")
	if not (model and root and root:IsA("BasePart") and hum) then
		return nil
	end
	model.Name = "RevealDouble"
	for _, x in model:GetDescendants() do
		if x:IsA("LuaSourceContainer") or x:IsA("Sound") or x:IsA("ForceField") or x:IsA("BillboardGui") or x:IsA("Tool") or x:IsA("Animator") then
			x:Destroy()
		elseif x:IsA("BasePart") then
			x.CanCollide, x.CanQuery, x.CanTouch, x.Massless = false, false, false, true
			x.Anchored = x == root
			x.LocalTransparencyModifier = 0
		elseif x:IsA("Motor6D") then
			x.Transform = CFrame.identity
		elseif x:IsA("AnimationConstraint") then
			x.Transform = CFrame.identity
		end
	end
	hum.EvaluateStateMachine = false
	hum.RequiresNeck = false
	hum.BreakJointsOnDeath = false
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff

	local D: any = { Model = model, Root = root }
	local rig = BodyPose.Bind(model)
	D.Rig = rig
	local standY = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local head = model:FindFirstChild("Head") :: BasePart?
	local _, box = model:GetBoundingBox()
	D.Height = if head then standY + root.CFrame:PointToObjectSpace(head.Position).Y + head.Size.Y * 0.6 else math.min(box.Y, 6)
	local hand = (model:FindFirstChild("RightHand") or model:FindFirstChild("Right Arm")) :: BasePart?
	local other = (model:FindFirstChild("LeftHand") or model:FindFirstChild("Left Arm")) :: BasePart?
	local face = head and head:FindFirstChildOfClass("FaceControls")

	-- place
	local at = CFrame.identity
	function D.At(cf: CFrame)
		at = cf
	end
	function D.Place(): CFrame
		return at
	end

	-- pose: from the last one to the next, with the breath and the gaze on top
	local function poseOf(p: any): any
		return if type(p) == "table" then p else ACTS[p] or BodyPose.Get(p, rig)
	end
	local from, cur, goal = {}, table.clone(poseOf("stand")), poseOf("stand")
	local t, dur = 1, 1
	local react: string? = nil -- the reaction that runs
	local moved, movedFrom = Vector3.zero, Vector3.zero -- how far it has taken him from his place
	local more: any = nil
	local moreK = 0
	local tremble = 0
	function D.Act(p: any, seconds: number?, add: any?)
		from, movedFrom = table.clone(cur), moved
		t, dur = 0, math.max(seconds or 0.25, 0.01)
		react = if type(p) == "string" and BodyPose.REACTIONS[p] then p else nil
		if not react then
			goal = poseOf(p)
		elseif seconds == 0 then
			t, movedFrom = BodyPose.ReactSeconds(p), Vector3.zero
		end
		more = add
		moreK = 0
	end
	function D.Tremble(k: number)
		tremble = if calm then 0 else k
	end
	function D.Face(name: string)
		if face then
			for _, f in FACES do
				for k in f do
					pcall(function()
						(face :: any)[k] = (FACES[name] or FACES.calm)[k] or 0
					end)
				end
			end
		end
	end

	local gaze: any = nil
	local yaw, pitch = 0, 0
	function D.Gaze(p: any)
		gaze = p
	end

	-- wings
	local joints: { { m: Motor6D, side: number, lag: number, outer: boolean, f: number, s: number } } = {}
	local wings = model:FindFirstChild("ConstellationWings")
	local fold = if wings and wings:IsA("Model") then WingRig.Of(wings) else nil -- a folding pair: the shared driver has it
	local does = { Mode = "ride", Calm = calm }
	if wings then
		for _, x in wings:GetDescendants() do
			if not fold and x:IsA("Motor6D") and (x.Name == "Seg" or x.Name == "Flap") then
				local p = x.Part1
				local side = p and p:GetAttribute("Side")
				local layer = p and p:GetAttribute("Layer")
				table.insert(joints, { m = x, side = if type(side) == "number" then side elseif x.C0.Position.X >= 0 then 1 else -1,
					lag = (LAG :: any)[layer or "Top"] or 0, outer = p ~= nil and p:GetAttribute("Seg") == "Outer", f = 0, s = 40 })
			elseif x:IsA("ParticleEmitter") and x.Name == "Thrust" or x:IsA("Trail") then
				(x :: any).Enabled = false
			end
		end
	end
	local reach = REACH[tonumber(Players.LocalPlayer:GetAttribute("EquippedWingTier")) or 1] or REACH[1]
	-- the wings' two segments in degrees: inner flap, inner sweep, outer flap, outer sweep (flap + = tip up, sweep + = back)
	local poses: { [string]: { number } } = {
		fold = { -8, reach[1], 6, 24 },
		open = { reach[2], -10, 10, -4 },
		beat = { (reach[3] + reach[4]) / 2, 8, 0, 6 },
	}
	local swing = (reach[3] - reach[4]) / 2
	local mode, beatT, snap = "fold", 0, false
	function D.Wings(m: string, now: boolean?)
		snap = snap or now == true
		if m ~= mode then
			mode, beatT = m, 0
		end
	end

	function D.HeadAt(): Vector3
		return if head then head.Position else (space * at).Position + V(0, D.Height * 0.88, 0)
	end
	function D.HandAt(left: boolean?): Vector3
		local hand = if left then other else hand
		return if hand then hand.Position else (space * at).Position + V(0, D.Height * 0.55, 0)
	end

	local marks: { any } = {}
	local clear = 0.85 -- how far his hair or hat stands up over the middle of his head: the strokes pop up beyond it
	for _, x in model:GetChildren() do
		local h = x:IsA("Accessory") and x:FindFirstChild("Handle")
		if head and h and h:IsA("BasePart") then
			local up = head.CFrame:PointToObjectSpace(h.Position)
			if math.abs(up.X) < 1 and up.Y > 0 then
				clear = math.clamp(up.Y + h.Size.Y / 2, clear, 1.5)
			end
		end
	end
	-- one mark as a picture: every shape first a little larger in ink, then in its tones, then the glints
	local function drawn(def: any, where: () -> Vector3): any
		local p = Instance.new("Part")
		p.Name, p.Transparency, p.Size = "Mark", 1, V(0.1, 0.1, 0.1)
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Position, p.Parent = where(), folder
		local g = Instance.new("BillboardGui")
		g.Size, g.LightInfluence, g.StudsOffset, g.Adornee = UDim2.fromScale(FIELD, FIELD), 0, V(0, 0, 1.2), p -- (before his hair)
		g.Parent = p
		local items: { Frame } = {}
		for i = 1, def.N do
			local item = Instance.new("Frame")
			item.BackgroundTransparency, item.AnchorPoint, item.Visible, item.Parent = 1, Vector2.new(0.5, 0.5), false, g
			for z, set in { def.Drawn, def.Drawn, def.Glint } do
				for _, s in set do
					local more = if z == 1 then 2 * EDGE else 0
					local f = Instance.new("Frame")
					f.AnchorPoint, f.Position, f.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5 + s[1], 0.5 - s[2]), UDim2.fromScale(s[3] + more, s[4] + more) -- (the item is one stud wide)
					f.BorderSizePixel, f.Rotation, f.ZIndex, f.BackgroundColor3 = 0, s[5], z, if z == 1 then INK else PALE
					local round = Instance.new("UICorner")
					round.CornerRadius, round.Parent = UDim.new(if s[6] == 1 then 0.5 else s[6], 0), f
					if z == 2 then
						local tone = Instance.new("UIGradient")
						tone.Color, tone.Rotation, tone.Parent = ColorSequence.new(s[7], s[8]), 90 - s[5], f
					elseif z == 3 then
						f.BackgroundColor3 = s[7]
					end
					f.Parent = item
				end
			end
			items[i] = item
		end
		return { Def = def, T = 0, Board = p, Items = items, Where = where }
	end
	function D.Mark(kind: string, where: (() -> Vector3)?)
		local def = MARKS[kind]
		if not def then
			return
		end
		if def.Drawn then
			table.insert(marks, drawn(def, where or D.HeadAt))
			return
		end
		local parts: { { BasePart } } = {}
		for i = 1, def.N do
			parts[i] = {}
			for _, b in def.Shape do
				local p = Instance.new("Part")
				p.Name = "Mark"
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
				p.Material, p.Color = Enum.Material.SmoothPlastic, b[5]
				p.Transparency = 1
				p.Parent = folder
				table.insert(parts[i], p)
			end
		end
		table.insert(marks, { Def = def, T = 0, Parts = parts, Where = where or D.HeadAt })
	end
	local function stepMarks(dt: number)
		local cam = (workspace.CurrentCamera :: Camera).CFrame.Rotation
		for n = #marks, 1, -1 do
			local m = marks[n]
			m.T += dt
			local over = m.T >= m.Def.Life
			if m.Board then
				m.Board.Position = m.Where()
				for i, item in m.Items do
					local x, y, _, k, lean = m.Def.At(m.T, i, clear)
					item.Visible = k > 0.02
					item.Position, item.Size, item.Rotation = UDim2.fromScale(0.5 + x / FIELD, 0.5 - y / FIELD), UDim2.fromScale(k / FIELD, k / FIELD), -math.deg(lean)
				end
				if over then
					m.Board:Destroy()
				end
			end
			for i, blocks in m.Parts or {} do
				local x, y, z, k, lean = m.Def.At(m.T, i)
				local face = CFrame.new(m.Where()) * cam * CFrame.new(x, y, z) * CFrame.Angles(0, 0, lean)
				for j, p in blocks do
					local b = m.Def.Shape[j]
					local s = BLOCK * k
					if over then
						p:Destroy()
					else
						p.Transparency = if k > 0.02 then 0 else 1
						p.Size = Vector3.new(math.max(b[3] * s, 0.05), math.max(b[4] * s, 0.05), math.max((1.6 + 0.12 * j) * s, 0.05)) -- each a hair deeper than the last: no two fronts in one plane
						p.CFrame = face * CFrame.new(b[1] * s, b[2] * s, 0)
					end
				end
			end
			if over then
				table.remove(marks, n)
			end
		end
	end

	-- before the camera: where it stands
	function D.Step(dt: number)
		root.CFrame = space * at * CFrame.new(0, standY, 0)
		if #marks > 0 then
			stepMarks(dt)
		end
	end

	-- the engine makes the trunk of anything with a Humanoid solid once it is in the world: the copy stands inside the real one, and in
	-- the training that threw him out of the hub, thousands of studs, about once in eight visits (2026-12-26; Cine/Sets does the same)
	local trunk: { BasePart } = {}
	for _, n in { "Head", "Torso", "UpperTorso", "LowerTorso", "HumanoidRootPart" } do
		local x = model:FindFirstChild(n)
		if x and x:IsA("BasePart") then
			table.insert(trunk, x)
		end
	end

	local clock = 0
	local extra: any = {}
	-- in PreSimulation, where joint transforms count
	function D.Pose(dt: number)
		for _, x in trunk do
			if x.CanCollide then
				x.CanCollide = false
			end
		end
		if not rig or not model.Parent then
			return
		end
		clock += dt
		moreK = math.min(1, moreK + dt * 6)
		if react then
			t += dt
			moved = BodyPose.React(react, t, from, cur, calm) + movedFrom * (1 - smooth(t / 0.3))
		else
			t = math.min(1, t + dt / dur)
			BodyPose.Mix(from, goal, smooth(t), cur)
			moved = movedFrom * (1 - smooth(t))
		end
		-- the head and the chest turn to the point; the neck carries most of it
		local gy, gp = 0, 0
		if gaze then
			local p = if type(gaze) == "function" then gaze() else gaze
			if p then
				local l = (at * CFrame.new(0, D.Height * 0.88, 0)):PointToObjectSpace(p)
				gy = math.clamp(math.atan2(-l.X, -l.Z), -1.25, 1.25)
				gp = math.clamp(math.atan2(l.Y, math.sqrt(l.X * l.X + l.Z * l.Z)), -0.6, 0.95)
			end
		end
		local a = 1 - math.exp(-dt * 9)
		yaw += (gy - yaw) * a
		pitch += (gp - pitch) * a
		local breath = if calm then 0 else math.sin(clock * 2.3)
		local sh = tremble * 0.035
		local sx, sy = sh * math.sin(clock * 47), sh * math.sin(clock * 41 + 1)
		table.clear(extra)
		extra.RootMove = moved
		extra.Neck = V(pitch * 0.6 + sx, yaw * 0.62, sy)
		extra.Waist = V(pitch * 0.18 + 0.018 * breath + sy, yaw * 0.3, sx)
		extra.LArm = V(0.02 * breath + sx * 1.4, 0, -0.012 * breath)
		extra.RArm = V(0.02 * breath - sy * 1.4, 0, 0.012 * breath)
		if more then
			for k, v in more do
				extra[k] = (extra[k] or Vector3.zero) + v * moreK
			end
		end
		BodyPose.Apply(rig, cur, 1, extra)

		if fold then
			-- beating he flies when his body lies in the air, and hovers when he stands in it
			does.Mode = if mode == "open" then "flare" elseif mode ~= "beat" then "ride" elseif model:GetPivot().UpVector.Y < 0.75 then "fly" else "hover"
			if snap then
				fold.born, snap = true, false
			end
			WingRig.Step(fold, does, dt, os.clock(), true)
		elseif #joints > 0 then
			beatT += dt
			local w = poses[mode] or poses.fold
			local k = if snap then 1 else 1 - math.exp(-dt * (if mode == "open" then 13 else 7))
			snap = false
			for _, j in joints do
				local f, s = if j.outer then w[3] else w[1], if j.outer then w[4] else w[2]
				if mode == "beat" and not calm then
					local ph = (beatT * 1.35 - j.lag - (if j.outer then 0.13 else 0)) * 2 * math.pi
					f += (if j.outer then 0.68 else 1) * swing * math.cos(ph)
					s += 9 * math.sin(ph)
				elseif not calm then
					f += 2.2 * math.sin(clock * 2.1 - j.lag * 6) + tremble * 7 * math.sin(clock * 29 - j.lag * 20)
				end
				j.f += (f - j.f) * k
				j.s += (s - j.s) * k
				j.m.Transform = CFrame.Angles(0, -j.side * math.rad(j.s), 0) * CFrame.Angles(0, 0, j.side * math.rad(j.f))
			end
		end
	end

	function D.Destroy()
		model:Destroy()
	end

	D.Face("calm") -- the copy may have been taken in the middle of a blink
	model.Parent = folder
	return D
end

return M
