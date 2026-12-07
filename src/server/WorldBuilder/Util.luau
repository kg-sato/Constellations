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
	Parent: Instance?,
}

Util.SIGN_DISTANCE = 65
Util.PROMPT_DISTANCE = 12
Util.UPRIGHT = CFrame.Angles(0, 0, math.pi / 2) -- a Cylinder's axis is its local X; this stands it up along Y

function Util.Warn(ctx: Ctx, msg: string)
	table.insert(ctx.Warnings, msg)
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

function Util.Part(spec: PartSpec): Part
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

local function label(gui: BillboardGui, name: string, text: string, centreY: number, height: number, maxSize: number)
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
		loose.Thickness = 0.08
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

-- ProximityPrompt "Prompt" with the Station attribute (+ ZoneId / PlotIndex / Slot), CONTRACTS 11b.
function Util.Prompt(parent: Instance, station: string, actionText: string, objectText: string, attrs: { [string]: any }?): ProximityPrompt
	local p = Instance.new("ProximityPrompt")
	p.Name = "Prompt"
	p.ActionText = actionText
	p.ObjectText = objectText
	p.HoldDuration = 0
	p.MaxActivationDistance = Util.PROMPT_DISTANCE
	p.RequiresLineOfSight = false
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
					mesh.RenderFidelity = Enum.RenderFidelity.Performance
				end)
			end
		end
	end
	local tris = m:GetAttribute("Tris")
	if type(tris) == "number" then
		ctx.Tris += tris
	end
	table.insert(ctx.AssetsUsed, folder .. "." .. name)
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
