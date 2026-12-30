--!strict
-- WorldBuilder Util (S3): helpers shared by the sub-builders (parts, studs, signs, prompts, assets, counting).
-- Edit-mode only (CONTRACTS 1); requiring this module has no side effects. Every helper sets Anchored and the
-- collision flags explicitly, so a part is either Solid (players collide) or decor (no collide/touch/query/shadow).

local Util = {}

export type Ctx = {
	WorldConfig: any,
	ZonesConfig: any,
	CorridorMath: any,
	SpawnPlan: any,
	ShopConfig: any,
	TextureIds: { [string]: string },
	Warnings: { string },
	Tris: number, -- summed "Tris" attributes of cloned asset models (normalize_asset writes them)
	AssetsUsed: { string },
}

export type PartSpec = {
	Name: string?,
	Size: Vector3,
	CFrame: CFrame,
	Color: Color3,
	Material: Enum.Material?, -- default SmoothPlastic (style split: studs only on floor, plot bases, ground slabs)
	Shape: Enum.PartType?, -- default Block
	Solid: boolean?, -- true: players collide with it; false/nil: decor
	Shadow: boolean?, -- default = Solid
	Transparency: number?,
	Voxel: boolean?, -- Ball / Cylinder of 3 studs or more: draw the stepped voxel stand-in
	Parent: Instance?,
}

Util.SIGN_DISTANCE = 65
Util.PROMPT_DISTANCE = 12
Util.UPRIGHT = CFrame.Angles(0, 0, math.pi / 2) -- a Cylinder's axis is its local X; this stands it up along Y

function Util.Warn(ctx: Ctx, msg: string)
	table.insert(ctx.Warnings, msg)
end

-- Windmill rotors: tag the blades so CorridorVFXClient spins them about `center` along `axis` (client-side only;
-- the built place keeps them still). Each blade carries its own centre/axis, so streaming order doesn't matter.
function Util.SpinBlades(blades: { BasePart }, center: Vector3, axis: Vector3)
	local CollectionService = game:GetService("CollectionService")
	for _, b in blades do
		b:SetAttribute("SpinCenter", center)
		b:SetAttribute("SpinAxis", axis.Unit)
		CollectionService:AddTag(b, "SpinBlade")
	end
end

local function apply(p: BasePart, spec: PartSpec)
	p.Name = spec.Name or p.ClassName
	p.Anchored = true
	p.Size = spec.Size
	p.CFrame = spec.CFrame
	p.Color = spec.Color
	p.Material = spec.Material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	local solid = spec.Solid == true
	local shadow = spec.Shadow
	p.CanCollide = solid
	p.CanQuery = solid
	p.CanTouch = false
	p.CastShadow = if shadow == nil then solid else shadow
	p.Transparency = spec.Transparency or 0
	p.Parent = spec.Parent
end

-- Day 9 art pass (spec.Voxel): a decor Ball or Cylinder drawn with its stepped voxel stand-in
-- (Assets.CorridorProps.VoxBall / VoxDisc, tinted by Color), so no smooth primitive breaks the corridor's block style
local function voxel(spec: PartSpec): MeshPart?
	local s = spec.Size
	if spec.Voxel ~= true or math.max(s.X, s.Y, s.Z) < 3 or (spec.Transparency or 0) >= 1 then
		return nil
	end
	local assets = game:GetService("ReplicatedStorage"):FindFirstChild("Assets")
	local f = assets and assets:FindFirstChild("CorridorProps")
	local src = f and f:FindFirstChild(if spec.Shape == Enum.PartType.Ball then "VoxBall" else "VoxDisc")
	local mesh = src and src:FindFirstChildWhichIsA("MeshPart", true)
	if not mesh then
		return nil
	end
	local p = mesh:Clone()
	p:ClearAllChildren()
	return p
end

function Util.Part(spec: PartSpec): Part
	if spec.Shape == Enum.PartType.Ball or spec.Shape == Enum.PartType.Cylinder then
		local v = voxel(spec)
		if v then
			apply(v, spec)
			return v :: any
		end
	end
	local p = Instance.new("Part")
	p.Shape = spec.Shape or Enum.PartType.Block -- before Size: Ball forces a uniform size
	apply(p, spec)
	return p
