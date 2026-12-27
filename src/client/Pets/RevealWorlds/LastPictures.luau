--!strict
-- LastPictures (docs/FILM_VARIETY.md section 2, "Six last pictures"): how the pet reveal ends, its shot "two". Picture 1 is the world's
-- own (he left, the pet right) and is not touched here. The others give the two bodies and the lens another place:
--   2  from the ground between its front paws: he behind it, his chin on its head
--   3  from straight above: both on their backs, he makes an angel with his arms and wings
--   4  he rides it; growing it throws him up, he hangs over it and its head comes up to him
--   5  it stands on his head
--   6  both walk to the lens, which backs away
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

-- pets a picture does not suit (all 133 sculpted ones looked at, 2026-12-24): a crest, horns, a beak or a shell before one of the two
-- faces, a halo or ears that would go through him, or nothing to sit on
local NOT: { [number]: string } = {
	[2] = " DipperPelican PhotonMantis SaucerSquid LureAngler UmbraRaven CapricornSeagoat NebulaDragon ZenithGiraffe AshVulture QuasarPangolin SunScarab SunrayLionfish BlossomSloth HarlequinShrimp "
		.. "FruitbeakToucan LanceSwordfish NectarHummingbird EpochMammoth DeepjawCroc BygoneDodo RadiantLlama AstroCat DustArmadillo CrownQuetzal LoomSpider CoralFlamingo "
		.. "AngelCapybara FrostMammoth SnowLeopard PolarisBear SpectrumGlider ZeusEagle RadarBat StarclawCrab SunrisePeacock CosmicLion StarHamster ThunderOwl EarthdiverBeaver DewdropCapybara ",
	[3] = " DipperPelican StarclawCrab SunScarab TidepoolPlatypus DeepjawCroc ",
	[4] = " AngelCapybara FrostMammoth SnowLeopard AstroCat AuroraStag CapricornSeagoat CinderSalamander CircuitCobra HopliteBoar NebulaDragon PhotonMantis PolarisBear RadarBat RingletSeal SaucerSquid SeleneSwan SpectrumGlider "
		.. "UmbraRaven ZenithGiraffe SunScarab SunrayLionfish RadiantLlama BlossomSloth CrownQuetzal PendulumAnkylo DawnFalcon RelicPlesio MillenniumCrane CoralFlamingo DipperPelican DuneCamel HarlequinShrimp "
		.. "SunrisePeacock StarlightPhoenix ZeusEagle NectarHummingbird TempestRhino ParadoxPtero ",
}
-- the level place on a pet's head where he can sit, in studs at its own size from the head's middle (x, z) and its top (y); for the
-- others it is on top, 0.28 of the head's depth before its middle
local SEAT: { [string]: Vector3 } = {
	BeamCow = V(0, -0.8, -0.7), CloudSlime = V(0, -0.7, -1), CoilSnail = V(0.2, 0.2, -0.4), CrystalWhale = V(0, -0.1, -1.9), CyberAlien = V(0, -0.1, -1.2),
	EmberWyrm = V(0, -0.5, -1.2), FrostYeti = V(0, -0.5, -1), GlacierOx = V(0, -0.1, -0.2), GoldenRobin = V(0, -0.1, -0.3), GumdropFrog = V(0.5, 0, -0.8),
	HalcyonKingfisher = V(0, -0.6, -0.5), HeraldRooster = V(0.6, -0.9, -0.6), HerculesBeetle = V(0.6, -0.7, 0.3), HollyCardinal = V(0, -0.3, -0.2), HoverBot = V(0, -0.4, -1.8), IcefallKoi = V(0, 0, -1.1),
	KaleidoChameleon = V(0, -0.1, 0.1), LavaTortoise = V(0, 0, -1.2), LightningGriffin = V(0, -0.3, -0.7), LunarWolf = V(0, -0.9, -0.6), LureAngler = V(0.6, 0, -1.3), NeonAxolotl = V(0, 0, -0.8),
	NovaCaterpillar = V(0, 0, 0.1), OracleDolphin = V(0, 0.1, 0), OrbitDrone = V(0, -0.2, -0.9), PiscesTwins = V(-0.8, -0.5, -1.7), QuasarPangolin = V(0, 0.7, 0.6), RainbowPegasus = V(0.5, -0.4, -0.2),
	ScorpioScorpion = V(0, 0, -0.7), SherbetMacaw = V(0, -0.1, -0.2), SingularitySerpent = V(0, -0.1, -0.9), SkyChick = V(0, -0.2, -0.6), SkyUnicorn = V(0.4, -0.7, 0.1), SparkWolf = V(0, -0.2, 0),
	SpiralNautilus = V(0, 0, -1.1), StarclawCrab = V(0.6, 1.5, -1.7), StarHamster = V(0, -0.7, -0.9), StaticHedgehog = V(0, -0.8, -0.7), StormDragon = V(0, -1.1, -0.9),
	TaurusBull = V(0, -0.9, -0.8), ThunderOwl = V(0, -0.4, -0.8), TwinkleSeahorse = V(0, -0.4, -0.3), VortexOctopus = V(0, -0.1, -1.3),
	VoyagerAlbatross = V(0, 0, 0.4), ZephyrDragonfly = V(0.6, -0.1, -0.6),
}

