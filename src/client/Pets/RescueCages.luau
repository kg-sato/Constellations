--!strict
-- RescueCages (Day 20, owner: "Fly & Save Pets"): the three trapped pets of a landing's rescue offer, as the player wakes
-- up to them. Each slot is a misty pet-shaped silhouette, as big as the size the server lets through (the offer slot's
-- Scale), floating in a cloud cage; nothing names the pet. Hover a cage (mouse) or tap it: its "1 in N" climbs with ticks
-- and stalls at the server's teaser (TeaserOneIn, shown "1 in N+", tinted by that number, never by the real rarity).
-- A click or tap also calls OnTap(slot) for the pick. Open() breaks a cage: a saved pet's shatters in its rarity colour,
-- a runaway's crumbles grey and shows what it really was.
-- Set space as WakeSets: origin = where the player lies, -Z = ahead, +X = camera right.
--   New(set, slots, calm, sfx) -> C;  C.Place[slot] (set space, ground);  C.Step(dt);  C.OnTap = fn(slot)
--   C.SetPicked(slot, on);  C.Peek(slot);  C.Open(slot, saved, color, oneInText);  C.Destroy()
--   C.Radius[slot], C.Tall[slot]: the cage's size in studs, for the camera;  M.Commas(n): "12,345"
--   C.Wake(): the teasers pop in (Day 21: none before the eyes have opened; hover and taps wait for it too)
-- Day 21 (owner: "I also wanted a silhouette to be there instead of whatever model you made"): a slot that names its
-- species (slot.SpeciesId) shows that pet's own model as a solid black silhouette with a light rim (pvc, the 5th
-- argument of New); a slot without one keeps the generic shape below.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local SHADE, RIM, FILL = RGB(24, 28, 46), RGB(185, 225, 255), RGB(16, 20, 38)
local BAR, GOLD, GREY = RGB(196, 232, 255), RGB(255, 205, 90), RGB(150, 155, 170)
local RAMP, STALL = 1.3, 0.4 -- seconds the counter climbs, then shivers before it settles on "N+"
local MIST = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

function M.Commas(n: number): string
	if n >= 1e6 then
		return UITheme.fmt(n)
	end
	local s = tostring(math.floor(n))
	while true do
		local k
		s, k = string.gsub(s, "^(%d+)(%d%d%d)", "%1,%2")
		if k == 0 then
			return s
		end
	end
end

-- the teaser's colour: by the number shown, so the tint says "rare-ish", never the real rarity
local function tintOf(n: number): Color3
	return if n < 10 then RGB(235, 240, 255) elseif n < 100 then RGB(120, 230, 130) elseif n < 1000 then RGB(90, 180, 255)
		elseif n < 10000 then RGB(195, 125, 255) elseif n < 100000 then RGB(255, 200, 70) else RGB(255, 95, 125)
end

local function part(parent: Instance, shape: Enum.PartType, size: Vector3, color: Color3, alpha: number, mat: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Shape = shape
	p.Size = size
	p.Color = color
	p.Transparency = alpha
	p.Material = mat or Enum.Material.SmoothPlastic
	p.Anchored, p.CanCollide, p.CanTouch, p.CastShadow = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function tween(inst: Instance, seconds: number, props: { [string]: any })
	TweenService:Create(inst, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), props):Play()
end

-- a generic four-legged shape, s studs per unit, pivot on the ground under its middle; offsets kept for the idle sway
local SHAPE = {
	{ "Body", Vector3.new(2.4, 1.8, 3.2), Vector3.new(0, 1.95, 0) },
	{ "Head", Vector3.new(1.75, 1.7, 1.7), Vector3.new(0, 3.0, -1.75) },
	{ "EarL", Vector3.new(0.5, 0.95, 0.4), Vector3.new(-0.55, 3.85, -1.65) },
	{ "EarR", Vector3.new(0.5, 0.95, 0.4), Vector3.new(0.55, 3.85, -1.65) },
	{ "LegFL", Vector3.new(0.55, 1.5, 0.55), Vector3.new(-0.7, 0.75, -1.0) },
	{ "LegFR", Vector3.new(0.55, 1.5, 0.55), Vector3.new(0.7, 0.75, -1.0) },
	{ "LegBL", Vector3.new(0.55, 1.5, 0.55), Vector3.new(-0.7, 0.75, 1.0) },
	{ "LegBR", Vector3.new(0.55, 1.5, 0.55), Vector3.new(0.7, 0.75, 1.0) },
	{ "Tail", Vector3.new(0.45, 0.45, 1.3), Vector3.new(0, 2.3, 1.8) },
}
local SHAPE_TALL = 4.4 -- studs of SHAPE at s = 1, ears included

