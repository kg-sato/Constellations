--!nocheck
-- RevealPlace (28 December; the owner on the Winter Egg: "Have the area transform to how the actual reveals for mingame pets look"): the world of a
-- rarity (Pets/RevealWorlds) without its film, as a place that another film stands in and changes into. The world runs its own code from its own
-- seconds, so its sky, light, ground, landmarks, sounds and bursts are those of the flights' reveals and nothing is built twice. Left out are the storm
-- and the ruined garden round it, the cloud, the black bars' edges, and all that the world does with the player and the pet: they are the film's own.
--   local place = RevealPlace.New({ Space = CFrame of the creature's feet (the lens at +Z), Rarity, SpeciesId, Size = its box, Avatar = where he stands (in
--       Space), Down = how far under its feet the old ground lies around them, Way, Tone = { piece of the world = its colour here }, Pvc, Scale = its scale, Calm,
--       Phone, Many = other creatures stand there too: a lighter place, Sfx = fn(key, opts), Shake = fn(m, s) })
--     Way = { { t, shot, second, rate }, ... }: from second t of the change on the world is at that second of that shot of its own film (Kit.Plan's names),
--       and runs on from there `rate` times as fast
--   place.Ready               its world is built (New goes on in the background)
--   place.Step(t, dt, film)   every frame from RevealPlace.AHEAD seconds before Way[1][1] on; film = the one that runs (Cine/Film), whose lens it is seen
--                             through. From t = 0 on the new ground runs out over the old one, and then comes up to the creature's feet; false while the
--                             world is not built
--   RevealPlace.Rise(t)       how far up it has come, 0..1: what stands on the old ground goes up with it
--   place.Destroy()           everything goes, the sky and the light with it
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Pets = script.Parent
local Client = Pets.Parent
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Film = require(Client:WaitForChild("Cine"):WaitForChild("Film"))
local FilmSpeed = require(Client:WaitForChild("Cine"):WaitForChild("FilmSpeed"))
local RevealSet = require(Pets:WaitForChild("RevealSet"))
local RevealStage = require(Pets:WaitForChild("RevealStage"))

local M = {}
local V = Vector3.new
local FAST = 130 -- studs a second the new ground runs
M.AHEAD = 0.4 -- seconds before its world begins its sky is asked for: the engine shows a new one up to that much later, but turns the old one at once
local RUIN = { "Storm", "Columns", "Rubble", "Crater", "Water" } -- of the flights' own place
local GROUND = { "Ground", "Floor" }
local GIANT = { Secret = true } -- the worlds whose spirit, a second and larger copy of the creature, is the scene; in the others it stays away

-- how deep under its place a piece lies while it spreads: smaller than it is, a ground reaches under what will lie beside it, and two tops in one plane flicker
local DEEP = { Plain = 2.5, Core = 1.5, Paving = 0.8 }

local function nothing() end

function M.Rise(t)
	local u = math.clamp((t - 0.25) / 0.25, 0, 1)
	return u * u * (3 - 2 * u)
end

function M.New(o)
	local space, rarity = o.Space, PetsConfig.Like(o.Rarity)
	local rar = PetsConfig.Rarities[rarity]
	local set = RevealSet.New(space, o.Calm, o.Phone)
	local place = { Ready = false, On = false }
	local plain, folder = set.Plain, set.Folder
	folder.Parent = nil
	for _, g in RUIN do
		plain.Show(false, g)
	end
	for _, g in GROUND do
		plain.Show(false, g)
	end
	for i, p in plain.Floor do
		if p.Name == "Basin" then
			table.remove(plain.Floor, i):Destroy()
			break
		end
	end
	-- the storm is not there: it cannot part, and no lightning of it lights the ground
	local clear = set.Open
	function set.Open()
		clear(1)
	end
	set.Strike, set.Glow = nothing, nothing

	local quick, sky, light = false, nil, nil -- while the world jumps ahead, of the skies and the lights on the way only the last ones come
	local due = 0 -- the second from which the sky may turn its own way
	-- Low: there are no puddles here and three pets stand in the middle of it, so what lies over the puddles elsewhere lies lower
	local env = { Low = true, Space = space, Folder = folder, Calm = o.Calm, Short = false, Phone = o.Phone or o.Many, SpeciesId = o.SpeciesId, Rarity = rarity, Tier = rar.Tier, Color = rar.Color, Data = {},
		Plain = plain, Set = set, Stage = RevealStage, Rate = 1, Pace = 1, PetSize = o.Size, Marks = { Cloud = V(0, 2.1, 0), Pet = Vector3.zero, Avatar = o.Avatar },
		Take = { N = 0, Exit = "own", End = {}, Place = { Far = {} } }, Prop = set.Prop, Shake = o.Shake }
	for _, name in { "AvatarAt", "Act", "Mark", "Gaze", "Wings", "Tremble", "Face", "PetAir", "PetLook", "PetBlack", "PetTrick", "PetMove", "Card", "Flash", "Veil", "Punch", "After", "OnBeat" } do
		env[name] = nothing
	end
	env.Avatar = { Height = 5.4, Head = function()
		return space * (o.Avatar + V(0, 4.7, 0))
	end, Hand = function()
		return space * (o.Avatar + V(0.6, 3, 0.4))
	end }
	env.Cloud = setmetatable({ Core = function()
		return env.Marks.Cloud
	end }, { __index = function()
		return nothing
	end })
	function env.At(v)
		return space * v
	end
	function env.AtCF(cf)
		return space * cf
	end
	function env.Dist(height, mm, share)
		return mm * height / (24 * share)
	end
	function env.Either(a)
		return a
	end
	function env.Light(values, seconds)
		if quick then
			light = values
		else
			set.Light(values, seconds)
		end
	end
	function env.Sky(name, turn)
		if quick then
			sky = { name, turn }
		else
			sky = nil
			set.Sky(name, turn)
		end
	end
	function env.Sfx(key, opts)
		if opts and (opts.Land or opts.For) then -- they were counted for a film at its own speed
			opts = table.clone(opts)
			opts.Land, opts.For = opts.Land and opts.Land / FilmSpeed.Rate(), opts.For and opts.For / FilmSpeed.Rate()
		end
		o.Sfx(key, opts)
	end
	-- the spirit: a creature of its own that only the world leads
	local twins = {}
	function env.Twin(times)
		if not GIANT[rarity] then
			return nil
		end
		local m = o.Pvc.SpawnAerialPet({ SpeciesId = o.SpeciesId, Rarity = "Common", Scale = o.Scale * times, MutMod = "None" }, space * CFrame.new(0, -2000, 0), 0, { Walk = true, GroundY = -3000 })
		if m then
			twins[m] = m.Parent
			o.Pvc.SetRevealAir(m, true)
			m.Parent = nil
		end
		return m
	end
	function env.PetAt(cf, m)
		if m then
			o.Pvc.MoveRevealPet(m, space * cf, true)
		end
	end
	function env.PetShow(on, m)
		if m then
			m.Parent = if on then twins[m] else nil
		end
	end
	function env.PetPose(name, seconds, m)
		if m then
			o.Pvc.SetRevealPose(m, name, seconds)
		end
	end

	local film, at = nil, {} -- the world's own film, and when its shots begin
	local gone = false
	task.spawn(function()
		local world = require(Pets:WaitForChild("RevealWorlds"):WaitForChild(rarity))
		place.World = world
		env.Pet = o.Pvc.BuildPetModel(o.SpeciesId, o.Scale, "None", true) -- never seen: from Legendary up the worlds measure the creature (RevealWorlds/LookUp), and the egg's has not hatched yet
		world.Prepare(env)
		local made = world.Film(env, false)
		for _, s in made.Shots do
			at[s.Name] = s.At
		end
		local cues = {}
		for _, c in made.Cues do -- Divine: the sign is seen from straight above only, and it takes the ground away
			if not (at.sigil and c.At >= at.sigil and c.At < at.breath) then
				table.insert(cues, c)
			end
		end
		local kit = require(Pets.RevealWorlds:WaitForChild("RareWorldKit"))
		kit.Row(env) -- what stands on its horizon stands straight behind the creature, and no sea mirrors the two
		local own = env.Rare.set
		for _, im in own.Edges or {} do -- the bars are not the flights'
			im:Destroy()
		end
		own.Rim = nil
		if env.Rare.eye and env.Rare.eye.Part then -- (the owner took the eye out of three of the flights' reveals: this film has none)
			env.Rare.eye.Part.Transparency = 1
		end
		for name, color in o.Tone or {} do
			env.Rare[name].Part.Color = color
		end
		if own.Glass then
			own.Glass.Parent = nil
		end
		film = Film.new({ Space = space, Shots = made.Shots, Cues = cues, Length = world.Length, Calm = o.Calm, Pace = 1, Sfx = env.Sfx, Shake = o.Shake })
		film.Top = 1 -- (the film that leads it goes at the player's speed already)
		pcall(function()
			local list = { folder, ReplicatedStorage.Assets.RevealWorlds[rarity] }
			for _, g in { "Ground", "Floor", "Far" } do
				table.move(plain[g], 1, #plain[g], #list + 1, list)
			end
			ContentProvider:PreloadAsync(list)
		end)
		if not gone then
			if set.Mist then
				set.Mist.Enabled = false
			end
			folder.Parent = workspace -- its pieces wait far above: straight from nowhere they came in some frames late
			place.Ready = true
		end
	end)

	-- the ground runs out from under its feet: every piece of it grows from the middle
	local grown = {}
	local function grow(p, front, low)
		local g = grown[p]
		if not g then
			local at0 = space:ToObjectSpace(p.CFrame)
			g = { size = p.Size, at = at0, reach = 0.5 * math.max(p.Size.X, p.Size.Z) + (at0.Position * V(1, 0, 1)).Magnitude }
			grown[p] = g
		end
		local u = math.clamp(front / g.reach, 0.02, 1)
		if g.u ~= u or g.low ~= low then
			g.u, g.low = u, low
			p.Size = g.size * V(u, 1, u)
			p.CFrame = space * (g.at.Rotation + g.at.Position * V(u, 1, u) + V(0, low - (1 - u) * (DEEP[p.Name] or 0.5), 0))
			if plain.Home[p] then -- (RevealSet takes the floor away when the rock under it has moved from its home)
				plain.Home[p] = p.CFrame
			end
		end
	end

	local function jump(to)
		quick = true
		film:Jump(to)
		quick = false
	end
	local function step(t, dt, lens)
		local way, n = o.Way, 1
		if not place.Taken then
			place.Taken = true
			local was = Lighting:FindFirstChildOfClass("Sky")
			local turned = was and was.SkyboxOrientation
			set.Take()
			RevealStage.Open(rarity, o.Calm)
			film.View = function() -- the picture that comes next, asked through a stand-in: the film keeps no trace of it (as RareWorldKit's Flush)
				local ask = setmetatable({ viewT = lens.Real }, { __index = lens })
				return ask:View()
			end
			jump(at[way[1][2]] + way[1][3])
			if sky then -- turned as the old one, which is still to be seen
				set.Sky(sky[1], turned)
				due = t + M.AHEAD
			end
		end
		if t < way[1][1] then
			return
		end
		if not place.On then
			place.On = true
			if set.Mist then
				set.Mist.Enabled = true
			end
			clear(1)
		end
		for i, l in way do
			if t >= l[1] then
				n = i
			end
		end
		local l = way[n]
		local to = at[l[2]] + l[3] + math.max(t - l[1], 0) * l[4]
		if to - film.T > 0.3 then
			jump(to)
		end
		if sky and t >= due then
			set.Sky(sky[1], sky[2])
			sky = nil
		end
		if light then
			set.Light(light, if o.Calm then 0 else 0.35)
			light = nil
		end
		film.o.Pace = 1 / l[4]
		film:Step(dt)
		local r = env.Rare
		if (t >= 0 or o.Calm) and not place.Laid then
			place.Laid = true
			for _, g in GROUND do
				plain.Show(not r.flood, g)
			end
			if not o.Calm then -- the wave of its colour that the ground comes with, over the walls too
				RevealStage.Shockwave(space * V(0, 0.4, 0), rar.Color, 48, 0.7)
				set.Wave(rar.Color, 1, FAST)
			end
		end
		place.World.Step(env, film, dt * l[4])
		if place.Laid then
			local front = if o.Calm then 1e4 else 6 + FAST * t
			local low = if o.Calm then 0 else -o.Down * (1 - M.Rise(t))
			if r.flood then -- a sea rises in place of a ground that runs
				r.water.Part.CFrame += V(0, low, 0)
			else
				for _, g in GROUND do
					for _, p in plain[g] do
						grow(p, front, low)
					end
				end
				for _, name in { "marble", "rays", "spiral" } do
					for _, p in r[name] and r[name].List or {} do
						if p.Part and not p.Hidden then
							grow(p.Part, front, low)
						end
					end
				end
			end
		end
		set.Step(dt, lens.view)
	end
	local said = false
	function place.Step(t, dt, lens)
		if not place.Ready then
			return false
		end
		local ok, err = pcall(step, t, dt, lens) -- a fault in a world must not stop the film of an egg that was paid for
		if not ok and not said then
			said = true
			warn("[RevealPlace] " .. rarity .. ": " .. tostring(err))
		end
		return true
	end

	function place.Destroy()
		gone = true
		if place.World and env.Rare then
			pcall(place.World.Clean, env)
		end
		if env.Pet then
			env.Pet:Destroy()
		end
		for m, home in twins do
			m.Parent = home
			o.Pvc.RemoveRevealPet(m)
		end
		if place.Taken then
			RevealStage.End()
		end
		set.Destroy()
	end
	return place
end

return M