-- what he does from the landing on, by the ending's own act there (else joy), and for how long before he rests
local WINS = { hugPet = "hug", bowledOver = "laugh", slapKnee = "laugh", kneesGiveWay = "relief" }
local LASTS: { [string]: number } = { joy = 1.4, hug = 1.7, laugh = 1.8, relief = 0.7 }

-- which one ------------------------------------------------------------------------------------------------------------------

local clock = 0
local seen: { [number]: number } = {} -- when each was shown last; at first in any order
for n = 1, 6 do
	seen[n] = -math.random()
end

local function sizeOf(env: any): any
	local tier = env.Data.SizeTier or "Normal"
	return PetsConfig.Sizes[PetsConfig.SizeAlias[tier] or tier] or PetsConfig.Sizes.Normal
end

local function suits(env: any, n: number): boolean
	if string.find(NOT[n] or "", " " .. env.SpeciesId .. " ", 1, true) then
		return false
	end
	local size, box = sizeOf(env), env.PetSize -- (from Large on it grows before our eyes: its box is the one of before)
	local rank = size.Rank
	if env.Phone and (n == 4 or n == 6) and rank >= 3 and box.Y * size.Scale > 32 then
		return false -- the low, wide picture of a phone does not hold such a giant and him
	end
	if n == 2 then
		return rank <= 4
	elseif n == 3 then
		return rank <= 2 and env.Tier <= 6
	elseif n == 4 then
		local seat = (tonumber(env.Pet:GetAttribute("SeatY")) or 0) * (tonumber(env.Pet:GetAttribute("RevealScale")) or 1)
		return rank >= 4 or rank <= 2 and seat >= 2.2 and box.Z >= 5
	elseif n == 5 then
		return rank <= 2 and box.Y <= 4.6 and math.max(box.X, box.Z) <= 5
	end
	return true
end

function M.Pick(env: any): number
	local best = 1
	for n = 1, 6 do
		if suits(env, n) and seen[n] < seen[best] then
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
-- (Flight/BodyPose), Lift = studs up, Duck = 0 his chin on its head .. 0.5 behind it .. 1 out of sight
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
	local seat = tonumber(pet:GetAttribute("SeatY"))
	return { Pts = pts, Head = boxes.Head or body, Body = body, Size = most - least, Scale = scale, Seat = if seat then seat * scale else body.Hi.Y, Ahead = pet:GetAttribute("SeatAhead") and pet:GetAttribute("SeatAhead") * scale }
end

-- the pet's own space as its head or its body carries it now, set space: breathing, hops, looks. While it swells a still copy stands there
local function live(S: any, name: string): CFrame
	if S.Grown and SizeBeat.Grown() ~= 1 then
		return S.PetCF
	end
	local rest = S.Pet[name].Rest
	return S.Space:ToObjectSpace(S.Parts[name].CFrame) * (CFrame.new(rest.Position * S.K) * rest.Rotation):Inverse()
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

-- the pet's points at `cf`, `k` times as big as it was measured, and his head at `h`
local function points(S: any, cf: CFrame, k: number, h: Vector3?): { Vector3 }
	local out = {}
	for _, p in S.Pet.Pts do
		table.insert(out, cf * (p * k))
	end
	if h then
		for _, c in CORNERS do
			table.insert(out, h + V(1.8 * c.X, if c.Y > 0 then S.Hair + 0.3 else -0.7, 0))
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
	local left, right, top, stand = 0.05, 0.66, (if env.Tier > 6 then 0.17 else 0.125) + (S.P.Room or 0), plate - (if grown then 0.08 else 0.02)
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
-- Yaw, Pitch, Mm = the lens; Turn = degrees it still swings round them; Low = no lower than this; Hop = what is left of the pet's hop; Room = more
-- air over them (a pet that hovers lifts him)
-- Start(S), Step(S, dt) -> sets S.PetCF, where the pet is; Place(S) -> his feet; Pose(S, kind, t) -> what he does; Enter(S) -> a kind while he
-- is still coming into the picture, Ready(S) once he is there; Points(S, grown) -> what the lens has to hold, and the feet; Look(S) -> what the pet looks at (else the lens)
-- kinds: in, wait, hush, joy, hug, laugh, relief, awe (it swells), rest and the pictures' own. S.Go = 0 in Reduced Motion: nothing sways
local PICTURES: { [number]: any } = {}

