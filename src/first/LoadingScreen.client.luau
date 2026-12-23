--!strict
-- LoadingScreen (Day 17, owner: "Add a loading screen"): a LocalScript in ReplicatedFirst, so it is up before anything
-- else replicates. It replaces Roblox's default screen and waits until the game is ready: the place loaded, the
-- character, the save (DataLoaded), the client controllers (ClientBootstrap's ClientModules attribute) and the hub's
-- assets (ContentProvider: the HubIsland model and the UI icons). Then it sets the LocalPlayer attribute LoadingReady
-- (FlightClient asks for a new player's intro flight on it), holds behind the block clouds of UI/CloudCover until that
-- flight is in the air (IntroPending / ActiveState), and they tear open onto the game. Never blocks: SKIP shows after
-- SKIP_AFTER seconds and every wait gives up at HARD_TIMEOUT.
-- The look is review board v7 (qa/canvas/8-loading-screen/v7-3d-flight, owner 2026-12-21): a lit sky picture, clouds
-- drifting past in depth, the sculpted name with its wings (logo v6; "Keep the title screen text there": it stays up to
-- the end), one glossy bar with the percent, and the player's own avatar flying the climb in 3D: a copy of their real
-- character with its real wings in the flight pose, in a ViewportFrame, coming in from far off, weaving nearer and
-- farther, banking into its turns. At 100% it levels out, turns to the camera and flies into it: a white flash, and behind
-- it the wall of clouds he has flown into. Pictures: tools/loading_art.py (ids below).
-- Every decoration is built and moved inside a pcall: a fault there loses that one piece with a warning, never the
-- screen's waits, LoadingReady or its way out. Scale-only layout, phone and PC.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local HARD_TIMEOUT = 30 -- s: the loading waits give up by then, whatever is still missing
local SKIP_AFTER = 8 -- s before SKIP shows
local PRELOAD_MAX = 10 -- s the asset preload may hold the screen
local INTRO_HOLD = 8 -- s to wait under the white for a new player's intro flight to take off
local WINGS_WAIT = 6 -- s after the character to wait for its wings before the flyer is copied without them
local FADE = 0.3 -- s the white flash takes to thin out
local WHITE = Color3.new(1, 1, 1)
local INK = Color3.fromRGB(14, 28, 96)
local ASSETS: { [string]: string } = { -- tools/loading_art.py, uploaded with tools/ui_upload.py (also in UIAssetIds)
	sky = "rbxassetid://75521455679890", bankF = "rbxassetid://125754120011690", smallF = "rbxassetid://114920802389446",
	midF = "rbxassetid://121690547014789", mid = "rbxassetid://111607689496650", big = "rbxassetid://86241435092926",
	near = "rbxassetid://73243432103304", text = "rbxassetid://138824839099041", wing = "rbxassetid://129272094595907",
	stripes = "rbxassetid://71818470205125", digits = "rbxassetid://117066528869550",
}
-- the percent in the name's letters: load_digits (tools/art/title_font.py loading), every cell CELL px high. Character ->
-- { x, width, step to the next in cell heights }; PEN = from the pen back to a cell's left edge. The word Skip is below them
local CELL, PEN = 139, 0.0904
local DIGITS: { [string]: { number } } = {
	["0"] = { 0, 88, 0.4505 }, ["1"] = { 88, 68, 0.3016 }, ["2"] = { 156, 88, 0.4513 }, ["3"] = { 244, 88, 0.4505 }, ["4"] = { 332, 87, 0.4387 }, ["5"] = { 419, 80, 0.3927 },
	["6"] = { 499, 83, 0.4150 }, ["7"] = { 582, 83, 0.4157 }, ["8"] = { 665, 86, 0.4313 }, ["9"] = { 751, 83, 0.4150 }, ["%"] = { 834, 112, 0.6210 },
}
local SHAPE: { [string]: number } = { bankF = 145 / 1024, smallF = 93 / 424, midF = 139 / 524, mid = 233 / 900, big = 328 / 1024, near = 257 / 716 } -- height / width
-- clouds: { picture, place, foot, width, speed } in screen heights. All slide down and to the left, because the player
-- climbs to the right: far ones slow, near ones quick
local FAR = { { "bankF", 0, 0.80, 1.5, 0.010 }, { "bankF", 1.25, 0.83, 1.6, 0.010 }, { "smallF", 0.2, 0.56, 0.26, 0.016 }, { "smallF", 1.5, 0.62, 0.30, 0.016 }, { "midF", 0.95, 0.66, 0.34, 0.018 } }
local MID = { { "mid", 0.1, 0.97, 0.62, 0.045 }, { "big", 0.85, 1.03, 0.74, 0.05 }, { "mid", 1.75, 0.98, 0.6, 0.045 } }
local FRONT = { { "big", -0.2, 1.20, 1.0, 0.11 }, { "big", 1.15, 1.23, 1.1, 0.11 } }
local RUSH = { { "near", 0.3, 1.16, 1.3, 0.55 }, { "near", 1.9, 1.18, 1.5, 0.62 } } -- only along the bottom edge
-- the logo: pieces placed in the 1920-wide render they were cut from (x from its centre), LOGO_Z screen heights a pixel
local LOGO_Z = 0.69 / 1080
local LOGO_TEXT = { -651, 239, 1302, 609 }
local LOGO_WING = { 312, 139, 514, 694 }
local LOGO_MY, LOGO_SX, LOGO_SY = 490, 330, 60 -- the render's middle row; each wing turns about (SX, SY) from the middle
-- the flight, in screen heights: the camera sits at the origin and looks down -z; a point at depth d shows at
-- (A/2 + x/d, HY - y/d), so the camera's field of view is 2 atan(HY)
local HY, DREF, RUSH_T, FIG_K = 0.5, 1.75, 1.7, 0.30
local FOV = math.deg(2 * math.atan(HY))
local LEAN = CFrame.Angles(math.rad(-35), 0, 0) -- the game's flight lean (55 degrees off the corridor, which climbs 20)
local function V(x: number, y: number?, z: number?): Vector3
	return Vector3.new(x, y or 0, z or 0)
end
-- BodyPose.POSES.flight and its joint names (BodyPose cannot be required before the client scripts arrive)
local FLIGHT: { [string]: Vector3 } = { LArm = V(-0.45, 0, -0.3), RArm = V(-0.45, 0, 0.3), LElbow = V(0.25), RElbow = V(0.25), LLeg = V(-0.15, 0, -0.08), RLeg = V(-0.15, 0, 0.08), LKnee = V(-0.3), RKnee = V(-0.3), Neck = V(0.55), Waist = V(0.1) }
local KIND: { [string]: string } = {
	LeftShoulder = "LArm", ["Left Shoulder"] = "LArm", RightShoulder = "RArm", ["Right Shoulder"] = "RArm",
	LeftElbow = "LElbow", RightElbow = "RElbow", LeftHip = "LLeg", ["Left Hip"] = "LLeg", RightHip = "RLeg",
	["Right Hip"] = "RLeg", LeftKnee = "LKnee", RightKnee = "RKnee", Neck = "Neck", Waist = "Waist",
}
-- WingMotion's feather beat in "fly" (posture + beat, per layer), at the board's beat of 0.576 s
local BEAT_HZ, HALF, DOWN = 1.74, 30, 0.38
local SET_BEATS, GLIDE, RUSH_BEAT, BOB = 4, 0.8, 1.44, 0.28 -- beats in a set, then a glide (s); the rush beats faster; studs a beat lifts him
local STROKE = Vector3.new(0, -math.sin(math.rad(55)), math.cos(math.rad(55)))
local LAYERS: { [string]: { lag: number, amp: number } } = { Top = { lag = 0, amp = 1 }, Mid = { lag = 0.07, amp = 0.85 }, Bottom = { lag = 0.14, amp = 0.75 } }
local EDGE_MAX = 4 -- pixels at 1080 lines
local EDGE_DIRS = { Vector2.new(1, 0), Vector2.new(-1, 0), Vector2.new(0, 1), Vector2.new(0, -1) }
local CORNERS = { Vector3.new(1, 1, 1), Vector3.new(1, 1, -1), Vector3.new(1, -1, 1), Vector3.new(1, -1, -1), Vector3.new(-1, 1, 1), Vector3.new(-1, 1, -1), Vector3.new(-1, -1, 1), Vector3.new(-1, -1, -1) }

type Link = { part: number, from: number, mode: number, a: CFrame, b: CFrame, q: CFrame, qi: CFrame, kind: string?, side: number, layer: string, outer: boolean, spin: number?, wing: boolean }
type Rig = { world: WorldModel, parts: { BasePart }, cfs: { CFrame }, links: { Link } }
type Cloud = { label: any, place: number, foot: number, w: number, speed: number, slope: number, shape: number }

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local t0 = os.clock()
local STUDIO = RunService:IsStudio()

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o: any = Instance.new(class)
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function cl(v: number, a: number?, b: number?): number
	return math.clamp(v, a or 0, b or 1)
end
local function io(k: number): number
	return k * k * (3 - 2 * k)
end
local function back(k: number): number
	return 1 + 2.2 * (k - 1) ^ 3 + 1.2 * (k - 1) ^ 2
end
-- a decoration may fail, the screen may not: the fault is logged and the script goes on
local function safely(what: string, fn: () -> ())
	local ok, err = pcall(fn)
	if not ok then
		warn("[LoadingScreen] " .. what .. " failed: " .. tostring(err))
	end
end

---------------------------------------------------------------------------------------------------------- build
local gui = make("ScreenGui", {
	Name = "LoadingScreen", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = 1000,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, nil)
local root = make("Frame", { Name = "Root", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0, Active = true }, gui)
-- until the sky picture arrives: its own colours as a gradient
make("UIGradient", { Rotation = 90, Color = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(14, 88, 226)), ColorSequenceKeypoint.new(0.3, Color3.fromRGB(38, 138, 250)),
	ColorSequenceKeypoint.new(0.62, Color3.fromRGB(112, 200, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(226, 246, 255)),
}) }, root)
local function image(name: string, z: number, parent: Instance?): any
	return make("ImageLabel", { Name = name, BackgroundTransparency = 1, BorderSizePixel = 0, Image = ASSETS[name] or "", ImageTransparency = 1, ZIndex = z, Size = UDim2.fromScale(0, 0) }, parent or root)
end
local pics: { any } = {} -- every picture, to fade in once they are here
local sky = image("sky", 1)
sky.Size, sky.ScaleType = UDim2.fromScale(1, 1), Enum.ScaleType.Crop
table.insert(pics, sky)
local clouds: { Cloud } = {}
local function layer(list: { { any } }, z: number, slope: number)
	for _, c in list do
		local label = image(c[1], z)
		table.insert(pics, label)
		table.insert(clouds, { label = label, place = c[2], foot = c[3], w = c[4], speed = c[5], slope = slope, shape = SHAPE[c[1]] })
	end
end
layer(FAR, 2, 0.02)
-- haze over the far clouds, so the near ones stand in front of air
local haze = make("Frame", { Name = "Haze", Position = UDim2.fromScale(0, 0.6), Size = UDim2.fromScale(1, 0.4), BackgroundColor3 = Color3.fromRGB(222, 243, 255), BorderSizePixel = 0, ZIndex = 3 }, root)
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.62, 0.08), NumberSequenceKeypoint.new(1, 0) }) }, haze)
layer(MID, 4, 0.05)
-- the flyer: one ViewportFrame for the avatar, four behind it tinted ink and shifted a little, for its dark edge
local FLY_Z, FLY_TOP = 5, 40
local views: { any } = {}
for i = 1, 5 do
	views[i] = make("ViewportFrame", {
		Name = if i == 5 then "Flyer" else "FlyerEdge", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0,
		Ambient = Color3.fromRGB(238, 240, 250), LightColor = Color3.fromRGB(255, 248, 232), ZIndex = FLY_Z,
		ImageColor3 = if i == 5 then WHITE else INK, Visible = false,
	}, root)
