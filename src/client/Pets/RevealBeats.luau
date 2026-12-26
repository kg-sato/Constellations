--!strict
-- RevealBeats (Day 17, owner: "higher rarity pets should have a unique cutscene (Up to Eternal they should be per rarity
-- above legendary) after eternal each pet should have their own unique cutscene"): the rarest pet's set piece in the
-- wake reveal, as data. One row a rarity from Mythic to Eternal; above Eternal one row a species (Species, keyed by the
-- pet's Id) and a row for each rarity from Cosmic up for a species without one of its own. A new pet = one row in Species.
-- A row: Name; Build = seconds it builds up before the "1 in N" lands (MAX_BUILD at most: the shortest Mythic climb
-- leaves that much after the greeting); Cam = camera keys; Steps = { seconds from the landing, recipe, options } with
-- `every` / `times` to repeat one. WakeReveal puts the steps on its own cue clock (Cues), frames the camera with Cam
-- and calls Step every frame and Stop at the end, so a skip or a new reveal ends everything here. Particles come out of
-- a budget per beat; the parts, rings and beams are few, live in one folder and go at Stop.
-- Places are in the pet's frame: at = { x, y, z }, x and z in U (half the pet's span, at least 2 studs; +x = screen
-- right, +z = toward the reveal's camera), y in pet heights above its feet. Colours: "P" "S" "A" = the species'
-- Primary, Secondary and Accent, "R" = the rarity's, "W" white, "G" gold, "K" near black, or a Color3.
-- Reduced Motion: one still camera (Cam), slow spins, half the particles; RevealUI.Flash, Impact, FXKit.kick and the
-- stage's lightning already stand down under it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit", 10) :: ModuleScript) :: any
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact") :: ModuleScript) :: any

local M = {}

local rad, sin, cos, clamp, PI = math.rad, math.sin, math.cos, math.clamp, math.pi
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 205, 90)
local rgb = Color3.fromRGB
local T = FXKit.T
local MAX_BUILD = 2.7
M.MaxBuild = MAX_BUILD

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function outCubic(x: number): number
	return 1 - (1 - clamp(x, 0, 1)) ^ 3
end
local function outBack(x: number): number -- a little past the goal and back
	x = clamp(x, 0, 1) - 1
	return 1 + 2 * x * x * x + x * x
end

-- the beat that is playing ----------------------------------------------------------------------------------------------
local gen = 0 -- a new beat or a Stop bumps it: cues of an older beat do nothing
local folder: Folder? = nil
local items: { any } = {} -- live things: { t, life, fin, fout, inst, upd(item, envelope, dt) }
local grade: ColorCorrectionEffect? = nil
local stopFor, stopping = 0, 0 -- a Stop's fade: its length and the seconds left
local budget = FXKit.budget(700, 450)
local movers: { BasePart }, moves: { CFrame } = {}, {}

local function clearNow()
	table.clear(items)
	table.clear(movers)
	table.clear(moves)
	if folder then
		folder:Destroy()
		folder = nil
	end
	if grade then
		grade:Destroy()
		grade = nil
	end
	stopFor, stopping = 0, 0
end

local function add(it: any): any
	it.t = 0
	it.life = it.life or math.huge
	it.fin = math.max(it.fin or 0.3, 0.01)
	it.fout = math.max(it.fout or 0.5, 0.01)
	table.insert(items, it)
	return it
end

local function part(size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?, parent: Instance?): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	if shape then
		p.Shape = shape
	end
	p.Size, p.CFrame, p.Color = size, cf, color
	p.Material = Enum.Material.Neon
	p.Transparency = 1
	p.Parent = parent or folder
	return p
end

local function colorOf(k: any, c: any, fallback: Color3?): Color3
	if typeof(c) == "Color3" then
		return c
	end
	return k.colors[c or ""] or fallback or k.colors.R
end
-- a place in the pet's frame, in studs (still in the frame)
local function local3(k: any, v: any): Vector3
	if type(v) ~= "table" then
		return Vector3.zero
	end
	return Vector3.new((v[1] or 0) * k.U, (v[2] or 0) * k.tall, (v[3] or 0) * k.U)
end
local function world(k: any, v: any): Vector3
	return k.F * local3(k, v)
end

-- a four-point glint over a piece (camera-facing, `size` studs); its image fades with the piece
local function glint(p: BasePart, size: number, color: Color3): ImageLabel?
	local tx = T.star4
	if not tx then
		return nil
	end
	local bb = Instance.new("BillboardGui")
	bb.Name = "Glint"
	bb.Size = UDim2.fromScale(size, size)
	bb.LightInfluence = 0
	bb.Adornee = p
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = tx
	img.ImageColor3 = color
	img.ImageTransparency = 1
	img.Parent = bb
	bb.Parent = p
	return img
end

local function trail(p: BasePart, size: number, color: Color3): Trail
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Position, a1.Position = Vector3.new(0, size * 0.4, 0), Vector3.new(0, -size * 0.4, 0)
	a0.Parent, a1.Parent = p, p
	local tr = Instance.new("Trail")
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Color = ColorSequence.new(color:Lerp(WHITE, 0.4), color)
	tr.Transparency = NumberSequence.new(0.2, 1)
	tr.Lifetime = 0.45
	tr.LightEmission, tr.LightInfluence = 1, 0
	tr.FaceCamera = true
	tr.WidthScale = NumberSequence.new(1, 0)
	tr.Enabled = false -- on once the piece is in place, or it streaks from the feet
	tr.Parent = p
	return tr
end

