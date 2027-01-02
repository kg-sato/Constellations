--!strict
-- AllOfThem (owner, 2026-12-24: "a unique cutscene where you rub your eyes and now there are all of them with their own cards
-- and rng numbers"): what follows the film of the first pet (Pets/RevealFilm) when more than one came. He drops on his seat,
-- looks again and rubs both eyes with his fists; the lids fall over the lens and part on a blur in which something scurries
-- about; they shut once more, and when they open he sees sharp: all of them in a row before him, stock-still. Then each hops in
-- its turn, its card comes up from behind the film's lower bar with its number running, the rarest last and loudest, and they
-- all hop together.
--   AllOfThem.Sorted(pets) -> a sorted copy, the rarest last
--   AllOfThem.New(o) -> row    o = { Env = RevealFilm's env, Pets = { the server's records }, D = the double or nil, Pvc, Ui(name, ...), From = the
--                              second it starts at (0; below it he still stands there) }
--   row.Step(dt)     every frame, dt on the film's clock      row.View() -> CFrame, fov      the lens, in the world
--   row.Skip() -> boolean      a tap: to the first card; the numbers run through whatever he taps (owner, 2027-01-01: "isnt skippable"), row.Counting
--                              says that they do; once all are told a tap ends it: true
--   row.MakeRoom()   the cards go up a little: two buttons stand under them now (UI/PenOffer)
--   row.Done   row.Shot (1 him, 2 the row)   row.Destroy()
--   row.Leave() -> { { Model, Size, X } }      the cards go, and the pets are the caller's to move (Pets/GreetWays)
-- It lasts 4 seconds and 1.3 for each pet, the cards by the clock on the wall (Faster Films hurry only what comes before them): the server leaves room for that (PetsConfig.Wake Row, RowPet and Rescue). Up to AT_ONCE pets
-- fill one picture; of more he sees them all first, then his eyes go along the row with the cards. Reduced Motion: no lids and no
-- blur, the row simply stands there and the cards come in their places one by one.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Pets = script.Parent :: Instance
local Client = Pets.Parent :: Instance
local function need(parent: Instance, name: string): any
	return require(parent:WaitForChild(name) :: ModuleScript) :: any