end

-- WedgePart: full bottom and back (+Z) faces, the slope falls toward -Z.
function Util.Wedge(spec: PartSpec): WedgePart
	local p = Instance.new("WedgePart")
	apply(p, spec)
	return p
end

-- Upright cylinder whose bottom face sits at `base` (world).
function Util.Cyl(name: string, base: Vector3, height: number, diameter: number, color: Color3, parent: Instance?, solid: boolean?, material: Enum.Material?): Part
	return Util.Part({
		Name = name, Shape = Enum.PartType.Cylinder, Size = Vector3.new(height, diameter, diameter),
		CFrame = CFrame.new(base + Vector3.new(0, height / 2, 0)) * Util.UPRIGHT, Color = color, Material = material,
		Solid = solid, Parent = parent,
	})
end

function Util.Ball(name: string, centre: Vector3, diameter: number, color: Color3, parent: Instance?, material: Enum.Material?, transparency: number?): Part
	return Util.Part({
		Name = name, Shape = Enum.PartType.Ball, Size = Vector3.new(diameter, diameter, diameter), CFrame = CFrame.new(centre),
		Color = color, Material = material, Transparency = transparency, Parent = parent,
	})
end

-- Invisible, non-colliding anchor (station Root: holds the Prompt and the Sign at the exact WorldConfig position).
function Util.Anchor(name: string, pos: Vector3, parent: Instance?): Part
	return Util.Part({ Name = name, Size = Vector3.new(1, 1, 1), CFrame = CFrame.new(pos), Color = Color3.new(1, 1, 1), Transparency = 1, Parent = parent })
end

function Util.Model(name: string, parent: Instance?): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

function Util.Folder(name: string, parent: Instance?): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

function Util.Stream(m: Model, mode: Enum.ModelStreamingMode)
	pcall(function()
		m.ModelStreamingMode = mode
	end)
end

-- Destroys every child called `name` (re-runs and half-finished earlier runs leave no duplicates).
function Util.Clear(parent: Instance, name: string)
	local old = parent:FindFirstChild(name)
	while old do
		old:Destroy()
		old = parent:FindFirstChild(name)
	end
end

-- Classic Studs: Plastic + a mostly transparent stud Texture on the top face when the coordinator passed its id,
-- else the engine's SurfaceType.Studs.
function Util.Studs(ctx: Ctx, p: BasePart, texName: string, studsPerTile: number)
	p.Material = Enum.Material.Plastic
	local id = ctx.TextureIds[texName]
	if id then
		p.TopSurface = Enum.SurfaceType.Smooth
		local t = Instance.new("Texture")
		t.Name = "Studs"
		t.Texture = id
		t.Face = Enum.NormalId.Top
		t.StudsPerTileU = studsPerTile
		t.StudsPerTileV = studsPerTile
		t.Parent = p
	else
		p.TopSurface = Enum.SurfaceType.Studs
	end
end

local function label(gui: LayerCollector, name: string, text: string, centreY: number, height: number, maxSize: number)
	local l = Instance.new("TextLabel")
	l.Name = name
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromScale(0.5, centreY)
	l.Size = UDim2.fromScale(1, height)
	l.BackgroundTransparency = 1
	l.Font = Enum.Font.FredokaOne
	l.Text = text
	l.TextColor3 = Color3.new(1, 1, 1)
	l.TextScaled = true
	local limit = Instance.new("UITextSizeConstraint")
	limit.MinTextSize = 8
	limit.MaxTextSize = maxSize
	limit.Parent = l
	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.new(0, 0, 0)
	stroke.LineJoinMode = Enum.LineJoinMode.Round
	-- ScaledSize keeps the outline ~2-3 px at normal range and thins it with distance (house UIValidate rule);
	-- older engines without StrokeSizingMode get a fixed 2.5 px stroke.
	local loose: any = stroke
	local ok = pcall(function()
		loose.StrokeSizingMode = (Enum :: any).StrokeSizingMode.ScaledSize
		loose.Thickness = 0.12 -- Day 15: Snipe's world text has a thick black outline (0.08 read thin from a few studs)
	end)
	if not ok then
		stroke.Thickness = 2.5
	end
	stroke.Parent = l
	l.Parent = gui
