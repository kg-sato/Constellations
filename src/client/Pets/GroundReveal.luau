--!strict
-- GroundReveal (Day 9, owner: "you fall down all the way to the ground, and then the pets walk up to you"): the ground
-- side of a reveal. CutsceneClient owns the beats, the waits, the UI and the sounds' timing; this module owns the place
-- (a section isle under the stall point, or the hub lawn over the island), the plunge, the pets' walks and the shots.
-- Ground frame `gcf`: origin on the grass under the player, -Z toward the pets, +X camera right, Y up; "back" is the
-- direction away from the camera. docs/DAY9_PLAN.md section 3 has the beat and shot tables.
-- PetsConfig.RevealPlunge = 0 turns all of it off (the aerial reveal plays instead).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local WorldConfig = require(Config:WaitForChild("WorldConfig") :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig") :: ModuleScript) :: any
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath") :: ModuleScript) :: any
local LandingGround = require((script.Parent :: Instance):WaitForChild("LandingGround") :: ModuleScript) :: any

local M = {}

local GROUND_OY = 120 -- studs from the flight's centre line down to the isle, square to the climb
local DROP_MIN, DROP_MAX = 90, 200
local SPOT_Z = 18 -- the summoning spot: where the rarest pet waits as a silhouette
local RIM_RUN = 22 -- studs it walks from the rim to the spot during the ladder
local ESCORT_WALK = 0.9
local PET_YAW = 1.1 -- the camera side of the pet close-up: from the side, so the player never stands before a small pet
local FOOT_GAP = 0.11 -- least seconds between two footfall sounds
local UP = Vector3.yAxis

-- a pet on the ground: `at` = its feet, `look` = where it faces now, `face` = where it turns to
export type Walker = {
	model: Model, at: Vector3, look: Vector3, face: Vector3, ext: Vector3, dist: number, steps: number,
	walk: { t: number, dur: number, from: Vector3, to: Vector3 }?,
}
-- what CutsceneClient lends: its fall, the pet controller, the stage, the camera, the sounds, whether the player skipped
export type Env = {
	f: any, pvc: any, stage: any, camera: any, zoneId: number, reduced: boolean, stand: number,
	sfx: (string, any?) -> (), skipped: () -> boolean, band: () -> (number, number),
}

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- where a fall from `stall` ends: the hub lawn over the island, else an isle under the flight window
local function pick(stall: Vector3): (Vector3, Vector3, boolean)
	local hub = WorldConfig.Hub
	local c, s = hub.FloorCenter, hub.FloorSize
	-- 30 studs past the launch edge still count: an isle there would stand inside the island's own underside
	if math.abs(stall.X - c.X) < s.X / 2 and stall.Z < c.Z + s.Z / 2 and stall.Z > c.Z - s.Z / 2 - 30 and stall.Y < 150 then
		local r = WorldConfig.ReturnPoint.Position
		return Vector3.new(r.X, hub.TopY, r.Z), Vector3.zAxis, true
	end
	local _, _, oy = CorridorMath.toCorridor(stall)
	local drop = math.clamp((oy + GROUND_OY) / math.cos(CorridorMath.SLOPE_RAD), DROP_MIN, DROP_MAX)
	return stall - UP * drop, -Vector3.zAxis, false
end

function M.Hide()
	LandingGround.Hide()
end

function M.New(env: Env, plunge: number): any
	local f, pvc, stage = env.f, env.pvc, env.stage
	local from: Vector3 = f.pos
	local ground, fwd, onHub = pick(from)
	local gcf = CFrame.lookAt(ground, ground + fwd)
	local yaw0 = if fwd.Z > 0 then math.pi else 0
	local standAt = ground + UP * env.stand
	local zone = ZonesConfig.List[if onHub then 1 else env.zoneId] or ZonesConfig.List[1]
	local dust: Color3 = zone.Colors.GroundTop
	if not onHub then
		LandingGround.Show(env.zoneId, ground, fwd)
		if stage then
			stage.ClearBox(gcf * CFrame.new(0, 24, -24), Vector3.new(104, 46, 104))
		end
	end

	-- view: from the rarest pet toward the close-up camera
	local g: any = { back = fwd, toCam = -fwd, view = Vector3.new(math.sin(yaw0 + PET_YAW), 0, math.cos(yaw0 + PET_YAW)), pets = {} :: { Walker }, hero = nil, ground = ground, Yaw = yaw0, t = 0, k = 1, stop = 6, spot = SPOT_Z }
	local lastFoot = 0

	local function at(x: number, y: number, z: number): Vector3
		return gcf * Vector3.new(x, y, z)
	end

	-- the effect centre: the middle of the rarest pet where it stands now (or of the spot before it is there)
	function g.Centre(): Vector3
		local h = g.hero
		return if h then h.at + UP * (h.ext.Y * 0.5) else at(0, 3, -g.spot)
	end
	function g.Feet(): Vector3
		local h = g.hero
		return (if h then h.at else at(0, 0, -g.spot)) + UP * 0.35
	end
	function g.Size(): number
		local h = g.hero
		return if h then math.max(h.ext.X, h.ext.Y, h.ext.Z) else 5
	end

	-- the plunge, called every frame until Land: drops like a stone (u^2), rights itself feet first over the last third
	function g.Fall(dt: number)
		g.t = math.min(plunge, g.t + dt)
		local u = g.t / plunge
		local drop = from.Y - standAt.Y
		local h = from:Lerp(standAt, smooth(u))
		f.pos = Vector3.new(h.X, from.Y - drop * u * u, h.Z)
		f.v = 2 * drop * u / plunge
		f.vel = -UP * f.v
		f.tumble += dt
		f.cloudV = 45 + 60 * u
		f.upright = smooth((u - 0.7) / 0.3)
		if u > 0.84 then
			f.poseGoal = 1 -- the legs come up for the landing
		end
	end

	local function spawn(pet: any, cf: CFrame): Walker?
		if not (pvc and type(pvc.SpawnAerialPet) == "function") then
			return nil
		end
		local ok, m = pcall(pvc.SpawnAerialPet, pet, cf, 0, { Walk = true, GroundY = ground.Y })
		if not ok or not m then
			warn("[GroundReveal] pet did not spawn: " .. tostring(m))
			return nil
		end
		local _, ext = m:GetBoundingBox()
		local w: Walker = { model = m, at = cf.Position, look = cf.LookVector, face = cf.LookVector, ext = ext, dist = 0, steps = 0, walk = nil }
		table.insert(g.pets, w)
		return w
	end

	local function walk(w: Walker, to: Vector3, dur: number, face: Vector3)
		w.face = face.Unit
		if env.skipped() or dur <= 0 then
			w.at, w.look, w.walk = to, w.face, nil
		else
			w.walk = { t = 0, dur = dur, from = w.at, to = to }
		end
	end

	-- every frame: the pets along their walks, their gaits, footfalls and turns
	function g.Step(dt: number)
		for _, w in g.pets :: { Walker } do
			if w.model.Parent then
				local wk = w.walk
				local moving, goal = false, w.face
				if wk then
					wk.t += dt
					local u = math.min(1, wk.t / wk.dur)
					local to = wk.from:Lerp(wk.to, u * (2 - u) * 0.6 + u * 0.4) -- brakes a little into its place
					w.dist += (to - w.at).Magnitude
					w.at = to
					moving = u < 0.94
					local dir = wk.to - wk.from
					if u < 0.8 and dir.Magnitude > 0.5 then
						goal = dir.Unit
					end
					if u >= 1 then
						w.walk = nil
					end
				end
				local l = w.look:Lerp(goal, 1 - math.exp(-10 * dt)) + Vector3.xAxis * 0.001 -- a half turn never stops at zero
				w.look = l.Unit
				local stride, steps = pvc.SetRevealGait(w.model, w.dist, moving)
				local n = math.floor(w.dist / stride)
				if steps and moving and n > w.steps and not env.reduced then
					local now = os.clock()
					if now - lastFoot > FOOT_GAP then
						lastFoot = now
						local big = math.clamp(math.max(w.ext.X, w.ext.Z) / 6, 0.6, 2.2)
						env.sfx("PickupBody", { Volume = 0.14 + 0.08 * big, Pitch = 0.95 - 0.16 * big })
						if stage then
							stage.Dust(w.at + UP * 0.2, dust, 3, 2.5 * big)
						end
					end
				end
				w.steps = n
				pvc.MoveRevealPet(w.model, CFrame.lookAt(w.at, w.at + w.look), true)
			end
		end
	end

	-- shots --------------------------------------------------------------------------------------------------------

	local function set(s: { [string]: any })
		local c = env.camera
		if c and type(c.SetCutsceneShot) == "function" then
			c.SetCutsceneShot(s)
		end
	end
	local function player(): Vector3
		return f.pos
	end
	local function fixed(x: number, y: number, z: number, lx: number, ly: number, lz: number, fov: number, rate: number, snap: boolean?)
		set({ Focus = ground + UP * 3, Yaw = yaw0, Distance = 10, Height = 4, Pos = at(x, y, z), Look = at(lx, ly, lz), Fov = fov, Rate = rate, Snap = snap })
	end
	-- the fall: behind the tumbling player (the flight camera's own side, so nothing swings round), then over them with
	-- the ground rushing up
	function g.ShotFall()
		set({ Focus = f.pos, Track = player, Yaw = yaw0 + 0.35, Distance = 12, Height = 5, LookHeight = -3.5, Fov = 72, Rate = 7, Roll = math.rad(4) })
	end
	function g.ShotRush()
		set({ Focus = f.pos, Track = player, Yaw = yaw0, Distance = 7, Height = 13, LookHeight = -6, Fov = 80, Rate = 8 })
	end
	function g.ShotImpact()
		fixed(6, 1.2, 9, 0, 2.2, 0, 62, 4, true)
	end
	-- over the player's shoulder at the lane the rarest pet comes down
	function g.ShotLane()
		local k = g.k
		fixed(5 * k, 6 * k, 13 * k, 0, -2 * k, -16, 58, 3)
	end
	-- the set-pieces of Legendary and up: a slow push in on the silhouette at the spot
	function g.ShotSpot()
		local s = math.max(g.Size(), 6)
		fixed(0.5 * s, 0.55 * s + 1, -g.spot + 2.3 * s + 4, 0, 0.42 * s, -g.spot, 56, 1.5)
	end
	function g.ShotRun()
		local k = g.k
		fixed(10 * k, 4.5 * k, 8 * k, 0, 0.5 * k, -8, 60, 4)
	end
	-- the hero moment: the pet alone (petOnly), or the pet and the player together, fitted into the band over the card
	function g.ShotPet(orbit: number, fov: number, bandTop: number?, rate: number, distMul: number, keepYaw: boolean, petOnly: boolean)
		local h: Walker? = g.hero
		if not h then
			return
		end
		local top, bottom = env.band()
		top = bandTop or top
		local ext = h.ext
		local long = math.max(ext.X, ext.Z)
		local focus = h.at + UP * (ext.Y * 0.5)
		local tall, side = ext.Y + 1, long * 1.05
		if not petOnly then
			tall = math.max(ext.Y, 6) + 1
			side = (h.at - ground).Magnitude + long * 0.6 + 2
			focus = ground:Lerp(h.at, 0.55) + UP * (math.max(ext.Y, 5) * 0.5)
		end
		local vp = if workspace.CurrentCamera then workspace.CurrentCamera.ViewportSize else Vector2.new(16, 9)
		local aspect = if vp.Y > 0 then vp.X / vp.Y else 16 / 9
		local t = 2 * math.tan(math.rad(fov) / 2)
		local dist = (math.max(tall / ((bottom - top) * 0.88), side / (0.75 * aspect)) / t + long * 0.3) * distMul
		set({ Focus = focus, Yaw = yaw0 + PET_YAW, Distance = dist, Height = math.max((if petOnly then 0.12 else 0.2) * dist, ground.Y + 1.2 - focus.Y),
			LookHeight = -(0.5 - (top + bottom) / 2) * t * dist, Fov = fov, OrbitSpeed = orbit, Rate = rate, KeepYaw = keepYaw })
	end

	-- beats --------------------------------------------------------------------------------------------------------

	-- builds the rarest pet out of sight (inside the isle) before the landing, so its size can set the shots and the lanes
	function g.Prepare(heroPet: any?)
		local w = if heroPet then spawn(heroPet, CFrame.lookAt(at(0, -60, -24), at(0, -60, -23))) else nil
		g.hero = w
		if w then
			g.k = math.max(1, w.ext.Y / 7)
			g.stop = 3.5 + w.ext.Z * 0.5
			g.spot = math.max(SPOT_Z, g.stop + 12)
			pvc.SetRevealSilhouette(w.model, true, Color3.fromRGB(200, 205, 215))
		end
	end

	function g.Land()
		g.t = plunge
		f.pos, f.v, f.vel, f.upright = standAt, 0, Vector3.zero, 1
		f.face = fwd
	end

	-- escort i (the lower-rarity pets): in from the side to its place beside the player, which it returns
	function g.Escort(i: number, pet: any): Vector3
		local side = if i % 2 == 1 then 1 else -1
		local w = spawn(pet, CFrame.lookAt(at(side * 30, 0, -14), at(0, 0, -14)))
		if not w then
			return ground
		end
		local half = if g.hero then g.hero.ext.X * 0.5 else 0
		local to = at(side * (math.max(4.5, half + 1.5) + w.ext.X * 0.5 + (math.ceil(i / 2) - 1) * 4.5), 0, 2 + w.ext.Z * 0.25) -- a step behind the player, clear of the close-up
		walk(w, to, ESCORT_WALK, fwd + (ground - to).Unit * 0.5)
		return to
	end

	-- the rarest pet appears at the rim as a black shape and walks to the spot over `dur` seconds
	function g.Enter(dur: number)
		local w: Walker? = g.hero
		if not w then
			return
		end
		w.at, w.look = at(0, 0, -(g.spot + RIM_RUN)), -fwd
		walk(w, at(0, 0, -g.spot), dur, -fwd)
		if stage and not env.skipped() then
			stage.Dust(w.at + UP, dust, 12, 8)
		end
	end
	function g.Outline(color: Color3)
		if g.hero then
			pvc.SetRevealSilhouette(g.hero.model, true, color)
		end
	end
	-- the shape lifts and the pet runs up to the player
	function g.Run(dur: number)
		local w: Walker? = g.hero
		if w then
			pvc.SetRevealSilhouette(w.model, false)
			walk(w, at(0, 0, -g.stop), dur, -fwd)
		end
	end
	function g.Arrive(hold: number?)
		local w: Walker? = g.hero
		if w then
			w.at, w.walk = at(0, 0, -g.stop), nil
			pvc.RevealArrive(w.model, g.view, hold)
		end
	end

	-- the summary: everyone turns to the camera, the rarest pet on one side of the player, the others on the other.
	-- Returns the reach from the player (for the framing) and the point the camera looks at.
	function g.Settle(): (number, Vector3)
		f.face = -fwd
		local reach, x = 4, 3
		for _, w in g.pets :: { Walker } do
			local to: Vector3
			if w == g.hero then
				to = at(-(2.5 + w.ext.X * 0.5), 0, 1)
				reach = math.max(reach, 2.5 + w.ext.X)
			else
				to = at(x + w.ext.X * 0.5, 0, 0.5 - (x - 3) * 0.3)
				x += w.ext.X * 0.8 + 0.8
				reach = math.max(reach, x)
			end
			walk(w, to, 0.5, -fwd)
		end
		return reach, at(0, 2.5, 1)
	end

	return g
end

return M
