--!nocheck
-- Cine/WingStage (2026-12-27): what every film about a new pair of wings has in common. The owner about the Sandglass film: "that simple
-- cutscene with a setting theme and look was well done. Follow that same prototype / timing scheme for the rest". So: one place, one big
-- thing at the end of it, six quiet pictures, 11.4 seconds (the short cut 6, from the touch on):
--   arrive  he comes into the place by the place's own way        cross  he goes through it, small, towards the big thing
--   touch   close: he touches one small thing                      answer the big thing wakes, and all of the place with it
--   grow    what the place is made of runs onto his back and becomes his wings, from the shoulders to the tips
--   hero    one beat, and he hangs before the big thing; the three cards at the left one by one, the name low at the right
-- Cine/SetsTomb is the model of it and stands by itself. A film hands WingStage.New what is its own and returns what it gets back;
-- docs/WING_FILM_TEMPLATE.md says what each of them shows. Set space: he comes from +Z, the big thing stands at -Z.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local WingStage = {}
local R = FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local UP = Vector3.yAxis

-- scene seconds. What the short cut leaves out lies before 0
WingStage.WHOLE = { land = 1.05, cross = 1.5, touch = 3.3, grab = 4.05, answer = 4.75, grow = 6.15, up = 7.95, hero = 8.5, Length = 11.4 }
WingStage.SHORT = { land = -9, cross = -8, touch = -0.4, grab = 0.35, answer = 0.95, grow = 2.1, up = 3.5, hero = 4.05, Length = 6 }
local CARDS = { UDim2.fromScale(0.2, 0.35), UDim2.fromScale(0.215, 0.555), UDim2.fromScale(0.195, 0.755) }
local LEAN = { -8, 5, -6 }
local TITLE, TITLE_SIZE = UDim2.fromScale(0.655, 0.735), UDim2.fromScale(0.52, 0.16)

-- poses in degrees: { Waist = { x, y, z }, ... , RootDrop = studs }
function WingStage.Poses(list)
	for name, p in list do
		local out = {}
		for joint, a in p do
			out[joint] = if type(a) == "number" then V(a) else V(rad(a[1]), rad(a[2] or 0), rad(a[3] or 0))
		end
		BodyPose.POSES[name] = out
	end
end
WingStage.Poses({ -- what a film has no pose of its own for
	stageLand = { RootDrop = 0.5, Root = { -14 }, Waist = { -22 }, Neck = { 28 }, LArm = { 38, 0, -34 }, RArm = { 30, 0, 30 }, LElbow = { 20 }, RElbow = { 24 }, LLeg = { 84, 0, -14 }, RLeg = { 56, 0, 18 }, LKnee = { -104 }, RKnee = { -100 } },
	stageWalkA = { Waist = { -4, 6 }, Neck = { 10, -6 }, LArm = { -26, 0, -8 }, RArm = { 30, 0, 8 }, LElbow = { 18 }, RElbow = { 30 }, LLeg = { 34, 0, -3 }, RLeg = { -24, 0, 3 }, LKnee = { -14 }, RKnee = { -30 } },
	stageWalkB = { Waist = { -4, -6 }, Neck = { 10, 6 }, LArm = { 30, 0, -8 }, RArm = { -26, 0, 8 }, LElbow = { 30 }, RElbow = { 18 }, LLeg = { -24, 0, -3 }, RLeg = { 34, 0, 3 }, LKnee = { -30 }, RKnee = { -14 } },
	stageReach = { Root = { -14 }, RootDrop = 0.08, Waist = { -10, 22 }, Neck = { 22, -14 }, LArm = { 24, 0, -40 }, RArm = { 98, 0, 4 }, LElbow = { 30 }, RElbow = { 8 }, LLeg = { 26, 0, -10 }, RLeg = { -8, 0, 8 }, LKnee = { -26 }, RKnee = { -14 } },
	stageMine = { Waist = { 6, -10 }, Neck = { 4, 14, 10 }, LArm = { 20, 0, -34 }, RArm = { 74, 0, 44 }, LElbow = { 46 }, RElbow = { 44 }, LLeg = { 6, 0, -10 }, RLeg = { -4, 0, 8 }, LKnee = { -10 }, RKnee = { -8 } },
	stageGrow = { Waist = { 8 }, Neck = { 16 }, LArm = { 18, 0, -54 }, RArm = { 18, 0, 54 }, LElbow = { 16 }, RElbow = { 16 }, LLeg = { 2, 0, -12 }, RLeg = { -2, 0, 12 }, LKnee = { -6 }, RKnee = { -6 } },
	stageCoil = { RootDrop = 0.4, Root = { -8 }, Waist = { -20 }, Neck = { 36 }, LArm = { -42, 0, -22 }, RArm = { -42, 0, 22 }, LElbow = { 16 }, RElbow = { 16 }, LLeg = { 70, 0, -12 }, RLeg = { 64, 0, 12 }, LKnee = { -100 }, RKnee = { -96 } },
	stageShoot = { Waist = { 8 }, Neck = { 30 }, LArm = { -12, 0, -10 }, RArm = { 172, 0, 6 }, LElbow = { 6 }, RElbow = { 4 }, LLeg = { -6, 0, -4 }, RLeg = { 20, 0, 4 }, LKnee = { -8 }, RKnee = { -44 } },
	stageHang = { Waist = { 20 }, Neck = { 18 }, LArm = { -8, 0, -108 }, RArm = { -8, 0, 104 }, LElbow = { 12 }, RElbow = { 12 }, LLeg = { 14, 0, -10 }, RLeg = { -20, 0, 10 }, LKnee = { -54 }, RKnee = { -36 } },
})

