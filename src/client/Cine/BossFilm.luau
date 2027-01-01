--!nocheck
-- Cine/BossFilm (31 December 2026, docs/BOSS_FILMS.md; owner: "Can you do something like this where it feels less like a monster pet anymore and more like a boss"):
-- the door to the entrances of the bosses (Cine/SetsBoss). Three films of the game have one in them:
--   a Winter Egg     Cinematics "Eggs":   the place, his hand on the egg and its answers; as it opens, the entrance; of several eggs the row after it (SetsEgg)
--   a bundle's pet   Cinematics "Bundle": the entrance, then the pet beside him with what else he bought (SetsBundle)
--   a rescued pet    Pets/RevealFilm:     the knocks, then the entrance in place of the world's long film; the world shows its last picture after it
-- A boss has one when its way (Cine/BossWays/<Id>) and its models (Assets.FilmSets, pack SetBoss<Id>) are there. Its models and skies load when it is known who comes
-- (Load), never at the start of the game, and leave the memory with the set. Did they not come in time, all three go on with the film they had before.
-- A tap goes to the entrance's last picture, a second one ends it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local BossFilm = {}

-- its way, nil when it has none or one that does not load
local function wayOf(id)
	local ways = script.Parent:FindFirstChild("BossWays")
	local m = ways and ways:FindFirstChild(id or "")
	if not m then
		return nil
	end
	local ok, way = pcall(require, m)
	if not ok then
		warn("[BossFilm] " .. id .. " failed to load: " .. tostring(way))
	end
	return if ok then way else nil
end

function BossFilm.Has(id)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local sets = assets and assets:FindFirstChild("FilmSets")
	return id ~= nil and sets ~= nil and sets:FindFirstChild(id .. "Body") ~= nil and sets:FindFirstChild(id .. "Sign") ~= nil and Sets.Ready() and wayOf(id) ~= nil
end

function BossFilm.Load(id)
	if not BossFilm.Has(id) then
		return
	end
	task.spawn(function()
		local list = wayOf(id).Pictures()
		for _, m in ReplicatedStorage.Assets.FilmSets:GetChildren() do
			if m:GetAttribute("Pack") == "Boss" .. id then
				for _, d in m:GetDescendants() do
					if d:IsA("MeshPart") then
						table.insert(list, d)
					end
				end
			end
		end
		FXKit.load(list)
	end)
end

-- whose entrance it is, of these pets in this film
local function bossOf(film, pets)
	local pet = if film.Boss then film.Boss(pets) else pets[1]
	return if pet and BossFilm.Has(pet.SpeciesId) then pet else nil
end

function BossFilm.LoadFor(film, pets)
	local pet = film and bossOf(film, pets or {})
	if pet then
		BossFilm.Load(pet.SpeciesId)
	end
end

local function entrance()
	return require(script.Parent:WaitForChild("SetsBoss"))
end

-- the film of an egg or a bundle (st: Cinematics' stage) with the entrance in it; returns what Sets.Run does
function BossFilm.Run(st, film, short)
	local pet = if short or film.Slot == "Boss" then nil else bossOf(film, st.data.Pets or {})
	if not pet then
		return Sets.Run(st, film, short)
	end
	local all, how = st.data, "end"
	local function part(F, name, goesOn, data)
		st.part, st.goesOn, st.data = name, goesOn, data or all
		local got = Sets.Run(st, F, false)
		st.within, st.data = true, all
		how = if got == "end" or got == "late" then how else got
		if got == "skip" and goesOn and st.stop == nil then
			st.stop = "skip" -- the next one opens on its last picture
		end
		return got
	end
	local egg = film.Boss ~= nil
	if egg and part(film, "before", true) == "abort" then
		return "abort"
	end
	local got = part(entrance(), nil, not egg or #all.Pets > 1, { Pets = { pet } })
	if got == "late" then
		part(film, if egg then "late" else nil, false)
	elseif got ~= "abort" and (not egg or #all.Pets > 1) then
		part(film, "after", false)
	end
	return how
end

-- the entrance alone in the middle of a pet's reveal (Pets/RevealFilm), behind the shut cloud cover there and back. o: Pvc, Ui (UI/RevealUI), Cam (CameraController), State, Calm.
-- Run() yields and returns "end" | "skip" | "late" | "abort"; stop = "skip" is his tap; Cut() ends it at once and puts everything back
function BossFilm.Stage(pet, o)
	local st = { data = { Pets = { pet } }, within = true, goesOn = true, pvc = o.Pvc, ui = o.Ui, cam = o.Cam, cine = require(Client:WaitForChild("UI"):WaitForChild("CineUI")) }
	local owned = {}
	function st.own(x)
		table.insert(owned, x)
	end
	function st.wrap(_, fn)
		return fn
	end
	function st.mark() end
	function st.shut() end
	function st.shake(m, s)
		if not FXKit.calm() then
			o.State.Signals.CameraShake:Fire(m, s)
		end
	end
	function st.Cut()
		st.stop = "abort"
		for _, fn in owned do
			pcall(fn)
		end
	end
	function st.Run()
		local ok, how = pcall(Sets.Run, st, entrance(), false)
		if not ok then
			warn("[BossFilm] " .. pet.SpeciesId .. ": " .. tostring(how))
			local was = st.stop
			st.Cut()
			how = if was == "abort" then "abort" else "late"
		end
		return how
	end
	return st
end

return BossFilm
