--!nocheck
-- Cine/Scenes (Day 12, films since 2026-12-21): what Cinematics plays for a reward in the hub. Each def:
--   Weight "Scene" | "Pop", Film = the film on its own set (Cine/Sets*), Short(data, seconds since the last one) = its short
--   cut this time, Seconds(data, full) for the watchdog, SkipAfter, Pet (AutoSkip makes it brief), Reopen (window args after
--   the scene), Fly(data, done) = instead of all this a film in the hub that Cine/FlightFilm runs, Brief(st) = the form without a camera (a quick repeat, AutoTest), played round the avatar in the hub,
--   Bosses = a boss among data.Pets comes with an entrance of its own (Cine/BossFilm)
--   Reveals = the pets in data.Pets are revealed after it (Cinematics; st.reveals while that is so), Waits = never dropped.
-- Stage space of a brief form: feet at the origin, +Z toward the camera, +X the camera's right (st.at).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local Remotes = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Remotes"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local PetCard = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("PetCard"))

local Scenes = {}
local R = FXKit.recipe
local hex = Color3.fromHex
local GOLD = hex("#FFC93A")
local SHOWN = 1.9 -- seconds a pet stands on its card in the brief form
local UNDER_HUD = UDim2.fromScale(0.5, 0.17) -- a brief form plays in the hub, and the HUD's row of buttons stands at the top

-- a film module of this folder; nil when it does not load, and the scene plays its brief form
local function film(name)
	local ok, mod = pcall(require, script.Parent:WaitForChild(name, 5))
	if not ok then
		warn("[Cine] " .. name .. " failed to load: " .. tostring(mod))
	end
	return if ok then mod else nil
end

local rarityColor, rpOf = Sets.RarityColor, Sets.Pet

-- bursts of the brief forms -------------------------------------------------------------------------------------------

local function slamLayers()
	return FXKit.layers(R.impact(12), R.ring(4, 34, 0.45, true), R.cubes(16, 30, 1), R.embers(20, 34), R.smoke(6, 7))
end

local function wingLayers()
	return FXKit.layers(R.impact(16), R.ring(6, 44, 0.5, true), R.embers(24, 40), R.stars(14, 30), R.twinkles(10))
end

local function stampLayers()
	return FXKit.layers(R.impact(18), R.ring(4, 40, 0.55, true), R.stars(16, 28), R.twinkles(10))
end

------------------------------------------------------------------------------------------------------------ Unbox

-- A pet from a gift is the film Cine/SetsGift: the first of a session whole (not every session: FilmSpeed.Whole), then the short cut. It
-- says itself who the pet is, and nothing follows it (owner, 2026-12-26: "The present reveal shouldnt haew a seperate rarity reveal").
local Unbox = { Weight = "Scene", SkipAfter = 1.0, Pet = true, Reopen = true, Waits = true, Film = film("SetsGift") }
local giftSeen = false

function Unbox.Seconds(data, full)
	return if full then 100 + #(data.Pets or {}) else 4 + SHOWN * #(data.Pets or {})
end

function Unbox.Short()
	local again = giftSeen or not FilmSpeed.Whole()
	giftSeen = true
	return again
end