-- 2: his arms round its head by how wide the head is, for a body that leans 50 degrees: half the head's width, the arm, how much more it goes
-- up for each degree further down, the elbow, how much less that bends
local ROUND = { { 0.7, V(14, -27, 9), 1.5, 76, 0.65 }, { 1, V(-13, -31, -28), 1.42, 87, 0.5 }, { 1.4, V(-17, -20, -41), 1.28, 83, 0.35 }, { 2, V(-4, -11, -44), 1.15, 61, 0.2 } }
PICTURES[2] = {
	Yaw = 0, Mm = 22, Low = 0.9, Turn = 0, Hop = 0.3, -- (any lower and the shake of the landing takes it down to the stones)
	Start = function(S: any)
		S.PetCF = facing(22)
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
		local h, k, duck = S.Pet.Head, S.K, math.clamp(S.Out.Duck.X, 0, 1)
		local behind = math.min(1, 2 * duck) -- he comes up behind the head and then forward onto it
		local at = live(S, "Head") * V((h.Lo.X + h.Hi.X) / 2 * k, h.Hi.Y * k + 0.02, lerp(lerp(h.Lo.Z, h.Hi.Z, 0.3), h.Hi.Z, behind) * k + 0.8 * behind)
		at += V(0, if duck < 0.5 then 0.3 * sin(math.pi * behind) else 4.8 * (0.5 - duck), 0)
		return CFrame.new(at) * facing(9) * CFrame.new(-(headNow(S) * (V(0, -0.5, -0.25) * S.Head.Size)))
	end,
	Pose = function(S: any, kind: string, t: number): any
		local h, go = S.Pet.Head, S.Go
		local lean = math.clamp(math.deg(math.acos(math.clamp((h.Hi.Y * S.K - 0.45) / (1.8 * S.Tall), 0.12, 1))), 50, 82)
		local d = lean - 50
		local nod = V(0, 4 * go * sin(1.3 * t), 9 + 4 * go * sin(2.1 * t))
		local half, i = math.clamp((h.Hi.X - h.Lo.X) / 2 * S.K, 0.7, 2), 1
		while i < #ROUND - 1 and half > ROUND[i + 1][1] do
			i += 1
		end
		local a, b = ROUND[i], ROUND[i + 1]
		local u = (half - a[1]) / (b[1] - a[1])
		local arm = a[2]:Lerp(b[2], u) + X(lerp(a[3], b[3], u) * d)
		local p: any = { Elbow = X(lerp(a[4], b[4], u) - lerp(a[5], b[5], u) * d) }
		local w = 0 -- how far his left hand is up its cheek, and the right one down
		if kind == "wait" then -- he pats its cheeks in turn and looks at the number
			w = 4 * go * sin(7.5 * t)
			nod = V(2, 10 + 9 * go * sin(1.1 * t), 9 * go * sin(3.75 * t))
		elseif kind == "joy" then -- he ruffles them with both hands
			w = 9 * go * sin(14 * t)
			p.Waist, p.Lift, nod = V(-6, 0, 5 * go * sin(7 * t)), V(0, 0.18 * go * math.abs(sin(7 * t)), 0), V(8, 0, 7 * go * sin(7 * t))
		elseif kind == "laugh" then
			local up = 0.13 * go * math.abs(sin(10 * t))
			p.Lift, nod = V(0, up, 0), V(9 + 45 * up, 0, 6)
		elseif kind == "in" then
			p.Duck = X(1)
		elseif kind == "relief" then -- his knees give way, and there he is again
			p.Duck = X(1 - Kit.smooth(t, 0.3, 0.65))
		elseif kind == "hush" then -- only his eyes over it
			p.Duck, nod = X(0.4), X(-6)
		elseif kind == "awe" then
			nod = X(8)
		elseif kind == "hug" then
			p.Waist = V(-6, 0, 6 * go * sin(4.4 * t))
		end
		p.LArm, p.RArm = arm + V(w, 0, 0.5 * w), V(arm.X - w, -arm.Y, -arm.Z + 0.5 * w)
		p.Root, p.Waist, p.Neck = X(-lean), p.Waist or X(-6), X(lean + 2) + nod
		p.Leg, p.LKnee, p.RKnee = V(lean - 94, 0, -6), X(-84), X(-76)
		return P(p)
	end,
	Points = function(S: any, grown: boolean): ({ Vector3 }, Vector3)
		local h, k = S.Pet.Head, if grown then S.Times else 1
		local pts = points(S, S.PetCF, k)
		local top = S.PetCF * (V((h.Lo.X + h.Hi.X) / 2, h.Hi.Y, lerp(h.Lo.Z, h.Hi.Z, 0.3)) * k)
		table.insert(pts, top + V(-2.4, 2.3, 0))
		table.insert(pts, top + V(2.4, 2.3, 0))
		return pts, ZERO
	end,
}

