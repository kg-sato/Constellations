--!strict
-- HeroShots (2026-12-21): what the six first reveal worlds (Common to Mythic) share beside RareWorldKit: a pet that falls head
-- over heels and bounces, lights larger than a particle can be, grass that comes up behind a moving light, and a floor of each
-- tier's own with something always running over it (owner, 2026-12-22: no background is one stale colour).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any

local M = {}
local V = Vector3.new

-- the pet's middle, wherever it is now, as a world point for a shot's Look
function M.Follow(env: any, up: number?): () -> Vector3
	return function(): Vector3
		return env.At((env.Rare.petAt or env.Marks.Pet) + V(0, env.PetSize.Y * (up or 0.5), 0))
	end
end

-- puts the pet at a set point looking along `dir`, turned by `spin` about its own middle; the shots' Follow looks at it
function M.Place(env: any, at: Vector3, dir: Vector3?, spin: CFrame?)
	env.Rare.petAt = at
	local cf = CFrame.lookAt(at, at + (dir or V(0, 0, 1)))
	if spin then
		local h = env.PetSize.Y * 0.5
		cf = cf * CFrame.new(0, h, 0) * spin * CFrame.new(0, -h, 0)
	end
	env.PetAt(cf)
end

-- how much of a small thing that flies about may be there, 0..1, at a set point: nothing within `least` studs of the lens, and with `faces`
-- nothing nearer to it than the pet and the player either (2026-12-29: leaves and petals lay over the picture and over their faces)
function M.Clear(env: any, at: Vector3, least: number, faces: boolean?): number
	local eye = env.Space:PointToObjectSpace((workspace.CurrentCamera :: Camera).CFrame.Position)
	local d = (at - eye).Magnitude
	local from = least
	if faces then
		local pet = (env.Rare.petAt or env.Marks.Pet) - eye
		from = math.max(from, math.min(pet.Magnitude, 40), math.min((env.Marks.Avatar - eye).Magnitude, 40))
	end
	return math.clamp((d - from) / 3, 0, 1)
end

-- the little bounces after it lands at second `land`: how high it is off the ground
function M.Bounce(w: number, land: number, high: number): number
	local a, b = Kit.seg(w, land, land + 0.34), Kit.seg(w, land + 0.34, land + 0.55)
	return 4 * high * a * (1 - a) + 4 * high * 0.3 * b * (1 - b)
end

-- a light larger than a particle can be (those stop at 100 studs): a picture of light that always faces the lens. Shine sets
-- it every frame: where, how many studs across, how clear (1 = gone)
function M.Glow(set: any, picture: string?, color: Color3, bright: number): any
	local holder = set:Part("Glow", Vector3.one, nil, { Transparency = 1 })
	local gui = Instance.new("BillboardGui")
	gui.LightInfluence, gui.Brightness, gui.Enabled = 0, bright, false
	gui.Adornee = holder
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.Size = UDim2.fromScale(1, 1)
	im.Image, im.ImageColor3 = picture or "", color
	im.Parent = gui
	gui.Parent = holder
	return { Part = holder, Gui = gui, Image = im, Pivot = Vector3.zero, K = 1, Size = Vector3.one, Hidden = true }
end
function M.Shine(set: any, g: any, at: Vector3, studs: number, alpha: number)
	local on = alpha < 0.99 and studs > 0.1
	if g.Gui.Enabled ~= on then
		g.Gui.Enabled = on
	end
	if on then
		g.Gui.Size = UDim2.fromScale(studs, studs) -- a billboard's scale is studs
		g.Image.ImageTransparency = alpha
		set:Put(g, CFrame.new(at))
	end
end