end
local PetsConfig = need(ReplicatedStorage:WaitForChild("Config"), "PetsConfig")
local LuckMath = need(ReplicatedStorage:WaitForChild("Shared"), "LuckMath")
local UITheme = need(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"), "UITheme")
local PetCard = need(Client:WaitForChild("UI"), "PetCard")
local PenOffer = need(Client:WaitForChild("UI"), "PenOffer")
local FilmSpeed = need(Client:WaitForChild("Cine"), "FilmSpeed")
local FXKit = need(Client:WaitForChild("Flight"), "FXKit")
local BodyPose = need(Client:WaitForChild("Flight"), "BodyPose")

local AllOfThem = {}

local V = Vector3.new
local SHUT, SHARP, FIRST, EACH, COUNT = 1.44, 2.06, 2.5, 1.3, 1.2 -- seconds: behind the lids the lens becomes his eyes; the pets stand; the first card; from one to the next, a number's count
local LIDS = { { 1.26, 1 }, { 1.42, 0 }, { 1.5, 0 }, { 1.66, 0.36 }, { 1.84, 0.3 }, { 1.97, 0 }, { SHARP, 0 }, { 2.32, 1 } } -- second, how far open
local BLUR = { { 1.2, 0 }, { 1.42, 22 }, { 1.84, 18 }, { SHARP, 12 }, { 2.36, 0 } }
local TAN = 12 / 30 -- half the picture's height, one stud away: a 30 mm lens
local EYE, FEET = 1.4, 0.585 -- how high his eyes are, for he sits; where in the picture the pets' front feet stand
local WIDE, TALL = 0.86, 0.47 -- how much of the picture the row may take across, and the tallest pet upward
local ALONE = { Wide = 0.94, Tall = 0.62, Feet = 0.8 } -- before the cards come they have the whole picture: the lens is close and low (2026-12-29: small pets over empty paving)
local NEAR, FAR = 7.4, 13 -- studs from one pet to the next
local ROOM = 60 -- no longer row: the smallest floor of the worlds is 70 studs across
local AT_ONCE = 4
local CARDS, FOOT, HUNG = 0.607, 0.893, 0.862 -- the cards' upper and lower edge; HUNG where a rare world's border hangs into the picture
local RISE = 0.3
local SEAT, ACROSS = V(0, 0, 2), math.rad(14) -- where he sits, how far to the side of his face the lens stands
local BELOW = CFrame.new(0, -260, 0) * CFrame.Angles(0, math.pi, 0) -- under the plain, where nobody sees them get ready

local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.rubSeat = { Root = K(6), RootDrop = V(1), Waist = K(-8), Neck = K(-12), LArm = K(88, -16, 48), RArm = K(88, 16, -48), LElbow = K(108), RElbow = K(108),
	LLeg = K(84, 0, -16), RLeg = K(84, 0, 16), LKnee = K(-10), RKnee = K(-10) }
BodyPose.REACTIONS.rubTwice = { Loop = 4, { "seated", 0.42, Add = { Neck = K(8), Waist = K(6) } }, { "seated", 0.16, "out", Add = { Neck = K(-6, 14) } }, { "rubSeat", 0.22, "over" },
	{ "rubSeat", 0.14, Add = { LArm = K(-7, 0, -12), RArm = K(7, 0, -9), Neck = K(-4, 0, 9), Waist = K(-3, 0, 3) } },
	{ "rubSeat", 0.14, Add = { LArm = K(7, 0, 9), RArm = K(-7, 0, 12), Neck = K(-4, 0, -9), Waist = K(-3, 0, -3) } } }

local function along(points: { { number } }, t: number): number
	for i = #points, 1, -1 do
		local a, b = points[i], points[i + 1]
		if t >= a[1] then
			local u = if b then (t - a[1]) / (b[1] - a[1]) else 0
			return if b then a[2] + (b[2] - a[2]) * u * u * (3 - 2 * u) else a[2]
		end
	end
	return points[1][2]
end

local function tierOf(pet: any): any
	return PetsConfig.Rarities[pet.Rarity] or PetsConfig.Rarities.Common
end

function AllOfThem.Sorted(pets: { any }): { any }
	local rows = {}
	for i, pet in pets do
		local n = tonumber(pet.OneIn)
		rows[i] = { Pet = pet, Tier = tierOf(pet).Tier, N = if n then LuckMath.ShownOneIn(n, pet) else 0, I = i }
	end
	table.sort(rows, function(a, b)
		if a.Tier ~= b.Tier then
			return a.Tier < b.Tier
		elseif a.N ~= b.N then
			return a.N < b.N
		end
		return a.I < b.I
	end)
	for i, row in rows do
		rows[i] = row.Pet
	end
	return rows
end

function AllOfThem.New(o: any): any
	local env, pvc, ui, D = o.Env, o.Pvc, o.Ui, o.D
	env.Set.Sweep()
	local SPACE: CFrame, calm: boolean = env.Space, env.Calm
	local list: { any } = {}
	for i, pet in AllOfThem.Sorted(o.Pets) do
		list[i] = { Data = pet, Rar = tierOf(pet), X = 0, Side = if i % 2 == 0 then 1 else -1 }
	end
	local n = #list
	local LAST = 4 + EACH * n
	local T: number = if calm then SHARP elseif D then o.From or 0 else LIDS[1][1]
	local row: any = { Done = false, Counting = false, Shot = if calm then 2 else 1 }
	local room, roomy = false, 0 -- how far the cards have gone up for the buttons

	local gui = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "AllOfThem", 50) -- under a film's bars, its lids and the clouds
	gui.ScreenInsets = Enum.ScreenInsets.None
	local function aspect(): number
		local a = gui.AbsoluteSize
		return if a.Y > 0 then a.X / a.Y else 16 / 9
	end
	local blur: BlurEffect? = nil
	if not calm and not FXKit.low() then
		local b = Instance.new("BlurEffect")
		b.Name, b.Size, b.Parent = "AllOfThemBlur", 0, Lighting
		blur = b
	end

	-- small things the film left lying in the picture step out of it; what is as large as a floor stays
	local function clear(half: number, back: number, front: number)
		local inv = SPACE:Inverse()
		for _, p in env.Folder:GetDescendants() do
			if p:IsA("BasePart") and math.max(p.Size.X, p.Size.Y, p.Size.Z) < 60 and not (D and p:IsDescendantOf(D.Model)) then
				local cf, s = inv * p.CFrame, p.Size / 2
				local at, r, u, b = cf.Position, cf.RightVector, cf.UpVector, cf.LookVector
				local reach = V(math.abs(r.X) * s.X + math.abs(u.X) * s.Y + math.abs(b.X) * s.Z, math.abs(r.Y) * s.X + math.abs(u.Y) * s.Y + math.abs(b.Y) * s.Z,
					math.abs(r.Z) * s.X + math.abs(u.Z) * s.Y + math.abs(b.Z) * s.Z)
				if math.abs(at.X) - reach.X < half and at.Y + reach.Y > 0.6 and at.Y - reach.Y < 14 and at.Z + reach.Z > back and at.Z - reach.Z < front then
					p.LocalTransparencyModifier = 1
				end
			end
		end
	end

	------------------------------------------------------------------------------------------------ the pets and their cards
	local built, placed, still, shown = 0, false, false, 0
	local most = ROOM / math.max(n - 1, 1) -- studs from one to the next that the floor has room for
	local cell, high = NEAR, 1
	local feet = ALONE.Feet
	local lensX, sees, punch, cheer = 0, 10, 0, math.huge -- the lens: its place along the row, how many studs it sees from top to bottom
	local function spawn(data: any): Model?
		return pvc.SpawnAerialPet(data, SPACE * BELOW, 0, { Walk = true, GroundY = SPACE.Y, MinSpan = 3.6 })
	end
	local function build()
		built += 1
		local q = list[built]
		local data = table.clone(q.Data)
		data.Scale = PetsConfig.BesideScale(data.SpeciesId, tonumber(data.Scale) or 1)
		local m = spawn(data)
		if m then
			local _, size = m:GetBoundingBox()
			local k = math.min(1, 0.92 * math.min(FAR, most) / size.X, 15 / size.Y)
			if k < 0.98 then -- a giant still towers over the others, but it leaves its neighbours their places
				pvc.RemoveRevealPet(m)
				data.Scale *= k
				m, size = spawn(data), size * k
			end
			if m then
				pvc.SetRevealAir(m, true) -- no shadow on the ground yet
				q.Model, q.Size = m, size
			end
		end
		q.Card = PetCard.Small(gui, q.Data)
	end
	-- what the lens goes to: all of them, then the few round the running card
	local function goal(): (number, number)
		local cells = math.clamp(n, 2.5, AT_ONCE)
		local x = 0
		if n > AT_ONCE then
			if shown == 0 then
				cells = n
			else
				x = (math.clamp(shown, 2.5, n - 1.5) - (n + 1) / 2) * cell
			end
		end
		if shown == 0 then
			return x, math.max(cell * (cells - 0.25) / (ALONE.Wide * aspect()), high / ALONE.Tall)
		end
		return x, math.max(cell * cells / (WIDE * aspect()), high / TALL)
	end
	local function stand(q: any, u: number)
		local m = q.Model
		if not m then
			return
		end
		local far = sees / (2 * TAN)
		local eye = if n > AT_ONCE then math.clamp(q.X, -(n / 2 - 2) * cell, (n / 2 - 2) * cell) else 0 -- from where he looks at this one
		-- the noses stand in one line, and each over the middle of its card although its body lies farther back
		local home = V(eye + (q.X - eye) * (1 + 0.3 * q.Size.Z / far), 0, -q.Size.Z / 2)
		if u >= 1 then
			pvc.MoveRevealPet(m, SPACE * CFrame.lookAt(home, V(eye + (home.X - eye) * 0.4, 0, far)), true)
			return
		end
		local at = home + V(q.Side * cell * 1.3, 0, -2.5) * (1 - u) + V(0, 0.9 * math.abs(math.sin(u * 2 * math.pi)), 0)
		pvc.MoveRevealPet(m, SPACE * CFrame.lookAt(at, at + V(-q.Side, 0, 0.35)), true)
	end
	local function look(at: Vector3, but: any?)
		for _, q in list do
			if q.Model and q ~= but then
				pvc.SetRevealLook(q.Model, SPACE * at)
			end
		end
	end
	local function lens(): Vector3
		return V(lensX, EYE, sees / (2 * TAN))
	end
	local function hop(q: any)
		if q.Model then
			pvc.SetRevealPose(q.Model, "hop", 0.5)
		end
	end
	-- behind the lids: they come up from below, the widest says how far apart they stand
	local function place()
		placed = true
		local wide, deep = 0, 0
		for _, q in list do
			if q.Model then
				wide, high, deep = math.max(wide, q.Size.X), math.max(high, q.Size.Y), math.max(deep, q.Size.Z)
				pvc.SetRevealAir(q.Model, false)
			end
		end
		cell = math.min(math.clamp(1.12 * wide, NEAR, FAR), most)
		-- a tall one sends the lens far back: then they stand as far apart as their cards can use
		cell = math.clamp(math.min(2 * (FOOT - CARDS), WIDE * aspect() / math.clamp(n, 2.5, AT_ONCE)) * high / TALL, cell, most)
		for i, q in list do
			q.X = (i - (n + 1) / 2) * cell
		end
		lensX, sees = goal()
		clear((n / 2 + 1) * cell, -deep - 2, sees / (2 * TAN) + 2)
		if D then
			D.At(BELOW) -- the lens is his eyes now
		end
		row.Shot = 2
	end

	------------------------------------------------------------------------------------------------ one card after the other
	local function land(k: number)
		local q = list[k]
		local tier = (q.Rar.Tier - 1) / 12
		env.Sfx("RevealPop", { Volume = 0.45 + 0.2 * tier, Pitch = 0.95 + 0.05 * k })
		if k < n then
			return
		end
		row.Counting = false
		ui("TapSkips", true)
		punch = if calm then 0 else 0.05 + 0.06 * tier
		env.Flash(q.Rar.Color, 0.14 + 0.14 * tier)
		env.Shake(0.5 + 1.1 * tier, 0.3 + 0.2 * tier)
		env.Sfx("HitBoom", { Volume = 0.25 + 0.4 * tier })
		if q.Model then
			env.Stage.Shockwave(SPACE * V(q.X, 0.3, -q.Size.Z / 2), q.Rar.Color, 9 + 5 * tier, 0.6)
			pvc.PlayRevealBurst(SPACE * V(q.X, 0.5 * q.Size.Y, -q.Size.Z), q.Data.Rarity, 0.35)
		end
		cheer = T + 0.3
	end
	local function show(k: number)
		shown = k
		if not row.Counting then
			row.Counting = true
			ui("TapSkips", false)
		end
		local q, last = list[k], k == n
		q.At = if calm then -math.huge else T
		q.Card.Card.Visible = true
		env.Sfx("BannerSlam", { Volume = 0.3, Pitch = 1.15 + 0.04 * k })
		if q.Model then
			hop(q)
			env.Sfx("PetGreet", { Volume = 0.25, Pitch = math.clamp(1.4 - 0.07 * q.Size.Y, 0.75, 1.25) }) -- the bigger, the deeper
			look(V(q.X, 0.7 * q.Size.Y, 0), q)
			pvc.SetRevealLook(q.Model, SPACE * lens())
		end
		local odds = q.Card.Odds
		if not odds then
			land(k)
			return
		end
		local heard = 0
		odds.Count(q.Card.OneIn, if last then 1.45 else COUNT, function(i: number, all: number)
			if i >= all then
				land(k)
			elseif os.clock() - heard > 0.07 then
				heard = os.clock()
				env.Sfx("TimingTick", { Volume = 0.16 + 0.14 * i / all, Pitch = 0.95 + 0.75 * i / all })
			end
		end)
	end
	local function arrange()
		local a = gui.AbsoluteSize
		if a.Y < 1 or cell <= 0 then
			return
		end
		local across = cell / (sees * aspect()) -- from one to the next, of the picture's width
		local foot = if env.Rare and env.Rare.set and env.Rare.set.Edges then HUNG else FOOT
		local tall = foot + (PenOffer.Top() - 0.015 - foot) * roomy - CARDS
		local w = math.min(0.95 * across * a.X, 1.9 * tall * a.Y)
		local h = math.min(tall * a.Y, w / 1.5)
		local rim = env.Rare and env.Rare.set and env.Rare.set.Rim
		for _, q in list do
			if q.At then
				if rim then
					rim.Low = true
				end
				local u = math.clamp((T - q.At) / RISE, 0, 1) - 1
				local under = -2.2 * u * u * u - 1.2 * u * u -- 1 .. 0, and a little past it
				q.Card.Card.Size = UDim2.fromScale(w / a.X, h / a.Y)
				q.Card.Card.Position = UDim2.fromScale(0.5 + (q.X - lensX) / (sees * aspect()), CARDS + 0.5 * h / a.Y + under * (1 - CARDS))
			end
		end
	end

	------------------------------------------------------------------------------------------------ him, before the lids fall
	local beats: { any } = {}
	local function beat(at: number, fn: () -> ())
		table.insert(beats, { At = at, Do = fn })
	end
	local function sound(at: number, key: string, volume: number, pitch: number)
		beat(at, function()
			env.Sfx(key, { Volume = volume, Pitch = pitch })
		end)
	end
	if D and not calm then
		clear(5, -3, 16)
		D.At(CFrame.lookAt(SEAT, SEAT + V(0.2, 0, 1)))
		D.Wings("fold", true)
		D.Gaze(nil)
		D.Tremble(0)
		D.Face("awe")
		beat(0, function()
			D.Act("rubTwice")
		end)
		beat(0.42, function() -- once he sits: over his head as he jumped they were cut off by the film's bar
			D.Mark("shock", function(): Vector3
				return D.HeadAt() - V(0, 0.6, 0)
			end)
		end)
		sound(0.34, "BodyThud", 0.32, 1.25)
		beat(0.62, function()
			D.Face("wince")
		end)
		for i = 0, 2 do
			sound(0.72 + 0.28 * i, "ClothRush", 0.3, 1.5)
		end
	end
	if not calm then
		for i = 0, 4 do -- somebody scurries about
			sound(1.5 + 0.09 * i, "PawStep", 0.4, 1 + 0.12 * (i % 3))
		end
		sound(2, "ClothRush", 0.3, 1.5)
	end

	function row.View(): (CFrame, number)
		if row.Shot == 1 then
			local tall = D and D.Height or 5.4
			local u = math.clamp(T / SHUT, 0, 1)
			local far = env.Dist(0.72 * tall, 45, 0.62) * (1 - 0.07 * u * (2 - u))
			local at = SEAT + V(math.sin(ACROSS) * far, 0.44 * tall, math.cos(ACROSS) * far)
			return SPACE * CFrame.lookAt(at, SEAT + V(0, 0.44 * tall, 0)), math.deg(2 * math.atan(12 / 45)) -- (air over his head for the strokes)
		end
		local at = lens()
		return SPACE * CFrame.new(at) * CFrame.Angles(math.atan(2 * (feet - 0.5) * TAN) - math.atan(EYE / at.Z), 0, 0), math.deg(2 * math.atan(TAN)) * (1 - punch)
	end

	function row.Step(dt: number)
		if T >= FIRST then
			dt /= FilmSpeed.Rate()
		end
		T += dt
		while beats[1] and T >= beats[1].At do
			table.remove(beats, 1).Do()
		end
		if built < n then
			build() -- one a frame
			while T >= SHUT and built < n do
				build()
			end
		end
		if T >= SHUT and not placed then
			place()
		end
		if not placed then
			ui("Lids", along(LIDS, T))
			return
		end
		if not still then
			still = T >= SHARP
			for i, q in list do
				stand(q, if still then 1 else math.clamp((T - 1.46 - 0.03 * (i % 4)) / 0.42, 0, 1))
			end
			if still then
				look(lens())
			end
		end
		while shown < n and T >= FIRST + EACH * shown do
			show(shown + 1)
		end
		if T >= cheer then
			cheer = math.huge
			look(lens())
			for _, q in list do
				hop(q)
			end
			env.Sfx("CrowdPets", { Volume = 0.6 })
		end
		local x, s = goal()
		local k = 1 - math.exp(-dt * 7)
		lensX += (x - lensX) * k
		sees += (s - sees) * k
		feet += ((if shown == 0 then ALONE.Feet else FEET) - feet) * k
		roomy += ((if room then 1 else 0) - roomy) * k
		punch *= math.exp(-dt * 8)
		arrange()
		if not calm then
			ui("Lids", along(LIDS, T))
		end
		if blur then
			blur.Size = along(BLUR, T)
			blur.Enabled = blur.Size > 0.1
		end
		row.Done = row.Done or T >= LAST
	end

	function row.Skip(): boolean
		if shown == n and not row.Counting then
			T = math.max(T, LAST)
			return true
		elseif T >= FIRST then
			return false
		end
		env.Sfx("FilmEnd")
		table.clear(beats)
		while built < n do
			build()
		end
		if not placed then
			place()
		end
		T = FIRST
		if not still then
			still = true
			for _, q in list do
				stand(q, 1)
			end
			look(lens())
		end
		return false
	end
	function row.MakeRoom()
		room = true
	end

	function row.Leave(): { any }
		ui("Lids", 1)
		if blur then
			blur.Enabled = false
		end
		for _, q in list do
			if q.Card then
				q.Card.Destroy()
				q.Card = nil
			end
		end
		return list
	end
	function row.Destroy()
		row.Leave()
		if blur then
			blur:Destroy()
		end
		gui:Destroy()
	end

	row.Step(0)
	return row
end

return AllOfThem