-- particle kinds for emit and burst, at the pet's scale (k.s = 1 for a 2.5-stud U) ----------------------------------------
local KIND: { [string]: (any, Color3) -> any } = {
	feather = function(k: any, c: Color3): any
		local tx = T.feather
		if not tx then
			return nil
		end
		return { tex = tx, light = 0.3, influence = 0.4, life = NumberRange.new(2.4, 3.4), size = FXKit.seq({ 0.55 * k.s }, 0.3),
			alpha = FXKit.fade(0.05, 0.12, 0.75), color = ColorSequence.new(c), speed = NumberRange.new(0.5, 1.5), drag = 0.6,
			accel = Vector3.new(0, -1.6, 0), spin = NumberRange.new(-70, 70) }
	end,
	snow = function(k: any, c: Color3): any
		local tx = T.snow
		if not tx then
			return nil
		end
		return { tex = tx, light = 0.6, life = NumberRange.new(2.5, 3.5), size = FXKit.seq({ 0.35 * k.s }, 0.3), alpha = FXKit.fade(0.1, 0.1, 0.8),
			color = ColorSequence.new(c), speed = NumberRange.new(0.3, 1), accel = Vector3.new(0, -2.5, 0), spin = NumberRange.new(-40, 40) }
	end,
	ember = function(k: any, c: Color3): any
		local tx = T.ember
		if not tx then
			return nil
		end
		return { tex = tx, life = NumberRange.new(1, 1.8), size = FXKit.seq({ 0.35 * k.s, 0.2 * k.s, 0 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.6),
			color = FXKit.hot(c), speed = NumberRange.new(1, 3), drag = 1, accel = Vector3.new(0, 5, 0) }
	end,
	twinkle = function(k: any, c: Color3): any
		local tx = T.twinkle
		if not tx then
			return nil
		end
		return { tex = tx, book = "loop", fps = NumberRange.new(12, 20), life = NumberRange.new(0.8, 1.6), size = FXKit.seq({ 0, 0.55 * k.s, 0 }, 0.3),
			alpha = FXKit.fade(0, 0.2, 0.7), color = ColorSequence.new(WHITE:Lerp(c, 0.5), c), speed = NumberRange.new(0, 0.4) }
	end,
	spark = function(k: any, c: Color3): any
		local tx = T.spark or T.star4
		if not tx then
			return nil
		end
		return { tex = tx, life = NumberRange.new(0.6, 1.2), size = FXKit.seq({ 0.3 * k.s, 0 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.6),
			color = FXKit.hot(c), speed = NumberRange.new(2, 5), drag = 1, accel = Vector3.new(0, 4, 0) }
	end,
	bubble = function(k: any, c: Color3): any
		local tx = T.bubble
		if not tx then
			return nil
		end
		return { tex = tx, light = 0.5, life = NumberRange.new(1.4, 2.4), size = FXKit.seq({ 0.25 * k.s, 0.45 * k.s }, 0.3),
			alpha = FXKit.fade(0.15, 0.15, 0.75), color = ColorSequence.new(WHITE:Lerp(c, 0.5), c), speed = NumberRange.new(0.5, 1.5),
			drag = 0.4, accel = Vector3.new(0, 2.5, 0) }
	end,
	smoke = function(k: any, c: Color3): any
		local tx = T.smoke
		if not tx then
			return nil
		end
		return { tex = tx, book = "once", light = 0, influence = 0.5, life = NumberRange.new(3.2, 4.2), size = FXKit.seq({ 1.6 * k.s, 3.2 * k.s }, 0.2),
			alpha = FXKit.fade(0.4, 0.25, 0.6), color = ColorSequence.new(c), speed = NumberRange.new(0.2, 0.6), spin = NumberRange.new(-8, 8) }
	end,
	shard = function(k: any, c: Color3): any
		local tx = T.shard
		if not tx then
			return nil
		end
		return { tex = tx, light = 0.8, life = NumberRange.new(0.8, 1.4), size = FXKit.seq({ 0.5 * k.s, 0.4 * k.s, 0 }, 0.3),
			alpha = FXKit.fade(0, 0.03, 0.7), color = FXKit.hot(c), speed = NumberRange.new(4, 10), drag = 1.5,
			accel = Vector3.new(0, -14, 0), spin = NumberRange.new(-200, 200) }
	end,
	sand = function(k: any, c: Color3): any -- grains that pour down
		local tx = T.ember
		if not tx then
			return nil
		end
		return { tex = tx, life = NumberRange.new(1.4, 2.2), size = FXKit.seq({ 0.24 * k.s, 0.18 * k.s, 0 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.7),
			color = FXKit.hot(c), speed = NumberRange.new(0.2, 1.2), drag = 0.4, accel = Vector3.new(0, -7, 0) }
	end,
	petal = function(k: any, c: Color3): any -- a leaf or a petal, by its colour
		local tx = T.petal
		if not tx then
			return nil
		end
		return { tex = tx, light = 0.5, influence = 0.2, life = NumberRange.new(2.2, 3.2), size = FXKit.seq({ 0.5 * k.s }, 0.3), alpha = FXKit.fade(0.05, 0.1, 0.75),
			color = ColorSequence.new(c:Lerp(WHITE, 0.25), c), speed = NumberRange.new(0.5, 1.6), drag = 1.6, accel = Vector3.new(0, -1.8, 0), spin = NumberRange.new(-90, 90) }
	end,
	heart = function(k: any, c: Color3): any -- hearts that float up, upright
		local tx = T.heart
		if not tx then
			return nil
		end
		return { tex = tx, light = 0.6, life = NumberRange.new(1.6, 2.4), size = FXKit.seq({ 0.2 * k.s, 0.5 * k.s, 0.42 * k.s }, 0.3), alpha = FXKit.fade(0.05, 0.15, 0.7),
			color = ColorSequence.new(WHITE:Lerp(c, 0.6), c), speed = NumberRange.new(0.6, 1.6), drag = 1.2, accel = Vector3.new(0, 2, 0), rot = NumberRange.new(-15, 15) }
	end,
}

-- recipes: (kit, options, repeat index) ----------------------------------------------------------------------------------
local R: any = {}

function R.sfx(k: any, o: any, j: number)
	k.sfx(o[1], { Volume = o.v, Pitch = if o.p then o.p + (o.rise or 0) * j else nil })
end
function R.flash(k: any, o: any)
	k.ui("Flash", colorOf(k, o.c), o.a or 0.2)
end
function R.hit(k: any, o: any)
	Impact.Hit(o.p or 0.4, colorOf(k, o.c))
end
function R.kick(k: any, o: any)
	FXKit.kick(o.p or 0.5, o.secs or 0.4, colorOf(k, o.c))
end
function R.pose(k: any, o: any)
	k.pvc.SetRevealPose(k.model, o[1] or "hop", o.secs)
end
-- the beat's own colour grade on the camera, eased over secs (gentler under Reduced Motion)
function R.grade(k: any, o: any)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	if not grade or not grade.Parent then
		local g = Instance.new("ColorCorrectionEffect")
		g.Name = "BeatGrade"
		g.Parent = cam
		grade = g
	end
	local secs = if k.calm then math.max(o.secs or 1, 0.8) else (o.secs or 1)
	TweenService:Create(grade :: ColorCorrectionEffect, TweenInfo.new(secs, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), {
		TintColor = colorOf(k, o.c, WHITE), Saturation = o.sat or 0, Contrast = o.con or 0, Brightness = o.bri or 0 }):Play()
end
-- a point light that swells in and fades with its life
function R.light(k: any, o: any)
	local p = part(Vector3.one * 0.2, k.F * CFrame.new(local3(k, o.at)), WHITE)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = colorOf(k, o.c), clamp((o.range or 4) * k.U, 4, 40), 0, false
	l.Parent = p
	local b = o.b or 2
	add({ inst = p, life = o.life, fin = o.fin or 0.2, fout = o.fout or 0.8, upd = function(_it: any, e: number)
		l.Brightness = b * e
	end })
end

-- a ring, arc (arc = degrees) or disc (w >= r) as a CylinderHandleAdornment: r and w in U, h = its depth (U).
-- face "flat" lies level, "cam" faces the camera; rot / turn = degrees and degrees a second round x, y, z; grow =
-- seconds from r0 to r; y0 + move = it sinks or rises to `at` over `move` seconds; rise = pet heights it climbs over
-- its life; hue = rainbow turns a second. A camera-facing ring keeps its centre keep (U, default r) x 0.85 up, so its
-- lower edge stays out of the ground (unless free); rings and pieces round one centre share one keep.
function R.ring(k: any, o: any)
	local h = Instance.new("CylinderHandleAdornment")
	h.Adornee = k.anchor
	h.Height = math.max(0.05, (o.h or 0.06) * k.U)
	h.Color3 = colorOf(k, o.c)
	h.Transparency = 1
	h.AlwaysOnTop = false
	h.ZIndex = 0
	if o.arc then
		pcall(function()
			(h :: any).Angle = o.arc
		end)
	end
	h.Parent = k.anchor
	local r, w = (o.r or 1) * k.U, (o.w or 0.08) * k.U
	local r0 = (o.r0 or o.r or 1) * k.U
	local cam = o.face == "cam"
	local base = if cam then CFrame.identity else CFrame.Angles(rad(90), 0, 0)
	local pos = local3(k, o.at)
	local y0 = if o.y0 then o.y0 * k.tall else pos.Y
	local rot, turn = o.rot or { 0, 0, 0 }, o.turn or { 0, 0, 0 }
	local tk = if k.calm then 0.35 else 1
	local a, grow, move, rise, hue = o.a or 0.1, o.grow or 0, o.move or 0, (o.rise or 0) * k.tall, o.hue
	local keep = (o.keep or o.r or 1) * k.U * 0.85
	add({ inst = h, life = o.life, fin = o.fin or (if grow > 0 then 0.05 else 0.3), fout = o.fout, upd = function(it: any, e: number)
		local t = it.t
		local rr = math.max(0.02, r0 + (r - r0) * (if grow > 0 then outBack(t / grow) else 1))
		h.Radius, h.InnerRadius = rr, math.max(0, rr - w)
		local y = if move > 0 then y0 + (pos.Y - y0) * smooth(t / move) else pos.Y
		if it.life < math.huge then
			y += rise * t / it.life
		end
		if cam and not o.free then
			y = math.max(y, keep)
		end
		local s = t * tk
		h.CFrame = CFrame.new(pos.X, y, pos.Z) * CFrame.Angles(rad(rot[1] + turn[1] * s), rad(rot[2] + turn[2] * s), rad(rot[3] + turn[3] * s)) * base
		h.Transparency = 1 - (1 - a) * e
		if hue then
			h.Color3 = Color3.fromHSV((t * hue) % 1, 0.5, 1)
		end
	end })
end

-- n neon pieces on a circle, or on an arc from a0 over `arc` degrees, of radius r (U) round `at`. plane "flat" lies level
-- (90 = behind the pet), "cam" faces the camera (90 = up; a full circle keeps out of the ground as a ring does);
-- tilt = degrees a level circle tips toward the camera.
-- shape ball / diamond / pane / shard / column (h = its height in pet heights; it rises out of the ground). grow =
-- seconds each swells in, stagger = seconds between them, spin = degrees a second round the middle, fly = the radius they
-- come in from (times r), from = an offset they glide in from; cs = colours by turns; glint / light / trail; sfx = a
-- sound as each appears, rising `rise` in pitch; mat = a material name for solid pieces
function R.pieces(k: any, o: any)
	local n = o.n or 1
	local arc = o.arc or 360
	local r = (o.r or 1) * k.U
	local size = (o.size or 0.3) * k.U
	local centre, from = local3(k, o.at), local3(k, o.from)
	local flat = o.plane ~= "cam"
	if not flat and arc >= 360 then
		centre = Vector3.new(centre.X, math.max(centre.Y, (o.keep or o.r or 1) * k.U * 0.85), centre.Z)
	end
	local spin = rad(o.spin or 0) * (if k.calm then 0.35 else 1)
	local grow, stagger, fly, a = math.max(o.grow or 0.3, 0.01), o.stagger or 0, o.fly or 1, o.a or 0
	local shape = o.shape or "ball"
	local tip = if o.tilt then CFrame.Angles(rad(o.tilt), 0, 0) else nil
	local mat = if o.mat then (Enum.Material :: any)[o.mat] else nil
	local box = Instance.new("Folder")
	box.Name = "Pieces"
	box.Parent = folder
	local list: { any } = {}
	local step = if arc >= 360 then arc / n elseif n > 1 then arc / (n - 1) else 0
	for i = 1, n do
		local ang = rad((o.a0 or 0) + step * (i - 1) + (if arc < 360 and n == 1 then arc / 2 else 0))
		local col = if o.cs then colorOf(k, o.cs[(i - 1) % #o.cs + 1]) else colorOf(k, o.c)
		local sz: Vector3
		if shape == "ball" then
			sz = Vector3.one * size
		elseif shape == "diamond" then
			sz = Vector3.new(size * 0.7, size * 0.7, size * 0.3)
		elseif shape == "pane" then
			sz = Vector3.new(size, size * 1.3, math.max(0.05, 0.05 * k.U))
		elseif shape == "shard" then
			sz = Vector3.new(size * 0.4, size * 1.7, size * 0.4)
		else -- column: a cylinder stood on end
			sz = Vector3.new((o.h or 1) * k.tall, size, size)
		end
		local p = part(sz, k.F, col, if shape == "ball" then Enum.PartType.Ball elseif shape == "column" then Enum.PartType.Cylinder else nil, box)
		if mat then
			p.Material = mat
		end
		local q: any = { p = p, ang = ang, d = (i - 1) * stagger, i = i, sz = sz, last = 1, on = false, done = false }
		if o.glint then
			q.img = glint(p, size * 2.6, col:Lerp(WHITE, 0.5))
		end
		if o.light and i <= 2 then
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows = col, clamp(2.5 * k.U, 4, 20), 0, false
			l.Parent = p
			q.light = l
		end
		if o.trail then
			q.tr = trail(p, size, col)
		end
		table.insert(list, q)
	end
	add({ inst = box, life = o.life, fin = 0.01, fout = o.fout, upd = function(it: any, e: number)
		local t = it.t
		for _, q in list do
			local u = t - q.d
			if u < 0 then
				continue
			end
			if not q.on then
				q.on = true
				if o.sfx then
					k.sfx(o.sfx, { Volume = o.v or 0.3, Pitch = (o.p or 1) + (o.rise or 0.05) * (q.i - 1) })
				end
			end
			local gi = clamp(u / grow, 0, 1)
			if not q.done or spin ~= 0 then
				local gs = smooth(gi)
				local ang = q.ang + spin * t
				local rr = r * (fly + (1 - fly) * gs)
				local off = if flat then Vector3.new(cos(ang) * rr, 0, -sin(ang) * rr) else Vector3.new(cos(ang) * rr, sin(ang) * rr, 0)
				if tip then
					off = tip * off
				end
				local pos = centre + off + from * (1 - gs)
				local turn: CFrame
				if shape == "diamond" then
					turn = CFrame.Angles(0, 0, rad(45))
				elseif shape == "column" then
					pos += Vector3.new(0, q.sz.X * (gs - 0.5), 0)
					turn = CFrame.Angles(0, 0, rad(90))
				elseif shape == "shard" then
					turn = if flat then CFrame.Angles(0, ang, 0) * CFrame.Angles(0, 0, -rad(18)) else CFrame.Angles(0, 0, ang - PI / 2)
				elseif shape == "pane" and not flat then
					turn = CFrame.Angles(0, 0, ang - PI / 2)
				else
					turn = CFrame.identity
				end
				table.insert(movers, q.p)
				table.insert(moves, k.F * CFrame.new(pos) * turn)
				if shape ~= "column" and not q.done then
					q.p.Size = if gi < 1 then q.sz * math.max(0.05, outBack(gi)) else q.sz
				end
				q.done = gi >= 1
				if q.tr and u > 0.08 then
					q.tr.Enabled = true
				end
			end
			local tr = 1 - (1 - a) * e * math.min(1, gi * 3)
			if math.abs(tr - q.last) > 0.015 then
				q.last = tr
				q.p.Transparency = tr
				if q.img then
					q.img.ImageTransparency = tr
				end
			end
			if q.light then
				q.light.Brightness = 2 * e
			end
		end
	end })
end

-- a constellation in the camera's plane at `at`: stars = { { x (U), y (pet heights) } } light one by one (stagger, each
-- with `sfx` a step higher); links = { { i, j } } draw as beams once both ends are lit
function R.lines(k: any, o: any)
	local origin = local3(k, o.at)
	local holder = part(Vector3.one * 0.2, k.F * CFrame.new(origin), WHITE)
	local col, col2 = colorOf(k, o.c), colorOf(k, o.c2, WHITE)
	local size = (o.size or 0.14) * k.U
	local stars: { any } = {}
	for i, s in o.stars or {} do
		local lp = Vector3.new(s[1] * k.U, s[2] * k.tall, 0)
		local p = part(Vector3.one * size, k.F * CFrame.new(origin + lp), col2, Enum.PartType.Ball, holder)
		local at = Instance.new("Attachment")
		at.Position = lp
		at.Parent = holder
		stars[i] = { p = p, a = at, d = (i - 1) * (o.stagger or 0.25), on = false, last = 1, img = glint(p, size * 4, col:Lerp(WHITE, 0.4)) }
	end
	local links: { any } = {}
	for _, l in o.links or {} do
		local s1, s2 = stars[l[1]], stars[l[2]]
		if s1 and s2 then
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = s1.a, s2.a
			b.Width0, b.Width1 = 0.05 * k.U, 0.05 * k.U
			b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = true, 1, 0, 1
			b.Color = ColorSequence.new(col)
			b.Transparency = NumberSequence.new(1)
			b.Parent = holder
			table.insert(links, { b = b, d = math.max(s1.d, s2.d) + 0.12, last = 1 })
		end
	end
	add({ inst = holder, life = o.life, fin = 0.01, fout = o.fout or 0.8, upd = function(it: any, e: number)
		for i, s in stars do
			local u = it.t - s.d
			if u >= 0 then
				if not s.on then
					s.on = true
					if o.sfx then
						k.sfx(o.sfx, { Volume = o.v or 0.3, Pitch = (o.p or 1.2) + 0.08 * (i - 1) })
					end
				end
				local tr = 1 - e * clamp(u / 0.2, 0, 1)
				if math.abs(tr - s.last) > 0.015 then
					s.last = tr
					s.p.Transparency = tr
					if s.img then
						s.img.ImageTransparency = tr
					end
				end
			end
		end
		for _, l in links do
			local tr = 1 - 0.7 * e * clamp((it.t - l.d) / 0.3, 0, 1)
			if math.abs(tr - l.last) > 0.015 then
				l.last = tr
				l.b.Transparency = NumberSequence.new(tr)
			end
		end
	end })
end

-- a fan of light rays in the camera's plane from `at`: n rays from a0 over `arc` degrees (0 = screen right, 90 = up),
-- len and w in U, reaching out over `grow` seconds; mirror = the same fan mirrored left (wings); flap = degrees the tips
-- beat, rate = beats a second; alpha = the brightest they get (transparency)
function R.rays(k: any, o: any)
	local tx = T[o.tex or "trail"] or T.beamSoft
	local holder = part(Vector3.one * 0.2, k.F * CFrame.new(local3(k, o.at)), WHITE)
	local c0, c1 = colorOf(k, o.c, WHITE), colorOf(k, o.c2)
	local n = o.n or 5
	local len, w = (o.len or 2) * k.U, (o.w or 0.3) * k.U
	local rays: { any } = {}
	for _, side in (if o.mirror then { 1, -1 } else { 1 }) :: { number } do
		for i = 1, n do
			local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
			a0.Parent, a1.Parent = holder, holder
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = a0, a1
			if tx then
				b.Texture, b.TextureMode, b.TextureLength = tx, Enum.TextureMode.Stretch, 1
			end
			b.Width0, b.Width1 = w * 0.35, w
			b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = true, 1, 0, 2
			b.Color = ColorSequence.new(c0, c1)
			b.Transparency = NumberSequence.new(1)
			b.Parent = holder
			local ang = (o.a0 or 0) + (if n > 1 then (o.arc or 90) * (i - 1) / (n - 1) else 0)
			table.insert(rays, { b = b, a1 = a1, ang = ang, side = side, share = i / n, last = 1 })
		end
	end
	local grow = math.max(o.grow or 0.5, 0.01)
	local flap = (o.flap or 0) * (if k.calm then 0.3 else 1)
	local rate, alpha = o.rate or 0.6, o.alpha or 0.15
	add({ inst = holder, life = o.life, fin = 0.01, fout = o.fout or 0.7, upd = function(it: any, e: number)
		local t = it.t
		local g = outCubic(t / grow)
		local f = if flap ~= 0 then sin(t * rate * 2 * PI) * flap else 0
		local moving = t <= grow + 0.05 or flap ~= 0
		local tr = 1 - (1 - alpha) * e
		for _, ry in rays do
			if moving then
				local a = rad(ry.ang + f * ry.share)
				ry.a1.Position = Vector3.new(cos(a) * len * g * ry.side, sin(a) * len * g, 0)
			end
			if math.abs(tr - ry.last) > 0.015 then
				ry.last = tr
				ry.b.Transparency = NumberSequence.new(tr, math.min(1, tr + 0.35))
			end
		end
	end })
end

-- a shaft of light w (U) wide between the pet's feet and `top` studs above: `down` = it comes down from the sky, else it
-- shoots up out of the feet; full length after `grow` seconds; alpha = the brightest it gets (transparency)
function R.column(k: any, o: any)
	local tx = T.beamSoft or T.godray
	local holder = part(Vector3.one * 0.2, k.F, WHITE)
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Parent, a1.Parent = holder, holder
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	if tx then
		b.Texture, b.TextureMode, b.TextureLength = tx, Enum.TextureMode.Stretch, 1
		b.TextureSpeed = if k.calm then 0 else (o.speed or 0.6)
	end
	local w = (o.w or 1.5) * k.U
	b.Width0, b.Width1 = w, w
	b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = true, 1, 0, 2
	b.Color = ColorSequence.new(colorOf(k, o.c, WHITE), colorOf(k, o.c2))
	b.Transparency = NumberSequence.new(1)
	b.Parent = holder
	local top, grow, alpha, down = o.top or 60, math.max(o.grow or 0.6, 0.01), o.alpha or 0.5, o.down == true
	local last = 1
	add({ inst = holder, life = o.life, fin = 0.01, fout = o.fout or 0.8, upd = function(it: any, e: number)
		local g = outCubic(it.t / grow)
		if it.t <= grow + 0.05 then
			if down then
				a0.Position, a1.Position = Vector3.new(0, top, 0), Vector3.new(0, top * (1 - g), 0)
			else
				a0.Position, a1.Position = Vector3.zero, Vector3.new(0, top * g, 0)
			end
		end
		local tr = 1 - (1 - alpha) * e
		if math.abs(tr - last) > 0.015 then
			last = tr
			b.Transparency = NumberSequence.new(tr)
		end
	end })
end

-- aurora: n soft curtains hanging across the sky behind the pet, w (U) wide, h pet heights tall, their folds swaying
function R.aurora(k: any, o: any)
	local tx = T.beamSoft or T.wisp
	local holder = part(Vector3.one * 0.2, k.F * CFrame.new(local3(k, o.at)), WHITE)
	local n, w, h = o.n or 4, (o.w or 6) * k.U, (o.h or 1.5) * k.tall
	local c0, c1 = colorOf(k, o.c), colorOf(k, o.c2)
	local beams: { Beam } = {}
	for i = 1, n do
		local x0 = -w / 2 + w * (i - 1) / n
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position = Vector3.new(x0, (i % 2) * 0.12 * h, -0.3 * k.U * i)
		a1.Position = Vector3.new(x0 + w / n * 1.4, ((i + 1) % 2) * 0.12 * h, -0.3 * k.U * i)
		a0.Orientation, a1.Orientation = Vector3.new(0, 0, 90), Vector3.new(0, 0, 90) -- the curves bend up and down
		a0.Parent, a1.Parent = holder, holder
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		if tx then
			b.Texture, b.TextureMode, b.TextureLength = tx, Enum.TextureMode.Stretch, 1
			b.TextureSpeed = if k.calm then 0 else 0.25
		end
		b.Width0, b.Width1 = h, h * 0.8
		b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = true, 1, 0, 10
		b.Color = ColorSequence.new(if i % 2 == 0 then c1 else c0, if i % 2 == 0 then c0 else c1)
		b.Transparency = NumberSequence.new(1)
		b.Parent = holder
		table.insert(beams, b)
	end
	local alpha, last = o.alpha or 0.45, 1
	add({ inst = holder, life = o.life, fin = o.fin or 1, fout = o.fout or 1, upd = function(it: any, e: number)
		local t = it.t * (if k.calm then 0.3 else 1)
		local tr = 1 - (1 - alpha) * e
		local fade = math.abs(tr - last) > 0.015
		if fade then
			last = tr
		end
		for i, b in beams do
			b.CurveSize0 = sin(t * 0.8 + i) * h * 0.35
			b.CurveSize1 = -sin(t * 0.6 + i * 1.7) * h * 0.35
			if fade then
				b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, tr),
					NumberSequenceKeypoint.new(0.75, tr), NumberSequenceKeypoint.new(1, 1) })
			end
		end
	end })
end

-- a soft stream of one particle kind for `dur` seconds out of a box (area, in U) at `at`
function R.emit(k: any, o: any)
	local make = KIND[o.kind or ""]
	local spec = if make then make(k, colorOf(k, o.c)) else nil
	if not spec then
		return
	end
	local box = o.area or { 1, 0.2, 1 }
	local p = part(Vector3.new(math.max(0.2, box[1] * k.U), math.max(0.2, box[2] * k.U), math.max(0.2, box[3] * k.U)), k.F * CFrame.new(local3(k, o.at)), WHITE)
	spec.shape = Enum.ParticleEmitterShape.Box
	spec.rate = (o.rate or 10) * (if k.calm then 0.5 else 1) * FXKit.DeviceScale
	local em = FXKit.emitter(p, spec) :: ParticleEmitter
	em.Enabled = true
	local dur = o.dur or 3
	add({ inst = p, life = dur + spec.life.Max + 0.2, fin = 0.01, fout = 0.01, upd = function(it: any)
		if em.Enabled and (it.t >= dur or stopFor > 0) then
			em.Enabled = false
		end
	end })
end

-- one burst of FXKit layers at `at`: impact, stars, embers, smoke, twinkles, confetti (c and c2), or one of KIND's
function R.burst(k: any, o: any)
	local n, speed, col = o.n or 20, o.speed or 24, colorOf(k, o.c)
	local list = {}
	for _, kind in o.kinds or { "stars" } do
		local l: any = nil
		if kind == "impact" then
			l = FXKit.recipe.impact(3 * k.s)
		elseif kind == "stars" then
			l = FXKit.recipe.stars(n, speed)
		elseif kind == "embers" then
			l = FXKit.recipe.embers(n, speed)
		elseif kind == "smoke" then
			l = FXKit.recipe.smoke(math.ceil(n / 4), 4 * k.s)
		elseif kind == "twinkles" then
			l = FXKit.recipe.twinkles(n)
		elseif kind == "confetti" then
			l = FXKit.recipe.confetti(n, col, colorOf(k, o.c2, GOLD), speed)
		elseif KIND[kind] then
			local spec = KIND[kind](k, col)
			if spec then
				spec.speed = NumberRange.new(speed * 0.4, speed)
				spec.drag = spec.drag or 2
				l = { n = n, spec = spec }
			end
		end
		if l then
			table.insert(list, l)
		end
	end
	local layers = FXKit.layers(table.unpack(list))
	if #layers == 0 or not folder then
		return
	end
	local b = FXKit.burst(folder, "Beat", layers)
	FXKit.play(b, k.F * CFrame.new(local3(k, o.at)), col, o.scale, k.calm, budget)
	add({ inst = b.part, life = 3.5, fin = 0.01, fout = 0.01 })
end

-- RevealStage pieces (they clean up after themselves, or at the stage's End)
function R.nova(k: any, o: any)
	k.stage.Nova(world(k, o.at), o.r or 18, colorOf(k, o.c))
end
function R.shock(k: any, o: any) -- up = a ring standing toward the camera
	local tilt = if o.up then CFrame.fromMatrix(Vector3.zero, k.F.XVector, k.toCam) else nil
	k.stage.Shockwave(world(k, o.at or { 0, 0.05, 0 }), colorOf(k, o.c), o.r or 12, o.secs or 0.8, tilt)
end
function R.starburst(k: any, o: any)
	k.stage.StarBurst(world(k, o.at), o.r or 10)
end
function R.godrays(k: any, o: any)
	k.stage.GodRays(world(k, o.at or { 0, 0.5, 0 }), -k.toCam, colorOf(k, o.c), o.secs or 3)
end
function R.implode(k: any, o: any)
	k.stage.Implode(world(k, o.at), o.r or 9, colorOf(k, o.c), o.secs or 1, k.toCam)
end
function R.summon(k: any, o: any)
	k.stage.Summon(world(k, o.at or { 0, 0.03, 0 }), o.r or 6, colorOf(k, o.c), o.secs or 3)
end
function R.nebula(k: any, o: any)
	k.stage.Nebula(world(k, o.at or { 0, 0.5, 0 }), k.toCam, o.r or 10, o.secs or 6)
end
function R.firering(k: any, o: any)
	k.stage.FireRing(world(k, o.at), (o.r or 1.2) * k.U, colorOf(k, o.c), o.secs or 2.5)
end
function R.zaps(k: any, o: any)
	local cs = {}
	for _, c in o.cs or { "R" } do
		table.insert(cs, colorOf(k, c))
	end
	k.stage.Zaps(world(k, o.at), o.r or 5, cs, o.n or 8)
end
function R.bolt(k: any, o: any)
	k.stage.Bolt(world(k, o.from), world(k, o.to), colorOf(k, o.c), o.w)
end
function R.rainbow(k: any, _o: any)
	k.stage.RainbowBeams(world(k, { 0, 0.5, 0 }), -k.toCam)
end
function R.fadebeams(k: any, o: any)
	k.stage.FadeBeams(o.secs or 1)
end
function R.comet(k: any, o: any)
	task.spawn(k.stage.Comet, world(k, o.p0), world(k, o.p1), world(k, o.p2), colorOf(k, o.c), o.secs or 1)
end
function R.fissures(k: any, o: any)
	k.stage.Fissures(k.F.Position, k.toCam, o.reach or 10)
end
local STAGED: { [string]: boolean } = { nova = true, shock = true, starburst = true, godrays = true, implode = true, summon = true, nebula = true,
	firering = true, zaps = true, bolt = true, rainbow = true, fadebeams = true, comet = true, fissures = true }

-- the rows ---------------------------------------------------------------------------------------------------------------
-- Cam = { { s, yaw, up, zoom, fov, roll, lift } }: s = seconds from the landing; yaw = degrees round from the reveal's
-- side view (keep 62 + yaw away from 0: the player stands there), up = degrees above, zoom = the framing (1 = the pet's
-- own shot), fov, roll in degrees, lift = pet heights the aim rises
local Rarity: { [string]: any } = {}
local Species: { [string]: any } = {}

-- Mythic (crown, armour, element): the element gathers round the pet and the landing crowns it
Rarity.Mythic = { Name = "Crowned in power", Build = 2.4,
	Cam = { { -2.4, -10, -8, 0.85, 50 }, { 0, 0, 6, 1, 46, 0, 0.05 }, { 5, 14, 12, 1.08, 44, 0, 0.05 } },
	Steps = {
		{ -2.4, "grade", { c = rgb(255, 215, 230), sat = 0.15, con = 0.12, bri = -0.04, secs = 1.6 } },
		{ -2.4, "sfx", { "Charge", v = 0.6, p = 0.75 } },
		{ -2.3, "implode", { at = { 0, 0.5, 0 }, r = 10, c = "R", secs = 2.2 } },
		{ -2.2, "emit", { kind = "ember", rate = 30, area = { 2.4, 0.2, 2.4 }, c = "A", dur = 2.2 } },
		{ -1.6, "ring", { r = 1.5, w = 0.06, at = { 0, 0.03, 0 }, c = "R", a = 0.15, grow = 1.5, r0 = 3.2, life = 4 } },
		{ -1, "zaps", { at = { 0, 0.5, 0 }, r = 5, n = 10, cs = { "R", "A" } } },
		{ 0, "sfx", { "LandingBoom", v = 0.8, p = 0.9 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 0.8 } },
		{ 0, "flash", { c = "R", a = 0.25 } },
		{ 0, "pieces", { shape = "diamond", n = 5, at = { 0, 1.15, 0 }, r = 0.38, size = 0.32, c = "G", grow = 0.45, stagger = 0.06, spin = 35, from = { 0, 0.6, 0 }, glint = true, life = 5.2 } },
		{ 0, "ring", { r = 0.45, w = 0.1, at = { 0, 1.1, 0 }, c = "G", a = 0.05, grow = 0.4, r0 = 0.1, life = 5.2 } },
		{ 0, "firering", { r = 1.3, c = "R", secs = 2.5 } },
		{ 0, "nova", { at = { 0, 0.5, -1.2 }, r = 16, c = "R" } },
		{ 0, "burst", { kinds = { "impact", "stars" }, n = 24, speed = 30, at = { 0, 0.6, 0 }, c = "R" } },
		{ 0.1, "light", { at = { 0, 1.2, 0.6 }, c = "R", b = 3, range = 4, life = 4.5 } },
		{ 0.15, "pose", { "hop" } },
		{ 1.2, "emit", { kind = "spark", rate = 14, at = { 0, 1.15, 0 }, area = { 0.6, 0.1, 0.6 }, c = "G", dur = 3.5 } },
	} }

-- Sacred (a thin gold halo): a shaft of light comes down, feathers drift, the halo settles and the ground is blessed
Rarity.Sacred = { Name = "Consecration", Build = 2.6,
	Cam = { { -2.6, 10, 55, 1.8, 50, 0, 0.3 }, { -0.2, 0, 18, 1.15, 46, 0, 0.1 }, { 5, -8, 12, 1, 44, 0, 0.05 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(255, 248, 230), sat = -0.1, con = -0.05, bri = 0.06, secs = 1.8 } },
		{ -2.6, "column", { w = 2.2, top = 70, c = "W", c2 = "G", grow = 1.2, down = true, alpha = 0.55, life = 7.5 } },
		{ -2.5, "sfx", { "WakeChime", v = 0.6, p = 0.8 } },
		{ -2.4, "emit", { kind = "feather", rate = 6, at = { 0, 2.4, 0 }, area = { 3, 0.2, 3 }, c = "W", dur = 5 } },
		{ -1.2, "ring", { r = 0.5, w = 0.06, at = { 0, 1.13, 0 }, c = "G", a = 0.02, y0 = 2.4, move = 1.2, life = 6.8 } },
		{ -1.2, "sfx", { "LandingChime", v = 0.5, p = 1.25 } },
		{ 0, "sfx", { "Fanfare", v = 0.7, p = 1.12 } },
		{ 0, "flash", { c = "W", a = 0.22 } },
		{ 0, "shock", { r = 14, secs = 0.9, c = "G" } },
		{ 0, "summon", { r = 6, c = "G", secs = 4 } },
		{ 0, "burst", { kinds = { "twinkles", "stars" }, n = 30, speed = 18, at = { 0, 0.7, 0 }, c = "G" } },
		{ 0.1, "light", { at = { 0, 1.4, 0.4 }, c = "W", b = 2.5, range = 5, life = 5 } },
		{ 0.2, "pose", { "perk" } },
		{ 0.8, "ring", { r = 1.6, w = 0.03, at = { 0, 0.03, 0 }, c = "G", a = 0.3, grow = 1.2, r0 = 0.4, life = 3 } },
	} }

-- Divine (a halo and wings of light): the halo lights, wings of light open from its back and beat, god rays fall
Rarity.Divine = { Name = "Wings of light", Build = 2.2,
	Cam = { { -2.2, 20, 6, 0.6, 40 }, { 0, 0, 10, 2, 50 }, { 5, -10, 14, 2.1, 52 } },
	Steps = {
		{ -2.2, "sfx", { "Charge", v = 0.55, p = 1.15 } },
		{ -2.2, "grade", { c = rgb(255, 226, 190), sat = 0.12, con = 0.08, bri = 0.03, secs = 1.5 } },
		{ -2, "ring", { r = 0.42, w = 0.07, at = { 0, 1.14, 0 }, rot = { -25, 0, 0 }, c = "G", a = 0.05, grow = 0.6, r0 = 0.05, life = 7 } },
		{ -1.8, "emit", { kind = "twinkle", rate = 16, at = { 0, 0.2, 0 }, area = { 2, 0.2, 2 }, c = "G", dur = 2.2 } },
		{ -0.6, "rays", { n = 7, mirror = true, at = { 0, 0.62, -0.25 }, a0 = 10, arc = 70, len = 2.1, w = 0.35, c = "W", c2 = "R", grow = 0.55, flap = 8, rate = 0.7, life = 6.6 } },
		{ -0.6, "sfx", { "WingCrystal", v = 0.5, p = 1.2 } },
		{ 0, "sfx", { "WingFlapBig", v = 0.7 } },
		{ 0, "sfx", { "RevealLegendary", v = 0.55, p = 1.12 } },
		{ 0, "flash", { c = "R", a = 0.2 } },
		{ 0, "godrays", { c = "R", secs = 4 } },
		{ 0, "burst", { kinds = { "stars", "twinkles" }, n = 36, speed = 26, at = { 0, 0.8, 0 }, c = "G" } },
		{ 0, "kick", { p = 0.6, secs = 0.5, c = "R" } },
		{ 0.1, "light", { at = { 0, 1, 0.5 }, c = "R", b = 3, range = 5, life = 5 } },
		{ 0.1, "pose", { "hop" } },
	} }

-- Celestial (star dots joined by lines, one orbiting star): the night falls, a constellation draws itself behind the
-- pet star by star, and at the landing its own star starts to orbit it
Rarity.Celestial = { Name = "Star chart", Build = 2.6,
	Cam = { { -2.6, -30, 28, 1.8, 54 }, { 0, 10, 18, 1.3, 50 }, { 5, 60, 12, 1.15, 48 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(190, 200, 255), sat = -0.15, con = 0.1, bri = -0.1, secs = 1.4 } },
		{ -2.6, "sfx", { "WakeChime", v = 0.4, p = 0.7 } },
		{ -2.4, "lines", { at = { 0, 0.95, -1 }, stars = { { -1.55, 0.05 }, { -0.95, 0.3 }, { -0.35, 0.42 }, { 0.25, 0.3 }, { 0.75, 0.55 }, { 1.45, 0.45 }, { 1.2, -0.05 } },
			links = { { 1, 2 }, { 2, 3 }, { 3, 4 }, { 4, 5 }, { 5, 6 }, { 6, 7 }, { 7, 4 } }, stagger = 0.3, c = "R", c2 = "W", sfx = "RingChime", life = 7.6 } },
		{ -0.3, "sfx", { "Charge", v = 0.4, p = 1.4 } },
		{ 0, "pieces", { n = 1, at = { 0, 0.6, 0 }, r = 1.25, size = 0.32, c = "W", spin = 70, tilt = 12, grow = 0.3, glint = true, light = true, trail = true, life = 6 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 1.4 } },
		{ 0, "sfx", { "PickupChime", v = 0.5, p = 1.2 } },
		{ 0, "flash", { c = "R", a = 0.18 } },
		{ 0, "starburst", { at = { 0, 0.6, 0 }, r = 10 } },
		{ 0, "shock", { r = 13, secs = 0.8, c = "R" } },
		{ 0, "emit", { kind = "twinkle", rate = 10, at = { 0, 1.4, -1 }, area = { 5, 2, 1 }, c = "W", dur = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- Eternal (an endless loop ring, turning): the world drains of colour and a clock face turns backwards behind the pet,
-- ticking; at the landing time snaps back, the colour floods in and two loop rings tumble round it
Rarity.Eternal = { Name = "Time loop", Build = 2.4,
	Cam = { { -2.4, 28, 8, 1, 70, -8 }, { 0, -10, 8, 1, 34, 6 }, { 5, -30, 10, 1.1, 40, 0 } },
	Steps = {
		{ -2.4, "grade", { c = rgb(255, 235, 235), sat = -0.75, con = 0.15, bri = -0.02, secs = 1.2 } },
		{ -2.4, "ring", { r = 1.3, w = 0.07, at = { 0, 0.75, -0.9 }, face = "cam", keep = 1.35, c = "R", a = 0.15, grow = 0.8, r0 = 0.2, life = 7.4 } },
		{ -2.3, "pieces", { shape = "diamond", n = 12, plane = "cam", at = { 0, 0.75, -0.9 }, keep = 1.35, r = 1.18, size = 0.14, c = "W", spin = -45, grow = 0.5, stagger = 0.04, life = 7.3 } },
		{ -2.2, "ring", { r = 1.05, w = 0.18, at = { 0, 0.75, -0.88 }, face = "cam", keep = 1.35, arc = 24, c = "R", a = 0.05, turn = { 0, 0, -220 }, life = 2.3 } },
		{ -2.4, "sfx", { "TimingTick", v = 0.32, p = 0.8 }, every = 0.5, times = 5 },
		{ -2.15, "sfx", { "TimingTick", v = 0.28, p = 0.65 }, every = 0.5, times = 4 },
		{ -0.2, "sfx", { "Whirl", v = 0.6, p = 0.7 } },
		{ 0, "grade", { c = rgb(255, 230, 232), sat = 0.25, con = 0.1, bri = 0.02, secs = 0.35 } },
		{ 0, "sfx", { "PowerUp", v = 0.7, p = 0.85 } },
		{ 0, "flash", { c = "R", a = 0.25 } },
		{ 0, "ring", { r = 1.2, w = 0.07, at = { 0, 0.55, 0 }, face = "cam", turn = { 0, 80, 0 }, c = "R", a = 0.05, grow = 0.5, r0 = 3, free = true, life = 5 } },
		{ 0, "ring", { r = 1.05, w = 0.07, at = { 0, 0.55, 0 }, rot = { 25, 0, 0 }, turn = { 0, 0, 60 }, c = "W", a = 0.1, grow = 0.5, r0 = 3, life = 5 } },
		{ 0, "shock", { at = { 0, 0.75, -0.9 }, r = 16, secs = 0.8, c = "R", up = true } },
		{ 0, "burst", { kinds = { "impact", "twinkles" }, n = 26, speed = 22, at = { 0, 0.6, 0 }, c = "R" } },
		{ 0.1, "pose", { "hop" } },
		{ 0.1, "light", { at = { 0, 0.8, 0.5 }, c = "R", b = 2.5, range = 5, life = 5 } },
	} }

-- Cosmic (a window to space, orbiting planets): a dark disc opens behind the pet full of stars, the void folds in and
-- two planets swing into orbit round it
Rarity.Cosmic = { Name = "Window to space", Build = 2.5,
	Cam = { { -2.5, 30, 10, 1.9, 55 }, { 0, 5, 6, 1.05, 44 }, { 5, -15, 8, 0.95, 42 } },
	Steps = {
		{ -2.5, "grade", { c = rgb(220, 200, 255), sat = 0.1, con = 0.15, bri = -0.12, secs = 1.5 } },
		{ -2.5, "sfx", { "Charge", v = 0.5, p = 0.6 } },
		{ -2.4, "ring", { r = 1.7, w = 99, at = { 0, 0.65, -1.35 }, face = "cam", keep = 1.8, c = "K", a = 0.12, grow = 1, r0 = 0.05, life = 7.5 } },
		{ -2.4, "ring", { r = 1.78, w = 0.1, at = { 0, 0.65, -1.33 }, face = "cam", keep = 1.8, c = "R", a = 0.05, grow = 1, r0 = 0.05, life = 7.5 } },
		{ -2.2, "emit", { kind = "twinkle", rate = 24, at = { 0, 0.65, -1.25 }, area = { 2.6, 2.6, 0.2 }, c = "W", dur = 6.5 } },
		{ -1.6, "nebula", { r = 8, secs = 6 } },
		{ -0.8, "implode", { at = { 0, 0.6, 0 }, r = 9, c = "R", secs = 0.9 } },
		{ 0, "sfx", { "GateShatter", v = 0.7, p = 0.8 } },
		{ 0, "pieces", { n = 2, at = { 0, 0.55, 0 }, r = 1.4, size = 0.42, cs = { "A", "S" }, spin = 48, tilt = 18, grow = 0.4, light = true, life = 6 } },
		{ 0, "ring", { r = 1.4, w = 0.02, at = { 0, 0.55, 0 }, rot = { 18, 0, 0 }, c = "W", a = 0.5, grow = 0.4, life = 6 } },
		{ 0, "nova", { at = { 0, 0.6, -1.3 }, r = 20, c = "R" } },
		{ 0, "flash", { c = "R", a = 0.25 } },
		{ 0.1, "pose", { "hop" } },
	} }

-- Supreme (a crown and two halos, pearl white and obsidian with thin rainbow edges)
Rarity.Supreme = { Name = "Crowned twice", Build = 2.4,
	Cam = { { -2.4, -20, -4, 1, 46 }, { 0, 10, 4, 1.1, 44 }, { 5, 45, 8, 1.15, 44 } },
	Steps = {
		{ -2.4, "grade", { c = rgb(245, 245, 255), sat = -0.4, con = 0.25, secs = 1.4 } },
		{ -2.4, "sfx", { "WakeChime", v = 0.5, p = 0.6 } },
		{ -2.2, "ring", { r = 0.55, w = 0.05, at = { 0, 1.15, 0 }, c = "W", a = 0.02, y0 = 2.4, move = 1.2, life = 7.5 } },
		{ -1.6, "ring", { r = 0.72, w = 0.05, at = { 0, 1.25, 0 }, rot = { -12, 0, 0 }, c = "K", a = 0.05, y0 = 2.6, move = 1.1, life = 7 } },
		{ -1.6, "ring", { r = 0.77, w = 0.02, at = { 0, 1.25, 0 }, rot = { -12, 0, 0 }, hue = 0.25, a = 0.1, y0 = 2.6, move = 1.1, life = 7 } },
		{ -1, "sfx", { "LandingChime", v = 0.5, p = 0.95 } },
		{ 0, "pieces", { shape = "diamond", n = 7, at = { 0, 1.04, 0 }, r = 0.4, size = 0.3, c = "G", grow = 0.45, stagger = 0.05, spin = 20, from = { 0, 0.8, 0 }, glint = true, life = 6 } },
		{ 0, "sfx", { "Fanfare", v = 0.75, p = 0.95 } },
		{ 0, "flash", { c = "W", a = 0.28 } },
		{ 0, "burst", { kinds = { "confetti" }, n = 40, speed = 30, at = { 0, 0.8, 0 }, c = "W", c2 = "G" } },
		{ 0, "rainbow", {} },
		{ 3.5, "fadebeams", { secs = 1.2 } },
		{ 0, "shock", { r = 14, secs = 0.9, c = "W" } },
		{ 0.1, "light", { at = { 0, 1.3, 0.5 }, c = "W", b = 3, range = 5, life = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- a Secret without its own row: Cosmic's window, in the Secret colour
Rarity.Secret = Rarity.Cosmic

-- Ascended (pearl white, pale blue): light climbs out of the ground, and three pairs of wings of light open behind it, the last on the landing
Rarity.Ascended = { Name = "Six wings", Build = 2.4,
	Cam = { { -2.4, 24, -6, 1.2, 48 }, { 0, 0, 8, 1.9, 50 }, { 5, -12, 12, 2, 50 } },
	Steps = {
		{ -2.4, "grade", { c = rgb(214, 230, 255), sat = -0.1, con = 0.08, bri = -0.05, secs = 1.4 } },
		{ -2.4, "sfx", { "ChoirSwell", v = 0.6 } },
		{ -2.3, "column", { w = 1.6, top = 60, c = "W", c2 = "R", grow = 1.4, alpha = 0.6, life = 7.2 } },
		{ -2.2, "emit", { kind = "twinkle", rate = 18, at = { 0, 0.1, 0 }, area = { 2.6, 0.2, 2.6 }, c = "R", dur = 6 } },
		{ -1.5, "rays", { n = 6, mirror = true, at = { 0, 0.6, -0.3 }, a0 = 52, arc = 30, len = 2.1, w = 0.3, c = "W", c2 = "R", grow = 0.5, flap = 4, rate = 0.4, life = 7.4 } },
		{ -1.5, "sfx", { "HarpGliss", v = 0.5, p = 0.9 } },
		{ -0.75, "rays", { n = 6, mirror = true, at = { 0, 0.6, -0.36 }, a0 = 4, arc = 32, len = 2.3, w = 0.3, c = "W", c2 = "R", grow = 0.5, flap = 4, rate = 0.4, life = 6.6 } },
		{ -0.75, "sfx", { "HarpGliss", v = 0.55, p = 1.05 } },
		{ 0, "rays", { n = 6, mirror = true, at = { 0, 0.6, -0.42 }, a0 = -46, arc = 32, len = 1.9, w = 0.3, c = "W", c2 = "R", grow = 0.5, flap = 4, rate = 0.4, life = 5.8 } },
		{ 0, "sfx", { "ChoirHit", v = 0.7 } },
		{ 0, "flash", { c = "R", a = 0.22 } },
		{ 0, "shock", { r = 14, secs = 0.9, c = "R" } },
		{ 0, "burst", { kinds = { "stars", "twinkles" }, n = 36, speed = 26, at = { 0, 0.8, 0 }, c = "W" } },
		{ 0.1, "light", { at = { 0, 1.2, 0.5 }, c = "W", b = 2.5, range = 5, life = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- Primordial (black, ember): everything goes dark, sparks strike round it, and the first fire stands up on the landing
Rarity.Primordial = { Name = "First fire", Build = 2.5,
	Cam = { { -2.5, -26, -4, 0.8, 44 }, { 0, 0, 6, 1.6, 52, 0, 0.1 }, { 5, 14, 10, 1.4, 48, 0, 0.05 } },
	Steps = {
		{ -2.5, "grade", { c = rgb(255, 214, 190), sat = -0.45, con = 0.2, bri = -0.2, secs = 1 } },
		{ -2.5, "sfx", { "CandleOut", v = 0.8, p = 0.8 } },
		{ -2, "sfx", { "HitMetal", v = 0.4, p = 1.4 }, every = 0.6, times = 3 },
		{ -2, "burst", { kinds = { "embers" }, n = 10, speed = 14, at = { 0, 0.3, 0.6 }, c = "R" }, every = 0.6, times = 3 },
		{ -1.8, "emit", { kind = "ember", rate = 26, at = { 0, 0.1, 0 }, area = { 2.6, 0.2, 2.6 }, c = "R", dur = 6 } },
		{ -0.6, "sfx", { "FlameCatch", v = 0.7 } },
		{ 0, "grade", { c = rgb(255, 226, 200), sat = 0.15, con = 0.15, bri = -0.02, secs = 0.3 } },
		{ 0, "column", { w = 2, top = 60, c = "G", c2 = "R", grow = 0.4, alpha = 0.4, life = 5.6 } },
		{ 0, "sfx", { "ForgeWhoomph", v = 0.8 } },
		{ 0, "flash", { c = "R", a = 0.25 } },
		{ 0, "firering", { r = 1.4, c = "R", secs = 3 } },
		{ 0, "burst", { kinds = { "impact", "embers", "smoke" }, n = 32, speed = 26, at = { 0, 0.5, 0 }, c = "R" } },
		{ 0, "kick", { p = 0.6, secs = 0.5, c = "R" } },
		{ 0.1, "light", { at = { 0, 0.9, 0.6 }, c = "R", b = 3.5, range = 5, life = 5 } },
		{ 0.1, "pose", { "hop" } },
	} }

-- the Secrets (docs/DAY17_SECTIONS_PETS_DESIGN.md, the twelve sections), each from its own look ---------------------------

-- 1 Sunrise Peacock (sunrise tail fan, cyan eye-spots): pre-dawn blue, then the sun-fan opens behind it
Species.SunrisePeacock = { Name = "Sunrise", Build = 2.6,
	Cam = { { -2.6, 15, -6, 1.3, 50, 0, -0.1 }, { 0, 0, 10, 2, 48, 0, 0.25 }, { 5, -12, 14, 2.05, 48, 0, 0.3 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(150, 160, 220), sat = -0.3, con = 0.05, bri = -0.15, secs = 0.8 } },
		{ -2.5, "sfx", { "WakeChime", v = 0.5, p = 0.65 } },
		{ -2.2, "emit", { kind = "twinkle", rate = 8, at = { 0, 1.6, -1.2 }, area = { 6, 2, 1 }, c = "W", dur = 2 } },
		{ -1.6, "grade", { c = rgb(255, 200, 150), sat = 0.1, con = 0.05, secs = 1.6 } },
		{ -1.6, "rays", { n = 13, at = { 0, 0.35, -0.3 }, a0 = 0, arc = 180, len = 2.4, w = 0.4, c = "P", c2 = "S", grow = 1.4, life = 7.6 } },
		{ -0.2, "pieces", { n = 9, plane = "cam", at = { 0, 0.35, -0.32 }, r = 2.25, a0 = 10, arc = 160, size = 0.3, c = "A", grow = 0.35, stagger = 0.04, glint = true, life = 5.9 } },
		{ -0.2, "sfx", { "WingFlapBig", v = 0.6, p = 0.9 } },
		{ 0, "sfx", { "Fanfare", v = 0.7, p = 0.95 } },
		{ 0, "flash", { c = "P", a = 0.25 } },
		{ 0, "godrays", { c = "P", secs = 4.5 } },
		{ 0, "burst", { kinds = { "feather", "stars" }, n = 24, speed = 24, at = { 0, 0.7, 0 }, c = "P" } },
		{ 0, "light", { at = { 0, 0.8, -0.6 }, c = "P", b = 3, range = 6, life = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- 2 Spectrum Glider (stained-glass wings, ribbon tail): glass panes fly in to a rose window that shatters into prisms
Species.SpectrumGlider = { Name = "Stained glass", Build = 2.4,
	Cam = { { -2.4, 50, 14, 1.6, 50, 10 }, { 0, 5, 6, 1.25, 46, -4 }, { 5, -25, 8, 1.2, 44, 0 } },
	Steps = {
		{ -2.4, "grade", { c = rgb(225, 215, 255), sat = 0.2, con = 0.1, bri = -0.05, secs = 1.4 } },
		{ -2.4, "sfx", { "WingCrystal", v = 0.5, p = 0.8 } },
		{ -2.3, "pieces", { shape = "pane", n = 8, plane = "cam", at = { 0, 0.65, -1 }, keep = 1.75, r = 1.3, size = 0.6, cs = { "P", "S", "A" }, a = 0.35, grow = 0.4, stagger = 0.18, fly = 2.5, spin = 12, sfx = "RingChime", v = 0.25, p = 1.1, life = 2.35, fout = 0.1 } },
		{ -2.3, "ring", { r = 1.7, w = 0.08, at = { 0, 0.65, -1 }, face = "cam", keep = 1.75, c = "W", a = 0.1, grow = 1.6, r0 = 0.1, life = 2.4, fout = 0.1 } },
		{ 0, "sfx", { "GateShatter", v = 0.75, p = 1.2 } },
		{ 0, "burst", { kinds = { "shard" }, n = 40, speed = 34, at = { 0, 0.65, -1 }, c = "P" } },
		{ 0, "burst", { kinds = { "shard" }, n = 30, speed = 30, at = { 0, 0.65, -1 }, c = "A" } },
		{ 0, "rainbow", {} },
		{ 3.8, "fadebeams", { secs = 1.2 } },
		{ 0, "flash", { c = "S", a = 0.2 } },
		{ 0, "emit", { kind = "twinkle", rate = 12, at = { 0, 0.8, 0 }, area = { 3, 2, 3 }, c = "A", dur = 4 } },
		{ 0.1, "pose", { "hop" } },
	} }

-- 3 Tesla Eel (three electric rings, storm-cloud collar): a thunderhead gathers, strikes walk in, the last one hits it
Species.TeslaEel = { Name = "Thunderhead", Build = 2.6,
	Cam = { { -2.6, 20, 4, 0.75, 52, 0, 0.1 }, { -0.05, 10, 6, 0.8, 50, 0, 0.1 }, { 0.25, 0, 8, 1.5, 48 }, { 5, -15, 10, 1.6, 48 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(170, 180, 230), sat = -0.35, con = 0.2, bri = -0.18, secs = 1 } },
		{ -2.6, "emit", { kind = "smoke", rate = 5, at = { 0, 2.2, -0.5 }, area = { 5, 0.6, 3 }, c = "S", dur = 6 } },
		{ -2.5, "sfx", { "Charge", v = 0.6, p = 0.55 } },
		{ -2.4, "ring", { r = 0.9, w = 0.05, at = { 0, 0.3, 0 }, rot = { 8, 0, 0 }, c = "A", a = 0.1, grow = 2.2, r0 = 2.8, life = 2.45, fout = 0.1 } },
		{ -2.2, "ring", { r = 0.9, w = 0.05, at = { 0, 0.55, 0 }, rot = { -10, 0, 0 }, c = "P", a = 0.1, grow = 2, r0 = 2.8, life = 2.25, fout = 0.1 } },
		{ -2, "ring", { r = 0.9, w = 0.05, at = { 0, 0.8, 0 }, rot = { 12, 0, 0 }, c = "A", a = 0.1, grow = 1.8, r0 = 2.8, life = 2.05, fout = 0.1 } },
		{ -1.8, "zaps", { at = { 0, 0.5, 0 }, r = 6, n = 8, cs = { "P", "A" } } },
		{ -1.2, "bolt", { from = { -2.5, 4, -2 }, to = { -1.6, 0, -1 }, c = "A" } },
		{ -1.15, "sfx", { "CloudHit", v = 0.5, p = 0.8 } },
		{ -0.6, "bolt", { from = { 2.2, 4, -1.5 }, to = { 1.4, 0, -0.6 }, c = "P" } },
		{ -0.55, "sfx", { "CloudHit", v = 0.55, p = 0.9 } },
		{ 0, "bolt", { from = { 0, 5, 0 }, to = { 0, 0.5, 0 }, c = "W", w = 3.2 } },
		{ 0, "sfx", { "LandingBoom", v = 0.8, p = 1.1 } },
		{ 0, "flash", { c = "A", a = 0.3 } },
		{ 0, "ring", { r = 0.9, w = 0.05, at = { 0, 0.3, 0 }, rot = { 8, 0, 0 }, turn = { 0, 140, 0 }, c = "A", a = 0.1, life = 5 } },
		{ 0, "ring", { r = 0.9, w = 0.05, at = { 0, 0.55, 0 }, rot = { -10, 0, 0 }, turn = { 0, -120, 0 }, c = "P", a = 0.1, life = 5 } },
		{ 0, "ring", { r = 0.9, w = 0.05, at = { 0, 0.8, 0 }, rot = { 12, 0, 0 }, turn = { 0, 160, 0 }, c = "A", a = 0.1, life = 5 } },
		{ 0, "nova", { at = { 0, 0.5, -1 }, r = 16, c = "A" } },
		{ 0, "burst", { kinds = { "impact", "embers" }, n = 30, speed = 36, at = { 0, 0.5, 0 }, c = "P" } },
		{ 0.1, "pose", { "hop" } },
		{ 0.3, "grade", { c = rgb(220, 235, 255), sat = 0.1, con = 0.15, secs = 0.8 } },
		{ 0.6, "bolt", { from = { -1.8, 4.5, -2.2 }, to = { -1.2, 0, -1.5 }, c = "A" } },
		{ 0.65, "sfx", { "CloudHit", v = 0.4, p = 1 } },
		{ 1.4, "hit", { p = 0.4, c = "A" } },
	} }

-- 4 Voyager Albatross (space-probe foil, solar-panel wings, dish): radar pings, a signal beam to space, a probe flies by
Species.VoyagerAlbatross = { Name = "Deep space signal", Build = 2.6,
	Cam = { { -2.6, -25, 35, 2, 50 }, { 0, 20, 15, 1.35, 46 }, { 5, 75, 10, 1.25, 46 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(200, 215, 255), sat = -0.1, con = 0.12, bri = -0.12, secs = 1.2 } },
		{ -2.6, "shock", { r = 10, secs = 1, c = "A" }, every = 0.65, times = 4 },
		{ -2.6, "sfx", { "TimingTick", v = 0.3, p = 1.8 }, every = 0.65, times = 4 },
		{ -2, "column", { w = 0.5, top = 80, c = "A", c2 = "W", grow = 0.8, alpha = 0.35, life = 3 } },
		{ -1, "comet", { p0 = { -8, 6, -6 }, p1 = { 0, 3, -3 }, p2 = { 8, 5, 2 }, c = "P", secs = 1.1 } },
		{ -1, "sfx", { "LaunchWhoosh", v = 0.5, p = 1.1 } },
		{ 0, "sfx", { "Fanfare", v = 0.65, p = 1.05 } },
		{ 0, "flash", { c = "A", a = 0.2 } },
		{ 0, "pieces", { shape = "pane", n = 4, at = { 0, 0.75, 0 }, r = 1.35, size = 0.5, c = "A", spin = 40, tilt = 10, grow = 0.4, glint = true, life = 6 } },
		{ 0, "ring", { r = 1.35, w = 0.02, at = { 0, 0.75, 0 }, rot = { 10, 0, 0 }, c = "W", a = 0.5, grow = 0.4, life = 6 } },
		{ 0, "starburst", { at = { 0, 0.6, 0 }, r = 10 } },
		{ 0.1, "light", { at = { 0, 0.9, 0.4 }, c = "A", b = 2.5, range = 5, life = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- 5 Selene Swan (crescent wings, gold crown mark, tide water ring): moonrise in silver, a tide ring, feathers
Species.SeleneSwan = { Name = "Moonrise", Build = 2.6,
	Cam = { { -2.6, -20, 2, 2, 46, 0, 0.15 }, { 0, -5, 4, 1.4, 44, 0, 0.1 }, { 5, 5, 5, 1.2, 42, 0, 0.05 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(190, 205, 255), sat = -0.4, con = 0.1, bri = -0.1, secs = 1.4 } },
		{ -2.6, "sfx", { "WakeChime", v = 0.5, p = 0.55 } },
		{ -2.4, "ring", { r = 1.5, w = 0.4, at = { 0, 1.1, -1.4 }, face = "cam", rot = { 0, 0, -30 }, arc = 200, c = "W", a = 0.08, y0 = -0.4, move = 2.4, free = true, life = 8 } },
		{ -2.4, "light", { at = { 0, 1.2, -1.2 }, c = "S", b = 1.5, range = 6, life = 7.5 } },
		{ -1.8, "ring", { r = 1.4, w = 0.05, at = { 0, 0.03, 0 }, c = "S", a = 0.2, grow = 1.8, r0 = 0.3, life = 6.5 } },
		{ -1.8, "emit", { kind = "bubble", rate = 10, at = { 0, 0.1, 0 }, area = { 2.8, 0.2, 2.8 }, c = "S", dur = 4 } },
		{ -0.8, "sfx", { "LandingChime", v = 0.4, p = 0.75 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 1.1 } },
		{ 0, "sfx", { "WingFlapBig", v = 0.5, p = 1.1 } },
		{ 0, "flash", { c = "S", a = 0.2 } },
		{ 0, "burst", { kinds = { "feather" }, n = 26, speed = 20, at = { 0, 0.7, 0 }, c = "P" } },
		{ 0, "shock", { r = 12, secs = 1, c = "S" } },
		{ 0, "ring", { r = 0.3, w = 0.05, at = { 0, 1.12, 0 }, c = "A", a = 0.05, grow = 0.4, r0 = 0.02, life = 6 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- 6 Nebula Dragon (a floating crown under a halo, star wings, cosmic heart): a royal nebula, three heartbeats, the
-- crown comes down; the camera swings from behind it to the front
Species.NebulaDragon = { Name = "Royal nebula", Build = 2.5,
	Cam = { { -2.5, 120, 14, 1.6, 50 }, { 0, 0, 10, 1.3, 48 }, { 5, -20, 8, 1.2, 46 } },
	Steps = {
		{ -2.5, "grade", { c = rgb(215, 190, 255), sat = 0.15, con = 0.15, bri = -0.15, secs = 1.4 } },
		{ -2.5, "nebula", { r = 12, secs = 8 } },
		{ -2.4, "sfx", { "Heartbeat", v = 0.5, p = 0.9 }, every = 0.8, times = 3 },
		{ -2.4, "flash", { c = "A", a = 0.1 }, every = 0.8, times = 3 },
		{ -2.4, "emit", { kind = "twinkle", rate = 16, at = { 0, 1, -0.6 }, area = { 4, 2, 2 }, c = "A", dur = 7 } },
		{ -1.4, "pieces", { shape = "diamond", n = 6, at = { 0, 1.15, 0 }, r = 0.45, size = 0.3, c = "S", from = { 0, 1.4, 0 }, grow = 1, spin = 18, glint = true, life = 7.5 } },
		{ -1.4, "ring", { r = 0.62, w = 0.05, at = { 0, 1.3, 0 }, c = "S", a = 0.05, y0 = 2.6, move = 1.2, life = 7.5 } },
		{ 0, "sfx", { "EventStart", v = 0.7, p = 0.8 } },
		{ 0, "starburst", { at = { 0, 0.6, 0 }, r = 14 } },
		{ 0, "nova", { at = { 0, 0.6, -1.4 }, r = 22, c = "A" } },
		{ 0, "flash", { c = "P", a = 0.25 } },
		{ 0, "light", { at = { 0, 0.6, 0.4 }, c = "A", b = 3, range = 6, life = 5.5 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.5, "emit", { kind = "spark", rate = 12, at = { 0, 1.15, 0 }, area = { 1, 0.1, 1 }, c = "S", dur = 4 } },
	} }

-- 7 Ember Wyrm (flame wings, lava belly): the ground rumbles and cracks, the heat pulls in and it erupts
Species.EmberWyrm = { Name = "Eruption", Build = 2.4,
	Cam = { { -2.4, 25, -4, 1.9, 52 }, { 0, 10, 2, 1.15, 46 }, { 5, -5, 5, 1.05, 44 } },
	Steps = {
		{ -2.4, "grade", { c = rgb(255, 190, 160), sat = 0.2, con = 0.2, bri = -0.08, secs = 1.2 } },
		{ -2.4, "emit", { kind = "ember", rate = 40, area = { 4, 0.2, 4 }, c = "S", dur = 6 } },
		{ -2.3, "sfx", { "LandingBoom", v = 0.35, p = 0.5 } },
		{ -2.2, "fissures", { reach = 10 } },
		{ -1.4, "sfx", { "LandingBoom", v = 0.45, p = 0.55 } },
		{ -1.4, "hit", { p = 0.25, c = "S" } },
		{ -1, "implode", { at = { 0, 0.4, 0 }, r = 10, c = "S", secs = 1 } },
		{ 0, "column", { w = 2.6, top = 60, c = "A", c2 = "S", grow = 0.35, alpha = 0.45, life = 2.2 } },
		{ 0, "firering", { r = 1.2, c = "S", secs = 3 } },
		{ 0, "nova", { at = { 0, 0.5, -1 }, r = 20, c = "S" } },
		{ 0, "burst", { kinds = { "embers", "smoke", "impact" }, n = 40, speed = 40, at = { 0, 0.4, 0 }, c = "S" } },
		{ 0, "sfx", { "LandingBoom", v = 0.8, p = 0.75 } },
		{ 0, "flash", { c = "S", a = 0.28 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.1, "light", { at = { 0, 0.4, 0.5 }, c = "S", b = 3.5, range = 6, life = 5 } },
		{ 0.3, "hit", { p = 0.8, c = "S" } },
	} }

-- 8 Aurora Stag (crystal antlers, aurora): curtains of aurora sway over falling snow, crystals rise round its hooves
Species.AuroraStag = { Name = "Aurora", Build = 2.6,
	Cam = { { -2.6, 15, 2, 0.8, 46, 0, -0.35 }, { 0, 0, 8, 1.2, 46, 0, 0.15 }, { 5, -12, 12, 1.4, 46, 0, 0.35 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(190, 230, 255), sat = -0.05, con = 0.1, bri = -0.12, secs = 1.5 } },
		{ -2.5, "aurora", { at = { 0, 2.2, -1.6 }, w = 7, h = 1.6, n = 4, c = "S", c2 = "A", life = 8 } },
		{ -2.4, "emit", { kind = "snow", rate = 12, at = { 0, 2.4, 0 }, area = { 5, 0.2, 5 }, c = "W", dur = 6.5 } },
		{ -2.4, "sfx", { "WingCrystal", v = 0.45, p = 0.7 } },
		{ -1.2, "pieces", { shape = "shard", n = 6, at = { 0, 0.02, 0 }, r = 1.3, size = 0.6, cs = { "P", "S" }, a = 0.15, grow = 0.5, stagger = 0.12, mat = "Glass", life = 7 } },
		{ -1.2, "sfx", { "WingCrystal", v = 0.5, p = 1 } },
		{ 0, "sfx", { "GateShatter", v = 0.6, p = 1.4 } },
		{ 0, "sfx", { "LandingChime", v = 0.55, p = 1.2 } },
		{ 0, "burst", { kinds = { "shard", "snow" }, n = 30, speed = 26, at = { 0, 1, 0 }, c = "S" } },
		{ 0, "flash", { c = "S", a = 0.2 } },
		{ 0, "shock", { r = 12, secs = 0.9, c = "S" } },
		{ 0.1, "light", { at = { 0, 1, 0.4 }, c = "S", b = 2.5, range = 5, life = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- 9 Saucer Squid (spinning saucer, green rim lights): a tractor beam from the sky lifts rings up past it, then its rim
-- lights start to spin
Species.SaucerSquid = { Name = "Abduction", Build = 2.6,
	Cam = { { -2.6, 10, -12, 1.4, 56, 0, 0.3 }, { 0, 0, -6, 1.2, 50, 0, 0.2 }, { 5, 20, 2, 1.15, 46, 0, 0.1 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(190, 255, 215), sat = 0.1, con = 0.15, bri = -0.12, secs = 1.2 } },
		{ -2.6, "sfx", { "Charge", v = 0.55, p = 0.55 } },
		{ -2.5, "column", { w = 3.4, top = 70, c = "S", c2 = "W", grow = 0.6, down = true, alpha = 0.6, life = 7.5 } },
		{ -2.2, "ring", { r = 1.1, w = 0.06, at = { 0, 0.05, 0 }, c = "S", a = 0.1, rise = 2.5, fin = 0.15, fout = 0.4, life = 1.2 }, every = 0.45, times = 5 },
		{ -2.2, "emit", { kind = "spark", rate = 18, at = { 0, 0.1, 0 }, area = { 2, 0.2, 2 }, c = "S", dur = 2.4 } },
		{ -1, "sfx", { "Whirl", v = 0.4, p = 1.4 } },
		{ 0, "sfx", { "PowerUp", v = 0.7, p = 0.7 } },
		{ 0, "sfx", { "BannerSlam", v = 0.5, p = 1 } },
		{ 0, "pieces", { n = 8, at = { 0, 1.05, 0 }, r = 0.75, size = 0.18, cs = { "S", "W" }, spin = 120, grow = 0.4, light = true, life = 6 } },
		{ 0, "ring", { r = 0.8, w = 0.08, at = { 0, 1, 0 }, c = "P", a = 0.2, grow = 0.4, r0 = 0.1, life = 6 } },
		{ 0, "flash", { c = "S", a = 0.25 } },
		{ 0, "nova", { at = { 0, 0.6, -1 }, r = 18, c = "S" } },
		{ 0, "burst", { kinds = { "stars", "twinkles" }, n = 26, speed = 24, at = { 0, 0.6, 0 }, c = "S" } },
		{ 0.1, "pose", { "hop" } },
	} }

-- 10 Void Kitsune (nine tails with ultraviolet flame tips, a black orb with a gold ring): nine foxfires light one by
-- one on a fan behind it, the orb swallows the light, and at the landing the foxfires burst out into an orbit
Species.VoidKitsune = { Name = "Nine foxfires", Build = 2.6,
	Cam = { { -2.6, 80, 4, 1.45, 48 }, { -0.3, 0, 6, 1.25, 46 }, { 5, -25, 7, 1.15, 44 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(205, 185, 255), con = 0.2, bri = -0.16, secs = 1.4 } },
		{ -2.5, "pieces", { n = 9, plane = "cam", at = { 0, 0.55, -0.4 }, r = 1.5, a0 = 15, arc = 150, size = 0.26, c = "S", stagger = 0.24, grow = 0.25, glint = true, sfx = "RingChime", v = 0.25, p = 0.9, rise = 0.06, life = 2.55, fout = 0.1 } },
		{ -1, "ring", { r = 0.35, w = 99, at = { 0, 0.6, -0.6 }, face = "cam", c = "K", a = 0.05, grow = 0.6, r0 = 0.05, free = true, life = 1.05, fout = 0.1 } },
		{ -1, "ring", { r = 0.42, w = 0.06, at = { 0, 0.6, -0.58 }, face = "cam", c = "A", a = 0.05, grow = 0.6, r0 = 0.05, free = true, life = 1.05, fout = 0.1 } },
		{ -1, "implode", { at = { 0, 0.6, 0 }, r = 8, c = "S", secs = 1 } },
		{ -1, "sfx", { "Charge", v = 0.5, p = 0.8 } },
		{ 0, "nova", { at = { 0, 0.6, -0.6 }, r = 20, c = "S" } },
		{ 0, "pieces", { n = 9, at = { 0, 0.55, 0 }, r = 1.3, size = 0.26, c = "S", spin = 55, fly = 0.1, grow = 0.4, glint = true, light = true, life = 6 } },
		{ 0, "sfx", { "RevealSecret", v = 0.5, p = 1.2 } },
		{ 0, "sfx", { "Whirl", v = 0.5, p = 1.1 } },
		{ 0, "flash", { c = "S", a = 0.25 } },
		{ 0.1, "pose", { "hop" } },
	} }

-- 11 Marble Cerberus (three heads, azure lightning manes, gold collars): marble columns rise, and one strike falls on
-- each head with a cut to a new angle; the third lands with the number
Species.MarbleCerberus = { Name = "Three thunders", Build = 2.6,
	Cam = { { -2.6, 20, 12, 1.6, 48 }, { -1.45, 20, 12, 1.6, 48 }, { -1.4, -25, 6, 1, 46 }, { -0.75, -25, 6, 1, 46 }, { -0.7, 45, 6, 1, 46 },
		{ -0.05, 45, 6, 1, 46 }, { 0, 0, 8, 1.35, 46 }, { 5, -10, 10, 1.4, 46 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(215, 225, 255), sat = -0.2, con = 0.2, bri = -0.1, secs = 1.2 } },
		{ -2.5, "pieces", { shape = "column", n = 6, at = { 0, 0, 0 }, r = 1.6, a0 = 20, arc = 140, size = 0.35, h = 1.3, c = "P", a = 0, grow = 1.2, stagger = 0.1, mat = "Marble", life = 8 } },
		{ -2.5, "sfx", { "LandingBoom", v = 0.3, p = 0.6 } },
		{ -1.4, "bolt", { from = { -0.6, 5, -0.6 }, to = { -0.3, 0.9, 0 }, c = "S" } },
		{ -1.4, "sfx", { "CloudHit", v = 0.6, p = 0.9 } },
		{ -1.4, "flash", { c = "S", a = 0.15 } },
		{ -1.4, "hit", { p = 0.35, c = "S" } },
		{ -0.7, "bolt", { from = { 0.6, 5, -0.6 }, to = { 0.3, 0.9, 0 }, c = "S" } },
		{ -0.7, "sfx", { "CloudHit", v = 0.65, p = 1 } },
		{ -0.7, "flash", { c = "S", a = 0.15 } },
		{ -0.7, "hit", { p = 0.45, c = "S" } },
		{ 0, "bolt", { from = { 0, 5.5, -0.3 }, to = { 0, 1, 0 }, c = "W", w = 3 } },
		{ 0, "sfx", { "LandingBoom", v = 0.8, p = 1 } },
		{ 0, "sfx", { "Fanfare", v = 0.7, p = 0.9 } },
		{ 0, "flash", { c = "S", a = 0.3 } },
		{ 0, "zaps", { at = { 0, 0.8, 0 }, r = 4, n = 12, cs = { "S", "W" } } },
		{ 0, "shock", { r = 15, secs = 0.9, c = "S" } },
		{ 0, "burst", { kinds = { "impact", "embers" }, n = 30, speed = 32, at = { 0, 0.8, 0 }, c = "S" } },
		{ 0.1, "light", { at = { 0, 1, 0.5 }, c = "A", b = 2.5, range = 5, life = 5 } },
		{ 0.1, "pose", { "hop" } },
	} }

-- 12 Zenith Giraffe (star constellations up the neck, a star ring round the head): stars climb its neck, starlight
-- falls from the zenith and a ring of stars turns round its head; the camera climbs the neck
Species.ZenithGiraffe = { Name = "Zenith", Build = 2.6,
	Cam = { { -2.6, 10, 0, 0.7, 48, 0, -0.3 }, { 0, 0, 12, 1.15, 46, 0, 0.2 }, { 5, -12, 18, 1.3, 46, 0, 0.3 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(200, 210, 255), sat = -0.1, con = 0.1, bri = -0.12, secs = 1.4 } },
		{ -2.5, "lines", { at = { 0, 0, -0.15 }, stars = { { -0.35, 0.3 }, { -0.2, 0.48 }, { 0, 0.64 }, { 0.15, 0.8 }, { 0.28, 0.95 }, { 0.5, 1.05 } },
			links = { { 1, 2 }, { 2, 3 }, { 3, 4 }, { 4, 5 }, { 5, 6 } }, stagger = 0.25, c = "A", c2 = "W", sfx = "PickupChime", v = 0.25, p = 1, life = 7.6 } },
		{ -1, "column", { w = 1.6, top = 90, c = "A", c2 = "W", grow = 0.9, down = true, alpha = 0.5, life = 6.5 } },
		{ -1, "sfx", { "WakeChime", v = 0.5, p = 1.3 } },
		{ 0, "pieces", { n = 8, at = { 0, 1.08, 0 }, r = 0.5, size = 0.16, c = "A", spin = 60, grow = 0.4, stagger = 0.04, glint = true, life = 6 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 1.2 } },
		{ 0, "sfx", { "Fanfare", v = 0.6, p = 1.1 } },
		{ 0, "starburst", { at = { 0, 1, 0 }, r = 10 } },
		{ 0, "flash", { c = "A", a = 0.2 } },
		{ 0, "shock", { at = { 0, 1.08, 0 }, r = 10, secs = 0.8, c = "A" } },
		{ 0.1, "light", { at = { 0, 1.1, 0.4 }, c = "A", b = 2.5, range = 5, life = 5 } },
		{ 0.1, "pose", { "perk" } },
	} }

-- sections 13 to 16 (Day 18): above Eternal every pet has a row of its own, so each of these sections brings three,
-- its Cosmic, its Supreme and its Secret, each from its own look and its section's theme. (The player stands 1.5 to
-- 1.75 U from the pet, on its left in the picture and a little nearer the camera: nothing in these rows orbits through
-- that spot, and what comes in from the left passes behind or above it.) ------------------------------------------------

-- 13 Paradox Ptero (Cosmic; wing skins that are windows to the stars, two planets): a star falls behind it and hits;
-- time stalls and the star un-falls, and the camera, which had been circling, rewinds with it. Then the sky cracks, a
-- window to the stars opens either side of it and its two planets orbit opposite ways
Species.ParadoxPtero = { Name = "Paradox", Build = 2.6,
	Cam = { { -2.6, -8, 12, 1.7, 50 }, { -0.4, 40, 16, 1.6, 50 }, { -0.05, -6, 8, 1.3, 58 }, { 0.35, -4, 8, 1.3, 46 }, { 5, 6, 10, 1.25, 44 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(255, 196, 150), sat = -0.05, con = 0.15, bri = -0.12, secs = 1.2 } },
		{ -2.6, "sfx", { "WakeChime", v = 0.45, p = 0.6 } },
		{ -2.45, "comet", { p0 = { -5, 5, -4 }, p1 = { -1.5, 3.6, -3.4 }, p2 = { 2, 0.2, -2.4 }, c = "P", secs = 1.05 } },
		{ -2.45, "sfx", { "DiveWhoosh", v = 0.5, p = 1.1 } },
		{ -1.4, "burst", { kinds = { "impact", "embers", "smoke" }, n = 20, speed = 30, at = { 2, 0.2, -2.4 }, c = "P" } },
		{ -1.4, "sfx", { "LandingBoom", v = 0.6, p = 0.7 } },
		{ -1.4, "hit", { p = 0.4, c = "P" } },
		{ -1.4, "light", { at = { 2, 0.4, -2.2 }, c = "P", b = 3, range = 4, life = 1.3, fout = 1 } },
		{ -1.3, "grade", { c = rgb(190, 170, 255), sat = -0.2, con = 0.2, bri = -0.16, secs = 0.8 } },
		{ -1.15, "sfx", { "TimingTick", v = 0.3, p = 1 } },
		{ -0.9, "sfx", { "TimingTick", v = 0.3, p = 0.85 } },
		{ -0.55, "sfx", { "TimingTick", v = 0.3, p = 0.7 } },
		{ -0.4, "sfx", { "Whirl", v = 0.6, p = 1.7 } },
		{ -0.4, "comet", { p0 = { 2, 0.2, -2.4 }, p1 = { -1.5, 3.6, -3.4 }, p2 = { -5, 5, -4 }, c = "P", secs = 0.4 } },
		{ 0, "fissures", { reach = 13 } },
		{ 0, "sfx", { "CloudShatter", v = 0.7, p = 0.75 } },
		{ 0, "sfx", { "EventStart", v = 0.6, p = 1.1 } },
		{ 0, "flash", { c = "A", a = 0.22 } },
		{ 0, "ring", { r = 0.72, w = 99, at = { -1.3, 0.85, -1.2 }, face = "cam", free = true, c = "K", a = 0.08, grow = 0.6, r0 = 0.05, life = 5.8 } },
		{ 0, "ring", { r = 0.78, w = 0.07, at = { -1.3, 0.85, -1.18 }, face = "cam", free = true, c = "A", a = 0.05, grow = 0.6, r0 = 0.05, life = 5.8 } },
		{ 0, "ring", { r = 0.72, w = 99, at = { 1.3, 0.85, -1.2 }, face = "cam", free = true, c = "K", a = 0.08, grow = 0.6, r0 = 0.05, life = 5.8 } },
		{ 0, "ring", { r = 0.78, w = 0.07, at = { 1.3, 0.85, -1.18 }, face = "cam", free = true, c = "P", a = 0.05, grow = 0.6, r0 = 0.05, life = 5.8 } },
		{ 0, "pieces", { n = 1, at = { 0, 0.92, 0 }, r = 1.1, size = 0.3, c = "A", spin = 62, tilt = 10, grow = 0.4, light = true, trail = true, life = 5.8 } },
		{ 0, "pieces", { n = 1, at = { 0, 0.22, 0 }, r = 0.85, a0 = 180, size = 0.24, c = "S", spin = -50, tilt = -8, grow = 0.4, trail = true, life = 5.8 } },
		{ 0, "burst", { kinds = { "twinkles", "stars" }, n = 22, speed = 22, at = { 0, 0.7, 0 }, c = "A" } },
		{ 0.1, "emit", { kind = "twinkle", rate = 22, at = { 0, 0.85, -1.1 }, area = { 4.2, 1.3, 0.2 }, c = "W", dur = 5 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.1, "light", { at = { 0, 0.9, 0.5 }, c = "A", b = 2.5, range = 4, life = 5 } },
		{ 0.3, "grade", { c = rgb(255, 216, 184), sat = 0.12, con = 0.1, secs = 0.8 } },
	} }

-- 13 Epoch Mammoth (Supreme; obsidian, gold tusks like clock hands, a clock tower on its back): seen from straight
-- above it is the hub of a sundial, with twelve hour stones, a gold hand sweeping round and the ticks quickening, while
-- the camera turns over it like a second hand. Then the camera drops to its feet as a brass ring slams down round
-- them and the hour strikes: the stones turn to gold
Species.EpochMammoth = { Name = "The twelfth hour", Build = 2.6,
	Cam = { { -2.6, 96, 74, 1.3, 46 }, { -0.75, 24, 70, 1.25, 46 }, { 0, 6, 3, 1.3, 50, 0, 0.05 }, { 5, -8, 8, 1.4, 46, 0, 0.1 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(255, 214, 170), sat = -0.15, con = 0.18, bri = -0.1, secs = 1.2 } },
		{ -2.6, "sfx", { "LandingChime", v = 0.4, p = 0.5 } },
		{ -2.5, "pieces", { n = 12, at = { 0, 0.05, 0 }, r = 1.28, a0 = 15, size = 0.22, c = "A", grow = 0.3, stagger = 0.04, glint = true, life = 2.48, fout = 0.1 } },
		{ -2.5, "ring", { r = 1.4, w = 0.05, at = { 0, 0.03, 0 }, c = "S", a = 0.2, grow = 1.6, r0 = 0.3, life = 8.3 } },
		{ -2.4, "ring", { r = 1.25, w = 1.05, h = 0.03, at = { 0, 0.035, 0 }, arc = 8, rot = { 0, 100, 0 }, turn = { 0, -150, 0 }, c = "S", a = 0.15, life = 2.4, fout = 0.15 } },
		{ -2.4, "emit", { kind = "ember", rate = 10, at = { 0, 0.05, 0 }, area = { 2.8, 0.1, 2.8 }, c = "S", dur = 7 } },
		{ -2.3, "sfx", { "TimingTick", v = 0.3, p = 0.8, rise = 0.03 }, every = 0.4, times = 4 },
		{ -0.8, "sfx", { "TimingTick", v = 0.32, p = 0.95, rise = 0.05 }, every = 0.2, times = 4 },
		{ -0.32, "ring", { r = 1.42, w = 0.16, h = 0.12, at = { 0, 0.05, 0 }, y0 = 3.2, move = 0.32, c = "S", a = 0.05, fin = 0.1, life = 6.1 } },
		{ 0, "pieces", { n = 12, at = { 0, 0.05, 0 }, r = 1.28, a0 = 15, size = 0.3, c = "S", grow = 0.3, glint = true, light = true, life = 5.8 } },
		{ 0, "sfx", { "LandingBoom", v = 0.85, p = 0.6 } },
		{ 0, "sfx", { "LandingChime", v = 0.7, p = 0.45 } },
		{ 0, "hit", { p = 0.8, c = "S" } },
		{ 0, "flash", { c = "S", a = 0.25 } },
		{ 0, "shock", { r = 17, secs = 1, c = "S" } },
		{ 0, "burst", { kinds = { "smoke", "embers" }, n = 30, speed = 26, at = { 0, 0.1, 0 }, c = "S" } },
		{ 0, "ring", { r = 1.52, w = 0.03, at = { 0, 0.05, 0 }, hue = 0.3, a = 0.15, grow = 0.8, r0 = 0.5, life = 5.8 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.25, "grade", { c = rgb(255, 232, 200), sat = 0.1, con = 0.12, secs = 0.9 } },
	} }

-- 13 Relic Plesio (Secret; an hourglass whose sand falls upward): a great hourglass of light stands behind it and its
-- sand runs up, out of the lower bulb into the upper, while the whole picture turns over once as an hourglass is
-- turned. It comes upright as the number lands, and the sand pours back down. (The bulbs are rings of radius 0.8 U,
-- one on the other: `keep` puts their middles 0.8 and 2.4 U up and the waist 1.6, whatever the pet's height.)
Species.RelicPlesio = { Name = "Sand falls up", Build = 2.6,
	Cam = { { -2.6, 6, 3, 1.95, 48, 0, 0.6 }, { 0, 0, 4, 1.9, 46, 360, 0.6 }, { 5, -8, 6, 1.85, 46, 360, 0.55 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(200, 240, 235), sat = -0.1, con = 0.12, bri = -0.12, secs = 1.2 } },
		{ -2.6, "sfx", { "WakeChime", v = 0.5, p = 0.75 } },
		{ -2.6, "ring", { r = 0.8, w = 0.05, at = { 0, 0, -1.2 }, face = "cam", keep = 0.941, c = "P", a = 0.1, grow = 1.2, r0 = 0.1, life = 8.4 } },
		{ -2.6, "ring", { r = 0.8, w = 0.05, at = { 0, 0, -1.2 }, face = "cam", keep = 2.824, c = "P", a = 0.1, grow = 1.2, r0 = 0.1, life = 8.4 } },
		{ -2.5, "ring", { r = 0.1, r0 = 0.72, w = 99, at = { 0, 0, -1.24 }, face = "cam", keep = 0.941, c = "S", a = 0.15, grow = 5, fin = 0.3, life = 2.49, fout = 0.08 } },
		{ -2.5, "ring", { r = 0.72, r0 = 0.1, w = 99, at = { 0, 0, -1.24 }, face = "cam", keep = 2.824, c = "S", a = 0.15, grow = 5, fin = 0.3, life = 2.49, fout = 0.08 } },
		{ -2.5, "emit", { kind = "ember", rate = 30, at = { 0, 0.5, -1.1 }, area = { 0.9, 0.8, 0.2 }, c = "S", dur = 2.45 } },
		{ -2.4, "rays", { n = 1, at = { 0, 0, -1.22 }, a0 = 90, len = 3.2, w = 0.1, c = "S", c2 = "W", tex = "beamSoft", grow = 1.6, alpha = 0.3, life = 8.2 } },
		{ -2.4, "sfx", { "Whirl", v = 0.35, p = 0.6 } },
		{ -1.3, "sfx", { "DiveWhoosh", v = 0.4, p = 0.8 } },
		{ 0, "ring", { r = 0.72, r0 = 0.1, w = 99, at = { 0, 0, -1.24 }, face = "cam", keep = 0.941, c = "S", a = 0.15, grow = 7, life = 5.8 } },
		{ 0, "ring", { r = 0.1, r0 = 0.72, w = 99, at = { 0, 0, -1.24 }, face = "cam", keep = 2.824, c = "S", a = 0.15, grow = 7, life = 5.8 } },
		{ 0, "ring", { r = 2.6, r0 = 0.2, w = 0.05, at = { 0, 0, -1.15 }, face = "cam", keep = 1.882, c = "A", a = 0.3, grow = 1.6, life = 0.9, fout = 0.5 } },
		{ 0, "emit", { kind = "sand", rate = 34, at = { 0, 1.6, -1.1 }, area = { 0.9, 0.8, 0.2 }, c = "S", dur = 4.2 } },
		{ 0, "sfx", { "OverdriveStart", v = 0.65, p = 1.1 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 0.9 } },
		{ 0, "flash", { c = "P", a = 0.22 } },
		{ 0, "kick", { p = 0.5, secs = 0.5, c = "P" } },
		{ 0, "burst", { kinds = { "twinkles" }, n = 30, at = { 0, 1.1, -1 }, c = "S" } },
		{ 0.1, "pose", { "perk" } },
		{ 0.1, "light", { at = { 0, 1, 0.5 }, c = "S", b = 2.5, range = 5, life = 5 } },
		{ 0.2, "grade", { c = rgb(225, 250, 240), sat = 0.12, con = 0.08, secs = 0.8 } },
	} }

-- 14 Leafsail Ant (Cosmic; a leaf that is a window to the stars, a seed-planet): the camera looks up into the canopy,
-- where a seed-world is coming down through the falling leaves, and tilts down with it to the ant, which takes it on
-- its leaf and holds it up: the world's ring jumps, the leaves fly and a moon starts round it
Species.LeafsailAnt = { Name = "Fifty times its weight", Build = 2.6,
	Cam = { { -2.6, 14, -22, 1.45, 52, 0, 2.9 }, { 0, 2, 3, 1.4, 48, 0, 0.4 }, { 5, -10, 8, 1.4, 46, 0, 0.4 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(170, 235, 190), sat = 0.05, con = 0.15, bri = -0.14, secs = 1.2 } },
		{ -2.6, "sfx", { "Charge", v = 0.5, p = 0.5 } },
		{ -2.6, "pieces", { n = 1, r = 0, at = { 0, 1.36, 0 }, from = { 0, 2.6, 0 }, size = 1.3, c = "A", grow = 2.6, light = true, life = 8.4 } },
		{ -2.6, "ring", { r = 1, r0 = 0.08, w = 0.09, at = { 0, 1.36, 0 }, y0 = 3.96, move = 2.6, grow = 2.6, rot = { 16, 0, 10 }, turn = { 0, 50, 0 }, c = "S", a = 0.15, life = 8.4 } },
		{ -2.5, "emit", { kind = "petal", rate = 9, at = { 0, 2.6, -0.4 }, area = { 5, 0.2, 3 }, c = "S", dur = 6.5 } },
		{ -2.4, "ring", { r = 1.5, r0 = 0.3, w = 99, at = { 0, 0.02, 0 }, c = "K", a = 0.6, grow = 4.8, fin = 0.6, life = 8.2 } },
		{ -1.2, "sfx", { "DiveWhoosh", v = 0.35, p = 0.6 } },
		{ 0, "sfx", { "LandingBoom", v = 0.8, p = 0.8 } },
		{ 0, "sfx", { "BodyThud", v = 0.6, p = 0.8 } },
		{ 0, "sfx", { "PickupChime", v = 0.5, p = 0.8 } },
		{ 0, "hit", { p = 0.7, c = "S" } },
		{ 0, "flash", { c = "S", a = 0.22 } },
		{ 0, "ring", { r = 2.4, r0 = 1, w = 0.06, at = { 0, 1.36, 0 }, rot = { 16, 0, 10 }, c = "A", a = 0.25, grow = 1.4, life = 0.9, fout = 0.5 } },
		{ 0, "burst", { kinds = { "petal" }, n = 36, speed = 22, at = { 0, 0.2, 0 }, c = "S" } },
		{ 0, "pieces", { n = 1, at = { 0, 1.36, 0 }, r = 1.25, size = 0.2, c = "W", spin = 90, tilt = 16, grow = 0.3, glint = true, trail = true, life = 5.8 } },
		{ 0.1, "emit", { kind = "twinkle", rate = 14, at = { 0, 1.36, 0 }, area = { 2.4, 1.4, 2.4 }, c = "W", dur = 5 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.1, "light", { at = { 0, 0.9, 0.6 }, c = "A", b = 2.5, range = 5, life = 5 } },
		{ 0.3, "grade", { c = rgb(215, 255, 210), sat = 0.15, con = 0.1, secs = 0.9 } },
	} }

-- 14 Crown Quetzal (Supreme; pearl, an emerald crest and long tail streamers, a gold crown): a tree of light grows
-- behind it, trunk and then boughs, shedding leaves, while the lens opens from long to wide and low so that the tree
-- towers over it. Its crown bursts into leaf, and a ring of lantern-fruits lights in the canopy and turns
Species.CrownQuetzal = { Name = "Crown of the World Tree", Build = 2.6,
	Cam = { { -2.6, 10, 2, 1.7, 36, 0, 0.3 }, { 0, 0, -9, 1.7, 72, 0, 0.5 }, { 5, -8, -5, 1.65, 64, 0, 0.5 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(160, 235, 205), sat = 0.05, con = 0.15, bri = -0.15, secs = 1.2 } },
		{ -2.6, "sfx", { "WingCrystal", v = 0.5, p = 0.6 } },
		{ -2.5, "rays", { n = 1, at = { 0, 0, -0.8 }, a0 = 90, len = 2.6, w = 0.42, c = "A", c2 = "S", tex = "beamSoft", grow = 1.1, alpha = 0.25, life = 8.3 } },
		{ -2.4, "emit", { kind = "twinkle", rate = 8, at = { 0, 1, -0.6 }, area = { 5, 2, 1.5 }, c = "A", dur = 2.4 } },
		{ -1.7, "rays", { n = 5, at = { 0, 1.25, -0.8 }, a0 = 22, arc = 136, len = 2.1, w = 0.3, c = "A", c2 = "S", grow = 1.2, flap = 3, rate = 0.25, alpha = 0.2, life = 7.5 } },
		{ -1.7, "sfx", { "Charge", v = 0.45, p = 0.9 } },
		{ -1.4, "emit", { kind = "petal", rate = 14, at = { 0, 1.9, -0.7 }, area = { 4.4, 0.7, 1.2 }, c = "S", dur = 6 } },
		{ 0, "pieces", { n = 7, at = { 0, 1.7, -0.3 }, r = 1.45, size = 0.24, c = "A", spin = 18, tilt = 10, grow = 0.35, stagger = 0.05, glint = true, light = true, life = 5.8 } },
		{ 0, "ring", { r = 1.45, w = 0.03, at = { 0, 1.7, -0.3 }, rot = { 10, 0, 0 }, hue = 0.3, a = 0.2, grow = 0.8, r0 = 0.2, life = 5.8 } },
		{ 0, "burst", { kinds = { "petal" }, n = 40, speed = 20, at = { 0, 1.7, -0.5 }, c = "S" } },
		{ 0, "burst", { kinds = { "twinkles" }, n = 24, at = { 0, 1.7, -0.5 }, c = "A" } },
		{ 0, "sfx", { "Fanfare", v = 0.7, p = 1.06 } },
		{ 0, "sfx", { "WingFlapBig", v = 0.6, p = 0.85 } },
		{ 0, "flash", { c = "S", a = 0.22 } },
		{ 0, "kick", { p = 0.5, secs = 0.5, c = "A" } },
		{ 0.1, "pose", { "perk" } },
		{ 0.2, "grade", { c = rgb(215, 255, 225), sat = 0.15, con = 0.08, secs = 0.9 } },
	} }

-- 14 Runetail Squirrel (Secret; a tail that burns like a green comet full of runes, an acorn that is a tiny world): a
-- rune circle opens under it and the camera lifts off the forest floor to look down on it, while a green comet spirals
-- in round it. The comet lands in its tail, which goes up in a plume, and a second, wider circle answers
Species.RunetailSquirrel = { Name = "Rune comet", Build = 2.6,
	Cam = { { -2.6, 6, 3, 1.35, 48 }, { 0, 0, 40, 1.75, 46, 0, 0.05 }, { 1.2, 0, 38, 1.75, 46, 0, 0.05 }, { 5, 8, 16, 1.4, 46, 0, 0.1 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(150, 225, 200), sat = 0.1, con = 0.18, bri = -0.2, secs = 1.2 } },
		{ -2.6, "summon", { r = 6, c = "A", secs = 3.6 } },
		{ -2.6, "sfx", { "Charge", v = 0.5, p = 0.7 } },
		{ -2.4, "pieces", { n = 1, at = { 0, 1.05, 0 }, r = 0.5, fly = 5, a0 = 322, size = 0.34, c = "A", spin = 330, grow = 2.4, glint = true, light = true, trail = true, life = 2.42, fout = 0.08 } },
		{ -2.4, "emit", { kind = "petal", rate = 7, at = { 0, 2.4, 0 }, area = { 5, 0.2, 5 }, c = rgb(170, 255, 120), dur = 6 } },
		{ -2.2, "emit", { kind = "spark", rate = 16, at = { 0, 0.05, 0 }, area = { 3.4, 0.1, 3.4 }, c = "A", dur = 2.2 } },
		{ -1, "sfx", { "Whirl", v = 0.5, p = 0.9 } },
		{ 0, "rays", { n = 5, at = { 0.2, 0.9, -0.2 }, a0 = 70, arc = 30, len = 2.2, w = 0.45, c = "W", c2 = "A", grow = 0.3, flap = 5, rate = 1.6, alpha = 0.12, life = 5.8 } },
		{ 0, "summon", { r = 8, c = "A", secs = 4.6 } },
		{ 0, "nova", { at = { 0.2, 0.9, -0.6 }, r = 14, c = "A" } },
		{ 0, "burst", { kinds = { "embers", "twinkles" }, n = 30, speed = 26, at = { 0.2, 0.9, -0.2 }, c = "A" } },
		{ 0, "sfx", { "OverdriveStart", v = 0.7, p = 1.2 } },
		{ 0, "sfx", { "LandingBoom", v = 0.6, p = 1.2 } },
		{ 0, "flash", { c = "A", a = 0.25 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.1, "light", { at = { 0.2, 1, 0.4 }, c = "A", b = 3, range = 5, life = 5 } },
		{ 0.2, "emit", { kind = "spark", rate = 14, at = { 0.2, 0.95, -0.2 }, area = { 0.6, 0.2, 0.6 }, c = "A", dur = 4.5 } },
		{ 0.2, "grade", { c = rgb(200, 255, 220), sat = 0.2, con = 0.12, secs = 0.8 } },
	} }

-- 15 Harlequin Shrimp (Cosmic; a mantis shrimp with two club arms, a starry patch, two pearl-planets): it winds up
-- inside a swelling bubble and jabs, the camera jolting a step closer with the blows. Then the one real punch: the
-- bubble bursts, a ring of pressure stands off it, the camera is knocked aside and two pearls are flung into orbit
Species.HarlequinShrimp = { Name = "Bubble punch", Build = 2.5,
	Cam = { { -2.5, 10, 5, 1.7, 48 }, { -1.52, 10, 5, 1.7, 48 }, { -1.44, 8, 5, 1.55, 48 }, { -1.08, 8, 5, 1.55, 48 }, { -1, 5, 6, 1.4, 48 }, { -0.64, 5, 6, 1.4, 48 },
		{ -0.56, 2, 6, 1.25, 46 }, { -0.06, 2, 6, 1.2, 46 }, { 0.07, 15, 8, 1.35, 52, 10 }, { 0.5, 6, 8, 1.4, 46, -3 }, { 1.1, 3, 8, 1.45, 46, 0 }, { 5, -8, 9, 1.4, 44 } },
	Steps = {
		{ -2.5, "grade", { c = rgb(150, 225, 245), sat = 0.1, con = 0.15, bri = -0.12, secs = 1.2 } },
		{ -2.5, "sfx", { "Charge", v = 0.55, p = 0.8 } },
		{ -2.4, "ring", { r = 1.15, r0 = 0.2, w = 0.05, at = { 0, 0.5, 0.05 }, face = "cam", c = "W", a = 0.3, grow = 4.6, life = 2.42, fout = 0.05 } },
		{ -2.4, "emit", { kind = "bubble", rate = 14, at = { 0, 0.1, 0 }, area = { 2.6, 0.2, 2.6 }, c = rgb(150, 235, 255), dur = 2.3 } },
		{ -1.5, "sfx", { "BodyThud", v = 0.4, p = 1.4, rise = 0.08 }, every = 0.22, times = 5 },
		{ -1.5, "burst", { kinds = { "impact" }, at = { -0.55, 0.5, 0.45 }, c = "S" }, every = 0.22, times = 5 },
		{ -0.55, "sfx", { "Whirl", v = 0.4, p = 0.7 } },
		{ 0, "sfx", { "LandingBoom", v = 0.9, p = 1.3 } },
		{ 0, "sfx", { "RevealPop", v = 0.6, p = 0.7 } },
		{ 0, "hit", { p = 0.9, c = "A" } },
		{ 0, "flash", { c = "W", a = 0.3 } },
		{ 0, "shock", { at = { -0.3, 0.55, 0 }, r = 16, secs = 0.6, c = "W", up = true } },
		{ 0, "burst", { kinds = { "bubble", "impact" }, n = 40, speed = 12, at = { 0, 0.6, 0 }, c = rgb(150, 235, 255) } },
		{ 0, "burst", { kinds = { "stars" }, n = 16, speed = 28, at = { -0.55, 0.5, 0.45 }, c = "S" } },
		{ 0, "pieces", { n = 2, at = { 0, 0.55, 0 }, r = 1.2, fly = 0.15, size = 0.28, c = "W", spin = 75, tilt = 14, grow = 0.5, glint = true, life = 5.7 } },
		{ 0.1, "emit", { kind = "bubble", rate = 12, at = { 0, 0.1, 0 }, area = { 3, 0.2, 3 }, c = rgb(150, 235, 255), dur = 4 } },
		{ 0.1, "pose", { "hop" } },
		{ 0.1, "light", { at = { -0.4, 0.7, 0.6 }, c = "A", b = 3, range = 5, life = 4.5 } },
		{ 0.3, "grade", { c = rgb(215, 250, 255), sat = 0.15, con = 0.1, secs = 0.8 } },
	} }

-- 15 Sunray Lionfish (Supreme; pearl, gold stripes, a fan of coral-tipped spines all round it): sunbeams fall through
-- the water and its short fins ripple, while the lens breathes wide and back with the swell. Then every spine flares
-- out at once, to three times the length
Species.SunrayLionfish = { Name = "Flare", Build = 2.5,
	Cam = { { -2.5, 12, 6, 1.8, 40 }, { -1.65, 9, 6, 1.8, 58 }, { -1.2, 7, 6, 1.8, 42 }, { -0.4, 3, 6, 1.8, 58 }, { -0.12, 1, 5, 1.8, 44 }, { 0.06, 0, 5, 1.85, 66 },
		{ 0.9, -2, 6, 1.8, 46 }, { 5, -10, 8, 1.75, 46 } },
	Steps = {
		{ -2.5, "grade", { c = rgb(150, 235, 240), sat = 0.1, con = 0.1, bri = -0.1, secs = 1.2 } },
		{ -2.5, "sfx", { "WakeChime", v = 0.45, p = 0.9 } },
		{ -2.4, "godrays", { c = rgb(170, 255, 240), secs = 2 } },
		{ -2.4, "emit", { kind = "bubble", rate = 12, at = { 0, 0.1, 0 }, area = { 3.2, 0.2, 3.2 }, c = rgb(170, 240, 255), dur = 7 } },
		{ -2.3, "rays", { n = 12, at = { 0, 0.55, -0.2 }, a0 = 0, arc = 330, len = 0.75, w = 0.14, c = "P", c2 = "S", grow = 1.2, flap = 12, rate = 0.9, alpha = 0.3, life = 2.28, fout = 0.12 } },
		{ -1.65, "sfx", { "WingFlap", v = 0.35, p = 0.7 } },
		{ -0.4, "sfx", { "WingFlap", v = 0.4, p = 0.8 } },
		{ 0, "rays", { n = 14, at = { 0, 0.55, -0.2 }, a0 = 0, arc = 334, len = 2.2, w = 0.2, c = "P", c2 = "A", grow = 0.22, flap = 5, rate = 0.5, alpha = 0.08, life = 5.7 } },
		{ 0, "ring", { r = 2.2, r0 = 0.3, w = 0.03, at = { 0, 0.55, -0.22 }, face = "cam", free = true, hue = 0.3, a = 0.25, grow = 0.6, life = 5.7 } },
		{ 0, "sfx", { "WingFlapBig", v = 0.7, p = 0.7 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 1.3 } },
		{ 0, "sfx", { "Fanfare", v = 0.6, p = 1.15 } },
		{ 0, "flash", { c = "A", a = 0.22 } },
		{ 0, "kick", { p = 0.6, secs = 0.5, c = "A" } },
		{ 0, "burst", { kinds = { "twinkles", "stars" }, n = 26, speed = 24, at = { 0, 0.55, 0 }, c = "S" } },
		{ 0.1, "pose", { "perk" } },
		{ 0.1, "light", { at = { 0, 0.8, 0.6 }, c = "S", b = 2.5, range = 5, life = 5 } },
		{ 0.2, "grade", { c = rgb(215, 255, 248), sat = 0.15, con = 0.05, bri = 0.02, secs = 0.8 } },
	} }

-- 15 Siren Manatee (Secret; a mermaid with a shell crown, a pearl necklace, a long pink veil tail): she sings a rising
-- scale and the camera rocks as if lulled; hearts drift up and pearls sink out of the sky one by one into a circle
-- round her. On the last note a ring of water closes through the pearls
Species.SirenManatee = { Name = "Siren song", Build = 2.6,
	Cam = { { -2.6, 10, 6, 1.85, 48, -7, 0.2 }, { -1.95, 8, 6, 1.78, 48, 7, 0.2 }, { -1.3, 6, 6, 1.7, 48, -6, 0.2 }, { -0.65, 3, 6, 1.62, 48, 5, 0.2 },
		{ 0, 0, 6, 1.55, 46, 0, 0.2 }, { 2.5, -5, 7, 1.55, 46, 3, 0.2 }, { 5, -10, 8, 1.55, 46, -2, 0.2 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(255, 215, 240), sat = 0.12, con = -0.06, bri = 0.02, secs = 1.4 } },
		{ -2.5, "sfx", { "WakeChime", v = 0.35, p = 0.75, rise = 0.125 }, every = 0.5, times = 5 },
		{ -2.4, "emit", { kind = "heart", rate = 7, at = { -0.3, 0.6, 0.2 }, area = { 2.4, 0.6, 1.2 }, c = "S", dur = 6.5 } },
		{ -2.3, "emit", { kind = "twinkle", rate = 10, at = { 0, 1.4, -0.6 }, area = { 5, 2, 1 }, c = "A", dur = 2.3 } },
		{ -2.2, "pieces", { n = 8, plane = "cam", at = { 0, 0.62, -0.5 }, keep = 1.65, r = 1.3, a0 = 90, size = 0.2, c = "W", from = { 0, 2.4, 0 }, grow = 1, stagger = 0.15, glint = true, life = 8 } },
		{ 0, "ring", { r = 1.36, r0 = 0.3, w = 0.12, at = { 0, 0.62, -0.5 }, face = "cam", keep = 1.65, c = rgb(120, 235, 240), a = 0.4, grow = 1, life = 5.8 } },
		{ 0, "sfx", { "WakeChime", v = 0.55, p = 1.5 } },
		{ 0, "sfx", { "PickupChime", v = 0.5, p = 1.5 } },
		{ 0, "sfx", { "WingCrystal", v = 0.5, p = 1.3 } },
		{ 0, "flash", { c = "S", a = 0.2 } },
		{ 0, "burst", { kinds = { "heart", "bubble" }, n = 22, speed = 10, at = { 0, 0.7, 0 }, c = "S" } },
		{ 0, "burst", { kinds = { "twinkles" }, n = 24, at = { 0, 0.7, -0.4 }, c = "A" } },
		{ 0, "ring", { r = 2.6, r0 = 0.3, w = 0.05, at = { 0, 0.03, 0 }, c = "P", a = 0.35, grow = 2.4, fin = 0.1, life = 1.4, fout = 0.7 }, every = 0.4, times = 2 },
		{ 0.1, "pose", { "perk" } },
		{ 0.1, "light", { at = { 0, 0.9, 0.5 }, c = "S", b = 2.2, range = 5, life = 5 } },
		{ 0.2, "grade", { c = rgb(235, 250, 255), sat = 0.18, con = 0.02, bri = 0.03, secs = 1 } },
	} }

-- 16 Sunbask Iguana (Cosmic; a throat flap that is a little sun, a starry patch, two planets): the moon slides down
-- over the sun behind it, the day goes dark and the stars come out, while the camera drifts back. At totality the
-- corona flares, the camera snaps in on it and its two planets circle the black sun; then first light comes back.
-- (The sun is a ball well behind the moon's disc, and the corona rings start outside the disc, so nothing here
-- depends on the order two rings are drawn in.)
Species.SunbaskIguana = { Name = "Totality", Build = 2.6,
	Cam = { { -2.6, 8, 4, 1.2, 46, 0, 0.3 }, { -0.3, 2, 2, 1.95, 46, 0, 0.6 }, { 0, 0, 1, 1.5, 40, 0, 0.55 }, { 5, -8, 4, 1.5, 44, 0, 0.5 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(255, 244, 214), sat = 0.05, bri = 0.03, secs = 0.4 } },
		{ -2.6, "pieces", { n = 1, r = 0, at = { 0, 1.3, -2.7 }, size = 2.5, c = "A", grow = 0.6, life = 8.4 } },
		{ -2.6, "ring", { r = 1.2, w = 99, at = { 0, 1.23, -1.3 }, face = "cam", free = true, y0 = 4.1, move = 2.6, c = "K", a = 0, life = 3.9, fout = 1.1 } },
		{ -2.6, "sfx", { "WakeChime", v = 0.4, p = 0.5 } },
		{ -2, "grade", { c = rgb(150, 140, 200), sat = -0.25, con = 0.2, bri = -0.22, secs = 1.8 } },
		{ -1.9, "sfx", { "Charge", v = 0.45, p = 0.45 } },
		{ -1.2, "emit", { kind = "twinkle", rate = 16, at = { 0, 2, -1.6 }, area = { 7, 2.4, 0.5 }, c = "W", dur = 2.6 } },
		{ 0, "ring", { r = 1.4, r0 = 1.36, w = 0.13, at = { 0, 1.23, -1.32 }, face = "cam", free = true, c = "W", a = 0.02, grow = 0.5, life = 1.6, fout = 1.1 } },
		{ 0, "ring", { r = 2, r0 = 1.85, w = 0.6, at = { 0, 1.23, -1.34 }, face = "cam", free = true, c = "S", a = 0.7, grow = 0.8, life = 5.8 } },
		{ 0, "pieces", { n = 2, plane = "cam", at = { 0, 1.23, -1.1 }, keep = 0.1, r = 1.75, a0 = 20, size = 0.26, cs = { "S", "P" }, spin = 30, grow = 0.5, life = 5.8 } },
		{ 0, "light", { at = { -0.5, 0.45, 0.3 }, c = "S", b = 4, range = 4, life = 5.5 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 0.7 } },
		{ 0, "sfx", { "EventStart", v = 0.6, p = 1.25 } },
		{ 0, "flash", { c = "A", a = 0.28 } },
		{ 0, "kick", { p = 0.8, secs = 0.6, c = "A" } },
		{ 0, "burst", { kinds = { "twinkles", "stars" }, n = 24, speed = 22, at = { 0, 0.7, 0 }, c = "A" } },
		{ 0.1, "pose", { "perk" } },
		{ 0.5, "grade", { c = rgb(255, 240, 205), sat = 0.15, con = 0.08, bri = 0.04, secs = 1.6 } },
		{ 0.9, "godrays", { c = "A", secs = 3 } },
	} }

-- 16 Radiant Llama (Supreme; pearl, cloud wool, rainbow ear tassels, a gold bell): in the dark before dawn a baby star
-- lights high up and far off and its bell answers, the camera swinging like the bell. One white beam comes down to it
-- (over the player's head: the player stands at its left), and as the number lands the beam splits for the first time,
-- into six straight colours
Species.RadiantLlama = { Name = "The first colours", Build = 2.6,
	Cam = { { -2.6, -15, 5, 2, 48, 3 }, { -1.95, 15, 5, 2, 48, -3 }, { -1.3, -11, 5, 2, 48, 2 }, { -0.65, 8, 5, 2, 48, -1.5 }, { 0, 0, 5, 2, 46, 0, 0.1 }, { 5, -6, 7, 1.95, 46, 0, 0.1 } },
	Steps = {
		{ -2.6, "grade", { c = rgb(190, 185, 235), sat = -0.2, con = 0.15, bri = -0.2, secs = 1 } },
		{ -2.6, "sfx", { "PickupChime", v = 0.4, p = 0.9, rise = 0.1 }, every = 0.65, times = 4 },
		{ -2.5, "pieces", { n = 1, r = 0, at = { -3.8, 1.6, -0.15 }, size = 0.3, c = "W", grow = 1.2, glint = true, light = true, life = 8.3 } },
		{ -1.25, "rays", { n = 1, at = { -3.8, 1.6, -0.15 }, a0 = -25.3, len = 3.98, w = 0.2, c = "W", c2 = "W", tex = "beamSoft", grow = 1.25, alpha = 0.1, life = 7 } },
		{ -1.25, "sfx", { "WingCrystal", v = 0.45, p = 0.8 } },
		{ -1.2, "light", { at = { -0.2, 0.78, 0.3 }, c = "W", b = 2, range = 4, fin = 1.1, fout = 0.1, life = 1.25 } },
		{ 0, "rays", { n = 1, at = { 0.1, 0.74, -0.15 }, a0 = 22.5, len = 4.2, w = 0.34, c = "W", c2 = rgb(255, 70, 70), grow = 0.45, alpha = 0.1, life = 5.8 } },
		{ 0, "rays", { n = 1, at = { 0.1, 0.74, -0.15 }, a0 = 14.3, len = 4.2, w = 0.34, c = "W", c2 = rgb(255, 200, 40), grow = 0.45, alpha = 0.1, life = 5.8 } },
		{ 0, "rays", { n = 1, at = { 0.1, 0.74, -0.15 }, a0 = 6.1, len = 4.2, w = 0.34, c = "W", c2 = rgb(80, 230, 90), grow = 0.45, alpha = 0.1, life = 5.8 } },
		{ 0, "rays", { n = 1, at = { 0.1, 0.74, -0.15 }, a0 = -2.1, len = 4.2, w = 0.34, c = "W", c2 = rgb(40, 200, 255), grow = 0.45, alpha = 0.1, life = 5.8 } },
		{ 0, "rays", { n = 1, at = { 0.1, 0.74, -0.15 }, a0 = -10.3, len = 4.2, w = 0.34, c = "W", c2 = rgb(150, 90, 255), grow = 0.45, alpha = 0.1, life = 5.8 } },
		{ 0, "rays", { n = 1, at = { 0.1, 0.74, -0.15 }, a0 = -18.5, len = 4.2, w = 0.34, c = "W", c2 = rgb(255, 80, 220), grow = 0.45, alpha = 0.1, life = 5.8 } },
		{ 0, "sfx", { "Fanfare", v = 0.7, p = 1.2 } },
		{ 0, "sfx", { "PickupChime", v = 0.55, p = 1.35 } },
		{ 0, "flash", { c = "W", a = 0.28 } },
		{ 0, "kick", { p = 0.7, secs = 0.5, c = "W" } },
		{ 0, "burst", { kinds = { "twinkles", "stars" }, n = 26, speed = 22, at = { 0, 0.74, 0 }, c = "S" } },
		{ 0.1, "emit", { kind = "twinkle", rate = 14, at = { 2.2, 0.8, -0.15 }, area = { 3.6, 1.8, 0.2 }, c = "W", dur = 4.5 } },
		{ 0.1, "pose", { "perk" } },
		{ 0.1, "light", { at = { 0, 0.9, 0.6 }, c = "W", b = 2.5, range = 5, life = 5 } },
		{ 0.2, "grade", { c = rgb(255, 246, 232), sat = 0.2, con = 0.05, bri = 0.02, secs = 1 } },
	} }

-- 16 Sun Scarab (Secret; a scarab rolling the first sun): night, on a long lens that hardly moves. A line of light
-- opens along the horizon and a spark on it swells into the sun as it climbs to stand over the scarab. There it
-- catches: its sixteen rays light, one in each section's colour from the first to the last, and begin to turn, and it
-- is day. (`keep` puts the sun, its rays and its ring 2 U up whatever the pet's height.)
local LADDER = { rgb(120, 230, 70), rgb(255, 120, 210), rgb(60, 220, 255), rgb(70, 200, 255), rgb(170, 210, 255), rgb(255, 90, 220), rgb(255, 110, 40), rgb(120, 225, 255),
	rgb(90, 255, 150), rgb(150, 90, 255), rgb(190, 220, 90), rgb(255, 170, 140), rgb(64, 224, 200), rgb(255, 214, 110), rgb(255, 120, 110), rgb(255, 255, 250) }
Species.SunScarab = { Name = "First light", Build = 2.7,
	Cam = { { -2.7, 2, 1, 1.9, 30, 0, 0.65 }, { 0, 0, 1.5, 1.9, 30, 0, 0.7 }, { 5, -3, 3, 1.85, 32, 0, 0.7 } },
	Steps = {
		{ -2.7, "grade", { c = rgb(130, 120, 190), sat = -0.3, con = 0.2, bri = -0.24, secs = 0.8 } },
		{ -2.7, "sfx", { "Charge", v = 0.5, p = 0.4 } },
		{ -2.7, "rays", { n = 1, mirror = true, at = { 0, 0.1, -1.75 }, a0 = 0, len = 4.5, w = 0.12, c = "A", c2 = "P", tex = "beamSoft", grow = 1.2, alpha = 0.3, life = 2.68, fout = 0.4 } },
		{ -2.6, "pieces", { n = 1, plane = "cam", at = { 0, 0, -1.7 }, keep = 2.355, r = 0, from = { 2.2, -1.6, 0 }, size = 1.3, c = "A", grow = 2.6, light = true, life = 8.4 } },
		{ -1.3, "grade", { c = rgb(255, 160, 130), sat = 0.05, con = 0.15, bri = -0.1, secs = 1.3 } },
		{ -1.3, "sfx", { "WakeChime", v = 0.45, p = 0.6 } },
		{ 0, "pieces", { shape = "shard", n = 16, plane = "cam", at = { 0, 0, -1.7 }, keep = 2.355, r = 1.15, size = 0.38, cs = LADDER, spin = 14, grow = 0.35, stagger = 0.025, life = 5.8 } },
		{ 0, "ring", { r = 0.85, r0 = 0.3, w = 0.06, at = { 0, 0, -1.72 }, face = "cam", keep = 2.355, c = "W", a = 0.1, grow = 0.6, life = 5.8 } },
		{ 0, "nova", { at = { 0, 1.8, -1.9 }, r = 18, c = "A" } },
		{ 0, "grade", { c = rgb(255, 244, 214), sat = 0.2, con = 0.05, bri = 0.05, secs = 0.5 } },
		{ 0, "sfx", { "Fanfare", v = 0.75, p = 0.85 } },
		{ 0, "sfx", { "LandingBoom", v = 0.7, p = 0.9 } },
		{ 0, "sfx", { "LandingChime", v = 0.6, p = 1.5 } },
		{ 0, "flash", { c = "A", a = 0.3 } },
		{ 0, "kick", { p = 0.9, secs = 0.6, c = "A" } },
		{ 0.1, "emit", { kind = "twinkle", rate = 18, at = { 0, 1, -0.8 }, area = { 6, 2.5, 1.5 }, c = "A", dur = 5 } },
		{ 0.1, "pose", { "hop" } },
	} }

M.Rarity, M.Species = Rarity, Species

-- self-check on load: every step names a recipe, every build fits the shortest climb
for _, book in { Rarity, Species } do
	for id, row in book do
		if (row.Build or 0) > MAX_BUILD then
			warn("[RevealBeats] " .. id .. " builds for " .. tostring(row.Build) .. " s, more than " .. MAX_BUILD)
		end
		for _, s in row.Steps do
			if not R[s[2]] then
				warn("[RevealBeats] " .. id .. ": no recipe " .. tostring(s[2]))
			end
		end
	end
end

-- the API ----------------------------------------------------------------------------------------------------------------

-- the rarest pet's set piece, or nil below Mythic (the old setPiece plays). Above Eternal each species may have its own.
local MYTHIC, ETERNAL = PetsConfig.Rarities.Mythic.Tier, PetsConfig.Rarities.Eternal.Tier
function M.For(data: any): any
	local rar = if type(data) == "table" then PetsConfig.Rarities[data.Rarity] else nil
	if not rar or rar.Tier < MYTHIC then
		return nil
	end
	return if rar.Tier > ETERNAL then Species[data.SpeciesId] or Rarity[data.Rarity] else Rarity[data.Rarity]
end

-- the camera at `s` seconds from the landing: yaw, up, zoom, fov, roll, lift (see Cam above). Reduced Motion holds the
-- landing's picture, level and at the pet shot's lens (no roll, no FOV change).
local DEF = { 0, 0, 7, 1, 45, 0, 0 }
function M.Cam(beat: any, s: number, calm: boolean): (number, number, number, number, number, number)
	local keys = beat.Cam
	if calm then
		s = 0
	end
	local a, b = keys[1], keys[1]
	for _, key in keys do
		b = key
		if s < key[1] then
			break
		end
		a = key
	end
	local u = if b[1] > a[1] then smooth((s - a[1]) / (b[1] - a[1])) else 0
	local function at(i: number): number
		local x, y = a[i] or DEF[i], b[i] or DEF[i]
		return x + (y - x) * u
	end
	if calm then
		return at(2), at(3), at(4), DEF[5], 0, at(7)
	end
	return at(2), at(3), at(4), at(5), at(6), at(7)
end

-- the beat's cues on the caller's clock: { time, fn }. `at` = the caller's time of the landing; kitOf() is asked for the
-- pet and the scene when the first cue runs: { model, feet, toCam, tall, len, calm, P, S, A, R, stage, sfx, ui, pvc }
function M.Cues(beat: any, at: number, kitOf: () -> any): { { any } }
	local out: { { any } } = {}
	local first = at - (beat.Build or 0)
	local my = -1
	local kit: any = nil
	table.insert(out, { first, function()
		clearNow()
		gen += 1
		my = gen
		local e = kitOf()
		local toCam = Vector3.new(e.toCam.X, 0, e.toCam.Z)
		toCam = if toCam.Magnitude > 0.01 then toCam.Unit else Vector3.zAxis
		local F = CFrame.fromMatrix(e.feet, UP:Cross(toCam), UP, toCam)
		local f = Instance.new("Folder")
		f.Name = "RevealBeat"
		f.Parent = workspace
		folder = f
		local anchor = part(Vector3.one * 0.2, F, WHITE) -- the rings' adornee
		anchor.Name = "Anchor"
		local U = math.max(2, math.max(e.len, e.tall) * 0.5)
		budget = FXKit.budget(700, 450)
		kit = { F = F, U = U, s = clamp(U / 2.5, 0.8, 3), tall = math.max(e.tall, 1), calm = e.calm == true, toCam = toCam, anchor = anchor,
			model = e.model, stage = e.stage, sfx = e.sfx, ui = e.ui, pvc = e.pvc,
			colors = { P = e.P, S = e.S, A = e.A, R = e.R, W = WHITE, G = GOLD, K = rgb(14, 8, 30) } }
	end })
	for _, step in beat.Steps do
		local fn = R[step[2]]
		if not fn then
			continue
		end
		for j = 0, (step.times or 1) - 1 do
			-- just after the first cue at the earliest: the cue list's sort is not stable
			local when = math.max(at + step[1] + j * (step.every or 0), first + 1e-3)
			table.insert(out, { when, function()
				if not kit or my ~= gen or (STAGED[step[2]] and not kit.stage) then
					return
				end
				local ok, err = pcall(fn, kit, step[3] or {}, j)
				if not ok then
					warn("[RevealBeats] " .. tostring(step[2]) .. ": " .. tostring(err))
				end
			end })
		end
	end
	return out
end

-- every frame while a beat plays (cheap when none does)
function M.Step(dt: number)
	if #items == 0 then
		return
	end
	local k = 1
	if stopFor > 0 then
		stopping = math.max(0, stopping - dt)
		k = stopping / stopFor
	end
	local i = 1
	while i <= #items do
		local it = items[i]
		it.t += dt
		if it.t >= it.life then
			if it.inst then
				it.inst:Destroy()
			end
			table.remove(items, i)
		else
			if it.upd then
				it.upd(it, math.min(1, it.t / it.fin) * clamp((it.life - it.t) / it.fout, 0, 1) * k, dt)
			end
			i += 1
		end
	end
	if #movers > 0 then
		workspace:BulkMoveTo(movers, moves, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(movers)
		table.clear(moves)
	end
	if stopFor > 0 and stopping <= 0 then
		clearNow()
	end
end

-- ends the beat: everything fades over `seconds` (0 = gone now) and the grade eases back
function M.Stop(seconds: number?)
	gen += 1
	local s = math.max(seconds or 0, 0)
	if grade then
		local g = grade
		grade = nil
		if s > 0 then
			TweenService:Create(g, TweenInfo.new(s, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), {
				TintColor = WHITE, Saturation = 0, Contrast = 0, Brightness = 0 }):Play()
			task.delay(s + 0.05, function()
				g:Destroy()
			end)
		else
			g:Destroy()
		end
	end
	if s <= 0 or #items == 0 then
		clearNow()
	else
		stopFor, stopping = s, s
	end
end

return M