-- The next gift within half a minute has no film of its own: each pet stands there alive on the card of a rescue (UI/PetCard), one
-- after the other, the rarest last, and the other rewards pop
function Unbox.Brief(st)
	local tiles = table.clone(st.data.Tiles or {})
	local pets = table.clone(st.data.Pets or {})
	table.sort(pets, function(a, b)
		return (PetsConfig.Rarities[a.Rarity] or { Tier = 0 }).Tier < (PetsConfig.Rarities[b.Rarity] or { Tier = 0 }).Tier
	end)
	local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
	if gui and #pets > 0 and not st.reveals then
		local c, a = PetCard.Make(gui, "GiftPetCard"), gui.AbsoluteSize
		local high = math.min(0.27, 0.9 * a.X / math.max(a.Y, 1) / PetCard.R)
		c.Card.Size, c.Card.Position = UDim2.fromScale(high * PetCard.R, high), UDim2.fromScale(0.5, if st.Ask then 0.84 else 0.95) -- (the two buttons stand under it)
		st.own(function()
			PetCard.Clear(c)
			c.Card:Destroy()
		end)
		for i, rp in pets do
			local p = table.clone(rp)
			p.OneIn = 1 -- the card works the shown odds out itself (LuckMath.ShownOneIn)
			PetCard.Fill(c, p, i, #pets)
			st.sfx(if i == #pets then "PetJoy" else "RevealPop", { Volume = 0.6 })
			if not st.wait(SHOWN) then
				break
			end
		end
		if st.Ask and st.stop ~= "abort" then
			st.Ask()
		end
		c.Card.Visible = false
		if not st.alive() then
			return
		end
	end
	if #tiles > 0 then
		st.cine.Pop({ Title = st.data.Title or "GIFT!", Icon = if st.data.Skin == "Grand" then "icon_chest" else "icon_gift", Tiles = tiles }, { Alive = st.alive })
	end
end

-- Day 7: the same film, always whole. It shows the pet and its card itself: no reveal of its own follows any more (2026-12-30; owner,
-- 2026-12-26: a present shows its pet inside its film)
local Grand = { Weight = "Scene", SkipAfter = 1.0, Pet = true, Reopen = true, Waits = true, Film = Unbox.Film, Seconds = Unbox.Seconds, Brief = Unbox.Brief }

-- The pet of a bundle: the film Cine/SetsBundle in a hall of its own (owner, 2026-12-27), whole for the first of a session. data.Tiles =
-- what else is in the bundle. The film shows who the pet is; no reveal follows it
local BundleDef = { Weight = "Scene", SkipAfter = 1.0, Pet = true, Reopen = true, Waits = true, Bosses = true, Film = film("SetsBundle"), Seconds = Unbox.Seconds, Brief = Unbox.Brief }
local bought = false

function BundleDef.Short()
	local again = bought
	bought = true
	return again
end

-- Pets that come without a box (the event shop): their reveal alone
local Reveal = { Weight = "Scene", Pet = true, Reopen = true, Waits = true, Reveals = true, Seconds = Unbox.Seconds, Brief = Unbox.Brief }

-- The pets that ran away after a landing come back to him (owner, 2026-12-27: "For the call them back to save them all, make a
-- seperate cutscene"): the film Cine/SetsCallBack, whole the first time in a session, then its short cut. data: Pets = those that come
-- back, With = those he has already
local CallBack = { Weight = "Scene", SkipAfter = 0.6, Pet = true, Reopen = false, Waits = true, Film = film("SetsCallBack"), Brief = Unbox.Brief }
local called = false

function CallBack.Seconds(data, full)
	return if full then 20 else Unbox.Seconds(data, false)
end

function CallBack.Short()
	local again = called
	called = true
	return again
end

-- The Winter Eggs (docs/WINTER_EGG.md): the film Cine/SetsEgg on the highest peak. data.Pets = what hatched, as the server has rolled and
-- saved it. Whole every time, however soon the next egg is bought: it is what he has paid for
local Eggs = { Weight = "Scene", SkipAfter = 1.0, Pet = true, Reopen = true, Waits = true, Whole = true, Bosses = true, Film = film("SetsEgg"), Seconds = Unbox.Seconds, Brief = Unbox.Brief }

------------------------------------------------------------------------------------------------------------ Wings

-- New wings: every pair has a film of its own, another place, another maker, another ending (owner, 2026-12-23: "The forge
-- cutscenes are basically all the same"; docs/SET_FILMS.md). The Sky Forge is Magma Core's and stands in for one that is not there.
-- Whole for every tier; a second pair within a minute and a half gets the short cut.
local WING_FILMS = { [2] = "SetsRainbow", [3] = "SetsThunder", [4] = "SetsJets", [5] = "SetsMoon", [6] = "SetsStars", [8] = "SetsPhoenix", [9] = "SetsArcade", [10] = "SetsRavens", [11] = "SetsOlympus", [12] = "SetsGlass", [13] = "SetsTomb", [14] = "SetsGrove", [15] = "SetsLagoon", [16] = "SetsDawn" }
local Wings = { Weight = "Scene", SkipAfter = 1.0, Film = film("SetsForge") }

function Wings.FilmFor(data)
	local name = WING_FILMS[data.Tier]
	return if name and script.Parent:FindFirstChild(name) then film(name) or Wings.Film else Wings.Film
end
local ROW_X, ROW_Y = { 0.21, 0.5, 0.79 }, 0.46

function Wings.Seconds(_, full)
	return if full then 40 else 2.6
end

function Wings.Short(_, since)
	return since < 90
end

-- Quick repeats and AutoTest: no camera; the worn wings fade from the old tier's colours into their own, the name, and the
-- three cards one by one in their row, counting quickly
function Wings.Brief(st)
	local tier = st.data.Tier or 0
	local def, old = WingsConfig.List[tier] or WingsConfig.List[2], WingsConfig.List[st.data.Worn or tier - 1] or WingsConfig.List[1]
	local char = Players.LocalPlayer.Character
	local model = char and char:FindFirstChild("ConstellationWings")
	if st.data.Worn then -- just bought: no clouds close first, so the server puts the pair on him now
		Remotes.Get("HubAction"):FireServer("EquipWing", { Tier = tier })
		while not (model and model:GetAttribute("Tier") == tier) and st.t() < 0.8 and st.wait(0.03) do
			model = char and char:FindFirstChild("ConstellationWings")
		end
	end
	local parts, t0 = {}, os.clock()
	for _, d in if model then model:GetDescendants() else {} do
		if d:IsA("BasePart") then
			parts[d] = { d.Color, d.Color:Lerp(if d.Material == Enum.Material.Neon then old.Colors.Secondary else old.Colors.Primary, 0.8) }
		end
	end
	local function fade(k)
		for p, c in parts do
			p.Color = c[2]:Lerp(c[1], k)
		end
	end
	st.own(RunService.RenderStepped:Connect(function()
		fade(math.clamp((os.clock() - t0 - 0.3) / 0.8, 0, 1))
	end))
	st.own(function()
		fade(1)
	end)
	st.burst("WingUnlock", wingLayers, CFrame.new(st.at(0, 0.2, 0)), def.Colors.Primary, 0.5)
	st.cine.Title({ Line1 = string.upper(st.data.Name or def.Name), Paint = "gold", At = UNDER_HUD })
	local deck = st.cine.WingStats(st, tier)
	for i = 1, 3 do
		if not st.wait(0.25) then
			return
		end
		deck.show(i, UDim2.fromScale(ROW_X[i], ROW_Y), 0.6)
		deck.count(i, 0.35)
	end
	if st.wait(1.6) then
		st.cine.HideTitle()
		deck.hide()
		st.wait(0.25)
	end
end

------------------------------------------------------------------------------------------------------------ Merge

-- Three pets into one is the film Cine/SetsFusion: whole for the first merge of a session (not every session: FilmSpeed.Whole) and for the
-- first into the biggest size there is;
-- every other one is short and has another story each time. Until 2026-12-24 each new size began the same whole film again.
local Merge = { Weight = "Scene", SkipAfter = 1.0, Film = film("SetsFusion") }
local wholeSeen = {}

function Merge.Seconds(_, full)
	return if full then 26 else 2.2
end

function Merge.Short(data)
	local k = if data.SizeTier == PetsConfig.SizeOrder[#PetsConfig.SizeOrder] then "biggest" else "any"
	local again = wholeSeen[k] == true or k == "any" and not FilmSpeed.Whole()
	wholeSeen[k] = true
	return again
end

function Merge.Reopen(data)
	return { Select = data.Uid }
end

function Merge.Brief(st)
	local big = rpOf(st.data.SpeciesId, st.data.SizeTier, st.data.MutMod)
	st.burst("MergeSlam", slamLayers, CFrame.new(st.at(2.5, 0.3, 1)), rarityColor(big.Rarity), 0.5)
	if Merge.Film then
		Merge.Film.Words(st, UNDER_HUD)
	end
	st.wait(1)
	if st.Ask and st.stop ~= "abort" then
		st.Ask()
	else
		st.wait(1.2)
	end
	st.cine.HideTitle()
end

------------------------------------------------------------------------------------------------------------ Index

-- A finished index page is the film Cine/SetsHall, always whole.
local Index = { Weight = "Scene", SkipAfter = 1.0, Film = film("SetsHall") }

function Index.Seconds(_, full)
	return if full then 28 else 2.2
end

function Index.Reopen(data)
	return { ZoneId = data.ZoneId }
end

function Index.Brief(st)
	local z = ZonesConfig.Get(st.data.ZoneId or 1)
	st.burst("Stamp", stampLayers, CFrame.new(st.at(0, 0.2, 0)), z and z.Colors.Accent or GOLD, 0.5)
	if Index.Film then
		Index.Film.Words(st, UNDER_HUD)
	end
	st.wait(2.2)
	st.cine.HideTitle()
end

------------------------------------------------------------------------------------------------------------ Pop

local Pop = { Weight = "Pop", SkipAfter = 0.5 }
function Pop.Seconds(data)
	return 3.4 + 0.7 * math.max(0, math.min(#(data.Tiles or {}), 4) - 1)
end

for def, name in { [Unbox] = "SetsGift", [Grand] = "SetsGift", [CallBack] = "SetsCallBack", [BundleDef] = "SetsBundle", [Eggs] = "SetsEgg", [Merge] = "SetsFusion", [Index] = "SetsHall" } do -- looked up at every play: a test puts a newer one in (tools/film_lab.py)
	def.FilmFor = function()
		return film(name) or def.Film
	end
end

function Scenes.Install(cine)
	cine.Register("Unbox", Unbox)
	cine.Register("Grand", Grand)
	cine.Register("Bundle", BundleDef)
	cine.Register("Reveal", Reveal)
	cine.Register("CallBack", CallBack)
	cine.Register("Eggs", Eggs)
	cine.Register("Wings", Wings)
	cine.Register("Merge", Merge)
	cine.Register("Index", Index)
	cine.Register("Pop", Pop)
end

return Scenes
