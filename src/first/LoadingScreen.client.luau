--!strict
-- LoadingScreen (Day 17, owner: "Add a loading screen"): a LocalScript in ReplicatedFirst, so it is up before anything
-- else replicates. It replaces Roblox's default screen and waits until the game is ready: the place loaded, the
-- character, the save (DataLoaded), the client controllers (ClientBootstrap's ClientModules attribute) and the hub's
-- assets (ContentProvider: the HubIsland model and the UI icons). Then it sets the LocalPlayer attribute LoadingReady
-- (FlightClient asks for a new player's intro flight on it), holds behind the block clouds of UI/CloudCover until that
-- flight is in the air (IntroPending / ActiveState), and they tear open onto the game. Never blocks: SKIP shows after
-- SKIP_AFTER seconds and every wait gives up at HARD_TIMEOUT.
-- The look (owner, 2026-12-23: "rework the loading screen and add some tips on the bottom", "I really liked that look of the
-- clouds, for other parts pf the game"): the world of the cloud cover with a golden sun behind it (tools/art/loading_scene.py),
-- two seas of block cloud drifting by and big heaps rolling past along the screen's edges; the sculpted name with its wings
-- ("Keep the title screen text there": it stays up to the end); the launch bar's tube with the percent, its ends in two heaps;
-- a large card with a tip and its picture (owner, 2026-12-26: "add some tips there"), the next one after TIP_TIME or a tap;
-- pets of the game that fly along with him or peek out from behind the heaps (tools/art/loading_pets.py);
-- and the player's own avatar flying the climb in 3D (owner, 2026-12-21): a copy of their real character with its real wings
-- in the flight pose, coming in from far off, weaving nearer and farther, banking into its turns. At 100% it levels out, turns
-- to the camera and flies into it, and as it fills the lens the clouds rush in from the sides and shut over the screen.
-- The sky's colours and the name stand from the first frame on; every picture fades in when it arrives and nothing waits
-- for one. Reduced Motion: no heaps, no rush, the pets hold still, the tips only fade. Slow devices: no heaps, no edge round the
-- avatar.
-- Every decoration is built and moved inside a pcall: a fault there loses that one piece with a warning, never the
-- screen's waits, LoadingReady or its way out. Laid out in shares of the screen, phone and PC.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local HARD_TIMEOUT = 30 -- s: the loading waits give up by then, whatever is still missing
local SKIP_AFTER = 8 -- s before SKIP shows
local PRELOAD_MAX = 10 -- s the asset preload may hold the screen
local INTRO_HOLD = 8 -- s to wait behind the clouds for a new player's intro flight to take off
local WINGS_WAIT = 6 -- s after the character to wait for its wings before the flyer is copied without them
local SHUT, MEET = 0.55, 0.26 -- s the clouds take to shut (CloudCover's own time), and s until they meet in the middle
local TIP_TIME, TIP_SLIDE = 5, 0.35 -- s a tip stands, and s it slides in or out
local WHITE = Color3.new(1, 1, 1)
local INK = Color3.fromRGB(14, 28, 96)
local EDGE = Color3.fromRGB(42, 12, 102) -- UITheme.Look.Edge: the outline of the launch bar and of our buttons
-- in the order they matter: they are asked for in this order (all of them are in UIAssetIds too)
local ASSETS: { { string } } = {
	{ "text", "rbxassetid://138824839099041" }, { "wing", "rbxassetid://129272094595907" }, { "sky", "rbxassetid://74008773672351" },
	{ "digits", "rbxassetid://115871925601013" }, { "far", "rbxassetid://122467175237302" }, { "sea", "rbxassetid://88108581395279" },
	{ "heaps", "rbxassetid://120566574958004" }, { "glow", "rbxassetid://112909023624205" }, { "rays", "rbxassetid://125576184350817" },
	{ "tips", "rbxassetid://115474818718986" }, { "dragon", "rbxassetid://134103870751977" }, { "pegasus", "rbxassetid://90769332317602" },
	{ "phoenix", "rbxassetid://95663265370567" }, { "peek", "rbxassetid://110196961732362" },
	{ "coin", "rbxassetid://102750784093336" }, { "feather", "rbxassetid://106451520464854" }, { "paw", "rbxassetid://123913850466669" },
	{ "star", "rbxassetid://135006269925868" },
}
-- one at a time on the card, each true of the game as it is (src/shared/Config): { its picture in load_tips (TIPS in
-- tools/art/loading_pets.py), the card's colours, its signs, two rows of at most 24 letters }
local GOLD, BLUE, GREEN = { Color3.fromRGB(255, 200, 62), Color3.fromRGB(236, 112, 24) }, { Color3.fromRGB(72, 190, 255), Color3.fromRGB(34, 84, 226) }, { Color3.fromRGB(104, 222, 92), Color3.fromRGB(12, 142, 96) }
local PINK, VIOLET = { Color3.fromRGB(255, 138, 190), Color3.fromRGB(206, 44, 140) }, { Color3.fromRGB(176, 124, 255), Color3.fromRGB(88, 44, 206) }
local TIPS: { { any } } = {
	{ 0, BLUE, "coin", "Golden rings pay you", "and keep you flying!" }, { 0, BLUE, "coin", "Rings in a row pay", "more money and luck!" },
	{ 1, VIOLET, "feather", "Better wings fly", "faster and farther!" }, { 2, BLUE, "feather", "Your stamina bar shows", "how far you can fly!" },
	{ 3, VIOLET, "star", "Press Launch on green", "for a perfect start!" }, { 4, VIOLET, "paw", "The farther you fly,", "the rarer the pets!" },
	{ 5, BLUE, "paw", "Every landing lets you", "save a new pet!" }, { 6, PINK, "paw", "Bigger pets earn", "more money!" },
	{ 7, VIOLET, "paw", "Golden and Rainbow pets", "earn way more!" }, { 6, PINK, "paw", "Merge 3 matching pets", "into a bigger one!" },
	{ 8, BLUE, "coin", "Pets in your pen earn", "money all the time!" }, { 9, VIOLET, "star", "You earn money even", "while you are away!" },
	{ 10, GREEN, "star", "Grow the Sky Tree", "to earn more money!" }, { 11, GOLD, "feather", "Train your wings", "to fly even farther!" },
	{ 12, GREEN, "star", "Play longer to open", "more free gifts!" }, { 13, BLUE, "paw", "Come back every day", "for better free pets!" },
	{ 14, VIOLET, "star", "Sky events can make", "pets extra special!" }, { 15, GOLD, "star", "Each new pet in the", "Index earns you more!" },
	{ 5, PINK, "paw", "Equip a pet", "and it flies with you!" },
}
-- the percent in the name's letters: load_digits (tools/art/title_font.py loading), every cell CELL px high. Character ->
-- { x, width, step to the next in cell heights }; PEN = from the pen back to a cell's left edge. Below them, at { x, width }, are two words
local CELL, PEN = 137, 0.0908
local SKIP, TIP = { 0, 225 }, { 256, 191 }
local DIGITS: { [string]: { number } } = {
	["0"] = { 0, 87, 0.4527 }, ["1"] = { 87, 67, 0.3030 }, ["2"] = { 154, 88, 0.4534 }, ["3"] = { 242, 87, 0.4527 }, ["4"] = { 329, 86, 0.4408 }, ["5"] = { 415, 79, 0.3946 },
	["6"] = { 494, 83, 0.4169 }, ["7"] = { 577, 83, 0.4177 }, ["8"] = { 660, 85, 0.4333 }, ["9"] = { 745, 83, 0.4169 }, ["%"] = { 828, 111, 0.6239 },
}
-- the world, in screen heights. It slides to the left, because he flies to the right: far things hardly, near ones quickly.
-- The seas: { picture, width, foot, height / width, speed }; four of a kind stand side by side, for the pictures wrap
local SEAS = { { "far", 1.25, 0.885, 256 / 1024, 0.01 }, { "sea", 1.5, 1.13, 352 / 1024, 0.035 } }
-- the near heaps go through a bowl: down the right edge, under the screen's foot and up the left one, so that he, the bar and
-- the tips stay free: { which of the two, place, middle, width, speed }
local HEAPS = { { 2, 0.2, 1.20, 0.91, 0.17 }, { 1, 1.3, 1.23, 0.82, 0.18 }, { 2, 2.35, 1.20, 0.95, 0.17 }, { 1, 3.4, 1.23, 0.87, 0.18 } }
local BOWL, ROLL = 0.3, 13 -- how much higher they are at the edges, and degrees they lean there
-- the pets that fly along: { picture, x from the left edge (below 0: from the right one), y, size, wing beats a second, layer }; each
-- picture holds nine poses of one beat, 3 x 3, POSE px each
local POSE = 341
local FLOCK = { { "dragon", 0.27, 0.41, 0.36, 1.2, 9 }, { "pegasus", -0.18, 0.49, 0.28, 1.5, 9 }, { "phoenix", -0.70, 0.49, 0.17, 1.8, 5 } }
-- the two heaps the bar's ends lie in: { which, x from the bar's end outward, y, width }, and the pets that take turns behind them: every
-- PEEK s another of the three (load_peek: eyes open above, shut below) comes up for UP of them
local NESTS = { { 1, 0.17, 1.11, 0.74 }, { 2, 0.21, 1.11, 0.74 } }
local PEEK, UP = 5.6, 3.6
-- the bar is the launch bar's tube (UI/LaunchUI) laid on its side: the same run of colours, lines, light and marker
local RUN = {
	{ 0, Color3.fromRGB(255, 84, 92) }, { 0.16, Color3.fromRGB(255, 104, 78) }, { 0.36, Color3.fromRGB(255, 158, 48) }, { 0.56, Color3.fromRGB(255, 212, 48) },
	{ 0.72, Color3.fromRGB(190, 240, 58) }, { 0.86, Color3.fromRGB(74, 232, 96) }, { 1, Color3.fromRGB(40, 222, 110) },
}
local BAR_Y, BAR_H = 0.914, 0.056 -- the bar's middle and height: above a phone's home bar
local CARD_Y, CARD_H = 0.738, 0.2 -- the tip's card; what stands on it is placed in screen heights from its middle
-- the logo: pieces placed in the 1920-wide render they were cut from (x from its centre), LOGO_Z screen heights a pixel
local LOGO_Z = 0.55 / 1080
local LOGO_TEXT = { -651, 239, 1302, 609 }
local LOGO_WING = { 312, 139, 514, 694 }
local LOGO_Y, LOGO_MY, LOGO_SX, LOGO_SY = 0.205, 490, 330, 60 -- its middle on the screen; the render's middle row; each wing turns about (SX, SY) from the middle
-- the flight, in screen heights: the camera sits at the origin and looks down -z; a point at depth d shows at
-- (A/2 + x/d, HY - y/d), as if the page were a window
local HY, DREF, RUSH_T, FIG_K = 0.5, 1.75, 1.7, 0.32
local LEAN = CFrame.Angles(math.rad(-35), 0, 0) -- the game's flight lean (55 degrees off the corridor, which climbs 20)
local SUN = -Vector3.new(0.6, 0.7, 0.55).Unit -- his light comes from the clouds' side: the right, above, a little in front
local FACE = -Vector3.new(0.25, 0.4, 1).Unit -- and comes round to his face as he flies at the camera, or that would be grey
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
	ColorSequenceKeypoint.new(0, Color3.fromRGB(6, 50, 188)), ColorSequenceKeypoint.new(0.24, Color3.fromRGB(12, 84, 230)),
	ColorSequenceKeypoint.new(0.46, Color3.fromRGB(32, 130, 255)), ColorSequenceKeypoint.new(0.71, Color3.fromRGB(150, 214, 255)),
	ColorSequenceKeypoint.new(0.84, Color3.fromRGB(74, 142, 246)), ColorSequenceKeypoint.new(1, Color3.fromRGB(26, 76, 204)),
}) }, root)
local ids: { [string]: string } = {}
for _, a in ASSETS do
	ids[a[1]] = a[2]