end
local cam = make("Camera", { FieldOfView = FOV, CFrame = CFrame.new() }, views[5])
for _, v in views do
	v.CurrentCamera = cam
end
-- the logo: the wings behind (the left one is the picture mirrored), the name in front
local logo = make("Frame", { Name = "Logo", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 10 }, root)
local wings: { { pivot: any, img: any, m: number } } = {}
for _, m in { 1, -1 } do
	local pivot = make("Frame", { Name = "WingPivot", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 10 }, logo)
	local img = image("wing", 10, pivot)
	if m < 0 then -- a negative rect width mirrors the picture
		img.ImageRectOffset, img.ImageRectSize = Vector2.new(514, 0), Vector2.new(-514, 694)
	end
	table.insert(wings, { pivot = pivot, img = img, m = m })
end
local title = image("text", 11, logo)
layer(FRONT, 12, 0.07)
layer(RUSH, 13, 0.05)
-- the bar: a white rim with a soft shadow, an ink ring, a dark blue well and the gold fill, with the percent on it
local bar = make("Frame", { Name = "Bar", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 20 }, root)
local function pill(name: string, color: Color3, z: number, parent: Instance?): any
	local f = make("Frame", { Name = name, BackgroundColor3 = color, BorderSizePixel = 0, ZIndex = z }, parent or bar)
	make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	return f