-- a model whose parts move on their own: where each one sits in it, by the end of its name ("" = the painted mesh). Put says where the model's own
-- frame has it (world; made s times as large), Settle moves them all at once: a film calls it at the end of its Step and its Late
local parts, places = {}, {}
function WingStage.Kit(w, name)
	local m = w.Prop(name, CF())
	local k = { box = { m }, all = {} }
	for _, p in Sets.Parts(m) do
		local rel = w.Space:ToObjectSpace(p.CFrame)
		local e = { p = p, rot = rel.Rotation, pos = rel.Position, size = p.Size, s = 1 }
		k[p.Name:sub(#name + 2)] = e
		table.insert(k.all, e)
	end
	return k
end
function WingStage.Put(e, cf, s)
	s = s or 1
	if s ~= e.s then
		e.s, e.p.Size = s, e.size * s
	end
	table.insert(parts, e.p)
	table.insert(places, cf * (e.rot + e.pos * s))
end
function WingStage.PutAll(k, cf, s)
	for _, e in k.all do
		WingStage.Put(e, cf, s)
	end
end
function WingStage.Settle()
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
	table.clear(parts)
	table.clear(places)
end

-- light that a lamp throws on the floor: a soft round stain, `at` its middle (set space, a hair over the floor), size in studs. Neon and glow pictures
-- do not show on a pale floor, colour on it does. The decal comes back: the film sets its Color3 and Transparency
function WingStage.Pool(w, at, size, color)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency, p.CFrame = "Pool", V(size, 0.05, size), 1, w.Space * CF(at)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	local d = Instance.new("Decal")
	d.Face, d.Texture, d.Color3, d.Transparency, d.Parent = Enum.NormalId.Top, FXKit.T.glow or "", color, 0.25, p
	p.Parent = w.Folder
	return d
end

-- with Reduced Motion the lens turns slowly (Cine/Film): it cannot go up with him, so there is one clean cut as soon as he is on his way
local function rise(w, K, from, to, a, b)
	local film = w.Film
	if not w.Calm then
		return from:Lerp(to, smooth(span(film.T, a, b)))
	elseif span(film.T, K.up, K.hero) < 0.35 then
		return from
	elseif not film.Risen then
		film.Risen, film.lastShot = true, nil -- as if a new shot began
	end
	return to
end

-- where the lens of the last picture looks (its Look): up with him in the beat, so that his head is never cut, then it stands still at `to`
function WingStage.Beat(w, from, to)
	return function()
		local p = rise(w, w.K, from, to, w.K.up - 0.05, w.K.hero + 0.25)
		return w.P(p.X, p.Y, p.Z)
	end
end

-- the look of the last picture, from him on the floor to him up there: it goes up as fast as he does, a list of points would leave him out of the picture
function WingStage.Up(w, K, from, to)
	return function()
		return w.Space * rise(w, K, from, to, K.up, K.hero + 0.1)
	end
end

--[[ d = what is this film's own:
	Slot, Tier, Once                 as in every film of Cine/Sets
	Build(w) -> S                    the set (w.Set)
	Light, Haze, Cloud, Grade        its light and air, the colour of the clouds at its doors, the grade of the first picture
	Bed, Cue                         the bed under it; the music, whose peak falls on K.up
	Dust                             the colour of what flies up under his feet; false = nothing does
	Arrive(u, T) -> CFrame           set space, u = 0 to 1 until he lands at Walk[1]
	Walk = { from, to }              V, V: how he goes towards the big thing
	Touch = CFrame                   where he stands when he touches it (he looks at the big thing, -Z)
	Floor, Hang                      V, V: where his wings find him; where he hangs at the end. In both he looks at the lens, +Z
	Bits                             the colours of the pieces that fly up as he takes off: what his floor is made of (default Grow.Colors)
	Leap                             studs he leaps up on the way from Touch to Floor (default 13; 0 = he only turns round there)
	Pose = { arrive, land, walkA, walkB, reach, mine, hang ... }   names of poses, each else the stage's
	Shots(w, K, chest) -> { arrive, cross, touch, answer, grow, hero }   each a shot without its At
	Grow = { From = { V ... }, Colors, Tint, Size, Each(e, u) }    where the stuff of the place comes from, its colours; Each = more to do to a part
	         Swell(u) }              optional: how large the pair is while it grows, 0.2 to 1. A folding wing is one mesh a side: without this it is there all at once
	Cues(w, K, cue, sound, pose)     everything else that is heard or flies; the stage does the landing, the grab, the growing, the beat and the cards
	Step(w, T, K, dt), Late(w, T, K) the set once a frame, before and after he has moved
	Quake                            false: nothing shakes as the big thing wakes
	Sound = { land, grab, answer, grow, up }   keys of AudioConfig in place of the stage's; false = none ]]
function WingStage.New(d)
	local X = { Slot = d.Slot, Once = d.Once ~= false, Build = d.Build }
	local P = setmetatable(d.Pose or {}, { __index = { arrive = "stageHang", land = "stageLand", walkA = "stageWalkA", walkB = "stageWalkB", reach = "stageReach", mine = "stageMine", leap = "stageHang", grow = "stageGrow", coil = "stageCoil", shoot = "stageShoot", hang = "stageHang" } })
	local snd = setmetatable(d.Sound or {}, { __index = { land = "BodyThud", grab = "SparkleRise", grow = "HarpGliss", up = "HitMagic" } })
	local dust, leap, step = d.Dust or Color3.new(1, 1, 1), d.Leap or 13, d.WalkStep or 0.2

	local function body(w, T)
		local K = w.K
		local at
		if T < K.cross then
			at = d.Arrive(math.clamp((T + 0.15) / (K.land + 0.15), 0, 1), T)
		elseif T < K.touch then
			at = CF(d.Walk[1]:Lerp(d.Walk[2], span(T, K.cross, K.touch)))
		elseif T < K.up then -- as the big thing wakes he leaps back onto the floor, or turns round where he stands
			local u = math.clamp((T - K.answer + 0.12) / 0.5, 0, 1)
			local from = d.Touch
			at = CF(from.Position:Lerp(d.Floor, u) + UP * (leap * u * (1 - u))) * from.Rotation:Lerp(ANG(0, math.pi, 0), smooth(math.min(1, u * 1.2)))
		else
			local u = 1 - (1 - math.clamp((T - K.up) / (K.hero - K.up), 0, 1)) ^ 2.2
			at = CF(d.Floor:Lerp(d.Hang, u) + UP * (0.45 * math.sin((T - K.up) * 2.2) * u)) * ANG(0, math.pi, 0)
		end
		w.Me.Feet = w.Space * at
	end

	function X.Film(w)
		local tier = w.Data.Tier or d.Tier
		local def, old = WingsConfig.List[tier], WingsConfig.List[w.Data.Worn or tier - 1] -- tiers may be skipped
		local K, me, FX = if w.Short then WingStage.SHORT else WingStage.WHOLE, w.Me, w.FX
		w.K, w.def = K, def
		w.old, w.new = Sets.Wings(old.Tier, w.Folder), Sets.Wings(tier, w.Folder) -- the pair he comes in; the pair that grows on his back
		w.new:Show(false)
		local far, piv = 0, w.new.Model:GetPivot().Position
		for _, e in w.new.all do
			e.far = (e.p.Position - piv).Magnitude
			far = math.max(far, e.far)
		end
		for _, e in w.new.all do -- from the shoulders out: when each part is there
			e.due = if d.Grow.Swell then 0 else 0.62 * (e.far / far) ^ 1.2
		end
		w.deck = w.St.cine.WingStats(w.St, tier)
		local shots, cues, track = {}, {}, {}
		local function cue(t, o)
			if t >= 0 then
				o.At = t
				table.insert(cues, o)
			end
		end
		local function sound(t, key, opts)
			if key then
				cue(t, { Sfx = key, Opts = opts })
			end
		end
		local function pose(t, name, sec)
			table.insert(track, { t, name, sec })
		end
		local function chest()
			return me.Feet.Position + V(0, 3.8, 0)
		end
		local function puff(at, n, out)
			if d.Dust == false then
				return
			end
			FX.Dust({ At = w.P(at.X, at.Y + 0.4, at.Z), N = n, R = 2, Out = out, S0 = 1, S1 = 3.4, Life = 0.85, Color = dust, Alpha = 0.45 })
		end

		---------------------------------------------------------------- what he does
		pose(-20, P.arrive, 0.01)
		pose(K.land, P.land, 0.07)
		for i = 0, math.floor((K.touch - K.cross) / step) do
			pose(K.cross - 0.05 + step * i, if i % 2 == 0 then P.walkA else P.walkB, step * 0.85)
		end
		pose(K.touch, P.reach, 0.01)
		pose(K.grab, P.mine, 0.2)
		if leap > 0 then
			pose(K.answer - 0.12, P.leap, 0.12)
			pose(K.answer + 0.36, P.land, 0.08)
			pose(K.answer + 0.7, P.mine, 0.24)
		end
		pose(K.grow + 0.1, P.grow, 0.35)
		pose(K.up - 0.24, P.coil, 0.18)
		pose(K.up, P.shoot, 0.07)
		pose(K.hero - 0.1, P.hang, 0.26)

		---------------------------------------------------------------- what is heard, and what flies
		sound(0, d.Bed)
		sound(0, d.Cue, { Land = K.up })
		cue(K.land, { Sfx = snd.land or nil, Opts = { Volume = 0.5 }, Shake = { 0.35, 0.25 }, Do = function()
			puff(d.Walk[1], 14, 18)
		end })
		sound(K.grab, snd.grab)
		cue(K.answer, { Sfx = snd.answer or nil, Shake = if d.Quake == false then nil else { 0.8, 1.1 } })
		if leap > 0 then
			cue(K.answer + 0.38, { Sfx = snd.land or nil, Opts = { Volume = 0.5 }, Shake = { 0.3, 0.2 }, Do = function()
				puff(d.Floor, 12, 16)
			end })
		end
		for i, from in d.Grow.From do -- the stuff of the place streams onto his back
			cue(K.grow - 0.2 + 0.08 * i, { Do = function()
				FX.Stream({ From = function()
					return w.P(from.X, from.Y, from.Z)
				end, To = function()
					return me.Torso.CFrame * V(if i % 2 == 0 then 3 else -3, 1, 1.4)
				end, N = 16, Sec = 0.9, Size = d.Grow.Size or { 0.25, 0.7 }, Colors = d.Grow.Colors })
			end })
		end
		sound(K.grow + 0.05, snd.grow, { Pitch = 0.9 })
		cue(K.up - 0.14, { Sfx = snd.up or nil, Do = function()
			FX.Burst(d.Slot .. "Wings", function()
				return FXKit.layers(R.twinkles(16), R.embers(14, 30), Sets.Core(9, 2))
			end, me.Torso.CFrame, def.Colors.Primary, 1)
		end })
		cue(K.up, { Sfx = "WingFlapBig", Shake = { 0.8, 0.3 }, Do = function()
			me:Mode("flare")
			puff(d.Floor, 16, 30)
			FX.Chunks({ At = w.P(d.Floor.X, d.Floor.Y + 1, d.Floor.Z), N = 26, R = 4, Dir = UP, Spread = 0.6, Speed = 46, Size = { 0.4, 1.3 }, Life = 0.9, G = 60, Near = 8, Colors = d.Bits or d.Grow.Colors, Clear = me.Feet.Position + UP * 5 })
		end })
		sound(K.up + 0.02, "WhooshBig")
		sound(K.hero - 0.1, "WingUnfurl")
		for i = 1, 3 do -- the three stats, one after the other
			cue(K.hero + 0.1 + 0.32 * i, { Sfx = "RingChime", Opts = { Pitch = 0.85 + 0.12 * i }, Do = function()
				w.deck.enter(i, CARDS[i], "Bottom", 0.26, LEAN[i])
				w.deck.count(i, 0.45)
			end })
		end
		cue(K.hero, { Keep = true, Sfx = "Fanfare", Do = function(film)
			me:Mode("idle")
			w.St.cine.Title({ Line1 = string.upper(def.Name), Paint = w.St.cine.WingPaint[def.Tier] or "gold", At = TITLE, Size = TITLE_SIZE })
			if film.T > K.hero + 0.3 then -- he has skipped
				w.deck.final()
				for i = 1, 3 do
					w.deck.enter(i, CARDS[i], "Bottom", 0.3, LEAN[i])
				end
			end
		end })
		if d.Cues then
			d.Cues(w, K, cue, sound, pose)
		end
		table.sort(track, function(a, b)
			return a[1] < b[1]
		end)
		while track[2] and track[2][1] <= 0 do -- of the beats before 0 only the last one counts
			table.remove(track, 1)
		end
		track[1][1], track[1][3] = 0, 0.01

		---------------------------------------------------------------- how it is seen
		local s = d.Shots(w, K, chest)
		for i, q in { { s.arrive, 0 }, { s.cross, K.cross }, { s.touch, math.max(K.touch, 0) }, { s.answer, K.answer - 0.14 }, { s.grow, K.grow - 0.12 }, { s.hero, K.up - 0.05 } } do
			if not (w.Short and i < 3) then
				q[1].At = q[2]
				table.insert(shots, q[1])
			end
		end
		shots[1].Grade = shots[1].Grade or d.Grade
		return {
			Length = K.Length, Settle = K.hero + 1.6, Shots = shots, Cues = cues, Pace = 1, Track = track,
			Look = { Sky = d.Sky or tier, Turn = d.SkyTurn or 0, Haze = d.Haze, Cloud = d.Cloud, Light = d.Light },
			Start = function() -- behind the cloud, just before the film
				me:Wear(tier) -- he came wearing the old pair
				me:ShowWings(false)
				me:Mode("idle")
			end,
		}
	end

	function X.Step(w, film, dt)
		local T, K, me = film.T, w.K, w.Me
		body(w, T)
		me:ShowWings(T >= K.up)
		if d.Step then
			d.Step(w, T, K, dt)
		end
		if T >= K.up then
			local breath = 3 * math.sin(T * 2.2)
			me:Bend({ breath, 0, breath, 0 }, { breath, 0, breath, 0 })
		end
	end

	function X.Late(w, film)
		local T, K, me = film.T, w.K, w.Me
		local back = me.Torso.CFrame
		local on = T < K.grow -- the pair he came in
		w.old:Show(on)
		if on then
			local beat = 2 * math.sin(T * 2)
			w.old:Pose(back * w.old.Attach, -20 + beat, 50, -14 + beat, 34, 0.76)
		end
		local growing = T >= K.grow and T < K.up -- the place's own stuff hardens on his back
		w.new:Show(growing)
		if growing then
			local open = smooth(span(T, K.grow + 0.1, K.up - 0.15))
			w.new:Pose(back * w.new.Attach, -4 + 8 * open, 34 - 26 * open, -6 + 10 * open, 26 - 22 * open, if d.Grow.Swell then d.Grow.Swell(span(T, K.grow, K.up - 0.1)) else nil)
			for _, e in w.new.all do
				local u = (T - K.grow) / (K.up - K.grow - 0.1) - e.due
				e.p.Transparency = if u < 0 then 1 else e.trans or 0
				e.p.Color = d.Grow.Tint:Lerp(e.color, smooth(u / 0.3))
				if d.Grow.Each then
					d.Grow.Each(e, u)
				end
			end
		end
		if d.Late then
			d.Late(w, T, K)
		end
	end

	function X.Stand(w, char) -- in the hub, before he goes up: he still wears the old pair
		local me, back = w.Me, char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
		if me.held then
			me:Vanish(me.held)
		end
		if back then
			w.old:Pose(back.CFrame * w.old.Attach, 12, 0, 6, 0)
		end
	end
	function X.Door(w) -- while he rises into the cloud
		w.Me:ShowWings(false)
		w.old:Pose(w.Me.Torso.CFrame * w.old.Attach, 12, 0, 6, 0)
	end
	function X.Clean(w)
		w.old.Model:Destroy()
		w.new.Model:Destroy()
		w.deck.hide()
		if d.Clean then
			d.Clean(w)
		end
	end
	return X
end

return WingStage
