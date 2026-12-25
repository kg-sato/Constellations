--!strict
-- RevealWayFire (2026-12-24, docs/FILM_VARIETY.md section 2): way 3 into a pet's reveal. At night, in the lee of the broken wall, his chin on
-- the cloud as on the rim of a pot, its light on his face from below and his shadow big on the stones. He knocks, something knocks back;
-- the louder it gets the harder he tries to keep it secret. The lens is close, low, straight before him.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local Kit = require((script.Parent :: Instance):WaitForChild("RevealWayKit") :: ModuleScript) :: any
local LightingFx = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("LightingFx") :: ModuleScript) :: any

local V, RGB, turn = Vector3.new, Color3.fromRGB, CFrame.Angles
local smooth, seg, even, but, track, stage, struck = Kit.smooth, Kit.seg, Kit.even, Kit.but, Kit.track, Kit.stage, Kit.struck
local WHITE = Color3.new(1, 1, 1)
local PI, RAD = math.pi, math.rad(1)

local NIGHT = { ClockTime = 13, Brightness = 0.3, Ambient = RGB(50, 58, 94), OutdoorAmbient = RGB(80, 93, 148), ExposureCompensation = 0,
	AtmosphereDensity = 0.3, AtmosphereColor = RGB(30, 36, 64), AtmosphereDecay = RGB(14, 17, 34), Haze = 1 }
local SPOT = CFrame.new(-47, 0, -17.8) * turn(0, 35 * RAD, 0) -- in the lee of the broken wall, +Z away from it

local STOOP = V(12, 0, 14) -- his legs, behind it
local CHIN = even(V(84, 0, 12), 8, STOOP, 28, V(-22), V(14)) -- stooped behind it, arms and chin on its top
local PEEK = but(CHIN, { Waist = V(-36, 0, 6), Neck = V(6, 0, 12) })
local RAP_UP = but(CHIN, { RArm = V(112, 0, -4), RElbow = V(44), Waist = V(-26, 6, 0), Neck = V(10, -6, -8) })
local RAP_ON = but(CHIN, { RArm = V(84, 0, -8), RElbow = V(-46), Waist = V(-30, 6, 0), Neck = V(4, -6, -8) })
local EAR = but(CHIN, { Waist = V(-30, 0, -14), Neck = V(4, 0, -56) }) -- it lies on the cloud
local UP = even(V(58, 0, 44), 66, STOOP, 24, V(4), V(8)) -- back from it, hands off
local COVER = even(V(92, 0, -14), -72, V(16, 0, 10), 70, V(-50), V(42)) -- both hands hang down before the light
local GUARD = even(V(72, 0, 30), 10, STOOP, 26, V(-28), V(20)) -- arms round it, himself over it
local THROW = even(V(84, 0, 34), 46, V(84, 0, 20), 30, V(-6), V(-4)) -- on his seat, hands before him
local GRIP = even(V(80, 0, 16), 4, STOOP, 34, V(-26), V(18))

-- his shadow, big on the wall. No lamp throws one in this game, so it is a picture of black copies of his body, seen from where
-- the fire is, on unseen panes before the stones. (The pictures hang in the PlayerGui: under workspace nobody would see them.) Without his
-- wings: folded they only make a lump of it.
local PANES = { { -4.7, 13, 0, 6.2, -8.05 }, { -4.7, 7.7, 6.2, 9.25, -8.27 } } -- left, right, foot, top, how far back: the wall's top row is shorter
local FOOT, FROM, LANDS = V(0, 0, -2.5), V(-0.45, -0.14, 1).Unit, 5.4 -- he stands there, the light comes from there, his shadow stands there
local FAR = 60
local function shadow(env: any, parts: { any }): (grow: number, side: number, dark: number) -> ()
	local real, panes = {}, {}
	for _, d in if env.Avatar.Model then env.Avatar.Model:GetDescendants() else {} do
		if d:IsA("BasePart") and d.Transparency < 1 and not d:FindFirstChildWhichIsA("WrapLayer") and not d:FindFirstAncestor("ConstellationWings") then
			table.insert(real, d)
		end
	end
	for _, w in PANES do
		local pane = Instance.new("Part")
		pane.Name, pane.Anchored, pane.CanCollide, pane.CanQuery, pane.CanTouch, pane.CastShadow, pane.Transparency = "Shadow", true, false, false, false, false, 1
		pane.Size = V(w[2] - w[1], w[4] - w[3], 0.05)
		pane.CFrame = env.AtCF(SPOT * CFrame.new((w[1] + w[2]) / 2, (w[3] + w[4]) / 2, w[5] - 0.025))
		local gui = Instance.new("SurfaceGui")
		gui.Name, gui.Face, gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence = "FireShadow", Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 50, 0
		gui.ResetOnSpawn, gui.Adornee = false, pane
		local view, cam, copy = Instance.new("ViewportFrame"), Instance.new("Camera"), {}
		view.Size, view.BackgroundTransparency, view.Ambient, view.LightColor, view.ImageTransparency = UDim2.fromScale(1, 1), 1, RGB(8, 9, 30), RGB(0, 0, 0), 1
		cam.Parent = view
		view.CurrentCamera, view.Parent = cam, gui
		for i, d in real do
			local p = d:Clone()
			p:ClearAllChildren()
			p.Anchored, p.Material, p.Color, p.Parent = true, Enum.Material.SmoothPlastic, RGB(0, 0, 0), view
			copy[i] = p
		end
		gui.Parent = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
		pane.Destroying:Connect(function()
			gui:Destroy()
		end)
		pane.Parent = env.Folder
		table.insert(parts, pane)
		table.insert(panes, { view = view, cam = cam, copy = copy, x = (w[1] + w[2]) / 2, y = (w[3] + w[4]) / 2, high = w[4] - w[3] })
	end
	local from, fire = env.AtCF(SPOT):Inverse(), CFrame.lookAt(FOOT + FAR * FROM, FOOT)
	return function(grow: number, side: number, dark: number)
		for _, w in panes do
			w.view.ImageTransparency = 1 - dark
			w.cam.FieldOfView = 2 * math.deg(math.atan(w.high / grow / 2 / FAR))
			w.cam.CFrame = fire * CFrame.new((w.x - LANDS - side) / grow, w.y / grow, 0)
			for i, d in real do
				w.copy[i].CFrame = from * d.CFrame -- (one by one: a picture is only drawn anew for a part that is moved by itself)
			end
		end
	end