PICTURES[3] = {
	Yaw = 0, Pitch = 83, Mm = 35, Turn = 9, Lies = true,
	Start = function(S: any)
		local size = S.Pet.Size
		local turn = facing(0) * CFrame.Angles(math.rad(if size.Y > 1.02 * size.Z then 92 else 98), 0, 0)
		local lo, hi = V(1e6, 1e6, 1e6), V(-1e6, -1e6, -1e6)
		for _, p in S.Pet.Pts do
			lo, hi = lo:Min(turn * p), hi:Max(turn * p)
		end
		local ext = hi - lo
		local z = 0.6 - (S.HeadY - S.Hip) - 0.9 + ext.Z / 2 -- the tops of the two heads in one line
		if ext.Z < 5.2 then
			z = math.max(z + 0.2, -0.2)
		end
		S.Lie = turn + V(if ext.X < 6 then 2.35 + ext.X / 2 else 2 + 0.42 * ext.X, 0.4, z) - V((lo.X + hi.X) / 2, lo.Y, (lo.Z + hi.Z) / 2)
		S.PetCF = S.Lie
		S.Env.PetAir(true) -- no shadow under it, and its legs row
		-- the wings lie flat on the ground and beat in its plane: the angel
		local wings = S.Env.Avatar.Model:FindFirstChild("ConstellationWings")
		for _, m in if wings then wings:GetDescendants() else {} do
			local part = m:IsA("Motor6D") and (m.Name == "Seg" or m.Name == "Flap") and m.Part1
			if part then
				local side = tonumber(part:GetAttribute("Side")) or (if m.C0.Position.X >= 0 then 1 else -1)
				m.C0 *= CFrame.Angles(0, side * math.rad(if part:GetAttribute("Seg") == "Outer" then 21 else 18), 0)
			end
		end
		S.Env.Wings("beat", true)
	end,
	Enter = function(S: any): string?
		return if S.T < 0.26 then "fall" else nil
	end,
	Step = function(S: any)
		local env = S.Env
		local u = if S.Quick then 1 else Kit.into(S.T, 0, 0.26, 2)
		if u == 1 and not S.Down then
			S.Down = true
			if not S.Quick then
				env.Sfx("BodyThud", { Volume = 0.5 })
				env.Sfx("ClothRush", { Volume = 0.25, Pitch = 1.3 })
				env.Shake(0.25, 0.2)
				local lawn = Color3.fromRGB(214, 226, 190)
				env.Stage.Dust(S.Space * V(-0.4, 0.5, -1.6), lawn, 7, 1.5)
				env.Stage.Dust(S.Space * V(S.Lie.X, 0.5, 0.4), lawn, 7, 1.5)
			end
		end
		local rock = if S.Kind == "joy" or S.Kind == "laugh" then 9 * sin(11 * S.KindT) elseif S.Kind == "hush" then 0 else 3 * sin(2.4 * S.T)
		S.PetCF = (S.Lie + V(0, 1.3 * (1 - u), 0)) * CFrame.Angles(math.rad(-34 * (1 - u)), math.rad(rock * S.Go), 0)
	end,
	Place = function(): CFrame
		return facing(0) + V(0, 0.8, 0.6)
	end,
	Pose = function(S: any, kind: string, t: number): any
		local go = S.Go
		if kind == "in" then
			return P({ Root = X(46), RootDrop = X(0.5), Neck = X(12), Arm = V(66, 0, -62), Elbow = X(30), Leg = V(34, 0, -14), Knee = X(-30), Lift = V(0, 0.5, 0) })
		end
		local open = 0.5 + 0.5 * go * cos(2 * math.pi * 1.35 * S.T) -- with the wings
		local p: any = { Root = X(90), RootDrop = X(1), Arm = V(0, 0, -30 - 75 * open), Elbow = X(8), Leg = V(4, 0, -4 - 18 * open), Knee = X(-6) }
		if kind == "fall" then
			p.Arm, p.Leg = V(0, 0, -100), V(4, 0, -20)
		elseif kind == "wait" then
			p.Neck = V(0, 10 * go * sin(1.2 * t), 0)
		elseif kind == "hush" then -- both hands at his cheeks
			p.Neck, p.Arm, p.Elbow, p.Leg, p.Knee = X(-6), V(85, -13, 53), X(128), V(14, 0, 2), X(-24)
		elseif kind == "joy" or kind == "laugh" then -- his legs kick
			local w = go * sin((if kind == "joy" then 10 else 15) * t)
			p.Neck, p.LLeg, p.RLeg, p.LKnee, p.RKnee = V(6 * w, 0, 0), V(24 + 24 * w, 0, -9), V(24 - 24 * w, 0, 9), X(-30 + 20 * w), X(-30 - 20 * w)
			if kind == "laugh" then
				p.Arm, p.Elbow, p.Waist = V(15, -4, 49), X(61), X(-6 - 4 * w)
			end
		elseif kind == "relief" then
			p.Arm, p.Leg, p.Neck, p.Waist = V(0, 0, -104), V(4, 0, -24), V(0, -10, 12), X(5 * go * sin(4 * t))
		else -- his face to the pet, a hand on it, the other one on his heart
			p.Neck, p.LArm, p.LElbow = V(0, 34 + 5 * go * sin(1.4 * t), 0), V(8 + 6 * go * sin(5 * t), 0, -84), X(14)
			p.RArm, p.RElbow = V(26, 4, -46), X(72)
			p.Leg, p.Waist = V(4, 0, -9), V(0, 0, -4)
		end
		return P(p)
	end,
	Points = function(S: any): ({ Vector3 }, Vector3)
		local pts = points(S, S.Lie, 1)
		local top = V(0, 0.8, 0.6 - (S.HeadY - S.Hip) - S.Hair - 0.9)
		for _, p in { top, V(-2.7, 0.8, -1), V(2.4, 0.8, 0), V(-1.4, 0.8, 3.1), V(1.4, 0.8, 3.1) } do
			table.insert(pts, p)
		end
		local feet = pts[1]
		for _, p in pts do
			if p.Z > feet.Z then
				feet = p
			end
		end
		return pts, feet
	end,
}