end
local here: { [string]: number } = {} -- when each picture arrived
local pics: { { im: any, name: string, alpha: number, near: boolean } } = {} -- they fade in to alpha as they arrive
local function image(name: string, z: number, parent: Instance?, alpha: number?, near: boolean?): any
	local im = make("ImageLabel", { Name = name, BackgroundTransparency = 1, BorderSizePixel = 0, Image = ids[name], ImageTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = z, Size = UDim2.fromScale(0, 0) }, parent or root)
	table.insert(pics, { im = im, name = name, alpha = alpha or 1, near = near == true })
	return im
end
local sky = image("sky", 1)
sky.Position, sky.Size, sky.ScaleType = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), Enum.ScaleType.Crop
-- the sun's light: rays that turn behind the clouds, a glow on the horizon, the sun itself and a thin veil over the seas
local rays, halo, sun, veil = image("rays", 2, nil, 0.45), image("glow", 2, nil, 0.7), image("glow", 2, nil, 0.95), image("glow", 5, nil, 0.34)
rays.ImageColor3, halo.ImageColor3 = Color3.fromRGB(255, 230, 168), Color3.fromRGB(255, 204, 104)
sun.ImageColor3, veil.ImageColor3 = Color3.fromRGB(255, 246, 214), Color3.fromRGB(255, 236, 206)
local seas: { { any } } = {}
for i, s in SEAS do
	seas[i] = {}
	for k = 1, 4 do
		seas[i][k] = image(s[1] :: string, 2 + i)
	end
