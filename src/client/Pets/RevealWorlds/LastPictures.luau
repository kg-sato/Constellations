--!strict
-- LastPictures (docs/FILM_VARIETY.md section 2): how the pet reveal ends, its shot "two". Picture 1 is the world's
-- own (he left, the pet right) and is not touched here. The others give the two bodies and the lens another place:
--   2  from the ground before its paws: he comes out from behind it
--   6  both walk to the lens, which backs away
-- Nowhere does he touch it (owner, 2027-01-01: "the character clips into some of the pets", "the user is literally clipping into them"): in every picture he keeps clear of
-- its real box, at every size (his chin on its head, the ride, the pet on his head, the one that hung him in the air and the one on their backs are gone), stands on his feet, is
-- wholly in the picture and turns to it. Measured by tools/film_scan.py
-- The name, the card and the number keep their places: the lens is fitted so that the pet (its real parts) and he fill what those leave
-- free, left of the number and over the card. In the rare worlds (tier 7 on) the lens keeps its place before the pet, its length and its
-- horizon, and the picture is turned to it: what stands behind the pet there was placed for that lens.
--   Pick(env) -> number      which one: what suits the pet's size and shape, and of that the one not seen for longest
--   Dress(Kit, env, o)       puts it into a world's options (Takes.Dress, after the ending)
--   Step(env, dt)            every frame of it, in place of Takes' own
-- He follows the ending's beats: he waits, holds his breath at the stop, and at the landing wins the way the ending does (WINS).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Pets = (script.Parent :: Instance).Parent :: Instance
local Client = Pets.Parent :: Instance
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local SizeBeat = require(Pets:WaitForChild("SizeBeat") :: ModuleScript) :: any
local PetVisualController = require(Client:WaitForChild("PetVisualController") :: ModuleScript) :: any
local RevealUI = require(Client:WaitForChild("UI"):WaitForChild("RevealUI") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("RareWorldKit") :: ModuleScript) :: any

local M = {}
local V = Vector3.new
local ZERO = Vector3.zero
local RAD = math.rad(1)
local sin, cos, lerp = math.sin, math.cos, Kit.lerp

-- what he does from the landing on, by the ending's own act there (else joy), and for how long before he rests
local WINS = { hugPet = "hug", bowledOver = "laugh", slapKnee = "laugh", kneesGiveWay = "relief" }
local LASTS: { [string]: number } = { joy = 1.4, hug = 1.7, laugh = 1.8, relief = 0.7 }

-- which one ------------------------------------------------------------------------------------------------------------------

local clock = 0
local seen: { [number]: number } = {} -- when each was shown last; at first in any order
for _, n in { 1, 2, 6 } do -- (3, 4 and 5 are gone: he lay, hung in the air and rode; the others keep their numbers)
	seen[n] = -math.random()
end

local function sizeOf(env: any): any
	local tier = env.Data.SizeTier or "Normal"
	return PetsConfig.Sizes[PetsConfig.SizeAlias[tier] or tier] or PetsConfig.Sizes.Normal
end

local function suits(env: any, n: number): boolean
	local size, box = sizeOf(env), env.PetSize -- (from Large on it grows before our eyes: its box is the one of before)
	local rank = size.Rank
	if n == 6 and rank >= 3 and (env.Phone and box.Y * size.Scale > 32 or env.Tier > 6 and math.max(box.X, box.Z) * size.Scale > 90) then
		return false -- the low, wide picture of a phone does not hold such a giant and him, nor does the fixed lens of a rare world a longer one
	end
	return n ~= 2 or rank <= 4
end

function M.Pick(env: any): number
	local best = 1
	for n, at in seen do
		if suits(env, n) and at < seen[best] then
			best = n
		end
	end
	clock += 1
	seen[best] = clock
	return best
end

-- places ---------------------------------------------------------------------------------------------------------------------

local function facing(yaw: number): CFrame -- the lens, `yaw` degrees off to the picture's right
	return CFrame.Angles(0, math.rad(180 + yaw), 0)
end

