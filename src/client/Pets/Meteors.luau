--!strict
-- Meteors (2026-12-22, owner: "Remake the asteroid falling animation during the pet cutscene to be of higher quality"): bodies that
-- burn on their way down in the fall film. Each pulls a flame of blocks behind it, painted from a pale foot to dark tips, a tail of
-- smoke lumps that glow, grow and go dark, sparks and a soft light round it. The player's burns gold, the pets' clouds violet; a few
-- charred rocks fall with them. The pieces are tools/art/film_props.py (Assets.Cutscene.FilmProps); nothing is drawn without them.
-- Client-local, anchored, no collision, gone with the film.
--   New(space, n, calm) -> T          n = how many burn beside the player
--   T.Rocks                           how many rocks there are
--   T.Body(i, v, dir, size, k?, back?) body i (0 = the player) has its middle at v and flies along dir; its flame is 20 * size studs long
--                                     and 7 * size wide; k = how strong it burns, 0..1; back = studs behind v its foot sits, so the
--                                     body's front is seen (1 * size if not told)
--   T.Rock(j, v, dir, size)           rock j, 8 * size studs
--   T.Blast(v, size, stage, turn)     the crash's ball of fire on the ground at v, 17 * size studs wide: stage 1 white hot, 2 burning, 3 burnt
--                                     out (0 = gone); turn in radians
--   T.Cut()                           a new shot: every tail starts anew
--   T.Off(tail?)                      all flames and rocks out, the ball too; true = the smoke behind them too
--   T.Step(dt)                        once a frame, by the film's own clock
--   T.Destroy()
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local AWAY = CFrame.new(0, -4000, 0)
local ROCKS, LUMPS = 6, 60
local LIFE, GAP = 1.15, 5.5 -- a smoke lump's seconds; studs of way between two, times the body's size
local FLICKER = 0.085 -- block fire moves in steps: another flame, turned a little, each time
-- glow, light and spark colours; the flames' own are painted on them
local GOLD = { RGB(255, 226, 150), RGB(255, 140, 40), Flames = { "Fire1", "Fire2" }, Small = { "FireS1", "FireS2" } }
local VIOLET = { RGB(236, 196, 255), RGB(160, 84, 255), Flames = { "Hexf1", "Hexf2" } }
-- a lump's colours on its way: ember, smoke in the fire's light, smoke
local SMOKE = { [GOLD] = { RGB(255, 196, 96), RGB(236, 112, 62), RGB(120, 88, 112), RGB(92, 80, 116) }, [VIOLET] = { RGB(226, 170, 255), RGB(150, 92, 240), RGB(98, 78, 158), RGB(80, 72, 128) } }

type Flame = { p: BasePart, size: Vector3, off: Vector3 }
type Fire = { flames: { Flame }, tone: any, on: boolean, last: Vector3?, sparks: ParticleEmitter?, glow: BillboardGui?, rock: Flame? }