end
local heaps: { any } = {}
for i, h in HEAPS do
	local im = image("heaps", 9, nil, 1, true)
	im.ImageRectOffset, im.ImageRectSize = Vector2.new((h[1] - 1) * 512, 0), Vector2.new(512, 512)
	heaps[i] = im
end
local flock: { any } = {}
for i, p in FLOCK do
	flock[i] = image(p[1] :: string, p[6] :: number)
	flock[i].ImageRectSize = Vector2.new(POSE, POSE)
end
local nests: { any } = {}
local peeks: { any } = {}
for i, n in NESTS do
	nests[i], peeks[i] = image("heaps", 30), image("peek", 19)
	nests[i].ImageRectOffset, nests[i].ImageRectSize = Vector2.new((n[1] - 1) * 512, 0), Vector2.new(512, 512)
	peeks[i].ImageRectSize = Vector2.new(POSE, POSE)
end
-- the flyer: a ViewportFrame for the avatar; a second one over it, half a pixel aside and half clear, which takes the steps off
-- its edges; and four behind it tinted ink and shifted a little, for its dark edge. They cover him and not the page: in a
-- viewport as wide as the page the engine drew him in double pixels (2026-12-23)
local FLY_Z, FLY_TOP = 6, 40
local views: { any } = {}
for i = 1, 6 do
	views[i] = make("ViewportFrame", {
		Name = if i < 5 then "FlyerEdge" elseif i == 5 then "Flyer" else "FlyerSoft", BackgroundTransparency = 1, BorderSizePixel = 0,
		Ambient = Color3.fromRGB(164, 184, 238), LightColor = Color3.fromRGB(255, 232, 186), LightDirection = SUN, ZIndex = FLY_Z,
		ImageColor3 = if i < 5 then INK else WHITE, ImageTransparency = if i == 6 then 0.5 else 0, Visible = false,
	}, root)
end
local cam, softCam = make("Camera", {}, views[5]), make("Camera", {}, views[6])
for i, v in views do
	v.CurrentCamera = if i == 6 then softCam else cam
end
-- the logo: the wings behind (the left one is the picture mirrored), the name in front
local logo = make("Frame", { Name = "Logo", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 10 }, root)
local wings: { { pivot: any, img: any, m: number } } = {}
for _, m in { 1, -1 } do
	local pivot = make("Frame", { Name = "WingPivot", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 10 }, logo)
	local img = image("wing", 10, pivot)
	img.AnchorPoint = Vector2.zero
	if m < 0 then -- a negative rect width mirrors the picture
		img.ImageRectOffset, img.ImageRectSize = Vector2.new(514, 0), Vector2.new(-514, 694)
	end
	table.insert(wings, { pivot = pivot, img = img, m = m })
end
local title = image("text", 11, logo)
title.AnchorPoint = Vector2.zero
-- until the name's picture is here, which a slow phone may wait seconds for: its words in a font every device has, made like the
-- sculpted ones (the ink round them, their side, their face) and in their places and sizes, so the name only turns sculpted where
-- it stands. A label writes 100 pixels high at most: a UIScale takes them there
local standIn: { any } = {}
for _, w in {
	{ "FLY & SAVE", 1.37, -0.051, Color3.fromRGB(255, 255, 255), Color3.fromRGB(120, 208, 255), Color3.fromRGB(26, 78, 196) },
	{ "PETS!", 2.19, 0.085, Color3.fromRGB(255, 224, 74), Color3.fromRGB(255, 142, 50), Color3.fromRGB(196, 74, 18) },
} do
	for layer = 1, 3 do
		local l = make("TextLabel", {
			Name = "Words", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(640, 100), Font = Enum.Font.FredokaOne,
			Text = w[1], TextSize = 100, TextColor3 = if layer == 3 then WHITE else w[6], Visible = false, ZIndex = 10,
		}, logo)
		if layer == 3 then
			make("UIGradient", { Rotation = 90, Color = ColorSequence.new(w[4] :: Color3, w[5] :: Color3) }, l)
		end
		table.insert(standIn, {
			label = l, scale = make("UIScale", {}, l), size = w[2], y = (w[3] :: number) + (if layer == 2 then 0.01 else 0),
			stroke = if layer < 3 then make("UIStroke", { Color = INK, LineJoinMode = Enum.LineJoinMode.Round }, l) else nil,
		})
	end