-- 4: his hips on its back behind the head, and on the level place of its head, in its own space
local function onBack(S: any, k: number): Vector3
	local p = S.Pet
	return V(0, p.Seat * k + 0.72 * S.Tall, if p.Ahead then -p.Ahead * k else math.max((p.Body.Lo.Z + p.Body.Hi.Z) / 2 * k - 0.2, p.Head.Hi.Z * k + 0.45))
end
local function onHead(S: any, k: number): Vector3
	local h, seat = S.Pet.Head, if S.Model:GetAttribute("GameHeight") then nil else SEAT[S.Env.SpeciesId] -- SEAT was measured on the old models
	local at = V((h.Lo.X + h.Hi.X) / 2, h.Hi.Y, (h.Lo.Z + h.Hi.Z) / 2) + (if seat then seat * S.Pet.Scale else V(0, 0, 0.28 * (h.Lo.Z - h.Hi.Z)))
	return at * k + V(0, 0.66 * S.Tall, 0.55)
end
PICTURES[4] = {
	Yaw = 5, Pitch = 4, Mm = 32, Turn = 6, Hop = 0.3, Room = 0.03,
	Start = function(S: any)
		S.Yaw, S.PetCF = 34, facing(34)
		S.Env.Wings("open", true)
	end,
	Step = function(S: any, dt: number)
		if S.Grown then
			if S.Quick or S.Sudden then
				S.Yaw, S.Sits = 18, true
				if S.Kind == "fly" then
					set(S, "joy", 0)
					S.Env.Wings("open", true)
				end
			else
				S.Yaw += (18 - S.Yaw) * (1 - math.exp(-dt * 5))
				if S.Thrown then
					S.Thrown = math.min(1, S.Thrown + dt / 0.5)
				elseif S.T - S.GrownAt > 0.12 then -- the first push
					S.Thrown, S.Drop0, S.From0 = 0, 0, S.At * CFrame.new(0, S.Hip, 0)
					set(S, "fly", 0.12)
					S.Env.Wings("beat")
					S.Env.Sfx("WhooshFast", { Volume = 0.45 })
				end
				if S.Thrown == 1 and not S.Sits and SizeBeat.Grown() >= 0.97 then
					S.Drop0 += dt / 0.18
					if S.Drop0 >= 1 then
						S.Sits = true
						set(S, "joy", 0.16)
						S.Env.Wings("open")
						S.Env.Sfx("BodyThud", { Volume = 0.45, Pitch = 1.1 })
						S.Env.PetPose("nuzzle", 0.5)
					end
				end
			end
		end
		S.PetCF = facing(S.Yaw)
	end,
	Place = function(S: any): CFrame
		local hips, turn = nil :: any, facing(7)
		if S.Sits then
			hips = live(S, "Head") * onHead(S, S.K)
		elseif S.Thrown then -- a somersault up to where its head will be, and he hangs there until it is
			local u = S.Thrown
			hips = S.From0.Position:Lerp(facing(18) * onHead(S, S.Times), 1 - (1 - u) ^ 2) + V(0, S.Tall * u * (1 - S.Drop0 ^ 2) * (1.1 + 0.15 * sin(9 * S.T)), 0)
			turn = S.From0.Rotation:Lerp(turn, Kit.smooth(u, 0, 0.5)) * CFrame.Angles(math.rad(-360 * Kit.smooth(u, 0.05, 0.95)), 0, 0)
		else
			local body = live(S, "Body")
			hips, turn = body * onBack(S, S.K), body.Rotation * CFrame.Angles(0, math.rad(18), 0)
		end
		return CFrame.new(hips) * turn * CFrame.new(0, -S.Hip, 0)
	end,
	Pose = function(S: any, kind: string, t: number): any
		local go, sits = S.Go, S.Sits
		local w = go * sin(9 * t)
		if kind == "fly" then -- his arms and legs row, and he looks down at what comes
			local q = sin(15 * t)
			return P({ Waist = X(4), Neck = X(-14), LArm = V(30, 0, -92 + 26 * q), RArm = V(30, 0, 92 + 26 * q), Elbow = X(14), LLeg = V(40 + 24 * q, 0, -12), RLeg = V(40 - 24 * q, 0, 12), LKnee = X(-52 - 16 * q), RKnee = X(-52 + 16 * q) })
		end
		-- astride with his hands behind its ears; on its head his legs hang down over the brow and swing
		local p: any = if sits then { LLeg = V(80, 0, -9), RLeg = V(74, 0, 9), LKnee = X(-60 + 14 * go * sin(3.2 * S.T)), RKnee = X(-52 - 14 * go * sin(3.2 * S.T)), Arm = V(-26, 0, -26), Elbow = X(16), Waist = X(6), Neck = X(-6) }
			else { Leg = V(62, 0, -42), Knee = X(-58), Arm = V(38, 0, -14), Elbow = X(42), Waist = X(-4), Neck = V(0, -14 + 8 * go * sin(1.1 * t), 0) }
		local lens = if sits then 0 else -24 -- his face to the lens
		if kind == "wait" then
			p.Neck = V(4, 4 + 8 * go * sin(1.2 * t), 0)
		elseif kind == "hush" then
			p.Arm, p.Elbow, p.Neck, p.Waist = V(85, -13, 53), X(128), V(6, lens / 2, 0), X(4)
		elseif kind == "joy" then
			p.Arm, p.Elbow, p.Neck, p.Waist = V(150 + 8 * w, 0, -46), X(14 - 8 * w), V(8, lens, 0), V(8, 0, 5 * w)
			p.Lift = V(0, 0.22 * go * math.abs(w), 0)
		elseif kind == "hug" then -- he pats it with both hands in turn
			p.LArm, p.RArm, p.Waist, p.Neck = V(44 + 20 * math.max(0, w), 0, -12), V(44 - 20 * math.min(0, w), 0, 12), X(-9), V(6, lens, 8)
		elseif kind == "laugh" then
			local q = go * sin(16 * t)
			p.Arm, p.Elbow, p.Waist, p.Neck = V(15, -4, 49), X(61), X(14 + 4 * q), V(14 - 4 * q, lens, 0)
		elseif kind == "relief" then
			p.Arm, p.Elbow, p.Waist, p.Neck = V(16, 0, -6), X(20), X(-14), V(-14, lens / 2, 0)
		elseif kind == "awe" then -- he holds on: it carries him up
			p.Arm, p.Elbow, p.Waist, p.Neck = V(50, 0, -10), X(46), X(-12), V(12, lens, 0)
		else
			p.Neck = V(if sits then -6 else 2, lens + 9 * go * sin(0.9 * t), 5 * go * sin(1.6 * t))
		end
		return P(p)
	end,
	Points = function(S: any, grown: boolean): ({ Vector3 }, Vector3)
		local k = if grown then S.Times else 1
		local cf = facing(if grown then 18 else 34)
		return points(S, cf, k, cf * (if grown then onHead(S, k) else onBack(S, k)) + V(0, S.HeadY - S.Hip, 0)), ZERO
	end,
}

