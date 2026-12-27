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
-- pets of the game that fly along or peek out from behind the heaps (tools/art/loading_pets.py);
-- and the mascot in 3D (owner, 2026-12-27: "have the capybara be the loading screen mascot instead of the user, make it do a
-- orbital type of loop around the game title and jump at the player"): the Angel Capybara, the game's own model. It comes in from
-- far off and circles the name, behind it and in front again, looking at the player as it passes. At 100% it brakes in front,
-- ducks and leaps into the lens, and as it fills it the clouds rush in from the sides and shut over the screen. Its model lies next
-- to this script as ReplicatedFirst.LoadingMascot, so it is there first (tools/loading_mascot.luau copies the pet; run it again
-- when the pet's model changes).
-- The sky's colours and the name stand from the first frame on; every picture fades in when it arrives and nothing waits
-- for one. Reduced Motion: no heaps, no leap, the pets hold still, the mascot hovers under the name, the tips only fade. Slow
-- devices: no heaps, no edge round the mascot.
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
	{ 0, BLUE, "coin", "Golden rings pay you", "on every flight!" }, { 0, BLUE, "coin", "Rings in a row pay", "more money and luck!" },
	{ 1, VIOLET, "feather", "Better wings fly", "faster and farther!" }, { 2, BLUE, "feather", "Your stamina bar shows", "how far you can fly!" },
	{ 3, VIOLET, "star", "Press Launch on green", "for a perfect start!" }, { 4, VIOLET, "paw", "The farther you fly,", "the rarer the pets!" },
	{ 5, BLUE, "paw", "Every landing lets you", "save a new pet!" }, { 6, PINK, "paw", "Bigger pets earn", "more money!" },
	{ 7, VIOLET, "paw", "Golden and Rainbow pets", "earn way more!" }, { 6, PINK, "paw", "Merge 3 matching pets", "into a bigger one!" },
	{ 8, BLUE, "coin", "Pets in your pen earn", "money all the time!" }, { 9, VIOLET, "star", "You earn money even", "while you are away!" },
	{ 10, GREEN, "star", "Grow the Sky Tree", "to earn more money!" }, { 11, GOLD, "feather", "Train your wings", "to fly even farther!" },
	{ 12, GREEN, "star", "Play longer to open", "more free gifts!" }, { 13, BLUE, "paw", "Come back every day", "for better free pets!" },
	{ 14, VIOLET, "star", "Sky events can make", "pets extra special!" }, { 15, GOLD, "star", "Each new pet in the", "Index earns you more!" },
	{ 5, PINK, "paw", "Put your best pets", "in your pen!" },
}
-- the percent in the name's letters: load_digits (tools/art/title_font.py loading), every cell CELL px high. Character ->
-- { x, width, step to the next in cell heights }; PEN = from the pen back to a cell's left edge. Below them, at { x, width }, are two words
local CELL, PEN = 137, 0.0908
local SKIP, TIP = { 0, 225 }, { 256, 191 }
local DIGITS: { [string]: { number } } = {
	["0"] = { 0, 87, 0.4527 }, ["1"] = { 87, 67, 0.3030 }, ["2"] = { 154, 88, 0.4534 }, ["3"] = { 242, 87, 0.4527 }, ["4"] = { 329, 86, 0.4408 }, ["5"] = { 415, 79, 0.3946 },
	["6"] = { 494, 83, 0.4169 }, ["7"] = { 577, 83, 0.4177 }, ["8"] = { 660, 85, 0.4333 }, ["9"] = { 745, 83, 0.4169 }, ["%"] = { 828, 111, 0.6239 },
}
-- the world, in screen heights. It slides to the left, because the pets fly to the right: far things hardly, near ones quickly.
-- The seas: { picture, width, foot, height / width, speed }; four of a kind stand side by side, for the pictures wrap
local SEAS = { { "far", 1.25, 0.885, 256 / 1024, 0.01 }, { "sea", 1.5, 1.13, 352 / 1024, 0.035 } }
-- the near heaps go through a bowl: down the right edge, under the screen's foot and up the left one, so that the mascot, the bar and
-- the tips stay free: { which of the two, place, middle, width, speed }
local HEAPS = { { 2, 0.2, 1.20, 0.91, 0.17 }, { 1, 1.3, 1.23, 0.82, 0.18 }, { 2, 2.35, 1.20, 0.95, 0.17 }, { 1, 3.4, 1.23, 0.87, 0.18 } }
local BOWL, ROLL = 0.3, 13 -- how much higher they are at the edges, and degrees they lean there
-- the pets that fly along: { picture, x from the left edge (below 0: from the right one), y, size, wing beats a second, layer }; each
-- picture holds nine poses of one beat, 3 x 3, POSE px each
local POSE = 341
local FLOCK = { { "dragon", 0.17, 0.53, 0.32, 1.2, 9 }, { "pegasus", -0.15, 0.54, 0.26, 1.5, 9 }, { "phoenix", 0.12, 0.14, 0.14, 1.8, 5 } } -- clear of the mascot's orbit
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
-- the mascot, in screen heights: the camera sits at the origin and looks down -z; a point at depth d shows at
-- (A/2 + x/d, HY - y/d), as if the page were a window
local HY = 0.5
local STUDS = 17 -- studs a screen height: so big that it stands 0.3 screen heights tall in front and half that behind the name
local DEEP, NEARER = 1.75, 0.5 -- the depth of the orbit's middle (the name's), and how much nearer and farther it goes
local ORBIT_Y, ORBIT_H, TILT = 0.29, 0.185, 0.03 -- its middle, its half height, and how much higher it is on the right
local ROUND, HURRY = 4.6, 1.9 -- s once round, and how much quicker when the load is done
local DUCK, LEAP_T = 0.42, 1.3 -- s it brakes and ducks for before the leap, and s until its face is at the lens
local SUN = -Vector3.new(0.6, 0.7, 0.55).Unit -- its light comes from the clouds' side: the right, above, a little in front
local FACE = -Vector3.new(0.25, 0.4, 1).Unit -- and comes round to its face as it leaps at the camera, or that would be grey
local BEAT_HZ, DOWN, SWEEP, BOB = 1.7, 0.4, 34, 0.35 -- wing beats a second, the share of one they go down, degrees they lie back, studs a beat lifts it
local EDGE_MAX = 4 -- pixels at 1080 lines
local BEHIND = 10 -- its dark copies stand so many times as far off, and are so many times as big
local EDGE_DIRS = { Vector2.new(1, 0), Vector2.new(-1, 0), Vector2.new(0, 1), Vector2.new(0, -1) }