local function shade(list: { Color3 }, u: number): Color3
	local x = math.clamp(u, 0, 0.999) * (#list - 1)
	local i = math.floor(x)
	return list[i + 1]:Lerp(list[i + 2], x - i)
end

function M.New(space: CFrame, n: number, calm: boolean): any
	local folder = Instance.new("Folder")
	folder.Name = "Meteors"
	local T: any = { Rocks = ROCKS }
	local function piece(name: string, neon: boolean): Flame?
		local src, off = CutsceneArt.FilmCloud(name)
		if not src then
			return nil
		end
		local p = src:Clone()
		p.CFrame = space * AWAY
		if neon then
			p.Material = Enum.Material.Neon
		end
		p.Parent = folder
		return { p = p, size = src.Size, off = off }
	end
	local function fire(tone: any, names: { string }): Fire
		local f: Fire = { flames = {}, tone = tone, on = false }
		for _, name in names do
			local fl = piece(name, true)
			if fl then
				table.insert(f.flames, fl)
			end
		end
		return f
	end
	local bodies: { [number]: Fire } = {}
	for i = 0, n do
		local tone: any = if i == 0 then GOLD else VIOLET
		local f = fire(tone, tone.Flames)
		local host = Instance.new("Part")
		host.Anchored, host.CanCollide, host.CanTouch, host.CanQuery, host.CastShadow = true, false, false, false, false
		host.Size, host.Transparency, host.CFrame = Vector3.new(3, 1, 3), 1, space * AWAY
		host.Name = "Heart" .. i
		host.Parent = folder
		local g = Instance.new("BillboardGui")
		g.LightInfluence, g.Enabled, g.Adornee, g.Size = 0, false, host, UDim2.fromScale(1, 1)
		local im = Instance.new("ImageLabel")
		im.BackgroundTransparency, im.Size, im.Image, im.ImageColor3, im.ImageTransparency = 1, UDim2.fromScale(1, 1), UITheme.asset("vfx_glow") or "", f.tone[2], 0.6
		im.Parent = g
		g.Parent = host
		f.glow = g
		local e = Instance.new("ParticleEmitter")
		e.Texture = UITheme.asset("vfx_spark") or ""
		e.Color = ColorSequence.new(f.tone[1], f.tone[2])
		e.LightEmission, e.LightInfluence, e.Enabled = 1, 0, false
		e.Rate = if calm then 10 else 55
		e.Lifetime, e.Speed, e.SpreadAngle = NumberRange.new(0.35, 0.95), NumberRange.new(10, 46), Vector2.new(38, 38)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0) })
		e.EmissionDirection = Enum.NormalId.Top
		e.Parent = host
		f.sparks = e
		bodies[i] = f
	end
	local rocks: { Fire } = {}
	for j = 1, ROCKS do
		local f = fire(GOLD, GOLD.Small)
		local r = piece("Rock", false)
		if r then
			r.p.Color = RGB(150, 128, 142)
			f.rock = r
		end
		rocks[j] = f
	end

	local blast: { Flame? } = {}
	for i = 1, 3 do
		blast[i] = piece("Blast" .. i, true)
	end
	function T.Blast(v: Vector3, size: number, stage: number, turn: number)
		for i = 1, 3 do
			local b = blast[i]
			if b then
				b.p.Size = b.size * size
				b.p.CFrame = space * (if i == stage then CFrame.new(v) * CFrame.Angles(0, turn, 0) * CFrame.new(b.off * size) else AWAY)
			end
		end
	end

	local clock = 0
	local function burn(f: Fire, seed: number, v: Vector3, dir: Vector3, size: number, k: number, back: number)
		local up = -dir.Unit
		local x = up:Cross(if math.abs(up.Z) < 0.9 then Vector3.zAxis else Vector3.xAxis).Unit
		local at = space * CFrame.fromMatrix(v + up * back, x, up)
		local beat = if calm then 0 else math.floor(clock / FLICKER + seed)
		for q, fl in f.flames do
			if q ~= beat % #f.flames + 1 then
				fl.p.CFrame = space * AWAY
				continue
			end
			local wide = size * math.clamp(0.25 + 1.1 * k, 0, 1) -- a weak fire is a small one, not a flat one
			local s = Vector3.new(wide, size * 1.12 * math.max(k * (1 + 0.1 * math.sin(beat * 1.7 + seed)), 0.05), wide)
			fl.p.Size = fl.size * s
			fl.p.CFrame = at * CFrame.Angles(0, seed + beat * 0.45, 0) * CFrame.new(fl.off * s)
		end
		f.on = true
	end

	-- the smoke -----------------------------------------------------------------------------------------------------------------
	type Lump = { p: BasePart, size: Vector3, age: number, k: number, v: Vector3, drift: Vector3, turn: CFrame, tone: { Color3 } }
	local lumps: { Lump } = {}
	for i = 1, if calm then 20 else LUMPS do
		local l = piece(if i % 2 == 0 then "Lump1" else "Lump2", false)
		if l then
			table.insert(lumps, { p = l.p, size = l.size, age = LIFE, k = 1, v = Vector3.zero, drift = Vector3.zero, turn = CFrame.identity, tone = SMOKE[GOLD] })
		end
	end
	local nextLump = 0
	local dice = Random.new(41)
	local function puff(v: Vector3, k: number, drift: Vector3, tone: { Color3 })
		if #lumps == 0 then
			return
		end
		nextLump = nextLump % #lumps + 1
		local l = lumps[nextLump]
		l.age, l.k, l.v, l.drift, l.tone = 0, k, v, drift, tone
		l.turn = CFrame.Angles(dice:NextNumber(0, 6), dice:NextNumber(0, 6), 0)
	end
	-- a body leaves a lump behind it each GAP of its way; a jump (a cut) leaves none
	local function tail(f: Fire, v: Vector3, dir: Vector3, size: number)
		local last = f.last
		local gap = GAP * size
		if not last or (v - last).Magnitude > 60 * size + 60 then
			f.last = v
			return
		end
		local way = v - last
		local count = math.floor(way.Magnitude / gap)
		for c = 1, math.min(count, 4) do
			local at = last + way.Unit * gap * c
			local side = Vector3.new(dice:NextNumber(-1, 1), dice:NextNumber(-1, 1), dice:NextNumber(-1, 1)) * size * 1.5
			puff(at - dir.Unit * 9 * size + side, size * dice:NextNumber(0.8, 1.25), side * 2.2, SMOKE[f.tone])
		end
		if count > 0 then
			f.last = v
		end
	end

	function T.Body(i: number, v: Vector3, dir: Vector3, size: number, k: number?, back: number?)
		local f = bodies[i]
		if not f then
			return
		end
		local strong = k or 1
		burn(f, i * 1.3, v, dir, size, strong, back or size)
		tail(f, v, dir, size)
		local g, e = f.glow, f.sparks
		if g and e then
			local host = g.Adornee :: BasePart
			local up = -dir.Unit
			local x = up:Cross(if math.abs(up.Z) < 0.9 then Vector3.zAxis else Vector3.xAxis).Unit
			host.CFrame = space * CFrame.fromMatrix(v, x, up)
			g.Size = UDim2.fromScale(22 * size * strong, 22 * size * strong)
			g.Enabled, e.Enabled = strong > 0.05, strong > 0.05
		end
	end
	function T.Rock(j: number, v: Vector3, dir: Vector3, size: number)
		local f = rocks[j]
		if not f then
			return
		end
		burn(f, j * 2.7, v, dir, 1.5 * size, 1, size)
		local r = f.rock
		if r then
			r.p.Size = r.size * size
			r.p.CFrame = space * CFrame.new(v) * CFrame.Angles(clock * 3 + j, clock * 2.2, j) * CFrame.new(r.off * size)
		end
		tail(f, v, dir, 1.9 * size)
	end
	function T.Off(smokeToo: boolean?)
		T.Blast(Vector3.zero, 1, 0, 0)
		for _, list in { bodies :: any, rocks :: any } do
			for _, f in list do
				if f.on then
					f.on, f.last = false, nil
					for _, fl in f.flames do
						fl.p.CFrame = space * AWAY
					end
					if f.rock then
						f.rock.p.CFrame = space * AWAY
					end
					if f.glow then
						f.glow.Enabled, f.sparks.Enabled = false, false
					end
				end
			end
		end
		if smokeToo then
			for _, l in lumps do
				l.age = LIFE
				l.p.CFrame = space * AWAY
			end
		end
	end
	function T.Cut() -- a new shot: nobody's tail runs on from where he was in the last one
		for _, list in { bodies :: any, rocks :: any } do
			for _, f in list do
				f.last = nil
			end
		end
		for _, l in lumps do
			l.age = LIFE
			l.p.CFrame = space * AWAY
		end
	end
	function T.Step(dt: number)
		clock += dt
		for _, l in lumps do
			if l.age < LIFE then
				l.age += dt
				local u = l.age / LIFE
				if u >= 1 then
					l.p.CFrame = space * AWAY
				else
					-- out fast, then shrinking to nothing; never see-through, so sixty of them cost no more than the clouds
					local k = l.k * (if u < 0.35 then 1.1 + 1.7 * (1 - (1 - u / 0.35) ^ 2) else 2.8 * (1 - ((u - 0.35) / 0.65) ^ 1.6))
					l.p.Size = l.size * math.max(k, 0.05)
					l.p.Color = shade(l.tone, u * 1.5)
					l.p.CFrame = space * CFrame.new(l.v + l.drift * u + Vector3.new(0, 5 * u, 0)) * l.turn * CFrame.Angles(2 * u, u, 0)
				end
			end
		end
	end
	function T.Destroy()
		folder:Destroy()
	end
	folder.Parent = workspace
	return T
end

return M
