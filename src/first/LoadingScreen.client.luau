--!strict
-- LoadingScreen (Day 17, owner: "Add a loading screen"; Day 19, owner: "fancier loading screen"): a LocalScript in
-- ReplicatedFirst, so it is up before anything else replicates. It replaces Roblox's default screen with the game's
-- look and waits until the game is ready: the place loaded, the character, the save (DataLoaded), the client
-- controllers (ClientBootstrap's ClientModules attribute) and the hub's assets (ContentProvider: the HubIsland model
-- and the UI icons). Then it sets the LocalPlayer attribute LoadingReady (FlightClient asks for a new player's intro
-- flight on it), holds until that flight is in the air (IntroPending / ActiveState) and leaves. Never blocks: SKIP
-- shows after SKIP_AFTER seconds and every wait gives up at HARD_TIMEOUT.
-- The look is frames, gradients, outlines and text only (no image, so nothing pops in late): a dawn sky with
-- twinkling pixel stars and three layers of drifting blocky clouds; the title drops in letter by letter and a shine
-- runs over it now and then. Day 20 (owner: "I just want a simple 2d voxel or pixel animation where its a person
-- flying and it represents the loading but its diagonal, similar to our game"): the progress is a pixel kid with
-- flapping wings flying up a dotted diagonal, the way a run climbs the sky; where it is on the line is the load, the
-- dots it passes turn gold, a stage marker pops at each of the five loading stages, a pixel trail streams behind it,
-- and the stage and percent sit under it; the tips cross-fade. The way out is a cloud:
-- the screen whites out (COVER_IN, during the intro hold), then the white thins out over the game (FADE), so a new
-- player comes out of the cloud already flying.
-- Every decoration is built and moved inside a pcall: a fault there loses that one piece with a warning, never the
-- screen's waits, LoadingReady or its way out. Scale-only layout (sizes are recomputed as scale on every resize),
-- phone and PC. Reduced Motion is not loaded yet, so every motion here is slow and small.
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
local COVER_IN = 0.45 -- s the cloud takes to white the screen out (0.2 after SKIP); it runs during the intro hold
local FADE = 0.6 -- s the white then takes to thin out over the game
local TIP_SECONDS = 3.5
local FONT = Enum.Font.FredokaOne
local WHITE = Color3.new(1, 1, 1)
local INK = Color3.new(0, 0, 0)
local GOLD = Color3.fromRGB(255, 224, 51) -- UITheme.Colors.Gold
local TIPS = {
	"Land to find trapped pets, then save them!",
	"Fly through Star Rings to fly further!",
	"Pets in your pen earn money for you.",
	"Stop the timing bar in the green for a Perfect launch!",
	"New wings take you to new parts of the sky.",
	"Storm clouds drain your flight. Fly around them!",
	"Every part of the sky has its own pets to find.",
}
-- Day 20: the game's name, "FLY & SAVE PETS!", one label a letter so each drops in by itself: the letter and its
-- advance in FredokaOne, in line heights (measured from the font file; no kerning pairs here). A space is advance only.
local TITLE: { { any } } = {
	{ "F", 0.526 }, { "L", 0.485 }, { "Y", 0.567 }, { " ", 0.209 }, { "&", 0.618 }, { " ", 0.209 }, { "S", 0.482 },
	{ "A", 0.632 }, { "V", 0.647 }, { "E", 0.527 }, { " ", 0.209 }, { "P", 0.522 }, { "E", 0.527 }, { "T", 0.604 },
	{ "S", 0.482 }, { "!", 0.221 },
}
local TITLE_H = 0.17 -- the title's line height, share of the screen height (its capitals are 0.62 of that) ...
local TITLE_PX = 100 -- ... and never more pixels than this: the engine draws no text taller (TextSize stops at 100)
local TITLE_TRACK = 0.07 -- extra space between two letters, in line heights
local TITLE_FIT = 0.86 -- the widest the title may be, share of the screen width
-- the flight: a box BOX_ASPECT wide per unit of height; the dotted line runs from its bottom left (P0) to its top
-- right (P1), equal shares of the box both ways, so on screen it climbs 1 up for 2 across like the pixel sprite.
-- STAGES = the progress where each loading stage ends: place loaded, character, save, controllers, assets
local BOX_ASPECT = 2 -- (the old straight line's box; kept for the sprite's width below)
-- Day 20 canvas (owner: "Make the animation wider / take the whole page, use the users character, and make it less
-- linear"): the flight box is the whole screen and the line is a swoop, not a straight climb: a cubic curve that dips
-- from the bottom left, rises steeply through the middle, between the title and the tips, and levels out at the top
-- right. The flier moves at an even speed along it (arc length) and banks with the curve.
local CURVE = { Vector2.new(0.05, 0.66), Vector2.new(0.32, 0.9), Vector2.new(0.55, 0.22), Vector2.new(0.95, 0.38) }
local SCREEN_ASPECT = 16 / 9 -- for even spacing along the curve; the real screen only stretches it a little
local function bezier(t: number): Vector2
	local u = 1 - t
	return CURVE[1] * (u * u * u) + CURVE[2] * (3 * u * u * t) + CURVE[3] * (3 * u * t * t) + CURVE[4] * (t * t * t)
end
local LUT: { number } = { 0 } -- arc length at t = (i - 1) / 120
do
	local prev = bezier(0)
	for i = 1, 120 do
		local q = bezier(i / 120)
		local dlt = q - prev
		LUT[i + 1] = LUT[i] + Vector2.new(dlt.X * SCREEN_ASPECT, dlt.Y).Magnitude
		prev = q
	end
end
-- the point at share p of the curve's length, and the curve's heading there in degrees (screen space, y down)
local function pathAt(p: number): (Vector2, number)
	local want = math.clamp(p, 0, 1) * LUT[#LUT]
	local i = 1
	while i < #LUT - 1 and LUT[i + 1] < want do
		i += 1
	end
	local seg = LUT[i + 1] - LUT[i]
	local t = (i - 1 + (if seg > 0 then (want - LUT[i]) / seg else 0)) / 120
	local a, b = bezier(math.max(0, t - 0.01)), bezier(math.min(1, t + 0.01))
	return bezier(t), math.deg(math.atan2(b.Y - a.Y, (b.X - a.X) * SCREEN_ASPECT))
end
local STAGES = { 0.3, 0.45, 0.6, 0.7, 1 }
local DOTS = 26 -- dots along the line
local FLIER_SHARE = 0.2 -- the sprite's height, share of the screen height (the box is the whole screen)
local DOT_K = 0.42 -- dot and spark sizes were shares of a box 0.38 of the screen tall
local FLIER_W, FLIER_H = 29, 27 -- pixels
local FLIER_HIP = { 0.3966, 0.6852 } -- the hip, share of the sprite (its anchor on the line)
local FLIER = { -- frame -> runs of one colour { x, y, length, colour letter } (tools/art/pixel_flier.py)
	{ {15,0,3,"K"}, {13,1,2,"K"}, {15,1,3,"W"}, {18,1,1,"K"}, {11,2,2,"K"}, {13,2,1,"W"}, {14,2,1,"K"}, {15,2,3,"W"}, {18,2,1,"K"}, {10,3,1,"K"}, {11,3,1,"w"}, {12,3,6,"W"}, {18,3,1,"K"}, {9,4,2,"K"}, {11,4,1,"w"}, {12,4,6,"W"}, {18,4,1,"K"}, {8,5,1,"K"}, {9,5,3,"w"}, {12,5,6,"W"}, {18,5,1,"K"}, {8,6,1,"K"}, {9,6,4,"w"}, {13,6,4,"W"}, {17,6,6,"K"}, {8,7,1,"K"}, {9,7,4,"w"}, {13,7,4,"W"}, {17,7,6,"H"}, {23,7,1,"K"}, {7,8,1,"K"}, {8,8,6,"w"}, {14,8,3,"W"}, {17,8,6,"H"}, {23,8,1,"K"}, {7,9,1,"K"}, {8,9,6,"w"}, {14,9,3,"W"}, {17,9,6,"H"}, {23,9,1,"K"}, {8,10,1,"K"}, {9,10,5,"w"}, {14,10,3,"W"}, {17,10,1,"H"}, {18,10,2,"S"}, {20,10,1,"E"}, {21,10,2,"S"}, {23,10,1,"K"}, {8,11,1,"K"}, {9,11,6,"w"}, {15,11,2,"W"}, {17,11,1,"H"}, {18,11,2,"S"}, {20,11,1,"E"}, {21,11,2,"S"}, {23,11,1,"K"}, {9,12,1,"K"}, {10,12,2,"w"}, {12,12,3,"G"}, {15,12,2,"W"}, {17,12,1,"H"}, {18,12,3,"S"}, {21,12,1,"R"}, {22,12,1,"S"}, {23,12,1,"K"}, {25,12,3,"K"}, {10,13,1,"K"}, {11,13,5,"G"}, {16,13,1,"W"}, {17,13,1,"H"}, {18,13,5,"S"}, {23,13,2,"K"}, {25,13,3,"S"}, {28,13,1,"K"}, {10,14,1,"K"}, {11,14,5,"G"}, {16,14,2,"H"}, {18,14,5,"S"}, {23,14,1,"B"}, {24,14,4,"S"}, {28,14,1,"K"}, {9,15,2,"K"}, {11,15,3,"B"}, {14,15,2,"G"}, {16,15,1,"B"}, {17,15,1,"b"}, {18,15,7,"B"}, {25,15,1,"S"}, {26,15,2,"K"}, {6,16,3,"K"}, {9,16,1,"P"}, {10,16,5,"B"}, {15,16,1,"b"}, {16,16,7,"B"}, {23,16,3,"K"}, {4,17,2,"K"}, {6,17,3,"P"}, {9,17,4,"B"}, {13,17,3,"b"}, {16,17,4,"B"}, {20,17,3,"K"}, {1,18,3,"K"}, {4,18,5,"P"}, {9,18,2,"B"}, {11,18,4,"b"}, {15,18,5,"K"}, {0,19,1,"K"}, {1,19,4,"D"}, {5,19,3,"P"}, {8,19,1,"K"}, {9,19,1,"P"}, {10,19,1,"B"}, {11,19,2,"b"}, {13,19,2,"K"}, {0,20,1,"K"}, {1,20,4,"D"}, {5,20,3,"K"}, {8,20,4,"P"}, {12,20,1,"K"}, {0,21,1,"K"}, {1,21,2,"D"}, {3,21,2,"K"}, {6,21,1,"K"}, {7,21,4,"P"}, {11,21,1,"K"}, {1,22,2,"K"}, {5,22,1,"K"}, {6,22,2,"D"}, {8,22,1,"P"}, {9,22,2,"K"}, {4,23,1,"K"}, {5,23,3,"D"}, {8,23,1,"K"}, {3,24,1,"K"}, {4,24,3,"D"}, {7,24,1,"K"}, {4,25,1,"K"}, {5,25,1,"D"}, {6,25,1,"K"}, {5,26,1,"K"} },
	{ {6,2,3,"K"}, {5,3,1,"K"}, {6,3,3,"W"}, {9,3,1,"K"}, {5,4,1,"K"}, {6,4,3,"W"}, {9,4,1,"K"}, {5,5,1,"K"}, {6,5,4,"W"}, {10,5,1,"K"}, {4,6,2,"K"}, {6,6,5,"W"}, {11,6,1,"K"}, {15,6,8,"K"}, {3,7,1,"K"}, {4,7,1,"w"}, {5,7,7,"W"}, {12,7,1,"K"}, {14,7,1,"K"}, {15,7,8,"H"}, {23,7,1,"K"}, {2,8,1,"K"}, {3,8,2,"w"}, {5,8,7,"W"}, {12,8,1,"K"}, {14,8,1,"K"}, {15,8,8,"H"}, {23,8,1,"K"}, {3,9,1,"K"}, {4,9,2,"w"}, {6,9,7,"W"}, {13,9,2,"K"}, {15,9,8,"H"}, {23,9,1,"K"}, {3,10,1,"K"}, {4,10,5,"w"}, {9,10,5,"W"}, {14,10,1,"K"}, {15,10,3,"H"}, {18,10,2,"S"}, {20,10,1,"E"}, {21,10,2,"S"}, {23,10,1,"K"}, {3,11,1,"K"}, {4,11,7,"w"}, {11,11,4,"W"}, {15,11,3,"H"}, {18,11,2,"S"}, {20,11,1,"E"}, {21,11,2,"S"}, {23,11,1,"K"}, {3,12,1,"K"}, {4,12,8,"w"}, {12,12,3,"G"}, {15,12,3,"H"}, {18,12,3,"S"}, {21,12,1,"R"}, {22,12,1,"S"}, {23,12,1,"K"}, {25,12,3,"K"}, {4,13,1,"K"}, {5,13,7,"w"}, {12,13,4,"G"}, {16,13,2,"H"}, {18,13,5,"S"}, {23,13,2,"K"}, {25,13,3,"S"}, {28,13,1,"K"}, {4,14,1,"K"}, {5,14,6,"w"}, {11,14,1,"G"}, {12,14,1,"w"}, {13,14,3,"G"}, {16,14,2,"H"}, {18,14,5,"S"}, {23,14,1,"B"}, {24,14,4,"S"}, {28,14,1,"K"}, {5,15,4,"K"}, {9,15,2,"w"}, {11,15,3,"B"}, {14,15,2,"G"}, {16,15,1,"B"}, {17,15,1,"b"}, {18,15,7,"B"}, {25,15,1,"S"}, {26,15,2,"K"}, {6,16,3,"K"}, {9,16,1,"P"}, {10,16,5,"B"}, {15,16,1,"b"}, {16,16,7,"B"}, {23,16,3,"K"}, {4,17,2,"K"}, {6,17,3,"P"}, {9,17,4,"B"}, {13,17,3,"b"}, {16,17,4,"B"}, {20,17,3,"K"}, {1,18,3,"K"}, {4,18,5,"P"}, {9,18,2,"B"}, {11,18,4,"b"}, {15,18,5,"K"}, {0,19,1,"K"}, {1,19,4,"D"}, {5,19,3,"P"}, {8,19,1,"K"}, {9,19,1,"P"}, {10,19,1,"B"}, {11,19,2,"b"}, {13,19,2,"K"}, {0,20,1,"K"}, {1,20,4,"D"}, {5,20,3,"K"}, {8,20,4,"P"}, {12,20,1,"K"}, {0,21,1,"K"}, {1,21,2,"D"}, {3,21,2,"K"}, {6,21,1,"K"}, {7,21,4,"P"}, {11,21,1,"K"}, {1,22,2,"K"}, {5,22,1,"K"}, {6,22,2,"D"}, {8,22,1,"P"}, {9,22,2,"K"}, {4,23,1,"K"}, {5,23,3,"D"}, {8,23,1,"K"}, {3,24,1,"K"}, {4,24,3,"D"}, {7,24,1,"K"}, {4,25,1,"K"}, {5,25,1,"D"}, {6,25,1,"K"}, {5,26,1,"K"} },
	{ {15,6,8,"K"}, {14,7,1,"K"}, {15,7,8,"H"}, {23,7,1,"K"}, {14,8,1,"K"}, {15,8,8,"H"}, {23,8,1,"K"}, {14,9,1,"K"}, {15,9,8,"H"}, {23,9,1,"K"}, {2,10,4,"K"}, {14,10,1,"K"}, {15,10,3,"H"}, {18,10,2,"S"}, {20,10,1,"E"}, {21,10,2,"S"}, {23,10,1,"K"}, {1,11,1,"K"}, {2,11,4,"W"}, {6,11,9,"K"}, {15,11,3,"H"}, {18,11,2,"S"}, {20,11,1,"E"}, {21,11,2,"S"}, {23,11,1,"K"}, {0,12,1,"K"}, {1,12,11,"W"}, {12,12,3,"G"}, {15,12,3,"H"}, {18,12,3,"S"}, {21,12,1,"R"}, {22,12,1,"S"}, {23,12,1,"K"}, {25,12,3,"K"}, {0,13,1,"K"}, {1,13,11,"W"}, {12,13,4,"G"}, {16,13,2,"H"}, {18,13,5,"S"}, {23,13,2,"K"}, {25,13,3,"S"}, {28,13,1,"K"}, {1,14,2,"K"}, {3,14,8,"W"}, {11,14,2,"w"}, {13,14,3,"G"}, {16,14,2,"H"}, {18,14,5,"S"}, {23,14,1,"B"}, {24,14,4,"S"}, {28,14,1,"K"}, {0,15,1,"K"}, {1,15,2,"w"}, {3,15,6,"W"}, {9,15,5,"w"}, {14,15,2,"G"}, {16,15,1,"B"}, {17,15,1,"b"}, {18,15,7,"B"}, {25,15,1,"S"}, {26,15,2,"K"}, {0,16,1,"K"}, {1,16,2,"w"}, {3,16,3,"W"}, {6,16,7,"w"}, {13,16,2,"B"}, {15,16,1,"b"}, {16,16,7,"B"}, {23,16,3,"K"}, {1,17,1,"K"}, {2,17,8,"w"}, {10,17,3,"B"}, {13,17,3,"b"}, {16,17,4,"B"}, {20,17,3,"K"}, {1,18,3,"K"}, {4,18,2,"P"}, {6,18,2,"w"}, {8,18,1,"P"}, {9,18,2,"B"}, {11,18,4,"b"}, {15,18,5,"K"}, {0,19,1,"K"}, {1,19,4,"D"}, {5,19,3,"P"}, {8,19,1,"w"}, {9,19,1,"P"}, {10,19,1,"B"}, {11,19,2,"b"}, {13,19,2,"K"}, {0,20,1,"K"}, {1,20,4,"D"}, {5,20,3,"K"}, {8,20,4,"P"}, {12,20,1,"K"}, {0,21,1,"K"}, {1,21,2,"D"}, {3,21,2,"K"}, {6,21,1,"K"}, {7,21,4,"P"}, {11,21,1,"K"}, {1,22,2,"K"}, {5,22,1,"K"}, {6,22,2,"D"}, {8,22,1,"P"}, {9,22,2,"K"}, {4,23,1,"K"}, {5,23,3,"D"}, {8,23,1,"K"}, {3,24,1,"K"}, {4,24,3,"D"}, {7,24,1,"K"}, {4,25,1,"K"}, {5,25,1,"D"}, {6,25,1,"K"}, {5,26,1,"K"} },
}
local FLIER_PAL = { K = Color3.fromRGB(24, 26, 44), S = Color3.fromRGB(255, 206, 156), H = Color3.fromRGB(120, 72, 40), B = Color3.fromRGB(64, 156, 255), b = Color3.fromRGB(40, 110, 210), P = Color3.fromRGB(92, 104, 178), D = Color3.fromRGB(226, 72, 72), R = Color3.fromRGB(255, 150, 140), W = Color3.fromRGB(255, 255, 255), w = Color3.fromRGB(196, 224, 255), G = Color3.fromRGB(255, 214, 64), E = Color3.fromRGB(24, 26, 44) }

type Twinkle = { Frame: any, Base: number, Amp: number, Speed: number, Phase: number }
type Cloud = { Frame: any, X: number, Y: number, W: number, Speed: number, Half: number, Phase: number }
type Letter = { Label: any, Stroke: any, Gradient: any }
type Dot = { Frame: any, At: number, Lit: boolean, Big: boolean }
type Spark = { Frame: any, Born: number, X: number, Y: number }
type Tip = { Label: any, Stroke: any }

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local t0 = os.clock()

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

local function round(f: Instance, scale: number)
	make("UICorner", { CornerRadius = UDim.new(scale, 0) }, f)
end

local function tween(o: Instance, seconds: number, props: { [string]: any }, style: Enum.EasingStyle?, dir: Enum.EasingDirection?, delay: number?, reverses: boolean?)
	TweenService:Create(o, TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out, 0, reverses == true, delay or 0), props):Play()
end

-- a decoration may fail, the screen may not: the fault is logged and the script goes on
local function safely(what: string, fn: () -> ())
	local ok, err = pcall(fn)
	if not ok then
		warn("[LoadingScreen] " .. what .. " failed: " .. tostring(err))
	end
end

---------------------------------------------------------------------------------------------------------- build: the core
local gui = make("ScreenGui", {
	Name = "LoadingScreen", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = 1000,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, nil)
local root = make("Frame", { Name = "Root", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, Active = true }, gui)
local sky = make("Frame", { Name = "Sky", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0 }, root)
-- dawn: night blue at the top, where the stars are, down to a warm horizon
make("UIGradient", {
	Rotation = 90,
	Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(18, 24, 92)),
		ColorSequenceKeypoint.new(0.34, Color3.fromRGB(38, 70, 180)),
		ColorSequenceKeypoint.new(0.6, Color3.fromRGB(84, 138, 238)),
		ColorSequenceKeypoint.new(0.8, Color3.fromRGB(186, 164, 236)),
		ColorSequenceKeypoint.new(0.92, Color3.fromRGB(255, 184, 172)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 226, 164)),
	}),
}, sky)

