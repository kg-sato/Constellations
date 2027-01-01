--!strict
-- PetMenuLife (Day 21, qa/canvas/15-pet-animations boards v1-02 menu idles T1-T5 and v1-03 menu reactions): the live pet
-- in a menu ViewportFrame. Fixed 3/4 camera (yaw 28, pitch 9, no turntable), the life layer (PetLife) under a tier
-- director (scenes/menu.js), the reactions of scenes/react.js (drop in, hello, pat, place, lock, cower) and the UI layer
-- the boards draw round the viewport: sparkles, dust, rings, motes, feathers, ripples, a hairline crack, the light shaft,
-- the vignette, hearts, the flying paw; the outline copy (Kit.popOut's PetInk) is posed with the pet, the rim
-- behind it; the shadow ("<vf>Shadow") is re-measured from the feet every frame. Board pixels are read against the board's
-- viewport (228 px tall); board studs against a 3-stud pet (actor.k).
-- "The frame" below is the rect the screen gave the viewport; the viewport itself is GROW times as large with a wider
-- lens, so a pet that drops in, hops or rears out of the card is never cut off at the frame's edge.
--   PetMenuLife.New(p) -> menu    p: { vf, model, rig, cam, actor, species, rarity, sfx, tile? }
--       tile = a grid tile (PERF board: the hovered tile and two in turn): the tier's base layer only, its own camera kept,
--       the pointer followed while hovered (menu.hover), no effects
--   menu:Step(dt, live)           director, camera and effects for this frame (call before posing the rig)
--   menu:After()                  outline copy and shadow follow the posed pet
--   menu:React(kind, at, to)      "enter", "select" (it takes over from another pet: it stands there at once and lands), "wait" (not to be seen
--                                 yet: the pet before it is still there, PetVisualController.SwapPet), "hello",
--                                 "place" (at = the button, to = the pen counter), "lock" (at = the button), "press",
--                                 "cower", "uncower", "smug"
--   menu:Destroy()
local UIS = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local PetLife = require(script.Parent:WaitForChild("PetLife"))
local V, E = PetLife.V, PetLife.E
local UITheme = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local ART = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("TierArt") :: ModuleScript) :: any
local clamp, lerp, span, sm, bump, hold = E.clamp, E.lerp, E.span, E.sm, E.bump, E.hold
local WING, WING_L = { "aura_lightwing", 0, 0, 512, 512 }, { "aura_lightwing", 512, 0, 512, 512 } -- the root is a tenth in from the inner edge, a fifth up

local FXKit: any = nil
do
	local ok, res = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Flight", 10):WaitForChild("FXKit", 10) :: ModuleScript)
	end)
	if ok then
		FXKit = res
	end
end
local function tex(name: string): string
	return if FXKit then FXKit.tex(name) or "" else ""
end

local PetMenuLife = {}
local TIER_OF = { Common = 1, Uncommon = 1, Rare = 2, Epic = 2, Legendary = 3, Mythic = 3, Sacred = 4, Divine = 4,
	Celestial = 4, Eternal = 4, Cosmic = 4, Supreme = 4, Secret = 5, Ascended = 5, Primordial = 5 }
local like = function(rarity: string): string -- PetsConfig.Like: an event's rarity lives as one of these
	return rarity
end
function PetMenuLife.TierOf(rarity: string): number
	return TIER_OF[like(rarity)] or 1
end