-- a part of the mascot hangs from another by its joint: where = that one * a * its turn * b
type Joint = { part: number, from: number, a: CFrame, b: CFrame, name: string, side: number }
type Rig = { world: WorldModel, parts: { BasePart }, cfs: { CFrame }, joints: { Joint }, lids: { BasePart }, edges: { { BasePart } } }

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
-- the mascot: one ViewportFrame, with four copies of it in ink behind it in the same world, shifted a little, for its dark edge:
-- the engine makes the pictures of several ViewportFrames in different frames, so an edge in frames of its own trailed behind
-- the mascot (2026-12-27). It covers the mascot and not the page: in a viewport as wide as the page the engine drew it in double
-- pixels (2026-12-23). Behind the name, in front of it, over everything
local FLY_Z, FLY_FRONT, FLY_TOP = 6, 12, 40
local view = make("ViewportFrame", {
	Name = "Flyer", BackgroundTransparency = 1, BorderSizePixel = 0, Visible = false, ZIndex = FLY_Z,
	Ambient = Color3.fromRGB(164, 184, 238), LightColor = Color3.fromRGB(255, 232, 186), LightDirection = SUN,
}, root)
local cam = make("Camera", {}, view)
view.CurrentCamera = cam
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

---------------------------------------------------------------------------------------------------------- the mascot
-- a copy of the pet to pose by hand: each part turns about its Joint, on the part JointParent names (tools/stud_pets_swap.py)
local function rigOf(model: Model, world: WorldModel): Rig
	local c = model:Clone()
	local root = c:FindFirstChild("Root") :: BasePart
	local rig: Rig = { world = world, parts = { root }, cfs = { CFrame.identity }, joints = {}, lids = {}, edges = {} }
	local index: { [string]: number } = { Root = 1 }
	local grew = true
	while grew do -- a part comes after the one it hangs from
		grew = false
		for _, p in c:GetChildren() do
			local up = p:GetAttribute("JointParent") or "Root"
			if p:IsA("BasePart") and not index[p.Name] and index[up] then
				local from = rig.parts[index[up]]
				local joint = p:FindFirstChild("Joint") :: Attachment
				local at = CFrame.new(joint.WorldPosition)
				table.insert(rig.parts, p)
				index[p.Name] = #rig.parts
				table.insert(rig.joints, {
					part = #rig.parts, from = index[up], a = from.CFrame:Inverse() * at, b = at:Inverse() * p.CFrame,
					name = p.Name, side = if string.match(p.Name, "L$") then -1 else 1,
				})
				if string.match(p.Name, "^Lid") then
					table.insert(rig.lids, p)
				end
				grew = true
			end
		end
	end
	c.Parent = world
	for i = 1, #EDGE_DIRS do
		rig.edges[i] = {}
		for k, p in rig.parts do
			local e = p:Clone()
			e.Size *= BEHIND
			e.Color, e.Material = INK, Enum.Material.SmoothPlastic
			if e:IsA("MeshPart") then
				e.TextureID = "" -- it hides the colour
			end
			e.Parent = world
			rig.edges[i][k] = e
		end
	end
	return rig