local strokes: { any } = {} -- outlines that follow the screen size (layout)
local status, statusStroke = text("Status", root, UDim2.fromScale(0.5, 0.725), UDim2.fromScale(0.86, 0.05), 44)
status.RichText = true
status.Visible = false -- Day 21 (owner: "Remove the subtext ... Just Fly and Save Pets!"): the title and the flier only
table.insert(strokes, statusStroke)
local skip = make("TextButton", centred({
	Name = "Skip", Position = UDim2.fromScale(0.5, 0.9), Size = UDim2.fromScale(0.2, 0.07), Font = FONT, Text = "SKIP",
	TextColor3 = WHITE, TextScaled = true, BackgroundColor3 = Color3.fromRGB(70, 68, 79), BackgroundTransparency = 0,
	AutoButtonColor = true, Visible = false, ZIndex = 8,
}), root)
make("UICorner", { CornerRadius = UDim.new(0.3, 0) }, skip)
table.insert(strokes, make("UIStroke", { Color = INK, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, skip))
make("UIPadding", { PaddingTop = UDim.new(0.18, 0), PaddingBottom = UDim.new(0.18, 0) }, skip)
-- the way out: a white sheet over everything (see-through until the end)
local cover = make("Frame", { Name = "Cover", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 50 }, gui)

---------------------------------------------------------------------------------------------------------- build: the sky
local twinkles: { Twinkle } = {}
local clouds: { Cloud } = {}
safely("sky", function()
	local rng = Random.new()
	-- the glow of the coming sun along the horizon: two soft bands, clear at their top edge
	for i, g in { { 1.7, 0.95, 0.72 }, { 1, 0.6, 0.55 } } do
		local band = make("Frame", centred({ Name = "Dawn" .. i, Position = UDim2.fromScale(0.5, 1.02), Size = UDim2.fromScale(g[1], g[2]), BackgroundColor3 = Color3.fromRGB(255, 240, 200), BackgroundTransparency = 0, ZIndex = 1 }), sky)
		round(band, 0.5)
		make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, g[3]), NumberSequenceKeypoint.new(1, g[3]) }) }, band)
	end
	-- stars in the dark half: small diamonds that twinkle slowly, each at its own pace
	for i, p in {
		{ 0.06, 0.09 }, { 0.14, 0.3 }, { 0.2, 0.17 }, { 0.29, 0.06 }, { 0.36, 0.33 }, { 0.44, 0.12 }, { 0.55, 0.05 }, { 0.63, 0.31 },
		{ 0.7, 0.14 }, { 0.78, 0.07 }, { 0.84, 0.27 }, { 0.91, 0.13 }, { 0.96, 0.36 }, { 0.09, 0.44 }, { 0.5, 0.41 }, { 0.74, 0.43 },
	} do
		local d = 0.008 + 0.004 * (i % 3)
		local star = make("Frame", centred({
			Name = "Star" .. i, Position = UDim2.fromScale(p[1], p[2]), Size = UDim2.fromScale(d, d), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			BackgroundColor3 = WHITE, BackgroundTransparency = 0.4, ZIndex = 2, -- square: a pixel star
		}), sky)
		table.insert(twinkles, { Frame = star, Base = 0.38 + 0.12 * (i % 3), Amp = 0.3, Speed = 0.9 + 0.37 * (i % 5), Phase = i * 1.7 })
	end
	-- a cloud: a flat block with three square blocks on it (Day 20: pixel clouds); w and its height (0.4 w) are shares of the screen height, so it
	-- keeps its shape on every screen. Far clouds are small, slow and tinted like the sky behind them.
	local function cloud(x: number, y: number, w: number, speed: number, color: Color3, z: number)
		local f = make("Frame", centred({ Name = "Cloud", Position = UDim2.fromScale(x, y), Size = UDim2.fromScale(w, w * 0.4), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = z }), sky)
		local function puff(px: number, py: number, sx: number, sy: number, circle: boolean)
			local p = make("Frame", centred({ Name = "Puff", Position = UDim2.fromScale(px, py), Size = UDim2.fromScale(sx, sy), BackgroundColor3 = color, BackgroundTransparency = 0, ZIndex = z }), f)
			if circle then
				p.SizeConstraint = Enum.SizeConstraint.RelativeYY
			end
		end
		puff(0.5, 0.74, 1, 0.52, false)
		puff(0.27, 0.6, 0.62, 0.62, true)
		puff(0.5, 0.44, 0.88, 0.88, true)
		puff(0.74, 0.62, 0.56, 0.56, true)
		table.insert(clouds, { Frame = f, X = x, Y = y, W = w, Speed = speed, Half = 0.3, Phase = rng:NextNumber(0, 6) })
	end
	for _, c in { { 0.08, 0.63, 0.34 }, { 0.38, 0.69, 0.28 }, { 0.66, 0.62, 0.38 }, { 0.93, 0.68, 0.3 } } do
		cloud(c[1], c[2], c[3], 0.006, Color3.fromRGB(170, 182, 246), 2)
	end
	for _, c in { { 0.2, 0.86, 0.62 }, { 0.58, 0.83, 0.5 }, { 0.92, 0.87, 0.66 } } do
		cloud(c[1], c[2], c[3], 0.011, Color3.fromRGB(255, 214, 220), 3)
	end
	for _, c in { { 0.02, 1.06, 1.1 }, { 0.36, 1.09, 0.95 }, { 0.68, 1.05, 1.2 }, { 1, 1.1, 1 } } do -- the cloud sea along the bottom
		cloud(c[1], c[2], c[3], 0.018, Color3.fromRGB(255, 250, 244), 4)
	end
