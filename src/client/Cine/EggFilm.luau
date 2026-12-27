--!nocheck
-- Cine/EggFilm (2026-12-27, docs/WINTER_EGG.md): a Winter Egg hatches, on the open lawn before the launch pad.
--   One: it drops out of the sky beside him and knocks him off his feet. He lays his ear to it, and something knocks back from inside:
--   three times, each knock a crack, the light in it already the colour of what is coming. It bursts, he lands on his seat in the snow, and
--   over him stands the creature and does its own move.
--   Three or ten: they come down in a row. He runs along behind it and knocks at each one with his fist, each bursts as he passes, and what
--   was in it leaps out towards the lens; the rarest is the last. Then all of them stand there, he beside them.
--     Play({ Eggs = { species, ... }, Done = fn(why)? }) -> film | nil      nil = not now, or no egg model. It waits a few frames first: the
--                                                                          creatures are built before the film begins
-- Cinematics' scene "Eggs" starts it with what the server has rolled and saved (the "Reward" notice of the receipt). A click goes to the last
-- picture, which shows everything he got. Reduced Motion: two still pictures, the eggs and what was in them.
-- The place's axes: x to the right in the picture, z towards the lens. Studio: tools/film_lab.py <worker> egg1 egg3 egg10
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local PetCard = require(Client:WaitForChild("UI"):WaitForChild("PetCard"))
local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local EggFilm = {}

local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local U, WHITE, ICE = Vector3.yAxis, Color3.new(1, 1, 1), RGB(150, 240, 255)
local PLACE = WorldConfig.Hub.LaunchPad + V(0, 0, 30) -- between the pad and the pens; nothing stands there
local AWAY = CF(0, -90, 0)
local DUSK = { Brightness = 0.9, OutdoorAmbient = RGB(92, 104, 158), Ambient = RGB(70, 80, 126), ExposureCompensation = -0.45 }
-- how far apart the eggs stand, how large they are, and the longest side a creature may have
local ROW = { [1] = { Gap = 0, Egg = 1, Pet = 12 }, [3] = { Gap = 9.6, Egg = 1, Pet = 8.6 }, [10] = { Gap = 6.3, Egg = 0.85, Pet = 6.2 } }

local POSES = { -- degrees
	Up = { Waist = V(8), Neck = V(30), LArm = V(10, 0, -22), LElbow = V(30), RArm = V(10, 0, 22), RElbow = V(30), LLeg = V(-3, 0, -6), RLeg = V(3, 0, 6) },
	Jump = { Waist = V(-12), LArm = V(70, 0, -70), LElbow = V(40), RArm = V(70, 0, 70), RElbow = V(40), LLeg = V(58, 0, -16), LKnee = V(-80), RLeg = V(36, 0, 16), RKnee = V(-70) },
	Ear = { Root = V(0, 0, -14), RootDrop = V(0.12), Waist = V(-10, 0, -12), Neck = V(2, 0, -16), LArm = V(96, 0, -34), LElbow = V(28), RArm = V(18, 0, 18), RElbow = V(70), LLeg = V(20, 0, 2), LKnee = V(-34), RLeg = V(-4, 0, 14), RKnee = V(-6) },
	Oh = { Waist = V(4, 0, 4), Neck = V(4, 0, 6), LArm = V(60, 0, 6), LElbow = V(104), RArm = V(60, 0, -6), RElbow = V(104), LLeg = V(6, 0, -6), LKnee = V(-10), RLeg = V(-4, 0, 6) },
	Duck = { Root = V(-8), RootDrop = V(0.34), Waist = V(-26, 0, 8), Neck = V(-14), LArm = V(128, 0, 14), LElbow = V(104), RArm = V(128, 0, -14), RElbow = V(104), LLeg = V(74, 0, -12), LKnee = V(-104), RLeg = V(64, 0, 12), RKnee = V(-100) },
	Blown = { Waist = V(-28), Neck = V(-8), LArm = V(96, 0, -36), LElbow = V(20), RArm = V(96, 0, 36), RElbow = V(20), LLeg = V(84, 0, -16), LKnee = V(-22), RLeg = V(70, 0, 16), RKnee = V(-30) },
	Seat = { Root = V(20), RootDrop = V(1), Waist = V(-8), Neck = V(24), LArm = V(-46, 0, -24), LElbow = V(8), RArm = V(-46, 0, 24), RElbow = V(8), LLeg = V(80, 0, -20), LKnee = V(-24), RLeg = V(74, 0, 20), RKnee = V(-52) },
	Yes = { Root = V(10), RootDrop = V(1), Waist = V(2), Neck = V(20), LArm = V(160, 0, -26), LElbow = V(20), RArm = V(160, 0, 26), RElbow = V(20), LLeg = V(82, 0, -22), LKnee = V(-30), RLeg = V(78, 0, 22), RKnee = V(-44) },
	Stop = { Root = V(12), RootDrop = V(0.12), Waist = V(-6), LArm = V(40, 0, -70), LElbow = V(30), RArm = V(40, 0, 70), RElbow = V(30), LLeg = V(34, 0, -12), LKnee = V(-20), RLeg = V(8, 0, 12), RKnee = V(-34) },
	Cheer = { Waist = V(8), Neck = V(12), LArm = V(158, 0, -28), LElbow = V(18), RArm = V(158, 0, 28), RElbow = V(18), LLeg = V(-3, 0, -12), RLeg = V(3, 0, 12) },
}
local known = false

