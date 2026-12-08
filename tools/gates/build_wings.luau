--!nocheck
-- build_wings (coordinator, Edit; Day 2 P3): rebuilds ReplicatedStorage.Assets.Wings.<WingId> as the X-silhouette rig of
-- docs/Wing_Reference_Brief.md from the tier's baked shell (tools/art/wing_tiers.py, staged by tools/wing_tiers_swap.py
-- in ServerStorage.QA_Keep.WingTiers.<WingId> with WingL / WingR placed against an UpperTorso at the origin):
--   Root (shoulder joint, AttachCFrame on the template), TopL/TopR (the source pair), BottomL/BottomR (the opposite top
--   half turned 180 degrees about the forward axis, 0.6 of the top), T6 also MidL/MidR (0.45, flatter).
-- Every flapping part carries a Vector3 attribute "Hinge" (Root space) for HubServer.AttachWing's Motor6D "Flap" and a
-- string attribute "Layer" (Top / Bottom / Mid) for Flight/WingMotion's phase-lagged ripple. Tier extras are children:
-- ParticleEmitters (sparkle, crackle, star), T4 "Thruster" parts whose emitters named "Thrust" fire in flight, T5 a
-- moonstone ring part with attribute Spin (rad/s) that WingMotion turns. Veins, trim and gold ribs are painted in the
-- colour maps. The old templates are kept in ServerStorage.QA_Keep.OldWings. Re-run safe: it always starts from the sources.
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local keep = SS:WaitForChild("QA_Keep")
local tiersSrc = keep:WaitForChild("WingTiers")
local wingsFolder = RS.Assets.Wings

local ATTACH = CFrame.new(0, 0.45, 0.62) -- Root relative to UpperTorso: upper back, just behind the torso surface
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"

local old = keep:FindFirstChild("OldWings")
if not old then
	old = Instance.new("Folder")
	old.Name = "OldWings"
	old.Parent = keep
	for _, w in wingsFolder:GetChildren() do
		w:Clone().Parent = old
	end
end

local function c3(r, g, b)
	return Color3.fromRGB(r, g, b)
end

-- source halves: { left part, right part, reference CFrame the halves were staged against (UpperTorso at the origin) }
local function tierHalves(id: string)
	local m = tiersSrc:FindFirstChild(id)
	assert(m, "missing WingTiers." .. id .. " (run tools/wing_tiers_swap.py)")
	return m:FindFirstChild("WingL"), m:FindFirstChild("WingR"), ATTACH
end

local WHITE = c3(255, 255, 255)
local TIERS = {
	{ id = "FeatherStarter", span = 12, color = WHITE },
	{ id = "PrismFeathers", span = 12.8, color = WHITE, sparkle = { c3(255, 190, 235), c3(170, 230, 255) } },
	{ id = "ThunderWings", span = 13.6, color = WHITE, crackle = c3(150, 245, 255) },
	{ id = "AeroJets", span = 14.4, color = WHITE, trim = c3(70, 230, 255), thrusters = true },
	{ id = "LunarShards", span = 15.2, color = WHITE, sparkle = { c3(200, 230, 255), c3(255, 255, 255) },
		ring = c3(205, 235, 255) },
	{ id = "GalaxyWings", span = 16, color = WHITE, mid = true, glow = c3(200, 120, 255),
		stars = { c3(255, 255, 255), c3(255, 150, 240) } },
}

local function part(name, size, cf, color, parent, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.Parent = parent
	return p
end

local function emitter(parent, name, o)
	local e = Instance.new("ParticleEmitter")
	e.Name = name
	e.Texture = o.texture or SPARKLE
	e.Color = ColorSequence.new(o.c1, o.c2 or o.c1)
	e.LightEmission = 1
	e.Rate = o.rate or 6
	e.Lifetime = NumberRange.new(o.life or 0.6, (o.life or 0.6) * 1.6)
	e.Speed = NumberRange.new(o.speed or 0.3)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, o.size or 0.35), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new(o.alpha or 0.1)
	e.LockedToPart = o.locked == true
	if o.dir then
		e.EmissionDirection = o.dir
		e.SpreadAngle = Vector2.new(o.spread or 12, o.spread or 12)
	end
	e.Enabled = o.enabled ~= false
	e.Parent = parent
	return e
end

