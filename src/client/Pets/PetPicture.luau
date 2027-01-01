--!strict
-- PetPicture (2026-12-29): a pet in a window as a picture of it (tools/art/pet_pics.py) and not as its model. At low graphics levels, those of many a
-- phone, Roblox draws a ViewportFrame small and jagged, and only one of them a frame; a picture is smooth and all of a grid are there at once. It lies
-- where the viewport would show the model, and hides that; a tint or a fade a window gives the viewport goes over to it. Its dark edge is in it.
--   PetPicture.Show(vf, id, o) -> pic?   nil without an uploaded picture. o = { Grey = the picture without its own colours, for a mutation's;
--                                        Dark = only its shape; Fly = it hovers; Foot = where its feet stand, a share of the viewport's height
--                                        (else the picture is in the middle) }
--   PetPicture.Fetch(id, grey)           asks for a picture that is shown in a moment (the card at the end of a reveal)
--   PetPicture.Of(vf) -> pic?            PetPicture.Hide(vf)      the viewport shows a model again
--   PetPicture.Shadow(vf, alpha)         the soft shadow under its feet, also under one that is shown later (Kit.popOut)
--   pic:Paint(color)                     a mutation's colour
--   pic:Step(dt, live, reduced)          one frame (PetVisualController's tiles): it breathes and leans while live, and comes to rest after that
--   pic:Hop(), pic:Drop(), pic:Land()    it jumps for joy; it falls into its place; it has just landed there
local ContentProvider = game:GetService("ContentProvider")
local UI = game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI")
local UITheme = require(UI:WaitForChild("UITheme") :: ModuleScript) :: any
local PetFeet = require(UI:WaitForChild("PetFeet") :: ModuleScript) :: { [string]: { number } }

local PetPicture = {}
local Pic = {}
Pic.__index = Pic

local WHITE = Color3.new(1, 1, 1)
local DARK = Color3.fromRGB(24, 26, 38) -- of a pet not found yet only the shape is seen
local HOP, DROP = 0.62, 0.3 -- seconds
local pics: { [ViewportFrame]: any } = {}

local function imageOf(id: string, grey: boolean?): string?
	return UITheme.image((if grey then "petg_" else "pet_") .. id)
end

function PetPicture.Fetch(id: string, grey: boolean?)
	local image = imageOf(id, grey)
	if image then
		local label = Instance.new("ImageLabel")
		label.Image = image
		task.spawn(pcall, ContentProvider.PreloadAsync, ContentProvider, { label })
	end
end

function PetPicture.Of(vf: ViewportFrame): any
	return pics[vf]
end

function PetPicture.Hide(vf: ViewportFrame, next: ImageLabel?) -- next: the picture that takes its place. Until that one is in memory this one stays
	local pic = pics[vf]
	if pic then
		pics[vf] = nil
		for _, c in pic.conns do
			c:Disconnect()
		end
		local t0 = os.clock()
		if next and not next.IsLoaded then
			task.spawn(function()
				repeat
					task.wait()
				until next.IsLoaded or not next:IsDescendantOf(game) or os.clock() - t0 > 3
				pic.Frame:Destroy()
			end)
		else
			pic.Frame:Destroy()
		end
		vf.Visible = true
	end
end

function PetPicture.Show(vf: ViewportFrame, id: string, o: any): any
	local image = imageOf(id, o.Grey)
	if not image then
		PetPicture.Hide(vf)
		return nil
	end
	local feet = PetFeet[id] or { 0.5, 0.85, 0.4 }
	local at, size, anchor = vf.Position, vf.Size, vf.AnchorPoint
	local frame = Instance.new("Frame") -- the largest square in the viewport's place
	frame.Name, frame.BackgroundTransparency, frame.ZIndex = "Picture", 1, vf.ZIndex
	frame.AnchorPoint = Vector2.new(0.5, if o.Foot then feet[2] else 0.5)
	frame:SetAttribute("Species", id) -- for the tests (tools/shop_test.py, tier_shots.py)
	if o.Foot then
		frame:SetAttribute("AnchorReason", "the pet's feet")
	end
	frame.Position = UDim2.fromScale(at.X.Scale + (0.5 - anchor.X) * size.X.Scale, at.Y.Scale + ((o.Foot or 0.5) - anchor.Y) * size.Y.Scale)
	frame.Size = size
	Instance.new("UIAspectRatioConstraint").Parent = frame
	local label = Instance.new("ImageLabel")
	label.Name, label.Image, label.BackgroundTransparency, label.ZIndex, label.AnchorPoint = "Pet", image, 1, 2, Vector2.new(0.5, 0.5)
	label.Parent = frame
	PetPicture.Hide(vf, label)
	local pic = setmetatable({ Frame = frame, vf = vf, label = label, feet = feet, fly = o.Fly == true, base = if o.Dark then DARK else WHITE, shadow = nil :: ImageLabel?,
		k = 0, t = math.random() * 7, hop = HOP, drop = DROP, conns = {} :: { RBXScriptConnection } }, Pic) :: any
	pics[vf] = pic
	local function tint()
		pic:Paint(pic.base)
	end
	pic.conns = {
		vf:GetPropertyChangedSignal("ImageColor3"):Connect(tint),
		vf:GetPropertyChangedSignal("ImageTransparency"):Connect(tint),
		vf.Destroying:Connect(function()
			PetPicture.Hide(vf)
		end),
	}
	tint()
	pic:Shade()
	pic:Pose()
	vf.Visible = false
	frame.Parent = vf.Parent
	return pic
end

function PetPicture.Shadow(vf: ViewportFrame, alpha: number)
	vf:SetAttribute("PetShadow", alpha)
	if pics[vf] then
		pics[vf]:Shade()
		pics[vf]:Pose()
	end
end

function Pic.Shade(self: any)
	local alpha = self.vf:GetAttribute("PetShadow")
	if alpha and not self.shadow then
		self.shadow = UITheme.glow(self.Frame, UDim2.new(), UDim2.new(), Color3.new(0, 0, 0), alpha, 1)
		if self.shadow then
			self.shadow.Name, self.alpha = "Shadow", alpha
			self.shadow:FindFirstChildOfClass("UIAspectRatioConstraint").AspectRatio = 3.2
		end
	end
end

function Pic.Paint(self: any, color: Color3)
	local over: Color3 = self.vf.ImageColor3
	self.base = color
	self.label.ImageColor3 = Color3.new(color.R * over.R, color.G * over.G, color.B * over.B)
	self.label.ImageTransparency = self.vf.ImageTransparency
end

function Pic.Hop(self: any)
	if self.hop >= HOP and self.drop >= DROP then
		self.hop = 0
	end
end

function Pic.Drop(self: any)
	self.drop, self.hop = 0, HOP
end

function Pic.Land(self: any)
	self.drop, self.hop = DROP, 0.72 * HOP
end

-- everything turns on its feet: they stand while the body breathes, leans, crouches and jumps
function Pic.Pose(self: any)
	local k, t, feet = self.k, self.t, self.feet
	local up, tall, lean = 0, 1 + 0.014 * k * math.sin(2.3 * t), 1.7 * k * math.sin(0.95 * t)
	if self.fly then
		up = 0.022 * k * (1 + math.sin(1.6 * t))
	end
	if self.drop < DROP then
		up += 0.55 * (1 - (self.drop / DROP) ^ 2)
	elseif self.hop < HOP then
		local u = self.hop / HOP
		if u < 0.2 then -- it crouches
			tall -= 0.13 * math.sin(math.pi * u / 0.2)
		elseif u < 0.72 then
			local v = (u - 0.2) / 0.52
			up += 0.13 * 4 * v * (1 - v)
			tall += 0.05 * math.sin(math.pi * v)
		else -- and lands
			tall -= 0.11 * math.sin(math.pi * (u - 0.72) / 0.28)
		end
	end
	if lean ~= 0 and not self:Inside() then
		lean = 0
	end
	local wide = 1 + 0.7 * (1 - tall)
	local x, y, a = (0.5 - feet[1]) * wide, (0.5 - feet[2]) * tall, math.rad(lean)
	local label: ImageLabel = self.label
	label.Size, label.Rotation = UDim2.fromScale(wide, tall), lean
	label.Position = UDim2.fromScale(feet[1] + x * math.cos(a) - y * math.sin(a), feet[2] - up + x * math.sin(a) + y * math.cos(a))
	if self.shadow then
		local far = math.clamp(up / 0.4, 0, 1)
		local w = math.clamp(1.45 * feet[3], 0.36, 0.95) * (1 - 0.5 * far)
		self.shadow.Position, self.shadow.Size = UDim2.fromScale(feet[1], feet[2]), UDim2.fromScale(w, w)
		self.shadow.ImageTransparency = 1 - self.alpha * (1 - 0.6 * far) * (1 - self.vf.ImageTransparency)
	end
end

-- a list does not cut a picture that is turned: one that reaches its edge stands straight
function Pic.Inside(self: any): boolean
	local p, s = self.Frame.AbsolutePosition, self.Frame.AbsoluteSize
	local node = self.Frame.Parent
	while node and node:IsA("GuiObject") do
		if node.ClipsDescendants then
			local cp, cs = node.AbsolutePosition, node.AbsoluteSize
			if p.X < cp.X or p.Y < cp.Y or p.X + s.X > cp.X + cs.X or p.Y + s.Y > cp.Y + cs.Y then
				return false
			end
		end
		node = node.Parent
	end
	return true
end

function Pic.Step(self: any, dt: number, live: boolean, reduced: boolean)
	local to = if live and not reduced then 1 else 0
	if to == 0 and self.k == 0 and self.hop >= HOP and self.drop >= DROP then
		return
	end
	self.t += dt
	self.k = if reduced then 0 elseif to > self.k then math.min(1, self.k + dt / 0.4) else math.max(0, self.k - dt / 0.4)
	if reduced then
		self.hop, self.drop = HOP, DROP
	elseif self.drop < DROP then
		self.drop += dt
		if self.drop >= DROP then
			self:Land()
		end
	else
		self.hop = math.min(HOP, self.hop + dt)
	end
	self:Pose()
end

return PetPicture