end

-- BillboardGui "Sign" (CONTRACTS 11b): Title over Sub, sizes in studs (Scale), S5 WorldBillboards rewrites the text.
function Util.Sign(parent: Instance, title: string, sub: string, width: number, height: number, offsetY: number, attrs: { [string]: any }?): BillboardGui
	local gui = Instance.new("BillboardGui")
	gui.Name = "Sign"
	gui.Size = UDim2.fromScale(width, height)
	gui.StudsOffset = Vector3.new(0, offsetY, 0)
	gui.MaxDistance = Util.SIGN_DISTANCE
	gui.DistanceLowerLimit = 22 -- from nearer it grows no more: "Launch Pad" filled the whole screen
	gui.AlwaysOnTop = false
	gui.LightInfluence = 0
	label(gui, "Title", title, 0.31, 0.62, 60)
	label(gui, "Sub", sub, 0.81, 0.38, 40)
	if attrs then
		for k, v in attrs do
			gui:SetAttribute(k, v)
		end
	end
	gui.Parent = parent
	return gui
end

-- Day 15: the same Title / Sub sign painted on a part's Front face (SurfaceGui "Sign"): text that sits on a board instead
-- of floating in front of it (a BillboardGui beside a plank cut into it from the side). pixelsPerStud sets the canvas.
function Util.SurfaceSign(part: BasePart, title: string, sub: string, pixelsPerStud: number, attrs: { [string]: any }?): SurfaceGui
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Sign"
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = pixelsPerStud
	gui.MaxDistance = Util.SIGN_DISTANCE
	gui.LightInfluence = 0
	label(gui, "Title", title, 0.33, 0.5, 90)
	label(gui, "Sub", sub, 0.77, 0.36, 60)
	if attrs then
		for k, v in attrs do
			gui:SetAttribute(k, v)
		end
	end
	gui.Parent = part
	return gui
end

-- ProximityPrompt "Prompt" with the Station attribute (+ ZoneId / PlotIndex / Slot), CONTRACTS 11b.
function Util.Prompt(parent: Instance, station: string, actionText: string, objectText: string, attrs: { [string]: any }?): ProximityPrompt
	local p = Instance.new("ProximityPrompt")
	p.Name = "Prompt"
	p.ActionText = actionText
	p.ObjectText = objectText
	p.HoldDuration = 0
	p.MaxActivationDistance = Util.PROMPT_DISTANCE
	p.RequiresLineOfSight = false
	p.Style = Enum.ProximityPromptStyle.Custom -- Day 14: drawn by the client's PromptUI (the game's own press-E look)
	p:SetAttribute("Station", station)
	if attrs then
		for k, v in attrs do
			p:SetAttribute(k, v)
		end
	end
	p.Parent = parent
	return p
end

-- Clone ReplicatedStorage.Assets.<folder>.<name> (CONTRACTS 9) or nil when the asset is not inserted yet.
-- The clone is anchored decor; its Tris attribute is added to the report.
function Util.Asset(ctx: Ctx, folder: string, name: string): Model?
	local assets = game:GetService("ReplicatedStorage"):FindFirstChild("Assets")
	local f = assets and assets:FindFirstChild(folder)
	local src = f and f:FindFirstChild(name)
	if not (src and src:IsA("Model")) then
		return nil
	end
	local m = (src :: Model):Clone()
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
			if d:IsA("MeshPart") then
				local mesh: any = d
				pcall(function()
					mesh.RenderFidelity = Enum.RenderFidelity.Automatic -- Performance simplified the voxel walls into melted shapes
				end)
			end
		end
	end
	local tris = m:GetAttribute("Tris")
	if type(tris) == "number" then
		ctx.Tris += tris
	end
	local key = folder .. "." .. name
	if not table.find(ctx.AssetsUsed, key) then
		table.insert(ctx.AssetsUsed, key)
	end
	return m