end
local barShadow = pill("Shadow", Color3.fromRGB(10, 40, 130), 20)
barShadow.BackgroundTransparency = 0.65
local rim = pill("Rim", WHITE, 21)
local ring = pill("Ring", INK, 22)
local well = pill("Well", WHITE, 23)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(20, 42, 126), Color3.fromRGB(43, 86, 200)) }, well)
local fill = make("CanvasGroup", { Name = "Fill", BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 24 }, bar) -- clips the stripes to the pill
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, fill)
local gold = make("Frame", { Name = "Gold", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0, ZIndex = 24 }, fill)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 233, 90)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(255, 194, 31)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 138, 18)) }) }, gold)
local stripes = make("ImageLabel", { Name = "Stripes", BackgroundTransparency = 1, Image = ASSETS.stripes, ImageTransparency = 0.8, ScaleType = Enum.ScaleType.Tile, ZIndex = 25 }, fill)
local gloss = pill("Gloss", WHITE, 26, fill)
gloss.BackgroundTransparency = 0.45
local percent = make("Frame", { Name = "Percent", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 27 }, bar) -- a square, one cell high
local letters = {}
for i = 1, 4 do
	letters[i] = make("ImageLabel", { Name = "Letter", BackgroundTransparency = 1, Image = ASSETS.digits, Visible = false, ZIndex = 27 }, percent)
end
local written = -1
local function writePercent(n: number)
	if n == written then
		return
	end
	written = n
	local word, x = n .. "%", 0.5
	for ch in string.gmatch(word, ".") do
		x -= DIGITS[ch][3] / 2
	end
	for i, im in letters do
		local d = DIGITS[string.sub(word, i, i)]
		im.Visible = d ~= nil
		if d then
			im.ImageRectOffset, im.ImageRectSize = Vector2.new(d[1], 0), Vector2.new(d[2], CELL)
			im.Position, im.Size = UDim2.fromScale(x - PEN, 0), UDim2.fromScale(d[2] / CELL, 1)
			x += d[3]
		end
	end
end
local skip = make("TextButton", {
	Name = "Skip", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.06), Size = UDim2.fromScale(0.14, 0.06), Text = "",
	BackgroundColor3 = INK, BackgroundTransparency = 0.2, AutoButtonColor = true, Visible = false, ZIndex = 45,
}, root)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, skip)
make("UIAspectRatioConstraint", { AspectRatio = 3 }, skip)
make("ImageLabel", {
	Name = "Word", BackgroundTransparency = 1, Image = ASSETS.digits, ImageRectOffset = Vector2.new(0, CELL), ImageRectSize = Vector2.new(228, CELL),
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(228 / CELL * 0.86 / 3, 0.86), ZIndex = 46,
}, skip)
-- the way out: a white sheet over everything (see-through until the end)
local cover = make("Frame", { Name = "Cover", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 50 }, gui)

gui.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()

-- the pictures fade in once they are here (at most 3 s); the name's entrance starts then
local artAt: number? = nil
task.spawn(function()
	local ids = {}
	for _, id in ASSETS do
		local im = Instance.new("ImageLabel") -- asked with a label: an id alone answers Failure
		im.Image = id
		table.insert(ids, im)
	end
	local done = false
	task.delay(3, function()
		done = true
	end)
	task.spawn(function()
		pcall(function()
			ContentProvider:PreloadAsync(ids)
		end)
		done = true
	end)
	while not done do
		task.wait(0.05)
	end
	artAt = os.clock()
end)

