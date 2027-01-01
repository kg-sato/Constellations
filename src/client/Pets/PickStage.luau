--!nocheck
-- PickStage (31 December 2026; owner: "have the picking section be higher quality and more cinematic. Remove the users character from the frame and have the 3 pets
-- as the main attraction"): the pick after a landing. He is not in it. Over the plain he fell on, in the eye of the storm, the three pets stand as giants on banks of
-- cloud and look down at the lens: dark shapes with the light behind them and eyes that burn in the colour of their rarity.
-- Colours and shapes go slowly from throne to throne (owner, 27 December: "so all of them have the color at a certain point") until he has chosen one; which one he gets
-- is the server's draw.
-- The rarer ones wear a light of their own (AURA), which goes with them. The pick's timer is the wind: it hisses (15 s), the thrones shake (25 s).
-- Stage space: origin = under the middle throne's front, the lens at +Z looking toward -Z, y 0 = where the outer two stand.
--   New(o) -> P       o = { Set, Zone, Slots, Landmark = a copy of the section's, Calm, Sfx, Pvc, Open = every throne shows its own pet (the Olympus Potion) }
--                     builds it out of the world; may stand ready long before it is seen
--   P.Sky()           its sky, a third of a second before On: so long the engine takes to show it
--   P.On(long)        behind closed clouds: it stands there with its own sky and light, and the lens begins its way in; long = with a look at each of them
--   P.View() -> CFrame, fov      P.Focus() -> distance, radius, how strong (for the picture's depth of field)      P.Step(dt)
--   P.Awake(on)       input: P.OnHover(i?), P.OnTap(i) = that one is chosen; P.OnTake() = so be it (Enter, Space or A on the chosen one; the button for it is
--                     UI/RescueUI's); arrows or a gamepad: left, right, A
--   P.ForceHover(i?)  (QA)      P.Pressure(0..1) over the pick's fuse      P.SetPicked(i, on)   chosen: it comes forward in a
--                     brighter light, the others step back; another one can still be tapped
--   P.Answer(i)       the pick is made: it rears and its storm flares, the wind takes the others, the lens rushes in; ANSWER seconds
--   P.Destroy()       everything goes, the game's own sky and light come back
-- Its storm is the fall's too (Pets/FallStage, FallAir; 31 December: one weather from the sky down to the pick):
--   NewSky() -> Sky   TurnSky(sky, space, right, up) = where its eye stands, degrees to the right of -Z and over the horizon      Light(look), Grade(look), Shade(look)
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Pets = script.Parent
local Client = Pets.Parent
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx"))
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine"))
local Air = require(Client:WaitForChild("Cine"):WaitForChild("BossStage")) -- mist, shafts, lightning, what flies past the lens
local CutsceneArt = require(Pets:WaitForChild("CutsceneArt"))
local FallLooks = require(Pets:WaitForChild("FallLooks"))
local WingFolds = require(Pets:WaitForChild("WingFolds"))

local M = {}

local V, CF, ANG, RGB, rad, sin, cos, PI, clamp = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.sin, math.cos, math.pi, math.clamp
local UP, WHITE, BLACK = Vector3.yAxis, Color3.new(1, 1, 1), Color3.new()
local FOV, FAR, LOW, PITCH, LIFT = 38, 43, 2.4, 8.5, 46 -- the lens; its way to the outer two, its height and tilt; how high over the plain
local T = math.tan(rad(FOV / 2))
local GAP, TALL = 0.31, 0.48 -- of the picture: from throne to throne, how much of its height a pet fills
local LEAST, BODY, WINGS = 0.2, 0.28, 0.38 -- of its width: the least and the most a pet takes, and the most with its wings spread (they come over the front of its arch)
local STEP, FADE, STEP_CALM, FADE_CALM = 2.9, 0.64, 3.8, 1.4 -- a pet stays on a throne, then the colours and shapes are over at the next one
local INK, LIT = RGB(104, 102, 128), RGB(214, 216, 236) -- a pet's own light and shade under these: in the dark, and while a bolt lights it
M.ANSWER = 0.68
-- the storm with an eye that the Aurora Wyrm comes out of (tools/boss_skies/AuroraWyrm.py, grey): the grade gives it the section's colour. The eye is painted at the zenith
local SKY = { Bk = "98490382696125", Dn = "124364512822651", Ft = "121261260094502", Lf = "126685073298319", Rt = "134758575806784", Up = "121857919661972" }
-- what a rarity wears: the light behind it, its rays, the solid things that circle over it (Assets.RevealWorlds.TierBits, or stars) and how many (owner, 27 December)
local AURA = {
	{ 0.42, 0.1, {}, 0 }, { 0.46, 0.14, {}, 0 }, { 0.5, 0.2, {}, 0 }, { 0.56, 0.3, {}, 0 }, { 0.62, 0.42, { "Cube" }, 4 }, { 0.66, 0.5, { "Cube" }, 6 },
	{ 0.7, 0.55, { "TileA", "TileB", "TileC" }, 6 }, { 0.75, 0.6, { "Sun", "Cube" }, 6 }, { 0.75, 0.65, { "Moon", "Crescent" }, 6 },
	{ 0.8, 0.7, { "CogA", "CogB" }, 6 }, { 0.8, 0.75, { "StoneA", "Cube", "StoneB", "Cube" }, 8 }, { 0.85, 0.8, { "ShardA", "ShardB", "ShardC" }, 6 },
	{ 0.9, 0.85, { "SliverA", "SliverB" }, 6 }, { 0.95, 0.9, { "Cube" }, 8 }, { 1, 1, { "CoalA", "CoalB", "CoalC" }, 6 },
}
-- the sea of cloud it all stands over: model, x, z, turn, how high its top lies
local SEA = {
	{ "T32", -96, -36, 20, -4 }, { "T35", -150, -110, 200, 2 }, { "T38", 92, -40, 80, -5 }, { "T41", 150, -124, 310, 3 }, { "T33", 0, -70, 140, -7 }, { "T36", -52, -120, 30, -1 }, { "T43", 62, -130, 250, 0 },
	{ "T34", -210, -200, 90, 8 }, { "T37", -110, -220, 160, 5 }, { "T40", 0, -190, 10, 1 }, { "T42", 110, -230, 70, 6 }, { "T44", 214, -190, 200, 9 },
	{ "T35", -60, -320, 120, 9 }, { "T38", 80, -330, 220, 11 }, { "T41", 200, -320, 330, 14 }, { "T33", 320, -290, 100, 18 },
}
-- the light it all stands in, for the section's colours (Pets/FallLooks); the sun stands low behind them: it draws their edges
function M.Light(look)
	local dusk = look.storm:Lerp(look.deep, 0.5)
	return { ClockTime = 12.9, Brightness = 2.4, ExposureCompensation = -0.1, FogEnd = 9000, Ambient = dusk:Lerp(RGB(44, 44, 76), 0.7), OutdoorAmbient = dusk:Lerp(RGB(50, 50, 84), 0.7),
		AtmosphereDensity = 0.36, AtmosphereColor = dusk, AtmosphereDecay = look.deep }
end
M.LATITUDE, M.DIFFUSE = -46, 0.12 -- (the bright sky filled their shadows)
function M.Grade(look)
	return { TintColor = WHITE:Lerp(look.rift, 0.35), Contrast = 0.2, Saturation = 0.1, Brightness = -0.03 }
end
function M.NewSky()
	local sky = Instance.new("Sky")
	sky.CelestialBodiesShown = false
	for f, id in SKY do
		sky["Skybox" .. f] = "rbxassetid://" .. id
	end
	return sky
end
function M.TurnSky(sky, space, right, up)
	local e = Air.Toward(right, up)
	local x, y, z = (space.Rotation * CFrame.fromAxisAngle(UP:Cross(e).Unit, math.acos(e.Y))):Inverse():ToOrientation()
	sky.SkyboxOrientation = -V(math.deg(x), math.deg(y), math.deg(z))
end
-- the edges of the picture lie in the dark: what is in the middle is the brightest thing in it
function M.Shade(look)
	local shade = Instance.new("ScreenGui")
	shade.Name, shade.DisplayOrder, shade.IgnoreGuiInset, shade.ScreenInsets, shade.ResetOnSpawn = "PickShade", 40, true, Enum.ScreenInsets.None, false
	for _, q in { { 0, 0, 0.3, 1, 0, 0.62 }, { 0.7, 0, 0.3, 1, 180, 0.62 }, { 0, 0, 1, 0.42, 90, 0.55 } } do
		local f, g = Instance.new("Frame"), Instance.new("UIGradient")
		f.Position, f.Size, f.BackgroundColor3, f.BorderSizePixel, f.Parent = UDim2.fromScale(q[1], q[2]), UDim2.fromScale(q[3], q[4]), look.deep:Lerp(BLACK, 0.7), 0, shade
		g.Rotation, g.Transparency, g.Parent = q[5], NumberSequence.new(1 - q[6], 1), f
	end
	return shade
end
local PAD = { [Enum.KeyCode.DPadLeft] = -1, [Enum.KeyCode.ButtonL1] = -1, [Enum.KeyCode.Left] = -1, [Enum.KeyCode.A] = -1,
	[Enum.KeyCode.DPadRight] = 1, [Enum.KeyCode.ButtonR1] = 1, [Enum.KeyCode.Right] = 1, [Enum.KeyCode.D] = 1 }
local TAKE = { [Enum.KeyCode.ButtonA] = true, [Enum.KeyCode.Return] = true, [Enum.KeyCode.Space] = true }

local byTier = {}
for _, r in PetsConfig.Rarities do
	byTier[r.Tier] = r
end

local function smooth(x)
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function span(x, a, b)
	return clamp((x - a) / (b - a), 0, 1)
end

local function ghost(name, size)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = name, size or V(0.2, 0.2, 0.2), 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	return p
end

-- how a pet stands before the lens. Its wings are spread where that leaves it nearly as large, else they are folded and do not count; a narrow one turns to its side and
-- grows until it is a fifth of the picture wide, a long one looks straight at us. Returns its turn (degrees from the lens), how large, how high its feet are over its
-- pivot, its wings spread or not, its width and height (tools/pick_fit_check.py)
local function fit(id, wide, high)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local src = assets and assets:FindFirstChild("Pets") and assets.Pets:FindFirstChild(id)
	if not src then
		return 25, 1, 0, true, 1, 1
	end
	local body, wings, pivot = {}, {}, src:GetPivot()
	for _, p in src:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			local at, h = pivot:ToObjectSpace(p.CFrame), p.Size / 2
			local list = if WingFolds[id] and (p.Name:find("Wing", 1, true) or p.Name:find("^Under") or p.Name:find("^Echo")) then wings else body
			for i = 0, 7 do
				table.insert(list, at * V(if i % 2 == 0 then h.X else -h.X, if i % 4 < 2 then h.Y else -h.Y, if i < 4 then h.Z else -h.Z))
			end
		end
	end
	local function try(lists, a, w, h)
		local x0, x1, y0, y1 = 1e3, -1e3, 1e3, -1e3
		for _, list in lists do
			for _, c in list do
				local x = c.X * cos(rad(a)) + c.Z * sin(rad(a))
				x0, x1, y0, y1 = math.min(x0, x), math.max(x1, x), math.min(y0, c.Y), math.max(y1, c.Y)
			end
		end
		return math.min(w / math.max(x1 - x0, 0.1), h / math.max(y1 - y0, 0.1)), y0, x1 - x0, y1 - y0
	end
	local best, turn, foot, span, tall = 0, 0, 0, 1, 1
	for _, a in { 34, 26, 18, 10 } do
		local k, y0, w, h = try({ body }, a, BODY * wide, high)
		if k > 1.04 * best then
			best, turn, foot, span, tall = k, a, y0, w, h
		end
	end
	best = math.max(best, math.min(LEAST * wide / span, 1.15 * high / tall))
	if #wings > 0 then
		local k, y0, w, h = try({ body, wings }, 14, WINGS * wide, 1.1 * high)
		if k > 0.8 * best then
			return 14, k, y0, true, w, h
		end
	end
	return turn, best, foot, false, span, tall
end

function M.New(o)
	local P, calm, pvc, sfx = { ANSWER = M.ANSWER }, o.Calm, o.Pvc, o.Sfx
	local few = FXKit.DeviceScale < 1 or UITheme.Motion.low
	local look = FallLooks.Of(o.Zone)
	local n = #o.Slots
	local cam = workspace.CurrentCamera
	local aspect = clamp(if cam and cam.ViewportSize.Y > 1 then cam.ViewportSize.X / cam.ViewportSize.Y else 16 / 9, 1.2, 2.4)
	local high = 2 * FAR * T -- of the picture, where the outer two stand
	local wide = high * aspect
	local gap, tall = (if n == 2 then 0.4 else GAP) * wide, TALL * high
	local S = o.Set * CF(0, LIFT, 0)
	local folder, hold = Instance.new("Folder"), ghost("Streams")
	folder.Name = "PickStage"
	hold.CFrame, hold.Parent = S, folder
	local w = { Space = S, Folder = folder, Hold = hold, Calm = calm }
	function w.Emitter(cf, size, spec)
		local p = ghost("Emitter", size)
		p.CFrame, p.Parent = S * cf, folder
		spec.shape, spec.style, spec.rate = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume, (spec.rate or 10) * FXKit.DeviceScale
		return FXKit.emitter(p, spec)
	end
	local dusk = look.storm:Lerp(look.deep, 0.5)
	P.Cover = dusk -- the light on the clouds that close before it (UI/CloudCover)
	local function piece(name, cf, k, color)
		local src = CutsceneArt.FilmCloud(name)
		if not src then
			return nil
		end
		local p = src:Clone()
		p.Size, p.Color, p.CFrame, p.CastShadow, p.Parent = src.Size * k, color, S * cf, false, folder
		return { p = p, at = cf, size = p.Size }
	end
	local dark = ghost("Below", V(260, 40, 3)) -- between the feet of the banks the sun glares on the cloud far below: this stands before it
	dark.Transparency, dark.Material, dark.Color = 0, Enum.Material.SmoothPlastic, look.deep:Lerp(BLACK, 0.5)
	dark.CFrame, dark.Parent = S * CF(0, -24, -13), folder
	for i, q in SEA do
		local src = CutsceneArt.FilmCloud(q[1])
		if src and not (few and i % 3 == 0) then
			piece(q[1], CF(q[2], q[5] - 0.5 * src.Size.Y, q[3]) * ANG(0, rad(q[4]), 0), 1.05, if q[3] > -80 then look.deep:Lerp(BLACK, 0.5) else dusk:Lerp(look.pale, 0.05 + 0.1 * span(-q[3], 60, 330)))
		end
	end

	local mark = o.Landmark -- a dark shape in the depth, between the middle and the right one, its foot in the clouds
	if mark then
		local _, size = mark:GetBoundingBox()
		mark:ScaleTo(mark:GetScale() * math.min(84 / size.Y, 120 / math.max(size.X, size.Z)))
		local box, now = mark:GetBoundingBox()
		mark:PivotTo(S * CF(0.5 * gap * 300 / FAR + 12, 0.5 * now.Y - 6, -260) * box.Rotation * box:ToObjectSpace(mark:GetPivot()))
		for _, d in mark:GetDescendants() do
			if d:IsA("BasePart") then
				d.CastShadow = false
				if d:IsA("MeshPart") then
					d.TextureID = ""
				end
				d.Color = look.deep:Lerp(look.storm, if d.Material == Enum.Material.Neon then 0.9 else 0.35)
			elseif d:IsA("SurfaceAppearance") then
				d:Destroy()
			elseif d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Light") then
				d.Enabled = false
			end
		end
		mark.Parent = folder
	end

	------------------------------------------------------------------------------------------------ the thrones
	local thrones, stone = {}, look.storm:Lerp(look.deep, 0.35):Lerp(RGB(104, 102, 122), 0.5) -- (half grey: the light of each rarity keeps its own colour on it)
	local art = ReplicatedStorage:FindFirstChild("Assets")
	art = art and art:FindFirstChild("Cutscene")
	for i = 1, n do
		local c = i - (n + 1) / 2
		local mid = n == 3 and i == 2
		local at = if mid then V(0, 1.6, -5) else V(c * gap, 0, 0)
		local e = { at = at, k = if mid then (FAR + 5) / FAR else 1, hover = 0, flare = 0, back = 0, near = 0, picked = false, ring = {} }
		do -- tools/art/storm_blocks.py PickThrone: a bank, and two torn strips of cloud round the light
			local src = art and art:FindFirstChild("PickThrone")
			local k = 0.9 * gap / 16.3 * e.k
			for _, d in if src then src:GetChildren() else {} do
				if d:IsA("MeshPart") then
					local q = d:Clone()
					q.Anchored, q.CanCollide, q.CanTouch, q.CanQuery, q.CastShadow = true, false, false, false, false
					q.Size, q.Parent = d.Size * k, folder
					q.Color = if o.Slots[i].God == true then RGB(255, 196, 92) elseif d.Name == "Bank" then stone else stone:Lerp(look.pale, 0.6) -- (the Olympus Potion's is golden)
					table.insert(e.ring, { p = q, at = CF(at + d.Position * k), size = q.Size })
				end
			end
		end
		local hit = ghost("Hit", V(0.97 * gap, 1.55 * tall, 6))
		hit.CanQuery, hit.CFrame, hit.Parent = true, S * CF(at + V(0, 0.42 * tall, 2)), folder
		hit:SetAttribute("Slot", i)
		e.hit = hit
		e.shaft = Air.Shafts(w, { Color = look.rift, W0 = 9, W1 = 34 })
		e.shaft.At(at + V(6 * c - 4, 60, -26), at + V(0, -4, -6))
		for m, a in { 48, 132 } do -- where small lightning runs, at the torn ends
			e["Tip" .. m] = at + V(8.4 * cos(rad(a)), 7.2 + 8.4 * sin(rad(a)), -4.5) * 0.9 * gap / 16.3 * e.k
		end
		-- the storm that takes a pet away and gives the next one back: heaps of blocks in a whirl, close before it
		local veil, gui = ghost("Veil"), Instance.new("BillboardGui")
		gui.LightInfluence, gui.Size, gui.Enabled, gui.Parent = 0, UDim2.fromScale(1.5 * gap, 1.5 * gap), false, veil
		veil.CFrame, veil.Parent = S * CF(at + V(0, 0.48 * tall, 7)), folder
		e.gui, e.veil = gui, {}
		for m, q in { { 0.5, 0.5, 1 }, { 0.36, 0.36, 0.7 }, { 0.62, 0.66, 0.6 }, if few then nil else { 0.64, 0.4, 0.66 }, if few then nil else { 0.42, 0.68, 0.62 } } do
			local l = Instance.new("ImageLabel")
			l.BackgroundTransparency, l.Image, l.ImageColor3 = 1, UITheme.asset("vfx_nebula") or "", stone:Lerp(look.pale, 0.16 - 0.03 * m)
			l.AnchorPoint, l.Position, l.Size, l.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(q[1], q[2]), UDim2.fromScale(q[3], q[3]), gui
			e.veil[m] = l
		end
		thrones[i] = e
	end
	------------------------------------------------------------------------------------------------ the pets
	local pets = {}
	local bits = ReplicatedStorage:FindFirstChild("Assets")
	bits = bits and bits:FindFirstChild("RevealWorlds")
	bits = bits and bits:FindFirstChild("TierBits")
	local function cast() -- behind the clouds, just before they are seen: three more of them would live through the whole fall
		for i, slot in o.Slots do
			local tier = clamp(math.floor(tonumber(slot.Tier) or 1), 1, #AURA)
			local color, q = byTier[tier].Color, AURA[tier]
			local turn, k, foot, open = fit(slot.SpeciesId, wide, tall)
			local folds = WingFolds[slot.SpeciesId] ~= nil
			local p = { color = color, tier = tier, turn = turn, foot = foot * k, open = open, ink = {}, glows = {}, eyes = {}, halos = {}, seen = 0, shown = -1, lit = 0, q = q, over = {}, id = slot.SpeciesId }
			p.m = pvc.SpawnAerialPet({ SpeciesId = slot.SpeciesId, Scale = k, Rarity = "Common", MutMod = "None" }, S * CF(0, -300, 0), 0, { Walk = true, GroundY = S.Y - 300 })
			if p.m then
				pvc.SetRevealAir(p.m, not folds and p.m:GetAttribute("Flying") == true)
				pvc.SetRevealWings(p.m, open)
				for _, d in p.m:GetDescendants() do
					if d:IsA("BasePart") and d.Name ~= "Root" then
						local kind = d:GetAttribute("Kind")
						if kind ~= "glow" then
							if d:IsA("MeshPart") then
								d.TextureID = "" -- a texture hides the part's own colour
							end
							d.Material, d.Reflectance = Enum.Material.SmoothPlastic, 0
							table.insert(p.ink, d)
						elseif d.Name:find("^Head%w*Glow") or d.Name:find("Eye", 1, true) then
							table.insert(p.eyes, d)
							table.insert(p.halos, Shine.Halo(d, { Color = color, Size = 2.3 * math.max(d.Size.X, d.Size.Z), Alpha = 0.85 }))
						else
							table.insert(p.glows, d)
						end
					elseif d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("Highlight") or d:IsA("Beam") or d:IsA("Trail") then
						d.Enabled = false
					elseif d:IsA("SurfaceAppearance") then
						d:Destroy()
					end
				end
			end
			-- the light from behind on its edge, and one dark over its own colours, for those are the reveal's to tell; its eyes and what glows stay out of it
			local edge, body = Instance.new("Highlight"), Instance.new("Model")
			body.Name, body.Parent = "Dark", p.m
			for _, d in p.ink do
				d.Parent = body
			end
			edge.FillColor, edge.OutlineColor, edge.DepthMode, edge.Adornee, edge.Parent = RGB(14, 10, 30), color:Lerp(WHITE, 0.15), Enum.HighlightDepthMode.Occluded, body, folder
			p.edge = edge
			-- the light behind it, and what circles over it
			local host, gui = ghost("Aura"), Instance.new("BillboardGui")
			gui.LightInfluence, gui.Size, gui.Brightness = 0, UDim2.fromScale(1.7 * gap, 1.7 * gap), 1.5
			local function light(image)
				local l = Instance.new("ImageLabel")
				l.BackgroundTransparency, l.ImageTransparency, l.Image = 1, 1, UITheme.asset(image) or ""
				l.AnchorPoint, l.Position, l.Size, l.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), gui
				return l
			end
			local hue, full, bright = color:ToHSV()
			p.pool = Color3.fromHSV(hue, math.min(0.95, full * (if full < 0.35 then 2.2 else 1.3)), math.max(bright, 0.95)) -- a saturated pool of its colour
			p.rainbow = full < 0.02 -- (Supreme is white: its card is a rainbow)
			p.rays, p.glow, p.core = light("ui_rays"), light("vfx_glow"), light("vfx_glow")
			p.core.Size, p.rays.ImageColor3 = UDim2.fromScale(0.5, 0.5), p.pool:Lerp(WHITE, 0.25)
			gui.Parent, host.Parent, p.host = host, folder, host
			p.lamp = Instance.new("PointLight")
			p.lamp.Color, p.lamp.Range, p.lamp.Shadows, p.lamp.Brightness, p.lamp.Parent = p.pool, 24, false, 0, host
			p.sides = {}
			for m, spot in { { -0.5, 0.72, -3.4, 13 }, { 0.5, 0.72, -3.4, 13 }, { 0, -0.12, 8, 10 } } do -- left, right, and from below before it
				local a, l = Instance.new("Attachment"), Instance.new("PointLight")
				a.Parent = hold
				l.Color, l.Range, l.Shadows, l.Brightness, l.Parent = if m < 3 then p.pool else look.pale, spot[4], false, 0, a
				p.sides[m] = { a = a, l = l, at = V(spot[1] * 0.62 * gap, spot[2] * tall, spot[3]) }
			end
			for m = 1, math.min(q[4], 4) do
				local name = q[3][(m - 1) % #q[3] + 1]
				local star = name == "Cube"
				local src = if star then (CutsceneArt.FilmCloud("Star")) elseif bits then bits:FindFirstChild(name) else nil
				if src then
					local b = src:Clone()
					b.Material = Enum.Material.SmoothPlastic
					b.Color = if star then WHITE:Lerp(color, 0.3) elseif name == "Sun" then RGB(196, 128, 44) else b.Color
					b.Anchored, b.CanCollide, b.CanTouch, b.CanQuery, b.CastShadow = true, false, false, false, false
					local size = (if star then 1.8 elseif name == "Sun" then 1.7 else 2.4) / math.max(b.Size.X, b.Size.Y, b.Size.Z)
					b.LocalTransparencyModifier, b.Parent = 1, folder
					table.insert(p.over, { p = b, size = b.Size * size })
				end
			end
			pets[i] = p
		end
	end

	------------------------------------------------------------------------------------------------ the air: low mist, slow dust before the lens, far lightning
	local mists = { Air.Mist(w, { High = 26, Color = dusk:Lerp(look.pale, 0.45), Speed = 0.02, Tile = 200 }), Air.Mist(w, { High = 13, Color = dusk:Lerp(look.pale, 0.34), Speed = -0.03, Tex = "vfx_fog", Tile = 120 }) }
	mists[1].At(V(-1.3 * wide, -1, -22), V(1.3 * wide, -1, -22), 2)
	mists[2].At(V(-wide, -5.5, 9), V(wide, -5, 9), 0.6)
	local dust = Air.Near(w, { Wind = V(5, 1.5, 0), Color = look.rift, Streaks = 0, Blobs = 3 })
	local stroke, arcs = Air.Strike(w, { Color = look.bolt }), Air.Arcs(w, if few then 2 else 4, { Color = look.bolt })
	local fill = ghost("Fill") -- a little light from the front on one side: dark, but never a cut-out
	fill.CFrame, fill.Parent = S * CF(-14, 15, 22), folder
	local front = Instance.new("PointLight")
	front.Color, front.Range, front.Brightness, front.Shadows, front.Parent = look.pale, 60, 0.12, false, fill
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name = "PickGrade"
	for k, v in M.Grade(look) do
		grade[k] = v
	end
	local sky, shade = M.NewSky(), M.Shade(look)
	sky.Name = "PickSky"
	task.spawn(FXKit.load, { sky })
	M.TurnSky(sky, S, 0, 17)

	------------------------------------------------------------------------------------------------ on and off
	local on, clock, from, long = false, 0, 0, false
	local was, skies = nil, {}
	function P.Sky()
		local storm = Lighting:FindFirstChild("StormSky") -- the fall's own, with the same pictures: it stays up, so nothing jumps
		if storm then
			sky:Destroy()
			sky = storm
			sky.Name = "PickSky"
			M.TurnSky(sky, S, 0, 17)
		end
		for _, s in Lighting:GetChildren() do
			if s:IsA("Sky") and s ~= sky then
				s.Parent = nil
				table.insert(skies, s)
			end
		end
		sky.Parent = Lighting
	end
	function P.On(slow)
		cast()
		on, from, long = true, clock, slow == true and not calm
		was = { snap = LightingFx.Capture(), lat = Lighting.GeographicLatitude, air = Lighting.EnvironmentDiffuseScale, held = LightingFx.SuspendClockHold(true, 0) }
		P.Sky() -- (again: the fall has just put the game's own back)
		grade.Parent, folder.Parent, shade.Parent = Lighting, workspace, Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
		LightingFx.TweenTo(M.Light(look), 0)
		Lighting.EnvironmentDiffuseScale, Lighting.GeographicLatitude = M.DIFFUSE, M.LATITUDE
		P.Step(0)
		for _ = 1, 40 do -- they have stood there for a while: a new one lifts its head and settles first
			pvc.StepReveal(0.05)
		end
	end

	------------------------------------------------------------------------------------------------ input
	local awake, hovered, forced = false, nil, nil
	local function slotAt(ray)
		local params = RaycastParams.new()
		params.FilterType, params.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { folder }
		local r = workspace:Raycast(ray.Origin, ray.Direction * 400, params)
		return if r then r.Instance:GetAttribute("Slot") else nil
	end
	local function tap(i)
		if i and awake and P.OnTap then
			P.OnTap(i)
		end
	end
	local function setHover(i)
		if i == hovered then
			return
		end
		hovered = i
		if i then
			sfx("UIClick", { Volume = 0.22, Pitch = 1.3 })
			sfx("BreathIn", { Volume = 0.22, Pitch = 0.6 }) -- a large animal
		end
		for k, q in pets do
			if q.m then
				pvc.SetRevealWings(q.m, q.open or q.place == i)
			end
		end
		if P.OnHover then
			P.OnHover(i)
		end
	end
	local conn = UserInputService.InputBegan:Connect(function(input, processed)
		local kind = input.UserInputType
		if not awake then
			return
		end
		if kind == Enum.UserInputType.Gamepad1 or kind == Enum.UserInputType.Keyboard and not processed then -- (a gamepad: other parts of the game listen to these buttons too)
			if TAKE[input.KeyCode] then
				if forced and not thrones[forced].picked then
					tap(forced)
				elseif P.OnTake then
					P.OnTake()
				end
			elseif PAD[input.KeyCode] then
				forced = clamp((forced or (n + 1) // 2) + (if forced then PAD[input.KeyCode] else 0), 1, n)
			end
		elseif (kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch) and not processed and workspace.CurrentCamera then
			local i = slotAt(workspace.CurrentCamera:ScreenPointToRay(input.Position.X, input.Position.Y))
			if kind == Enum.UserInputType.Touch and i then
				setHover(i)
			end
			tap(i)
		end
	end)
	function P.Awake(yes)
		awake = yes
		forced = if yes and string.find(UserInputService:GetLastInputType().Name, "Gamepad") then (n + 1) // 2 else nil -- it has no pointer: it begins on the middle one
	end
	function P.ForceHover(i)
		forced = i
	end
	local pressure, hiss = 0, false
	function P.Pressure(k)
		pressure = clamp(k, 0, 1)
	end
	function P.SetPicked(i, yes)
		thrones[i].picked = yes
	end
	local answer, answerAt = nil, 0
	function P.Answer(i)
		answer, answerAt, awake = i, clock, false
		for _, q in pets do
			if q.m and q.place == i then
				pvc.SetRevealWings(q.m, true)
				if not calm and not pvc.PlayPetMove(q.m, true) then
					pvc.SetRevealPose(q.m, "hop", 0.12)
				end
			end
		end
	end

	------------------------------------------------------------------------------------------------ the lens (stage space)
	local EYE = V(0, LOW, FAR)
	local lean, leanX = 0, 0
	local function rest()
		local k = if calm then 0 else 1
		local eye = EYE + V(1.1 * sin(0.31 * clock), 0.45 * sin(0.43 * clock + 1), 0.7 * sin(0.23 * clock)) * k
		local aim = eye + V(-0.012 * FAR * sin(0.31 * clock) * k, FAR * math.tan(rad(PITCH + 1.6 * span(aspect, 1.78, 2.2))), -FAR)
		eye += V(0.09 * leanX * lean, 0.1 * lean, -1.8 * lean)
		return eye, aim + V(0.17 * leanX * lean, 0, 0), FOV - 0.6 * lean
	end
	-- the long way in: a look at each of them, then back to where all three are seen
	local function way(u)
		local a, b = thrones[1].at, thrones[n].at
		local m = thrones[math.ceil(n / 2)].at
		local h = 0.55 * tall
		local eye, aim = rest()
		local keys = { { a + V(5, 1.5, 21), a + V(0, h, 0) }, { a + V(3, 1.8, 20), a + V(1, h, 0) }, { m + V(-1, 1.6, 22), m + V(0, h, 0) }, { b + V(-3, 1.8, 20), b + V(-1, h, 0) }, { eye, aim }, { eye, aim } }
		local f = clamp(u, 0, 1) * 3 + 2
		local i = math.min(math.floor(f), 4)
		local s = f - i
		local function curve(j)
			local p0, p1, p2, p3 = keys[math.max(i - 1, 1)][j], keys[i][j], keys[i + 1][j], keys[math.min(i + 2, 6)][j]
			return 0.5 * (2 * p1 + (p2 - p0) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (3 * p1 - p0 - 3 * p2 + p3) * s * s * s)
		end
		return curve(1), curve(2)
	end
	P.IN = { 0.68, 2.1 } -- seconds until all three are in their place, short and long
	function P.View()
		local eye, aim, fov = rest()
		local t = clock - from
		if long and t < P.IN[2] then
			eye, aim = way(1 - (1 - t / P.IN[2]) ^ 1.25)
		elseif not calm and t < P.IN[1] then
			local u = (1 - t / P.IN[1]) ^ 3
			eye += V(0, -1.2, 15) * u
			aim += V(0, 3, 0) * u
		end
		if answer then
			local u = clamp((clock - answerAt) / M.ANSWER, 0, 1.25) ^ 1.8
			local at = thrones[answer].at + V(0, 0.5 * tall, 0)
			if not calm then
				eye, aim = eye:Lerp(at + V(0, 0, 13), math.min(0.9 * u, 1)), aim:Lerp(at, math.min(1.6 * u, 1))
			end
		end
		return S * CFrame.lookAt(eye, aim), fov
	end
	function P.Focus()
		return FAR - 1.8 * lean, 5 + 14 * (1 - lean), 0.12 + 0.4 * lean
	end

	------------------------------------------------------------------------------------------------ every frame
	local turned, wander, over = 0, 0, 0
	local moved, movedTo = {}, {}
	local crackleAt, strikeAt, strikeOn = 1.2, 1.6, 1
	local haze = look.deep:Lerp(look.storm, 0.3)
	local function tone(p, dark, lit, k, burn)
		local key = string.format("%.2f %.2f %.2f %.2f", dark, lit, k, burn)
		if key == p.shown then
			return
		end
		p.shown = key
		local ink, seen = INK:Lerp(BLACK, dark):Lerp(LIT, lit), 1 - k
		for _, d in p.ink do
			d.Color, d.LocalTransparencyModifier = ink, seen
		end
		for _, d in p.glows do
			d.Color, d.LocalTransparencyModifier = RGB(30, 26, 48):Lerp(p.color, 0.05 + 0.25 * burn + 0.3 * lit), seen
		end
		p.edge.FillColor = RGB(14, 10, 30):Lerp(haze, 1.4 * dark)
		p.edge.OutlineTransparency, p.edge.FillTransparency = 1 - k * (1 - 0.7 * dark), 1 - k * (0.5 + 0.25 * dark - 0.44 * lit)
		for i, d in p.eyes do
			d.Color, d.LocalTransparencyModifier = BLACK:Lerp(p.color:Lerp(WHITE, 0.12), 0.15 + 0.85 * burn), seen
			p.halos[i].Show(k * burn)
		end
	end
	local function tick20(x)
		return math.floor(20 * x + 0.5) / 20
	end
	function P.Step(dt)
		clock += dt
		if not on then
			return
		end
		local lens = workspace.CurrentCamera
		-- the pointer
		local point = nil
		if awake then
			local now = forced
			if not now and lens and UserInputService.MouseEnabled and Players.LocalPlayer:GetAttribute("UIModalOpen") ~= true then
				local m = UserInputService:GetMouseLocation()
				local ray = lens:ViewportPointToRay(m.X, m.Y)
				now = slotAt(ray)
				local a, d = S:PointToObjectSpace(ray.Origin), S:VectorToObjectSpace(ray.Direction)
				point = if d.Z < -0.1 then a + d * ((a.Z - 16) / -d.Z) else nil
			elseif not now then
				now = hovered
			end
			setHover(now)
		end
		local chosen, both = nil, false
		for i, c in thrones do
			both = both or c.picked and chosen ~= nil
			chosen = if c.picked then i else chosen
		end
		local to = if both then nil else hovered or chosen -- (two chosen: it leans to neither, or the other one goes out of the picture)
		lean += ((if to and not calm and not answer then 1 else 0) - lean) * math.min(1, 6 * dt)
		if to then
			leanX += (thrones[to].at.X - leanX) * math.min(1, 6 * dt)
		end
		-- the wind: from half the fuse on
		local h = if awake then smooth((pressure - 0.5) / 0.5) else 0
		if h > 0.01 then
			hiss = true
			sfx("WindHiss", { Volume = 0.12 + 0.4 * h, Pitch = 0.9 + 0.3 * h })
		elseif hiss then
			hiss = false
			sfx("WindHiss", { Stop = true })
		end
		if awake and not calm and clock > crackleAt then
			crackleAt = clock + 2.8 - 1.8 * pressure
			sfx("CloudCrackle", { Volume = 0.14 + 0.2 * pressure, Pitch = 1 + 0.2 * sin(7 * clock) })
		end
		-- colours and shapes go from throne to throne, as long as he has chosen none (2027-01-01: then all stay where they are, and a change under way ends)
		if not o.Open and n > 1 and not answer then
			local step, fade = if calm then STEP_CALM else STEP, if calm then FADE_CALM else FADE
			local left = fade - (wander % step - (step - fade)) -- seconds of the running change still to come; more than all of them = none runs
			wander += if not chosen then dt elseif left < fade then math.min(3 * dt, left) else 0
			local at = wander / step
			over = smooth((at % 1 * step - (step - fade)) / fade)
			turned = math.floor(at) + (if over >= 0.5 then 1 else 0)
		elseif answer then
			over = 0
		end
		local seen, whirl = smooth((math.abs(2 * over - 1) - 0.03) / 0.2), smooth((1 - math.abs(2 * over - 1)) / 0.6) -- (it goes and comes behind the whirl; no throne is empty for longer than a blink)
		-- a far stroke now and then: it lights one of them, so that one sees what it is made of
		local flash = 0
		if not calm then
			if clock > strikeAt + 1 then
				strikeAt, strikeOn = clock + 2.6 + 1.4 * math.noise(clock, 3.3), strikeOn % n + 1
			end
			local c = thrones[strikeOn].at
			flash = stroke.Play(clock, strikeAt, c + V(24, 74, -120), c + V(10, 2, -120))
		end
		table.clear(moved)
		table.clear(movedTo)
		for i, c in thrones do
			c.hover += ((if hovered == i or c.picked or answer == i then 1 else 0) - c.hover) * math.min(1, 7 * dt)
			local other = (hovered ~= nil or chosen ~= nil or answer ~= nil) and (hovered ~= i or chosen ~= nil) and not c.picked and answer ~= i
			c.near += ((if c.picked and not answer then 1 else 0) - c.near) * math.min(1, 8 * dt)
			c.back += ((if other then 1 else 0) - c.back) * math.min(1, 5 * dt)
			c.gone = if answer and answer ~= i then clamp((clock - answerAt) / 0.5, 0, 1) else 0
			c.flare = if answer == i then smooth((clock - answerAt) / 0.3) else c.near * (0.5 + 0.1 * sin(4 * clock))
			c.off = if calm then Vector3.zero else V((if c.at.X < (if answer then thrones[answer].at.X else 0) then -16 else 16) * c.gone ^ 2, 5 * c.gone ^ 2, 5 * c.near - 7 * c.back - 26 * c.gone ^ 2)
			local shake = if calm then 0 else 0.25 * smooth((pressure - 0.5) * 2)
			local key = string.format("%.2f %.2f %.2f", c.off.X, c.off.Z, shake)
			if key ~= c.key or shake > 0 then
				c.key = key
				for k, q in c.ring do
					table.insert(moved, q.p)
					table.insert(movedTo, S * (q.at + c.off + V(shake * sin(31 * clock + k), shake * sin(37 * clock + 2 * k), 0)))
				end
			end
			local storm = math.max(whirl, smooth(4 * c.gone) * (1 - smooth(1.6 * c.gone - 0.6)))
			c.gui.Enabled = storm > 0.02
			if c.gone > 0 then
				c.gui.StudsOffsetWorldSpace = S:VectorToWorldSpace(c.off)
			end
			for m, l in if storm > 0.02 then c.veil else {} do
				l.ImageTransparency, l.Rotation = 1 - storm, (if m % 2 == 0 then 1 else -1) * (if calm then 8 else 46) * (over + 3 * c.gone) + 70 * m + 31 * i
			end
			c.shaft.Show(tick20(0.75 + 0.25 * c.hover - 0.4 * c.back))
		end
		for i, p in pets do
			local place = (i - 1 + turned) % n + 1
			local c = thrones[place]
			local fresh = p.place ~= place
			p.place = place
			local k = tick20((if n > 1 then seen else 1) * (1 - smooth(6 * c.gone - 1)))
			local rear = if answer == place and not calm then sin(PI * clamp((clock - answerAt) / 0.7, 0, 1)) else 0
			local at = c.at + c.off
			local yaw = math.atan2(-c.at.X, FAR) - (if c.at.X > 1 or (c.at.X > -1 and i % 2 == 0) then 1 else -1) * rad(p.turn) -- to the lens, and from there turned in to the middle
			if p.m then
				local cf = S * CF(at + V(0, -p.foot * c.k, 0)) * ANG(0, PI + yaw, 0) * ANG(0.2 * rear, 0, 0)
				if cf ~= p.cf then
					p.cf = cf
					pvc.MoveRevealPet(p.m, cf, true)
					pvc.KeepRevealYaw(p.m)
				end
				if lens then
					local glance = V(9 * math.noise(0.35 * clock, 7 * i), 4 * math.noise(0.4 * clock, 3 * i, 5), 0)
					pvc.SetRevealLook(p.m, S * (EYE + V(0, -5 + 7 * c.hover, 0) + (if point then V(clamp(0.8 * point.X, -18, 18), clamp(0.6 * (point.Y - LOW), -5, 6), 0) else glance)))
				end
				if fresh then
					pvc.SetRevealWings(p.m, p.open or hovered == place)
				end
				tone(p, tick20(0.55 * c.back), tick20(if place == strikeOn then 0.5 * flash else 0.08 * flash), k, tick20(if fresh then 0 else clamp((k - 0.5) * 2, 0, 1) * (0.72 + 0.28 * c.hover) * (1 - 0.6 * c.back)))
			end
			-- its light, behind it
			local col = (if p.rainbow then Color3.fromHSV((0.07 * clock) % 1, 0.62, 1) else p.pool):Lerp(WHITE, 0.4 * c.flare)
			local s = (0.35 + 0.65 * k) * (1 - 0.45 * c.back) * (1 - c.gone)
			p.host.CFrame = S * CF(at + V(0, 0.72 * tall, -4.2))
			local lit = if o.Slots[place].God == true then RGB(255, 206, 120) else col -- a golden throne stays gold
			p.glow.ImageTransparency = 1 - clamp((0.5 + 0.4 * p.q[1] + 0.2 * c.hover + 0.4 * c.flare) * s, 0, 1)
			p.core.ImageTransparency = 1 - clamp((0.75 + 0.25 * c.hover) * s, 0, 1)
			p.core.ImageColor3 = col:Lerp(WHITE, 0.35)
			for m, q in p.sides do
				q.a.Position = at + q.at
				q.l.Color = if m < 3 then lit else q.l.Color
				q.l.Brightness = (if m < 3 then 4.5 + 3 * c.hover else 0.3 + 0.3 * c.hover) * k * (1 - 0.6 * c.back) * (1 - c.gone)
			end
			p.rays.ImageTransparency = 1 - clamp((0.75 * p.q[2] + 0.2 * c.hover + 0.5 * c.flare) * s, 0, 1)
			p.glow.ImageColor3 = col
			p.rays.Rotation = (if calm then 1 else 7) * clock
			p.lamp.Color, p.lamp.Brightness = lit, (1 + 1 * c.hover + 2.4 * c.flare) * s
			for m, b in p.over do
				local a = 2 * PI * m / #p.over + (if calm then 0.08 else 0.26) * clock
				local there = tick20(k * (1 - c.gone) * c.hover) -- only over the one he points at
				b.p.LocalTransparencyModifier, b.p.Size = if there > 0.05 then 0 else 1, b.size * math.max(there, 0.05)
				table.insert(moved, b.p)
				table.insert(movedTo, S * CF(at + V(0.44 * gap * cos(a), 1.12 * tall + 0.5 * sin(2 * a), 0.3 * gap * sin(a) - 3)) * ANG(0.3, 0.5 * clock + m, 0.25))
			end
		end
		workspace:BulkMoveTo(moved, movedTo, Enum.BulkMoveMode.FireCFrameChanged)
		mists[1].Show(0.8)
		mists[2].Show(0.75)
		dust(not few)
		local tips = {}
		for i, c in thrones do
			if c.gone == 0 and (not hovered or hovered == i) then
				table.insert(tips, c.Tip1)
				table.insert(tips, c.Tip2)
			end
		end
		arcs.Play(clock, if #tips > 0 then tips else { UP }, 5.5, if #tips > 0 and not calm then 0.8 else 0, EYE, if hovered then 0.5 else 0.22)
		pvc.StepReveal(dt)
	end

	function P.Destroy()
		conn:Disconnect()
		if hiss then
			sfx("WindHiss", { Stop = true })
		end
		for _, p in pets do
			if p.m then
				pvc.RemoveRevealPet(p.m)
			end
		end
		folder:Destroy()
		sky:Destroy()
		grade:Destroy()
		shade:Destroy()
		for _, s in skies do
			pcall(function() -- (the fall's own is gone with it)
				s.Parent = Lighting
			end)
		end
		if was then
			Lighting.GeographicLatitude, Lighting.EnvironmentDiffuseScale = was.lat, was.air
			LightingFx.TweenTo(was.snap, 0)
			if not was.held then
				LightingFx.SuspendClockHold(false, 0)
			end
			was = nil
		end
	end
	return P
end

return M
