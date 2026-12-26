--!strict
-- WorldBuilder entry (S3, CONTRACTS 10). The coordinator runs it once in Studio Edit (tools/gates/build_world.luau):
--   require(ServerStorage.WorldBuilder.Build).Build({
--       Only = { "Hub", "Plots", "Corridor", "Lighting" }?,                    -- subset rebuild (default: all)
--       TextureIds = { CheckerStud = "rbxassetid://...", StudTile = "..." }?,  -- uploaded assets/textures/*.png
--   }) -> report string
-- Idempotent: each group deletes and rebuilds only its own objects (workspace.HubIsland, workspace.Plots,
-- workspace.SkyCorridor, Lighting.Constellation*). Day 3: the GroundBiomes slabs are gone; every build deletes any
-- leftover workspace.GroundBiomes so the corridor flies over open sky. Each group is built in containers outside
-- the DataModel and parented one flush at a time with a task.wait() after each (coordinator rule: about 300-500
-- instances per flush), so Build yields. Requiring this module has no side effects.
local Util = require(script.Parent.Util)
local Hub = require(script.Parent.Hub)
local Plots = require(script.Parent.Plots)
local Corridor = require(script.Parent.Corridor)
local LightingBuilder = require(script.Parent.Lighting)

type Ctx = Util.Ctx

local ORDER = { "Hub", "Plots", "Corridor", "Lighting" }
local BUILDERS: { [string]: (Ctx) -> (number, number, string) } = {
	Hub = Hub.Build,
	Plots = Plots.Build,
	Corridor = Corridor.Build,
	Lighting = LightingBuilder.Build,
}
local ROOTS = { "HubIsland", "Plots", "SkyCorridor" }
local TEXTURES = { "CheckerStud", "StudTile" }
-- Day 16: 2500 -> 3600 for nine sections (3364 parts). It counts the whole world, but with StreamingEnabled only the
-- 1108 Persistent parts stay loaded; the 2256 Atomic cluster parts stream in by distance, a section or two at a time.
-- Day 17: 3600 -> 5000 for twelve sections (4445 parts with sections 10-12; the new ones stream in as Atomic clusters too).
-- 2026-12-25: 7500 for sixteen sections, the last four 2,600 to 3,800 studs long.
local PART_BUDGET = 7700 -- 2026-12-26: the five dragon gates of every pen
local ZFIGHT_NOTE = "Z-fight plan: plot slabs top 2.4 over the hub floor top 2.0; rims overhang edges by 0.3; ground trims stop 0.1 "
	.. "inside both slab ends (zone joins get boundary posts); bank tiers inset 0.05/0.08 and their tops 0.35/0.4; stacked parts "
	.. "sink 0.08-0.15 with unique top/bottom heights; Util.Arc/Zigzag blocks alternate depth; glow rings sit 0.08 into slabs; "
	.. "ground slabs touch edge to edge"

local Build = {}

local function requireModule(folder: Instance, name: string): any
	local m = folder:WaitForChild(name, 10)
	if not (m and m:IsA("ModuleScript")) then
		error(string.format("missing ModuleScript %s.%s (sync src/shared first)", folder:GetFullName(), name))
	end
	return require(m :: ModuleScript)
end

local function loadCtx(opts: { [string]: any }): Ctx
	local RS = game:GetService("ReplicatedStorage")
	local config = RS:WaitForChild("Config", 10)
	local shared = RS:WaitForChild("Shared", 10)
	if not config or not shared then
		error("ReplicatedStorage.Config / ReplicatedStorage.Shared missing (sync src/shared first)")
	end
	-- accept "rbxassetid://123", "123" or 123
	local ids: { [string]: string } = {}
	if type(opts.TextureIds) == "table" then
		for k, v in opts.TextureIds do
			local s = tostring(v)
			if string.match(s, "^%d+$") then
				s = "rbxassetid://" .. s
			end
			if s ~= "" then
				ids[tostring(k)] = s
			end
		end
	end
	-- ShopConfig only feeds the egg sign defaults; the world still builds without it
	local shop: any = nil
	local shopModule = config:FindFirstChild("ShopConfig")
	if shopModule and shopModule:IsA("ModuleScript") then
		local ok, res = pcall(function()
			return require(shopModule :: ModuleScript)
		end)
		if ok then
			shop = res
		end
	end
	return {
		WorldConfig = requireModule(config, "WorldConfig"),
		ZonesConfig = requireModule(config, "ZonesConfig"),
		CorridorMath = requireModule(shared, "CorridorMath"),
		SpawnPlan = requireModule(shared, "SpawnPlan"),
		ShopConfig = shop,
		TextureIds = ids,
		Warnings = {},
		Tris = 0,
		AssetsUsed = {},
	}
end

function Build.Build(opts: any?): string
	local t0 = os.clock()
	local o: { [string]: any } = if type(opts) == "table" then opts else {}
	local only: { [string]: boolean }? = nil
	if type(o.Only) == "table" then
		local set: { [string]: boolean } = {}
		for _, name in o.Only do
			set[tostring(name)] = true
		end
		only = set
	end
	local ctx = loadCtx(o)

	local streamingOk = pcall(function()
		workspace.StreamingEnabled = true
	end)
	if not streamingOk then
		Util.Warn(ctx, "could not set Workspace.StreamingEnabled = true (set it in Studio)")
	end
	for _, tex in TEXTURES do
		if not ctx.TextureIds[tex] then
			Util.Warn(ctx, string.format("TextureIds.%s not passed: SurfaceType.Studs used (upload assets/textures/%s.png)", tex, tex))
		end
	end
	for _, c in workspace:GetChildren() do
		if c:IsA("SpawnLocation") then
			Util.Warn(ctx, "workspace." .. c.Name .. " is a SpawnLocation outside HubIsland: players may spawn there (delete it)")
		elseif c.Name == "Baseplate" and c:IsA("BasePart") then
			Util.Warn(ctx, "workspace.Baseplate exists: it cuts through the hub island underside (delete it)")
		end
	end

	local lines: { string } = {}
	Util.Clear(workspace, "GroundBiomes") -- Day 3 P1: no ground slabs under the corridor
	for _, group in ORDER do
		if only == nil or only[group] then
			local ok, parts, meshes, note = pcall(BUILDERS[group], ctx)
			if ok then
				table.insert(lines, string.format("%-9s parts %4d  meshparts %3d  %s", group, parts, meshes, note))
			else
				local err = tostring(parts)
				table.insert(lines, string.format("%-9s FAILED: %s", group, err))
				Util.Warn(ctx, group .. " failed: " .. err)
			end
			task.wait()
		end
	end

	local total, meshTotal = 0, 0
	for _, name in ROOTS do
		local r = workspace:FindFirstChild(name)
		if r then
			local p, mp = Util.Count(r)
			total += p
			meshTotal += mp
		end
	end
	if total > PART_BUDGET then
		Util.Warn(ctx, string.format("world has %d parts, over the %d budget", total, PART_BUDGET))
	end

	local out: { string } = { string.format("WorldBuilder done in %.1fs (yields once per flushed group)", os.clock() - t0) }
	for _, l in lines do
		table.insert(out, l)
	end
	table.insert(out, string.format("World total parts %d / budget %d (%s) | MeshParts %d | mesh tris from asset Tris attributes (this run) %d",
		total, PART_BUDGET, if total <= PART_BUDGET then "OK" else "OVER", meshTotal, ctx.Tris))
	table.insert(out, "Assets cloned: " .. (if #ctx.AssetsUsed > 0 then table.concat(ctx.AssetsUsed, ", ") else "none (primitive fallbacks)"))
	table.insert(out, string.format("Textures: CheckerStud=%s StudTile=%s", ctx.TextureIds.CheckerStud or "missing", ctx.TextureIds.StudTile or "missing"))
	table.insert(out, ZFIGHT_NOTE)
	table.insert(out, string.format("Warnings (%d):", #ctx.Warnings))
	for _, w in ctx.Warnings do
		table.insert(out, "- " .. w)
	end
	return table.concat(out, "\n")
end

return Build