end
-- the bar: the launch bar's tube on its side. Everything in it is placed in shares of the tube
local bar = make("Frame", { Name = "Bar", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 20 }, root)
local function piece(name: string, z: number, color: Color3, alpha: number, round: number?): any
	local f = make("Frame", { Name = name, BackgroundColor3 = color, BackgroundTransparency = 1 - alpha, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = z }, bar)
	if round then
		make("UICorner", { CornerRadius = UDim.new(round, 0) }, f)
	end
	return f
end
local function outline(f: any, color: Color3, where: Enum.BorderStrokePosition): any
	return make("UIStroke", { Color = color, ApplyStrokeMode = Enum.ApplyStrokeMode.Border, BorderStrokePosition = where }, f)
end
local tube = piece("Tube", 21, WHITE, 1, 0.27)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(36, 16, 98), Color3.fromRGB(68, 36, 168)) }, tube)
make("UIShadow", { Color = EDGE, Transparency = 0.53 }, tube)
local tubeEdge = outline(tube, EDGE, Enum.BorderStrokePosition.Outer)
local fill = piece("Fill", 22, WHITE, 1, 0.27)
local fillRun = make("UIGradient", {}, fill)
local under = piece("Under", 23, Color3.fromRGB(60, 10, 60), 1, 0.27) -- its shaded side
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 1), NumberSequenceKeypoint.new(0.78, 0.89), NumberSequenceKeypoint.new(1, 0.72) }) }, under)
local lines: { any } = {}
for i = 1, 4 do
	lines[i] = { light = piece("LineLight", 24, WHITE, 0.35), dark = piece("Line", 24, EDGE, 0.92) }
end
local streak = piece("Streak", 25, WHITE, 0.47, 0.5)
local rim = piece("Rim", 26, WHITE, 0, 0.26)
local rimLine = outline(rim, WHITE, Enum.BorderStrokePosition.Inner)
rimLine.Transparency = 0.49
local beam = piece("Beam", 26, WHITE, 0.55, 0.27) -- the marker lights the tube about it, in the tube's own shape
local beamRun = make("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.44, 1), NumberSequenceKeypoint.new(0.49, 0.45), NumberSequenceKeypoint.new(0.51, 0.45), NumberSequenceKeypoint.new(0.56, 1), NumberSequenceKeypoint.new(1, 1) }) }, beam)
local marker = piece("Marker", 27, WHITE, 1, 0.5) -- all of it stays inside the tube's border, as the launch bar's does
local markerRun = make("UIGradient", { Rotation = 90 }, marker)
local markerEdge = outline(marker, EDGE, Enum.BorderStrokePosition.Outer)
local shine = make("Frame", { Name = "Shine", BackgroundColor3 = WHITE, BackgroundTransparency = 0.41, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.36, 0.32), Size = UDim2.fromScale(0.3, 0.4), ZIndex = 28 }, marker)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, shine)
local percent = make("Frame", { Name = "Percent", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 29 }, bar) -- a square, one cell high
local letters = {}
for i = 1, 4 do
	letters[i] = image("digits", 29, percent)
	letters[i].AnchorPoint, letters[i].Visible = Vector2.zero, false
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
	Name = "Skip", AnchorPoint = Vector2.new(0.5, 0.5), Text = "",
	BackgroundColor3 = INK, BackgroundTransparency = 0.2, AutoButtonColor = true, Visible = false, ZIndex = 45,
}, root)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, skip)
-- on a phone the button is small, or it would lie over the name: this one, unseen, is big enough for a thumb
local thumb = make("TextButton", { Name = "Thumb", BackgroundTransparency = 1, Text = "", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Visible = false, ZIndex = 47 }, skip)
make("ImageLabel", {
	Name = "Word", BackgroundTransparency = 1, Image = ids.digits, ImageRectOffset = Vector2.new(SKIP[1], CELL), ImageRectSize = Vector2.new(SKIP[2], CELL),
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(SKIP[2] / CELL * 0.86 / 3, 0.86), ZIndex = 46,
}, skip)
-- the tip's card: a dark side under it, its ground with rows of a sign, an edge, and on it the word TIP and one tip at a time
local card = make("Frame", { Name = "TipCard", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 32 }, root)
local function sheet(class: string, name: string, z: number, props: { [string]: any }): any
	local f = make(class, { Name = name, BackgroundColor3 = WHITE, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = z }, card)
	for k, v in props do
		f[k] = v
	end
	make("UICorner", { CornerRadius = UDim.new(0.2, 0) }, f)
	return f
end
local side = sheet("Frame", "Side", 32, { Position = UDim2.fromScale(0.5, 0.56) })
local sideEdge = outline(side, INK, Enum.BorderStrokePosition.Outer)
make("UIShadow", { Color = INK, Transparency = 0.5 }, side)
local face = sheet("CanvasGroup", "Face", 33, {})
local ground = make("Frame", { Name = "Ground", BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 1 }, face)
local groundRun = make("UIGradient", { Rotation = 90 }, ground)
local signs = make("ImageLabel", { Name = "Signs", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ScaleType = Enum.ScaleType.Tile, ImageTransparency = 1, ZIndex = 2 }, face)
local cardEdge = outline(sheet("Frame", "Edge", 34, { BackgroundTransparency = 1 }), INK, Enum.BorderStrokePosition.Outer)
local cardRim = outline(sheet("Frame", "Rim", 34, { BackgroundTransparency = 1 }), WHITE, Enum.BorderStrokePosition.Inner)
cardRim.Transparency = 0.45
local word = image("digits", 38, card)
word.Name, word.ImageRectOffset, word.ImageRectSize, word.Rotation = "Word", Vector2.new(TIP[1], CELL), Vector2.new(TIP[2], CELL), -4
local picture = make("ImageLabel", { Name = "Picture", BackgroundTransparency = 1, Image = ids.tips, ImageRectSize = Vector2.new(256, 256), ImageTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 37 }, card)
-- the way out without the clouds, if their module is missing: a sheet of sky over everything (see-through until then)
local cover = make("Frame", { Name = "Cover", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(118, 186, 255), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 50 }, gui)