local report = {}
for _, t in TIERS do
	if not tiersSrc:FindFirstChild(t.id) then
		table.insert(report, t.id .. " skipped (not staged; template kept)")
		continue
	end
	local L, R, refCF = tierHalves(t.id)
	assert(L and R, "missing halves for " .. t.id)
	local model = Instance.new("Model")
	model.Name = t.id
	local root = part("Root", Vector3.new(0.2, 0.2, 0.2), CFrame.new(), Color3.new(1, 1, 1), model)
	root.Transparency = 1
	model.PrimaryPart = root
	model:SetAttribute("AttachCFrame", ATTACH)
	model:SetAttribute("KeepLook", true) -- PetVisualController.prepAsset keeps these materials and tints
	model:SetAttribute("Tier", table.find({ "FeatherStarter", "PrismFeathers", "ThunderWings", "AeroJets", "LunarShards", "GalaxyWings" }, t.id))

	-- top halves in Root space, scaled to the tier span
	local tops = {}
	local minX, maxX = math.huge, -math.huge
	for _, src in { L, R } do
		local rel = refCF:ToObjectSpace(src.CFrame)
		local side = if rel.Position.X >= 0 then 1 else -1 -- by position, not by name
		tops[side] = { src = src, rel = rel, size = src.Size }
		local _, half = rel.Position, src.Size / 2
		local corners = {}
		for _, sx in { -1, 1 } do
			for _, sy in { -1, 1 } do
				for _, sz in { -1, 1 } do
					local p = rel * Vector3.new(sx * half.X, sy * half.Y, sz * half.Z)
					minX, maxX = math.min(minX, p.X), math.max(maxX, p.X)
				end
			end
		end
	end
	local k = t.span / math.max(0.1, maxX - minX)
	local function place(name, layer, side, srcInfo, rel, scale, hinge)
		local p = srcInfo.src:Clone()
		for _, d in p:GetChildren() do
			d:Destroy()
		end
		p.Name = name
		p.Size = srcInfo.size * scale
		p.CFrame = rel
		p.Anchored = true
		p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
		p.CastShadow = true
		p.Color = t.color
		-- a TextureID hides Part.Color: move the map into a SurfaceAppearance so its Color can tint it
		if p:IsA("MeshPart") and p.TextureID ~= "" and t.color ~= Color3.new(1, 1, 1) then
			local sa = Instance.new("SurfaceAppearance")
			sa.ColorMap = p.TextureID
			sa.Color = t.color
			sa.AlphaMode = Enum.AlphaMode.Transparency -- keep the feather-tip cutouts
			sa.Parent = p
			p.TextureID = ""
		end
		p.Material = t.material or Enum.Material.SmoothPlastic
		p.Transparency = t.transparency or 0
		p:SetAttribute("Hinge", hinge)
		p:SetAttribute("Layer", layer)
		p:SetAttribute("Side", side)
		p.Parent = model
		return p
	end
	local parts = {}
	for side, info in tops do
		local rel = info.rel
		local pos = rel.Position * k
		local hinge = Vector3.new(side * 0.28, 0.15, 0)
		local top = place(if side < 0 then "TopL" else "TopR", "Top", side, info, CFrame.new(pos) * rel.Rotation, k, hinge)
		parts["Top" .. side] = top
		-- bottom on the other side: this half turned half a turn about the forward axis, scaled 0.6 about its hinge
		local flip = CFrame.Angles(0, 0, math.pi) * CFrame.new(pos) * rel.Rotation
		local bh = Vector3.new(-side * 0.28, -0.15, 0) -- the flipped hinge
		local bpos = bh + (flip.Position - bh) * 0.6 + Vector3.new(0, -0.15, 0.08)
		local bottom = place(if side < 0 then "BottomR" else "BottomL", "Bottom", -side, info, CFrame.new(bpos) * flip.Rotation, k * 0.6, bh + Vector3.new(0, -0.15, 0.08))
		parts["Bottom" .. -side] = bottom
		if t.mid then
			-- small middle pair: the same half at 0.45, turned flatter (55 degrees towards horizontal), a little behind
			local mh = Vector3.new(side * 0.28, 0, 0.12)
			local turn = CFrame.Angles(0, 0, -side * math.rad(55))
			local mcf = turn * CFrame.new(pos) * rel.Rotation
			local mpos = mh + (mcf.Position - mh) * 0.45 + Vector3.new(0, 0, 0.12)
			parts["Mid" .. side] = place(if side < 0 then "MidL" else "MidR", "Mid", side, info, CFrame.new(mpos) * mcf.Rotation, k * 0.45, mh)
		end
	end
	-- extras
	for key, w in parts do
		local isTop = string.sub(key, 1, 3) == "Top"
		if t.sparkle and isTop then
			emitter(w, "Shimmer", { c1 = t.sparkle[1], c2 = t.sparkle[2], rate = 7, size = 0.28, life = 0.7 })
		end
		if t.crackle and isTop then
			emitter(w, "Crackle", { c1 = t.crackle, rate = 5, size = 0.45, life = 0.12, speed = 2 })
		end
		if t.stars and key ~= "Bottom1" and key ~= "Bottom-1" then
			emitter(w, "Stars", { c1 = t.stars[1], c2 = t.stars[2], rate = 6, size = 0.3, life = 1.1, speed = 0.15 })
		end
	end
	if t.thrusters then
		for _, side in { -1, 1 } do
			local base = CFrame.new(side * 0.62, -0.05, 0.22) * CFrame.Angles(math.rad(-62), 0, 0)
			local th = part("Thruster" .. (if side < 0 then "L" else "R"), Vector3.new(0.38, 0.62, 0.38), base, c3(70, 82, 104), model, Enum.Material.Metal)
			th.Shape = Enum.PartType.Cylinder
			th.Size = Vector3.new(0.62, 0.4, 0.4)
			th.CFrame = base * CFrame.Angles(0, 0, math.rad(90))
			local ring = part("Nozzle" .. (if side < 0 then "L" else "R"), Vector3.new(0.08, 0.44, 0.44), th.CFrame * CFrame.new(-0.33, 0, 0), t.trim, model, Enum.Material.Neon)
			ring.Shape = Enum.PartType.Cylinder
			local a = Instance.new("Attachment")
			a.Name = "Exhaust"
			a.CFrame = CFrame.new(-0.36, 0, 0) * CFrame.Angles(0, 0, math.rad(180))
			a.Parent = th
			local e = emitter(a, "Thrust", { texture = FIRE, c1 = c3(200, 250, 255), c2 = t.trim, rate = 60, size = 0.55, life = 0.22, speed = 9, dir = Enum.NormalId.Front, spread = 8, enabled = false, alpha = 0.15 })
			e.Drag = 4
		end
	end
	if t.ring then
		local src = RS.Assets.CorridorProps:FindFirstChild("StarRing")
		local mesh = src and (src:IsA("BasePart") and src or src:FindFirstChildWhichIsA("MeshPart", true))
		if mesh then
			local r = mesh:Clone()
			for _, d in r:GetChildren() do
				d:Destroy()
			end
			r.Name = "MoonRing"
			local s = 3.6 / math.max(r.Size.X, r.Size.Y, r.Size.Z)
			r.Size = r.Size * s
			r.CFrame = CFrame.new(0, 0.3, 0.55)
			if r.Size.Y < r.Size.Z * 0.5 then -- lying flat: stand it up so its face looks along the back
				r.CFrame = r.CFrame * CFrame.Angles(math.rad(90), 0, 0)
			end
			r.Color = Color3.new(1, 1, 1)
			r.Material = Enum.Material.Glass
			r.Transparency = 0.15
			r.Anchored = true
			r.CanCollide, r.CanQuery, r.CanTouch, r.CastShadow = false, false, false, false
			r:SetAttribute("Spin", 0.9)
			r.Parent = model
			local light = Instance.new("PointLight")
			light.Color, light.Brightness, light.Range = t.ring, 1.2, 9
			light.Parent = r
		end
	end
	if t.glow then
		local light = Instance.new("PointLight")
		light.Color, light.Brightness, light.Range = t.glow, 1.4, 10
		light.Parent = root
	end
	-- replace the template
	local prev = wingsFolder:FindFirstChild(t.id)
	if prev then
		prev:Destroy()
	end
	model.Parent = wingsFolder
	local _, sz = model:GetBoundingBox()
	local n = 0
	for _ in parts do
		n += 1
	end
	table.insert(report, string.format("%s parts=%d span=%.1f size=%.1f,%.1f,%.1f", t.id, n, t.span, sz.X, sz.Y, sz.Z))
end
return table.concat(report, "\n")