end)

---------------------------------------------------------------------------------------------------------- build: the title
local titleBox: any = nil
local titleWidth = 0 -- line heights
local titleStrokes: { any } = {}
local letters: { Letter } = {}
safely("title", function()
	local width = TITLE_TRACK * (#TITLE - 1)
	for _, l in TITLE do
		width += l[2]
	end
	-- the box is exactly one line high and the word wide (layout sizes it), so every letter label, as tall as the box,
	-- scales its letter to the same size and the advances above place them like one word
	local box = make("Frame", centred({ Name = "Title", Position = UDim2.fromScale(0.5, 0.205), Size = UDim2.fromScale(0.5, TITLE_H), ZIndex = 5 }), root)
	local x = 0
	for i, l in TITLE do
		-- the label is wider than its letter, so the height alone sets the letter's size (labels may overlap)
		local at = (x + l[2] / 2) / width
		local label, stroke = text("Letter" .. i, box, UDim2.fromScale(at, -0.05), UDim2.fromScale(l[2] / width * 1.6, 1), TITLE_PX)
		label.Text = l[1]
		label.TextTransparency = 1
		label.ZIndex = 5
		stroke.Transparency = 1
		local grad = make("UIGradient", { Rotation = 90, Color = ColorSequence.new(WHITE, GOLD) }, label)
		table.insert(titleStrokes, stroke)
		table.insert(letters, { Label = label, Stroke = stroke, Gradient = grad })
		-- the drop: half a line down into place, one letter after the other
		local after = 0.25 + 0.06 * i
		tween(label, 0.5, { Position = UDim2.fromScale(at, 0.5) }, Enum.EasingStyle.Back, Enum.EasingDirection.Out, after)
		tween(label, 0.25, { TextTransparency = 0 }, nil, nil, after)
		tween(stroke, 0.25, { Transparency = 0 }, nil, nil, after)
		x += l[2] + TITLE_TRACK
	end
	-- a gold gem at each end of the word, in after the last letter
	for _, gx in { -0.045, 1.045 } do
		local gem = make("Frame", centred({
			Name = "Gem", Position = UDim2.fromScale(gx, 0.5), Size = UDim2.fromScale(0.26, 0.26), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			Rotation = 45, BackgroundColor3 = GOLD, BackgroundTransparency = 1, ZIndex = 5,
		}), box)
		round(gem, 0.2)
		local stroke = make("UIStroke", { Color = INK, Thickness = 2, Transparency = 1, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, gem)
		table.insert(strokes, stroke)
		tween(gem, 0.4, { BackgroundTransparency = 0 }, nil, nil, 1.5)
		tween(stroke, 0.4, { Transparency = 0 }, nil, nil, 1.5)
	end
	titleBox, titleWidth = box, width
end)

---------------------------------------------------------------------------------------------------------- build: the progress
local dots: { Dot } = {}
local sparks: { Spark } = {}
local flier: any = nil
local flierFrames: { any } = {}
local flightBox: any = nil
safely("flight", function()
	local box = make("Frame", centred({ Name = "Flight", Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = 3 }), root)
	flightBox = box
	-- the dotted line, a bigger square marker at each stage's end, a pixel star at the top
	local marks: { [number]: boolean } = {}
	for _, at in STAGES do
		marks[math.floor(at * DOTS + 0.5)] = true
	end
	for i = 0, DOTS do
		local at = i / DOTS
		local big = marks[i] == true
		local p = pathAt(at)
		local d = DOT_K * (if i == DOTS then 0.09 elseif big then 0.05 else 0.022)
		local f = make("Frame", centred({
			Name = "Dot" .. i, Position = UDim2.fromScale(p.X, p.Y), Size = UDim2.fromScale(d, d), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			BackgroundColor3 = WHITE, BackgroundTransparency = if big then 0.35 else 0.55, ZIndex = 4,
		}), box)
		if big or i == DOTS then
			table.insert(strokes, make("UIStroke", { Color = INK, Thickness = 2, Transparency = 0.3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f))
		end
		table.insert(dots, { Frame = f, At = at, Lit = false, Big = big or i == DOTS })
	end
	-- the trail: a small pool of square sparks, reused
	for i = 1, 18 do
		local f = make("Frame", centred({ Name = "Spark" .. i, Size = UDim2.fromScale(0.02 * DOT_K, 0.02 * DOT_K), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = GOLD, BackgroundTransparency = 1, ZIndex = 5 }), box)
		table.insert(sparks, { Frame = f, Born = -1, X = 0, Y = 0 })
	end
	-- the flier: one frame per wing pose, each a stack of one-colour runs (pixel units of the sprite's own grid)
	local holder = make("Frame", { Name = "Flier", AnchorPoint = Vector2.new(FLIER_HIP[1], FLIER_HIP[2]), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 6 }, box)
	holder.Size = UDim2.fromScale(FLIER_SHARE * FLIER_W / FLIER_H, FLIER_SHARE)
	holder.SizeConstraint = Enum.SizeConstraint.RelativeYY
	for fi, runs in FLIER do
		local fr = make("Frame", { Name = "Pose" .. fi, Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, Visible = fi == 1, ZIndex = 6 }, holder)
		for _, r in runs do
			make("Frame", {
				Name = r[4], -- the colour letter: W / w / G are the wings, kept when the player's avatar replaces the kid
				Position = UDim2.fromScale(r[1] / FLIER_W, r[2] / FLIER_H), Size = UDim2.fromScale(r[3] / FLIER_W, 1 / FLIER_H),
				BackgroundColor3 = FLIER_PAL[r[4]], BorderSizePixel = 0, ZIndex = 6,
			}, fr)
		end
		table.insert(flierFrames, fr)
	end
	flier = holder
	-- the player's own avatar flies (owner: "use the users character"): its picture replaces the pixel kid's body and
	-- the pixel wings flap behind it. No picture (offline, a test user) keeps the kid.
	task.spawn(function()
		local ok, url = pcall(function()
			return Players:GetUserThumbnailAsync(math.max(player.UserId, 1), Enum.ThumbnailType.AvatarThumbnail, Enum.ThumbnailSize.Size420x420)
		end)
		if not ok or type(url) ~= "string" or url == "" or player.UserId <= 0 then
			return
		end
		safely("avatar", function()
			make("ImageLabel", centred({ Name = "Avatar", Image = url, BackgroundTransparency = 1, Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(1.25, 1.25), Rotation = 18, ZIndex = 7 }), holder)
			for _, fr in flierFrames do
				for _, run in fr:GetChildren() do
					if run.Name ~= "W" and run.Name ~= "w" and run.Name ~= "G" then
						run.Visible = false
					end
				end
			end
		end)
	end)
end)

---------------------------------------------------------------------------------------------------------- build: the tips
local tips: { Tip } = {}
safely("tips", function()
	for i = 1, 0 do -- Day 21: no tips under the title (owner); was 1, 2: two labels, so one tip fades out as the next fades in
		local l, s = text("Tip" .. i, root, UDim2.fromScale(0.5, 0.805), UDim2.fromScale(0.84, 0.055), 38)
		l.TextTransparency = 1
		s.Transparency = 1
		l.ZIndex = 6
		table.insert(strokes, s)
		table.insert(tips, { Label = l, Stroke = s })
	end
end)

-- sizes as scale from the screen's pixels: the title's line (TITLE_H of the height, at most TITLE_PX pixels and
-- TITLE_FIT of the width), SKIP at least 46 px tall (touch), outlines thicker on big screens, each cloud's half width
-- for its wrap round the screen
local function layout()
	local a = gui.AbsoluteSize
	local w, h = math.max(a.X, 1), math.max(a.Y, 1)
	local skipH = math.max(0.07, 46 / h)
	skip.Size = UDim2.fromScale(math.min(skipH * 3.2 * h / w, 0.5), skipH)
	local px = math.clamp(h / 300, 1.5, 4)
	for _, s in strokes do
		s.Thickness = px
	end
	if titleBox and titleWidth > 0 then
		local line = math.min(TITLE_H * h, TITLE_PX, TITLE_FIT * w / titleWidth) -- the title's line height in pixels
		titleBox.Size = UDim2.fromScale(line * titleWidth / w, line / h)
		for _, s in titleStrokes do
			s.Thickness = math.clamp(line * 0.055, 2, 6)
		end
	end
	for _, c in clouds do
		c.Half = c.W * h / w / 2
	end
end

gui.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	safely("layout", layout)
end)
safely("layout", layout)

---------------------------------------------------------------------------------------------------------- progress
local skipped = false
local target, shown = 0.05, 0
local stage = "Loading the sky"
local tipIndex, tipAt, tipSlot = math.random(1, #TIPS), os.clock(), 1
local nextShine = t0 + 2.4 -- the first shine: after the last letter has landed
local broken: { [string]: boolean } = {} -- a moving piece that failed once stands still from then on
skip.Activated:Connect(function()
	skipped = true
end)
safely("tips", function()
	if not tips[1] then
		return
	end
	tips[1].Label.Text = TIPS[tipIndex]
	tween(tips[1].Label, 0.5, { TextTransparency = 0 }, nil, nil, 0.4)
	tween(tips[1].Stroke, 0.5, { Transparency = 0 }, nil, nil, 0.4)
end)

local function pop(f: any, d: number)
	f.Size = UDim2.fromScale(d * 1.9, d * 1.9)
	tween(f, 0.35, { Size = UDim2.fromScale(d, d) }, Enum.EasingStyle.Back)
end

-- the flight at progress p (0..1): the flier rides the line with a small bob, flaps (up, mid, down, mid at about
-- 9 frames a second), drops a spark behind it now and then, and every dot it passes turns gold
local POSES = { 1, 2, 3, 2 }
local lastSpark = 0
local function drawFlight(p: number, dt: number, now: number)
	local at, heading = pathAt(p)
	if flier then
		local bob = 0.008 * math.sin(now * 3.2)
		flier.Position = UDim2.fromScale(at.X, at.Y + bob)
		-- bank with the curve: the sprite is drawn climbing about 27 degrees, so it turns by the difference, softened
		flier.Rotation = (heading + 27) * 0.6 + 3 * math.sin(now * 1.7)
		local pose = POSES[math.floor(now * 9) % #POSES + 1]
		for i, fr in flierFrames do
			fr.Visible = i == pose
		end
	end
	if now - lastSpark > 0.07 and #sparks > 0 then
		lastSpark = now
		local oldest = sparks[1]
		for _, s in sparks do
			if s.Born < oldest.Born then
				oldest = s
			end
		end
		local back = math.rad(heading)
		oldest.Born, oldest.X, oldest.Y = now, at.X - 0.03 * math.cos(back), at.Y - 0.03 * math.sin(back) * SCREEN_ASPECT + 0.012 * math.sin(now * 13)
		oldest.Frame.BackgroundColor3 = if math.floor(now * 14) % 2 == 0 then GOLD else WHITE
	end
	for _, s in sparks do
		local age = now - s.Born
		if s.Born >= 0 and age < 0.6 then
			local k = age / 0.6
			s.Frame.Position = UDim2.fromScale(s.X - 0.02 * k, s.Y + 0.02 * k)
			s.Frame.Size = UDim2.fromScale(0.026 * DOT_K * (1 - k * 0.7), 0.026 * DOT_K * (1 - k * 0.7))
			s.Frame.BackgroundTransparency = 0.1 + 0.9 * k
		elseif s.Frame.BackgroundTransparency < 1 then
			s.Frame.BackgroundTransparency = 1
		end
	end
	for _, d in dots do
		if not d.Lit and p >= d.At - 0.002 then
			d.Lit = true
			d.Frame.BackgroundColor3 = GOLD
			d.Frame.BackgroundTransparency = 0
			if d.Big then
				pop(d.Frame, d.Frame.Size.X.Scale)
			end
		end
	end
end

-- the sky's slow life: twinkles, drifting clouds and the title's shine
local function drift(dt: number, now: number)
	for _, s in twinkles do
		s.Frame.BackgroundTransparency = s.Base + s.Amp * math.sin(now * s.Speed + s.Phase)
	end
	for _, c in clouds do
		c.X += c.Speed * dt
		if c.X > 1 + c.Half then
			c.X = -c.Half
		end
		c.Frame.Position = UDim2.fromScale(c.X, c.Y + 0.004 * math.sin(now * 0.5 + c.Phase))
	end
	if now >= nextShine then
		nextShine = now + 4.5
		for i, l in letters do -- the gradient's white end slides down each letter and back, one letter after the other
			tween(l.Gradient, 0.22, { Offset = Vector2.new(0.75, 0.75) }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 0.045 * i, true)
		end
	end
end

local function turnTips(now: number)
	if #tips < 2 or now - tipAt <= TIP_SECONDS then
		return
	end
	tipIndex, tipAt = tipIndex % #TIPS + 1, now
	local old, new = tips[tipSlot], tips[3 - tipSlot]
	tipSlot = 3 - tipSlot
	new.Label.Text = TIPS[tipIndex]
	tween(old.Label, 0.35, { TextTransparency = 1 })
	tween(old.Stroke, 0.35, { Transparency = 1 })
	tween(new.Label, 0.45, { TextTransparency = 0 }, nil, nil, 0.15)
	tween(new.Stroke, 0.45, { Transparency = 0 }, nil, nil, 0.15)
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

local render = RunService.RenderStepped:Connect(function(dt: number)
	shown += (target - shown) * math.min(1, dt * 5)
	local now = os.clock()
	local line = string.format('%s...  <font color="#FFE033">%d%%</font>', stage, math.floor(shown * 100 + 0.5))
	if status.Text ~= line then
		status.Text = line
	end
	moving("flight", drawFlight, shown, dt, now)
	moving("sky", drift, dt, now)
	moving("tips", turnTips, now)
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
if RunService:IsStudio() then -- Studio QA seam: the workspace attribute QALoadingHold keeps the screen up that many seconds (for captures)
	target = tonumber(workspace:GetAttribute("QALoadingAt")) or target -- ... at that progress, when QALoadingAt is set too
	task.wait(tonumber(workspace:GetAttribute("QALoadingHold")) or 0)
	target = 1
end
player:SetAttribute("LoadingReady", true)
-- the way out starts here: the cloud sea rises into a white sheet while a new player's intro flight is being asked for
local coverBy = os.clock()
safely("cover", function()
	local seconds = if skipped then 0.2 else COVER_IN
	coverBy = os.clock() + seconds
	tween(cover, seconds, { BackgroundTransparency = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	for i = 1, 6 do
		local d = 0.9 + 0.12 * (i % 3)
		local puff = make("Frame", centred({
			Name = "Puff", Position = UDim2.fromScale((i - 0.5) / 6, 1.7), Size = UDim2.fromScale(d, d), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			BackgroundColor3 = WHITE, BackgroundTransparency = 0, ZIndex = 51,
		}), cover)
		round(puff, 0.5)
		tween(puff, seconds, { Position = UDim2.fromScale((i - 0.5) / 6, 0.62 + 0.07 * (i % 2)) }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0.02 * i)
	end
end)
-- a new player's intro flight: hold until it is in the air (the server clears IntroPending as it starts it), so the
-- first thing they see is the sky, not the pad
local introStop = os.clock() + INTRO_HOLD
while player:GetAttribute("IntroPending") == true and player:GetAttribute("ActiveState") == "Hub" and not skipped and os.clock() < introStop do
	task.wait(0.1)
end
if player:GetAttribute("ActiveState") ~= "Hub" then
	task.wait(0.25) -- the first flight frames move the character and the camera into the sky under the cover
end
if os.clock() < coverBy then
	task.wait(coverBy - os.clock()) -- the sheet is white now (at most COVER_IN after LoadingReady)
end

-- everything under the sheet goes, then the white thins out over the game; clicks pass through it from here on
render:Disconnect()
safely("fade", function()
	root:Destroy()
	cover:ClearAllChildren()
	cover.BackgroundTransparency = 0
	tween(cover, FADE, { BackgroundTransparency = 1 })
end)
task.wait(FADE)
gui:Destroy()