PICTURES[5] = {
	Yaw = -8, Pitch = -3, Mm = 35, Turn = -7, Hop = 0.3,
	Start = function(S: any)
		S.Env.Wings("fold", true)
		S.Sink = math.max(0.5 * S.Head.Size.Y + 0.05, S.Hair - 0.25) -- (hair gives way)
		S.Sway, S.Tip = 0, 0
		S.PetCF = facing(0) + V(0, S.HeadY + S.Sink, 0)
	end,
	Enter = function(S: any): string?
		return if S.T < 0.24 then "in" elseif S.T < 0.42 then "squash" else nil
	end,
	Step = function(S: any, dt: number)
		local env = S.Env
		local u = if S.Quick then 1 else math.min(1, S.T / 0.24)
		if u == 1 and not S.Down then -- it lands on his head
			S.Down = true
			if not S.Quick then
				env.Sfx("BodyThud", { Volume = 0.35, Pitch = 1.35 })
				env.Sfx("PetYelp", { Volume = 0.35 })
				env.Shake(0.2, 0.15)
				env.Stage.Dust(S.Space * V(0, S.HeadY + S.Sink, 0), Color3.fromRGB(240, 244, 250), 6, 0.9)
			end
		end
		local mid = (S.Pet.Body.Lo.Z + S.Pet.Body.Hi.Z) / 2
		-- it leans and he goes after it; at the stop both keep still
		S.Sway += ((if S.Kind == "hush" or u < 1 then 0 else S.Go) - S.Sway) * (1 - math.exp(-dt * 8))
		local tip = if S.Kind == "joy" then 7 * sin(6.5 * S.KindT) else -6 * sin(2.1 * S.T - 0.7) + 11 * math.exp(-3 * math.max(0, S.T - 0.24)) * sin(15 * S.T)
		S.Tip += (tip * S.Sway - S.Tip) * (1 - math.exp(-dt * 20))
		S.PetCF = S.P.Place(S) * headNow(S) * CFrame.new(0, S.Sink + 3.6 * (1 - u * u), 0) * CFrame.Angles(0, 0, math.rad(S.Tip)) * CFrame.new(0, 0, -mid)
	end,
	Place = function(S: any): CFrame
		return facing(0) + V(0.3 * S.Sway * sin(2.1 * S.T), 0, 0)
	end,
	Pose = function(S: any, kind: string, t: number): any
		local go = S.Go
		local s = go * sin(2.1 * S.T)
		-- both hands at its feet
		local p: any = { Waist = V(2, 0, 2 * s), Arm = V(112, -46, -32), Elbow = X(60), LLeg = V(6, 0, -9), RLeg = V(-4, 0, 9), LKnee = X(-12), RKnee = X(-8), Neck = V(0, 0, -3 * s) }
		if kind == "in" then
			p.Arm, p.Elbow, p.Neck, p.Waist = V(150, 0, -48), X(16), X(20), X(6)
		elseif kind == "squash" or kind == "relief" then
			local k = if kind == "relief" then 0.8 else 1
			p.RootDrop, p.Waist, p.Neck, p.Leg, p.Knee = X(0.3 * k), X(-10), X(4), V(48 * k, 0, -12), X(-78 * k)
			p.LLeg, p.RLeg, p.LKnee, p.RKnee = nil, nil, nil, nil
		elseif kind == "hush" then
			p.Waist, p.Neck = X(2), X(6)
		elseif kind == "joy" then -- look, no hands: he dances under it
			local w = go * sin(6.5 * t)
			p.Arm, p.LArm, p.RArm, p.Elbow = nil, V(8, 0, -98 + 16 * w), V(8, 0, 98 + 16 * w), X(8)
			p.Waist, p.RootDrop = V(2, 0, 7 * w), X(0.05 + 0.03 * math.abs(w))
			p.LLeg, p.RLeg, p.LKnee, p.RKnee = V(12 + 18 * math.max(0, w), 0, -9), V(12 - 18 * math.min(0, w), 0, 9), X(-24 - 34 * math.max(0, w)), X(-24 + 34 * math.min(0, w))
		elseif kind == "laugh" then
			local w = go * sin(16 * t)
			p.Waist, p.Neck, p.RootDrop, p.LKnee, p.RKnee = X(-5 + 3 * w), X(3 - 3 * w), X(0.05 + 0.02 * w), X(-26), X(-24)
		elseif kind == "hug" then
			p.Root, p.Neck = V(0, 0, 6 * go * sin(3.2 * t)), X(8)
		end
		return P(p)
	end,
	Points = function(S: any): ({ Vector3 }, Vector3)
		local mid = (S.Pet.Body.Lo.Z + S.Pet.Body.Hi.Z) / 2
		local pts = points(S, facing(0) + V(0, S.HeadY + S.Hair, mid), 1)
		table.insert(pts, V(-1.8, S.HeadY, 0))
		table.insert(pts, V(1.8, S.HeadY, 0))
		return pts, V(0, 0.6 * S.HeadY, 0) -- the card hides him from the belly down
	end,
}