end

-- the turns of its joints this frame, in degrees (fly() sets them): how far the wings are lifted and swept back; the fore and the hind
-- legs forward, and how they bend; the head
local WING, FORE, HIND, KNEE, HEAD = 0, 0, 0, 0, Vector3.zero
local function turnOf(j: Joint, t: number): CFrame
	local n, s = j.name, j.side
	if n == "WingL" or n == "WingR" then
		return CFrame.Angles(0, 0, s * math.rad(WING)) * CFrame.Angles(0, -s * math.rad(SWEEP), 0)
	elseif string.match(n, "^Leg") then
		return CFrame.Angles(math.rad((if string.match(n, "F") then FORE else HIND) + 9 * math.sin(t * 7 + s * 1.3)), 0, 0)
	elseif string.match(n, "^Shin") then
		return CFrame.Angles(math.rad(KNEE), 0, 0)
	elseif n == "Head" then
		return CFrame.Angles(0, math.rad(HEAD.Y), 0) * CFrame.Angles(math.rad(HEAD.X), 0, math.rad(HEAD.Z))
	elseif n == "EarL" or n == "EarR" then
		return CFrame.Angles(math.rad(-14 + 8 * math.sin(t * 9 + s)), 0, 0) -- the wind of its flight
	elseif n == "Halo" then
		return CFrame.Angles(0, t * 1.4, 0)
	end
	return CFrame.identity
