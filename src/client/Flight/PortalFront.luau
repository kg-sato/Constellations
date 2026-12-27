--!nonstrict
-- PortalFront (owner, 2026-12-26: "make the portals look cooler"): what moves in front of the sky in a training portal. PenStations owns one a
-- pen. The sky itself is the model's Swirl, one picture a look (tools/art/portal_pictures.py paints them all).
--   PortalFront.new(at)            at = where the ring's middle stands, its front (-Z) to the plaza
--   front.Look(k, inner, glow)     look k of WorldConfig.Train.Stages: its colours, how far its ring is open, its Neon hoop (nil = none)
--   front.Step(dt, k, awake, calm) k = how wide the wind fills the ring (0 = hidden), awake 0..1 = how near the player is: all of it turns faster,
--                                  the light grows and more blocks are drawn in; calm = Reduced Motion: it stands still
--   front.Destroy()
local FXKit = require(script.Parent:WaitForChild("FXKit"))

local V, C = Vector3.new, Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
-- arms, blocks = the tints of the two pictures; light = what falls on the dragon and the lawn
local LOOKS = {
	{ Arms = C(196, 244, 255), Blocks = C(168, 232, 255), Light = C(90, 190, 255) },
	{ Arms = C(190, 255, 214), Blocks = C(255, 222, 84), Light = C(60, 240, 200) },
	{ Arms = C(255, 210, 110), Blocks = C(255, 206, 70), Light = C(130, 140, 255) },
	{ Arms = C(255, 176, 240), Blocks = C(255, 214, 90), Light = C(236, 90, 255) },
	{ Arms = C(255, 246, 170), Blocks = C(255, 224, 92), Light = C(255, 170, 90), Rainbow = true },
}

local PortalFront = {}

function PortalFront.new(at: CFrame)
	local folder = Instance.new("Folder")
	folder.Name = "PortalFront"
	local function plate(z)
		local p = Instance.new("Part")
		p.Size, p.Transparency = V(1, 1, 0.05), 1
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame = at * CFrame.new(0, 0, z)
		p.Parent = folder
		return p
	end
	local function picture(part, name, brightness)
		local id = FXKit.tex(name)
		if not id then
			return nil
		end
		local gui = Instance.new("SurfaceGui")
		gui.Face, gui.CanvasSize, gui.LightInfluence, gui.Brightness = Enum.NormalId.Front, Vector2.new(256, 256), 0, brightness
		gui.MaxDistance, gui.Active, gui.ResetOnSpawn = 140, false, false
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency, im.Image, im.Active = 1, id, false
		im.AnchorPoint, im.Position, im.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
		im.Parent = gui
		gui.Parent = part
		return im
	end
	local back, mouth = plate(-0.25), plate(-0.8)
	local arms, blocks = picture(back, "vfx_portal_arms", 1.6), picture(mouth, "vfx_portal_blocks", 1.1)
	local lamp = Instance.new("PointLight")
	lamp.Range, lamp.Shadows, lamp.Brightness = 18, false, 0
	lamp.Parent = mouth
	local T = FXKit.T
	local half = { shape = Enum.ParticleEmitterShape.Sphere, style = Enum.ParticleEmitterShapeStyle.Surface, partial = 0.5, dir = Enum.NormalId.Front, inward = true, spread = Vector2.zero }
	local function emitter(o)
		for key, v in half do
			o[key] = v
		end
		return FXKit.emitter(mouth, o)
	end
	local cubes = T.cubes and emitter({ tex = T.cubes, book = "pick", grid = 2, light = 0, influence = 0, brightness = 2.2, life = NumberRange.new(0.75, 0.95), size = FXKit.seq({ 0.75, 0.6, 0.12 }, 0.2),
		alpha = FXKit.fade(0, 0.18, 0.85), speed = NumberRange.new(4, 5), spin = NumberRange.new(-220, 220) }) or nil
	local streaks = T.streak and emitter({ tex = T.streak, life = NumberRange.new(0.5, 0.7), size = FXKit.seq({ 0.25, 0.5, 0.15 }, 0.3), alpha = FXKit.fade(0.2, 0.3, 0.8), speed = NumberRange.new(6, 8),
		orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(0), squash = FXKit.seq({ 1.6 }) }) or nil
	local look, hoop, base, turnA, turnB, shown = LOOKS[1], nil, nil, 0, 0, nil

	local front = {}
	function front.Look(k, inner, glow)
		look = LOOKS[math.clamp(k, 1, #LOOKS)]
		back.Size, mouth.Size = V(2 * inner, 2 * inner, 0.05), V(2 * inner + 1.4, 2 * inner + 1.4, 0.05)
		if hoop and base then
			hoop.Color = base
		end
		hoop, base = glow, glow and glow.Color
		if arms then
			arms.ImageColor3 = look.Arms
		end
		if blocks then
			blocks.ImageColor3 = look.Blocks
			blocks.Size = UDim2.fromScale(2 * inner / mouth.Size.X, 2 * inner / mouth.Size.X)
		end
		lamp.Color = look.Light
		if cubes then
			cubes.Color = ColorSequence.new(look.Blocks)
		end
		if streaks then
			streaks.Color = ColorSequence.new(look.Arms:Lerp(WHITE, 0.4))
		end
	end
	function front.Step(dt, k, awake, calm)
		local on = k > 0.05
		if on ~= shown then
			shown = on
			folder.Parent = if on then workspace else nil
		end
		if not on then
			return
		end
		local beat = if calm then 0.5 else 0.5 + 0.5 * math.sin(os.clock() * (2 + 2 * awake))
		if not calm then
			turnA, turnB = (turnA + dt * (95 + 150 * awake)) % 360, (turnB + dt * (60 + 110 * awake)) % 360
		end
		if arms then
			arms.Rotation, arms.ImageTransparency = turnA, 0.3 - 0.2 * awake - 0.1 * beat
			arms.Size = UDim2.fromScale(k, k)
		end
		if blocks then
			blocks.Rotation, blocks.ImageTransparency = turnB, 1 - k
		end
		lamp.Brightness = k * (0.5 + 0.2 * beat + 0.6 * awake)
		local rate = if calm or k < 0.9 then 0 else (4 + 10 * awake) * FXKit.DeviceScale
		for _, e in { cubes, streaks } do
			e.Enabled, e.Rate = rate > 0, rate
		end
		if hoop then
			local c = if look.Rainbow and not calm then Color3.fromHSV(os.clock() * 0.12 % 1, 0.5, 0.58) else base
			hoop.Color = c:Lerp(WHITE, 0.12 * beat + 0.22 * awake)
		end
	end
	function front.Destroy()
		folder:Destroy()
	end
	return front
end

return PortalFront