-- grass and flowers over the plain, out to `reach` studs; none where the last shots look through
local JOINTS = { 9.95, 13.5, 19.8, 26.6, 30.2 } -- the rings of earth between the floor's stones (tools/art/reveal_garden.py, paving): grass comes up there, not through a stone
function M.Meadow(env: any, set: any, reach: number, petals: { Color3 }): { any }
	local list = {}
	local n = if env.Phone then 46 else 104
	for i = 1, n do
		local a = i * 2.399
		local d = 4.2 + (reach - 4.2) * (i / n) ^ 1.35
		if d < 31 then
			local joint = JOINTS[1]
			for _, r in JOINTS do
				joint = if math.abs(r - d) < math.abs(joint - d) then r else joint
			end
			d = joint
		end
		local x, z = d * math.sin(a), -d * math.cos(a)
		if not (x > -4 and x < 9 and z > 0.5 and z < 20) and (V(x, 0, z) - env.Marks.Avatar).Magnitude > 1.8 -- the lane the low lenses run through stays clear
			and (d > 31 or i % 3 ~= 1) and env.Plain.Free(x, z, 1.5) then -- fewer between the stones of the floor, none in what stands there
			local bloom = i % 3 == 0
			local k = (if bloom then 0.26 else 0.42) * (0.75 + 0.6 * Kit.rnd(i, 1)) * (1 + d / 46)
			table.insert(list, { d = d, k = k, cf = CFrame.new(x, -0.05, z) * CFrame.Angles(0, a * 3, 0), p = set:Piece(if bloom then "Bloom" else "Tuft", { World = "Shared", Scale = k,
				Color = if bloom then petals[i % #petals + 1] else Color3.fromRGB(126, 214, 86):Lerp(Color3.fromRGB(196, 232, 96), Kit.rnd(i, 2) * 0.6) }) })
		end
	end
	return list
end

-- the light's edge has reached `front` studs from the middle: what it has passed stands up
function M.Grow(set: any, list: { any }, front: number)
	for _, g in list do
		if not g.up and front > g.d then
			local u = Kit.back(front, g.d, g.d + 22, 2)
			g.up = front > g.d + 22
			set:Put(g.p, g.cf * CFrame.new(0, -5.2 * g.k * (1 - u), 0))
		end
	end
end

-- the ground of a tier, from the pack Floors: parts that take the colour `high` one after the other, `rate` times a second, so a
-- gust, a glint or a stream of light runs over it. flat = it is drawn on the ground, that high over it, and fades in; otherwise
-- it grows out of the ground
function M.Floor(set: any, names: { string }, low: Color3, high: Color3, rate: number, flat: number?): any
	local list = {}
	for i, name in names do
		list[i] = set:Piece(name, { World = "Floors", Color = low })
	end
	return { List = list, Low = low, High = high, Rate = rate, Flat = flat, Up = 0 }
end

-- w = the film's own seconds, up = 0..1 how much of the floor is there. Under Reduced Motion its light stands still
function M.Run(env: any, set: any, floor: any, w: number, up: number)
	for i, p in floor.List do
		if not p.Part then
			continue
		end
		if up <= 0 then
			set:Hide(p)
			continue
		end
		if floor.Up ~= up then
			-- no two parts in one plane, nor in one with the paving (up to 0.07) or the puddles (from 0.165): they would flicker
			set:Put(p, CFrame.new(0, if floor.Flat then floor.Flat + 0.015 * (i - 1) else 0.05 + (floor.Step or 0.025) * i - 1.7 * (1 - up), 0))
			p.Part.Transparency = if floor.Flat then 1 - up else 0
		end
		local u = 0.5 + 0.5 * math.sin(2 * math.pi * ((if env.Calm then 0.2 else w * floor.Rate) - (i - 1) / #floor.List))
		p.Part.Color = floor.Low:Lerp(floor.High, u * u)
	end
	floor.Up = up
end

-- clouds that drift by far behind the pet: `list` from Clouds, w = the film's own seconds
function M.Clouds(set: any, places: { { number } }, color: Color3): { any }
	local list = {}
	for i, c in places do
		list[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = c[4], Color = color }), at = V(c[1], c[2], c[3]), v = 2.4 - 0.5 * (i % 3) }
	end
	return list
end
function M.Drift(env: any, set: any, list: { any }, w: number, up: number)
	for i, q in list do
		if up <= 0 then
			set:Hide(q.p)
		else
			local t = if env.Calm then 0 else w
			set:Put(q.p, CFrame.new(q.at + V(q.v * t, 1.4 * math.sin(t * 0.5 + i) - 70 * (1 - up), 0)) * CFrame.Angles(0, i * 1.3 + 0.03 * t, 0))
		end
	end
end

return M