end
-- where every part is this frame, and the dark copies: seen from the camera (the origin) as big as it, e studs aside
local function pose(rig: Rig, rootCF: CFrame, t: number, e: number)
	local cfs = rig.cfs
	cfs[1] = rootCF
	for _, j in rig.joints do
		cfs[j.part] = cfs[j.from] * j.a * turnOf(j, t) * j.b
	end
	rig.world:BulkMoveTo(rig.parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	for i, copy in rig.edges do
		local aside = Vector3.new(EDGE_DIRS[i].X, EDGE_DIRS[i].Y, 0) * e
		local far = {}
		for k, cf in cfs do
			far[k] = cf + cf.Position * (BEHIND - 1) + aside * BEHIND
		end
		rig.world:BulkMoveTo(copy, far, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- the mascot, its middle (from its root, between its feet) and how far a wing tip gets from there
local mascot: Rig? = nil
local centre, reach = Vector3.zero, 6
local flyAt: number? = nil -- when it started coming in
local function buildMascot(model: Model)
	local rig = rigOf(model, make("WorldModel", {}, view))
	mascot = rig
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	for _, p in rig.parts do
		lo, hi = lo:Min(p.Position - p.Size / 2), hi:Max(p.Position + p.Size / 2)
	end
	centre, reach = (lo + hi) / 2, (hi - lo).Magnitude / 2 + 1
	flyAt = os.clock()
end

-- it comes once its meshes are here, or it would come in piece by piece
task.spawn(function()
	local model = ReplicatedFirst:WaitForChild("LoadingMascot", HARD_TIMEOUT)
	if not model then
		return
	end
	pcall(function()
		ContentProvider:PreloadAsync({ model })
	end)
	safely("mascot", function()
		buildMascot(model :: Model)
	end)
end)

---------------------------------------------------------------------------------------------------------- its flight
local A = 16 / 9
local function world(sx: number, sy: number, d: number): Vector3
	return Vector3.new((sx - A / 2) * d, (HY - sy) * d, -d)
end
-- its place at turn (radians since the left end): to the right in front of the name, back to the left behind it
local function orbit(turn: number): Vector3
	local side, front = -math.cos(turn), math.sin(turn)
	local wide = math.clamp(A / 2 - 0.33, 0.56, 0.64) -- clear of the name's wings where it goes from behind to in front
	return world(A / 2 + wide * side, ORBIT_Y + ORBIT_H * front - TILT * side, DEEP - NEARER * front)
end
-- how it faces there: along its way, leaning a little into the turn
local function facing(turn: number): CFrame
	local h = (orbit(turn + 0.02) - orbit(turn - 0.02)).Unit
	local r0 = h:Cross(Vector3.yAxis).Unit
	local u0 = r0:Cross(h)
	local lean = 0.26 -- it always turns left
	return CFrame.fromMatrix(Vector3.zero, r0 * math.cos(lean) + u0 * math.sin(lean), u0 * math.cos(lean) - r0 * math.sin(lean), -h)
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

-- Studio QA seam: the workspace attribute QALoadingHold keeps the screen up that many seconds (for captures), at the progress
-- QALoadingAt while it is set (tools/loading_shot.py moves it, QALoadingTurn (the mascot's place on its orbit, in degrees) and
-- QALoadingRush (s into its leap) during the hold)
local held = STUDIO
local function qa(name: string): number?
	return if held then tonumber(workspace:GetAttribute(name)) else nil
end
local turn, pace = -0.5, 1 -- where it is on its orbit, and how fast it goes round
local beats = 0 -- how many times the wings have beaten
local rotS: CFrame? = nil -- the turn it shows: eased toward the way it faces
local leapFrom, leapWay = Vector3.new(0, 0, -1), Vector3.zero -- where it was at 100%, and how fast it flew
local function fly(now: number, H: number, F: number, dt: number)
	local rig = mascot
	if not flyAt or not rig then
		return
	end
	dt = math.min(dt, 0.05)
	local t = now - t0
	beats += dt * BEAT_HZ * (if F > 0 then 1.5 else 1)
	local ph = beats % 1
	local f = if ph < DOWN then math.cos(math.pi * ph / DOWN) else -math.cos(math.pi * (ph - DOWN) / (1 - DOWN)) -- +1 wings up, -1 down
	WING, FORE, HIND, KNEE = -8 + 30 * f, 30, -48, -26
	local pos, rot
	if F <= 0 then
		pace += ((if doneAt or target >= 1 then HURRY else 1) - pace) * (1 - math.exp(-dt * 4))
		turn = if calm then math.pi / 2 else math.rad(qa("QALoadingTurn") or math.deg(turn + dt * pace * (1 - 0.25 * math.sin(turn)) * 2 * math.pi / ROUND)) -- a little longer in front
		local far = 1 - io(cl((now - (flyAt :: number)) / 1.1)) -- it comes in from far off
		pos, rot = orbit(turn) + (if calm then Vector3.new(0, -0.05, -0.3) else Vector3.new(0, 0, -5 * far * far)), facing(turn)
		leapFrom, leapWay = pos, rot.LookVector * 0.55
	else
		-- it brakes and ducks, its hind legs under it and the wings up high; then it leaps: up a little, and into the lens
		local duck, s = io(cl(F / DUCK)), cl((F - DUCK) / (LEAP_T - DUCK))
		local from = leapFrom + leapWay * 0.22 * (1 - math.exp(-F / 0.22)) + Vector3.new(0, -0.06, -0.1) * duck
		local x, y, mid = A / 2 - from.X / from.Z, HY + from.Y / from.Z, io(cl(s / 0.75)) -- on the screen: to its middle, in an arc
		pos = world(x + (A / 2 - x) * mid, y + (0.64 - y) * mid - 0.4 * s * (1 - s), -from.Z * (0.2 / -from.Z) ^ s ^ 1.5) -- it grows evenly
		local out = io(cl(s / 0.35))
		rot = CFrame.lookAt(Vector3.zero, -pos.Unit) * CFrame.Angles(math.rad(16 * duck * (1 - out)), 0, 0)
		WING = (-8 + 30 * f) * (1 - duck) + duck * (30 - 62 * io(cl(s / 0.4)) + 40 * io(cl((s - 0.45) / 0.5)))
		FORE, HIND, KNEE = 30 - 20 * duck + 62 * out, -48 + 84 * duck - 100 * out, -26 - 30 * duck + 44 * out
	end
	rotS = if rotS then rotS:Lerp(rot, 1 - math.exp(-dt * (if F > 0 then 11 else 9))) else rot
	rot = rotS :: CFrame
	local d = -pos.Z
	-- in front of the name it looks at the player, behind it where it flies
	local see = rot:VectorToObjectSpace(-pos.Unit)
	local look = if F > 0 then 1 else io(cl(0.5 + 1.6 * math.sin(turn)))
	HEAD = Vector3.new(cl(math.deg(math.asin(see.Y)), -20, 25), cl(math.deg(math.atan2(-see.X, -see.Z)), -62, 62), 0) * look
		+ Vector3.new(4 * math.sin(t * 1.7), 0, 5 * math.sin(t * 1.1))
	local rootCF = CFrame.new(pos * STUDS) * rot
	rootCF += rootCF:VectorToWorldSpace(-centre) - Vector3.new(0, BOB * f, 0) -- each downstroke lifts it a little
	-- the dark edge: 0.09 studs wide, but never over EDGE_MAX pixels: the ink copies are shifted, not grown, so close up a
	-- wider shift splits them off as a second, black figure (owner, 2026-12-21)
	local e = math.clamp(0.09 * H / (d * STUDS), 1.5, math.max(1.5, EDGE_MAX * H / 1080))
	if slow or d < 0.42 then -- this near, the lens stands among the copies
		for _, copy in rig.edges do
			for _, p in copy do
				p:Destroy()
			end
		end
		table.clear(rig.edges)
	end
	pose(rig, rootCF, t, e / H * d * STUDS)
	local shut = t % 3.1 < 0.13
	for _, l in rig.lids do
		l.Transparency = if shut then 0 else 1
	end
	-- the frame round it: a square in steps of 32 pixels (at every new size the engine makes its picture anew), cut off at the
	-- screen; the camera looks through its middle, so on the page it is where it would be in a frame as big as the page
	local W, dist, r = A * H, pos.Magnitude, reach / STUDS
	local side = math.ceil((2 * r / math.sqrt(math.max(dist * dist - r * r, 1e-4)) * dist / d * H + 8) / 32) * 32
	local fw, fh = math.min(side, math.ceil(W)), math.min(side, math.ceil(H))
	local x0 = math.round(math.clamp(W / 2 + pos.X / d * H - fw / 2, 0, math.max(0, W - fw)))
	local y0 = math.round(math.clamp(H / 2 - pos.Y / d * H - fh / 2, 0, math.max(0, H - fh)))
	local fx, fy = (x0 + fw / 2 - W / 2) / H, (y0 + fh / 2 - H / 2) / H
	local fov = math.deg(2 * math.atan(fh / H / 2 / math.sqrt(1 + fx * fx + fy * fy)))
	cam.CFrame, cam.FieldOfView = CFrame.lookAt(Vector3.zero, Vector3.new(fx, -fy, -1)), fov
	view.Visible, view.LightDirection = F <= LEAP_T + 0.1, SUN:Lerp(FACE, cl(F / 0.5)).Unit
	view.Position, view.Size = UDim2.fromOffset(x0, y0), UDim2.fromOffset(fw, fh)
	view.ZIndex = if F > DUCK then FLY_TOP elseif F > 0 or math.sin(turn) > 0 then FLY_FRONT else FLY_Z
end

local late = 0 -- the share of the last frames that took over 1/25 s
local rushes = false -- the way out goes by its leap into the lens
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
-- the way out: the bar reaches 100%, the mascot leaps into the lens, and as it fills it the clouds rush in from the sides and
-- shut over the screen (owner, 2026-12-23: "I really liked that look of the clouds"). After SKIP, in Reduced Motion or without
-- the mascot they shut at once
if not skipped then
	waitUntil(function(): boolean
		return shown >= 1
	end, 3)
	local stop = os.clock() + 2.5
	while flyAt and not calm and not skipped and math.sin(turn) < 0.5 and os.clock() < stop do
		task.wait() -- it leaps from in front of the name
	end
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
	task.wait(LEAP_T - MEET) -- they meet as its face fills the lens; sooner, and they hid it while it was small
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