-- a pose in degrees: Arm, Elbow, Leg, Knee are his left ones, the right ones their mirror where they are not given. Not degrees: RootDrop
-- (Flight/BodyPose), Lift = studs up, Duck = 1 out of sight behind it .. 0 beside it
local KEYS = { "Root", "RootDrop", "Waist", "Neck", "LArm", "RArm", "LElbow", "RElbow", "LLeg", "RLeg", "LKnee", "RKnee", "Lift", "Duck" }
local PLAIN = { RootDrop = true, Lift = true, Duck = true }
local function P(p: { [string]: Vector3 }): { [string]: Vector3 }
	for _, k in { "Arm", "Elbow", "Leg", "Knee" } do
		local l = p[k]
		if l then
			p["L" .. k] = p["L" .. k] or l
			p["R" .. k] = p["R" .. k] or V(l.X, -l.Y, -l.Z)
			p[k] = nil :: any
		end
	end
	return p
end
local function X(x: number): Vector3
	return V(x, 0, 0)
end

local WAYS: { Vector3 } = {}
for x = -1, 1 do
	for y = -1, 1 do
		for z = -1, 1 do
			table.insert(WAYS, V(x, y, z))
		end
	end
end
local CORNERS: { Vector3 } = {}
for i = 0, 7 do
	CORNERS[i + 1] = V(if i % 2 == 0 then 0.5 else -0.5, if i % 4 < 2 then 0.5 else -0.5, if i < 4 then 0.5 else -0.5)
end

-- the pet as it stands, in its own space (its front -Z, the ground 0): its outermost points, the boxes of its head and its body
local function measure(pet: Model): any
	local home = pet:GetPivot()
	local pts: { Vector3 }, best: { number } = {}, {}
	local boxes: { [string]: any } = {}
	local least, most = V(1e6, 1e6, 1e6), V(-1e6, -1e6, -1e6)
	for _, d in pet:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local rest = home:ToObjectSpace(d.CFrame)
			local lo, hi = V(1e6, 1e6, 1e6), V(-1e6, -1e6, -1e6)
			for _, c in CORNERS do
				local at = rest * (d.Size * c)
				lo, hi = lo:Min(at), hi:Max(at)
				for i, w in WAYS do
					local far = at:Dot(w)
					if not best[i] or far > best[i] then
						best[i], pts[i] = far, at
					end
				end
			end
			least, most = least:Min(lo), most:Max(hi)
			if d.Name == "Head" or d.Name == "Body" then
				boxes[d.Name] = { Part = d, Rest = rest, Lo = lo, Hi = hi }
			end
		end
	end
	local body = boxes.Body or boxes.Head or { Part = pet.PrimaryPart or pet:FindFirstChildWhichIsA("BasePart", true), Rest = CFrame.identity, Lo = least, Hi = most }
	local scale = tonumber(pet:GetAttribute("RevealScale")) or 1
	return { Hi = most, Pts = pts, Head = boxes.Head or body, Body = body, Size = most - least, Scale = scale }
end

-- his head as the pose holds it, from his feet
local function headNow(S: any): CFrame
	return CFrame.new(0, S.Stand, 0) * S.Root.CFrame:ToObjectSpace(S.Head.CFrame)
end

-- how high over the middle of his head his hair or his hat ends
local function hair(model: Model, head: BasePart): number
	local top = 0.5 * head.Size.Y
	for _, a in model:GetChildren() do
		local h = a:IsA("Accessory") and a:FindFirstChild("Handle")
		if h and h:IsA("BasePart") and (h.Position - head.Position).Magnitude < 2 then
			for _, c in CORNERS do
				top = math.max(top, head.CFrame:PointToObjectSpace(h.CFrame * (h.Size * c)).Y - 0.1)
			end
		end
	end
	return math.min(top, 1.3)
end

