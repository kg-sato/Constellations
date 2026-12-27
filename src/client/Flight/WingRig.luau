--!strict
-- WingRig (client): moves a folding wing (tools/art/fold_wings.py: one skinned mesh a side, the way it folds in the model's attribute
-- "Skeleton"). One driver for worn wings (Flight/WingMotion), the shop's pictures, the films and the doubles. It only turns bones, so it works
-- on a character, on anchored parts and in a viewport alike; the shoulder's Motor6D stays where it is. Old pairs have no Skeleton: Is() says so.
--   WingRig.Is(model) -> boolean
--   WingRig.Of(model) -> R?                    the rig of a model (kept while the model lives)
--   WingRig.Step(R, I, dt, now, full) -> beat  one frame; true at the start of a downstroke. I = what he does, all optional but Mode:
--     Mode     hub charge launch fly flare freefall ride hover lie shake train hop idle still hand
--     Go, Half   share of a run, of a walk     Air 0..1, Vy   off the ground, studs/s
--     Legs     -1..1 the stride     Lag   how far a turn has left the wings behind (rad)     Proud 0..1   Jump, Blow, Snap   when (os.clock)
--     Bank -1..1, Climb -1..1, Fast 0..1, Power 0..1.6 (launch pad)     Hang   a turn laid over the shoulders     Calm   Reduced Motion
--     Clear, Tip   how high his back is over the ground (studs), how far it leans forward (sine)
--     Left, Right   a film's own bend on top { shut, flap, lift } (WingRig.Bend); in "hand" they are the whole posture
--   WingRig.Hold(R)                            in every frame without a Step
--   WingRig.Bend(fi, si, fo, so, whole) -> { shut, flap, lift }     the old rig's four angles (inner flap, sweep, outer flap, sweep) as that
--   WingRig.Pose(model, now, mode, l?, r?)     for a pair nobody wears: every frame
--   WingRig.Hang(part, at) -> host, at         where something that sits at `at` of a wing at rest has to hang to move with it: its nearest bone
--   WingRig.Copy(copy, of)                     a loose copy of a wing's part takes the pose the real one has now, at whatever Size the copy has (first call: before its size is changed)
--   WingRig.Span(model) -> { Wide, Low, High }?     the spread wings' size, studs round the Root (the parts' own boxes are the half open ones')
--   WingRig.Picture(model) -> the same as in a shop's picture (mode "picture")
--   R.f, R.w, R.bob                            the beat for the body pose (as WingMotion.BeatOf)
-- How it moves, in this order: the posture of what he does (WingStyles.Poses), which each joint takes up a little after the one before it (out:
-- shoulder, arm, elbow, wrist, fingers; in: the other way round) on a spring of its own weight; the beat of the pair's own style on top; whole
-- moves (take-off, a jump's beat, a hard blow) in their place; the small acts, the weight of his steps; and last the physics: the fingers stay
-- behind the hand, the air pushes the skin out, a turn drops and shuts the lower wing.
local HttpService = game:GetService("HttpService")
local Styles = require(script.Parent:WaitForChild("WingStyles") :: ModuleScript) :: any

local M = {}

local FLAP, SWEEP, PITCH, ARM, ELBOW, WRIST, FAN, ELIFT, WLIFT, FLIFT, TWIST, SHOULDER = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12
local N = 12
local JOINT: { [string]: number } = { Arm = ARM, Elbow = ELBOW, Wrist = WRIST, Fan = FAN, Web = FAN, Hem = ARM }
-- each channel's spring: how stiff (rad/s), how soon quiet; and how much later than the first joint it starts, opening and shutting (seconds)
local W = { 13, 11, 11, 13, 11, 10, 9, 12, 10, 9, 10, 13 }
local Z = { 0.62, 0.75, 0.75, 0.72, 0.62, 0.58, 0.55, 0.6, 0.5, 0.45, 0.6, 0.8 }
local OPEN = { 0, 0, 0, 0.03, 0.09, 0.16, 0.2, 0.05, 0.1, 0.15, 0.1, 0 }
local SHUT = { 0.12, 0.12, 0.1, 0.2, 0.13, 0.06, 0, 0, 0, 0, 0, 0.18 }
local SHARE = { { 1 }, { 0.42, 0.58 }, { 0.24, 0.34, 0.42 }, { 0.14, 0.22, 0.29, 0.35 } } -- how much of a finger's bend each link takes
local HEM = 0.15 -- how much of the shoulder's turn the skin's edge at the body follows
local LEAN = 55 -- degrees he lies forward in the air: a flap goes round the line of flight
local AIR: { [string]: boolean } = { launch = true, fly = true, flare = true, freefall = true, hover = true, train = true }
local CLEAR = 3.4 -- studs from the Root down to where the lowest claw may hang (his soles are at 3.65)

-------------------------------------------------------------------------------------------------- curves
-- a table of rows { time, values ... } as a smooth curve through all of them; round = it closes on itself
type Curve = { t: { number }, y: { { number } }, m: { { number } }, n: number, k: number, round: boolean }
local curves: { [any]: Curve } = {}
local function curveOf(rows: { { number } }, round: boolean): Curve
	local have = curves[rows]
	if have then
		return have
	end
	local n, k = #rows, #rows[1] - 1
	local c: Curve = { t = table.create(n), y = table.create(n), m = table.create(n), n = n, k = k, round = round }
	for i, row in rows do
		c.t[i] = row[1]
		local y = table.create(k, 0)
		for j = 1, k do
			y[j] = row[j + 1]
		end
		c.y[i] = y
	end
	for i = 1, n do
		local a, b = if i > 1 then i - 1 elseif round then n else 1, if i < n then i + 1 elseif round then 1 else n
		local ta = if i > 1 or not round then c.t[a] else c.t[a] - 1
		local tb = if i < n or not round then c.t[b] else c.t[b] + 1
		local m = table.create(k, 0)
		for j = 1, k do
			m[j] = if not round and (i == 1 or i == n) then 0 else (c.y[b][j] - c.y[a][j]) / math.max(tb - ta, 1e-6)
		end
		c.m[i] = m
	end
	curves[rows] = c
	return c
end

local function sample(c: Curve, u: number, out: { number })
	if c.round then
		u %= 1
	end
	local i = 1
	while i < c.n and u >= c.t[i + 1] do
		i += 1
	end
	if not c.round and (i == c.n or u <= c.t[1]) then
		local y = c.y[if u <= c.t[1] then 1 else c.n]
		for j = 1, c.k do
			out[j] = y[j]
		end
		return
	end
	local j2 = if i < c.n then i + 1 else 1
	local t0, t1 = c.t[i], if i < c.n then c.t[j2] else c.t[1] + 1
	local h = t1 - t0
	local x = (u - t0) / h
	local x2, x3 = x * x, x * x * x
	local a, b, d, e = 2 * x3 - 3 * x2 + 1, (x3 - 2 * x2 + x) * h, 3 * x2 - 2 * x3, (x3 - x2) * h
	local y0, y1, m0, m1 = c.y[i], c.y[j2], c.m[i], c.m[j2]
	for j = 1, c.k do
		out[j] = a * y0[j] + b * m0[j] + d * y1[j] + e * m1[j]
	end
end

local function ease(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function toward(x: number, goal: number, tau: number, dt: number): number
	return goal + (x - goal) * math.exp(-dt / tau)
end
-- a damped spring (w rad/s, damping z < 1) after dt seconds, exact for any dt
local function spring(x: number, v: number, goal: number, w: number, z: number, dt: number): (number, number)
	local d, n = x - goal, w * math.sqrt(1 - z * z)
	local e, c, s = math.exp(-z * w * dt), math.cos(n * dt), math.sin(n * dt) / n
	return goal + e * (d * c + (v + z * w * d) * s), e * (v * c - (z * w * v + w * w * d) * s)
end

-------------------------------------------------------------------------------------------------- binding
type Row = { b: Bone, more: { Bone }, r0: CFrame, inv: CFrame, rest: CFrame, up: number, root: boolean, hem: boolean, edge: boolean, web: boolean, ch: number, s: { number }, t: { number }, slide: Vector3, order: number,
	soft: number, link: number, links: number, share: number, chain: any, a: number, c: number, e: number, z: number, s0: Vector3, len: number, along: number, low: Vector3?, cf: CFrame }
type Wing = { side: number, k: any, n: number, x: { number }, rows: { Row }, elbow: boolean, wrist: boolean, chains: { any }, spin: number, seen: number, turn: number, belly: number, vb: number }

local rigs: { [Model]: any } = setmetatable({}, { __mode = "k" }) :: any
local skeletons: { [string]: any } = {}

function M.Is(model: Instance?): boolean
	return model ~= nil and type(model:GetAttribute("Skeleton")) == "string"
end

local function newRig(model: Model): any
	local text = model:GetAttribute("Skeleton") :: string
	local sk = skeletons[text]
	if not sk then
		sk = HttpService:JSONDecode(text)
		sk.Way = Styles.Vary(Styles.Styles[sk.Style] or Styles.Styles.dragon, sk.Tune or {})
		skeletons[text] = sk
	end
	local R: any = { model = model, sk = sk, sides = {}, mode = "", at = 0, born = true, lean = 0, phase = 0, w = 0, sets = 0, beats = 0, glide = 0, f = 0, bob = 0, act = nil, actAt = 0, lastAct = 0, lead = 1, stand = 0,
		s1 = 0, s2 = 0, s3 = 0, reach = 0.2, breath = 0, move = nil, moveAt = -10, jump = -10, blow = -10, vy = 0, scale = 0, need = 0, guard = 0, tail = 0, down = 1, fast = 0 }
	for side = -1, 1, 2 do
		local name = if side < 0 then "WingL" else "WingR"
		local part = model:FindFirstChild(name, true) :: BasePart?
		local still = part and part:FindFirstChild(name .. "_0_1") :: Bone?
		if part and still then
			-- the lit pieces hang on the same bones. Joined to the wing they find them by name; standing loose (a shop, a film) they need a set of their own
			local lit = {}
			for _, g in model:GetDescendants() do
				if g:IsA("MeshPart") and g:GetAttribute("JointParent") == name then
					if g.Anchored and not g:FindFirstChild(still.Name) then
						local copy = still:Clone()
						copy.CFrame = g.CFrame:ToObjectSpace(part.CFrame) * still.CFrame
						copy.Parent = g
					end
					if g:FindFirstChild(still.Name) then
						table.insert(lit, g)
					end
				end
			end
			local S = { side = side, x = table.clone(Styles.Poses.Stand), v = table.create(N, 0), goal = table.clone(Styles.Poses.Stand), wait = table.create(N, 0), swing = 0, wings = {} }
			local wing: { [string]: Wing }, at: { [string]: number }, chains: { [string]: any } = {}, {}, {}
			for _, k in sk.Wings do
				local w: Wing = { side = side, k = k, n = #S.wings, x = table.clone(Styles.Poses.Stand), rows = {}, elbow = false, wrist = false, chains = {}, spin = 0, seen = 0, turn = 0, belly = 0, vb = 0 }
				wing[k.Id] = w
				table.insert(S.wings, w)
			end
			for _, d in sk.Bones do
				local b = part:FindFirstChild(name .. "_" .. d.Name, true) :: Bone?
				local w = wing[d.Wing]
				if b and w then
					local rel, q = b.CFrame.Rotation, b.Parent :: any
					while q and q:IsA("Bone") do
						rel = q.CFrame.Rotation * rel
						q = q.Parent
					end
					local stem = string.gsub(d.Name, "_%d+$", "")
					local chain = chains[stem]
					if not chain then
						chain = { b = 0, v = 0, w = 1, soft = d.Soft, on = d.Ch == "Fan" }
						chains[stem] = chain
						table.insert(w.chains, chain)
					end
					chain.w = 1.15 - 0.35 * d.Along
					local more = {}
					for _, g in lit do
						local own = g:FindFirstChild(b.Name, true)
						if own and own:IsA("Bone") then
							table.insert(more, own)
						end
					end
					w.elbow, w.wrist = w.elbow or d.Ch == "Elbow", w.wrist or d.Ch == "Wrist"
					table.insert(w.rows, { b = b, more = more, r0 = rel, inv = rel:Inverse(), rest = b.CFrame, up = if d.Parent then at[d.Parent] else 0, root = d.Parent == nil and d.Ch ~= "Hem", hem = d.Ch == "Hem" and d.Parent == nil, edge = d.Ch == "Hem",
						web = d.Ch == "Web", ch = JOINT[d.Ch] or FAN, s = d.Spread, t = d.Tuck, slide = Vector3.new(d.Slide[1] * side, d.Slide[2], d.Slide[3]), order = d.Order, soft = d.Soft, link = d.Link, links = d.Links,
						share = (SHARE[d.Links] or SHARE[4])[d.Link] or 0.3, chain = chain, a = 0, c = 0, e = 0, z = 0, s0 = Vector3.zero, len = d.Len, along = d.Along, low = if d.Low then Vector3.new(d.Low[1], d.Low[2], d.Low[3]) else nil, cf = CFrame.identity } :: Row)
					at[d.Name] = #w.rows
				end
			end
			table.insert(R.sides, S)
		end
	end
	if #R.sides == 0 then
		return nil
	end
	rigs[model] = R
	return R
end

function M.Of(model: Model): any
	return rigs[model] or (if M.Is(model) then newRig(model) else nil)
end

-- a bone's turn at a share folded: 0 spread, 0.5 as drawn, 1 tucked; one smooth curve through the three
local function fold(r: Row, p: number): (number, number, number)
	local a, b = (1 - 2 * p) * (1 - p), p * (2 * p - 1)
	return r.s[1] * a + r.t[1] * b, r.s[2] * a + r.t[2] * b, r.s[3] * a + r.t[3] * b
end

-- a whole wing's turn at its shoulder, lean = how far he lies forward (rad)
local function shoulder(side: number, flap: number, sweep: number, pitch: number, lean: number): CFrame
	local s, c = math.sin(lean), math.cos(lean)
	return CFrame.fromAxisAngle(Vector3.new(0, -s, c), side * math.rad(flap)) * CFrame.fromAxisAngle(Vector3.new(0, c, s), -side * math.rad(sweep)) * CFrame.Angles(math.rad(pitch), 0, 0)
end

-- big wings (Wing Size) on a small body: the tucked ones are carried higher, so that no claw reaches the ground. What a share g of it does to the
-- arm, the elbow and the lean away from his legs; over 1 they only lean further
local BIG = { 0, 0, -34, 0.3 }
local function lifted(g: number, big: { number }?): (number, number, number, number, number, number)
	local k, more, b = math.min(g, 1), math.max(0, g - 1), big or BIG -- (Big: tools/fold_check.py `larger`, what this wing needs at the largest Wing Size)
	return 0.62 * k, 0.1 * k, 6 * k * (1 - more) - b[3] * more, b[1] * more, b[2] * more, b[4] * more
end

local function guardOf(R: any, scale: number, clear: number, tip: number): (number, number)
	local S = R.sides[#R.sides]
	local up = Vector3.new(0, math.sqrt(1 - tip * tip), tip) -- the world's up as his back sees it: leaning forward, he lifts the tips himself
	local tail = 0 -- the skin's edge at his body does not fold with the wing: it leans back by itself
	for _, w in S.wings do
		local last = CFrame.identity
		for i, r in w.rows do
			if r.edge then
				last = if r.hem then CFrame.new(r.rest.Position) * r.r0 else last * r.rest
				while r.low and tail < 60 do
					local at = w.rows[i - r.link + 1].rest.Position
					local p = at + CFrame.Angles(math.rad(-tail), 0, 0) * (last * (r.low * scale) - at)
					if p:Dot(up) > -clear then
						break
					end
					tail += 4
				end
			end
		end
	end
	local best, high = 0, -math.huge
	for extra = 0, 2, 0.1 do
		local low = 0
		for _, w in S.wings do
			local arm, bent, back, out, aside, rise = lifted(extra, w.k.Big)
			local world = {}
			for i, r in w.rows do
				local p = 1 - (if r.ch == ARM and not r.hem then arm elseif r.ch == ELBOW then bent else 0)
				local l, t, a = fold(r, p)
				local slide = r.slide * (math.max(0, 2 * p - 1) * scale) -- as in Step: a telescoping blade hangs less deep than its length says
				local T = CFrame.fromEulerAngles(math.rad(l), math.rad(S.side * t), math.rad(S.side * a), Enum.RotationOrder.ZXY)
				local tuck = w.k.Tuck
				if r.root then
					world[i] = CFrame.new(r.rest.Position + Vector3.new(0, rise, 0)) * shoulder(S.side, tuck[1] + out, tuck[2] + aside, tuck[3] - back, 0) * r.r0 * T + r.r0 * slide
				elseif r.up > 0 then
					world[i] = world[r.up] * r.rest * (T + slide)
				else
					world[i] = CFrame.new(r.rest.Position) * r.r0 * (T + slide)
				end
				low = if r.edge then low elseif r.low then math.min(low, (world[i] * (r.low * scale)):Dot(up)) elseif r.ch ~= FAN or r.web then low else math.min(low, (world[i] * Vector3.new(0, r.len * scale + (if r.link == r.links then 0.55 * scale else 0), 0)):Dot(up))
			end
		end
		if low > -clear then
			return extra, tail
		elseif low > high + 0.02 then
			best, high = extra, low
		end
	end
	return best, tail
end

-------------------------------------------------------------------------------------------------- what he does -> the posture
local function mix(out: { number }, to: { number }, k: number)
	for i = 1, N do
		out[i] += ((to[i] or 0) - out[i]) * k
	end
end

local goal, extra, keys, flown = table.create(N, 0), table.create(N, 0), table.create(N, 0), table.create(N, 0)

local function posture(R: any, I: any, st: any, now: number)
	local P, mode = st.Poses or Styles.Poses, I.Mode
	for i = 1, N do
		goal[i] = P.Stand[i]
	end
	if mode == "hub" or mode == "still" then
		mix(goal, P.Run, math.min(I.Go or 0, 1))
		mix(goal, P.Walk, I.Half or 0)
		local air = I.Air or 0
		if air > 0 then
			local down = ease((-4 - (I.Vy or 0)) / 22)
			mix(goal, P.Rise, air)
			mix(goal, P.Fall, air * down)
		end
		mix(goal, P.Proud, I.Proud or 0)
	elseif mode == "charge" then
		mix(goal, P.Coil, 1)
		mix(goal, P.Ready, ease(((I.Power or 0.3) - 0.1) / 0.95))
	elseif mode == "fly" or mode == "launch" then
		local dive = math.clamp(math.max(0, -(I.Climb or 0)) * 0.9 + st.Fast * ease((R.fast - 0.35) / 0.65), 0, 1)
		mix(goal, if st.Glide then st.Glide.Pose else P.Glide, 1)
		mix(goal, st.Dive, dive)
	elseif mode == "flare" then
		mix(goal, P.Brake, 1)
	elseif mode == "freefall" then
		mix(goal, if now - R.at > 1.6 then P.Blown else P.Tumble, 1)
	elseif mode == "hover" then
		mix(goal, P.Hover, 1)
	elseif mode == "ride" then
		mix(goal, P.Ride, 1)
	elseif mode == "lie" then
		mix(goal, P.Lie, 1)
	elseif mode == "train" then
		mix(goal, P.Brake, 1)
	elseif mode == "hop" then
		mix(goal, P.Rise, 1)
	elseif mode == "picture" then -- a shop's picture: open and raised, so that a wide flat pair fills a square frame as well (M.Picture)
		for i = 1, N do
			goal[i] = 0
		end
		goal[FLAP] = if R.sk.Picture then R.sk.Picture.Flap else 0
	elseif mode == "show" then -- a film about them: open, and still but for his breath
		mix(goal, P.Proud, 1)
	end
end

function M.Bend(fi: number, si: number, fo: number, so: number, whole: boolean?): { number }
	local s = si + so
	if whole then
		local shut = ease((s - 14) / 46)
		return { shut, fi * (1 - 0.6 * shut), fo * 0.7 * (1 - shut) }
	end
	return { if s > 0 then s / 62 else s / 44, fi, fo * 0.7 }
end

-- writes the pose once more. On a character the Animator puts every bone that nobody writes in a frame back to the drawn, half open pose,
-- so this has to run in every frame in which Step does not
function M.Hold(R: any)
	for _, S in R.sides do
		for _, w in S.wings do
			for _, r in w.rows do
				r.b.Transform = r.cf
				for _, o in r.more do
					o.Transform = r.cf
				end
			end
		end
	end
end

-------------------------------------------------------------------------------------------------- one frame
local ZXY = Enum.RotationOrder.ZXY
local NONE = { 0, 0, 0 }

function M.Step(R: any, I: any, dt: number, now: number, full: boolean): boolean
	local model: Model = R.model
	local named = model:GetAttribute("Style") or "" -- (a test's; the pair's own is in its skeleton)
	local st = Styles.Styles[named] or R.sk.Way
	local mode, calm, hand = I.Mode, I.Calm == true or I.Mode == "still", I.Mode == "hand"
	local scale, clear, tip = model:GetScale(), I.Clear or CLEAR, I.Tip or 0
	if scale ~= R.scale or clear ~= R.clear or tip ~= R.tip then
		R.scale, R.clear, R.tip = scale, clear, tip
		R.need, R.tail = guardOf(R, scale, clear, tip)
	end
	R.guard = if R.born then R.need else toward(R.guard, R.need, 0.4, dt)
	local flying = mode == "fly" or mode == "launch"
	if mode ~= R.mode then
		if flying and R.mode ~= "fly" and R.mode ~= "launch" then
			R.beats, R.glide = 0, 0
			if not calm and not st.Still and R.sides[1].x[ELBOW] > 0.3 then
				R.move, R.moveAt = Styles.Moves.Unfurl, now
			else
				R.phase = 0
			end
		end
		R.mode, R.at = mode, now
	end
	if I.Jump and I.Jump > R.jump then
		R.jump = I.Jump
		if not calm and now - I.Jump < 0.2 and mode == "hub" then
			R.move, R.moveAt = Styles.Moves.Jump, now
		end
	end
	if I.Blow and I.Blow > R.blow then
		R.blow = I.Blow
		if not calm and now - I.Blow < 0.3 and mode == "train" then
			R.move, R.moveAt = Styles.Moves.Blow, now
		end
	end
	if R.move == Styles.Moves.Unfurl and not flying or R.move == Styles.Moves.Jump and mode ~= "hub" or R.move and now - R.moveAt > R.move.Secs + R.move.Out then
		R.move = nil
	end
	R.fast = toward(R.fast, I.Fast or 0, 0.3, dt)
	posture(R, I, st, now)

	-- the beat's clock
	local down = false
	local climb, age = I.Climb or 0, now - R.at
	local want, hz = 0, st.Hz
	if flying then
		want = 1
		hz *= 1 + st.Work * math.clamp(1.2 * climb + (if age < 1.6 then 1 else 0) - 0.3 * R.fast, -0.5, 1)
		if st.Glide and R.glide > 0 then
			R.glide = if climb > 0.25 then 0 else R.glide - dt
			want = 0
			if R.glide <= 0 then
				R.phase, want = (1 + st.Down) / 2, 1
			end
		end
		if not st.Still and st.Fast > 0.3 then -- the fast ones shut in a stoop and stop beating
			want *= 1 - ease((math.max(0, -climb) - 0.2) / 0.5)
		end
	elseif mode == "hover" then
		want, hz = 0.45, math.min(st.Hz, 1.1)
	elseif mode == "picture" then
		want, hz = 0.14, math.min(st.Hz, 0.9)
	elseif mode == "freefall" and age > 0.6 and age < 1.6 then
		want, hz = 0.5 * (1.6 - age), 2.6
	end
	if calm then
		want, hz = if flying then 0.4 else 0, math.min(hz, 0.45)
	end
	if R.move == Styles.Moves.Unfurl then -- the first blow is the move's; the style takes it from the bottom
		want = 0
		if now - R.moveAt >= R.move.Secs then
			want, R.sets, R.w, R.phase = 1, 1, 1, st.Down + 0.1 + (now - R.moveAt - R.move.Secs) * st.Hz
		end
	end
	if want > 0 or R.w > 0.01 then
		local ph = R.phase + hz * dt
		if ph >= 1 then
			R.beats += 1
			if flying and st.Glide and not calm and R.beats >= math.random(st.Glide.Beats[1], st.Glide.Beats[2]) and climb <= 0.2 and age > 1.6 then
				R.beats, R.glide = 0, st.Glide.Secs[1] + (st.Glide.Secs[2] - st.Glide.Secs[1]) * math.random()
			else
				down = R.w > 0.4 and not st.Still
			end
		end
		R.phase = ph % 1
	end
	R.sets = toward(R.sets, want, if want > R.sets then 0.07 else 0.13, dt) -- twice, so that a beat sets in and dies down softly
	R.w = toward(R.w, R.sets, if want > R.w then 0.07 else 0.13, dt)

	-- the weight of his steps: it goes from the shoulder to the wrist to the tips, each a little later
	local legs, walk = I.Legs or 0, if mode == "hub" and not calm then math.min(I.Go or 0, 1) * (1 - (I.Air or 0)) else 0
	R.reach = math.max(math.abs(legs), toward(R.reach, 0.2, 0.8, dt)) -- measured against his own stride: a walk's is half a run's, and its steps weigh too
	R.s1 = toward(R.s1, (1 - 2 * math.min((legs / R.reach) ^ 2, 1)) * math.min(walk * 2.2, 1), 0.035, dt)
	R.s2 = toward(R.s2, R.s1, 0.06, dt)
	R.s3 = toward(R.s3, R.s2, 0.07, dt)
	-- a jolt from below (he lands, he leaves the ground) goes into the fingers
	local jolt = math.clamp((I.Vy or 0) - R.vy, -40, 40)
	R.vy = I.Vy or 0
	R.breath += dt / 4.6
	local breath = if calm then 0 else math.sin(2 * math.pi * R.breath)

	-- the small acts: one every few seconds while he stands
	R.stand = if I.Left or I.Right then 0 elseif mode == "hub" and walk < 0.05 and (I.Air or 0) < 0.05 and (I.Proud or 0) < 0.05 or mode == "idle" then R.stand + dt else 0
	if R.stand == 0 or calm or not full then
		if R.act then
			R.actOut = (R.actOut or 1) - dt / 0.25
			if R.actOut <= 0 then
				R.act = nil
			end
		end
		R.actAt = now + 2.2 + 2 * math.random()
	elseif R.actAt == 0 then
		R.actAt = now + 3
	elseif not R.act and now > R.actAt then
		local list = st.Acts
		local i = math.random(#list - (if R.lastAct > 0 and #list > 1 then 1 else 0))
		if R.lastAct > 0 and i >= R.lastAct then
			i += 1
		end
		i = math.min(i, #list)
		R.act, R.lastAct, R.lead, R.actFrom, R.actOut = Styles.Acts[list[i]], i, if math.random() < 0.5 then -1 else 1, now, 1
		R.actMuch = if type(st.Act) == "table" then st.Act[list[i]] or 1 else st.Act or 1
	end
	if R.act and now - R.actFrom > R.act.Secs * st.Pace + R.act.Late then
		R.act, R.actAt = nil, now + 3.5 + 4.5 * math.random()
	end

	local lean = math.rad(LEAN)
	R.down = toward(R.down, if AIR[mode] then 0 else 1, 0.15, dt)
	R.lean = toward(R.lean, if AIR[mode] then lean else 0, 0.16, dt)
	local bank, lag, moveX = if flying or mode == "hover" then I.Bank or 0 else 0, if mode == "hub" then I.Lag or 0 else 0, now - R.moveAt
	local quick = if R.move or mode == "flare" or mode == "launch" then 1.7 elseif mode == "charge" then 1.2 elseif calm then 0.42 else 1
	local snap = if I.Snap then now - I.Snap else 10

	for _, S in R.sides do
		local side: number, x: { number }, v: { number } = S.side, S.x, S.v
		local bend = (if side < 0 then I.Left else I.Right) or NONE
		-- joint after joint: a joint takes up another posture a little after the one before it
		for i = 1, N do
			local g = goal[i]
			local by = if hand then 1 else bend[4]
			if by then -- a film's hand has them (bend[4] = how much of it)
				g += ((if i == SHOULDER or i >= ARM and i <= FAN then bend[1] elseif i == FLAP then bend[2] elseif i == WLIFT or i == FLIFT then bend[3] else 0) - g) * by
			elseif i == SHOULDER or i >= ARM and i <= FAN then
				g = math.clamp(g + bend[1], -0.06, 1.04)
			elseif i == FLAP then
				g += bend[2]
			elseif i == WLIFT then
				g += bend[3]
			end
			local far = math.abs(g - S.goal[i])
			if S.wait[i] > 0 then
				S.wait[i] -= dt
			elseif not hand and not calm and not R.born and (i >= ARM and i <= FAN or i == SHOULDER) and far > 0.22 then
				S.wait[i] = (if g < S.goal[i] then OPEN[i] else SHUT[i]) / quick
			else
				S.goal[i] = g
			end
			if S.wait[i] <= 0 and far > 0.22 then
				S.goal[i] = g
			end
			if hand or R.born then
				x[i], v[i] = S.goal[i], 0
			else
				x[i], v[i] = spring(x[i], v[i], S.goal[i], W[i] * quick, if calm then 0.98 else Z[i], dt)
			end
		end
		S.swing = toward(S.swing, if mode == "hub" then math.clamp(v[WRIST], 0, 3) else 0, 0.05, dt)
		for _, w in S.wings do
			local k = w.k
			local late = if st.Each then st.Each * w.n else k.Lag
			local after = if st.After and w.n > 0 and not hand and not R.born then st.After * w.n * (if calm then 2 else 1) else 0
			for i = 1, N do -- the first wing of a side leads, the others take up its posture one after another
				w.x[i] = if after > 0 then toward(w.x[i], x[i], after, dt) else x[i]
				flown[i] = w.x[i]
			end
			-- the beat of the style, over the posture of its glide
			if R.w > 0.005 then
				sample(curveOf(st.Beat, true), R.phase - late, keys)
				local base = if st.Glide then st.Glide.Pose else Styles.Poses.Glide
				local shut = 0 -- how much further his posture (a dive, a tumble) has shut the wing than its glide: a shut wing beats less, or its tip goes past his middle
				for i = ARM, FAN do
					shut += math.max(0, x[i] - (base[i] or 0)) / 4
				end
				local on = R.w * (1 - math.min(1.4 * shut, 1))
				for i = 1, TWIST do
					flown[i] += on * (keys[i] - (if flying then base[i] or 0 elseif i >= ARM and i <= FAN then 0 else base[i] or 0))
				end
			end
			if R.move then -- a whole move takes the posture's place
				local m = R.move
				sample(curveOf(m.Keys, false), math.min(moveX - late * 0.4, m.Secs), keys)
				local on = ease(moveX / 0.09) * (1 - ease((moveX - m.Secs) / m.Out))
				for i = 1, N do
					flown[i] += (keys[i] - flown[i]) * on
				end
			end
			if R.act and full then
				local a = R.act
				local first = side == R.lead
				local u = (now - R.actFrom - (if first then 0 else a.Late)) / (a.Secs * st.Pace)
				if u > 0 and u < 1 then
					sample(curveOf(a.Keys, false), u, extra)
					local much = R.actMuch * R.actOut * (if first then 1 else a.Other)
					for i = 1, N do
						flown[i] += extra[i] * (if a.Other < 0 and i >= ARM and i <= FAN then math.abs(much) else much)
					end
				end
			end
			-- a turn in the air: the lower wing drops and shuts, the other one opens
			local tilt = side * bank
			if tilt ~= 0 then
				local much = if tilt > 0 then tilt else tilt * st.LeanUp
				-- at the bottom of a beat the lower wing is as far down as it goes, at the top the other one as far up: any further, and it crosses his middle
				local low = 1 - math.clamp((if tilt > 0 then 6 - flown[FLAP] else flown[FLAP] - 16) / 24, 0, 1)
				flown[FLAP] += st.Lean[FLAP] * much * low
				for i = SWEEP, TWIST do
					flown[i] += (st.Lean[i] or 0) * (if i >= ARM and i <= FAN then math.max(much, 0) * low else much)
				end
			end
			-- on the ground: a turn swings them out and leaves them behind, a step sinks through them, a breath you hardly see
			local out = math.clamp(math.abs(lag), 0, 1)
			flown[FLAP] += 7 * out + 2.6 * R.s1 + 2 * walk * side * legs + 0.5 * breath
			flown[FLAP] += 4.5 * S.swing -- folding in, the hand swings out over the ground, not through it
			flown[SWEEP] += -8 * side * math.clamp(lag, -1, 1)
			flown[ARM] += 0.012 * breath + 0.035 * R.s1
			flown[WRIST] -= 0.03 * out + 0.03 * R.s2
			flown[FAN] -= 0.1 * out + 0.03 * R.s3 + 0.008 * breath
			local soft = st.Step or 1
			flown[WLIFT] += 4 * soft * R.s2
			flown[FLIFT] += 7 * soft * R.s3
			if snap < 0.8 then -- a Star Ring: swept back and thrown open
				local back, open = ease(snap / 0.1) * (1 - ease((snap - 0.12) / 0.1)), ease((snap - 0.16) / 0.1) * (1 - ease((snap - 0.3) / 0.45))
				flown[SWEEP] += 20 * back - 8 * open
				flown[ELBOW] += (0.45 - flown[ELBOW]) * back - flown[ELBOW] * open
				flown[WRIST] += (0.45 - flown[WRIST]) * back - flown[WRIST] * open
				flown[FAN] += (0.6 - flown[FAN]) * back - (flown[FAN] + 0.06) * open
				flown[FLIFT] += 14 * open
			end

			if not w.elbow and not w.wrist then -- the blades are the whole wing: they do what all its joints would
				flown[FAN] = (flown[ARM] + flown[ELBOW] + flown[WRIST] + flown[FAN]) / 4
			end
			local p = math.clamp(flown[SHOULDER], -0.05, 1.05)
			local up, bent, back, wide, aside, rise = lifted(R.guard * math.max(0, p) ^ 2, k.Big)
			flown[ARM] -= up
			flown[ELBOW] -= bent
			local a, b = k.Spread, k.Tuck
			local flap = a[1] + (b[1] - a[1]) * p + flown[FLAP] * k.Gain + wide
			local sweep = a[2] + (b[2] - a[2]) * p + flown[SWEEP] + aside
			local pitch = a[3] + (b[3] - a[3]) * p + flown[PITCH] - back
			local eL, wL, fL, tw = flown[ELIFT], flown[WLIFT], flown[FLIFT], flown[TWIST]
			if not w.wrist then
				fL += wL
				wL = 0
				pitch += tw
				tw = 0
			end
			if not w.elbow then
				if w.wrist then wL += eL else fL += eL end
				eL = 0
			end

			-- the physics: how fast the hand moves decides how far the fingers stay behind and how full the skin is
			local spin = math.clamp((flap + eL + wL - w.seen) / dt, -700, 700)
			local turn = math.clamp((flown[WRIST] - w.turn) / dt, -8, 8)
			if R.born then
				spin, turn = 0, 0
			end
			w.seen, w.turn = flap + eL + wL, flown[WRIST]
			w.spin = toward(w.spin, spin, 0.02, dt)
			local open = 1 - math.clamp(flown[FAN], 0, 1)
			local give = st.Give
			if full and not calm then
				for _, c in w.chains do
					if c.on then
						local wn = give.W * c.w / math.max(c.soft, 0.2)
						c.b, c.v = spring(c.b, c.v - 7 * c.soft * jolt, -give.Lag * c.soft * w.spin, wn, give.Z, dt)
					end
				end
				local air = if AIR[mode] then st.Belly[1] + (st.Belly[2] - st.Belly[1]) * math.clamp(-w.spin / 260, -1, 1.2) else 0.08 - 0.12 * math.clamp(w.spin / 200, -1, 1) + 0.1 * walk
				w.belly, w.vb = spring(w.belly, w.vb, air * open, 15, 0.45, dt)
			else
				w.belly = (if AIR[mode] then st.Belly[1] else 0) * open
			end

			-- and into the bones
			local whole = shoulder(side, flap, sweep, pitch, R.lean)
			if I.Hang then
				whole = I.Hang * whole
			end
			local wave = if st.Wave then st.Wave[1] * R.w else 0
			local little = nil :: CFrame?
			local least = if full then 0.04 else 0.5
			for _, r in w.rows do
				if full or r.link == 1 and not r.web or math.abs(r.c - flown[r.ch]) > 0.04 then
					local q = flown[r.ch]
					if r.ch == FAN then -- they open and shut one after the other
						q -= 0.035 * v[FAN] * r.order
					end
					local l, t, z = fold(r, q)
					local ch = r.ch
					if r.web then
						l += 0.5 * fL * 0.4
					elseif ch == ELBOW then
						l += eL
					elseif ch == WRIST then
						l += wL
						t += tw
					elseif ch == FAN then
						local bent = fL + r.chain.b
						if bent > 0 then -- tucked, that way is the other wing
							bent *= 1 - 0.8 * math.clamp(q, 0, 1)
						end
						l += give.Most * math.tanh(bent / give.Most) * r.share * (0.75 + 0.25 * r.order)
						z -= 1.1 * turn * r.share
					end
					if wave > 0 and not r.root and not r.hem and not r.web then
						l += wave * r.along * math.sin(2 * math.pi * (R.phase - late - st.Wave[2] * r.along))
					end
					local slide = if r.web then Vector3.new(0, 0, w.belly * scale) + r.slide * (math.max(0, 2 * q - 1) * scale) else r.slide * (math.max(0, 2 * q - 1) * scale)
					local moved = r.root or r.hem or math.abs(l - r.a) + math.abs(z - r.e) + math.abs(t - r.z) > least or (slide - r.s0).Magnitude > 0.004
					if moved then
						r.a, r.e, r.z, r.c = l, z, t, flown[r.ch]
						local cf = CFrame.fromEulerAngles(math.rad(l), math.rad(side * t), math.rad(side * z), ZXY)
						if r.root then
							cf = r.inv * whole * r.r0 * cf + r.inv * Vector3.new(0, rise, 0)
						elseif r.hem then
							little = little or shoulder(side, HEM * flap, HEM * sweep, HEM * pitch - R.tail * R.down, R.lean)
							cf = r.inv * (little :: CFrame) * r.r0 * cf
						end
						if r.web or r.slide ~= Vector3.zero then
							r.s0 = slide
							cf += slide
						end
						r.cf = cf
					end
				end
			end
		end
	end
	R.born = false
	M.Hold(R)
	if R.w > 0.01 then
		sample(curveOf(st.Beat, true), R.phase, keys)
		R.f = math.clamp((keys[FLAP] - 5) / 42, -1, 1)
	else
		R.f = 0
	end
	R.bob = st.Bob
	return down
end

-------------------------------------------------------------------------------------------------- for pairs nobody wears
local posed: { [Model]: any } = setmetatable({}, { __mode = "k" }) :: any
function M.Pose(model: Model, now: number, mode: string, left: { number }?, right: { number }?)
	local R = M.Of(model)
	if not R then
		return
	end
	local I = posed[model]
	if not I then
		I = { at = now }
		posed[model] = I
	end
	local dt = math.clamp(now - I.at, 0, 0.1)
	if dt < 0.001 and not R.born then
		return
	end
	I.at = now
	I.Mode, I.Left, I.Right = mode, left, right or left
	M.Step(R, I, math.max(dt, 0.001), now, true)
end

-- a bone's place at rest in its part's space
local function restOf(b: Bone): CFrame
	local cf, q = b.CFrame, b.Parent :: any
	while q and q:IsA("Bone") do
		cf = q.CFrame * cf
		q = q.Parent
	end
	return cf
end

function M.Hang(part: BasePart, at: Vector3): (Instance, Vector3)
	local best: Instance, spot, near = part, at, math.huge
	for _, b in if part:FindFirstChild(part.Name .. "_0_1") then part:GetDescendants() else {} do
		if b:IsA("Bone") then
			local p = restOf(b):PointToObjectSpace(at)
			local y = math.max(p.Y, 0) -- a bone runs along its Y: beside it is near, behind its root is not
			local far = Vector3.new(p.X, p.Y - math.min(y, 1.4), p.Z).Magnitude
			if far < near then
				best, spot, near = b, p, far
			end
		end
	end
	return best, spot
end

local copies: { [BasePart]: any } = setmetatable({}, { __mode = "k" }) :: any
function M.Copy(copy: BasePart, of: BasePart)
	local pairs_ = copies[copy]
	if pairs_ == nil then
		pairs_ = { size = of.Size.X, k = 1, rest = {} }
		copies[copy] = pairs_
		local model = of:FindFirstAncestorWhichIsA("Model")
		local on = of:GetAttribute("JointParent")
		local host = if type(on) == "string" and model then model:FindFirstChild(on, true) else of
		local still = host and host:FindFirstChild(host.Name .. "_0_1")
		if still and still:IsA("Bone") then
			local own = copy:FindFirstChild(still.Name)
			if not own then
				own = still:Clone()
				own.CFrame = of.CFrame:ToObjectSpace((host :: BasePart).CFrame) * still.CFrame
				own.Parent = copy
			end
			pairs_.rest[own] = (own :: Bone).CFrame
			for _, b in own:GetDescendants() do
				if b:IsA("Bone") then
					pairs_.rest[b] = b.CFrame
				end
				local s = if b:IsA("Bone") then still:FindFirstChild(b.Name, true) else nil
				if s then
					table.insert(pairs_, { b, s })
				end
			end
		end
	end
	local k = copy.Size.X / pairs_.size
	if math.abs(k - pairs_.k) > 1e-4 then -- a part's Size leaves its bones where they were (Model:ScaleTo takes them along)
		pairs_.k = k
		for b, cf in pairs_.rest do
			b.CFrame = cf.Rotation + cf.Position * k
		end
	end
	for _, q in ipairs(pairs_) do
		q[1].Transform = q[2].Transform
	end
end

-- the same as the shops show it, with raised wings: { Flap, Wide, Low, High }
function M.Picture(model: Model): any
	local R = M.Of(model)
	return R and (R.sk.Picture or R.sk.Span)
end

function M.Span(model: Model): any
	local R = M.Of(model)
	return R and R.sk.Span
end

return M