gui.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()

for _, a in ASSETS do
	task.spawn(function()
		local im = Instance.new("ImageLabel") -- asked with a label: an id alone answers Failure
		im.Image = a[2]
		pcall(function()
			ContentProvider:PreloadAsync({ im })
		end)
		here[a[1]] = os.clock()
	end)
end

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

-- where every part of the copy is this frame; the copies are alike, so one is reckoned out and all are moved by it
local function pose(rig: Rig, rootCF: CFrame, now: number)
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
end

-- the six copies, the posed body's centre (root space), its height in studs, which sets its size on screen, and how far a wing
-- tip gets from the centre
local rigs: { Rig } = {}
local centre, fig, reach = Vector3.zero, 6, 6
local flyAt: number? = nil -- when the flyer started coming in
local function buildFlyer(char: Model)
	local made: { Rig } = {}
	for i = 1, 6 do
		local rig = rigOf(copyOf(char), make("WorldModel", {}, views[i]))
		if not rig then
			return
		end
		made[i] = rig
	end
	local r = made[5]
	local function corners(fn: (Vector3) -> ())
		pose(r, CFrame.identity, 0)
		for i, p in r.parts do
			if p.Transparency < 0.95 then
				for _, k in CORNERS do
					fn(r.cfs[i] * (p.Size / 2 * k))
				end
			end
		end
	end
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	local ylo, yhi = 1e9, -1e9
	corners(function(w: Vector3)
		lo, hi = lo:Min(w), hi:Max(w)
		local y = (LEAN * w).Y -- its height as the board measured it: from the side, in the flight lean
		ylo, yhi = math.min(ylo, y), math.max(yhi, y)
	end)
	centre = (lo + hi) / 2
	fig = math.clamp(yhi - ylo, 4, 14)
	reach = 0
	for _, at in { 0, 0.2, 0.38, 0.7 } do -- the wings up, halfway, down and coming up again
		beats = at
		corners(function(w: Vector3)
			reach = math.max(reach, (w - centre).Magnitude)
		end)
	end
	beats = 0
	reach += 2 * BOB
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
-- the climb at progress u: from the lower left, under the name, up beside it on the right; nearer and farther as he goes
local function climb(u: number, e: number, wob: number): Vector3
	local sx = A * bez(0.08, 0.42, 0.86, 0.78, u)
	local sy = bez(0.5, 0.45, 0.5, 0.33, u) + 0.012 * wob -- between the name and the tip's card
	local d = DREF + 0.3 * math.sin(6.283 * 1.3 * u + 0.3) + 6 * (1 - e) * (1 - e) -- he comes in from far off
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

local calm, slow, still = false, false, 0 -- Reduced Motion; most frames come late; 1 = the heaps are gone for either of them
local function arrived(name: string, now: number): number
	return if here[name] then io(cl((now - here[name]) / (if name == "text" then 0.1 else 0.4))) else 0
end

local function placeWorld(t: number, now: number, H: number)
	local wide = math.max(A, 16 / 9)
	local sx, sy = 0.5 + 0.18 * wide / A, 0.5 + 0.14 * wide * 9 / 16 -- where the sky picture has its sun
	local swell = 1 + 0.05 * math.sin(t * 0.8)
	rays.Position, rays.Size, rays.Rotation = UDim2.fromScale(sx, sy), UDim2.fromScale(1.9 / A, 1.9), if calm then 0 else 4 * t
	halo.Position, halo.Size = UDim2.fromScale(sx, sy - 0.01), UDim2.fromScale(0.95 * swell / A, 0.46 * swell)
	sun.Position, sun.Size = UDim2.fromScale(sx, sy), UDim2.fromScale(0.34 * swell / A, 0.34 * swell)
	veil.Position, veil.Size = UDim2.fromScale(sx, sy + 0.04), UDim2.fromScale(1.3 / A, 0.42)
	for i, s in SEAS do
		local w, foot, h = s[2] :: number, s[3] :: number, (s[2] :: number) * (s[4] :: number)
		local from = -((t * (s[5] :: number) + 0.6 * (i - 1)) % w)
		for k, im in seas[i] do
			im.Position, im.Size = UDim2.fromScale((from + (k - 0.5) * w) / A, foot - h / 2), UDim2.fromScale(w / A + 2 / (A * H), h) -- 2 pixels over the next one
		end
	end
	for i, im in heaps do
		local h = HEAPS[i]
		local span = A + 2.6
		local x = (h[2] + 1.3 - t * h[5]) % span - 1.3
		local q = 2 * x / A - 1 -- -1 at the left edge, 1 at the right one
		im.Position = UDim2.fromScale(x / A, h[3] - BOWL * math.min(1.3, math.abs(q)) ^ 2.2 + 0.014 * math.sin(t * 1.1 + i * 1.9))
		im.Size, im.Rotation = UDim2.fromScale(h[4] / A, h[4]), -ROLL * q + 2.5 * math.sin(t * 0.9 + i * 1.3)
	end
end

local function barWide(): number
	return math.min(0.98, A * 0.56)
