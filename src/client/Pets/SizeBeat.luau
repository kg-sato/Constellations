--!strict
-- SizeBeat (Day 21, owner: "make sure that there is a reveal animation for larger pets, similar to the throw food for
-- animals"): a Large or bigger pet's arrival in the rescue reveal. It comes out of its broken cage small and grows to
-- its full size in stepped pumps, each with a ground thump (dust, a shockwave, a camera hit); on the last one the size
-- word slams in (RevealUI.SizeSlam) with a colour flash. Bigger = more pumps, harder hits and longer: Large 0.6 s up to
-- Colossal 1.5 s. Normal and Big get none. Reduced Motion: one smooth pump, no hits, shorter.
-- A reveal pet's rig keeps the joint offsets it had when it was built, so the pet itself cannot be scaled: a still copy
-- (pvc.BuildPetModel) grows where it stands while the pet is hidden, and the two swap back at full size.
--   For(data, calm) -> spec? { Rank, Secs, Pumps, Word, Pair, K, F0 };  Play(spec, kit);  Grown() -> 0..1;  Step(dt);  Stop()
--   kit = { data, model, pvc, stage?, sfx, ui, calm }
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact") :: ModuleScript) :: any

local M = {}

local UP = Vector3.yAxis
local PUMP = 0.2 -- seconds one pump takes to swell (it overshoots and settles)
local LARGE = PetsConfig.Sizes.Large.Rank

local function clamp01(x: number): number
	return math.clamp(x, 0, 1)
end
local function smooth(x: number): number
	x = clamp01(x)
	return x * x * (3 - 2 * x)
end
local function outBack(x: number): number -- a little past the goal and back
	x = clamp01(x) - 1
	return 1 + 2 * x * x * x + x * x
end

local active: any = nil

-- the beat for a pet, or nil below Large
function M.For(data: any, calm: boolean?): any
	if type(data) ~= "table" then
		return nil
	end
	local tier = PetsConfig.SizeAlias[data.SizeTier] or data.SizeTier
	local size = PetsConfig.Sizes[tier or ""]
	if not size or size.Rank < LARGE then
		return nil
	end
	local k = clamp01((size.Rank - LARGE) / (#PetsConfig.SizeOrder - LARGE)) -- 0 Large .. 1 Colossal
	return {
		Rank = size.Rank, K = k, Word = string.upper(tier) .. "!", Pair = size.Pair,
		Secs = if calm then 0.4 + 0.3 * k else 0.6 + 0.9 * k,
		Pumps = if calm then 1 elseif size.Rank >= PetsConfig.Sizes.Massive.Rank then 3 else 2,
		F0 = math.min(0.8, 0.85 / size.Scale), -- it starts at about a Normal pet's size
	}
end

local function finish(a: any)
	if a.copy then
		a.copy:Destroy()
		a.copy = nil
	end
	for d, v in a.hidden do
		if d.Parent then
			if d:IsA("Highlight") then
				d.Enabled = v
			else
				(d :: any).LocalTransparencyModifier = v
			end
		end
	end
	table.clear(a.hidden)
	if active == a then
		active = nil
	end
end

-- pump j has landed: the ground takes it; the last one brings the word
local function thump(a: any, j: number)
	local n = a.spec.Pumps
	local share = j / n
	local col = a.spec.Pair[2]
	local feet = a.model:GetPivot().Position
	local level = a.spec.F0 + (1 - a.spec.F0) * share
	local st = a.stage
	if st then
		pcall(st.Dust, feet + UP * 0.3, col, 8 + 5 * j, 1.2 + 0.35 * a.span * level)
		pcall(st.Shockwave, feet + UP * 0.35, col, a.span * level * (0.9 + 0.5 * a.spec.K) + 2, 0.5)
	end
	a.sfx("LaunchThump", { Volume = 0.3 + 0.15 * share, Pitch = 1.15 - 0.2 * share - 0.2 * a.spec.K })
	if not a.calm then
		Impact.Hit(0.15 + 0.2 * share + 0.25 * a.spec.K, col)
	end
	if j == n then
		a.ui("SizeSlam", a.spec.Word, a.spec.Pair[1], a.spec.Pair[2], a.spec.K)
		a.ui("Flash", col, 0.12 + 0.1 * a.spec.K)
		a.sfx("BannerSlam", { Volume = 0.45 + 0.2 * a.spec.K })
		if st then
			pcall(st.Shockwave, feet + UP * 0.5, a.spec.Pair[1], a.span * (1.6 + 0.8 * a.spec.K) + 3, 0.8)
		end
	end
end

function M.Play(spec: any, kit: any)
	M.Stop()
	local model = kit.model :: Model
	if not (spec and model and model.Parent and kit.pvc and type(kit.pvc.BuildPetModel) == "function") then
		return
	end
	local data = kit.data
	local ok, copy = pcall(kit.pvc.BuildPetModel, data.SpeciesId, 1, if type(data.MutMod) == "string" then data.MutMod else "None", true)
	if not ok or not copy then
		return
	end
	local final = model:GetScale()
	local _, ext = model:GetBoundingBox()
	copy.Name = "SizeBeat"
	copy:ScaleTo(math.max(0.01, final * spec.F0))
	copy:PivotTo(model:GetPivot())
	copy.Parent = workspace
	local a = { spec = spec, model = model, copy = copy, final = final, span = math.max(ext.X, ext.Z), t = 0, f = spec.F0, hit = {},
		hidden = {}, stage = kit.stage, sfx = kit.sfx, ui = kit.ui, calm = kit.calm == true, at = {} }
	-- the real pet goes out of sight (and its own outline, a Rainbow pet's Highlight) until the copy has grown
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then
			a.hidden[d] = (d :: any).LocalTransparencyModifier;
			(d :: any).LocalTransparencyModifier = 1
		elseif d:IsA("Highlight") then
			a.hidden[d] = d.Enabled
			d.Enabled = false
		end
	end
	-- the pumps: the first after a beat of it standing small, the last swelling to its end at Secs
	local n = spec.Pumps
	for j = 1, n do
		a.at[j] = 0.12 + math.max(0, spec.Secs - 0.12 - PUMP) * (if n > 1 then (j - 1) / (n - 1) else 1)
	end
	active = a
end

-- the copy's size as a share of the pet's full size (1 when no beat plays), for the camera
function M.Grown(): number
	return if active then active.f else 1
end

function M.Step(dt: number)
	local a = active
	if not a then
		return
	end
	if not (a.model.Parent and a.copy and a.copy.Parent) then
		finish(a)
		return
	end
	a.t += dt
	local spec = a.spec
	local f = spec.F0
	for j = 1, spec.Pumps do
		if a.t < a.at[j] then
			break
		end
		if not a.hit[j] then
			a.hit[j] = true
			thump(a, j)
		end
		local from = spec.F0 + (1 - spec.F0) * (j - 1) / spec.Pumps
		local to = spec.F0 + (1 - spec.F0) * j / spec.Pumps
		local u = (a.t - a.at[j]) / PUMP
		f = from + (to - from) * (if a.calm then smooth(u) else outBack(u))
	end
	a.f = f
	a.copy:ScaleTo(math.max(0.01, a.final * f))
	a.copy:PivotTo(a.model:GetPivot())
	if a.t >= spec.Secs then
		finish(a)
	end
end

-- ends it now (a skip, the end of the reveal): the copy goes, the pet shows
function M.Stop()
	if active then
		finish(active)
	end
end

-- self-check on load: no beat below Large, Large to Colossal 0.6 .. 1.5 s
local big, large, colossal = M.For({ SizeTier = "Big" }), M.For({ SizeTier = "Large" }), M.For({ SizeTier = "Colossal" })
if big or not large or math.abs(large.Secs - 0.6) > 1e-6 or not colossal or math.abs(colossal.Secs - 1.5) > 1e-6 then
	warn("[SizeBeat] the size table changed: check For()")
end

return M