local RAR_COL: { [string]: Color3 } = {}
do
	local ok, PC = pcall(function()
		return require(game:GetService("ReplicatedStorage"):WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
	end)
	if ok then
		like = PC.Like
		for _, list in { PC.Rarities, PC.EventRarities } do
			for k, r in list do
				RAR_COL[k] = r.Color
			end
		end
	end
end
local WHITE = Color3.new(1, 1, 1)
local MOTIF_COL = { Sacred = Color3.fromRGB(255, 231, 160), Divine = Color3.fromRGB(255, 179, 71), Celestial = Color3.fromRGB(170, 180, 255),
	Eternal = Color3.fromRGB(255, 122, 136), Cosmic = Color3.fromRGB(240, 90, 255), Supreme = Color3.fromRGB(255, 255, 255) }
local TEAL = Color3.fromRGB(40, 255, 230)
local EMBER = Color3.fromRGB(255, 120, 30)
local FEATHER = Color3.fromRGB(214, 230, 255)
-- T5: the colour of its motes, its vignette and how much of it, its lines on the glass
local LOOK = {
	Secret = { mote = Color3.fromRGB(20, 120, 110), vig = Color3.fromRGB(0, 30, 30), dark = 0.35, line = Color3.fromRGB(160, 255, 240) },
	Ascended = { mote = Color3.fromRGB(130, 176, 255), vig = Color3.fromRGB(64, 112, 200), dark = 0.2, line = WHITE },
	Primordial = { mote = EMBER, vig = Color3.fromRGB(44, 6, 0), dark = 0.45, line = EMBER },
}
local GREEN = Color3.fromRGB(125, 255, 106)
local HIDDEN = 0.02 -- of a pet that waits: not seen, and yet the engine draws it
PetMenuLife.HIDDEN = HIDDEN
local BLACK = Color3.new(0, 0, 0)
local AMBIENT = Color3.fromRGB(220, 220, 230) -- the previews' light (PetVisualController)
local GROW = 1.9
local INK = 3 -- the outline stands this many times as far from the camera as the pet, and as many times as large
local RIM = 5 -- the rim behind it
local WHITE_SQUARE = "rbxasset://textures/ui/InGameMenu/WhiteSquare.png" -- a decal of it takes any colour

-- beats (board seconds) and the sequences the director plays between its base beat
local DUR: { [string]: number } = {
	breathe = 1.8, blink = 0.6, glance = 1.4, idle = 2.6, notice = 0.8, happy = 1.0, rest = 2.4,
	cursor = 1.8, fidget = 1.2, stretch = 1.6, trick = 1.4, pleased = 1.0, rest2 = 1.6,
	smoulder = 1.8, eye = 0.9, windup = 0.8, roar = 1.2, land = 0.6, proud = 1.4, settle = 1.4,
	hallowed = 1.8, tilt = 1.0, rise = 1.0, acc = 1.4, bless = 1.2, descend = 1.0,
	watch = 2.0, slowblink = 1.0, step = 1.0, tap = 1.2, vanish = 0.6, reappear = 1.2, back = 1.2,
	unfurl = 3.4, stomp = 1.4, glow = 2.2,
	enter = 0.5, select = 0.4, wait = math.huge, hello = 1.1, place = 1.2, lock = 0.6, smug = 0.5,
	visit = PetLife.BIRD_GONE + 0.2,
}
local BASE = { "breathe", "breathe", "smoulder", "hallowed", "watch" }
local SIGNATURE: { [number]: { string } } = {
	[2] = { "trick", "pleased", "rest2" },
	[3] = { "eye", "windup", "roar", "land", "proud", "settle" },
	[4] = { "tilt", "rise", "acc", "bless", "descend", "settle" },
	[5] = { "slowblink", "step", "tap", "vanish", "reappear", "back" },
}
local OWN = { Ascended = { "slowblink", "unfurl", "back" }, Primordial = { "slowblink", "step", "stomp", "glow", "back" } } -- in place of the T5 signature, which is the Secret's
local VISIT = { "visit", "settle" } -- the Angel Capybara's own (PetLife), in turn with its tier's
-- the T1 board's loop, one after another with a breath between; every tier up to T4 has it ("everything T1 has, plus")
local SMALL = { "blink", "glance", "idle", "rest" }
local FAMILY_IDLE = { four = true, flyer = true, bird = true, round = true } -- scratch, preen, squish
local FIDGETS = { "fidget", "stretch", "glance" } -- T2 and up: one every 6-12 s

type Fx = { img: ImageLabel, x: number, y: number, vx: number, vy: number, ay: number, drag: number, s: number, grow: number,
	life: number, age: number, a: number, rot: number, vr: number, flat: number, fade: boolean }

local Menu = {}
Menu.__index = Menu

function PetMenuLife.New(p: any): any
	local vf: ViewportFrame = p.vf
	local tier = PetMenuLife.TierOf(p.rarity)
	local _, size = p.model:GetBoundingBox()
	local m = setmetatable({
		vf = vf, model = p.model, rig = p.rig, cam = p.cam, a = p.actor, species = p.species, rarity = like(p.rarity), sfx = p.sfx,
		tier = tier, col = RAR_COL[p.rarity] or WHITE, motif = if tier == 4 then like(p.rarity) else nil,
		H = size.Y, W = math.max(size.X, size.Z), t = 0, R = Random.new(),
		beat = BASE[tier], bt = 0, queue = {}, nextSmall = 0, small = math.random(0, #SMALL - 1), nextIdle = 4 + math.random() * 3, nextSig = 6 + math.random() * 3, visits = false,
		v = { zoom = 1, tx = 0, ty = 0, yaw = 0, pitch = 0, sx = 0, sy = 0, shk = 0, rayK = 1, vig = 0, rim = 0, shaft = 0, crack = 0,
			sun = 0, nebula = 0, rainbow = 0, clock = 0, clink = 0, coreDim = 0, wing = 0, flap = 0 },
		ct = {}, fx = {} :: { Fx }, pool = {} :: { ImageLabel }, lastMouse = Vector2.zero, mouseT = -10, hoverT = 0, patT = 0,
		heartT = 0, react = nil :: string?, reactT = 0, cower = 0, basePos = vf.Position, mirror = nil :: any, tipPrev = nil :: Vector3?,
		extras = {} :: { Instance }, cursorPt = nil :: Vector3?, tile = p.tile == true, hover = false, core = nil :: BasePart?,
		view = p.cam.CFrame, place = CFrame.new(), light0 = vf.LightDirection,
		g = 1, fov = p.cam.FieldOfView, at = nil :: GuiObject?, to = nil :: GuiObject?, paw = nil :: any, size0 = {} :: { [BasePart]: Vector3 },
	}, Menu)
	m.a.home = 0
	m.a.spread = true -- a card shows a folding pair of wings open
	for _, d in p.model:GetDescendants() do -- sizes at rest: what the outline copy was grown from
		if d:IsA("BasePart") then
			m.size0[d] = d.Size
		end
	end
	if m.tile then
		return m
	end
	if m.rig.birds then
		m.nextSig, m.visits = 2.5, true -- its own act comes first, while the player looks
	end
	m.g = GROW
	vf.Size = UDim2.fromScale(vf.Size.X.Scale * GROW, vf.Size.Y.Scale * GROW)
	p.cam.FieldOfView = math.deg(2 * math.atan(GROW * math.tan(math.rad(m.fov / 2))))
	local core = p.model:FindFirstChild("Core", true)
	if tier == 5 and core and core:IsA("BasePart") then
		m.core, m.coreCol = core, core.Color
		if core:IsA("MeshPart") then
			core.TextureID = "" -- the stud tile hides a part's Color (applyMutation), and the core dims by it
		end
	end
	m:Queue({ "enter", "hello" })
	return m
end

function Menu.Queue(self: any, list: { string })
	table.clear(self.queue)
	for _, b in list do
		table.insert(self.queue, b)
	end
	self:Next()
end

function Menu.Next(self: any)
	local b = table.remove(self.queue, 1)
	self.beat, self.bt, self.peek = b or BASE[self.tier], 0, nil
end

-- the frame: in the parent's scale (position, size, anchor) and in pixels (top left, size)
function Menu.Rect(self: any): (UDim2, UDim2, Vector2)
	local vf: ViewportFrame = self.vf
	return vf.Position, UDim2.fromScale(vf.Size.X.Scale / self.g, vf.Size.Y.Scale / self.g), vf.AnchorPoint
end
function Menu.Abs(self: any): (Vector2, Vector2)
	local p, s = self.vf.AbsolutePosition, self.vf.AbsoluteSize
	return p + s * (1 - 1 / self.g) / 2, s / self.g
end
-- the middle of a button or a counter, in frame heights
function Menu.GuiAt(self: any, gui: GuiObject?): (number?, number?)
	local p, s = self:Abs()
	if not (gui and gui.Parent) or s.Y <= 0 then
		return nil, nil
	end
	local c = gui.AbsolutePosition + gui.AbsoluteSize / 2
	return (c.X - p.X) / s.Y, (c.Y - p.Y) / s.Y
end

-- the card's top right corner, from inside, in board studs: the boards' frame is their viewport, but the card's viewport
-- is larger than the card it breaks out of (Kit.viewport's parent), so the T5 peek is fitted to the card
function Menu.Corner(self: any): (number, number)
	local vf, a = self.vf, self.a
	local card = vf.Parent
	local ap, as = self:Abs()
	local vh = as.Y
	if not (card and card:IsA("GuiObject")) or vh <= 0 or not self.aspect then
		return 3.3, 2.6
	end
	-- the corner of what shows (card and viewport overlap), in viewport heights; the pet's centre half its size inside it
	local R = math.min((card.AbsolutePosition.X + card.AbsoluteSize.X - ap.X) / vh, self.aspect)
	local T = math.max((card.AbsolutePosition.Y - ap.Y) / vh, 0)
	local hy = 0.31 -- half of the camera's fill (0.62)
	local tx, ty = R - hy * self.W / self.H - 0.03, T + hy + 0.03
	local k, hc = a.k, self.H / a.k / 2
	local function at(x: number, y: number): Vector3
		return Vector3.new(-x * k, (y + hc) * k, 1.2 * k)
	end
	local ax, ay = 3.3, 2.6
	for _ = 1, 3 do -- a few Newton steps through the camera
		local x0, y0 = self:Proj(at(ax, ay))
		local x1 = self:Proj(at(ax + 0.1, ay))
		local _, y2 = self:Proj(at(ax, ay + 0.1))
		if not (x0 and y0 and x1 and y2) then
			return 3.3, 2.6
		end
		if math.abs(x1 - x0) > 1e-5 then
			ax += (tx - x0) * 0.1 / (x1 - x0)
		end
		if math.abs(y2 - y0) > 1e-5 then
			ay += (ty - y0) * 0.1 / (y2 - y0)
		end
	end
	return math.clamp(ax, 0, 3.3), math.clamp(ay, 0, 2.6)
end

function Menu.React(self: any, kind: string, at: GuiObject?, to: GuiObject?)
	self.at, self.to = at, to
	if kind == "cower" then
		self.cower = 1
		return
	elseif kind == "uncower" then
		if self.cower > 0 then
			self.cower = 0
			self:Queue({ "smug" })
		end
		return
	elseif kind == "press" then
		self.pressT = self.t
		return
	end
	self:Queue(if kind == "select" then { "select", "hello" } else { kind })
	if kind == "lock" then
		self.sfx("RingChime", { Volume = 0.3 })
	end
end

-- the pet goes over to another card with all that is round it
function Menu.Move(self: any, to: Instance)
	local from = self.vf.Parent
	self.vf.Parent = to
	for _, f in self.fx do
		f.img.Parent = to
	end
	for _, x in self.extras do
		if x.Parent == from then -- (the paw flies over the whole screen)
			x.Parent = to
		end
	end
end

-- effects: pooled ImageLabels in the viewport's parent; positions in viewport heights (x 0..aspect, y 0..1)
local function aspectOf(vf: ViewportFrame): number
	local s = vf.AbsoluteSize
	return if s.X > 0 and s.Y > 0 then s.X / s.Y else 1
end

function Menu.Fx(self: any, texName: string, x: number, y: number, o: { [string]: any }): Fx?
	if #self.fx >= 25 then -- PERF board: 25 particles a burst
		return nil
	end
	local img = table.remove(self.pool)
	if not img then
		local l = Instance.new("ImageLabel")
		l.BackgroundTransparency = 1
		l.AnchorPoint = Vector2.new(0.5, 0.5)
		l.SizeConstraint = Enum.SizeConstraint.RelativeYY
		l.Name = "PetLifeFx"
		img = l
	end
	local im = img :: ImageLabel
	im.Image = tex(texName)
	im.ImageColor3 = o.col or WHITE
	im.ZIndex = self.vf.ZIndex + (if o.back then -1 else 2)
	im.Rotation = o.rot or 0
	im.Parent = self.vf.Parent
	local f: Fx = { img = im, x = x, y = y, vx = o.vx or 0, vy = o.vy or 0, ay = o.ay or 0, drag = o.drag or 0, s = o.s or 0.03,
		grow = o.grow or 0, life = o.life or 0.6, age = 0, a = o.a or 1, rot = o.rot or 0, vr = o.vr or 0, flat = o.flat or 0, fade = o.fade ~= false }
	table.insert(self.fx, f)
	return f
end

local PX = 1 / 228 -- one board pixel in viewport heights
function Menu.Sparkles(self: any, x: number, y: number, n: number, col: Color3)
	for _ = 1, n do
		local ang = self.R:NextNumber() * math.pi * 2
		local sp = (40 + self.R:NextNumber() * 80) * PX
		self:Fx("vfx_star4", x, y, { vx = math.cos(ang) * sp, vy = math.sin(ang) * sp - 30 * PX, ay = 40 * PX, drag = 2.5, s = 9 * PX, life = 0.7, col = col })
	end
end
function Menu.Dust(self: any, x: number, y: number, n: number)
	for _ = 1, n do
		local R = self.R
		self:Fx("vfx_dust", x + (R:NextNumber() - 0.5) * 30 * PX, y, { vx = (R:NextNumber() - 0.5) * 70 * PX, vy = (-12 - R:NextNumber() * 16) * PX,
			s = (10 + R:NextNumber() * 8) * PX, grow = 1.2, life = 0.55, drag = 3, a = 0.8 })
	end
end
function Menu.Ring(self: any, x: number, y: number, col: Color3, size: number?, grow: number?, life: number?, a: number?, flat: number?)
	self:Fx("vfx_ring", x, y, { s = (size or 10) * 2 * PX, grow = grow or 5, life = life or 0.5, a = a or 0.9, col = col, flat = flat or 0 })
end

-- a model-space point on the viewport (x in viewport heights, y 0..1); nil behind the camera
function Menu.Proj(self: any, p: Vector3): (number?, number?)
	local q = self.view:PointToObjectSpace(p)
	if q.Z > -0.05 then
		return nil, nil
	end
	local t = math.tan(math.rad(self.fov / 2))
	local depth = -q.Z * t
	return self.aspect * (0.5 + q.X / (depth * self.aspect) / 2), 0.5 - q.Y / depth / 2
end
function Menu.PartAt(self: any, name: string): (number, number)
	local part = self.model:FindFirstChild(name, true)
	local x, y
	if part and part:IsA("BasePart") then
		x, y = self:Proj(self.place:PointToObjectSpace(part.Position))
	end
	return x or self.aspect / 2, y or 0.35
end
function Menu.Feet(self: any): (number, number)
	local a = self.a
	local x, y = self:Proj(Vector3.new(-a.x * a.k, 0, -a.z * a.k))
	return x or self.aspect / 2, y or 0.8
end

-- the camera's eye and a point on the cursor's ray, in the board frame
function Menu.Lens(self: any): (number, number, number)
	return self.a:Board(self.view.Position)
end

-- the director --------------------------------------------------------------------------------------------------------
function Menu.Schedule(self: any, live: boolean)
	local tier, t = self.tier, self.t
	if #self.queue > 0 or self.beat ~= BASE[tier] or not live then
		return
	end
	local list: { string }? = nil
	if SIGNATURE[tier] and t >= self.nextSig then
		self.nextSig = t + 12 + math.random() * 8
		self.nextIdle = math.max(self.nextIdle, t + 9)
		list = if self.visits then VISIT else OWN[self.rarity] or SIGNATURE[tier]
		if self.rig.birds then
			self.visits = not self.visits
		end
	elseif tier >= 2 and tier <= 4 and t >= self.nextIdle then
		self.nextIdle = t + 6 + math.random() * 6
		list = { FIDGETS[self.R:NextInteger(1, #FIDGETS)] }
	elseif tier <= 4 and t >= self.nextSmall then
		self.small = self.small % #SMALL + 1
		local k = SMALL[self.small]
		list = { if k == "idle" and (tier > 2 or not FAMILY_IDLE[self.a.fam]) then "glance" else k }
	end
	if list then
		self.nextSmall = t + (if tier == 1 then 1.2 else 1.6) -- the breath after it
		for _, k in list do
			self.nextSmall += DUR[k]
		end
		self:Queue(list)
	end
end

-- T1 Pals: the life layer, one family idle, a notice and a happy hop (beats shared by every tier above)
local function beatT1(self: any, k: string, u: number, bt: number, s: number, cross: (number) -> boolean): boolean
	local a, d = self.a, self.a.d
	local f = a.fam
	local lx, ly, lz = self:Lens()
	local green = self.rarity == "Uncommon"
	if k == "blink" then
		if cross(0.06) or cross(0.5) then
			a:Blink()
		end
		d.perk = -0.5 * bump(span(u, 0.72, 1))
	elseif k == "glance" then
		if u >= 0.04 and u < 0.82 then
			V.look(a, a.x + 7, a.H * 0.9, a.z + 3, 1.6, 0.22)
		end
		d.perk = 0.6 * hold(u, 0.02, 0.85)
		self.ct.sx = -10 * hold(u, 0.06, 0.86, 0.2)
	elseif k == "idle" then
		if f == "bird" then
			V.preen(a, u, bt, s)
			if cross(0.42) then
				local x, y = self:PartAt("WingL")
				self:Fx("vfx_feather", x, y, { vx = 18 * PX, vy = -30 * PX, ay = 34 * PX, drag = 1.4, vr = 170, s = 14 * PX, life = 1.4, col = Color3.fromRGB(255, 236, 140) })
			end
		elseif f == "round" then
			V.squish(a, u)
			if cross(0.72) then
				local x, y = self:Feet()
				self:Dust(x, y, 6)
				for i = 0, 2 do
					self:Fx("vfx_bubble", x + (i - 1) * 20 * PX, y - 40 * PX, { vx = (i - 1) * 60 * PX, vy = -70 * PX, ay = 260 * PX, s = 8 * PX, life = 0.6, a = 0.9, col = Color3.fromRGB(255, 190, 230) })
				end
			end
		else
			V.scratch(a, u, bt, s)
			a.faceT = -0.7 * hold(u, 0.02, 0.95, 0.15)
			self.ct.yaw = 8 * hold(u, 0.02, 0.95, 0.15)
			if cross(0.8) then
				local x, y = self:PartAt("Body")
				for _ = 1, 5 do
					local R = self.R
					self:Fx("vfx_shard", x, y, { vx = (R:NextNumber() - 0.5) * 160 * PX, vy = (-40 - R:NextNumber() * 60) * PX, ay = 160 * PX, vr = 340, s = 8 * PX, life = 0.7, col = self.col })
				end
			end
		end
		if green and (cross(0.8) or (f == "round" and cross(0.72))) then
			local x, y = self:PartAt("Head")
			self:Sparkles(x, y, 5, GREEN)
		end
	elseif k == "notice" then
		V.notice(a, u, lx, ly, lz)
		self.ct.zoom, self.ct.ty = 1.07, 0.25
	elseif k == "happy" then
		local w = span(u, 0.04, 0.96)
		V.look(a, lx, ly, lz, 2)
		V.happy(a, w, 0.6)
		if cross(0.04 + 0.92 * 0.8) then
			local x, y = self:Feet()
			self:Dust(x, y, 7)
			self.sfx("BodyThud", { Volume = 0.2 })
		end
		if cross(0.04 + 0.92 * 0.1) then
			self.sfx("PetGreet", { Volume = 0.35 })
		end
		if green and cross(0.04 + 0.92 * 0.5) then
			local x, y = self:PartAt("Head")
			self:Sparkles(x, y - 6 * PX, 5, GREEN)
		end
		self.ct.zoom = 1.05
	elseif k == "rest" then
		V.look(a, lx, ly, lz, 0.8)
		d.tilt = 8 * hold(u, 0.1, 0.8)
		if u > 0.3 and u < 0.75 then
			V.slowBlink(a, span(u, 0.3, 0.75))
		end
	else
		return false
	end
	return true
end

-- T2 Show-offs: fidgets, cursor tracking, a trick on a timer
local function beatT2(self: any, k: string, u: number, bt: number, s: number, cross: (number) -> boolean): boolean
	local a, d = self.a, self.a.d
	local f = a.fam
	local lx, ly, lz = self:Lens()
	local col = self.col
	if k == "cursor" then
		local pt = self.cursorPt
		if pt then
			V.look(a, pt.X, pt.Y, pt.Z, 1.8, 0.3)
			d.perk, d.wag, d.wagHz = 0.7, 14, 3
		end
	elseif k == "fidget" then
		local w = span(u, 0.04, 1)
		if f == "swim" then
			d.rz, d.wing, d.micro = 360 * E.io(span(w, 0.1, 0.7)), -30 * bump(span(w, 0.05, 0.75)), 0
		else
			V.shake(a, w, math.max(0, bt - 0.04 * s), 14, 8)
		end
		if cross(0.04 + 0.96 * 0.12) then
			local x, y = self:PartAt("Body")
			for _ = 1, 7 do
				local R = self.R
				self:Fx(if f == "swim" then "vfx_bubble" else "vfx_dust", x, y, { vx = (R:NextNumber() - 0.5) * 220 * PX, vy = (R:NextNumber() - 0.7) * 120 * PX, drag = 3, s = 12 * PX, grow = 1, life = 0.7, a = 0.85,
					col = if f == "swim" then Color3.fromRGB(190, 160, 255) else Color3.fromRGB(230, 244, 255) })
			end
		end
	elseif k == "stretch" then
		V.stretch(a, u, s)
	elseif k == "trick" then
		local w = span(u, 0.02, 1)
		local at = function(x: number): boolean
			return cross(0.02 + 0.98 * x)
		end
		if f == "swim" then -- chomp lunge at the glass
			local l = hold(w, 0.2, 0.7, 0.12)
			a:MoveTo(0, 1.6 * l, false)
			d.jaw = 34 * (bump(span(w, 0.3, 0.42)) + bump(span(w, 0.48, 0.6)))
			d.flap, d.flapHz, d.swim = 25, 7, 1
			V.look(a, lx, ly, lz, 2)
			if at(0.36) or at(0.54) then
				local x, y = self:PartAt("Head")
				self:Ring(x, y, col, 8, 4, 0.35)
				self:Sparkles(x, y, 5, col)
			end
		else
			local air = V.spinHop(a, w, 1.0)
			if air and self.rarity == "Epic" then
				self:Trail(col)
			end
			if at(0.5) then
				local x, y = self:PartAt("Head")
				self:Sparkles(x, y - 10 * PX, 8, col)
			end
			if at(0.8) then
				local x, y = self:Feet()
				self:Ring(x, y, col, nil, nil, nil, nil, 0.7)
				self:Dust(x, y, 6)
			end
		end
		if at(0.24) then
			self.sfx("Whirl", { Volume = 0.3 })
		end
		if at(0.5) then
			self.sfx("RingChime", { Volume = 0.25 })
		end
		self.ct.pitch, self.ct.ty, self.ct.zoom = 5 * hold(w, 0.25, 0.85), 0.5 * hold(w, 0.25, 0.85), 1.04
	elseif k == "pleased" then
		V.look(a, lx, ly, lz, 1.5)
		d.tilt, d.bp = 12, -5
		V.wag(a, 20, 2.6)
		if u > 0.25 then
			V.slowBlink(a, span(u, 0.25, 0.85))
		end
	elseif k == "rest2" then
		V.look(a, lx, ly, lz, 0.7)
		d.tilt = 5 * hold(u, 0, 0.7)
	else
		return beatT1(self, k, u, bt, s, cross)
	end
	return true
end

-- T3 Legends: a signature trick with anticipation, action, follow-through and a proud hold
local function beatT3(self: any, k: string, u: number, bt: number, s: number, cross: (number) -> boolean): boolean
	local a, d, v = self.a, self.a.d, self.v
	local lx, ly, lz = self:Lens()
	local col = self.col
	if k == "eye" then
		V.look(a, lx, ly, lz, 1.1)
		d.lid, d.perk, d.micro = 0.38 * hold(u, 0.35, 1.2), -0.4 * bump(span(u, 0.6, 0.9)), 0.2
		self.ct.zoom = 1.04
	elseif k == "windup" then
		local w = sm(u / 0.5)
		d.sq, d.bp, d.hp, d.back, d.lid, d.micro = 1 - 0.13 * w, 8 * w, -14 * w, 0.5 * w, 0.3, 0
		d.wing, d.ty = -34 * w, 22 * math.sin(bt * 9) * w
		V.look(a, lx, ly, lz, 1.4, nil, -10)
		v.rayK, v.vig = 1 - 0.6 * w, 0.25 * w
		if cross(0.05) then
			self.sfx("Charge", { Volume = 0.25 })
		end
	elseif k == "roar" then
		local r = hold(u, 0.06, 0.8, 0.16)
		V.roar(a, u, bt)
		a:MoveTo(0, 1.1 * r, false)
		v.rayK, v.vig, v.rim = 1 + 2.4 * hold(u, 0.22, 0.75, 0.05), 0.18 * (1 - u), r
		self.ct.zoom, self.ct.pitch, self.ct.ty, self.ct.rate = 1.1, 3, 0.15, 7
		if cross(0.24) then
			local x, y = self:PartAt("Head")
			v.shk = 1
			self:Ring(x, y, col, 14, 7, 0.55, 0.7)
			self:Ring(x, y, WHITE, 8, 9, 0.35, 0.5)
			for i = 0, 9 do
				self:Fx("vfx_spark", x, y, { vx = math.cos(i / 10 * math.pi * 2) * 240 * PX, vy = math.sin(i / 10 * math.pi * 2) * 200 * PX, drag = 4, s = 10 * PX, life = 0.6, col = col })
			end
		end
		if cross(0.2) then
			self.sfx(if self.rarity == "Mythic" then "RevealMythic" else "RevealLegendary", { Volume = 0.2 })
		end
		if d.rear > 0.2 and a.rig.life then
			self:Trail(col)
		end
	elseif k == "land" then
		d.sq, d.jaw, d.back = if u < 0.3 then 0.8 else 1, 0, 0.3 * (1 - u)
		a:MoveTo(0, 1.1 * (1 - E.out(u * 2)), false)
		V.look(a, lx, ly, lz, 1.5)
		v.rim = 1 - u
		if cross(0.05) then
			v.shk = 0.7
			local x, y = self:Feet()
			self:Dust(x, y, 10)
			self:Ring(x, y, col, 20, 4, nil, nil, 0.7)
			self.sfx("BodyThud", { Volume = 0.4 })
		end
		self.ct.zoom = 1.03
	elseif k == "proud" then
		local h = hold(u, 0, 1.2, 0.2)
		V.proud(a, h, 30)
		v.rim, v.rayK = 0.8 * h, 1.6
		if cross(0.18) then
			local x, y = self:PartAt("Head")
			for _ = 1, 4 do
				local R = self.R
				self:Fx("vfx_star4", x + (R:NextNumber() - 0.5) * 120 * PX, y + (R:NextNumber() - 0.6) * 90 * PX, { s = 12 * PX, grow = 0.4, life = 0.7, col = col })
			end
			self.sfx("RingChime", { Volume = 0.2 })
		end
		self.ct.yaw, self.ct.zoom = -6, 1.04
	elseif k == "settle" then
		V.look(a, lx, ly, lz, 0.6)
		d.lid = 0.2 * (1 - u)
	else
		return beatT2(self, k, u, bt, s, cross)
	end
	return true
end

-- T4 Ascended: hovering, the accessory acts as a second character, a blessing
local function beatT4(self: any, k: string, u: number, bt: number, s: number, cross: (number) -> boolean): boolean
	local a, d, v = self.a, self.a.d, self.v
	local lx, ly, lz = self:Lens()
	local m, col = self.motif, MOTIF_COL[self.motif or ""] or self.col
	local lev0 = 0.05
	if k == "tilt" then
		V.look(a, lx, ly, lz, 1.2)
		d.tilt = 20 * hold(u, 0.05, 0.75, 0.2)
		if cross(0.62) then
			v.clink = 1
			self.sfx("RingChime", { Volume = 0.15 })
		end
	elseif k == "rise" then
		V.levitate(a, lerp(lev0, 0.24, E.io(u)))
		v.shaft, d.perk = E.out(u), 0.4
		V.look(a, lx, ly, lz, 0.8, nil, 6)
		if cross(0.2) then
			self.sfx("WakeChime", { Volume = 0.2 })
		end
	elseif k == "acc" then
		local w = span(u, 0.05, 0.9)
		V.levitate(a, 0.24)
		v.shaft = 1
		V.look(a, lx, ly, lz, 0.8, nil, 10)
		d.aFlip = 360 * E.io(span(w, 0.05, 0.55))
		d.aY = 0.5 * bump(span(w, 0, 0.55)) - 0.35 * bump(span(w, 0.55, 0.75))
		d.aSpin = 22 + 300 * bump(span(w, 0, 0.6))
		d.orbit = 40 + 400 * bump(span(w, 0, 0.8))
		d.hpAdd = -8 * bump(span(w, 0.55, 0.8)) -- the accessory lands: the head dips under it
		if cross(0.05 + 0.85 * 0.6) then
			local x, y = self:AccAt()
			v.clink = 1
			self:Sparkles(x, y, 6, col)
			self.sfx("RingChime", { Volume = 0.25 })
		end
	elseif k == "bless" then
		local b = hold(u, 0.08, 0.92, 0.2)
		V.levitate(a, 0.24)
		v.shaft = 1
		d.hp = -20 * bump(span(u, 0, 0.45)) + 14 * hold(u, 0.45, 0.95, 0.15)
		d.lid, d.blink, d.micro = 0.9 * b, 0, 0
		v.glow = 0.35 * bump(span(u, 0.4, 1))
		if cross(0.45) then
			self:MotifBurst(m, col)
			self.sfx("WakeChime", { Volume = 0.3 })
		end
	elseif k == "descend" then
		V.levitate(a, lerp(0.24, lev0, E.io(u)))
		v.shaft = 1 - u
		if cross(0.85) then
			local x, y = self:Feet()
			self:Ring(x, y, col, 16, 3, nil, nil, 0.7)
		end
	elseif k == "settle" then
		V.look(a, lx, ly, lz, 0.6)
	elseif k == "visit" then
		self.ct.ty = 0.1 -- its feet stay over the rarity's name while it sits
		if cross(0.01) then
			a:Visit()
		end
		if cross(1.1 / s) then -- the bird is down
			self.sfx("RingChime", { Volume = 0.2 })
		end
	else
		return beatT2(self, k, u, bt, s, cross)
	end
	return true
end

-- what goes up from an Ascended pet (feathers) and from a Primordial one (embers)
local function rising(self: any, texName: string, x: number, y: number, n: number, col: Color3, s: number)
	local R = self.R
	for _ = 1, n do
		self:Fx(texName, x + (R:NextNumber() - 0.5) * 130 * PX, y + (R:NextNumber() - 0.5) * 24 * PX, { vx = (R:NextNumber() - 0.5) * 40 * PX, vy = (-40 - R:NextNumber() * 60) * PX,
			ay = -50 * PX, drag = 0.6, rot = (R:NextNumber() - 0.5) * 80, vr = (R:NextNumber() - 0.5) * 90, s = s * (0.8 + R:NextNumber() * 0.5) * PX, life = 1.3 + R:NextNumber() * 0.4, col = col })
	end
end

-- T5: aware of the viewer; the Secret also of the glass between you
local function beatT5(self: any, k: string, u: number, bt: number, s: number, cross: (number) -> boolean): boolean
	local a, d, v = self.a, self.a.d, self.v
	local lx, ly, lz = self:Lens()
	if k == "watch" then
		d.lid = 0.12
	elseif k == "slowblink" then
		v.coreDim = V.slowBlink(a, span(u, 0.05, 0.95))
	elseif k == "unfurl" then -- Ascended: it lifts off, two wings of light open behind it and beat twice, feathers go up
		local h = hold(u, 0.02, 0.98, 0.2)
		V.levitate(a, 0.24 * h)
		V.look(a, lx, ly, lz, 0.8, nil, 8)
		d.lid, v.glow = 0.5 * h, 0.35 * h
		v.wing, v.flap = E.out(span(u, 0.08, 0.3)) * (1 - E.inn(span(u, 0.8, 0.95))), bump(span(u, 0.34, 0.5)) + bump(span(u, 0.54, 0.7))
		self.ct.ty = 0.5 * h
		if cross(0.08) then
			self.sfx("WingUnfurl", { Volume = 0.3 })
		end
		for _, at in { 0.4, 0.6 } do
			if cross(at) then
				local x, y = self:Feet()
				rising(self, "vfx_feather", x, y, 7, FEATHER, 15)
			end
		end
	elseif k == "stomp" then -- Primordial: it rears, comes down on the glass's edge, and fire runs out from its feet
		a:MoveTo(0, 1.9, false)
		if u < 0.6 then
			V.roar(a, u / 0.6, bt)
		else
			d.sq = lerp(0.78, 1, E.out(span(u, 0.6, 0.85)))
			V.look(a, lx, ly, lz, 1.4)
			v.crack = 5 * E.out(span(u, 0.6, 0.75))
		end
		if cross(0.6) then
			local x, y = self:Feet()
			v.shk, v.crackAt = 1.5, Vector2.new(x, y)
			self:Dust(x, y, 6)
			rising(self, "vfx_ember", x, y, 12, EMBER, 11)
			self.sfx("HitCrater", { Volume = 0.3 })
		end
	elseif k == "glow" then -- and burns there for two beats of its heart
		local beat = bump(span(u, 0.05, 0.3)) + bump(span(u, 0.4, 0.65))
		a:MoveTo(0, 1.9, false)
		V.look(a, lx, ly, lz, 1.4)
		d.lid, d.sq = 0.12, 1 + 0.04 * beat
		v.vig, v.crack = LOOK.Primordial.dark + 0.35 * beat, (5 + beat) * (1 - span(u, 0.7, 1))
		for _, at in { 0.05, 0.4 } do
			if cross(at) then
				local x, y = self:Feet()
				rising(self, "vfx_ember", x, y, 6, EMBER, 11)
				self.sfx("Heartbeat", { Volume = 0.35 })
			end
		end
	elseif k == "step" then
		local e = E.io(u)
		a:MoveTo(0, 1.9 * e, false)
		a.faceT = 0
		V.look(a, lx, ly, lz, 1)
	elseif k == "tap" then
		a:MoveTo(0, 1.9, false)
		a.faceT = 0
		V.tap(a, u)
		for _, x in { 0.35, 0.65 } do
			if cross(x) then
				local px, py = self:PartAt(if a.rig.life and self.model:FindFirstChild("ShinFL", true) then "ShinFL" else "Tail")
				for i = 0, 2 do
					self:Fx("vfx_ring", px, py + 6 * PX, { s = 8 * PX, grow = 6 + i * 3, life = 0.7 + i * 0.15, a = 0.9, col = TEAL, flat = 0.8 })
				end
				v.crack += 1
				v.crackAt = Vector2.new(px, py + 6 * PX)
				self.sfx("UIClick", { Volume = 0.5, Pitch = 0.7 })
			end
		end
	elseif k == "vanish" then
		a:MoveTo(0, 1.9, false)
		local w = E.inn(span(u, 0.1, 0.6))
		d.sx, d.sq, d.alpha = 1 - 0.9 * w, 1 + 0.35 * w, 1 - w
		v.vig = 0.35 + 0.35 * bump(u)
		if cross(0.12) then
			local x, y = self:PartAt("Body")
			for i = 0, 11 do
				local ang = i / 12 * math.pi * 2
				self:Fx("vfx_shard", x + math.cos(ang) * 70 * PX, y + math.sin(ang) * 60 * PX, { vx = -math.cos(ang) * 160 * PX, vy = -math.sin(ang) * 140 * PX, s = 8 * PX, col = TEAL, vr = 290, life = 0.42 })
			end
		end
	elseif k == "reappear" then
		if not self.peek then
			self.peek = { self:Corner() }
		end
		local ax, ay, az = self.peek[1], self.peek[2], -1.2 -- the frame's top right corner, peeking
		if u < 0.62 then
			a:MoveTo(ax, az, false)
			d.y, d.tilt, d.alpha, d.lid = ay, -34, sm((u - 0.05) / 0.1), 0.1 -- the viewport's picture is a frame old: no flash of the old spot
			a.faceT = -0.9
			V.look(a, lx, ly, lz, 2)
		else
			local w = (u - 0.62) / 0.38
			a:MoveTo(lerp(ax, 0, E.io(w)), lerp(az, 0, E.io(w)), false)
			d.y = ay * (1 - E.io(w)) + 0.6 * bump(w)
			a.faceT = -0.9 * (1 - w)
		end
		if cross(0.02) then
			v.crack = 0
			local x, y = self:PartAt("Head")
			self:Ring(x, y, TEAL, 6, 6, 0.4)
		end
		if cross(0.62) then
			self.sfx("RevealPop", { Volume = 0.15 })
		end
	elseif k == "back" then
		d.lid = 0.12
		if u > 0.55 then
			V.slowBlink(a, span(u, 0.55, 1))
		end
	else
		return false
	end
	return true
end
local BEATS = { beatT1, beatT2, beatT3, beatT4, beatT5 }

-- the tier's constant drives under every beat
local function baseDrives(self: any, k: string)
	local a, d, v, tier = self.a, self.a.d, self.v, self.tier
	v.rayK, v.vig, v.glow, v.rim, v.shaft, v.coreDim, v.wing, v.flap = 1, if tier == 5 then LOOK[self.rarity].dark else 0, 0, 0, 0, 0, 0, 0
	if self.rarity == "Primordial" then
		v.crack = 0 -- its own beats draw it
	end
	if tier == 1 then
		d.tp = 8
		V.wag(a, 5, 0.45)
	elseif tier == 2 then
		d.tp = 12
		V.wag(a, 7, 0.6)
	elseif tier == 3 then
		d.breathT, d.breath, d.tp = 4, 1.3, 10
		V.wag(a, 6, 0.35)
	elseif tier == 4 then
		d.breathT, d.micro, d.aSpin, d.orbit, d.tp = 4.4, 0.6, if self.motif == "Cosmic" then 0 else 22, 40, -6
		V.levitate(a, 0.05)
		self.ct.ty = 0.25 + (if k == "rise" or k == "acc" or k == "bless" then 0.6 else 0)
		self.ct.zoom = if k == "bless" then 1.06 else 1
	else
		d.micro, d.breath, d.blink, d.tails = 0.15, 0.6, if k == "watch" then 0 else 1, 0.4
		local lx, ly, lz = self:Lens()
		V.look(a, lx, ly, lz, 0.7)
	end
end

-- the reactions board (scenes/react.js): the drop in, the tier's hello, the pat, Place in Pen, the lock, the cower
local function reactBeat(self: any, k: string, u: number, bt: number, s: number, cross: (number) -> boolean): boolean
	local a, d, v = self.a, self.a.d, self.v
	local lx, ly, lz = self:Lens()
	local col = self.col
	if k == "enter" then
		local e = span(u, 0.1, 0.75)
		d.y = 2.2 * (1 - E.inn(e))
		d.sq = if e >= 1 and u < 0.92 then 0.8 elseif u < 0.75 then 1.1 else 1
		d.perk = -0.3
		if cross(0.76) then
			local x, y = self:Feet()
			self:Dust(x, y, 6)
			self.sfx("BodyThud", { Volume = 0.3 })
		end
		return true
	elseif k == "select" then -- it has just taken the other one's place (until 2027-01-01 the card stood empty between the two): it lands on its feet
		d.sq = if u < 0.3 then 0.8 else 1
		d.perk = -0.3
		if cross(0.02) then
			local x, y = self:Feet()
			self:Dust(x, y, 8)
			self:Ring(x, y, col, 14, 4, nil, nil, 0.7)
			self.sfx("RevealPop", { Volume = 0.4 })
		end
		return true
	elseif k == "wait" then
		d.alpha = HIDDEN
		return true
	elseif k == "hello" then
		local tier = self.tier
		if u < 0.22 then
			V.notice(a, u / 0.22, lx, ly, lz)
			if cross(0.02) then
				self.sfx("PetGreet", { Volume = 0.35 })
			end
			return true
		end
		local w = span(u, 0.22, 1)
		local at = function(x: number): boolean
			return cross(0.22 + 0.78 * x)
		end
		V.look(a, lx, ly, lz, 1.8)
		if tier <= 1 then
			V.happy(a, w, 0.6)
			if self.rarity == "Uncommon" and at(0.5) then
				local x, y = self:PartAt("Head")
				self:Sparkles(x, y, 6, GREEN)
			end
		elseif tier == 2 then
			local air = V.spinHop(a, w, 1.0)
			if air then
				self:Trail(col)
			end
			if at(0.5) then
				local x, y = self:PartAt("Head")
				self:Sparkles(x, y - 8 * PX, 8, col)
				self.sfx("Whirl", { Volume = 0.3 })
			end
			if at(0.8) then
				local x, y = self:Feet()
				self:Ring(x, y, col, nil, nil, nil, nil, 0.7)
			end
		elseif tier == 3 then
			local r = hold(w, 0.06, 0.8, 0.16)
			V.roar(a, w, bt)
			a:MoveTo(0, 0.8 * r, false)
			v.rayK = 1 + 2 * hold(w, 0.2, 0.75, 0.05)
			if at(0.24) then
				v.shk = 1
				local x, y = self:PartAt("Head")
				self:Ring(x, y, col, 12, 6, 0.5, 0.7)
				self.sfx(if self.rarity == "Mythic" then "RevealMythic" else "RevealLegendary", { Volume = 0.2 })
			end
		elseif tier == 4 then
			V.levitate(a, 0.1 * bump(w))
			d.aFlip = 360 * E.io(span(w, 0.1, 0.6))
			d.aY = 0.5 * bump(span(w, 0.05, 0.6))
			d.aSpin = 22 + 300 * bump(span(w, 0, 0.7))
			d.hpAdd = -8 * bump(span(w, 0.6, 0.8))
			if at(0.62) then
				v.clink = 1
				local x, y = self:AccAt()
				self:Sparkles(x, y, 7, Color3.fromRGB(255, 231, 160))
				self.sfx("RingChime", { Volume = 0.3 })
			end
		elseif self.rarity == "Ascended" then -- it lifts off and its wings of light open to you
			local h = hold(w, 0, 1, 0.25)
			V.levitate(a, 0.2 * h)
			v.wing, v.flap = E.out(span(w, 0, 0.4)) * (1 - E.inn(span(w, 0.75, 1))), bump(span(w, 0.4, 0.75))
			if at(0.1) then
				self.sfx("WingUnfurl", { Volume = 0.3 })
			elseif at(0.55) then
				local x, y = self:Feet()
				rising(self, "vfx_feather", x, y, 8, FEATHER, 15)
			end
		elseif self.rarity == "Primordial" then -- it roars, and the card burns at its edges
			V.roar(a, w, bt)
			v.vig = LOOK.Primordial.dark + 0.4 * hold(w, 0.2, 0.9, 0.15)
			if at(0.24) then
				v.shk = 1.4
				local x, y = self:Feet()
				rising(self, "vfx_ember", x, y, 14, EMBER, 11)
				self.sfx("HitCrater", { Volume = 0.3 })
			end
		else
			V.slowBlink(a, w)
			d.tails = 1
			v.vig = 0.35 * bump(w)
			if at(0.45) then
				local x, y = self:PartAt("Head")
				for i = 0, 2 do
					self:Fx("vfx_ring", x, y + 30 * PX, { s = 8 * PX, grow = 6 + i * 3, life = 0.7 + i * 0.15, a = 0.9, col = TEAL, flat = 0.8 })
				end
				self.sfx("WakeChime", { Volume = 0.3 })
			end
		end
		return true
	elseif k == "place" then
		local w = span(u, 0, 0.8)
		local air = V.spinHop(a, w, 0.8)
		if air then
			self:Trail(col)
		end
		V.look(a, lx, ly, lz, 1.6)
		if cross(0.42) then -- a paw flies from the pet to the pen counter
			local x, y = self:PartAt("Body")
			local bx, by = self:GuiAt(self.at)
			self:Sparkles(bx or x, by or y, 6, Color3.fromRGB(94, 230, 255))
			if self.to and self.to.Visible then -- a narrow phone has no pen counter
				self.paw = { t = 0, x = x, y = y, to = self.to }
			else
				self.sfx("PickupChime", { Volume = 0.4 })
			end
		end
		return true
	elseif k == "lock" then
		local nod = bump(span(u, 0, 0.6))
		V.look(a, lx, ly, lz, 2)
		d.hpAdd += -10 * nod
		d.perk = 0.6 * nod
		if cross(0.05) then
			local x, y = self:PartAt("Head")
			local bx, by = self:GuiAt(self.at)
			self:Sparkles(bx or x, by or y, 7, Color3.fromRGB(255, 225, 77))
		end
		return true
	elseif k == "smug" then
		V.look(a, lx, ly, lz, 2)
		d.lid, d.tilt = 0.4 * bump(u), 10 * u
		V.wag(a, 12 * u, 3)
		return true
	end
	return false
end

function Menu.AccAt(self: any): (number, number)
	for _, n in { "Halo", "Ring", "Star", "Crown", "Planet", "Core" } do
		if self.model:FindFirstChild(n, true) then
			return self:PartAt(n)
		end
	end
	return self:PartAt("Head")
end

function Menu.MotifBurst(self: any, m: string?, col: Color3)
	local x, y = self:PartAt("Body")
	self:Ring(x, y, col, 20, 6, 0.7)
	local v, R = self.v, self.R
	if m == "Sacred" then
		for _ = 1, 9 do
			self:Fx("vfx_feather", x, y - 20 * PX, { vx = (R:NextNumber() - 0.5) * 200 * PX, vy = (-60 - R:NextNumber() * 80) * PX, ay = 50 * PX, drag = 1.6, vr = 230, s = 14 * PX, life = 1.6, col = Color3.fromRGB(255, 236, 170) })
		end
	elseif m == "Divine" then
		v.sun = 1
	elseif m == "Celestial" then
		for _ = 1, 8 do
			self:Fx("vfx_star4", x + (R:NextNumber() - 0.5) * 170 * PX, y + (R:NextNumber() - 0.7) * 150 * PX, { s = (10 + R:NextNumber() * 8) * PX, grow = 0.3, life = 0.9, col = Color3.fromRGB(190, 200, 255) })
		end
	elseif m == "Eternal" then
		v.clock = 1
	elseif m == "Cosmic" then
		v.nebula = 1
	elseif m == "Supreme" then
		v.rainbow = 1
	end
end

-- the UI trail behind the tail tip (Trails do not draw in a ViewportFrame): a dot a frame along the tip's path
function Menu.Trail(self: any, col: Color3)
	local part = self.model:FindFirstChild("Tail", true) or self.model:FindFirstChild("WingL", true)
	if part and part:IsA("BasePart") then
		local x, y = self:Proj(self.place:PointToObjectSpace(part.Position))
		if x and y then
			self:Fx("vfx_glow", x, y, { s = 10 * PX, life = 0.35, a = 0.8, col = col })
		end
	end
end

-- pointer: the point the pet looks at, in the board frame; nil when it is not over this screen. The boards' cameras stand
-- 16 studs off and aim 9 along the cursor's ray (7 on a tile); this camera is nearer, so the same offset is set the same
-- 7 (9) studs before the pet, never behind it.
function Menu.Pointer(self: any): (Vector3?, boolean, boolean)
	if not UIS.MouseEnabled then
		return nil, false, false
	end
	local mouse = UIS:GetMouseLocation() - GuiService:GetGuiInset()
	local ap, as = self:Abs()
	if as.X <= 0 or as.Y <= 0 then
		return nil, false, false
	end
	local moved = (mouse - self.lastMouse).Magnitude > 2
	if moved then
		self.lastMouse = mouse
		self.mouseT = self.t
	end
	local u, w = (mouse.X - ap.X) / as.X, (mouse.Y - ap.Y) / as.Y
	local t = math.tan(math.rad(self.fov / 2))
	local far = (self.view.Position - Vector3.new(0, self.H * 0.5, 0)).Magnitude
	local out = if self.tile then 7 else 9
	local side = far * out / 16
	local p = self.view * Vector3.new((u - 0.5) * 2 * t * self.aspect * side, (0.5 - w) * 2 * t * side, (16 - out) * self.a.k - far)
	local bx, by, bz = self.a:Board(p)
	-- over the pet: inside the middle of the viewport, where the pet stands
	local over = u > 0.25 and u < 0.75 and w > 0.15 and w < 0.9
	return Vector3.new(bx, by, bz), over, self.t - self.mouseT < 1.5
end

function Menu.Step(self: any, dt: number, live: boolean)
	self.t += dt
	local a, v, ct = self.a, self.v, self.ct
	self.aspect = aspectOf(self.vf)
	-- camera targets for this step
	ct.zoom, ct.tx, ct.ty, ct.yaw, ct.pitch, ct.sx, ct.sy, ct.rate = 1, 0, 0, 0, 0, 0, 0, 5
	a:Begin()
	local reduced = self.reduced
	a.calm = reduced == true
	if self.tile then -- a grid tile: the tier's base layer; hovered, it follows the pointer (react board: x2, perk 0.8)
		if not reduced then
			baseDrives(self, BASE[self.tier])
			self.view = self.cam.CFrame
			local pt = if self.hover then self:Pointer() else nil
			if pt then
				V.look(a, pt.X, pt.Y, pt.Z, 2)
				a.d.perk = 0.8
			end
		else
			a.d.micro = 0
		end
		if self.pressT and self.t - self.pressT < 0.2 then
			a.d.sq, a.d.lid = 0.86, 0.8
		end
		a:Update(dt)
		return
	end
	local pt, over, active = self:Pointer()
	self.cursorPt = pt
	-- the beat clock
	local k = self.beat
	local dur = DUR[k] or 1.8
	local prevU = self.bt / dur
	self.bt += dt
	local u = self.bt / dur
	local function cross(x: number): boolean
		return prevU < x and u >= x
	end
	if reduced then -- Reduced Motion: breath and blinks only
		a.d.micro = 0
		a.d.alpha = if k == "wait" then HIDDEN else 1
		a:Update(dt)
		self:Camera(dt)
		return
	end
	if u >= 1 then
		if k == BASE[self.tier] and #self.queue == 0 then
			self.bt = 0 -- the base beat loops
		else
			self:Next()
		end
		self:Schedule(live)
		k = self.beat
		u, prevU = self.bt / (DUR[k] or 1.8), 0
	end
	local s = DUR[k] or 1.8
	baseDrives(self, k)
	if not reactBeat(self, k, u, self.bt, s, cross) then
		local base = k == BASE[self.tier]
		-- T2-T4 follow the pointer while it moves over the screen (the T2 board's cursor beat, as a mode)
		if base and pt and active and self.tier >= 2 and self.tier <= 4 then
			beatT2(self, "cursor", u, self.bt, s, cross)
		elseif base and pt and active and self.tier == 1 then
			V.look(a, pt.X, pt.Y, pt.Z, 1.4, 0.15) -- the react board's track: the card pet follows the pointer
		elseif not base then
			BEATS[self.tier](self, k, u, self.bt, s, cross)
		end
	end
	-- the pat (popout): the cursor rests on the pet; it rears toward it, then leans into the pat
	local d = a.d
	if pt and over and self.beat ~= "enter" and self.beat ~= "select" and self.beat ~= "wait" and self.beat ~= "vanish" and self.beat ~= "reappear" then
		self.hoverT += dt
	else
		self.hoverT = math.max(0, self.hoverT - dt * 3)
	end
	if self.hoverT > 0.15 and pt then
		local w = clamp((self.hoverT - 0.15) / 1.6)
		local up = hold(w, 0.12, 2, 0.14)
		local pat = if not active or self.hoverT > 1.1 then clamp((self.hoverT - 0.9) / 0.3) else 0
		if PetLife.Legged(a) then
			d.rear = math.max(d.rear, 0.75 * up * (1 - pat * 0.6))
		elseif a.fam == "biped" then
			d.leg.ArmL, d.leg.ArmR = 150 * up, 150 * up
		else
			d.y = math.max(d.y, 0.9 * up * (1 - pat * 0.5))
		end
		d.perk = up
		V.wag(a, 26, 5)
		if pat < 0.5 then
			V.look(a, pt.X, pt.Y, pt.Z, 2)
		else
			d.hy, d.hp, d.tilt, d.lid, d.blink, d.micro = 0, 14 * pat, 14 * pat, 0.75 * pat, 0, 0
			d.hpAdd = 4 * math.sin(self.t * 9) * pat
			self.heartT -= dt
			if self.heartT <= 0 then
				self.heartT = 0.28
				local mouse = UIS:GetMouseLocation() - GuiService:GetGuiInset()
				local ap, as = self:Abs()
				local hx, hy = (mouse.X - ap.X) / as.Y + (self.R:NextNumber() - 0.5) * 30 * PX, (mouse.Y - ap.Y) / as.Y + 8 * PX
				self:Fx("vfx_heart", hx, hy, { vy = -30 * PX, s = 14 * PX, life = 1, col = Color3.fromRGB(255, 90, 138) })
			end
			if self.patT == 0 then
				self.patT = self.t
				self.sfx("PetGreet", { Volume = 0.25 })
			end
		end
	else
		self.patT = 0
	end
	-- press: squash and squint; cower: the delete button is hovered
	if self.pressT and self.t - self.pressT < 0.2 then
		d.sq, d.lid = 0.86, 0.8
	end
	if self.cower > 0 then
		local at = self.cursorPt or Vector3.new(a.x + 2, 0, a.z + 7) -- its eyes stay on the pointer at the button; a tap has no pointer: low in front
		V.look(a, at.X, at.Y, at.Z, 2)
		d.perk, d.back, d.sq, d.tp = -1, 0.9, 0.93, -26
		a:MoveTo(0, -0.35, false)
		d.hrAdd += 2.2 * math.sin(self.t * 41)
		d.lid, d.blink = 0, 0
	elseif self.beat ~= "step" and self.beat ~= "tap" and self.beat ~= "vanish" and self.beat ~= "reappear"
		and self.beat ~= "stomp" and self.beat ~= "glow" and self.beat ~= "roar" and self.beat ~= "land" and self.beat ~= "trick" and self.beat ~= "hello" and self.hoverT <= 0 then
		a:MoveTo(a.x * math.exp(-dt * 6), a.z * math.exp(-dt * 6), false) -- back to its spot
	end
	if self.hoverT > 0.15 then
		a:MoveTo(0, 0.7 * clamp((self.hoverT - 0.15) / 0.4), false) -- the pat: it slides toward the glass
	end
	-- continuous layers
	if self.tier >= 2 and self.R:NextNumber() < dt * 5 then -- motes, about one every 0.2 s
		local asp = self.aspect
		local c = if self.tier == 5 then LOOK[self.rarity].mote else self.col
		self:Fx("vfx_glow", asp * (0.2 + self.R:NextNumber() * 0.6), 0.75, { back = true, vy = (-14 - self.R:NextNumber() * 10) * PX, vx = (self.R:NextNumber() - 0.5) * 6 * PX, s = (5 + self.R:NextNumber() * 4) * PX, life = 2.2, a = if self.tier == 5 then 0.6 else 0.8, col = c })
	end
	a:Update(dt)
	self:Camera(dt)
end

-- the camera: fixed 3/4 (yaw 28, pitch 9), eased push-ins and pans per beat, the card shake. A viewport draws a moved camera
-- one frame before the parts moved with it, which slid the outline off the pet in every orbit, so the real camera stands
-- still and the pet is moved before it (place, with the light): view is the camera as the pet's own frame sees it
function Menu.Camera(self: any, dt: number)
	local v, ct, a = self.v, self.ct, self.a
	local r = 1 - math.exp(-(ct.rate or 5) * dt)
	for _, key in { "zoom", "tx", "ty", "yaw", "pitch", "sx", "sy" } do
		v[key] += ((ct[key] or 0) - v[key]) * r
	end
	v.shk = math.max(0, v.shk - dt * 9)
	local t = math.tan(math.rad(self.fov / 2))
	local fill = 0.62 -- the pet's height over the viewport's height (the card's pet band is 1 / 1.6 of its viewport)
	local dist = self.H / (fill * 2 * t)
	local wide = self.W / (0.9 * 2 * t * math.max(0.4, self.aspect or 1))
	dist = math.max(dist, wide) / v.zoom
	local k = a.k
	local px2 = self.H / (fill * 228) -- model studs per board pixel at the pet
	local target = Vector3.new(-v.tx * k, self.H * 0.5 + v.ty * k, 0)
	local yaw, pitch = math.pi + math.rad(28 + v.yaw), math.rad(-(9 + v.pitch))
	local cf = CFrame.new(target) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0) * CFrame.new(0, 0, dist)
	self.view = cf * CFrame.new(-v.sx * px2, v.sy * px2, 0) -- the shake moves the card itself (After)
	if not self.stand then
		self.stand = self.view
		self.cam.CFrame = self.view
	end
	self.place = self.stand * self.view:Inverse()
	self.vf.LightDirection = self.place:VectorToWorldSpace(self.light0)
end

-- the rim (T3): the outline copy once more, wider and behind it, in the rarity colour. A mesh's own colours multiply its
-- Color (a purple mane never turns gold), so the colour is a decal on each of its six sides.
local function rimCopy(im: Model, col: Color3): any
	local model, parts = im:Clone(), {}
	model.Name = "PetRim"
	for _, q in model:GetDescendants() do
		if q:IsA("BasePart") then
			table.insert(parts, q)
			q.Color = col -- seen for the moment the decals take to load
			for _, side in if q.Transparency < 0.99 then Enum.NormalId:GetEnumItems() else {} do
				local d = Instance.new("Decal")
				d.Face, d.Texture, d.Color3 = side, WHITE_SQUARE, col
				d.Parent = q
			end
		end
	end
	return { model = model, parts = parts }
end

-- where the parts of a picture move: measured 2026-12-29, 420 of them cost 39 ms a frame right under a ViewportFrame and next to nothing in a
-- WorldModel
function PetMenuLife.World(vf: ViewportFrame): WorldModel
	local world = vf:FindFirstChildOfClass("WorldModel")
	if not world then
		world = Instance.new("WorldModel")
		world.Parent = vf
	end
	return world :: WorldModel
end

-- the outline copy (Kit.popOut's PetInk): same parts, same poses, grown by its pad, INK times as far from the camera as the pet and as
-- large: the same pixels, from behind the pet. A tile's stays right under its viewport, where popOut looks after it again later.
function Menu.Outline(self: any, parent: Instance)
	local vf: ViewportFrame, mi = self.vf, self.mirror
	local im = vf:FindFirstChild("PetInk") :: Model?
	if im and not (mi and mi.model == im) then
		local src, dst, pad = {}, {}, {}
		local k = im:GetAttribute("Far") or INK
		im:SetAttribute("Led", true) -- from now on it is moved here, not by Kit.popOut
		for _, d in self.model:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(src, d)
			end
		end
		for _, d in im:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(dst, d)
			end
		end
		if #src ~= #dst then
			src, dst = {}, {}
		end
		local most = Vector3.zero
		for i, p in src do
			pad[i] = dst[i].Size / k - (self.size0[p] or p.Size)
			most = most:Max(pad[i])
		end
		mi = { model = im, src = src, dst = dst, pad = pad, k = k, rim = nil :: any, birds = {} :: { [number]: boolean } }
		self.mirror = mi
		for i, p in src do
			if self.rig.birds and self.rig.birds[p.Name] then -- hidden while the copy was made, so popOut did not grow it
				mi.birds[i], pad[i] = true, most
			end
		end
		if not self.tile then
			local world = PetMenuLife.World(vf)
			im.Parent, self.model.Parent = world, world
		end
	end
	if not mi then
		return
	end
	local rim = if self.tile then 0 else clamp(self.v.rim)
	local lit = rim > 0.02
	if lit and not mi.rim then
		mi.rim = rimCopy(mi.model, self.col)
	end
	if mi.rim then
		mi.rim.model.Parent = if lit then vf else nil
	end
	local k, eye = mi.k, self.cam.CFrame.Position
	for i, p in mi.src do
		local q, cf = mi.dst[i], p.CFrame
		local out = cf.Position - eye
		q.CFrame = if k == 1 then cf else cf + out * (k - 1)
		if mi.birds[i] then
			q.Transparency = p.Transparency
		end
		if q.Transparency < 0.99 then
			q.Size = (p.Size + mi.pad[i]) * k
			if lit then
				local r = mi.rim.parts[i]
				r.Size = (p.Size + mi.pad[i] * (1 + 1.4 * rim)) * RIM
				r.CFrame = cf + out * (RIM - 1)
			end
		end
	end
end

PetMenuLife.Outline = Menu.Outline -- the creatures on a card (PetVisualController.CardPet) take it, too

-- after the pose: the outline copy follows the pet, the shadow follows its feet, the effects move
function Menu.After(self: any, dt: number)
	local vf, a, v = self.vf, self.a, self.v
	local parent = vf.Parent
	if not parent then
		return
	end
	self:Outline(parent)
	if self.tile then
		return
	end
	-- a T5's core dims with its slow blink
	if self.core then
		self.core.Color = self.coreCol:Lerp(Color3.new(0, 0, 0), 0.7 * clamp(v.coreDim))
	end
	-- fade (T5 vanish, the hop-out); a blessing brightens the body
	vf.ImageTransparency = 1 - clamp(a.d.alpha)
	vf.Ambient = AMBIENT:Lerp(Color3.fromRGB(255, 250, 220), clamp((v.glow or 0) / 0.35))
	-- the shadow: re-measured from the feet every frame, smaller and fainter as the pet lifts
	local shadow = parent:FindFirstChild(vf.Name .. "Shadow")
	if shadow and shadow:IsA("ImageLabel") then
		local fx, fy = self:Feet()
		local lift = math.max(0, a.y + (a.hover or 0))
		local P, S, A = self:Rect()
		self.shadowA0 = self.shadowA0 or shadow.ImageTransparency
		local wv = 0.75 * self.W * 0.62 / self.H * self.v.zoom * (1 - math.min(0.5, lift * 0.25)) / self.aspect -- a share of the viewport's width
		shadow.Position = UDim2.fromScale(P.X.Scale + (fx / self.aspect - A.X) * S.X.Scale, P.Y.Scale + (fy - A.Y) * S.Y.Scale)
		shadow.Size = UDim2.fromScale(S.X.Scale * wv, S.X.Scale * wv)
		shadow.ImageTransparency = 1 - (1 - (self.shadowA0 or 0.55)) / (1 + lift * 0.9) * clamp(a.d.alpha)
	end
	-- the card shake moves the viewport (the outline and the shadow follow it through Kit.popOut)
	local shk = v.shk * (if self.reduced then 0 else 1)
	if shk > 0.01 then
		if not self.shaking then
			self.shaking, self.basePos = true, vf.Position
		end
		vf.Position = self.basePos + UDim2.fromScale(math.sin(self.t * 71) * shk * 3 / 340, math.cos(self.t * 63) * shk * 2.4 / 340)
	elseif self.shaking then
		self.shaking = false
		vf.Position = self.basePos
	end
	self:Effects(dt)
end

function Menu.Effects(self: any, dt: number)
	local vf, v = self.vf, self.v
	local P, S, A = self:Rect()
	local asp = self.aspect or 1
	local x0, y0 = P.X.Scale - A.X * S.X.Scale, P.Y.Scale - A.Y * S.Y.Scale
	local k = if self.reduced then 0.3 else 1
	for i = #self.fx, 1, -1 do
		local f = self.fx[i]
		f.age += dt
		local u = f.age / f.life
		if u >= 1 or not vf.Parent then
			f.img.Parent = nil
			table.insert(self.pool, f.img)
			table.remove(self.fx, i)
		else
			local drag = math.exp(-f.drag * dt)
			f.vx *= drag
			f.vy = f.vy * drag + f.ay * dt
			f.x += f.vx * dt
			f.y += f.vy * dt
			f.rot += f.vr * dt
			local s = f.s * (if f.grow > 0 then 1 + (f.grow - 1) * u else 1 - u * 0.6)
			f.img.Position = UDim2.fromScale(x0 + f.x / asp * S.X.Scale, y0 + f.y * S.Y.Scale)
			f.img.Size = UDim2.fromScale(s * S.Y.Scale, s * S.Y.Scale * (1 - f.flat))
			f.img.Rotation = f.rot
			f.img.ImageTransparency = 1 - f.a * k * (if f.fade then 1 - u * u else 1)
		end
	end
	-- the light shaft (T4), the Divine sunburst, Eternal's clock, the Cosmic nebula, the Supreme rainbow rings: one image each, made on first use
	for _, key in { "sun", "nebula", "rainbow", "clock", "clink" } do
		v[key] = math.max(0, v[key] - dt * (if key == "clink" then 4 else 0.9))
	end
	self:Layer("Shaft", "vfx_godray", v.shaft * 0.45, Color3.fromRGB(255, 250, 220), 0.5, 0.45, 0.55, 1.1, true, 0)
	self:Layer("Sun", "ui_rays", v.sun * 0.7, Color3.fromRGB(255, 190, 90), 0.5, 0.5, 1.15, 1.15, true, self.t * 46)
	self:Layer("Nebula", "vfx_nebula", v.nebula * 0.35, Color3.fromRGB(240, 90, 255), 0.5, 0.55, 1.1, 1.1, true, self.t * 20)
	self:Layer("Rainbow", "vfx_ring_hd", v.rainbow * 0.6, Color3.fromHSV((self.t * 0.5) % 1, 0.6, 1), 0.5, 0.55, 0.4 + (1 - v.rainbow) * 1.2, 0.4 + (1 - v.rainbow) * 1.2, false, 0)
	self:Layer("Clock", ART.clock, math.min(1, v.clock * 2.5) * 0.7, MOTIF_COL.Eternal, 0.5, 0.5, 0.8, 0.8, true, -220 * v.clock * v.clock) -- it runs back and comes to a stop
	if self.rarity == "Ascended" then -- its wings of light, by their roots at its back; they fold down along its sides
		local x, y = self:PartAt("Body")
		local s = 0.58 * (0.45 + 0.55 * v.wing)
		for side, pic in { [1] = WING, [-1] = WING_L } do
			local g = math.rad(side * (62 * (1 - v.wing) + 26 * v.flap - 4))
			local ox, oy = side * 0.40 * s, -0.30 * s
			self:Layer("Wing" .. side, pic, math.min(1, v.wing * 2), WHITE, (x + ox * math.cos(g) - oy * math.sin(g)) / asp, y + ox * math.sin(g) + oy * math.cos(g), s, s, true, math.deg(g))
		end
	end
	if self.tier == 3 then -- the roar flares the rays behind a Legend (over the card's own halo, which stays as it is)
		self:Layer("Rays", "ui_rays", clamp((v.rayK - 1) / 2.4) * 0.8, self.col:Lerp(WHITE, 0.4), 0.5, 0.5, 1.15, 1.15, true, self.t * 8)
	end
	if self.motif == "Celestial" then -- star twinkles round the card
		for i = 1, 5 do
			local tw = 0.5 + 0.5 * math.sin(self.t * 3 + i * 1.7)
			local r = (10 + 10 * tw) * PX
			self:Layer("Star" .. i, "vfx_star4", 0.8 * tw, Color3.fromRGB(210, 220, 255), 0.5 + ((20 + (i * 53) % 170) / 208 - 0.5) * 1.18 / asp, (56 + (i * 71) % 140) * PX, r, r, true, 0)
		end
	end
	self:Paw(dt, x0, y0, S)
	self:Vignette(v.vig, if self.tier == 5 then LOOK[self.rarity].vig else BLACK)
	-- the hairline crack (T5): five lines from where it tapped the glass, longer with each tap, or from where it stamped
	if v.crack > 0 and v.crackAt then
		for i = 1, 5 do
			local name = "PetLifeCrack" .. i
			local line = self.extras[name] :: Frame?
			if not line then
				local l = Instance.new("Frame")
				l.Name, l.BorderSizePixel, l.BackgroundColor3, l.AnchorPoint = name, 0, LOOK[self.rarity].line, Vector2.new(0.5, 0.5)
				l.Parent = vf.Parent
				self.extras[name] = l
				line = l
			end
			local ln = line :: Frame
			local ang = (i - 1) * 1.3 + 0.4
			local len = 10 * v.crack * PX -- in viewport heights; the line runs out from the tap
			local cx, cy = v.crackAt.X + math.cos(ang) * len / 2, v.crackAt.Y + math.sin(ang) * len / 2
			ln.Visible = true
			ln.ZIndex = vf.ZIndex + 3
			ln.BackgroundTransparency = 0.2
			ln.Position = UDim2.fromScale(x0 + cx / asp * S.X.Scale, y0 + cy * S.Y.Scale)
			ln.Size = UDim2.fromScale(len / asp * S.X.Scale, 0.005 * S.Y.Scale)
			ln.Rotation = math.deg(ang)
		end
	else
		for i = 1, 5 do
			local ln = self.extras["PetLifeCrack" .. i]
			if ln then
				(ln :: Frame).Visible = false
			end
		end
	end
	-- Mythic: motes orbit the pet, in front of it when near the camera, behind when far
	if self.tier == 3 and self.rarity == "Mythic" and not self.reduced then
		local a = self.a
		for i = 1, 4 do
			local ang = self.t * 1.6 + (i - 1) / 4 * math.pi * 2
			local p = Vector3.new(-a.x * a.k + math.cos(ang) * 1.9 * a.k, a.H * a.k * (0.45 + 0.15 * math.sin(ang * 2)), -a.z * a.k + math.sin(ang) * 1.9 * a.k)
			local x, y = self:Proj(p)
			local eye = self.view.Position
			local front = (eye - p).Magnitude < (eye - Vector3.new(0, p.Y, 0)).Magnitude
			local name = "PetLifeOrbit" .. i
			local img = self.extras[name] :: ImageLabel?
			if not img then
				local l = Instance.new("ImageLabel")
				l.Name, l.BackgroundTransparency, l.AnchorPoint, l.SizeConstraint = name, 1, Vector2.new(0.5, 0.5), Enum.SizeConstraint.RelativeYY
				l.Image, l.ImageColor3 = tex("vfx_glow"), Color3.fromRGB(255, 90, 170)
				l.Parent = vf.Parent
				self.extras[name] = l
				img = l
			end
			local im = img :: ImageLabel
			im.Visible = x ~= nil
			if x and y then
				im.ZIndex = vf.ZIndex + (if front then 2 else -1)
				im.Position = UDim2.fromScale(x0 + x / asp * S.X.Scale, y0 + y * S.Y.Scale)
				im.Size = UDim2.fromScale(18 * PX * S.Y.Scale, 18 * PX * S.Y.Scale)
			end
		end
	end
end

-- one full-size image (or a cut of a sheet, a row of TierArt) over (front) or under (back) the viewport: x, y its centre
-- and w, h its size in viewport shares
function Menu.Layer(self: any, name: string, pic: any, alpha: number, col: Color3, x: number, y: number, w: number, h: number, back: boolean, rot: number)
	local img = self.extras["PetLife" .. name] :: ImageLabel?
	if alpha <= 0.01 then
		if img then
			(img :: ImageLabel).Visible = false
		end
		return
	end
	local vf = self.vf
	if not img then
		local l = Instance.new("ImageLabel")
		l.Name, l.BackgroundTransparency, l.AnchorPoint = "PetLife" .. name, 1, Vector2.new(0.5, 0.5)
		if type(pic) == "table" then
			l.Image, l.ImageRectOffset, l.ImageRectSize = UITheme.image(pic[1]) or "", Vector2.new(pic[2], pic[3]), Vector2.new(pic[4], pic[5])
		else
			l.Image = tex(pic)
		end
		l.Parent = vf.Parent
		self.extras["PetLife" .. name] = l
		img = l
	end
	local im = img :: ImageLabel
	local P, S, A = self:Rect()
	im.Visible = true
	im.ZIndex = vf.ZIndex + (if back then -1 else 3)
	im.ImageColor3 = col
	im.Position = UDim2.fromScale(P.X.Scale + (x - A.X) * S.X.Scale, P.Y.Scale + (y - A.Y) * S.Y.Scale)
	im.Size = UDim2.fromScale(w / (self.aspect or 1) * S.X.Scale, h * S.Y.Scale) -- w, h in viewport heights, as on the boards
	im.Rotation = rot
	im.ImageTransparency = 1 - clamp(alpha) * (if self.reduced then 0.3 else 1)
end

-- the paw on its way from the pet to the pen counter (0.54 s, an arc 60 board px high), drawn over the whole screen
function Menu.Paw(self: any, dt: number, _x0: number, _y0: number, _S: UDim2)
	local w = self.paw
	if not w then
		return
	end
	w.t += dt
	local u = w.t / 0.54
	local gui = self.vf:FindFirstAncestorWhichIsA("LayerCollector")
	local tx, ty = self:GuiAt(w.to)
	if not (gui and tx and ty) or u >= 1 then
		self.paw = nil
		for _, n in { "PetLifePaw", "PetLifePawGlow" } do
			if self.extras[n] then
				self.extras[n]:Destroy()
				self.extras[n] = nil
			end
		end
		if tx and ty then
			self.sfx("PickupChime", { Volume = 0.4 })
			self:Sparkles(tx, ty, 7, Color3.fromRGB(157, 255, 60))
			UITheme.pop(w.to, 1.25, 0.4)
		end
		return
	end
	local ap, as = self:Abs()
	local gp, gs = gui.AbsolutePosition, gui.AbsoluteSize
	local e = E.io(u)
	local x = ap.X + lerp(w.x, tx, e) * as.Y - gp.X
	local y = ap.Y + (lerp(w.y, ty, e) - 60 * PX * bump(u)) * as.Y - gp.Y
	for i, n in { "PetLifePawGlow", "PetLifePaw" } do
		local im = self.extras[n]
		if not im then
			im = Instance.new("ImageLabel")
			im.Name, im.BackgroundTransparency, im.AnchorPoint, im.SizeConstraint = n, 1, Vector2.new(0.5, 0.5), Enum.SizeConstraint.RelativeYY
			im.Image, im.ZIndex = tex(if i == 1 then "vfx_glow" else "icon_paw"), 90 + i
			if i == 1 then
				im.ImageColor3, im.ImageTransparency = Color3.fromRGB(94, 230, 255), 0.3
			end
			im.Parent = gui
			self.extras[n] = im
		end
		local r = (if i == 1 then 44 else 22) * PX * as.Y / gs.Y
		im.Size = UDim2.fromScale(r, r)
		im.Position = UDim2.fromScale(x / gs.X, y / gs.Y)
	end
end

-- the vignette: the card's own face (Kit.card3D), dark along its four edges and clear inward, under the pet (its wings
-- run over the card's edge) and the rows of text
function Menu.Vignette(self: any, alpha: number, col: Color3)
	local vf, extras = self.vf, self.extras
	local card = vf.Parent
	if not (card and (card.Name == "Face" or (card.Parent and card.Parent.Name == "Face"))) then
		return
	end
	local k = clamp(alpha) * (if self.reduced then 0.3 else 1)
	for i = 1, 4 do
		local name = "PetLifeVig" .. i
		local f = extras[name] :: Frame?
		if k <= 0.01 then
			if f then
				(f :: Frame).Visible = false
			end
			continue
		end
		if not f then
			local fr = Instance.new("Frame")
			fr.Name, fr.BorderSizePixel, fr.AnchorPoint = name, 0, Vector2.new(0.5, 0.5)
			fr.Position, fr.Size, fr.ZIndex = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), vf.ZIndex - 1
			local g = Instance.new("UIGradient")
			local reach = if i % 2 == 0 then 0.32 else 0.45 -- of the card's height, of its width
			g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(reach, 1), NumberSequenceKeypoint.new(1, 1) })
			g.Rotation = (i - 1) * 90
			g.Parent = fr
			local c = Instance.new("UICorner")
			c.CornerRadius = UDim.new(0.05, 0)
			c.Parent = fr
			fr.Parent = card
			extras[name] = fr
			f = fr
		end
		local fr = f :: Frame
		fr.Visible = true
		fr.BackgroundColor3 = col
		fr.BackgroundTransparency = 1 - k
	end
end

function Menu.Destroy(self: any)
	for _, f in self.fx do
		f.img:Destroy()
	end
	table.clear(self.fx)
	for _, img in self.pool do
		img:Destroy()
	end
	for _, x in self.extras do
		x:Destroy()
	end
	table.clear(self.extras)
	if self.mirror and not self.tile then
		self.mirror.model:Destroy()
		if self.mirror.rim then
			self.mirror.rim.model:Destroy()
		end
	elseif self.mirror then
		self.mirror.model:SetAttribute("Led", nil)
	end
	if self.vf.Parent and self.shaking then
		self.vf.Position = self.basePos
	end
	if self.g > 1 then
		local _, S = self:Rect()
		self.vf.Size = S
		self.g = 1
	end
end

return PetMenuLife