function M.New(set: CFrame, slots: { any }, calm: boolean, sfx: (string, any?) -> (), pvc: any?): any
	local C: any = { Place = {}, Radius = {}, Tall = {}, OnTap = nil }
	local folder = Instance.new("Folder")
	folder.Name = "RescueCages"
	folder.Parent = workspace
	local cages: { any } = {}
	-- the "1 in ?" labels: screen labels that follow the cages, so the set's trees never hide them (a world billboard was
	-- cut by the trees, and an always-on-top one did not draw in the reveal); one ScreenGui under the choice bar
	local tags = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "RescueTags", 51)
	tags.ScreenInsets = Enum.ScreenInsets.None -- the whole viewport, as WorldToViewportPoint counts it
	local hovered: number? = nil
	local clock = 0
	local awake = false -- Day 21 (owner: "the 1 in ??? ... only appear after the player wakes up"): C.Wake sets it

	-- places: the three side by side ahead of the lying player, each as wide as its pet; the middle one a step back
	local radii: { number } = {}
	local width = 0
	-- Day 21: the slot's own pet, built first so its cage fits it: as big as the reveal will spawn it (SpawnAerialPet's
	-- MinSpan 3.6), its feet at the pivot; fix = pivot -> the model's bottom middle
	local pets: { any } = {}
	for i, slot in slots do
		local s = math.clamp(tonumber(slot.Scale) or 1, 0.6, 3)
		local id = slot.SpeciesId
		if pvc and type(id) == "string" and PetsConfig.ById[id] then
			local ok, m = pcall(pvc.BuildPetModel, id, s, "None", true)
			if ok and m then
				local _, ext = m:GetBoundingBox()
				local span = math.max(ext.X, ext.Z)
				if span > 0.1 and span < 3.6 * s then
					m:ScaleTo(m:GetScale() * math.min(1.5, 3.6 * s / span))
				end
				local bb, size = m:GetBoundingBox()
				local rel = m:GetPivot():PointToObjectSpace(bb.Position)
				pets[i] = { m = m, ext = size, fix = CFrame.new(-rel.X, size.Y / 2 - rel.Y, -rel.Z) }
			end
		end
		radii[i] = if pets[i] then math.max(1.6 + 2.1 * s, 0.5 * math.max(pets[i].ext.X, pets[i].ext.Z) + 1) else 1.6 + 2.1 * s
		width += 2 * radii[i]
	end
	local gap = 2.2
	width += gap * (#slots - 1)
	local x = -width / 2
	for i, slot in slots do
		local r = radii[i]
		x += r
		local z = -12.5 - 0.35 * r - (if i == 2 then 1.2 else 0)
		C.Place[i] = Vector3.new(x, 0, z)
		x += r + gap

		local s = math.clamp(tonumber(slot.Scale) or 1, 0.6, 3)
		local base = set * CFrame.new(C.Place[i])
		local model = Instance.new("Model")
		model.Name = "Cage" .. i
		model:SetAttribute("Slot", i)
		model.Parent = folder
		-- the silhouette: dark, a light rim (Highlight) and mist
		local shade = Instance.new("Model")
		shade.Name = "Silhouette"
		shade.Parent = model
		local bits: { { p: Part, off: Vector3 } } = {}
		local lift = 0.9 * s -- it floats, trapped
		local pet = pets[i]
		local face = set * CFrame.lookAt(C.Place[i], Vector3.zero) -- Day 21: the pet faces the player
		local hl: Highlight
		if pet then -- Day 21: the species' own model, black (pvc.SetRevealSilhouette's cover) with the light rim
			pet.m.Parent = shade
			pet.m:PivotTo(face * CFrame.new(0, lift, 0) * pet.fix)
			pvc.SetRevealSilhouette(pet.m, true, RIM)
			hl = pet.m:FindFirstChild("Silhouette") :: Highlight
			hl.FillColor = FILL
			hl.OutlineTransparency = 0.2
		else
			for _, b in SHAPE do
				local p = part(shade, Enum.PartType.Ball, b[2] * s, SHADE, 0.06)
				p.Name = b[1]
				p.CFrame = base * CFrame.new(b[3] * s + Vector3.yAxis * lift)
				table.insert(bits, { p = p, off = b[3] * s })
			end
			-- a flat fill: the balls merge into one shape, a true silhouette with a light rim
			hl = Instance.new("Highlight")
			hl.FillColor, hl.FillTransparency = FILL, 0.04
			hl.OutlineColor, hl.OutlineTransparency = RIM, 0.2
			hl.DepthMode = Enum.HighlightDepthMode.Occluded
			hl.Adornee = shade
			hl.Parent = shade
		end
		-- the cage: a cloud ring on the ground, glass bars, a cloud cap
		local tall = (if pet then pet.ext.Y else SHAPE_TALL * s) + lift + 1.2
		C.Radius[i], C.Tall[i] = r, tall
		local clouds: { Part } = {}
		for k = 1, 12 do -- overlapping puffs: one soft ring on the ground, a fuller one on top
			local a = k / 12 * 2 * math.pi
			for _, y in { 0.2, tall } do
				local puff = (if y > 1 then 1.15 else 0.95) * (0.75 + 0.3 * r) * (0.85 + 0.3 * ((k * 7) % 5) / 4)
				local c = part(model, Enum.PartType.Ball, Vector3.new(1.6, 0.95, 1.6) * puff, RGB(246, 250, 255), 0.02)
				c.Name = "Cloud"
				c.CFrame = base * CFrame.new(math.cos(a) * r, y, math.sin(a) * r)
				table.insert(clouds, c)
			end
		end
		local bars: { Part } = {}
		for k = 1, 9 do
			local a = (k + 0.5) / 9 * 2 * math.pi
			local b = part(model, Enum.PartType.Cylinder, Vector3.new(tall, 0.32, 0.32), BAR, 0.25, Enum.Material.Glass)
			b.Name = "Bar"
			b.CFrame = base * CFrame.new(math.cos(a) * r, tall / 2, math.sin(a) * r) * CFrame.Angles(0, 0, math.pi / 2) -- a cylinder lies along X
			table.insert(bars, b)
		end
		local core = part(model, Enum.PartType.Block, Vector3.new(1, 1, 1), BAR, 1)
		core.Name = "Core"
		core.CFrame = base * CFrame.new(0, tall * 0.45, 0)
		-- Day 21: what a hover or a tap hits (a pet model's parts take no rays, and the bars leave gaps)
		local hit = part(model, Enum.PartType.Cylinder, Vector3.new(tall, 2 * r, 2 * r), BAR, 1)
		hit.Name = "Hit"
		hit.CFrame = base * CFrame.new(0, tall / 2, 0) * CFrame.Angles(0, 0, math.pi / 2)
		local mist = Instance.new("ParticleEmitter")
		mist.Texture = MIST
		mist.Color = ColorSequence.new(RGB(225, 235, 255), RGB(160, 190, 255))
		mist.LightEmission = 0.25
		mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.4 * s), NumberSequenceKeypoint.new(1, 3.4 * s) })
		mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.72), NumberSequenceKeypoint.new(1, 1) })
		mist.Lifetime = NumberRange.new(2.2, 3.2)
		mist.Rate = if calm then 3 else 6
		mist.Speed = NumberRange.new(0.4, 1.1)
		mist.SpreadAngle = Vector2.new(180, 25)
		mist.Rotation = NumberRange.new(0, 360)
		mist.RotSpeed = NumberRange.new(-20, 20)
		mist.Parent = core
		local glint = Instance.new("ParticleEmitter")
		glint.Texture = SPARK
		glint.Color = ColorSequence.new(RIM)
		glint.LightEmission = 1
		glint.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35 * s), NumberSequenceKeypoint.new(1, 0) })
		glint.Lifetime = NumberRange.new(0.8, 1.4)
		glint.Rate = if calm then 2 else 5
		glint.Speed = NumberRange.new(0.6, 1.6)
		glint.SpreadAngle = Vector2.new(180, 180)
		glint.Parent = core
		-- the "1 in ?" over the cage: a screen label sized as 7.5 x 2.4 studs at the tag (Step places it)
		local tag = part(model, Enum.PartType.Block, Vector3.new(0.2, 0.2, 0.2), BAR, 1)
		tag.Name = "Tag"
		tag.CFrame = base * CFrame.new(0, tall + 1.6 + 0.4 * s, 0)
		local bb = Instance.new("Frame")
		bb.Name = "Teaser" .. i
		bb.BackgroundTransparency = 1
		bb.AnchorPoint = Vector2.new(0.5, 0.5)
		bb.Visible = false
		bb.Parent = tags
		local label = UITheme.label(bb, { Name = "OneIn", Text = "1 in ???", Size = UDim2.fromScale(1, 0.62), Position = UDim2.fromScale(0.5, 0.36), Stroke = 0.12 })
		local sub = UITheme.label(bb, { Name = "Sub", Text = "", Size = UDim2.fromScale(0.8, 0.3), Position = UDim2.fromScale(0.5, 0.84), Color = GOLD })
		local pop = Instance.new("UIScale")
		pop.Parent = label
		cages[i] = {
			model = model, shade = shade, bits = bits, hl = hl, clouds = clouds, bars = bars, core = core, mist = mist, glint = glint,
			pet = if pet then pet.m else nil, fix = if pet then pet.fix else nil, face = face, show = math.huge,
			label = label, sub = sub, pop = pop, tag = tag, box = bb, base = base, s = s, lift = lift, r = r, tall = tall,
			teaser = math.max(1, math.floor(tonumber(slot.TeaserOneIn) or 1)), ramp = -1, last = 0, picked = false, open = false,
			phase = i * 1.7, tint = RGB(235, 240, 255),
		}
	end

	local function slotAt(ray: Ray): number?
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { folder }
		local hit = workspace:Raycast(ray.Origin, ray.Direction * 400, params)
		local inst: Instance? = if hit then hit.Instance else nil
		while inst and inst ~= folder do
			local s = inst:GetAttribute("Slot")
			if type(s) == "number" then
				return s
			end
			inst = inst.Parent
		end
		return nil
	end

	-- Day 21: the eyes are open: the teasers pop in one after another (before this the black and the blink hid nothing)
	function C.Wake()
		if awake then
			return
		end
		awake = true
		for i, c in cages do
			c.show = clock + 0.12 * (i - 1)
		end
	end

	-- starts the climb of a cage's counter (once; later peeks only pulse it)
	function C.Peek(i: number)
		local c = cages[i]
		if not c or c.open then
			return
		end
		if c.ramp < 0 then
			c.ramp = 0
			c.last = 0
			sfx("DiveWhoosh", { Volume = 0.22, Pitch = 1.5 })
		else
			c.pop.Scale = 1.12
		end
	end

	function C.SetPicked(i: number, on: boolean)
		local c = cages[i]
		if not c or c.open then
			return
		end
		c.picked = on
		for _, b in c.bars do
			b.Color = if on then GOLD else BAR
			b.Material = if on then Enum.Material.Neon else Enum.Material.Glass
			b.Transparency = if on then 0.15 else 0.3
		end
		c.hl.OutlineColor = if on then GOLD else RIM
		c.hl.OutlineTransparency = 0
		c.sub.Text = if on then "SAVING" else ""
		c.pop.Scale = 1.15
	end

	local conn = UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if processed or not awake then
			return
		end
		local t = input.UserInputType
		if t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch then
			return
		end
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local i = slotAt(cam:ScreenPointToRay(input.Position.X, input.Position.Y))
		if i and cages[i] and not cages[i].open then
			C.Peek(i)
			if C.OnTap then
				C.OnTap(i)
			end
		end
	end)

	function C.Step(dt: number)
		clock += dt
		-- hover: the mouse's ray each frame (touch has no hover: a tap peeks)
		local cam = workspace.CurrentCamera
		local now: number? = nil
		if cam and awake and UserInputService.MouseEnabled then
			local m = UserInputService:GetMouseLocation()
			now = slotAt(cam:ViewportPointToRay(m.X, m.Y))
		end
		if now ~= hovered then
			if hovered and cages[hovered] and not cages[hovered].open then
				cages[hovered].hl.OutlineTransparency = if cages[hovered].picked then 0 else 0.2
			end
			hovered = now
			if now and cages[now] and not cages[now].open then
				cages[now].hl.OutlineTransparency = 0
				C.Peek(now)
			end
		end
		if cam then -- the labels follow their cages on screen
			local vp = cam.ViewportSize
			local tall = 2 * math.tan(math.rad(cam.FieldOfView) / 2)
			for _, c in cages do
				local q, on = cam:WorldToViewportPoint(c.tag.Position)
				c.box.Visible = clock >= c.show and on and q.Z > 0.5 and q.Z < 250 and vp.X > 0 -- Day 21: after C.Wake
				if c.box.Visible and c.show > -math.huge and not c.open then -- Day 21: the pop-in, once
					c.show = -math.huge
					c.pop.Scale = 0.2
					sfx("TimingTick", { Volume = 0.16, Pitch = 1.5 })
				end
				if c.box.Visible then
					local pps = vp.Y / (tall * q.Z) -- pixels per stud there
					c.box.Position = UDim2.fromScale(q.X / vp.X, q.Y / vp.Y)
					c.box.Size = UDim2.fromScale(7.5 * pps / vp.X, 2.4 * pps / vp.Y)
				end
			end
		end
		for _, c in cages do
			if c.open then
				continue
			end
			-- trapped: it floats, sways and now and then strains against the bars
			local w = clock + c.phase
			local bob = if calm then 0 else 0.25 * c.s * math.sin(w * 1.6)
			local yaw = if calm then 0 else math.rad(14) * math.sin(w * 0.7) + math.rad(6) * math.sin(w * 3.1) * math.max(0, math.sin(w * 0.45))
			local body = c.base * CFrame.new(0, c.lift + bob, 0) * CFrame.Angles(0, yaw, 0)
			for _, b in c.bits do
				b.p.CFrame = body * CFrame.new(b.off)
			end
			if c.pet then -- Day 21: the species' model bobs and sways the same way, facing the player
				c.pet:PivotTo(c.face * CFrame.new(0, c.lift + bob, 0) * CFrame.Angles(0, yaw, 0) * c.fix)
			end
			-- the counter: climbs as an exponential to the teaser, shivers, settles on "N+"
			if c.ramp >= 0 and c.ramp < RAMP + STALL then
				c.ramp += dt
				local n: number
				if c.ramp < RAMP then
					local u = 1 - (1 - c.ramp / RAMP) ^ 3
					n = math.max(1, math.exp(math.log(c.teaser) * u))
					local k = math.floor(math.log10(math.max(n, 1)))
					if k > c.last then
						c.last = k
						sfx("TimingTick", { Pitch = 1.1 + 0.12 * k, Volume = 0.25 })
					end
				else
					n = c.teaser * (1 - 0.05 * math.random()) -- stuck: it will not go higher
				end
				c.label.Text = "1 in " .. M.Commas(n)
				c.tint = tintOf(n)
				c.label.TextColor3 = c.tint
				if c.ramp >= RAMP + STALL then
					c.label.Text = "1 in " .. M.Commas(c.teaser) .. "+"
					c.pop.Scale = 1.25
					c.hl.FillColor = FILL:Lerp(c.tint, 0.22)
					sfx("RingChime", { Volume = 0.25, Pitch = 1.2 })
				end
			elseif c.ramp < 0 then
				c.label.Text = "1 in ???"
				c.label.TextColor3 = RGB(235, 240, 255):Lerp(RIM, 0.5 + 0.5 * math.sin(clock * 3))
			end
			c.pop.Scale += (1 - c.pop.Scale) * math.min(1, dt * 10)
			-- the soft pulse, in the teaser's tint once it has one
			if c.ramp >= RAMP + STALL and not calm then
				c.hl.FillColor = FILL:Lerp(c.tint, 0.16 + 0.12 * (0.5 + 0.5 * math.sin(clock * 4 + c.phase)))
			end
		end
	end

	-- breaks cage i. saved: shatters in `color`, the silhouette goes (the real pet takes its place); else it crumbles grey
	-- and the counter shows what the pet really was (oneInText) before it fades
	function C.Open(i: number, saved: boolean, color: Color3, oneInText: string?)
		local c = cages[i]
		if not c or c.open then
			return
		end
		c.open = true
		c.mist.Enabled, c.glint.Enabled = false, false
		local centre = (c.base * CFrame.new(0, c.tall * 0.45, 0)).Position
		for _, b in c.bits do
			tween(b.p, 0.18, { Transparency = 1 })
		end
		c.hl.Enabled = false
		if c.pet then -- Day 21: gone at once, under the flash (with its cover off it would show its colours)
			c.pet:Destroy()
			c.pet = nil
		end
		for _, b in c.bars do
			if calm then
				tween(b, 0.4, { Transparency = 1 })
			else
				local out = (b.Position - centre) * Vector3.new(1, 0, 1)
				out = if out.Magnitude > 0.01 then out.Unit else Vector3.xAxis
				b.Color = if saved then color else GREY
				b.Material = Enum.Material.Glass
				b.Anchored = false
				b.AssemblyLinearVelocity = out * (16 + 10 * math.random()) + Vector3.yAxis * (10 + 8 * math.random())
				b.AssemblyAngularVelocity = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 18
				tween(b, 0.9, { Transparency = 1 })
			end
		end
		for _, cl in c.clouds do
			tween(cl, 0.55, { Transparency = 1, Size = cl.Size * 1.7 })
		end
		local flash = part(folder, Enum.PartType.Ball, Vector3.one, if saved then color else GREY, 0.15, Enum.Material.Neon)
		flash.CFrame = CFrame.new(centre)
		tween(flash, 0.4, { Size = Vector3.one * (2.6 * c.r), Transparency = 1 })
		sfx(if saved then "CloudShatter" else "CloudHit", { Volume = if saved then 0.6 else 0.4 })
		local function fade(time: number) -- the text and its outline (a UIStroke keeps its own transparency)
			for _, g in { c.label, c.sub } do
				tween(g, time, { TextTransparency = 1 })
				for _, k in g:GetChildren() do
					if k:IsA("UIStroke") then
						tween(k, time, { Transparency = 1 })
					end
				end
			end
		end
		if saved or not oneInText then
			fade(0.25)
		else
			-- where the pet was, not over the cage: the reveal's own odds take the top of the screen
			c.tag.CFrame = c.base * CFrame.new(0, c.lift + 0.5 * c.tall, 0)
			c.label.Text = oneInText
			c.label.TextColor3 = color
			c.sub.Text = "RAN AWAY"
			c.sub.TextColor3 = RGB(255, 120, 120)
			c.pop.Scale = 1.3
			task.delay(2.4, function()
				if c.label.Parent then
					fade(0.4)
				end
			end)
		end
		task.delay(1.2, function()
			for _, b in c.bars do
				b:Destroy()
			end
		end)
	end

	function C.Destroy()
		conn:Disconnect()
		folder:Destroy()
		tags:Destroy()
	end

	return C
end

return M
