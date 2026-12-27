--!nocheck
-- PopWays (2026-12-24, the owner: "if there are alot of cutscenes, they are all unique, non repetitive so that its never
-- boring"): how the box of a small gift, a daily day or a chest comes in, opens and throws out what was in it. CineUI.Pop opens
-- the next one each time; in Studio the LocalPlayer's QAFilmWay (1 to 4) picks one.
-- The first way is the one of 2026-12-23. Its rows and its functions are TODAY in CineUI: every other way does like it whatever
-- it does not say itself, and it is what plays should this file be missing.
--   Off, Land, Ticks   the second the lid is off; it stands there (title, thud); its small knocks
--   Box(t, c)          its foot beside the middle and below the line it stands on (screen heights), how far it is stretched, how
--                      big it is, its turn
--   Lid(t, name, c)    a lid, a bow, the calendar's page, what looks out: how far it is up (screen heights), its own turn about the
--                      point x, y of the box, how far it is folded up: up, turn, fold, x, y
--   Pieces, Throw      what the box has besides (by its picture), and how each piece flies off: to the right, down, its fall, its spin
--   Out(i), Home(i, c), Card(q, i, c, to, lean)   a reward leaves, is home so long after, and where it is q seconds out: beside the
--                      middle (picture widths), below its place, its turn, its size, still under the lid
--   Rays(t)            the rays' size, how clear they are
--   Beats(say)         what else is heard and seen on the way: { second, what }
-- c: curve (CineUI's: a row of { second, value, speed }), half (half the picture's width in screen heights), icon, box, all (how
-- many rewards). One movement on one clock: neither place nor speed ever jumps, and at the end every row lies still.
local PopWays = {}

-- plain Lua 5.1 between the marks: it can be drawn without Studio
--[[ways]]
local sin, cos, rad, sqrt = math.sin, math.cos, math.rad, math.sqrt
local PAGE = { Name = "Page", Image = "icon_daily", Of = Vector2.new(256, 256), Rect = { 66, 102, 168, 136 } } -- the calendar's sheet: it folds up about its upper edge

------------------------------------------------------------------ 2: it walks in
-- three hops from the left as if it had legs, it brakes, looks left, looks right, holds its breath, swells, and off goes the lid
local WALK_X = { { 0, 1, -2.9 }, { 0.13, 0.65, -2.2 }, { 0.27, 0.32, -2.2 }, { 0.41, 0.02, -1.1 }, { 0.47, -0.014, 0 }, { 0.56, 0, 0 } } -- 1 = just outside the picture
local WALK_FOOT = { { 0, -0.02, -2.4 }, { 0.055, -0.08, 0 }, { 0.112, 0, 2.7 }, { 0.13, 0.014, 0 }, { 0.15, 0, -2.7 }, { 0.2, -0.075, 0 }, { 0.252, 0, 2.7 }, { 0.27, 0.014, 0 }, { 0.29, 0, -3 }, { 0.345, -0.092, 0 }, { 0.4, 0, 3.2 }, { 0.43, 0.022, 0 }, { 0.5, 0, 0 }, { 0.86, 0, 0 }, { 0.98, -0.055, 0 }, { 1.08, 0.004, 0 }, { 1.16, 0, 0 } }
local WALK_TALL = { { 0, 1.1, 0 }, { 0.06, 1.02, 0 }, { 0.1, 1.1, 0 }, { 0.133, 0.8, 0 }, { 0.17, 1.12, 0 }, { 0.2, 1.02, 0 }, { 0.24, 1.1, 0 }, { 0.273, 0.8, 0 }, { 0.31, 1.12, 0 }, { 0.345, 1.02, 0 }, { 0.39, 1.1, 0 }, { 0.435, 0.72, 0 }, { 0.52, 1.05, 0 }, { 0.6, 0.98, 0 }, { 0.66, 0.96, 0 }, { 0.755, 1.15, 0 }, { 0.81, 1.15, 0 }, { 0.885, 0.98, -2 }, { 0.93, 0.8, 0 }, { 1.03, 1.08, 0 }, { 1.13, 1, 0 } }
local WALK_BIG = { { 0.74, 1, 0 }, { 0.88, 1.2, 0 }, { 1, 0.97, 0 }, { 1.1, 1, 0 } }
local WALK_TURN = { { 0, 5, 0 }, { 0.06, 11, 0 }, { 0.2, -5, 0 }, { 0.34, 12, 0 }, { 0.445, -14, 0 }, { 0.52, -12, 0 }, { 0.6, 13, 0 }, { 0.65, 12, 0 }, { 0.735, 0, 0 }, { 0.79, 0, 0 }, { 0.815, 1.6, 0 }, { 0.84, -1.8, 0 }, { 0.865, 1.8, 0 }, { 0.895, 0, 0 } }
local WALK_NOD = { { 0.44, 0, 0 }, { 0.5, -7, 0 }, { 0.53, -7, 0 }, { 0.605, 7, 0 }, { 0.65, 7, 0 }, { 0.72, 0, 0 } } -- its lid looks further round than it does
local WALK_GAP = { { 0.74, 0, 0 }, { 0.86, 0.012, 0.2 }, { 0.9, 0.032, 0.9 }, { 1.02, 0, 0 } }
local WALK_FOLD = { { 0.77, 0, 0 }, { 0.83, 0.22, 4 }, { 0.92, 1, 0 } }
local WALK_BEAMS = { { 0.42, 0.3, 0 }, { 0.6, 0.4, 0 }, { 0.74, 0.44, 0 }, { 0.88, 0.72, 0 }, { 1.15, 0.85, 0 } }
local WALK_CLEAR = { { 0.42, 1, 0 }, { 0.6, 0.9, 0 }, { 0.74, 0.86, 0 }, { 0.88, 0.7, 0 }, { 1.15, 0.82, 0 } }
-- one after the other over the title in a high arc
local ARC_UP = { { 0, -0.1, -4.4 }, { 0.17, -0.47, 0 }, { 0.375, -0.004, 3.4 }, { 0.41, 0.026, 0 }, { 0.5, -0.007, 0 }, { 0.6, 0, 0 } }
local ARC_ASIDE = { { 0, 0, 2.4 }, { 0.375, 0.97, 1.4 }, { 0.43, 1.012, 0 }, { 0.56, 1, 0 } }
local ARC_SIZE = { { 0, 0.14, 4 }, { 0.17, 0.72, 2 }, { 0.36, 1.05, 0 }, { 0.41, 0.95, 0 }, { 0.5, 1.02, 0 }, { 0.6, 1, 0 } }
local ARC_TURN = { { 0, 1, 0 }, { 0.375, 0, -1 }, { 0.44, -0.04, 0 }, { 0.56, 0, 0 } }

local Walk = { Off = 0.9, Land = 0.425, Ticks = { 0.49, 0.6 }, Pieces = { icon_daily = { PAGE } }, Throw = {
	icon_gift = { Lid = { 1.05, -1.5, 4.4, 380 }, Bow = { -0.85, -1.2, 3.6, -260 } },
	icon_chest = { Lid = { -0.75, -1.35, 4.4, -200 } },
} }
function Walk.Box(t, c)
	local f = c.curve
	return -(c.half + 0.16) * f(WALK_X, t), f(WALK_FOOT, t), f(WALK_TALL, t), f(WALK_BIG, t), f(WALK_TURN, t)
end
function Walk.Lid(t, name, c)
	local up = c.curve(WALK_GAP, t)
	if name == "Page" then
		return 0, 0, c.curve(WALK_FOLD, t), 0, 0
	elseif c.icon == "icon_chest" then -- it hangs on its hinge
		return 0, -200 * up, 0, -0.484, -0.138
	end
	return up * (name == "Bow" and 1.25 or 1), c.curve(WALK_NOD, t), 0, 0, -0.1
end
function Walk.Out(i)
	return 0.91 + 0.125 * (i - 1)
end
function Walk.Home()
	return 0.375
end
function Walk.Card(q, i, c, to, lean)
	local f = c.curve
	return to * f(ARC_ASIDE, q), f(ARC_UP, q), lean + (to < 0 and -48 or 48) * f(ARC_TURN, q), f(ARC_SIZE, q), q < 0.1
end
function Walk.Rays(t, c)
	return c.curve(WALK_BEAMS, t), c.curve(WALK_CLEAR, t)
end
function Walk.Beats(say)
	return {
		{ 0.115, function()
			say.sfx("BodyThud", { Volume = 0.25, Pitch = 1.6 })
		end },
		{ 0.255, function()
			say.sfx("BodyThud", { Volume = 0.3, Pitch = 1.45 })
		end },
		{ 0.68, function(fast)
			if not fast then
				say.sfx("BreathIn", { Volume = 0.4, Pitch = 1.4 })
			end
		end },
	}
end

------------------------------------------------------------------ 3: the tumble
-- thrown in from the right, it comes over its corners, stands on its left edge, rocks, nearly falls over and plops upright; the
-- lid jumps off at the plop
local ROLL_TURN = { { 0, 400, -850 }, { 0.15, 270, -930 }, { 0.24, 182, -1050 }, { 0.325, 92, -1050 }, { 0.41, 2, -950 }, { 0.49, -47, 0 }, { 0.555, -27, 0 }, { 0.64, -60, 0 }, { 0.67, -60, 0 }, { 0.785, 0, 880 }, { 0.812, 7, 0 }, { 0.875, -2, 0 }, { 0.945, 0, 0 } }
local ROLL_FAR = { { 0, 1, -9 }, { 0.17, 0, 0 } }
local ROLL_HOP = { { 0, 0.2, 0.6 }, { 0.04, 0.21, 0 }, { 0.135, 0.01, -3 }, { 0.15, 0, 0 }, { 0.165, 0.008, 1.6 }, { 0.195, 0.042, 0 }, { 0.228, 0.006, -1.7 }, { 0.24, 0, 0 }, { 0.252, 0.006, 1.4 }, { 0.283, 0.034, 0 }, { 0.315, 0.005, -1.4 }, { 0.325, 0, 0 }, { 0.336, 0.005, 1.2 }, { 0.367, 0.026, 0 }, { 0.4, 0.004, -1 }, { 0.415, 0, 0 } }
local ROLL_TALL = { { 0, 1, 0 }, { 0.12, 1, 0 }, { 0.153, 1.16, 0 }, { 0.2, 1, 0 }, { 0.243, 0.87, 0 }, { 0.285, 1, 0 }, { 0.328, 1.12, 0 }, { 0.37, 1.02, 0 }, { 0.415, 0.88, 0 }, { 0.48, 1.04, 0 }, { 0.6, 1, 0 }, { 0.7, 1.05, 0 }, { 0.775, 1.06, 0 }, { 0.825, 0.66, 0 }, { 0.925, 1.12, 0 }, { 1.03, 0.96, 0 }, { 1.13, 1, 0 } }
local ROLL_GAP = { { 0.775, 0, 0 }, { 0.81, 0.03, 2.2 }, { 0.92, 0, 0 } }
local ROLL_FOLD = { { 0.78, 0, 0 }, { 0.84, 0.75, 9 }, { 0.875, 1, 0 } }
local ROLL_BEAMS = { { 0.4, 0.3, 0 }, { 0.65, 0.5, 0 }, { 0.77, 0.5, 0 }, { 1.05, 0.85, 0 } }
local ROLL_CLEAR = { { 0.4, 1, 0 }, { 0.5, 0.86, 0 }, { 0.57, 0.9, 0 }, { 0.65, 0.76, 0 }, { 0.77, 0.78, 0 }, { 1.05, 0.82, 0 } }
-- all of them shoot up at once, turn over in the air and come down on their places one by one
local RAIN_UP = { { 0, -0.1, -5 }, { 0.18, -0.55, 0 } }
local RAIN_GROW = { { 0, 0.14, 2.6 }, { 0.18, 0.5, 1.4 } }
local RAIN_DOWN = { { 0, -0.55, 0 }, { 0.93, -0.06, 0.9 }, { 1, 0.004, 0.75 }, { 1.12, 0.03, 0 }, { 1.45, -0.008, 0 }, { 1.8, 0, 0 } } -- from up there: 1 = home
local RAIN_SIZE = { { 0, 0.5, 0.35 }, { 0.95, 1.05, 0 }, { 1.12, 0.95, 0 }, { 1.45, 1.02, 0 }, { 1.8, 1, 0 } }
local RAIN_TURN = { { 0, 1, -0.75 }, { 1, 0.02, -0.65 }, { 1.1, -0.02, 0 }, { 1.35, 0.006, 0 }, { 1.6, 0, 0 } } -- all the way: 1 = home
local RAIN_ASIDE = { { 0, 0, 1.4 }, { 0.8, 1, 0 } }

local Roll = { Off = 0.81, Land = 0.405, Ticks = { 0.49, 0.64 }, Pieces = { icon_daily = { PAGE } }, Throw = {
	icon_gift = { Lid = { -0.8, -2, 4.4, -430 }, Bow = { 0.75, -1.7, 4, 320 } },
	icon_chest = { Lid = { -0.7, -1.5, 4.4, -260 } },
} }
function Roll.Box(t, c)
	local f = c.curve
	local turn, s = f(ROLL_TURN, t), f(ROLL_TALL, t)
	local a, wide, low = rad(turn), 0.52 * c.box.Size.X, c.box.Foot * c.box.Size.Y
	local high = sqrt((wide * s ^ -0.6 * sin(a)) ^ 2 + (low * s * cos(a)) ^ 2) + f(ROLL_HOP, t) -- its middle over the ground: on its foot, its side or a corner
	local r = (wide + low) / 2
	local x = r * a + (c.half + 0.2 - r * rad(ROLL_TURN[1][2])) * f(ROLL_FAR, t)
	return x - sin(a) * low * s, cos(a) * low * s - high, s, 1, turn
end
function Roll.Lid(t, name, c)
	local up = c.curve(ROLL_GAP, t)
	if name == "Page" then
		return 0, 0, c.curve(ROLL_FOLD, t), 0, 0
	elseif c.icon == "icon_chest" then
		return 0, -230 * up, 0, -0.484, -0.138
	end
	return up * (name == "Bow" and 1.25 or 1), 0, 0, 0, 0
end
function Roll.Out(i)
	return 0.84 + 0.02 * (i - 1)
end
function Roll.Home(i)
	return 0.42 + 0.05 * (i - 1)
end
function Roll.Card(q, i, c, to, lean)
	local f, home = c.curve, Roll.Home(i)
	local up, size = f(RAIN_UP, q), f(RAIN_GROW, q)
	if q > 0.18 then
		local fall = (q - 0.18) / (home - 0.18)
		up, size = f(RAIN_DOWN, fall), f(RAIN_SIZE, fall)
	end
	return to * f(RAIN_ASIDE, q / home), up, lean + (i % 2 == 1 and -330 or 330) * f(RAIN_TURN, q / home), size, q < 0.08
end
function Roll.Rays(t, c)
	return c.curve(ROLL_BEAMS, t), c.curve(ROLL_CLEAR, t)
end
function Roll.Beats(say)
	local out = {}
	for i, at in ipairs({ 0.14, 0.23, 0.315 }) do
		out[i] = { at, function()
			say.sfx("BodyThud", { Volume = 0.45 - 0.08 * i, Pitch = 1.05 + 0.12 * i })
		end }
	end
	out[4] = { 0.785, function()
		say.sfx("BodyThud", { Volume = 0.75, Pitch = 0.95 })
	end }
	return out
end

------------------------------------------------------------------ 4: somebody is in there
-- shoved up from below the picture in two heaves; the lid opens a crack by itself, light and the first reward look out, it slams
-- shut, once more and further, shut again, it shakes, and then it cannot hold it
local SHOVE_FOOT = { { 0, 0.65, -5 }, { 0.085, 0.33, 0 }, { 0.13, 0.35, 0 }, { 0.245, -0.045, 0 }, { 0.3, 0.004, 1 }, { 0.32, 0.012, 0 }, { 0.38, 0, 0 }, { 0.88, 0, 0 }, { 0.985, -0.075, 0 }, { 1.09, 0.004, 0 }, { 1.17, 0, 0 } }
local SHOVE_TALL = { { 0, 1.12, 0 }, { 0.085, 0.97, 0 }, { 0.13, 0.9, 0 }, { 0.19, 1.18, 0 }, { 0.255, 1.02, 0 }, { 0.315, 0.8, 0 }, { 0.38, 1.04, 0 }, { 0.44, 1.05, 0 }, { 0.505, 0.87, 0 }, { 0.565, 1.02, 0 }, { 0.65, 1.07, 0 }, { 0.735, 0.83, 0 }, { 0.8, 0.94, 0 }, { 0.875, 0.8, 0 }, { 0.955, 1.18, 0 }, { 1.06, 0.95, 0 }, { 1.16, 1, 0 } }
local SHOVE_TURN = { { 0, -3, 0 }, { 0.085, -8, 0 }, { 0.19, 7, 0 }, { 0.28, -2, 0 }, { 0.36, 0, 0 }, { 0.42, -2.5, 0 }, { 0.51, 0, 0 }, { 0.62, 3, 0 }, { 0.74, 0, 0 }, { 0.765, 3.5, 0 }, { 0.795, -4, 0 }, { 0.825, 4.5, 0 }, { 0.855, -3, 0 }, { 0.89, 0, 0 } }
local SHOVE_OPEN = { { 0.305, 0, 0 }, { 0.37, 0.66, 0 }, { 0.445, 0.7, 0 }, { 0.49, 0.02, -9 }, { 0.497, 0, 0 }, { 0.525, 0, 0 }, { 0.59, 1, 0 }, { 0.685, 1.04, 0 }, { 0.728, 0.02, -13 }, { 0.735, 0, 0 }, { 0.755, 0, 0 }, { 0.78, 0.09, 0 }, { 0.81, 0.02, 0 }, { 0.84, 0.13, 0 }, { 0.87, 0.05, 0 }, { 0.9, 0.3, 12 }, { 1.02, 0, 0 } }
local SHOVE_PEEK = { { 0.32, 0, 0 }, { 0.39, 0.55, 0 }, { 0.445, 0.58, 0 }, { 0.482, 0, 0 }, { 0.545, 0, 0 }, { 0.62, 1, 0 }, { 0.685, 1, 0 }, { 0.72, 0, 0 }, { 0.86, 0, 0 }, { 0.9, 0.5, 14 }, { 1.22, 0, 0 } }
local SHOVE_BEAMS = { { 0.31, 0.3, 0 }, { 0.39, 0.52, 0 }, { 0.49, 0.4, 0 }, { 0.62, 0.66, 0 }, { 0.74, 0.5, 0 }, { 0.88, 0.6, 0 }, { 1.12, 0.85, 0 } }
local SHOVE_CLEAR = { { 0.31, 1, 0 }, { 0.38, 0.76, 0 }, { 0.445, 0.76, 0 }, { 0.49, 0.97, 0 }, { 0.53, 0.97, 0 }, { 0.6, 0.7, 0 }, { 0.69, 0.7, 0 }, { 0.735, 0.95, 0 }, { 0.88, 0.85, 0 }, { 0.94, 0.72, 0 }, { 1.12, 0.82, 0 } }
-- out to both sides at once and down into their places
local SIDE_UP = { { 0, -0.1, -1.6 }, { 0.1, -0.185, 0 }, { 0.33, 0.014, 0 }, { 0.44, -0.005, 0 }, { 0.55, 0, 0 } }
local SIDE_OUT = { { 0, 0, 5.4 }, { 0.22, 1.04, 0 }, { 0.36, 0.99, 0 }, { 0.48, 1, 0 } } -- hardly further: five reach from edge to edge
local SIDE_SIZE = { { 0, 0.12, 6 }, { 0.2, 1.06, 0 }, { 0.36, 0.97, 0 }, { 0.48, 1, 0 } }
local SIDE_TURN = { { 0, 0.2, 9 }, { 0.12, 1, 0 }, { 0.36, -0.12, 0 }, { 0.5, 0, 0 } }
local SWERVE = { { 0, 0, -1.4 }, { 0.13, -0.13, 0 }, { 0.36, 0.012, 0 }, { 0.48, 0, 0 } } -- one alone comes out at the left and slides under the title into its place

local Shove = { Off = 0.9, Land = 0.3, Ticks = {}, Pieces = {
	-- no Image = the first reward's own picture (CineUI): what looks out is what he gets
	icon_gift = { { Name = "Peek", At = { 0.02, 0.1 }, Size = 0.105, Z = 14, Rim = 0.07 } },
	icon_chest = { { Name = "Peek", At = { 0.18, 0.05 }, Size = 0.105, Z = 14, Rim = -0.057 } },
	icon_daily = { PAGE, { Name = "Peek", At = { 0.09, 0.15 }, Size = 0.105, Z = 14 } },
}, Throw = {
	icon_gift = { Lid = { 0.14, -3.4, 0.8, 420 }, Bow = { -0.5, -1.9, 3.8, -330 }, Peek = { 0.62, -1.75, 4, 300 } },
	icon_chest = { Lid = { -0.3, -2.7, 1, -300 }, Peek = { 0.62, -1.75, 4, 300 } },
	icon_daily = { Peek = { 0.62, -1.75, 4, 300 } },
} }
function Shove.Box(t, c)
	local f = c.curve
	return 0, f(SHOVE_FOOT, t), f(SHOVE_TALL, t), 1, f(SHOVE_TURN, t)
end
function Shove.Lid(t, name, c)
	local open, out = c.curve(SHOVE_OPEN, t), c.curve(SHOVE_PEEK, t)
	if name == "Page" then
		return 0, 0, 0.62 * open, 0, 0
	elseif name == "Peek" then
		if c.icon == "icon_daily" then
			return -0.03 * out, -8, 0, 0.09, 0.15
		elseif c.icon == "icon_chest" then
			return 0.056 * out, -10, 0, 0.18, 0.05
		end
		return 0.056 * out, 0, 0, 0, 0
	elseif c.icon == "icon_chest" then
		return 0, -18 * open, 0, -0.484, -0.138
	end
	return 0.078 * open * (name == "Bow" and 1.08 or 1), 5 * open, 0, 0, -0.03
end
function Shove.Out()
	return 0.91
end
function Shove.Home(i) -- they land as one, their sounds one after the other: five at once were one loud bang
	return 0.34 + 0.025 * (i - 1)
end
function Shove.Card(q, i, c, to, lean)
	local f = c.curve
	local x, side = to * f(SIDE_OUT, q), to < 0 and -1 or to > 0 and 1 or 0
	if c.all == 1 then
		x, side = f(SWERVE, q), -1
	end
	return x, f(SIDE_UP, q), lean + 26 * side * f(SIDE_TURN, q), f(SIDE_SIZE, q), q < 0.09
end
function Shove.Rays(t, c)
	return c.curve(SHOVE_BEAMS, t), c.curve(SHOVE_CLEAR, t)
end
function Shove.Beats(say)
	local function crack(at, light, pitch) -- it opens: light, and something looks out
		return { at, function(fast)
			say.light(light)
			if not fast then
				say.sfx("StarPing", { Volume = 0.35, Pitch = pitch })
			end
		end }
	end
	local function slam(at, volume)
		return { at, function()
			say.light(0.1)
			say.sfx("BodyThud", { Volume = volume, Pitch = 1.3 })
		end }
	end
	local out = { crack(0.33, 0.45, 1.2), slam(0.49, 0.45), crack(0.55, 0.7, 1.45), slam(0.728, 0.6) }
	for i = 1, 3 do -- it shakes
		table.insert(out, { 0.735 + 0.035 * i, function(fast)
			say.light(0.1 + 0.12 * i)
			if not fast then
				say.sfx("TimingTick", { Pitch = 1 + 0.2 * i, Volume = 0.35 + 0.1 * i })
			end
		end })
	end
	return out
end
--[[/ways]]

PopWays.Ways = { {}, Walk, Roll, Shove }

return PopWays
