--!strict
-- LoadingScreen (Day 17, owner: "Add a loading screen"): a LocalScript in ReplicatedFirst, so it is up before anything
-- else replicates. It replaces Roblox's default screen with the game's look (Breeze Valley sky, "Constellation", a
-- progress bar with a spinning star, rotating tips) and waits until the game is ready: the place loaded, the character,
-- the save (DataLoaded), the client controllers (ClientBootstrap's ClientModules attribute) and the hub's assets
-- (ContentProvider: the HubIsland model and the UI icons). Then it sets the LocalPlayer attribute LoadingReady
-- (FlightClient asks for a new player's intro flight on it), holds until that flight is in the air (IntroPending /
-- ActiveState) and fades out. Never blocks: SKIP shows after SKIP_AFTER seconds and every wait gives up at
-- HARD_TIMEOUT. Scale-only layout (sizes are recomputed as scale on every resize), phone and PC.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local HARD_TIMEOUT = 30 -- s: the loading waits give up by then, whatever is still missing
local SKIP_AFTER = 8 -- s before SKIP shows
local PRELOAD_MAX = 10 -- s the asset preload may hold the screen
local INTRO_HOLD = 8 -- s to wait for a new player's intro flight to take off
local FADE = 0.6
local TIP_SECONDS = 3.5
local FONT = Enum.Font.FredokaOne
local WHITE = Color3.new(1, 1, 1)
local INK = Color3.new(0, 0, 0)
local GOLD = Color3.fromRGB(255, 224, 51) -- UITheme.Colors.Gold
local TIPS = {
	"Fly through Star Rings to fly further!",
	"Pets in your pen earn Stardust for you.",
	"Stop the timing bar in the green for a Perfect launch!",
	"New wings take you to new parts of the sky.",
	"Storm clouds drain your flight. Fly around them!",
	"Every part of the sky has its own pets to find.",
}

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o: any = Instance.new(class)
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end

local function centred(props: { [string]: any }): { [string]: any }
	props.AnchorPoint = Vector2.new(0.5, 0.5)
	props.BackgroundTransparency = props.BackgroundTransparency or 1
	props.BorderSizePixel = 0
	return props
end

local function text(name: string, parent: Instance, pos: UDim2, size: UDim2, maxSize: number, color: Color3?): (any, any)
	local l = make("TextLabel", centred({
		Name = name, Position = pos, Size = size, Font = FONT, Text = "", TextColor3 = color or WHITE,
		TextWrapped = true, TextScaled = true, ZIndex = 3,
	}), parent)
	make("UITextSizeConstraint", { MinTextSize = 12, MaxTextSize = maxSize }, l)
	return l, make("UIStroke", { Color = INK, Thickness = 2 }, l)
end

---------------------------------------------------------------------------------------------------------- build
local gui = make("ScreenGui", {
	Name = "LoadingScreen", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = 1000,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, nil)
local root = make("CanvasGroup", { Name = "Root", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, Active = true }, gui)
local sky = make("Frame", { Name = "Sky", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0 }, root)
make("UIGradient", {
	Rotation = 90,
	Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(38, 92, 214)),
		ColorSequenceKeypoint.new(0.55, Color3.fromRGB(110, 182, 255)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(214, 236, 255)),
	}),
}, sky)
-- a few stars in the deep blue at the top
for i, p in { { 0.12, 0.1 }, { 0.27, 0.2 }, { 0.41, 0.07 }, { 0.6, 0.16 }, { 0.74, 0.06 }, { 0.88, 0.22 }, { 0.07, 0.3 }, { 0.93, 0.33 } } do
	local star = make("Frame", centred({
		Name = "Star" .. i, Position = UDim2.fromScale(p[1], p[2]), Size = UDim2.fromScale(0.012 + 0.006 * (i % 3), 0.012 + 0.006 * (i % 3)),
		BackgroundColor3 = WHITE, BackgroundTransparency = 0.15 + 0.1 * (i % 3), Rotation = 45, ZIndex = 2,
	}), sky)
	star.SizeConstraint = Enum.SizeConstraint.RelativeYY
end

local title, titleStroke = text("Title", root, UDim2.fromScale(0.5, 0.36), UDim2.fromScale(0.9, 0.17), 140)
title.Text = "Constellation"
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(WHITE, GOLD) }, title)