-- the pet's points at `cf`, `k` times as big as it was measured, and all of him with his head at `h`
local function points(S: any, cf: CFrame, k: number, h: Vector3?): { Vector3 }
	local out = {}
	for _, p in S.Pet.Pts do
		table.insert(out, cf * (p * k))
	end
	if h then
		for _, c in CORNERS do
			table.insert(out, h + V(1.8 * c.X, if c.Y > 0 then S.Hair + 0.6 else -0.7, 0)) -- (he jumps for joy)
			table.insert(out, h + V(5.2 * S.Tall * c.X, if c.Y > 0 then 0 else -0.9 * S.HeadY, 0)) -- his arms stretched out, and his feet
		end
	end
	return out
end

local function way(at: Vector3): number -- from which side it looks at the pet
	return math.atan2(at.X, at.Z)
end

-- the lens that holds all the points in the free part of the picture, with `feet` where the card begins. `side` = from where it has to look
-- at the pet, else the picture's own yaw
local function fit(S: any, pts: { Vector3 }, feet: Vector3, grown: boolean, side: number?): any
	local env = S.Env
	local screen = (workspace.CurrentCamera :: Camera).ViewportSize
	local wide = screen.X / math.max(screen.Y, 1)
	local plate = RevealUI.PlateTop() or (if env.Phone then 0.561 else 0.673)
	local left, right, top, stand = 0.09, 0.66, (if env.Tier > 6 then 0.17 else 0.125), plate - (if grown then 0.08 else 0.02)
	local h = 24 / S.Mm
	local tilt = S.P.Pitch
	if not tilt or tilt > 0 and env.Tier > 6 then
		tilt = 2.5 - math.deg(math.atan((stand - 0.5) * h)) -- it lies on the ground
	end
	local yaw, pitch = math.rad(S.P.Yaw), math.rad(tilt)
	local look, dir, dist = ZERO, ZERO, 20
	for _, p in pts do
		look += p / #pts
	end
	for _, p in pts do
		dist = math.max(dist, 3 * (p - look).Magnitude) -- (the search begins outside a giant: from within it, it never comes to an end)
	end
	for _ = 1, 24 do
		dir = V(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
		if side then -- it stands on its line before the pet and turns
			look = V(sin(side) * dist, look.Y + dir.Y * dist, cos(side) * dist) - dir * dist
		end
		local cf = CFrame.lookAt(look + dir * dist, look)
		local x0, x1, y0, foot = math.huge, -math.huge, math.huge, 0
		for i = 0, #pts do
			local q = cf:PointToObjectSpace(if i == 0 then feet else pts[i])
			local d = math.max(-q.Z, 0.5) * h
			local x, y = 0.5 + q.X / (d * wide), 0.5 - q.Y / d
			x0, x1, y0 = math.min(x0, x), math.max(x1, x), math.min(y0, y)
			foot = if i == 0 then y else foot
		end
		local off = (x0 + x1 - left - right) / 2 * h * wide
		if side then
			yaw -= 0.7 * math.atan(off)
		else
			look += cf.RightVector * (off * dist)
		end
		look -= cf.UpVector * ((foot - stand) * dist * h)
		dist *= math.clamp(math.max((x1 - x0) / (right - left), (foot - y0) / (stand - top)), 0.5, 2)
		if grown then -- a giant would push the lens back behind the stones of the garden, 90 studs out: it stays before them and sees more instead
			local all = dist * h
			h = math.max(24 / S.Mm, math.min(all / 62, 24 / 16), all / 84)
			dist = all / h
		end
	end
	local cam = look + dir * dist
	if S.P.Low and cam.Y < S.P.Low then
		cam, look = V(cam.X, S.P.Low, cam.Z), look + V(0, S.P.Low - cam.Y, 0)
	end
	return { At = CFrame.lookAt(cam, look), Dist = dist, Mm = 24 / h }
end

local function set(S: any, kind: string, fade: number?)
	S.Kind, S.KindT, S.Fade, S.From = kind, 0, fade or 0.3, table.clone(S.Out)
end
local function want(S: any, kind: string, fade: number?)
	S.Want = kind
	if S.On and not S.Entering then
		set(S, kind, fade)
	end
end

-- the pictures ---------------------------------------------------------------------------------------------------------------
-- Yaw, Pitch, Mm = the lens; Turn = degrees it still swings round them; Low = no lower than this; Hop = what is left of the pet's hop
-- Start(S), Step(S, dt) -> sets S.PetCF, where the pet is; Place(S) -> his feet; Pose(S, kind, t) -> what he does; Enter(S) -> a kind while he
-- is still coming into the picture, Ready(S) once he is there; Points(S, grown) -> what the lens has to hold, and the feet; Look(S) -> what the pet looks at (else the lens)
-- kinds: in, wait, hush, joy, hug, laugh, relief, awe (it swells), rest and the pictures' own. S.Go = 0 in Reduced Motion: nothing sways
local PICTURES: { [number]: any } = {}

-- how far the whole of it reaches to the picture's left and away from the lens, as it stands at `cf`
local function reach(S: any, cf: CFrame, k: number): (number, number)
	local x, z = 0, 0
	for _, p in S.Pet.Pts do
		local at = cf * (p * k)
		x, z = math.min(x, at.X), math.min(z, at.Z)
	end
	return x, z
end

-- from behind it (u = 0) out to its side and then level with it (1): never through a corner of it
local function around(S: any, k: number, u: number): Vector3
	local x, z = reach(S, S.PetCF, k)
	return V(lerp(0.3 * x, x - 3.8 * S.Tall - S.Env.Aside * k, Kit.smooth(u, 0, 0.6)), 0, lerp(z - 1.2, 0.2 * z, Kit.smooth(u, 0.6, 1)))
end

-- 2: from the ground before its paws. He stands behind all of it and comes out to one side
PICTURES[2] = {
	Yaw = 0, Mm = 22, Low = 0.9, Turn = 0, Hop = 0.3, -- (any lower and the shake of the landing takes it down to the stones)
	Start = function(S: any)
		S.PetCF, S.Phase, S.Amp = facing(22), 0, 0
		S.Env.Wings("fold", true)
	end,
	Enter = function(S: any): string?
		return if S.T < 0.04 then "in" else nil
	end,
	Ready = function(S: any)
		S.Env.Wings("open", S.Quick)
		if not S.Quick then
			S.Env.Sfx("ClothRush", { Volume = 0.3, Pitch = 1.5 })
		end
	end,
	Step = function() end,
	Place = function(S: any): CFrame
		return CFrame.new(around(S, S.K, 1 - math.clamp(S.Out.Duck.X, 0, 1))) * facing(34)
	end,
	Pose = function(S: any, kind: string, t: number): any
		local p = PICTURES[6].Pose(S, if kind == "in" then "wait" else kind, t)
		p.Duck = X(if kind == "in" then 1 elseif kind == "relief" then 1 - math.clamp((t - 0.25) / 0.7, 0, 1) else 0)
		return p
	end,
	Points = function(S: any, grown: boolean): ({ Vector3 }, Vector3)
		local k = if grown then S.Times else 1
		return points(S, S.PetCF, k, around(S, k, 1) + V(0, S.HeadY, 0)), ZERO
	end,
}

-- 6: where he walks beside it
local function beside(S: any, k: number, turn: number): CFrame
	local p = S.Pet
	local half = p.Hi.X * k -- (its wings too)
	local z = 0.4 + math.max(0, 0.25 * p.Size.Z - 1.2)
	if S.Times > 1 then -- beside a grown one he stands farther forward: a wing or a leg would hide him
		z = lerp(z, 0.5 * p.Size.Z * S.Times + 0.3, math.clamp((k - 1) / (S.Times - 1), 0, 1))
	end
	return facing(3 + turn) + V(-1.06 * half - 3.8 * S.Tall - S.Env.Aside * k, 0, z) -- (an arm stretched out to it stays clear of its side)
end
PICTURES[6] = {
	Yaw = 9, Pitch = 3, Mm = 30, Turn = 0,
	Start = function(S: any)
		local env = S.Env
		S.Z = if env.Tier > 6 then -4.5 else -8.5
		S.Z0, S.V, S.Phase, S.Amp, S.Dist, S.Turned, S.Beside = S.Z, 4.4, 1, 1, 0, 0, beside(S, 1, 0).Position
		S.PetCF = facing(-3.4) + V(0, 0, S.Z)
		env.Wings("fold", true)
	end,
	Step = function(S: any, dt: number)
		local was = S.Z
		local since = if S.LandT then S.T - S.LandT else -1
		if S.Quick then
			S.Z, S.V, S.Amp = 0, 0, 0
		elseif S.Kind == "hush" then -- they stop in the middle of a step
			S.V = 0
		elseif S.Times > 1 and since >= 0 then -- it is about to grow, and that happens at its own place
			S.V = math.min(9, -S.Z / math.max(1 - since, dt))
			S.Z = math.min(0, S.Z + S.V * dt)
		else
			local goal = if since > 1.6 and S.T > 2.4 or S.Z > 4 then 0 elseif S.Z > (if S.Times > 1 then -2.5 else 0) then 1.8 else 4.4
			S.V += (goal - S.V) * (1 - math.exp(-dt * 7))
			S.Z += S.V * dt
			if S.Times > 1 then
				S.Z = math.min(S.Z, 0)
			end
		end
		local at = beside(S, S.K, 0).Position
		local step = if S.Quick then 0 else S.Z - was
		local moved = step + (at - S.Beside).Magnitude -- his steps carry him out of its way too, while it grows
		S.Beside = at
		S.Phase += moved / 3.5 * 2 * math.pi
		if S.Kind ~= "hush" then
			S.Amp += (math.clamp(moved / math.max(dt, 1e-3) / 2.2, 0, 1) - S.Amp) * (1 - math.exp(-dt * 9))
		end
		S.Dist += step
		local rests = S.Kind == "rest" and S.V < 0.5
		local d = S.PetCF * ((S.Pet.Hi - S.Pet.Size / 2) * S.K) - at - V(0, 0, S.Z)
		local to = math.clamp(math.deg(math.atan2(d.X, d.Z)) - 40, 34, 110) -- his eyes do the rest; a giant reaches so far behind him that he turns his back to us for it
		S.Turned += ((if rests or S.Quick or S.Grown then to else 12) - S.Turned) * (1 - math.exp(-dt * 5))
		PetVisualController.SetRevealGait(S.Env.Pet, S.Dist, step > 0.002)
		S.PetCF = facing(-3.4) + V(0, 0, S.Z)
	end,
	Place = function(S: any): CFrame
		return beside(S, S.K, S.Turned) + V(0, 0, S.Z)
	end,
	Pose = function(S: any, kind: string, t: number): any
		local go, a = S.Go, S.Amp
		local s, c = a * sin(S.Phase), a * cos(S.Phase)
		local l, r = 26 * s, -26 * s
		local kl, kr = -8 - 34 * math.max(0, c), -8 - 34 * math.max(0, -c)
		local reach = -lerp(24, 74, math.clamp((S.Pet.Size.Y * S.K - 1.4) / 2.6, 0, 1)) -- how high its back is for a hand at his side
		local p: any = { LArm = V(-24 * s, 0, -7), RArm = V(24 * s, 0, 7), Elbow = X(20), Waist = V(3, 6 * s, 0), Root = V(-3 * a, -5 * s, 0), Neck = V(2, 34 + 6 * go * sin(1.5 * t), 0) }
		if kind == "hush" then
			l, r, kl, kr = 38, -6, -62, -4 -- one foot in the air
			p.Arm, p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = nil, V(26, 0, -44), V(26, 0, 44), X(34), X(7), V(2, 32, 0)
		elseif kind == "joy" then
			local w = go * sin(11 * t)
			p.LArm, p.RArm, p.Elbow, p.Neck = V(152 + 8 * w, 0, -36), V(152 - 8 * w, 0, 36), X(14), V(8, 26, 5 * w)
			p.Lift = V(0, (if a > 0.3 then 0.3 * math.abs(sin(S.Phase)) else 0.45 * math.abs(sin(6.5 * t))) * go, 0)
		elseif kind == "laugh" then
			local w = go * sin(16 * t)
			p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = V(15, -4, 49), V(15, 4, -49), X(61), X(13 + 4 * w), V(14 - 4 * w, 26, 0)
		elseif kind == "relief" then
			p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = V(8, 0, -4), V(8, 0, 4), X(6), X(-15), V(-14, 22, 0)
		elseif kind == "awe" then -- he looks up at it
			p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = V(14, 0, -32), V(14, 0, 32), X(30), X(8), V(24, 32, 0)
		elseif kind ~= "wait" then -- a hand out to it
			p.LArm, p.LElbow, p.RElbow, p.Elbow = V(12 + 5 * go * sin(4 * t), 0, reach), X(14), X(20), nil
			p.Waist, p.Neck = V(3, 6 * s, -4), V(3, 34 + 6 * go * sin(1.2 * t), 6)
		end
		p.LLeg, p.RLeg, p.LKnee, p.RKnee = V(l, 0, -3), V(r, 0, 3), X(kl), X(kr)
		local function high(leg: number, knee: number): number
			return (cos(leg * RAD) + cos((leg + knee) * RAD)) / 2
		end
		p.RootDrop = X(S.Hip * (1 - math.max(high(l, kl), high(r, kr))) / S.Drop) -- the foot that carries him is on the ground
		return P(p)
	end,
	Look = function(S: any): Vector3? -- half at him, half at the lens
		return S.PetCF.Position + V(-0.32, 0.12, 1) * 20 * S.K
	end,
	Points = function(S: any, grown: boolean): ({ Vector3 }, Vector3)
		local k = if grown then S.Times else 1
		local at = beside(S, k, 0).Position
		local pts = points(S, facing(-3.4), k, at + V(0, S.HeadY, 0))
		return pts, ZERO
	end,
}

-- the picture ----------------------------------------------------------------------------------------------------------------

local function pose(S: any)
	local to = S.P.Pose(S, S.Kind, S.KindT)
	local u = if S.Fade == 0 then 1 elseif S.Kind == "joy" and S.Go > 0 then Kit.back(S.KindT, 0, S.Fade) else Kit.smooth(S.KindT, 0, S.Fade)
	for _, k in KEYS do
		local v = (to[k] or ZERO) * (if (PLAIN :: any)[k] then 1 else RAD)
		S.Out[k] = if S.From and u ~= 1 then (S.From[k] or ZERO):Lerp(v, u) else v
	end
end

local function begin(S: any)
	local env = S.Env
	local take = env.Take
	take.Live, take.Run, take.Turn = S, nil, nil
	S.On, S.Entering = true, S.P.Enter ~= nil
	S.P.Start(S)
	local pts, feet = S.P.Points(S, false)
	S.Fits = { fit(S, pts, feet, false) }
	local side = way(S.Fits[1].At.Position)
	if S.Times > 1 then -- (in the garden the way between the stones is free straight before the pet, and a little to the right)
		pts, feet = S.P.Points(S, true)
		S.Fits[2] = fit(S, pts, feet, true, if env.Tier <= 6 then math.min(side, 8 * RAD) else side)
	end
	if S.Side then
		S.Round = CFrame.Angles(0, S.Side - side, 0)
		S.Space = env.Space * S.Round
	end
	S.View = S.Fits[1].At -- (a mark can be made before the lens has run once)
	S.Eye = S.View.Position
	S.Kind = if S.Entering then "in" else S.Want
	pose(S) -- (at once: a long first frame can already be past his entrance)
	if S.Told then
		S.LandT = 0
	end
	env.PetMove(false)
	-- the ending goes on telling its beats, but where the two are and what they do is this picture's
	local mark, petPose = env.Mark, env.PetPose
	S.Look = env.PetLook
	env.Gaze(nil)
	env.Act(S.Out, 0)
	env.Act = function(p: any)
		if p == "awe" then -- it begins to grow
			want(S, "awe", 0.2)
		end
	end
	env.Gaze = function() end
	env.PetLook = function() end
	petPose("stand", 0.2) -- (a pose stays: some endings have it lean far forward while the number counts, out of his arms and off its feet)
	env.PetPose = function(name: string, seconds: number?)
		S.HopAt = if name == "hop" then S.T else S.HopAt
		petPose(if name == "lean" then "stand" else name, seconds)
	end
	env.PetTrick = function() -- its tricks turn and roll it
		env.PetPose("hop", 1.4)
	end
	env.Mark = function(kind: string, where: any)
		mark(kind, if where then function(): Vector3 -- over the pet's head
			local h = S.Pet.Head
			return S.Space * (S.PetCF * (V((h.Lo.X + h.Hi.X) / 2, h.Hi.Y, h.Lo.Z) * S.K))
		end else function(): Vector3 -- (hearts begin before a face)
			return S.Space * (S.At * headNow(S).Position + S.View.UpVector * (if kind == "hearts" then 0.9 else 0))
		end)
	end
end

-- the lens now, before the engine backs off for a grown pet
local function lens(S: any): CFrame
	local f = S.Fits[1]
	local at, dist, mm = f.At, f.Dist, f.Mm
	if S.Grown then
		local g = S.Fits[2]
		local u = if S.Quick or S.Sudden then 1 else Kit.smooth(S.T - S.GrownAt, 0, 0.5)
		at, dist, mm = at:Lerp(g.Near, u), lerp(dist, g.Dist / S.Far, u), lerp(mm, g.Mm, u)
	end
	if S.Skipped and S.Frame > 1 then -- after a skip this is the first picture with the card, and on that the engine closes in: the lens opens by as much
		mm *= math.min(1, math.tan((workspace.CurrentCamera :: Camera).FieldOfView / 2 * RAD) * S.Lens[1] / 12)
	end
	S.Lens[1], S.Lens[2] = mm, mm
	local rest = if S.Go > 0 then (1 - math.min(S.T / 3, 1)) ^ 2 else 0 -- it creeps in and comes to a stand
	local back = 0.07 * rest
	if S.Z then
		at += V(0, 0, S.Z)
		back = 0.16 * math.clamp(S.Z / S.Z0, 0, 1) * S.Go -- they come nearer than it backs away
	end
	local look = at.Position + at.LookVector * dist
	return CFrame.new(look) * CFrame.Angles(0, math.rad(S.P.Turn * rest), 0) * CFrame.new(-look) * (at - at.LookVector * dist * back)
end

function M.Dress(_kit: any, env: any, o: any)
	local pic = PICTURES[env.Take.Last]
	local his = env.Avatar
	local head = his.Model and his.Model:FindFirstChild("Head")
	local hum = his.Model and his.Model:FindFirstChildOfClass("Humanoid")
	if not (pic and his.Root and hum and head and head:IsA("BasePart")) then
		return -- the world's own
	end
	local size = sizeOf(env)
	local hip = if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2
	local high = his.Height - 0.6 * head.Size.Y
	local S: any = { Env = env, P = pic, Pet = measure(env.Pet), Model = env.Pet, Times = if size.Rank >= 3 then size.Scale else 1, Far = size.Scale ^ 0.62, Go = if env.Calm then 0 else 1, Quick = env.Calm == true,
		Root = his.Root, Head = head, Hip = hip, Stand = hip + his.Root.Size.Y / 2, HeadY = high, Tall = high / 4.5, Hair = hair(his.Model, head), Drop = if his.Rig then his.Rig.drop else 2,
		Round = CFrame.identity, Space = env.Space, -- the picture's own space, in the set's and in the world
		Out = {}, Kind = "wait", KindT = 9, Fade = 0.3, Want = "wait", Win = (WINS :: any)[env.Take.End.Land[1]] or "joy", T = 0, HopAt = -9, Frame = 0, K = 1, PetCF = CFrame.identity, At = CFrame.identity }
	for _, k in KEYS do
		S.Out[k] = ZERO
	end

	local shot = table.clone(o.Shots.two)
	S.Mm = pic.Mm
	if env.Tier > 6 then
		local cam = shot.Cam
		S.Side, S.Mm = way((if type(cam) == "table" then cam[#cam] else cam) - env.Marks.Pet), if type(shot.Mm) == "table" then shot.Mm[#shot.Mm] else shot.Mm
	end
	S.Lens = { S.Mm, S.Mm } -- (a pair, so that the film reads what it is now)
	shot.Mm, shot.Hand, shot.Roll, shot.Soft, shot.Focus = S.Lens, 0.06, nil, nil, nil
	shot.Cam = function(): Vector3 -- (the last thing in a frame: now the pet stands as it will be seen, and he is put onto it)
		S.K = if S.Grown then S.Times * SizeBeat.Grown() else 1
		if S.Frame > 1 then
			S.At = S.P.Place(S) + S.Out.Lift
			S.Root.CFrame = S.Space * S.At * CFrame.new(0, S.Stand, 0)
		end
		S.View = lens(S)
		S.Eye = S.View.Position
		return S.Space * S.View.Position
	end
	shot.Look = function(): Vector3
		return S.Space * (S.View.Position + S.View.LookVector * 20)
	end
	o.Shots.two = shot

	local tell = env.OnBeat
	local told: { [string]: boolean } = {}
	env.OnBeat = function(beat: string)
		tell(beat)
		if told[beat] then
			return
		end
		told[beat] = true
		if beat == "Stop" then
			if S.On and S.T > 0.6 then -- (a quick number stops before the picture has begun: then he goes on with what he does)
				want(S, "hush", 0.15)
			end
		end
		if (beat == "Skip" or beat == "Land") and S.On and S.Frame == 0 then
			S.Quick, S.Skipped = true, true -- they are there already
		end
		if beat == "Land" then
			if S.Quick and S.Frame > 0 and S.Times > 1 and not S.Grown then
				S.Quick = false -- a tap went to the count, and its size has its beat after it: it grows as in a film nobody cut short
			end
			S.Told, S.LandT = true, if S.On then S.T else nil
			want(S, S.Win, 0.24)
		end
	end
	table.insert(o.Cues, { "two", 0, Do = function()
		begin(S)
	end })
end

function M.Step(env: any, dt: number)
	local S = env.Take.Live
	S.Frame += 1
	S.T += dt
	S.KindT += dt
	if env.Pet ~= S.Model then
		S.Model, S.Grown, S.GrownAt = env.Pet, true, S.T
		local g = S.Fits[2] -- where the lens is before the engine takes it `Far` times as far from the pet's feet
		local feet = env.Marks.Pet
		g.Near = g.At.Rotation + feet + (g.At.Position - feet) / S.Far
	end
	S.Sudden = S.Sudden or S.Grown and SizeBeat.Grown() == 1 and S.K < 0.9 * S.Times -- a tap: it is as big as it gets at once
	S.K = if S.Grown then S.Times * SizeBeat.Grown() else 1
	if S.Entering then
		local kind = if S.Quick then nil else S.P.Enter(S)
		if not kind then
			S.Entering = false
			if S.P.Ready then
				S.P.Ready(S)
			end
			set(S, S.Want, if S.Quick then 0 else 0.35)
		elseif kind ~= S.Kind then
			set(S, kind, 0.06)
		end
	elseif LASTS[S.Kind] and S.KindT > LASTS[S.Kind] then
		set(S, "rest", 0.45)
	elseif S.Kind == "awe" and S.KindT > 0.3 and SizeBeat.Grown() == 1 then
		set(S, "joy", 0.24)
	end
	S.P.Step(S, dt)
	-- a whole hop (PetGait's own: 0.3 of its height, half a second long) would carry the two out at the top: most of it is taken away under it
	local u = math.clamp((S.T - S.HopAt) / 0.5, 0, 1)
	local over = if S.P.Hop then S.Go * (1 - S.P.Hop) * 1.2 * u * (1 - u) * S.Pet.Size.Y * S.K else 0
	env.PetAt(S.Round * (S.PetCF - V(0, over, 0)))
	S.Look(S.Round * (if S.P.Look then S.P.Look(S) else S.Eye))
	pose(S)
	S.At = S.P.Place(S) + S.Out.Lift
	env.AvatarAt(if S.Frame > 1 then S.Round * S.At else CFrame.new(0, -80, 0)) -- the body takes the new pose after this frame
end

return M