end
-- the pets: those that fly along weave about their places, and in the end they shoot ahead; the others look out from behind the heaps
-- at the bar's ends, one side after the other
local function placePets(t: number, now: number, F: number)
	for i, p in FLOCK do
		local x, y, size = p[2] :: number, p[3] :: number, p[4] :: number
		local beat = (t * (p[5] :: number) + i * 0.37) % 1
		local k = if calm then 2 else math.floor(beat * 9)
		local come = if calm then 1 else 1 - (1 - cl((now - (here[p[1] :: string] or now)) / 1.6)) ^ 3
		local go = cl(F / 1.1) ^ 2
		local wave = if calm then 0 else 1
		local im = flock[i]
		im.ImageRectOffset = Vector2.new(k % 3 * POSE, k // 3 * POSE)
		im.Position = UDim2.fromScale(
			((if x < 0 then A + x else x) - 0.8 * (1 - come) + 2.2 * go + wave * 0.035 * math.sin(t * 0.55 + i * 2.1)) / A,
			y + 0.12 * (1 - come) - 0.25 * go + wave * (0.022 * math.sin(t * 0.8 + i * 1.7) - 0.05 * size * math.cos(6.283 * beat)))
		im.Size, im.Rotation = UDim2.fromScale(size / A, size), wave * 4 * math.sin(t * 0.55 + i * 2.1 + 1.2)
	end
	for i, n in NESTS do
		local m = if i == 1 then -1 else 1
		local x, sink = (A / 2 + m * (barWide() / 2 + (n[2] :: number))) / A, 0.3 * io(cl(F / 0.8))
		nests[i].Position = UDim2.fromScale(x, (n[3] :: number) + sink + (if calm then 0 else 0.006 * math.sin(t * 1.1 + i * 2)))
		nests[i].Size = UDim2.fromScale((n[4] :: number) / A, n[4] :: number)
		local at = t + (i - 1) * PEEK / 2 - 0.8
		local turn, s = math.floor(at / PEEK), at % PEEK
		local up = if calm then 1 elseif at < 0 then 0 elseif s < UP then back(cl(s / 0.45)) else 1 - io(cl((s - UP) / 0.3))
		local shut = not calm and (math.abs(s - 1.3) < 0.07 or math.abs(s - 2.7) < 0.07)
		peeks[i].ImageRectOffset = Vector2.new((if calm then i else (turn * 2 + i) % 3) % 3 * POSE, if shut then POSE else 0)
		peeks[i].Position = UDim2.fromScale(x + (if i == 1 then -0.01 else 0.03) / A, 1.1 + sink - 0.325 * up)
		peeks[i].Size, peeks[i].Rotation = UDim2.fromScale(0.2 / A, 0.2), if calm then 0 else 3 * math.sin(t * 2.2 + i)
	end
end

local function placeLogo(t: number, now: number)
	local c = if here.text then now - here.text else -1
	local z = LOGO_Z * (1 + 0.010 * math.sin(t * 1.9))
	local cx, cy = A / 2, LOGO_Y - 0.5 * (1 - back(if calm then 1 else cl(t / 0.5))) + 0.004 * math.sin(t * 1.9 + 1) -- it drops in from above
	local open = back(cl((c - 0.35) / 0.6))
	local beat = (1 - open) * 0.9 + 0.055 * math.sin(t * 2.6)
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
	end
	for _, w in standIn do
		w.label.Visible, w.label.Position = c < 0.1, UDim2.fromScale(0.5, cy + w.y)
	end
end

local function colourAt(p: number): Color3
	for i = 2, #RUN do
		local a, b = RUN[i - 1], RUN[i]
		if p <= (b[1] :: number) then
			return (a[2] :: Color3):Lerp(b[2] :: Color3, (p - (a[1] :: number)) / ((b[1] :: number) - (a[1] :: number)))
		end
	end
	return RUN[#RUN][2] :: Color3
end
local laid, filled = Vector2.zero, -1
local function placeBar(p: number, t: number, H: number, out: number)
	local bw = barWide()
	local s = BAR_H / bw -- the tube's height in its length
	if laid.X ~= A or laid.Y ~= H then -- what only the screen's shape changes
		laid = Vector2.new(A, H)
		bar.Size = UDim2.fromScale(bw / A, BAR_H)
		streak.Position, streak.Size = UDim2.fromScale(0.5, 0.2), UDim2.fromScale(1 - 0.39 * s, 0.14)
		rim.Size, rimLine.Thickness = UDim2.fromScale(1 - 0.036 * s, 0.964), math.max(1, 0.037 * BAR_H * H)
		tubeEdge.Thickness, markerEdge.Thickness = math.max(2, 0.0032 * H), math.max(2, 0.0032 * H)
		for i, l in lines do
			l.light.Position, l.light.Size = UDim2.fromScale(i / 5 + 0.0286 * s, 0.5), UDim2.fromScale(0.025 * s, 1)
			l.dark.Position, l.dark.Size = UDim2.fromScale(i / 5, 0.5), UDim2.fromScale(0.032 * s, 1)
		end
		marker.Size = UDim2.fromScale(0.27 * s, 0.84)
		percent.Position, percent.Size = UDim2.fromScale(0.5, 0.52), UDim2.fromScale(1.2 * s, 1.2)
		for _, w in standIn do
			w.scale.Scale = math.min(4, w.size * H / 1080) -- past 4 the engine draws no sharper letters
			if w.stroke then
				w.stroke.Thickness = math.max(2, 0.0064 * H) / w.scale.Scale -- the UIScale takes the stroke along
			end
		end
		local tall = math.max(28, 0.06 * H)
		skip.Size, skip.Position = UDim2.fromOffset(3 * tall, tall), UDim2.new(1, -2 * tall - 0.06 * H, 0, 0.035 * H + tall / 2) -- in the corner, clear of a phone's camera
		thumb.Visible, thumb.Size = tall < 46, UDim2.fromOffset(138, 46)
	end
	local y = (1 - back(cl((t - 0.05) / 0.5))) * 0.3 + 0.3 * io(out)
	bar.Position = UDim2.fromScale(0.5, BAR_Y + y)
	local x = 0.2 * s + (1 - 0.4 * s) * p -- the marker's middle
	marker.Position = UDim2.fromScale(x, 0.5)
	fill.Position, fill.Size = UDim2.fromScale(x / 2, 0.5), UDim2.fromScale(x, 1)
	if math.abs(x - filled) > 0.001 then
		filled = x
		local keys = {}
		for _, r in RUN do
			if (r[1] :: number) < x then
				table.insert(keys, ColorSequenceKeypoint.new((r[1] :: number) / x, r[2] :: Color3))
			end
		end
		local c = colourAt(x)
		table.insert(keys, ColorSequenceKeypoint.new(1, c))
		fillRun.Color = ColorSequence.new(keys)
		markerRun.Color = ColorSequence.new(c:Lerp(WHITE, 0.55), c:Lerp(Color3.new(), 0.06))
		beam.BackgroundColor3, beamRun.Offset = c:Lerp(WHITE, 0.4), Vector2.new(x - 0.5, 0)
	end
	writePercent(math.floor(p * 100 + 0.5))
end

---------------------------------------------------------------------------------------------------------- the tips
local theme: any = nil -- UI/UITheme, once the place is loaded
Random.new():Shuffle(TIPS) -- a new order every time, so it starts with another one and none comes twice in a row
local tipAt, tipFrom = 0, 0 -- which one stands there, and since when
local leaveAt: number? = nil -- when it began to leave
local asked = false -- a tap or a click: the next one
local rows: { any } = {}
local sculpted = false -- its words are in the game's own letters
root.InputBegan:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
		asked = true
	end
end)
-- the two rows of a tip: in a font every device has until the game's own letters are here
local function write(tip: { any })
	for _, r in rows do
		r.label:Destroy()
	end
	table.clear(rows)
	sculpted = theme ~= nil
	for i = 1, 2 do
		local r: any = {}
		if sculpted then
			r.label = theme.label(card, { Name = "Tip", Text = tip[3 + i], ZIndex = 37, Glow = true, XAlign = Enum.TextXAlignment.Left })
		else
			r.label = make("TextLabel", { Name = "Tip", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Font = Enum.Font.FredokaOne, Text = tip[3 + i], TextColor3 = WHITE, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 37 }, card)
			r.stroke = make("UIStroke", { Color = INK, LineJoinMode = Enum.LineJoinMode.Round }, r.label)
		end
		rows[i] = r
	end
end
local function placeCard(t: number, now: number, H: number, out: number)
	if leaveAt and now - leaveAt > TIP_SLIDE or tipAt == 0 then -- the next one
		tipAt = tipAt % #TIPS + 1
		tipFrom, leaveAt, asked = now, nil, false
		write(TIPS[tipAt])
		picture.ImageRectOffset = Vector2.new(TIPS[tipAt][1] % 4 * 256, TIPS[tipAt][1] // 4 * 256)
		signs.Image = ids[TIPS[tipAt][3]]
	elseif not leaveAt and (asked or now - tipFrom > TIP_TIME) then
		leaveAt = now
	elseif theme and not sculpted then
		write(TIPS[tipAt])
	end
	local tip, was = TIPS[tipAt], TIPS[(tipAt - 2) % #TIPS + 1]
	local w = math.min(1.14, A * 0.7)
	local come, go = 1 - (1 - cl((now - tipFrom) / TIP_SLIDE)) ^ 3, if leaveAt then io(cl((now - leaveAt) / TIP_SLIDE)) else 0
	local seen = come * (1 - go)
	local x = if calm then 0 else 0.12 * (1 - come) - 0.12 * go -- it comes from the right and leaves to the left
	card.Position = UDim2.fromScale(0.5, CARD_Y + (1 - back(cl((t - 0.05) / 0.5))) * 0.4 + 0.5 * io(out))
	card.Size = UDim2.fromScale(w / A, CARD_H)
	sideEdge.Thickness, cardEdge.Thickness, cardRim.Thickness = 0.006 * H, 0.006 * H, math.max(1, 0.004 * H)
	local high, low = (was[2][1] :: Color3):Lerp(tip[2][1], come), (was[2][2] :: Color3):Lerp(tip[2][2], come)
	groundRun.Color, side.BackgroundColor3 = ColorSequence.new(high, low), low:Lerp(INK, 0.45)
	local tile = 0.085
	local run = if calm then 0 else t / 10 % 1
	signs.Size = UDim2.fromScale(1 + 2 * tile / w, 1 + 2 * tile / CARD_H)
	signs.TileSize = UDim2.fromScale(tile / (w + 2 * tile), tile / (CARD_H + 2 * tile))
	signs.Position = UDim2.fromScale(0.5 + run * tile / w, 0.5 - run * tile / CARD_H)
	signs.ImageTransparency = 1 - 0.26 * seen * arrived(tip[3], now)
	local function at(o: any, px: number, py: number, pw: number, ph: number) -- in screen heights from the card's middle
		o.Position, o.Size = UDim2.fromScale(0.5 + px / w, 0.5 + py / CARD_H), UDim2.fromScale(pw / w, ph / CARD_H)
	end
	local left, bob = -w / 2, if calm then 0 else math.sin(t * 1.9)
	at(word, left + 0.345, -0.098 + 0.003 * bob, 0.1 * TIP[2] / CELL, 0.1)
	at(picture, left + 0.135 + x, -0.012 - 0.006 * bob, 0.235, 0.235)
	picture.ImageTransparency, picture.Rotation = 1 - seen * arrived("tips", now), 3 * bob
	for i, r in rows do
		at(r.label, left + 0.27 + (w - 0.3) / 2 + x, if i == 1 then -0.018 else 0.051, w - 0.3, 0.073)
		r.label.TextTransparency = 1 - seen
		if r.stroke then
			r.stroke.Thickness, r.stroke.Transparency = math.max(1.5, 0.006 * H), 1 - seen
		end
	end
end

---------------------------------------------------------------------------------------------------------- progress
local skipped = false
local target, shown = 0.05, 0
local doneAt: number? = nil -- when the load reached 100% and the way out began
local broken: { [string]: boolean } = {} -- a moving piece that failed once stands still from then on
for _, b in { skip, thumb } do
	b.Activated:Connect(function()
		skipped = true
	end)
end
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
	if not flyAt then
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
	pose(rigs[5], rootCF, now)
	-- the dark edge: 0.09 studs wide, as on the board, but never over EDGE_MAX pixels: the four ink copies are shifted, not
	-- grown, so close up a wider shift splits them off as a second, black figure (owner, 2026-12-21)
	local e = math.clamp(0.09 * H / (d * S), 1.5, math.max(1.5, EDGE_MAX * H / 1080))
	-- the frame round him: a square in steps of 32 pixels (at every new size the engine makes its picture anew), cut off at the
	-- screen; the camera looks through its middle, so on the page he is where he would be in a frame as big as the page
	local W, dist, r = A * H, pos.Magnitude, reach / S
	local side = math.ceil((2 * r / math.sqrt(math.max(dist * dist - r * r, 1e-4)) * dist / d * H + 8) / 32) * 32
	local fw, fh = math.min(side, math.ceil(W)), math.min(side, math.ceil(H))
	local x0 = math.round(math.clamp(W / 2 + pos.X / d * H - fw / 2, 0, math.max(0, W - fw)))
	local y0 = math.round(math.clamp(H / 2 - pos.Y / d * H - fh / 2, 0, math.max(0, H - fh)))
	local fx, fy = (x0 + fw / 2 - W / 2) / H, (y0 + fh / 2 - H / 2) / H
	local fov = math.deg(2 * math.atan(fh / H / 2 / math.sqrt(1 + fx * fx + fy * fy)))
	cam.CFrame, cam.FieldOfView = CFrame.lookAt(Vector3.zero, Vector3.new(fx, -fy, -1)), fov
	softCam.CFrame, softCam.FieldOfView = CFrame.lookAt(Vector3.zero, Vector3.new(fx + 0.5 / H, -fy - 0.5 / H, -1)), fov
	local light = SUN:Lerp(FACE, cl(F / 0.8)).Unit
	for i, v in views do
		v.Visible, v.LightDirection = not gone and (i == 5 or not slow), light
		if v.Visible then
			local o = EDGE_DIRS[i] or Vector2.zero
			v.Position, v.Size = UDim2.fromOffset(x0 + o.X * e, y0 + o.Y * e), UDim2.fromOffset(fw, fh)
			v.ZIndex = (if F > 0.2 then FLY_TOP else FLY_Z) + math.max(0, i - 4) -- in the end he flies in front of everything; the avatar over its edge
			rigs[i].world:BulkMoveTo(rigs[i].parts, rigs[5].cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
end

local late = 0 -- the share of the last frames that took over 1/25 s
local rushes = false -- the way out goes by his flight into the camera
-- Studio QA seam: the workspace attribute QALoadingHold keeps the screen up that many seconds (for captures), at the progress
-- QALoadingAt while it is set (tools/loading_shot.py moves it, and QALoadingRush, during the hold)
local held = STUDIO
local function qa(name: string): number?
	return if held then tonumber(workspace:GetAttribute(name)) else nil
end
local render = RunService.RenderStepped:Connect(function(dt: number)
	local goal = if (qa("QALoadingHold") or 0) > 0 then math.min(target, qa("QALoadingAt") or 1) else target
	shown += (goal - shown) * math.min(1, dt * 5)
	if goal >= 1 and shown > 0.995 then
		shown = 1
	end
	local now = os.clock()
	local t = now - t0
	local size = gui.AbsoluteSize
	A = math.max(size.X, 1) / math.max(size.Y, 1)
	calm = GuiService.ReducedMotionEnabled or theme ~= nil and theme.Motion.reduced == true
	late += ((if dt > 0.04 then 1 else 0) - late) * 0.03
	slow = slow or t > 3 and late > 0.6
	still = cl(still + (if calm or slow then dt else -dt) / 0.5)
	for _, p in pics do
		p.im.ImageTransparency = 1 - p.alpha * arrived(p.name, now) * (if p.near then 1 - still else 1)
	end
	local F = qa("QALoadingRush") or if doneAt and rushes then now - (doneAt :: number) else -1
	moving("world", placeWorld, t, now, size.Y)
	moving("logo", placeLogo, t, now)
	moving("pets", placePets, t, now, F)
	moving("bar", placeBar, shown, t, size.Y, cl(F / 0.8))
	moving("tips", placeCard, t, now, size.Y, cl(F / 0.8))
	moving("flight", fly, now, size.Y, F, dt)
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
task.spawn(function()
	safely("letters", function()
		theme = (require :: any)(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
	end)
end)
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
local from = os.clock()
while not skipped and os.clock() - from < (qa("QALoadingHold") or 0) do
	task.wait(0.1)
end
held = false
local newcomer = player:GetAttribute("IntroPending") == true -- before LoadingReady: the opening film answers that by clearing it
player:SetAttribute("LoadingReady", true)
-- the way out: the bar reaches 100%, he flies into the camera, and as he fills the lens the clouds rush in from the sides and
-- shut over the screen (owner, 2026-12-23: "I really liked that look of the clouds"). After SKIP, in Reduced Motion or without
-- an avatar they shut at once
if not skipped then
	waitUntil(function(): boolean
		return shown >= 1 and (flyU > 0.98 or not flyAt) -- the bar is full and he has reached the end of his climb
	end, 3)
end
local clouds: any = nil
if player:GetAttribute("ClientModules") ~= nil then -- it is loaded, so the require cannot wait
	safely("clouds", function()
		clouds = (require :: any)(player:FindFirstChild("PlayerScripts"):FindFirstChild("UI"):FindFirstChild("CloudCover"))
	end)
end
rushes = not skipped and not calm and flyAt ~= nil
doneAt = os.clock()
if rushes then
	task.wait(RUSH_T - MEET) -- they meet as he goes through the lens; sooner, and they hid him while he was small
end
if clouds then
	safely("clouds", function()
		clouds.Look() -- it has a screen from here on: over this one while it shuts, and then back in its own place
		local own = playerGui:FindFirstChild("CloudCover") :: ScreenGui
		local order = own.DisplayOrder
		own.DisplayOrder = gui.DisplayOrder + 1
		clouds.Close(SHUT)
		own.DisplayOrder = order
	end)
else
	TweenService:Create(cover, TweenInfo.new(SHUT), { BackgroundTransparency = 0 }):Play()
	task.wait(SHUT)
end
render:Disconnect()
if clouds then -- the wall of clouds lives there for as long as the game needs; clicks pass through it from here on
	root:Destroy()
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
else -- the sheet of sky has held until now
	root:Destroy()
	TweenService:Create(cover, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
	task.wait(0.3)
end
gui:Destroy()