local function model(name)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	return assets and assets:FindFirstChild("Pets") and assets.Pets:FindFirstChild(name)
end

-- an egg of one size, every piece where it belongs from the middle of its foot. Its four shells hang on their hinges
local function build(src, scale, into)
	local egg, foot = {}, src:GetPivot()
	for _, d in src:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local p, joint = d:Clone(), d:FindFirstChild("Joint")
			local rest = foot:ToObjectSpace(d.CFrame)
			local hinge = if joint then foot:PointToObjectSpace(joint.WorldPosition) * scale else Vector3.zero
			p:ClearAllChildren()
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.Size, p.CFrame, p.Parent = d.Size * scale, AWAY, into
			local kind = string.match(d.Name, "^Shell") or string.match(d.Name, "^Core") or string.match(d.Name, "^Star") or "Body"
			local out = hinge * V(1, 0, 1)
			table.insert(egg, { P = p, Size = p.Size, Rest = rest.Rotation + rest.Position * scale, Hinge = hinge, Kind = kind, Out = if out.Magnitude > 0.1 then out.Unit else U, Glow = d.Material == Enum.Material.Neon })
		end
	end
	return egg
end

function EggFilm.Play(o)
	local EventFilm, EventWays = require(script.Parent:FindFirstChild("EventFilm")), require(script.Parent:FindFirstChild("EventWays"))
	local pvc, src = FlightFilm.Get("PetVisualController"), model(if #o.Eggs > 1 then "WinterEggSmall" else "WinterEgg") or model("WinterEgg")
	if not (pvc and src) or #o.Eggs == 0 then
		return nil
	end
	local n = #o.Eggs
	local row = ROW[n] or ROW[10]
	local eggs = {}
	for i, id in o.Eggs do
		local def = PetsConfig.Get(id)
		eggs[i] = { Id = id, Rarity = def.Rarity, Tier = PetsConfig.Rarities[def.Rarity].Tier, Color = PetsConfig.Rarities[def.Rarity].Color, Flying = def.Flying, I = i }
	end
	table.sort(eggs, function(a, b)
		return if a.Tier ~= b.Tier then a.Tier < b.Tier else a.I < b.I
	end)
	pvc.SpawnRevealPets({}, AWAY)
	for _, e in eggs do -- one a frame: built all at once they held the picture
		local long = PetsConfig.Footprint[e.Id] or 10
		e.Scale = math.min(1, row.Pet / long)
		e.Pet = pvc.SpawnAerialPet({ SpeciesId = e.Id, Rarity = "Common", Scale = e.Scale, MutMod = "None" }, AWAY, 0, { Walk = true, GroundY = AWAY.Y }) -- (Common: no reveal effect of the landing's)
		task.wait()
	end
	local function strike()
		for _, e in eggs do
			if e.Pet then
				pvc.RemoveRevealPet(e.Pet)
				e.Pet = nil
			end
		end
	end
	local c = EventFilm.Measure(V(0, 0, 1), 0)
	if not c then
		strike()
		return nil
	end
	c.Foot, c.Name = PLACE, "Eggs"
	local star = eggs[n]
	local rich = star.Tier >= 6 -- Divine and rarer stay a little longer

	------------------------------------------------------------------------------------------------ the seconds

	local calm = FXKit.calm(c.State)
	local SEE, KNOCKS, RUN, FIN, END = 0.56, { 0.8, 1.02, 1.24 }, 0.8, nil, nil
	for i, e in eggs do
		e.X = (i - (n + 1) / 2) * row.Gap
		e.Land = if calm then -1 elseif n == 1 then 0.36 else 0.3 + (if n > 3 then 0.045 else 0.12) * i
		e.Pop = if calm then 0.95 elseif n == 1 then 1.42 else RUN + 0.2 + (if n > 3 then 0.27 else 0.5) * (i - 1)
	end
	FIN = if calm then star.Pop elseif n == 1 then star.Pop + 0.02 else star.Pop + 0.42
	END = FIN + (if calm then 2 elseif n == 1 then 2 else 1.9) + (if rich then 0.5 else 0)
	local L = END + (if calm then 0.05 else 0.3)
	c.Skip = if n == 1 then star.Pop + 0.4 else FIN
	c.SkipAfter = 0.4
	local k, w = EventWays.With(c)
	local track, act, smooth, out, bump = w.track, w.act, w.smooth, w.out, w.bump
	if not known then
		known = true
		w.poses(POSES)
	end
	local function at(x, y, z)
		return PLACE + V(x, y, z)
	end

	------------------------------------------------------------------------------------------------ the eggs and what is in them

	local s = row.Egg
	local MID, OUTZ = 3.4 * s, 4.6 * s -- the middle of an egg; how far before it the creature lands
	for i, e in eggs do
		e.Egg = build(src, s, k.Set)
		e.High = (tonumber(e.Pet and e.Pet:GetAttribute("GameHeight")) or 7) * e.Scale
		e.To = V(e.X + (if n == 1 then 1.6 else 0), if e.Flying then 0.7 * e.Scale else 0, OUTZ)
		e.Turn = PI + (if n == 1 then -0.32 else 0.16 * math.sin(2.4 * i)) -- it looks at the lens; a single one half at him
	end

	local function pose(e, t)
		if t < e.Land - 0.4 then
			return
		end
		local x = t - e.Pop
		if x > 0.9 and e.Gone then
			return
		end
		e.Gone = x > 0.9
		local up = 46 * math.max(1 - (t - e.Land + 0.4) / 0.4, 0)
		local squash = bump(t, e.Land, e.Land + 0.16)
		local crack, lean = 0, 0.05 * math.sin(34 * (t - e.Land)) * (1 - smooth((t - e.Land) / 0.35))
		if n == 1 then
			for i, q in KNOCKS do
				crack += smooth((t - q) / 0.05) / 3
				lean += 0.09 * math.sin(26 * (t - q)) * bump(t, q, q + 0.24) * (if i % 2 == 0 then -1 else 1)
			end
		else
			crack = smooth((t - e.Pop + 0.13) / 0.05)
			lean -= 0.13 * bump(t, e.Pop - 0.13, e.Pop + 0.05)
		end
		if calm then
			crack = 0.6
		end
		local base = CF(at(e.X, up - 0.25 * s * squash, 0)) * ANG(0, PI + rad(20), 0) * ANG(0, 0, lean)
		local open = rad(4.5) * crack * (1 + 0.25 * math.sin(40 * t) * (if x < 0 then 1 else 0)) + rad(80) * out(x / 0.3)
		for i, q in e.Egg do
			local cf = base
			if q.Kind == "Shell" then
				if x > 0 then
					cf = cf + base:VectorToWorldSpace(q.Out) * (13 * x) * s + U * (9 * x - 19 * x * x) * s
					q.P.Size = q.Size * math.max(1 - smooth((x - 0.35) / 0.4), 0.02)
				end
				cf = cf * CF(q.Hinge) * CFrame.fromAxisAngle(U:Cross(q.Out), open + 5 * math.max(x, 0)) * CF(-q.Hinge)
			elseif q.Kind == "Core" then
				q.P.Size = q.Size * (1 + 0.35 * out(x / 0.2))
				q.P.Transparency = smooth((x - 0.02) / 0.2)
			elseif q.Kind == "Star" then
				cf = cf + U * (30 * math.max(x, 0) + 0.12 * math.sin(3 * t + e.X))
				q.P.Transparency = smooth((x - 0.1) / 0.3)
			end
			if q.Glow then
				q.P.Color = ICE:Lerp(e.Color, if n == 1 then math.min(crack * 1.4, 1) else crack)
			end
			local hide = x > 0 and (q.Kind == "Core" and x > 0.25 or q.Kind == "Shell" and x > 0.76 or q.Kind == "Star" and x > 0.42)
			k.move(q.P, if hide then AWAY else cf * q.Rest)
		end
	end
	local function put(e, t) -- the creature: out of the light, over the shells, onto the grass before its nest
		local x = t - e.Pop
		if not e.Pet or x < 0 or e.Down then
			return
		end
		local u = if calm then 1 else math.min(x / 0.34, 1)
		local p = V(e.X, 0.5 * MID, 0):Lerp(e.To, u) + U * ((1.5 + 0.35 * e.High) * math.sin(PI * u))
		pvc.MoveRevealPet(e.Pet, CF(at(p.X, p.Y, p.Z)) * ANG(0, e.Turn, 0) * ANG(rad(14) * math.sin(2 * PI * u), 0, 0), true)
		e.Down = u >= 1
	end

	------------------------------------------------------------------------------------------------ him: { place, the way he faces }

	local half = (n - 1) / 2 * row.Gap
	local first, last = -half - 0.85 * row.Gap, if n > 3 and not calm then star.X + 1.8 else half + 0.95 * row.Gap -- where he sets off, where he stands at the end
	local TRACK = -1.6 - 2.05 * s -- behind the eggs
	local SEAT = V(-6.6, 0, OUTZ + 2.4)
	local function where(t) -- place, turn (pi = he faces the lens, more = to the right in the picture)
		if n == 1 then
			local p = V(-4.6, 0, 1.6)
			if calm then
				return if t < star.Pop then p else V(-6.2, 0, OUTZ + 1.4), PI + (if t < star.Pop then 0.5 else 0.3)
			end
			p += U * (1.1 * bump(t, star.Land, star.Land + 0.26)) + V(-0.8 * smooth((t - star.Land) / 0.2), 0, 0)
			p = if t >= SEE then V(-3.7, 0, 1) else p
			p += V(-0.35 * smooth((t - KNOCKS[2]) / 0.08) - 0.7 * smooth((t - KNOCKS[3]) / 0.12), 0.28 * bump(t, KNOCKS[1], KNOCKS[1] + 0.16), 0)
			local x = math.clamp((t - star.Pop) / 0.4, 0, 1)
			return p:Lerp(SEAT, out(x)) + U * (2.1 * math.sin(PI * x)), track(t, { { 0, PI + 0.9 }, { SEE - 0.02, PI + 0.9 }, { SEE, PI + 0.3 }, { star.Pop, PI + 0.35 }, { star.Pop + 0.3, PI + 0.95 } })
		end
		if calm then
			return V(if t < star.Pop then first else last, 0, OUTZ - 1), PI
		end
		local x = track(t, { { RUN - 0.2, first }, { RUN, first + 0.2 * row.Gap } })
		if t >= RUN then -- past each egg just as it bursts
			local e, a = eggs[1], first + 0.2 * row.Gap
			x = if t < e.Pop then a + (e.X + 0.6 - a) * (t - RUN) / (e.Pop - RUN) elseif t < star.Pop then e.X + 0.6 + (star.X - e.X) * (t - e.Pop) / (star.Pop - e.Pop)
				else star.X + 0.6 + (last - star.X - 0.6) * out((t - star.Pop) / 0.5)
		end
		return V(x, 0, if n > 3 then TRACK else TRACK + (OUTZ - 1 - TRACK) * smooth((t - star.Pop - 0.1) / 0.4)), track(t, { { RUN - 0.2, PI + 0.7 }, { RUN - 0.05, 1.5 * PI }, { star.Pop + 0.2, 1.5 * PI }, { star.Pop + 0.5, PI - 0.25 } })
	end
	local MOVES = if calm then { { -1, "stand", 0.1 }, { star.Pop, "wayCheer", 0.01 } }
		elseif n == 1 then { { -1, "wayUp", 0.1 }, { star.Land - 0.03, "wayJump", 0.07 }, { star.Land + 0.2, "wayOh", 0.1 }, { SEE, "wayEar", 0.01 }, { KNOCKS[1], "wayOh", 0.09 }, { KNOCKS[2], "wayOh2", 0.1 },
			{ KNOCKS[3], "wayDuck", 0.1 }, { star.Pop, "wayBlown", 0.06 }, { star.Pop + 0.36, "waySeat", 0.12 }, { star.Pop + 1.15, "wayYes", 0.22 } }
		else { { -1, "wayUp", 0.1 }, { eggs[1].Land, "wayJump", 0.08 }, { eggs[1].Land + 0.2, "wayOh", 0.1 }, { star.Pop + 0.2, "wayStop", 0.1 }, { star.Pop + 0.52, "wayCheer", 0.18 } }
	local function running(t)
		local a, b = math.sin(19 * t), math.cos(19 * t)
		local hit = 0
		for _, e in eggs do -- his right fist, at each egg
			hit = math.max(hit, bump(t, e.Pop - 0.16, e.Pop + 0.03))
		end
		return { Root = V(rad(-9)), Waist = V(rad(-8), rad(-14) * hit, 0), Neck = V(0.12), LLeg = V(0.95 * a), RLeg = V(-0.95 * a), LKnee = V(-0.35 - 0.9 * math.max(b, 0)), RKnee = V(-0.35 - 0.9 * math.max(-b, 0)),
			RArm = V(0.8 * a * (1 - hit) + rad(84) * hit, 0, 0.15 + rad(74) * hit), RElbow = V(1.4 - 1.2 * hit), LArm = V(-0.8 * a, 0, -0.15), LElbow = V(1.4) }
	end

	------------------------------------------------------------------------------------------------ the lens

	local view = workspace.CurrentCamera.ViewportSize
	local wide = view.X / math.max(view.Y, 1)
	local shots, slow = {}, nil
	local function shot(t, q)
		q.At = t
		table.insert(shots, q)
	end
	local big = math.max(if star.Pet then star.Pet:GetExtentsSize().Y else star.High, 0.62 * (PetsConfig.Footprint[star.Id] or 10) * star.Scale, 5)
	local far = (half + 0.95 * row.Gap + 1.5) / (0.6 * wide) -- so that the whole row and he beside it are in a 20 mm picture
	local high = 0 -- where the middle of the single creature is: some rise in their move
	if calm then
		shot(0, if n == 1 then { Cam = at(-3.4, 3.4, 13), Look = at(-1, 3.4, 0), Mm = 30 } else { Cam = at(0, 5, 3 + far), Look = at(0, 2.4, 0), Mm = 20 })
	elseif n == 1 then
		shot(0, { Cam = { at(5.6, 1, 9.6), at(4.9, 1.2, 9) }, Look = { at(-2, 6.6, 0), at(-1.7, 3.3, 0) }, Mm = 24, Ease = "Out", Hand = 0.3 })
		shot(SEE, { Cam = { at(-5.2, 4.3, 8.2), at(-3.9, 4.1, 6.6) }, Look = { at(-2.3, 3.5, 0.4), at(-2.6, 3.6, 0.4) }, Mm = { 34, 38 }, Hand = 0.25 })
	else
		shot(0, { Cam = { at(first - 3.6, 1.3, 6.6), at(first - 2.8, 1.6, 6) }, Look = { at(-half - 1.6, 5 * s, -1), at(-half - 0.4, 2.8 * s, -1) }, Mm = 22, Hand = 0.3 })
		local function ahead()
			return (where(FlightFilm.Now().T))
		end
		local back = if n > 3 then 15 else 17
		shot(RUN, { Cam = function() return PLACE + ahead() + V(3, 3, back) end, Look = function() return PLACE + ahead() + V(-2.6, 2.7, 3) end, Mm = 24, Roll = { 3, -2 }, Hand = 0.35, Ease = "Linear" })
	end
	if n == 1 then
		shot(FIN, { Cam = { at(-2.8, 1.5, OUTZ + 7 + 1.15 * big), at(-3.4, 2.1, OUTZ + 5.6 + 1.1 * big) }, Look = function() return at(-1.3, math.max(0.42 * big, 0.95 * high), 3) end, Mm = 28, Ease = "Out", Hand = 0.25 })
	elseif n > 3 and not calm then -- along the row from its rarest end
		shot(FIN, { Cam = { at(star.X + 6.6, 3.8, OUTZ + 13.6), at(star.X + 6, 3.2, OUTZ + 12) }, Look = at(star.X - 8.4, 2.6, OUTZ - 1.9), Mm = 22, Hand = 0.2, Ease = "Out" })
	else
		shot(FIN, { Cam = { at(-0.6, 5, OUTZ + 1 + far), at(0.6, 4.2, OUTZ + far) }, Look = at(0.8, 1.8 + 0.16 * big, OUTZ - 1), Mm = 20, Hand = 0.2 })
	end
	if not calm then
		shot(END, { Cam = { c.Low, c.View.Position }, Look = k.homeLook(END, L), Mm = { 26, c.Lens }, Ease = "InOut" })
		slow = if n == 1 then { { At = star.Pop + 0.03, Speed = 0.35, For = 0.22, In = 0.03, Out = 0.12 } } else nil
	end

	------------------------------------------------------------------------------------------------ light, snow, sound, words

	local R, T = FXKit.recipe, FXKit.T
	FlightFilm.Fx("EggLand", FXKit.layers(R.cubes(14, 26, 0.7), R.smoke(5, 4.4), R.twinkles(5)))
	FlightFilm.Fx("EggCrack", FXKit.layers(R.cubes(8, 16, 0.35), R.twinkles(5)))
	FlightFilm.Fx("EggBurst", FXKit.layers(R.stars(10, 30), R.cubes(20, 38, 0.8), R.embers(16, 40), R.smoke(4, 5), R.twinkles(10)))
	FlightFilm.GroundRing("EggDust", 5, true)
	local lamp = k.light(star.Color)
	local rays = {} -- through the cracks, out of the middle of the one egg
	if n == 1 and not calm then
		local post = k.part(V(0.2, 0.2, 0.2), WHITE, CF(at(0, MID, 0)), 1)
		for i = 1, 7 do
			local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
			a.Parent, b.Parent = post, post
			local turn = rad(-105 + 35 * (i - 1) + 9 * math.sin(7 * i))
			b.Position = V(math.sin(turn) * 9, math.cos(turn) * 9, 2.5)
			beam.Attachment0, beam.Attachment1, beam.Texture = a, b, T.godray or T.beamSoft or ""
			beam.Color, beam.Transparency = ColorSequence.new(star.Color:Lerp(WHITE, 0.4), star.Color), NumberSequence.new(0.35, 1)
			beam.LightEmission, beam.LightInfluence, beam.FaceCamera, beam.Segments, beam.Enabled = 0.9, 0, true, 1, false
			beam.Parent = post
			rays[i] = beam
		end
	end

	local gui = nil
	local function words() -- what he got: the words of the rescue's cards, for the creatures stand there themselves
		if gui then
			return
		end
		gui = UITheme.screenGui(Players.LocalPlayer:FindFirstChildOfClass("PlayerGui"), "EggWords", 60)
		local kinds, count = {}, {}
		for _, e in eggs do
			if not count[e.Id] then
				table.insert(kinds, e)
			end
			count[e.Id] = (count[e.Id] or 0) + 1
		end
		local size = gui.AbsoluteSize
		local shape = size.X / math.max(size.Y, 1)
		for i, e in kinds do
			local card = PetCard.Small(gui, { SpeciesId = e.Id, Rarity = e.Rarity, SizeTier = "Normal", MutMod = "None" }).Card
			if n > 1 then
				card.PetName.Text = (if count[e.Id] > 1 then count[e.Id] .. "x " else "") .. card.PetName.Text
			end
			local R0 = 1.8
			local high = math.min(if n == 1 then 0.2 else 0.17, 0.92 * shape / (#kinds * R0 * 1.06))
			local step = high * R0 * 1.06 / shape
			local to = UDim2.fromScale(0.5 + (i - (#kinds + 1) / 2) * step + (if n == 1 then 0.16 else 0), 0.935 - high / 2)
			card.Size, card.Position, card.Visible = UDim2.fromScale(high * R0 / shape, high), to, true
			if not calm then -- up from below, one after the other
				card.Position = to + UDim2.fromScale(0, 0.3)
				TweenService:Create(card, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.05 * (i - 1)), { Position = to }):Play()
			end
		end
	end

	if not calm then
		for i, e in eggs do
			local loud = if n > 3 then 0.45 else 0.8
			k.cue(e.Land, { Sfx = "SnowBurst", Opts = { Volume = loud, Pitch = 1 + 0.03 * (i % 4) }, Shake = { if n > 3 then 0.35 else 0.9, 0.2 }, Do = function()
				FlightFilm.Emit("EggLand", CF(at(e.X, 0.4, 0)), WHITE, if n > 3 then 0.55 else 1)
			end })
			k.cue(e.Pop, { Sfx = if e == star then "IceBurst" else "IceCrack", Opts = { Volume = if e == star then 0.8 else loud }, Shake = { if e == star then 1.1 else 0.4, 0.25 }, Do = function()
				FlightFilm.Emit("EggBurst", CF(at(e.X, MID, 0.5)), e.Color, if n > 3 then 0.6 else 1)
			end })
			k.go(e.Pop + 0.34, function()
				FlightFilm.Emit("EggDust", CFrame.lookAt(at(e.To.X, 0.3, OUTZ), at(e.To.X, 0.3, 40)), nil, 0.2 * e.High / 1.6)
			end)
		end
		if n == 1 then
			k.sound(star.Land, "BodyThud", { Volume = 0.6, Pitch = 0.8 })
			k.go(SEE, function() FlightFilm.Light(DUSK, 0.2) end)
			for i, q in KNOCKS do
				k.sound(q - 0.02, "GlassTap", { Volume = 0.9, Pitch = 0.7 + 0.08 * i })
				k.cue(q, { Sfx = "IceCrack", Opts = { Volume = 0.35 + 0.1 * i, Pitch = 1 + 0.08 * i }, Shake = { 0.25 + 0.12 * i, 0.14 }, Do = function()
					FlightFilm.Emit("EggCrack", CF(at(-1.4, MID + 0.6 * (i - 2), 2)), star.Color, 1)
				end })
			end
			k.sound(star.Pop + 0.36, "BodyThud", { Volume = 0.35, Pitch = 1.3 })
		end
		k.sound(FIN + 0.12, if rich then "ChoirHit" else "SparkleRise", { Volume = 0.45 })
		k.mode(0, "idle")
		k.mode(star.Pop, "flare")
		k.mode(star.Pop + 0.5, "idle")
		k.mode(END, nil)
	end
	k.cue(star.Pop + 0.1, { Keep = true, Do = function() FlightFilm.Day(0, 0.35) end })
	for i, e in eggs do -- every creature of one or three does its own move, of ten the rarest one
		if n <= 3 or e == star then
			k.cue(math.max(e.Pop + 0.4, if n > 3 then FIN + 0.1 else 0), { Keep = true, Do = function()
				if e.Pet then
					pvc.PlayPetTrick(e.Pet)
				end
			end })
		end
	end
	k.cue(if calm then FIN else FIN + (if n == 1 then 0.5 else 0.15), { Keep = true, Do = words })
	k.cue(END - 0.2, { Keep = true, Do = function()
		for _, q in if gui and not calm then gui:GetChildren() else {} do
			if q:IsA("GuiObject") then
				TweenService:Create(q, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = q.Position + UDim2.fromScale(0, 0.32) }):Play()
			end
		end
	end })

	------------------------------------------------------------------------------------------------ whoever else is there steps aside

	local away, near = { Parts = {}, Fx = {} }, half + 22
	local followers = workspace:FindFirstChild("PetVisuals") and workspace.PetVisuals:FindFirstChild("Followers")
	for _, m in if followers then followers:GetChildren() else {} do
		if m:IsA("Model") and (m:GetPivot().Position - PLACE).Magnitude < near then
			FlightFilm.Cover(away, m)
		end
	end
	for _, p in Players:GetPlayers() do
		local r = p ~= Players.LocalPlayer and p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if r and (r.Position - PLACE).Magnitude < near then
			FlightFilm.Cover(away, p.Character)
		end
	end

	------------------------------------------------------------------------------------------------ frame by frame

	local film = k.play(L, shots, slow, function(t, dt, f)
		local home = t >= END
		if home and k.Set.Parent then -- his own camera may stand right among them
			k.Set.Parent = nil
			strike()
		end
		for _, e in if home then {} else eggs do
			pose(e, t)
			put(e, t)
		end
		pvc.StepReveal(dt * f.Rate)
		if n == 1 and star.Pet and star.Down then
			high += (star.Pet:GetBoundingBox().Position.Y - PLACE.Y - high) * (1 - math.exp(-8 * dt))
		end
		if home then
			c.Put(CF(c.P) * c.Home)
		else
			local p, turn = where(t)
			c.Put(CF(PLACE + p + U * c.Tall) * ANG(0, turn, 0))
		end
		FlightFilm.Hide(away, not home)
		local lit = if n > 1 or calm then 0 else (math.min(smooth((t - KNOCKS[1]) / 0.06), 1) + smooth((t - KNOCKS[2]) / 0.06) + smooth((t - KNOCKS[3]) / 0.06)) / 3 * (1 - smooth((t - star.Pop - 0.25) / 0.5))
		for i, b in rays do
			b.Enabled = lit > 0.01
			b.Width0, b.Width1 = 0.5 * lit, (2.6 + 1.2 * (i % 3)) * lit * (1 + 0.12 * math.sin(9 * t + i))
		end
		lamp(at(-1.6, MID, 3.6), 18, 3.2 * lit)
	end, function(t, dt, rig)
		if t >= END then
			act(rig, t, { { -1, "stand", 0.1 } })
			return
		end
		if n > 1 and not calm and t >= RUN - 0.12 and t < star.Pop + 0.2 then
			act(rig, t, { { -1, "stand", 0.1 } }, running(t))
			return
		end
		act(rig, t, MOVES)
		if n == 1 and (t < star.Land or t >= star.Pop + 0.4) then -- after the egg; up at what came out of it
			c.Watch(rig, if t < star.Land then at(0, 46 * math.max(1 - (t - star.Land + 0.4) / 0.4, 0) + 3, 0) else at(star.To.X, 0.8 * star.High, OUTZ), 9 * dt, 30, if t < star.Land then 28 else 50)
		end
	end, function()
		strike()
		FlightFilm.Hide(away, false)
		ProximityPromptService.Enabled = true
		if gui then
			gui:Destroy()
		end
		if o.Done then
			o.Done()
		end
	end)
	if film then
		ProximityPromptService.Enabled = false
	else
		strike()
	end
	return film
end

return EggFilm