end

return function(K: any): any
	local env, r, n, cue, sfx, act = K.env, K.r, K.n, K.cue, K.sfx, K.act
	local H = stage(K, NIGHT, 0, 0)
	local W: any = { Back = function()
		r.fire, r.reach, r.soft = nil, nil, nil
		H.back()
	end }
	r.place = SPOT.Position
	r.fire, r.reach, r.soft = -0.5, 22, 0.5 -- no flame yet: it wakes when he knocks on it. (Which is also when the engine's lamps begin to work.)
	local flame, cast = 0, nil :: any
	local function at(x: number, y: number, z: number): Vector3 -- from the fire (never mirrored: a fallen drum lies on its other side)
		return SPOT * V(x, y, z)
	end
	local function shot(o: any)
		table.insert(K.shots, o)
	end

	local function cloudAt(T: number): CFrame
		local b, since = struck(r, T)
		local jump, tip = 0, 0
		if b then
			jump = 1.5 * b.P * smooth(since / 0.07) * (1 - smooth(seg(since, 0.07, 0.3)))
			tip = 0.14 * (0.4 + b.P) * math.exp(-5 * since) * math.sin(since * 34)
		end
		local boil = smooth(seg(T, r.shakeAt, r.shakeAt + 0.3)) -- the lid of a pot
		tip += 0.07 * boil * math.sin(T * 41)
		jump += 0.22 * boil * math.abs(math.sin(T * 23))
		return SPOT * CFrame.new(0, 0.1 + jump, 0) * turn(-0.16, 0, tip)
	end
	local HERE, SEAT = V(0, 1.95, -2.5), V(0, 0.62, -4.4)
	local hips, go = track(HERE)
	local sparks: { any } = {}
	local burn = 0
	local function build()
		for i = 1, if env.Phone then 8 else 14 do -- sparks, as from a fire
			local p = Instance.new("Part")
			p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = "Spark", true, false, false, false, false
			p.Material = Enum.Material.Neon
			p.Parent = env.Folder
			table.insert(sparks, { p = p, at = i * 0.27 % 1, v = 0.3 + 0.05 * (i * 5 % 7), a = i * 2.4, s = 0.06 + 0.02 * (i % 4) })
			table.insert(H.parts, p)
		end
		for i = 1, 7 do -- and the stones round it
			local a = (i - 4) * 0.52
			local s = env.Prop("Stage/Rock" .. ({ "A", "B", "C" })[i % 3 + 1], SPOT * CFrame.new(3.3 * math.sin(a), -0.1, 0.3 + 3.1 * math.cos(a)) * turn(0, i * 1.7, 0), 0.062 + 0.012 * (i * 3 % 4))
			if s then
				table.insert(H.parts, s)
			end
		end
	end
	function W.Move(T: number, dt: number)
		if #sparks == 0 then
			build()
			cast = shadow(env, H.parts)
		end
		env.Cloud.At(cloudAt(T))
		local wave = 0.5 * math.sin(T * 9.1) + 0.5 * math.sin(T * 14.7 + 1)
		r.lampAt = SPOT * V(0.2 * wave, 2.8 + 0.1 * math.sin(T * 11.3), 2 + 0.12 * wave)
		H.body(SPOT * hips(T), SPOT.Rotation * turn(0, PI, 0))
		-- the flame, in the colour of the last knock, on everything at once: a lamp's light alone comes too late and too weak on a phone
		local shake = smooth(seg(T, r.shakeAt, r.hushAt))
		local glow = math.min(0.3 * flame * (1 + 0.12 * wave) + 0.5 * r.flash * (0.4 + 0.6 * r.p) + 0.3 * shake, 0.62)
		local lit = LightingFx.Fit({ Ambient = NIGHT.Ambient:Lerp(r.color, 0.75 * glow), OutdoorAmbient = NIGHT.OutdoorAmbient:Lerp(r.color, glow) })
		Lighting.Ambient, Lighting.OutdoorAmbient = lit.Ambient, lit.OutdoorAmbient
		cast(1.42 + 0.05 * wave + 0.3 * r.flash * (0.5 + 0.5 * r.p) + 0.1 * shake, 0.12 * math.sin(T * 11.3), 0.16 + 0.3 * flame + 0.2 * r.flash)
		burn += dt * (1 + 5 * r.flash)
		for _, e in sparks do
			local u = (e.at + burn * e.v) % 1
			local w = 0.5 + 1.5 * u
			e.p.CFrame = env.AtCF(SPOT * CFrame.new(w * math.sin(e.a + burn * 1.3), 1.2 + 7 * u, 1 + w * math.cos(e.a * 1.7 + burn)) * turn(burn * 3 + e.a, e.a, 0))
			e.p.Size = Vector3.one * e.s * (1 - u) * (1 + 0.8 * r.flash)
			e.p.Color = r.color:Lerp(WHITE, 0.35)
		end
	end

	local function rap(second: number, to: number) -- his knuckles on it, and it wakes a little
		cue(second, { Do = function()
			flame, r.fire = to, -0.5 + 0.8 * to
			r.flash = math.max(r.flash, 0.35 * to)
			env.Cloud.Knock(0.25, 0.4)
		end })
		act(second - 0.13, RAP_UP, 0.09)
		act(second - 0.03, RAP_ON, 0.04)
		sfx(second, "LaunchThump", 0.3, 1.9)
		sfx(second, "Whack", 0.16, 1.9)
	end
	function W.Hit(second: number, k: number, quick: boolean?)
		local p = K.power(k)
		if quick then
			act(second + 0.02, if k % 2 == 0 then UP else GRIP, 0.08)
			go(second, HERE + V(0, 0.12 * k, -0.2 * k), 0.1)
			return
		end
		if k >= 5 then
			act(second + 0.02, THROW, 0.12, "open")
			go(second, SEAT, 0.3, 1.2)
			act(second + 0.6, but(THROW, { Neck = V(16) }), 0.4, "fold")
			return
		end
		act(second + 0.02, UP, 0.09)
		go(second, HERE + V(0, 0.3, -0.3 - 0.8 * p), 0.12)
		go(second + 0.4, HERE, 0.4)
	end
	function W.Open(): number
		sfx(0, "BedStorm", 0.3, 0.8)
		sfx(0, "EmbersLoop", 0.8)
		sfx(0, "CueStars", 0.9, 1, { Land = 12, FadeIn = 1.5 })
		-- one small light in the dark
		shot({ At = 0, Mm = { 32, 36 }, Cam = { at(-9, 3, 46), at(-5, 2.6, 31) }, Look = { at(0, 7.4, 0), at(0, 5.6, 0) },
			Grade = { Tint = RGB(230, 236, 255), Contrast = 0.08, Saturation = 0, In = 0.05 } })
		act(0, CHIN, 0.01)
		-- close: his chin on it
		shot({ At = 2.1, Mm = { 32, 36 }, Hand = 0.12, Soft = 0.2, Cam = { at(3, 2.8, 8.9), at(2.3, 3.1, 8) }, Look = { at(1.5, 3.8, 0), at(1.2, 4, 0) } })
		act(2.6, PEEK, 0.5)
		-- he knocks
		shot({ At = 3.5, Mm = { 50, 55 }, Hand = 0.12, Soft = 0.3, Cam = { at(3.6, 3.6, 7.4), at(3, 3.6, 6.8) }, Look = { at(0.1, 3.7, 0), at(0, 3.7, 0) } })
		rap(3.8, 0.6)
		rap(4.06, 1)
		return 4.3
	end
	local SHOTS: { any } = {
		{ Mm = { 36, 41 }, Hand = 0.12, Soft = 0.2, Cam = { at(2, 2.6, 8.9), at(1.5, 3, 8.1) }, Look = { at(1.3, 4.1, -0.6), at(1, 4.4, -0.8) } },
		{ Mm = { 50, 55 }, Hand = 0.12, Soft = 0.25, Cam = { at(-2.6, 3.4, 7.8), at(-2, 3.6, 7.2) }, Look = { at(0, 4.1, -0.8), at(0, 4.4, -0.8) } },
		{ Mm = 22, Hand = 0.15, Cam = { at(4.6, 0.9, 8.9), at(3.8, 0.8, 7.9) }, Look = { at(2.4, 4.7, -4), at(2.2, 5, -4) } },
		{ Mm = { 28, 31 }, Hand = 0.2, Cam = { at(5.4, 2.3, 6.2), at(4.2, 2.2, 5.6) }, Look = { at(0, 3.6, -1.6), at(0, 3.9, -1.6) } },
		{ Mm = 25, Hand = 0.2, Ease = "In", Cam = { at(-9, 1.6, 6.4), at(-9.6, 5, 6), at(-9.4, 10, 5) }, Look = { at(0, 3.4, -2.4), at(0, 3, -3.4) } },
		{ Mm = { 26, 28 }, Hand = 0.1, Cam = { at(-12, 2.4, 64), at(-8, 2.2, 50) }, Look = { at(0, 10, 0), at(0, 8.4, 0) } },
	}
	function W.Shot(k: number, t: number)
		local o = table.clone(SHOTS[k])
		o.At = t
		shot(o)
		local hit = t + K.HIT[k]
		if k == 1 then -- did you hear that?
			act(t, CHIN, 0.12)
			cue(hit + 0.4, { Do = function()
				env.Act(CHIN, 0.3)
				env.Gaze(at(0.4, 2.6, 8))
				env.Face("awe")
			end })
		elseif k == 2 then -- he listens
			act(t, EAR, 0.01)
			cue(t, { Do = function()
				env.Gaze(at(-2, 3, 8))
			end })
			act(hit + 0.4, GRIP, 0.2)
		elseif k == 3 then -- not so loud! both hands before it, and nobody saw?
			act(t, CHIN, 0.01)
			act(hit + 0.22, COVER, 0.14)
			cue(hit + 0.36, { Do = function()
				env.Gaze(at(-14, 4, 8))
			end })
			cue(hit + 0.6, { Do = function()
				env.Gaze(at(14, 4, 8))
			end })
		elseif k == 4 then
			act(t, COVER, 0.01)
			act(hit + 0.3, GUARD, 0.2, "open")
			cue(t, { Do = function()
				env.Gaze(at(0, 1, 4))
			end })
		end
	end
	function W.Fast(t: number)
		shot({ At = t, Mm = { 46, 38 }, Hand = 0.25, Cam = { at(-0.8, 2.9, 9.4), at(-0.4, 2.6, 9.8) }, Look = { at(0, 3.5, -1), at(0, 3.8, -1) } })
	end
	function W.Dark(t: number)
		go(t, HERE, 0)
		act(t, GRIP, 0.01, "fold")
		shot({ At = t, Mm = { 56, 85 }, Hand = 0.2, Soft = 0.15, Cam = { at(0.8, 3.2, 9), at(0.3, 3.6, 7.8) }, Look = function()
			return K.head() - V(0, 0.4, 0)
		end })
	end
	function W.Shake(t: number)
		go(t, HERE + V(0, 0.45, 0), 0) -- the lid will not stay on: he lies on it
		act(t, GRIP, 0.01, "fold")
		cue(t, { Do = function()
			env.Face("wince")
			env.Gaze(at(0, 3, 10))
		end })
		shot({ At = t, Mm = { 28, 46 }, Ease = "In", Hand = 0.4, Roll = { 0, 4 }, Cam = { at(1.6, 2.4, 8.9), at(0.4, 3, 8) }, Look = { at(0.8, 3.7, 0), at(0, 3.7, 0) } })
	end
	function W.Short(): (number) -> ()
		shot({ At = 0, Mm = { 33, 37 }, Hand = 0.2, Cam = { at(2.6, 2.7, 8.9), at(2, 2.9, 8.2) }, Look = { at(1.3, 3.9, -0.5), at(1.1, 4.1, -0.5) },
			Grade = { Tint = RGB(230, 236, 255), Contrast = 0.08, Saturation = 0 } })
		sfx(0, "BedStorm", 0.3, 0.8)
		sfx(0, "EmbersLoop", 0.8)
		act(0, CHIN, 0.01)
		rap(0.5, 1)
		return function(at4: number)
			shot({ At = at4, Mm = 22, Hand = 0.3, Cam = { at(4.6, 0.9, 8.9), at(3.9, 0.8, 8.1) }, Look = { at(2.4, 4.7, -4), at(2.2, 5, -4) } })
		end
	end
	return W
end