end

-- Scale a model so the largest side of its bounding box becomes `size` studs.
function Util.Fit(m: Model, size: number)
	local _, ext = m:GetBoundingBox()
	local cur = math.max(ext.X, ext.Y, ext.Z)
	if cur > 0.01 and size > 0 then
		pcall(function()
			m:ScaleTo(m:GetScale() * size / cur)
		end)
	end
end

-- S4 builds meshes at stud scale: keep the native size when its width (bbox X) is within lo..hi, else scale the
-- width to `target`.
function Util.FitWidth(m: Model, lo: number, hi: number, target: number)
	local _, ext = m:GetBoundingBox()
	if ext.X > 0.01 and (ext.X < lo or ext.X > hi) then
		pcall(function()
			m:ScaleTo(m:GetScale() * target / ext.X)
		end)
	end
end

-- World Y of the top of a model's bounding box (sign offsets above cloned assets).
function Util.TopY(m: Model): number
	local cf, ext = m:GetBoundingBox()
	return cf.Position.Y + ext.Y / 2
end

-- Chord segments of an ellipse (semi-axes a, b) in the frame's X/Y plane from angle t0 to t1 (radians), as decor
-- blocks. Depth alternates depth / depth * 0.82 so neighbours never share a front/back plane (a full ring needs an
-- even n).
function Util.Arc(parent: Instance, frame: CFrame, a: number, b: number, t0: number, t1: number, n: number, thick: number, depth: number, color: Color3, material: Enum.Material?)
	for i = 0, n - 1 do
		local ta = t0 + (t1 - t0) * i / n
		local tb = t0 + (t1 - t0) * (i + 1) / n
		local pa = Vector2.new(a * math.cos(ta), b * math.sin(ta))
		local pb = Vector2.new(a * math.cos(tb), b * math.sin(tb))
		local d = pb - pa
		local mid = (pa + pb) / 2
		local dz = if i % 2 == 0 then depth else depth * 0.82
		Util.Part({
			Name = "Arc", Size = Vector3.new(d.Magnitude + thick * 0.8, thick, dz),
			CFrame = frame * CFrame.new(mid.X, mid.Y, 0) * CFrame.Angles(0, 0, math.atan2(d.Y, d.X)),
			Color = color, Material = material, Parent = parent,
		})
	end
end

-- Thin decor blocks joining consecutive points of the frame's X/Y plane; every link gets its own depth (cycle of 4),
-- so touching or crossing links never share a front/back plane.
function Util.Zigzag(parent: Instance, frame: CFrame, pts: { Vector2 }, thick: number, color: Color3, material: Enum.Material?)
	for i = 1, #pts - 1 do
		local a, b = pts[i], pts[i + 1]
		local d = b - a
		local mid = (a + b) / 2
		local depth = thick * (0.75 + 0.1 * (i % 4))
		Util.Part({
			Name = "Link", Size = Vector3.new(d.Magnitude + thick * 0.6, thick, depth),
			CFrame = frame * CFrame.new(mid.X, mid.Y, 0) * CFrame.Angles(0, 0, math.atan2(d.Y, d.X)),
			Color = color, Material = material, Parent = parent,
		})
	end
end

-- BaseParts and MeshParts under root (root included when it is a part).
function Util.Count(root: Instance): (number, number)
	local parts, meshes = 0, 0
	if root:IsA("BasePart") then
		parts = 1
	end
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
			if d:IsA("MeshPart") then
				meshes += 1
			end
		end
	end
	return parts, meshes
end

-- 150 -> "150", 1200 -> "1.2K", 1500000 -> "1.5M" (sign defaults only; S5 rewrites them at runtime).
function Util.Short(n: number): string
	local units = { { 1e9, "B" }, { 1e6, "M" }, { 1e3, "K" } }
	for _, u in units do
		local div = u[1] :: number
		if n >= div then
			local v = n / div
			local s = if v >= 100 or v == math.floor(v) then string.format("%d", math.floor(v)) else string.format("%.1f", v)
			return s .. (u[2] :: string)
		end
	end
	return tostring(math.floor(n))
end

return Util