---------------------------------------------------------------------------------------------------------- the flyer
-- a copy of the character to pose by hand: every part anchored and placed each frame from the joints it had, walked out
-- from the HumanoidRootPart (Motor6D / AnimationConstraint: C0 * turn * C1^-1; welds: the offset they held)
local function copyOf(char: Model): Model
	local fixed = {}
	for _, d in char:GetDescendants() do
		if not d.Archivable then
			d.Archivable = true
			table.insert(fixed, d)
		end
	end
	local was = char.Archivable
	char.Archivable = true
	local c = char:Clone()
	char.Archivable = was
	for _, d in fixed do
		d.Archivable = false
	end
	return c
end

local function rigOf(c: Model, world: WorldModel): Rig?
	local hrp = c:FindFirstChild("HumanoidRootPart")
	if not (hrp and hrp:IsA("BasePart")) then
		return nil
	end
	local index: { [BasePart]: number } = {}
	local parts: { BasePart } = {}
	local function add(p: BasePart): number
		if not index[p] then
			table.insert(parts, p)
			index[p] = #parts
		end
		return index[p]
	end
	add(hrp)
	-- the joints: { part0, part1, c0, c1, is a motor, instance }
	local joints: { { any } } = {}
	for _, d in c:GetDescendants() do
		local j = d :: any
		if d:IsA("Motor6D") and j.Part0 and j.Part1 then
			table.insert(joints, { j.Part0, j.Part1, j.C0, j.C1, true, d })
		elseif d:IsA("AnimationConstraint") and j.Attachment0 and j.Attachment1 and j.Attachment0.Parent and j.Attachment1.Parent then
			table.insert(joints, { j.Attachment0.Parent, j.Attachment1.Parent, j.Attachment0.CFrame, j.Attachment1.CFrame, true, d })
		elseif d:IsA("JointInstance") and j.Part0 and j.Part1 then
			table.insert(joints, { j.Part0, j.Part1, CFrame.identity, CFrame.identity, false, d })
		elseif d:IsA("WeldConstraint") and j.Part0 and j.Part1 then
			table.insert(joints, { j.Part0, j.Part1, CFrame.identity, CFrame.identity, false, d })
		elseif d:IsA("RigidConstraint") and j.Attachment0 and j.Attachment1 and j.Attachment0.Parent and j.Attachment1.Parent then
			table.insert(joints, { j.Attachment0.Parent, j.Attachment1.Parent, CFrame.identity, CFrame.identity, false, d })
		end
	end
	local links: { Link } = {}
	local known: { [BasePart]: boolean } = { [hrp] = true }
	local grew = true
	while grew do -- breadth first from the root: each part hangs from the first known part it is joined to
		grew = false
		for _, j in joints do
			local p0, p1, c0, c1, motor, inst = j[1], j[2], j[3], j[4], j[5], j[6]
			if p0:IsA("BasePart") and p1:IsA("BasePart") and (known[p0] == true) ~= (known[p1] == true) then
				local fromP0 = known[p0] == true
				local from, part = if fromP0 then p0 else p1, if fromP0 then p1 else p0
				local link: Link = { part = add(part), from = add(from), mode = 0, a = from.CFrame:Inverse() * part.CFrame, b = CFrame.identity, q = CFrame.identity, qi = CFrame.identity, side = 1, layer = "Top", outer = false, wing = false }
				if motor then
					link.mode = if fromP0 then 1 else 2
					link.a, link.b = if fromP0 then c0 else c1, if fromP0 then c1:Inverse() else c0:Inverse()
					link.kind = KIND[inst.Name]
					link.q, link.qi = c0.Rotation, c0.Rotation:Inverse()
					if inst.Name == "Seg" or inst.Name == "Flap" then
						local side = p1:GetAttribute("Side")
						local lay = p1:GetAttribute("Layer")
						link.wing = true
						link.side = if typeof(side) == "number" then side else (if c0.Position.X >= 0 then 1 else -1)
						link.layer = if type(lay) == "string" and LAYERS[lay] then lay else "Top"
						link.outer = p1:GetAttribute("Seg") == "Outer"
					elseif inst.Name == "Spin" then
						local sp = p1:GetAttribute("Spin")
						link.spin = if typeof(sp) == "number" then sp else 1
					end
				end
				table.insert(links, link)
				known[part] = true
				grew = true
			end
		end
	end
	-- what nothing joins rides on the root as it is
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") and not known[d] then
			table.insert(links, { part = add(d), from = 1, mode = 0, a = hrp.CFrame:Inverse() * d.CFrame, b = CFrame.identity, q = CFrame.identity, qi = CFrame.identity, side = 1, layer = "Top", outer = false, wing = false })
		end
	end
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
		elseif d:IsA("JointInstance") or d:IsA("Constraint") or d:IsA("WeldConstraint") or d:IsA("LuaSourceContainer") or d:IsA("ParticleEmitter")
			or d:IsA("Trail") or d:IsA("Beam") or d:IsA("BillboardGui") or d:IsA("Sound") or d:IsA("Light") or d:IsA("ForceField") then
			d:Destroy()
		elseif d:IsA("Humanoid") then
			d.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		end
	end
	c.Parent = world
	return { world = world, parts = parts, cfs = table.create(#parts, CFrame.identity), links = links }
end

local function beatCurve(ph: number): number
	return if ph < DOWN then math.cos(math.pi * ph / DOWN) else -math.cos(math.pi * (ph - DOWN) / (1 - DOWN))
end
local function upBump(ph: number): number
	return if ph < DOWN then 0 else math.sin(math.pi * (ph - DOWN) / (1 - DOWN))
end
-- the motion this frame (fly() sets it): where the beat is (in beats), how strongly the wings beat (0 = gliding), and
-- the body's small answer to each beat, added to the flight pose (BodyPose.FlightAdd, in radians)
local beats, beatW = 0, 1
local ADD: { [string]: Vector3 } = {}
-- the turn a joint holds this frame: the flight pose on the body, WingMotion's feather beat on the wings
local function turnOf(l: Link, now: number): CFrame
	if l.kind and FLIGHT[l.kind] then
		local a = FLIGHT[l.kind] + (ADD[l.kind] or Vector3.zero)
		return l.qi * CFrame.Angles(a.X, a.Y, a.Z) * l.q
	elseif l.wing then
		local L = LAYERS[l.layer]
		local ph = (beats - L.lag * BEAT_HZ) % 1
		local twist = if ph < DOWN then -8 * math.sin(math.pi * ph / DOWN) else 12 * upBump(ph)
		local gf, gs, fB, sB, tw
		if l.outer then
			local phO = (ph - 0.12) % 1
			gf, gs, fB, sB, tw = 4, 6, 0.55 * HALF * beatCurve(phO) - 22 * upBump(phO), 16 * upBump((ph - 0.08) % 1), twist * 0.5
		else
			gf, gs, fB, sB, tw = 8, 22, HALF * beatCurve(ph), 10 * upBump(ph), twist
		end
		fB, sB, tw = fB * beatW, sB * beatW, tw * beatW -- a glide holds the wings out in the posture
		local f, s = math.rad(gf * L.amp), math.rad(gs * L.amp + sB)
		local cf = CFrame.Angles(0, -l.side * s, 0) * CFrame.Angles(0, 0, l.side * f)
		return CFrame.fromAxisAngle(STROKE, l.side * math.rad(fB * L.amp)) * cf * CFrame.Angles(math.rad(tw), 0, 0)
	elseif l.spin then
		return CFrame.Angles(0, 0, now * l.spin)
	end
	return CFrame.identity
end

local function place(rig: Rig, rootCF: CFrame, now: number)
	local cfs = rig.cfs
	cfs[1] = rootCF
	for _, l in rig.links do
		local base = cfs[l.from]
		if l.mode == 0 then
			cfs[l.part] = base * l.a
		elseif l.mode == 1 then
			cfs[l.part] = base * l.a * turnOf(l, now) * l.b
		else
			cfs[l.part] = base * l.a * turnOf(l, now):Inverse() * l.b
		end
	end
	rig.world:BulkMoveTo(rig.parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

-- the five copies, the posed body's centre (root space) and its height in studs, which sets its size on screen
local rigs: { Rig } = {}
local centre, fig = Vector3.zero, 6
local flyAt: number? = nil -- when the flyer started coming in
local function buildFlyer(char: Model)
	local made: { Rig } = {}
	for i = 1, 5 do
		local rig = rigOf(copyOf(char), make("WorldModel", {}, views[i]))
		if not rig then
			return
		end
		made[i] = rig
	end
	local r = made[5]
	place(r, CFrame.identity, 0)
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	local ylo, yhi = 1e9, -1e9
	for i, p in r.parts do
		if p.Transparency < 0.95 then
			local cf, h = r.cfs[i], p.Size / 2
			for _, k in CORNERS do
				local w = cf * (h * k)
				lo, hi = lo:Min(w), hi:Max(w)
				local y = (LEAN * w).Y -- its height as the board measured it: from the side, in the flight lean
				ylo, yhi = math.min(ylo, y), math.max(yhi, y)
			end
		end
	end
	centre = (lo + hi) / 2
	fig = math.clamp(yhi - ylo, 4, 14)
	rigs = made
	flyAt = os.clock()
end

---------------------------------------------------------------------------------------------------------- the flight
local A = 16 / 9
local function world(sx: number, sy: number, d: number): Vector3
	return Vector3.new((sx - A / 2) * d, (HY - sy) * d, -d)
end
local function bez(a: number, b: number, c: number, d: number, u: number): number
	local k = 1 - u
	return a * k * k * k + b * 3 * k * k * u + c * 3 * k * u * u + d * u * u * u
end
-- the climb at progress u: from the lower left, under the name, up past it on the right; nearer and farther as he goes
local function climb(u: number, e: number, wob: number): Vector3
	local sx = A * bez(0.03, 0.45, 0.95, 0.87, u)
	local sy = bez(0.72, 0.74, 0.80, 0.31, u) + 0.012 * wob
	local d = DREF + 0.45 * math.sin(6.283 * 1.3 * u + 0.3) + 6 * (1 - e) * (1 - e) -- he comes in from far off
	return world(sx - 0.3 * (1 - e), sy, d)
end
-- at 100% he levels out, turns toward the camera and flies into it: a curve that starts along his flight and ends on the
-- line to the lens
local rushFrom, rushDir = Vector3.new(0, 0, -DREF), Vector3.new(1, 0, 0) -- where he was and how he headed at 100%
local function rush(s: number): Vector3
	local p0 = rushFrom
	local p1 = p0 + Vector3.new(rushDir.X, rushDir.Y * 0.3, rushDir.Z).Unit * 0.5
	local p3 = world(A / 2 + 0.04, 0.56, 0.035)
	local p2 = p3 * (1.1 / 0.035)
	local q = 0.55 * s + 0.45 * s ^ 4
	local k = 1 - q
	return p0 * k * k * k + p1 * 3 * k * k * q + p2 * 3 * k * q * q + p3 * q * q * q
end
local function level(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z).Unit
end
-- where he is on a path at at, and how he faces there (from x, kept off the path's ends); dp = the step for his heading,
-- db = for his bank
local function frame(path: (number) -> Vector3, at: number, x: number, dp: number, db: number): (Vector3, CFrame)
	local function head(y: number): Vector3
		return (path(y + dp) - path(y - dp)).Unit
	end
	local h = head(x)
	local bank = cl(-0.22 * level(head(x - db)):Cross(level(head(x + db))).Y / 0.16, -0.75, 0.75) -- into the turn, as a bird leans
	local r0 = h:Cross(Vector3.yAxis).Unit
	local u0 = r0:Cross(h)
	local right = r0 * math.cos(bank) - u0 * math.sin(bank)
	local up = u0 * math.cos(bank) + r0 * math.sin(bank)
	return path(at), CFrame.fromMatrix(Vector3.zero, right, up, -h)
end

local function placeClouds(t: number)
	for _, c in clouds do
		local span = A + c.w + 0.3
		local d = ((c.place + c.w - c.speed * t) % span + span) % span
		local px = d - c.w
		local h = c.w * c.shape
		c.label.Position = UDim2.fromScale(px / A, c.foot - h + (A / 2 - px - c.w / 2) * c.slope)
		c.label.Size = UDim2.fromScale(c.w / A, h)
	end
end

local function placeLogo(t: number, now: number)
	local c = if artAt then now - artAt else -1
	local inn = cl((c - 0.05) / 0.55)
	local z = LOGO_Z * back(inn) * (1 + 0.010 * math.sin(t * 1.9))
	local cx, cy = A / 2, 0.262 + 0.004 * math.sin(t * 1.9 + 1)
	local alpha = 1 - cl(inn * 4)
	local open = back(cl((c - 0.35) / 0.6))
	local beat = (1 - open) * 0.9 + 0.055 * math.sin(t * 2.6)
	title.ImageTransparency = alpha
	title.Position = UDim2.fromScale((cx + LOGO_TEXT[1] * z) / A, cy + (LOGO_TEXT[2] - LOGO_MY) * z)
	title.Size = UDim2.fromScale(LOGO_TEXT[3] * z / A, LOGO_TEXT[4] * z)
	local wx, wy, ww, wh = LOGO_WING[1], LOGO_WING[2], LOGO_WING[3], LOGO_WING[4]
	local sx = 0.55 + 0.45 * open
	local R = (ww + wh) * z -- the pivot frame: centred on the joint, wide enough to hold the wing
	for _, w in wings do
		w.pivot.Position = UDim2.fromScale((cx + w.m * LOGO_SX * z) / A, cy + LOGO_SY * z)
		w.pivot.Size = UDim2.fromScale(2 * R / A, 2 * R)
		w.pivot.Rotation = math.deg(beat) * w.m
		local left = if w.m > 0 then (wx - LOGO_SX) * z * sx else -(wx - LOGO_SX + ww) * z * sx
		w.img.Position = UDim2.fromScale((R + left) / (2 * R), (R + (wy - LOGO_MY - LOGO_SY) * z) / (2 * R))
		w.img.Size = UDim2.fromScale(ww * z * sx / (2 * R), wh * z / (2 * R))
		w.img.ImageTransparency = alpha
	end
end

local function placeBar(p: number, t: number, now: number, out: number)
	local c = if artAt then now - artAt else 0
	local bw, bh = math.min(0.74, A * 0.5), 0.058
	local bx = A / 2 - bw / 2
	local by = 0.895 + 0.25 * io(out) + (1 - io(cl((c - 0.3) / 0.5))) * 0.2
	local function put(f: any, x: number, y: number, w: number, h: number)
		f.Position, f.Size = UDim2.fromScale(x / A, y), UDim2.fromScale(w / A, h)
	end
	put(barShadow, bx - bh * 0.22, by - bh * 0.06, bw + bh * 0.44, bh * 1.44)
	put(rim, bx - bh * 0.22, by - bh * 0.22, bw + bh * 0.44, bh * 1.44)
	put(ring, bx - bh * 0.09, by - bh * 0.09, bw + bh * 0.18, bh * 1.18)
	put(well, bx, by, bw, bh)
	local fl = math.max(bh, bw * p)
	put(fill, bx, by, fl, bh)
	-- the stripes slide along: the tile is 2.2 bar heights, a stripe every 1.1
	local tile = 2.2 * bh
	stripes.Size = UDim2.fromScale((fl + tile) / fl, 1)
	stripes.TileSize = UDim2.fromScale(tile / (fl + tile), tile / bh)
	stripes.Position = UDim2.fromScale((((t * 0.5) % 2) * 1.1 * bh - tile) / fl, 0)
	gloss.Position = UDim2.fromScale(0.28 * bh / fl, 0.13)
	gloss.Size = UDim2.fromScale(math.max(0, fl - 0.56 * bh) / fl, 0.2)
	percent.Position, percent.Size = UDim2.fromScale(0.5, by + bh * 0.52), UDim2.fromScale(bh * 1.14 / A, bh * 1.14)
	writePercent(math.floor(p * 100 + 0.5))
end

---------------------------------------------------------------------------------------------------------- progress
local skipped = false
local target, shown = 0.05, 0
local doneAt: number? = nil -- when the load reached 100% and the rush began
local broken: { [string]: boolean } = {} -- a moving piece that failed once stands still from then on
skip.Activated:Connect(function()
	skipped = true
end)
local function moving(name: string, fn: (...any) -> (), ...: any)
	if broken[name] then
		return
	end
	local ok, err = pcall(fn, ...)
	if not ok then
		broken[name] = true
		warn("[LoadingScreen] " .. name .. " stopped: " .. tostring(err))
	end
end

local flyU, flyV = 0, 0 -- where he is along the climb, and how fast he moves along it
local setT = 0 -- time in the current set of beats and its glide
local rotS: CFrame? = nil -- the turn he shows: eased toward the path's
local function fly(now: number, H: number, F: number, dt: number)
	if not flyAt or #rigs < 5 then
		return
	end
	-- his pace: a spring toward the load, so a jump in the load is a smooth speed-up, never a jump; he never flies back
	local k = 2.4
	flyV = cl(flyV + (k * k * (shown - flyU) - 2 * k * flyV) * dt, 0, 0.3)
	flyU = math.min(flyU + flyV * dt, 1)
	-- the beat: sets of SET_BEATS beats, then a glide with the wings held out; in the rush, quick beats without a break
	setT = (setT + dt) % (SET_BEATS / BEAT_HZ + GLIDE)
	local beating = F > 0 or setT < SET_BEATS / BEAT_HZ
	beatW += ((if beating then 1 else 0) - beatW) * (1 - math.exp(-dt * 6))
	beats += dt * BEAT_HZ * (if F > 0 then RUSH_BEAT else 1) * beatW
	local f = beatCurve(beats % 1) * beatW -- +1 wings up, -1 wings down
	local fl, fa = math.sin(now * 9) * 0.06, math.sin(now * 7 + 1) * 0.03 -- the legs flutter, the arms trim
	ADD.Waist, ADD.Neck = V(math.rad(-3) * f), V(math.rad(1.5) * f)
	ADD.LArm, ADD.RArm = V(math.rad(4) * f + fa), V(math.rad(4) * f - fa)
	ADD.LLeg, ADD.RLeg = V(math.rad(3) * f + fl), V(math.rad(3) * f - fl)
	local pos, rot
	if F <= 0 then
		local e = io(cl((now - (flyAt :: number)) / 0.9))
		local wob = math.sin((now - t0) * 1.3)
		pos, rot = frame(function(u: number): Vector3
			return climb(u, e, wob)
		end, flyU, cl(flyU, 0.011, 0.989), 0.01, 0.01)
		rushFrom, rushDir = pos, rot.LookVector
	else
		pos, rot = frame(rush, cl(F / RUSH_T), cl(F / RUSH_T, 0.03, 0.97), 0.018, 0.047)
	end
	rotS = if rotS then rotS:Lerp(rot, 1 - math.exp(-dt * 7)) else rot
	rot = rotS :: CFrame
	local d = -pos.Z
	local gone = F > RUSH_T or d < 0.03
	local S = fig / (FIG_K * DREF) -- studs a screen height, so he stands FIG_K tall on screen at DREF
	local rootCF = CFrame.new(pos * S) * rot * LEAN
	rootCF -= rootCF:VectorToWorldSpace(centre) + rot.UpVector * (BOB * f) -- each downstroke lifts him a little
	local light = -((-pos).Unit + Vector3.yAxis * 0.7).Unit -- lit from the camera's side and above
	-- the dark edge: 0.09 studs wide, as on the board, but never over EDGE_MAX pixels: the four ink copies are shifted, not
	-- grown, so close up a wider shift splits them off as a second, black figure (owner, 2026-12-21)
	local e = math.clamp(0.09 * H / (d * S), 1.5, math.max(1.5, EDGE_MAX * H / 1080)) / H
	for i, v in views do
		v.Visible = not gone
		v.ZIndex = (if F > 0.2 then FLY_TOP else FLY_Z) + (if i == 5 then 1 else 0) -- in the end he flies in front of everything; the avatar over its edge
		v.LightDirection = light
		if i < 5 then
			local o = EDGE_DIRS[i] * e
			v.Position = UDim2.fromScale(o.X / A, o.Y)
		end
		if not gone then
			place(rigs[i], rootCF, now)
		end
	end
end

local render = RunService.RenderStepped:Connect(function(dt: number)
	shown += (target - shown) * math.min(1, dt * 5)
	if target >= 1 and shown > 0.995 then
		shown = 1
	end
	local now = os.clock()
	local t = now - t0
	local size = gui.AbsoluteSize
	A = math.max(size.X, 1) / math.max(size.Y, 1)
	if artAt and sky.ImageTransparency > 0 then
		local k = 1 - cl((now - (artAt :: number)) / 0.4)
		for _, o in pics do
			o.ImageTransparency = k
		end
	end
	local F = if doneAt then now - (doneAt :: number) else -1
	local qaRush = if STUDIO then workspace:GetAttribute("QALoadingRush") else nil -- Studio QA seam: hold the rush at that second
	if type(qaRush) == "number" then
		F = qaRush
	end
	moving("clouds", placeClouds, t)
	moving("logo", placeLogo, t, now)
	moving("bar", placeBar, shown, t, now, cl(F / 0.8))
	moving("flight", fly, now, size.Y, F, dt)
	if F > 0 then -- he flies into the lens and the picture goes white
		cover.BackgroundTransparency = 1 - io(cl((F - RUSH_T + 0.2) / 0.2))
	end
	if not skip.Visible and t > SKIP_AFTER and not doneAt then
		skip.Visible = true
	elseif doneAt then
		skip.Visible = false
	end
end)

-- waits for cond (polled at 10 Hz) up to limit seconds, never past HARD_TIMEOUT, and not at all once SKIP was pressed
local function waitUntil(cond: () -> boolean, limit: number): boolean
	local stop = math.min(os.clock() + limit, t0 + HARD_TIMEOUT)
	while not cond() and not skipped and os.clock() < stop do
		task.wait(0.1)
	end
	return cond()
end

waitUntil(function(): boolean
	return game:IsLoaded()
end, HARD_TIMEOUT)
target = 0.3
waitUntil(function(): boolean
	local c = player.Character
	return c ~= nil and c:FindFirstChild("HumanoidRootPart") ~= nil
end, HARD_TIMEOUT)
-- the flyer: a copy of the character once its wings are on (or WINGS_WAIT later without them)
task.spawn(function()
	local char = player.Character
	if not char then
		return
	end
	local stop = os.clock() + WINGS_WAIT
	while not char:FindFirstChild("ConstellationWings") and os.clock() < stop and not doneAt do
		task.wait(0.1)
	end
	if not doneAt then
		task.wait(0.2) -- the wings' joints arrive with them
		safely("flyer", function()
			buildFlyer(char)
		end)
	end
end)
target = 0.45
waitUntil(function(): boolean
	return player:GetAttribute("DataLoaded") == true
end, HARD_TIMEOUT)
target = 0.6
waitUntil(function(): boolean
	return player:GetAttribute("ClientModules") ~= nil -- ClientBootstrap: every controller has run Init
end, HARD_TIMEOUT)
target = 0.7

-- the hub's assets: the HubIsland model (what has streamed in) and the pictures of the first screen, by the first word of
-- their name. The windows, cards and films fetch their own paintings: with them it was 57 MB for every player (2026-12-22)
local FIRST: { [string]: boolean } = { cover = true, icon = true, letter = true, ui = true, vfx = true, gloss = true, stud = true, stripes = true }
local list: { any } = {}
local hub = workspace:FindFirstChild("HubIsland")
if hub then
	table.insert(list, hub)
end
local shared = ReplicatedStorage:FindFirstChild("Shared")
local uiFolder = shared and shared:FindFirstChild("UI")
local idsModule = uiFolder and uiFolder:FindFirstChild("UIAssetIds")
if idsModule and idsModule:IsA("ModuleScript") then
	local ok, ids = pcall(require :: any, idsModule)
	if ok and type(ids) == "table" then
		for name, v in ids do
			if type(v) == "string" and FIRST[string.match(name, "^%a+") or ""] and string.find(v, "rbxassetid://", 1, true) then
				local im = Instance.new("ImageLabel") -- asked with a label: an id alone answers Failure
				im.Image = v
				table.insert(list, im)
			end
		end
	end
end
local total, loaded, preloaded = math.max(1, #list), 0, false
task.spawn(function()
	pcall(function()
		ContentProvider:PreloadAsync(list, function()
			loaded += 1
		end)
	end)
	preloaded = true
end)
waitUntil(function(): boolean
	target = 0.7 + 0.28 * math.min(1, loaded / total) -- the model counts each of its assets, so this only ever caps at 1
	return preloaded
end, PRELOAD_MAX)

target = 1
if STUDIO then -- Studio QA seam: the workspace attribute QALoadingHold keeps the screen up that many seconds (for captures),
	-- at the progress QALoadingAt while it is set (tools/loading_shot.py moves it, and QALoadingRush, during the hold)
	local from = os.clock()
	while os.clock() - from < (tonumber(workspace:GetAttribute("QALoadingHold")) or 0) do
		target = tonumber(workspace:GetAttribute("QALoadingAt")) or 1
		task.wait(0.1)
	end
	target = 1
end
local newcomer = player:GetAttribute("IntroPending") == true -- before LoadingReady: the opening film answers that by clearing it
player:SetAttribute("LoadingReady", true)
-- the way out: the bar reaches 100%, he flies into the camera and the screen goes white (RUSH_T); SKIP goes white at once
if not skipped then
	waitUntil(function(): boolean
		return shown >= 1 and (flyU > 0.98 or #rigs < 5) -- the bar is full and he has reached the end of his climb
	end, 3)
end
doneAt = if skipped then os.clock() - RUSH_T + 0.2 else os.clock()
task.wait((doneAt :: number) + RUSH_T + 0.05 - os.clock())
-- the screen is white: the wall of clouds takes the place of everything under it, and lives there for as long as the game needs
-- (owner, 2026-12-22: "The cloud cover / transition isnt animated enough for my liking for when its loading something new")
render:Disconnect()
local clouds: any = nil
if player:GetAttribute("ClientModules") ~= nil then -- it is loaded, so the require cannot wait
	safely("clouds", function()
		clouds = (require :: any)(player:FindFirstChild("PlayerScripts"):FindFirstChild("UI"):FindFirstChild("CloudCover"))
		clouds.Set(1)
	end)
end
local function clear() -- the white goes; clicks pass through it from here on
	safely("fade", function()
		root:Destroy()
		cover.BackgroundTransparency = 0
		TweenService:Create(cover, TweenInfo.new(FADE), { BackgroundTransparency = 1 }):Play()
	end)
end
if clouds then
	clear()
end
-- a new player: hold until the opening film runs (Cine/OpeningFilm, it starts once Root is gone) or, without it, until the intro
-- flight is in the air (the server clears IntroPending as it starts it), so the first thing they see is the sky, not the pad
local introStop = os.clock() + (if skipped then 1 else INTRO_HOLD)
while (player:GetAttribute("IntroPending") == true or clouds and newcomer and player:GetAttribute("FilmName") == nil) and player:GetAttribute("ActiveState") == "Hub" and os.clock() < introStop do
	task.wait()
end
if player:GetAttribute("ActiveState") ~= "Hub" then
	task.wait(0.25) -- the first flight frames move the character and the camera into the sky under the cover
end
if clouds then
	clouds.Open()
else -- without the module the white sheet has held until now
	clear()
	task.wait(FADE)
end
gui:Destroy()