local status, statusStroke = text("Status", root, UDim2.fromScale(0.5, 0.575), UDim2.fromScale(0.8, 0.05), 40)
local bar = make("Frame", centred({ Name = "Bar", Position = UDim2.fromScale(0.5, 0.64), Size = UDim2.fromScale(0.5, 0.04), ZIndex = 3 }), root)
local track = make("Frame", centred({
	Name = "Track", Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(27, 28, 34),
	BackgroundTransparency = 0.15, ZIndex = 3,
}), bar)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, track)
local trackStroke = make("UIStroke", { Color = INK, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, track)
local fill = make("Frame", {
	Name = "Fill", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(0.04, 1),
	BackgroundColor3 = WHITE, BorderSizePixel = 0, ZIndex = 4,
}, track)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, fill)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(155, 254, 41), Color3.fromRGB(79, 230, 20)) }, fill) -- UITheme Lime
-- the spinning star: a gold diamond turning at the tip of the fill
local spinner = make("Frame", centred({
	Name = "Spinner", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(1.7, 1.7), BackgroundColor3 = GOLD,
	BackgroundTransparency = 0, ZIndex = 6,
}), bar)
make("UIAspectRatioConstraint", { AspectRatio = 1, DominantAxis = Enum.DominantAxis.Height }, spinner)
make("UICorner", { CornerRadius = UDim.new(0.22, 0) }, spinner)
local spinStroke = make("UIStroke", { Color = INK, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, spinner)

local tip, tipStroke = text("Tip", root, UDim2.fromScale(0.5, 0.75), UDim2.fromScale(0.8, 0.055), 36)
local skip = make("TextButton", centred({
	Name = "Skip", Position = UDim2.fromScale(0.5, 0.9), Size = UDim2.fromScale(0.2, 0.07), Font = FONT, Text = "SKIP",
	TextColor3 = WHITE, TextScaled = true, BackgroundColor3 = Color3.fromRGB(70, 68, 79), BackgroundTransparency = 0,
	AutoButtonColor = true, Visible = false, ZIndex = 5,
}), root)
make("UICorner", { CornerRadius = UDim.new(0.3, 0) }, skip)
local skipStroke = make("UIStroke", { Color = INK, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, skip)
make("UIPadding", { PaddingTop = UDim.new(0.18, 0), PaddingBottom = UDim.new(0.18, 0) }, skip)

-- sizes as scale from the screen's pixels: the bar about 0.9 screen heights wide (never over 80 % of the width), SKIP
-- at least 46 px tall (touch), outlines thicker on big screens
local function layout()
	local a = gui.AbsoluteSize
	local w, h = math.max(a.X, 1), math.max(a.Y, 1)
	bar.Size = UDim2.fromScale(math.min(0.9 * h / w, 0.8), 0.04)
	local skipH = math.max(0.07, 46 / h)
	skip.Size = UDim2.fromScale(math.min(skipH * 3.2 * h / w, 0.5), skipH)
	local px = math.clamp(h / 300, 1.5, 4)
	titleStroke.Thickness = px * 1.6
	for _, s in { statusStroke, tipStroke, trackStroke, spinStroke, skipStroke } do
		s.Thickness = px
	end
end

gui.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
layout()

---------------------------------------------------------------------------------------------------------- progress
local t0 = os.clock()
local skipped = false
local target, shown = 0.05, 0
local stage = "Loading the sky"
local tipIndex, tipAt = math.random(1, #TIPS), os.clock()
tip.Text = TIPS[tipIndex]
skip.Activated:Connect(function()
	skipped = true
end)

local render = RunService.RenderStepped:Connect(function(dt: number)
	shown += (target - shown) * math.min(1, dt * 5)
	fill.Size = UDim2.fromScale(math.clamp(shown, 0.04, 1), 1)
	spinner.Position = UDim2.fromScale(math.clamp(shown, 0.04, 1), 0.5) -- rides the fill's tip
	spinner.Rotation = (spinner.Rotation + dt * 200) % 360
	local line = string.format("%s... %d%%", stage, math.floor(shown * 100 + 0.5))
	if status.Text ~= line then
		status.Text = line
	end
	local now = os.clock()
	if now - tipAt > TIP_SECONDS then
		tipIndex, tipAt = tipIndex % #TIPS + 1, now
		tip.Text = TIPS[tipIndex]
	end
	if not skip.Visible and now - t0 > SKIP_AFTER then
		skip.Visible = true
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
target, stage = 0.3, "Getting your wings ready"
waitUntil(function(): boolean
	local c = player.Character
	return c ~= nil and c:FindFirstChild("HumanoidRootPart") ~= nil
end, HARD_TIMEOUT)
target, stage = 0.45, "Loading your save"
waitUntil(function(): boolean
	return player:GetAttribute("DataLoaded") == true
end, HARD_TIMEOUT)
target = 0.6
waitUntil(function(): boolean
	return player:GetAttribute("ClientModules") ~= nil -- ClientBootstrap: every controller has run Init
end, HARD_TIMEOUT)
target, stage = 0.7, "Polishing the stars"

-- the hub's assets: the HubIsland model (what has streamed in) and every UI icon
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
		for _, v in ids do
			if type(v) == "string" and string.find(v, "rbxassetid://", 1, true) then
				table.insert(list, v)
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

target, stage = 1, "Taking off"
player:SetAttribute("LoadingReady", true)
-- a new player's intro flight: hold until it is in the air (the server clears IntroPending as it starts it), so the
-- first thing they see is the sky, not the pad
local introStop = os.clock() + INTRO_HOLD
while player:GetAttribute("IntroPending") == true and player:GetAttribute("ActiveState") == "Hub" and not skipped and os.clock() < introStop do
	task.wait(0.1)
end
if player:GetAttribute("ActiveState") ~= "Hub" then
	task.wait(0.25) -- the first flight frames move the character and the camera into the sky under the cover
end

TweenService:Create(root, TweenInfo.new(FADE, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { GroupTransparency = 1 }):Play()
task.wait(FADE)
render:Disconnect()
gui:Destroy()