-- 6: where he walks beside it
local function beside(S: any, k: number, turn: number): CFrame
	local p = S.Pet
	local half = math.max(p.Head.Hi.X, p.Body.Hi.X, 0.5 * math.min(p.Size.X, 1.3 * p.Size.Z)) * k
	local z = 0.4 + math.max(0, 0.25 * p.Size.Z - 1.2)
	if S.Times > 1 then -- beside a grown one he stands farther forward: a wing or a leg would hide him
		z = lerp(z, 0.5 * p.Size.Z * S.Times + 0.3, math.clamp((k - 1) / (S.Times - 1), 0, 1))
	end
	return facing(3 + turn) + V(-half - 1.75 * S.Tall, 0, z)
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
			local goal = if since > 1.6 and S.T > 2.4 then 0 elseif S.Z > (if S.Times > 1 then -2.5 else 0) then 1.8 else 4.4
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
		S.Turned += ((if rests then 20 else 0) - S.Turned) * (1 - math.exp(-dt * 5))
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
		local p: any = { LArm = V(-24 * s, 0, -7), RArm = V(24 * s, 0, 7), Elbow = X(20), Waist = V(3, 6 * s, 0), Root = V(-3 * a, -5 * s, 0), Neck = V(2, 16 + 9 * go * sin(1.5 * t), 0) }
		if kind == "hush" then
			l, r, kl, kr = 38, -6, -62, -4 -- one foot in the air
			p.Arm, p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = nil, V(26, 0, -44), V(26, 0, 44), X(34), X(7), V(2, 14, 0)
		elseif kind == "joy" then
			local w = go * sin(11 * t)
			p.LArm, p.RArm, p.Elbow, p.Neck = V(152 + 8 * w, 0, -36), V(152 - 8 * w, 0, 36), X(14), V(8, 4, 5 * w)
			p.Lift = V(0, (if a > 0.3 then 0.3 * math.abs(sin(S.Phase)) else 0.45 * math.abs(sin(6.5 * t))) * go, 0)
		elseif kind == "laugh" then
			local w = go * sin(16 * t)
			p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = V(15, -4, 49), V(15, 4, -49), X(61), X(13 + 4 * w), V(14 - 4 * w, 10, 0)
		elseif kind == "relief" then
			p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = V(8, 0, -4), V(8, 0, 4), X(6), X(-15), V(-14, 6, 0)
		elseif kind == "awe" then -- he looks up at it
			p.LArm, p.RArm, p.Elbow, p.Waist, p.Neck = V(14, 0, -32), V(14, 0, 32), X(30), X(8), V(24, 32, 0)
		elseif kind ~= "wait" then -- a hand on it
			p.LArm, p.LElbow, p.RElbow, p.Elbow = V(12 + 5 * go * sin(4 * t), 0, reach), X(14), X(20), nil
			p.Waist, p.Neck = V(3, 6 * s, -4), V(3, 12 + 14 * go * sin(1.2 * t), 6)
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
		table.insert(pts, at + V(-1.4, 3, 0))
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
	env.PetPose = if S.P.Lies then function() end else function(name: string, seconds: number?)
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
	S.Parts = { Head = S.Pet.Head.Part, Body = S.Pet.Body.Part }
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
		elseif beat == "Land" then
			if S.On and S.Frame == 0 then
				S.Quick, S.Skipped = true, true -- they are there already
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
		for name in S.Parts do
			S.Parts[name] = env.Pet:FindFirstChild(S.Pet[name].Part.Name, true) or S.Parts[name]
		end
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
			set(S, kind, if kind == "fall" then 0.26 else 0.06)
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
	if S.P.Lies then
		S.Look(nil)
	else
		S.Look(S.Round * (if S.P.Look then S.P.Look(S) else S.Eye))
	end
	pose(S)
	S.At = S.P.Place(S) + S.Out.Lift
	env.AvatarAt(if S.Frame > 1 then S.Round * S.At else CFrame.new(0, -80, 0)) -- the body takes the new pose after this frame
end

return M
