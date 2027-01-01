--!strict
--!optimize 2
-- PetBody (2026-12-27, owner: "well made ... walking / movement animations", as the new wings): everything of a creature that is not its legs. It
-- finds out by a part's name and Motion what it is (head, neck, jaw, ear, tail, wing, fin, arm, tentacle, what hangs, what trails) and moves it about
-- its own hinge with what the body does (Pets/PetGait) and what its plan and character say (Pets/Bodies). Nothing here needs a certain model.
--   New(species, rig, seed) -> Body           rig = PetVisualController's (joints, parts, offsets, gait, h)
--   Step(B, dt, now, how) -> { [joint]: CFrame }    how: open = its wings are wanted (a move, a show), tame = somebody else moves its head and
--                                             tail (PetPenLife's acts): only what the walk does to them; far = its small parts and the joints inside its tail and fins rest
-- As the wings do it (Flight/WingRig): a posture, each piece takes it up a little after the one before it, and what is loose hangs on a spring that
-- the motion of its host pulls at.
local Bodies = require(script.Parent:WaitForChild("Bodies"))
local WingFolds = require(script.Parent:WaitForChild("WingFolds"))

-- a damped spring, a step of dt (as in Pets/PetGait; a copy, so that it is worked into its place). A long step is worked out exactly (2027-01-01, owner: "a shake
-- that happens in the cutscenes when your tabbed out": a window that is not in front draws 15 frames a second, and the heads that look round fast, LookW over 20,
-- swung farther with every one of them)
local function spring(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	if dt > 1 / 45 then
		local d, n = x - goal, w * math.sqrt(1 - z * z)
		local e, c, s = math.exp(-z * w * dt), math.cos(n * dt), math.sin(n * dt) / n
		return goal + e * (d * c + (v + z * w * d) * s), e * (v * c - (z * w * v + w * w * d) * s)
	end
	v += (w * w * (goal - x) - 2 * z * w * v) * dt
	return x + v * dt, v
end

local M = {}
local PI2 = math.pi * 2
local rad, sin, cos, clamp, sqrt = math.rad, math.sin, math.cos, math.clamp, math.sqrt
local IDENT, NONE = CFrame.new(), {}
local XYZ = CFrame.Angles

type Row = { [string]: any }

-- what hangs down and swings, what trails behind, by its Motion; the rest that floats, turns and glows keeps its Motion (PetVisualController)
local HANGS = { Chain = true, Lantern = true, Lanterns = true, Lamp = true, Bell = true, Banner = true, Beard = true, Wattle = true, Tag = true, Pennon = true, Anchor = true, Lure = true, Rings = true, Record = true, Cloth = true, Pearls = true,
	Glass = true, Bag = true, Weights = true, Pendulum = true, Helm = true, Dewlap = true, Balloons = true, Flag = true, Whisker = true }
local SMALL = { ear = true, jaw = true, hang = true, trail = true, fin = true } -- what nobody sees move from afar
local TRAILS = { stream = true, ruffle = true, sway = true, wave = true, flop = true, swish = true }

-- the joints inside a wing, a tail, a tentacle (tools/creature_bones.py). A part's list: { b = Bone, key = "E" (elbow), "F1" .. (fingers), "In" (the skin
-- that hangs from the elbow) or "1", "2" (along a limp part), up = the one it hangs on, p = its place, r and inv = how it lies, q = its turn now, also = the same bones
-- in what lights up on it }; lit = those parts
function M.Bones(part: any, at: CFrame, lit: { any }): any
	local first = part:FindFirstChild(part.Name .. "_0")
	if not first then
		return nil
	end
	local list, index = {}, {}
	for _, b in first:GetDescendants() do
		if b:IsA("Bone") then
			local cf = at:ToObjectSpace(b.WorldCFrame)
			table.insert(list, { b = b, key = string.sub(b.Name, #part.Name + 2), up = index[b.Parent], p = cf.Position, r = cf.Rotation, inv = cf.Rotation:Inverse(), q = IDENT })
			index[b] = #list
			for _, g in lit do
				local first_ = g:FindFirstChild(first.Name)
				local own = first_ and first_:FindFirstChild(b.Name, true)
				if own then
					local all = list[#list].also or {}
					list[#list].also = all
					table.insert(all, own)
				end
			end
		end
	end
	return list
end
local function bend(k: any, q: CFrame)
	k.q = q
	local t = k.inv * q * k.r
	k.b.Transform = t
	for _, b in k.also or NONE do
		b.Transform = t
	end
end
-- what a bone does to a thing that hangs on it, over the turn of its part
function M.Carry(list: any, i: number): CFrame
	local d, k = IDENT, list[i]
	while k do
		d = CFrame.new(k.p) * k.q * CFrame.new(-k.p) * d
		k = if k.up then list[k.up] else nil
	end
	return d
end

-- the wing's height at a moment of its beat (0..1): 1 up .. -1 down, down faster than up
local function height(b: number): number
	b %= 1
	return if b < 0.38 then cos(math.pi * b / 0.38) else -cos(math.pi * (b - 0.38) / 0.62)
end

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

function M.New(species: string, rig: any, seed: number): any
	local gait = rig.gait
	local P = Bodies.Of(species, #gait.limbs)
	local parts, offs, h = rig.parts, rig.offsets, rig.h
	local rows: { Row } = {}
	local by: { [number]: Row } = {}
	local folds = (WingFolds :: any)[species]
	local neck, B = 0, nil :: any
	local lower = #gait.limbs > 0 and folds ~= nil and folds.FinL ~= nil -- a second pair of wings under the first
	for _, j in rig.joints do
		local nm: string, motion: string = parts[j.i].Name, j.motion
		local stem = string.match(nm, "^(%a-)%d*[LR]?%d*$") or nm
		local up = if j.parent then by[j.parent] else nil
		local onHead = up ~= nil and (up.kind == "head" or up.onHead)
		local kind = nil
		if motion == "leg" or motion == "shin" or motion == "glow" or motion == "follow" and stem ~= "Bag" then
			kind = nil
		elseif nm == "Body" or nm == "Chest" or nm == "Twin" then
			kind = "body"
		elseif string.find(nm, "^Head") or nm == "TwinHead" then
			kind = "head"
		elseif string.find(nm, "^Neck") then
			kind = "neck"
		elseif string.find(nm, "Jaw") then
			kind = "jaw"
		elseif motion == "slither" then
			kind = "coil"
		elseif motion == "trunk" then
			kind = "trunk"
		elseif string.find(nm, "Tentacle") then
			kind = "arm8"
		elseif lower and string.find(nm, "^Fin[LR]$") or string.find(nm, "^Wing") or string.find(nm, "^Under") or string.find(nm, "^Echo") or string.find(nm, "^Case") and motion == "flap" then
			kind = "wing"
		elseif string.find(nm, "Fin%d?[LR]$") or string.find(nm, "^Hood") then
			kind = "fin"
		elseif string.find(nm, "^Tail") or nm == "TwinTail" or string.find(nm, "^Leaf$") or nm == "Fluke" or nm == "Plumes" then
			kind = "tail"
		elseif string.find(nm, "^Arm[LR]") or string.find(nm, "^Low[LR]") or string.find(nm, "^Limb") then
			kind = "arm"
		elseif string.find(nm, "^Fore[LR]") or string.find(nm, "^LowFore") or string.find(nm, "^LowF[LR]") or string.find(nm, "^LowH[LR]") then
			kind = "fore"
		elseif string.find(nm, "^Ear") or string.find(nm, "^Feel") or string.find(nm, "^Gill") or string.find(nm, "^Quill") then
			kind = "ear"
		elseif HANGS[stem] then
			kind = "hang"
		elseif TRAILS[motion] then
			kind = "trail"
		end
		if kind then
			local r: Row = { i = j.i, kind = kind, small = SMALL[kind], mane = onHead and nm == "Mane", other = (kind == "head" or kind == "neck") and string.find(nm, "[LR]$") ~= nil, side = j.side, parent = up, onHead = onHead, n = 1, x = 0, vx = 0, y = 0, vy = 0, z = 0, vz = 0, k = #rows, motion = motion, long = parts[j.i].Size.Magnitude, bones = rig.bones[j.i] }
			if up and up.kind == kind and (kind == "tail" or kind == "coil" or kind == "trunk" or kind == "neck" or kind == "trail" or kind == "hang") then
				r.n = up.n + 1
			end
			if kind == "neck" then
				neck = math.max(neck, r.n)
			elseif kind == "wing" then
				r.late = if string.find(nm, "2") or string.find(nm, "^Under") or string.find(nm, "^Fin") then 0.12 elseif string.find(nm, "^Echo2") then 0.34 elseif string.find(nm, "^Echo") then 0.2 else 0
				r.case = string.find(nm, "^Case") ~= nil
				local f = folds and folds[nm]
				if f then
					r.axis, r.angle = Vector3.new(f[1], f[2], f[3]), f[4]
				end
				for _, k in r.bones or {} do
					local g = folds and folds[nm .. "_" .. k.key]
					if g then
						k.axis, k.angle = Vector3.new(g[1], g[2], g[3]), g[4]
						r.fingers = true
					end
				end
			elseif kind == "arm" then
				-- how far it has to come down from the drawn pose to hang at its side
				local c = offs[j.i].Position - j.p
				for q, o in rig.joints do
					if o.parent == j.i and string.find(parts[o.i].Name, "Fore") then
						c = (c + 1.4 * (offs[o.i].Position - j.p)) / 2.4
					end
				end
				if c.Magnitude > 0.02 * h then
					local to = Vector3.new(0.34 * j.side, -1, -0.16).Unit
					local ax = c.Unit:Cross(to)
					if ax.Magnitude > 0.01 then
						r.axis, r.angle = ax.Unit, math.atan2(ax.Magnitude, c.Unit:Dot(to))
					end
				end
			elseif kind == "fin" then
				r.pair = tonumber(string.match(nm, "%d")) or 1
			elseif kind == "arm8" then
				local flat = (offs[j.i].Position - j.p) * Vector3.new(1, 0, 1)
				local o = if flat.Magnitude > 0.05 then flat.Unit else Vector3.new(j.side, 0, 0)
				r.about = Vector3.new(o.Z, 0, -o.X) -- a turn about it lifts the tip
			end
			table.insert(rows, r)
			by[j.i] = r
		end
	end
	for _, r in rows do
		if r.kind == "tail" or r.kind == "coil" or r.kind == "trunk" then -- how many pieces its chain has
			local top = r
			while top.parent and top.parent.kind == r.kind do
				top = top.parent
			end
			top.many = math.max(top.many or 1, r.n)
			r.top = top
		end
	end
	B = { P = P, rows = rows, gait = gait, h = h, neck = neck, turn = {} :: { [number]: CFrame }, R = Random.new(seed), t = seed % 7, tick = 0,
		lookY = 0, lookP = 0, toY = 0, toP = 0, goY = 0, goP = 0, lookAt = 0, headY = 0, vHeadY = 0, headX = 0, vHeadX = 0, goZ = 0, headZ = 0, vHeadZ = 0, neckY = 0, vNeckY = 0, wasBx = 0, wasBz = 0, wasBy = 0, wx = 0, wy = 0, wz = 0,
		fold = if gait.home == "ground" or gait.home == "both" or gait.home == "air" then P.Wing.fold else 0, vFold = 0, ruffle = -1, ruffleAt = 3 + seed % 5, flick = -1, flickAt = 1 + seed % 3, ear = 1, snap = -1, snapAt = 4 + seed % 6, held = 0 }
	return B
end

-- a limp part with joints inside: what its root does runs down it, later and wider towards its end
local function limp(r: Row, dt: number, far: number, x: number, y: number)
	local e = 1 - math.exp(-dt * 11 * far)
	for m, k in r.bones do
		k.x, k.y = (k.x or 0) + (x - (k.x or 0)) * e, (k.y or 0) + (y - (k.y or 0)) * e
		x, y = k.x, k.y
		bend(k, CFrame.fromEulerAnglesYXZ(clamp((0.45 + 0.15 * m) * x, -0.6, 0.6), clamp((0.45 + 0.2 * m) * y, -0.75, 0.75), 0))
	end
end

function M.Step(B: any, dt: number, now: number, how: any): { [number]: CFrame }
	local a, P, H, out = B.gait, B.P, B.h, B.turn
	dt = clamp(dt, 1e-3, 0.15)
	B.t += dt
	local whole, brisk = math.min(dt, 0.05), dt < 1 / 45
	dt = whole
	B.tick = 1 - B.tick
	local t, R = B.t, B.R
	local w, v, air = a.w * (1 - a.air), a.v, a.air
	local calm, near = a.calm, not how.far -- from afar nobody sees a tail bend
	-- how the body turns now
	local e = math.min(1, dt * 20)
	B.wx += ((a.bx - B.wasBx) / dt - B.wx) * e
	B.wz += ((a.bz - B.wasBz) / dt - B.wz) * e
	B.wy += (a.turn + (a.by - B.wasBy) / dt - B.wy) * e
	B.wasBx, B.wasBy, B.wasBz = a.bx, a.by, a.bz
	local wx, wy, wz, jolt, acc = clamp(B.wx, -4, 4), clamp(B.wy, -6, 6), clamp(B.wz, -4, 4), a.jolt, a.acc

	-- where it looks: ahead into a turn; standing, now here, now there
	local tame = how.tame == true
	B.lookAt -= dt
	if B.lookAt <= 0 then
		local quiet = w > 0.3 or air > 0.5
		B.lookAt = (if quiet then 1.6 else 1.1) + 3.4 * R:NextNumber() * (8 / P.LookW) ^ 0.5
		B.goY, B.goP = rad(P.Look) * (if quiet then 0.3 else 1) * (2 * R:NextNumber() - 1), rad(0.3 * P.Look) * (if quiet then 0.3 else 1) * (2 * R:NextNumber() - 0.9)
		if R:NextNumber() < 0.3 then
			B.goY, B.goP = 0, 0
		end
		if a.look then -- it looks at somebody: the next small turn of its head comes sooner
			B.lookAt = 0.5 + 1.3 * R:NextNumber()
			B.goZ = rad(11) * (2 * R:NextNumber() - 1)
		end
	end
	local toY, toP = B.goY, B.goP
	if a.look then
		-- (2027-01-01, owner: "our pets being extremely rigid": a head held on one point stood as still as a statue's. It keeps to him, by a little here and a little there, and tilts)
		toY, toP = clamp(a.lookY + clamp(0.4 * B.goY, -0.2, 0.2), -0.87, 0.87), clamp(a.lookP + clamp(0.5 * B.goP, -0.13, 0.13), -0.61, 0.61)
	elseif tame or calm then
		toY, toP = 0, 0
	end
	toY += clamp(0.34 * a.turn, -0.62, 0.62) * (1 - 0.3 * air)
	B.toY, B.toP = toY, toP -- its eyes are there first (Pets/PetEyes)
	B.headY, B.vHeadY = spring(B.headY, B.vHeadY, toY, P.LookW, 0.72, dt)
	B.headX, B.vHeadX = spring(B.headX, B.vHeadX, toP, P.LookW, 0.8, dt)
	B.neckY, B.vNeckY = spring(B.neckY, B.vNeckY, toY, 0.62 * P.LookW, 0.8, dt)
	B.headZ, B.vHeadZ = spring(B.headZ, B.vHeadZ, if a.look and not tame then B.goZ else 0, 0.6 * P.LookW, 0.8, dt)
	-- the head's own beat in the walk: it dips with the forelegs; a bird's stays where it is, then darts after the body
	local front, ph2 = 0, (2 * a.ph) % 1
	for _, l in a.limbs do
		front += if l.front or #a.limbs == 2 then l.m else 0
	end
	local nod = -rad(P.Nod) * (front - 0.6) * w
	local held = 0
	if P.Hold > 0 and #a.limbs == 2 and not a.g.hop then
		held = (if ph2 < 0.62 then ph2 / 0.62 - 0.5 else 0.5 - smooth((ph2 - 0.62) / 0.38)) * P.Hold * H * w
	end
	local carry = rad(P.Carry) * (0.35 + 0.65 * w) * (1 - air) - (if air > 0.5 then rad(4) else 0) + 0.2 * (a.perkW or 0)
	local level = P.Level
	local share = if B.neck > 0 then 0.5 / B.neck else 0

	-- small acts of a creature that stands: an ear flicks, the teeth snap, the wings are shaken into place
	B.flickAt -= dt
	if B.flickAt <= 0 then
		B.flick, B.flickAt, B.ear = 0, 1.4 + 4 * R:NextNumber(), if R:NextNumber() < 0.5 then 1 else -1
	end
	B.snapAt -= dt
	if B.snapAt <= 0 then
		B.snap, B.snapAt = 0, 7 + 9 * R:NextNumber()
	end
	B.ruffleAt -= dt
	if B.ruffleAt <= 0 then
		B.ruffle, B.ruffleAt = 0, 6 + 9 * R:NextNumber()
	end
	B.flick = if B.flick >= 0 and B.flick < 1 then B.flick + dt / 0.32 else -1
	B.snap = if B.snap >= 0 and B.snap < 1 then B.snap + dt / 0.5 else -1
	B.ruffle = if B.ruffle >= 0 and B.ruffle < 1 then B.ruffle + dt / 0.75 else -1
	-- the wings: closed on the ground, thrown up and open before it rises
	local W = P.Wing
	local shut = if air > 0.02 or how.open or a.home == "hover" then 0 else W.fold
	B.fold, B.vFold = spring(B.fold, B.vFold, shut, if shut < B.fold then 11 else 6.5, if shut < B.fold then 0.55 else 0.8, dt)
	local windup = if air > 0.02 and air < 0.75 and a.home ~= "hover" then sin(math.pi * clamp(air / 0.75, 0, 1)) else 0
	local T, breath = P.Tail, sin(t * 1.9 / sqrt(math.max(0.6, H / 6)))
	local far = 1 / sqrt(math.max(0.5, H / 8)) -- what is large swings slower

	for _, r in B.rows do
		if r.small and (how.far or brisk and (r.k + B.tick) % 2 == 0) then
			continue -- it stays as it was; from near a small part moves in every other picture
		end
		dt = if r.small and brisk then 2 * whole else whole
		local kind, side = r.kind, r.side
		if kind == "head" or kind == "neck" then
			local s, y = 0, 0
			if kind == "head" then
				s, y = if r.parent and r.parent.kind == "neck" then 0.5 else 1, B.headY
			else
				s, y = share, B.neckY
			end
			if r.onHead then
				continue
			end
			local x = s * (-a.bx * level + nod + carry + (if tame then 0 else B.headX) - 0.06 * jolt * (1 - air))
			local wave = 0
			if #a.limbs == 0 and kind == "neck" then
				wave = 0.5 * rad(P.Swim.body) * sin(a.stroke + 0.9 * r.n)
			elseif kind == "neck" and not calm then
				wave = rad(1.2) * sin(0.8 * t * far - 0.9 * r.n)
			end
			local aside = 0
			if r.other then -- side heads (a hydra, Cerberus) look each for itself
				aside = rad(7) * sin(0.7 * t * far + 2.1 * r.k)
				x += rad(4) * sin(0.9 * t * far + 1.3 * r.k)
			end
			local cf = CFrame.fromEulerAnglesYXZ(x, s * y + wave + aside, s * (-a.bz * level + 0.25 * (a.nuzW or 0) + B.headZ) + 0.16 * s * y)
			if kind == "head" and held ~= 0 then
				cf += Vector3.new(0, 0, held)
			end
			out[r.i] = cf
		elseif kind == "body" then
			local c = CFrame.new(0, 0.004 * H * breath, 0)
			if #a.limbs == 0 and r.k > 0 then -- the second body of a long one
				c = if P.Swim.tall > 0 then XYZ(rad(P.Swim.body) * sin(a.stroke - 1.1), 0, 0) else XYZ(0, 1.3 * rad(P.Swim.body) * sin(a.stroke - 0.9), 0)
			end
			for m, k in near and r.bones or NONE do -- the wave runs back through it and grows; a turn bends it
				local x = rad(P.Swim.body) * (0.45 + 0.55 * v) * (0.9 + 0.35 * m) * sin(a.stroke - 0.55 * m - (if r.k > 0 then 2 else 0))
				bend(k, if P.Swim.tall > 0 then XYZ(-x, clamp(-0.07 * wy, -0.16, 0.16), 0) else XYZ(0, x + clamp(-0.09 * wy, -0.2, 0.2), 0))
			end
			out[r.i] = c
		elseif kind == "jaw" then
			-- the mouths are drawn open: it breathes through it, and now and then the teeth meet
			local x = rad(1.6) * breath + rad(5) * math.max(w * v, 0) * (0.5 + 0.5 * sin(t * 7 * far)) - 0.05 * clamp(jolt, -1, 1)
			if B.snap >= 0 and not tame then
				x += rad(13) * sin(math.pi * math.min(1, 1.6 * B.snap)) ^ 2
			end
			out[r.i] = XYZ(if tame then 0.3 * x else x, 0, 0)
		elseif kind == "tail" then
			-- carried by the first piece, swung by all; it stays behind a turn and a rise, one piece after the other
			local many, n = r.top.many, r.n
			local y, x
			if #a.limbs == 0 and a.home ~= "ground" then
				local much = rad(P.Swim.tail) * (0.45 + 0.55 * v) * (0.7 + 0.6 * n / many) / sqrt(many)
				local wave = much * sin(a.stroke - 1.1 * n - 0.6)
				if P.Swim.tall > 0 then
					y, x = 0, -wave
				else
					y, x = wave, 0
				end
			else
				local go = T.sway * w * sin(PI2 * a.ph + 0.6 - 0.8 * n)
				local rest = T.idle * (1 - w) * (1 - air) * sin(PI2 * T.hz * far * t - 0.8 * n) * (0.65 + 0.35 * sin(0.37 * t + r.k))
				y = rad(go + rest) * (if many > 1 then 1.25 / sqrt(many) else 1)
				x = -rad(T.stand + (T.walk - T.stand) * w) * (if n == 1 then 0.6 else 0.4 / math.max(1, many - 1)) + air * rad(3)
			end
			if tame then
				y *= 0.5
			end
			local late = T.lag * (0.75 + 0.5 * n / many)
			local ws = 9 * far / (0.75 + 0.35 * n)
			r.y, r.vy = spring(r.y, r.vy, y - late * wy, ws, 0.45, dt)
			r.x, r.vx = spring(r.x, r.vx, x + clamp(0.5 * late * jolt, -0.35, 0.35) - 0.6 * late * wx - 0.12 * acc, ws, 0.45, dt)
			r.z, r.vz = spring(r.z, r.vz, -late * wz - 0.5 * a.bz, ws, 0.5, dt)
			local own = 1
			if r.bones then -- it bends all along: each joint inside comes a little after the one before
				own = 0.55
				if near then
					limp(r, dt, far, r.x, r.y)
				end
			end
			out[r.i] = CFrame.fromEulerAnglesYXZ(own * clamp(r.x, -0.7, 0.7), own * clamp(r.y, -0.9, 0.9), clamp(r.z, -0.4, 0.4))
		elseif kind == "coil" then
			local go = rad(6 + 7 * math.max(w, 0.2 * math.abs(a.turn)))
			r.y, r.vy = spring(r.y, r.vy, go * sin((if w > 0.02 then PI2 * a.ph * 1 else 0) + 1.7 * far * t - 1.05 * r.n) - 0.05 * wy, 9, 0.6, dt)
			out[r.i] = XYZ(0, r.y, 0)
		elseif kind == "trunk" then
			local curl = rad(16) * smooth((sin(0.5 * t + r.k) - 0.75) * 4)
			r.x, r.vx = spring(r.x, r.vx, rad(3) * sin(1.1 * t * far - 0.8 * r.n) + curl - 0.1 * wx - 0.05 * jolt - 0.1 * acc, 7 * far, 0.35, dt)
			r.z, r.vz = spring(r.z, r.vz, rad(5) * sin(0.8 * t * far - 0.7 * r.n) + 0.14 * wz - a.bz / 3 + rad(5) * w * sin(PI2 * a.ph - 0.7 * r.n), 7 * far, 0.35, dt)
			out[r.i] = XYZ(r.x, 0, r.z)
		elseif kind == "wing" then
			local f = clamp(B.fold, -0.12, 1.05)
			local late = r.late
			local flap, vel = a.flap, a.flapV
			local b = (a.beat - late) % 1
			if late > 0 and air > 0 then
				flap = height(b)
				vel = if b < 0.38 then -1.3 * sin(math.pi * b / 0.38) else 0.8 * sin(math.pi * (b - 0.38) / 0.62)
			end
			local beat, twist = 0, 0
			local up = math.min(1, 4 * air) -- the beat grows and dies away as it rises and lands
			local open = 1 - clamp(f, 0, 1)
			if air > 0 then
				beat = (if flap > 0 then W.up * flap else W.down * flap) * a.power * up + 6 * (1 - a.power) * up
				beat += clamp(-9 * side * a.turn, -14, 14) * (1 - 0.5 * a.power) * up -- into a turn: the inner wing low, the outer one high
				twist = W.twist * vel * a.power * up
			end
			beat += (W.raise or 0) * air + 38 * windup * (if a.home == "hover" then 0 else 1)
			-- on the ground the closed wing gives with every step, and is shaken into place now and then
			local shake = if B.ruffle >= 0 and air < 0.1 then sin(math.pi * B.ruffle) * sin(PI2 * 4.5 * B.ruffle) else 0
			r.z, r.vz = spring(r.z, r.vz, clamp(-0.05 * jolt, -0.12, 0.12) - 0.05 * side * wz + 0.012 * breath * (1 - air), 12 * far, 0.35, dt)
			local lift = rad(beat) * open + r.z + rad(7) * shake * (if side > 0 then 1 else -1) ^ 2
			if a.film and open > 0 and air < 1 then -- spread while it stands: they rise and sink with its breath, and are stretched now and then
				lift += rad(5 * sin(1.5 * t * far - 3 * late) + 9 * shake * shake + 7 * math.max(0, sin(0.47 * t + 1)) ^ 6) * open * (1 - air)
			end
			local cf = XYZ(rad(twist) * open, 0, side * lift)
			if r.angle then
				cf = CFrame.fromAxisAngle(r.axis, r.angle * (if r.fingers then clamp(1.4 * f - 0.4, -0.1, 1.05) else f)) * cf
			end
			out[r.i] = cf
			-- (closed and quiet, its joints stay as they are)
			local quiet = air <= 0 and shut > 0 and not a.film and math.abs(B.fold - shut) < 0.01 and math.abs(B.vFold) < 0.03
			if r.bones and not (quiet and r.quiet) then
				r.quiet = quiet
				-- the beat runs out along the wing: each joint does what the one before it did a moment ago, so the tip comes last and bends most.
				-- A wing with fingers draws in on its way up; to close, the fingers go first, then elbow and wrist, the shoulder last
				local rise = if air > 0 and b > 0.38 then sin(math.pi * (b - 0.38) / 0.62) ^ 2 * a.power * up * open else 0
				local inner = clamp(0.5 * side * a.turn, 0, 0.25) * open * air -- the inner wing of a turn is drawn in a little
				local glide = (1 - a.power) * air
				local h0, h1, h2 = flap, height(b - 0.075), height(b - 0.15)
				local a0, a1, a2 = (if h0 > 0 then W.up else W.down) * h0, (if h1 > 0 then W.up else W.down) * h1, (if h2 > 0 then W.up else W.down) * h2
				local much = 1.1 * a.power * air
				local mid = rad(much * (a1 - a0) + 5 * glide) * open + 0.7 * r.z
				local tip = rad(much * (a2 - a1) - 9 * glide + 1.6 * glide * sin(2.1 * t * far)) * open + 1.3 * r.z
				for _, k in r.bones do
					local q = if k.key == "In" then IDENT else XYZ(0, 0, side * (if k.up then tip else mid))
					if k.angle then
						local g = if k.up then clamp(1.4 * f, -0.08, 1.02) + 0.2 * rise else clamp(1.4 * f - 0.16, -0.08, 1.02) + 0.3 * rise
						q = CFrame.fromAxisAngle(k.axis, k.angle * math.min(g + inner, 1.02)) * q
					end
					bend(k, q)
				end
			end
		elseif kind == "fin" then
			local s = a.stroke + (if side > 0 then 0 else 0.25) + 1.4 * r.pair -- both sides nearly together, a second pair after the first
			local much = rad(if #a.limbs == 0 then P.Swim.fin else 6) * (0.6 + 0.4 * v)
			r.z, r.vz = spring(r.z, r.vz, much * sin(s) - 0.12 * side * wz - 0.06 * jolt, 9 * far, 0.5, dt)
			for m, k in near and r.bones or NONE do
				bend(k, XYZ(0, 0, side * (0.8 + 0.35 * m) * much * sin(s - 0.75 * m)))
			end
			out[r.i] = XYZ(0.6 * much * cos(s) - 0.1 * wx, -0.12 * side * math.abs(clamp(wy, -1.5, 1.5)) * (if side * wy > 0 then 1 else -0.4), side * r.z)
		elseif kind == "arm" or kind == "fore" then
			local A = P.Arm
			-- against the leg of its side
			local swing = 0
			for _, l in a.limbs do
				if #a.limbs == 2 and l.side == side then
					swing = -(l.fz - l.tz + (l.wz - l.fz)) / math.max(0.3, a.L) * 1.6
				end
			end
			if #a.limbs ~= 2 then
				swing = 0.8 * sin(PI2 * a.ph + (if side > 0 then 0 else math.pi)) * w
			end
			swing = clamp(swing, -1, 1) * (if w > 0.02 then 1 else 0)
			if kind == "arm" then
				r.x, r.vx = spring(r.x, r.vx, rad(A.swing) * swing - 0.12 * acc - 0.06 * wx, 10 * far, 0.55, dt)
				r.z, r.vz = spring(r.z, r.vz, -0.08 * side * wz - 0.05 * jolt + rad(1.6) * breath, 9 * far, 0.45, dt)
				local cf = XYZ(r.x, 0, side * r.z)
				if r.angle and A.down > 0 then
					B.held += (w - B.held) * math.min(1, dt * 2)
					cf *= CFrame.fromAxisAngle(r.axis, r.angle * A.down * (0.25 + 0.75 * B.held) * (1 - 0.6 * air))
				end
				out[r.i] = cf
			else
				r.x, r.vx = spring(r.x, r.vx, rad(A.bend) * (0.5 * w + math.max(0, swing)) + rad(2.5) * sin(0.9 * t * far + side) - 0.1 * jolt, 8 * far, 0.42, dt)
				out[r.i] = XYZ(r.x, 0, 0)
			end
		elseif kind == "arm8" then -- a tentacle lifts and curls in its turn, and trails
			local s = 1.5 * a.stroke / 1 + 0.8 * r.k
			r.x, r.vx = spring(r.x, r.vx, rad(P.Swim.tail) * 0.8 * sin(a.stroke + 0.8 * r.k) + 0.1 * jolt, 7 * far, 0.5, dt)
			r.y, r.vy = spring(r.y, r.vy, rad(7) * sin(0.6 * s) - 0.14 * wy, 6 * far, 0.45, dt)
			for m, k in near and r.bones or NONE do -- the curl runs out to its end
				bend(k, CFrame.fromAxisAngle(r.about, rad(P.Swim.tail) * (0.75 + 0.3 * m) * sin(a.stroke + 0.8 * r.k - 1.05 * m)) * XYZ(-0.12 * v, 0.6 * r.y, 0))
			end
			out[r.i] = CFrame.fromAxisAngle(r.about, r.x) * XYZ(-0.25 * v + 0.12 * acc, r.y, 0)
		elseif kind == "ear" then
			-- laid back with speed, behind the head's turns, and one flicks
			local flick = if B.flick >= 0 and side == B.ear then sin(math.pi * B.flick) * rad(20) else 0
			local hy = B.vHeadY
			r.x, r.vx = spring(r.x, r.vx, -rad(8) * v * math.max(w, air) - 0.06 * jolt - 0.05 * (wx + B.vHeadX), 15 * far, 0.32, dt)
			r.z, r.vz = spring(r.z, r.vz, flick + 0.05 * side * clamp(hy + wy, -5, 5), 15 * far, 0.32, dt)
			out[r.i] = XYZ(r.x, 0, side * r.z)
		elseif kind == "hang" then -- it stays upright while its host leans, and swings on
			local tx, tz = -a.bx - 0.32 * acc - 0.1 * wx - 0.03 * jolt, -a.bz + 0.13 * clamp(wy, -3, 3) - 0.08 * wz
			if r.onHead then
				tx, tz = -0.6 * B.headX - 0.3 * acc - 0.06 * B.vHeadX - 0.05 * jolt, 0.16 * clamp(wy + B.vHeadY, -4, 4) - 0.5 * a.bz
			end
			local ws = clamp(7 / sqrt(math.max(0.3, r.long / 2)), 3.2, 9)
			r.x, r.vx = spring(r.x, r.vx, tx + rad(2) * sin(1.1 * t + r.k), ws, 0.12, dt)
			r.z, r.vz = spring(r.z, r.vz, tz, ws, 0.12, dt)
			out[r.i] = XYZ(clamp(r.x, -0.9, 0.9), 0, clamp(r.z, -0.9, 0.9))
		else -- trail: hair, cloth, leaves, crests: a flutter, and it comes after its host
			local host, hostX = if r.onHead then wy + B.vHeadY else wy, if r.onHead then wx + B.vHeadX else wx
			local free = if r.motion == "stream" then 1 elseif r.motion == "ruffle" then 0.45 else 0.7
			local wind = 0.35 + 0.9 * math.max(v * w, v * air)
			r.y, r.vy = spring(r.y, r.vy, rad(5) * free * wind * sin(2.6 * t * far - 0.9 * r.n + r.k) - 0.13 * free * clamp(host, -4, 4), 8 * far, 0.32, dt)
			r.x, r.vx = spring(r.x, r.vx, rad(4) * free * wind * sin(3.3 * t * far - 0.9 * r.n + 2 * r.k) - (if r.motion == "stream" then rad(16) * v * math.max(w, air) else 0) - 0.1 * free * clamp(hostX, -4, 4) + 0.07 * free * jolt + 0.1 * free * acc, 8 * far, 0.32, dt)
			if r.bones then
				limp(r, dt, far, 1.2 * r.x, 1.4 * r.y)
			end
			if r.mane then -- it grows on the neck as well: it goes only half the head's way, or one looks into it from behind
				out[r.i] = CFrame.fromEulerAnglesYXZ(clamp(r.x, -0.3, 0.3) - 0.55 * (B.headX + carry), clamp(r.y, -0.3, 0.3) - 0.45 * B.headY, 0)
			else
				out[r.i] = XYZ(clamp(r.x, -0.6, 0.6), clamp(r.y, -0.6, 0.6), -0.3 * free * a.bz)
			end
		end
	end
	return out
end

return M
