--!nocheck
-- build_world (coordinator, Edit): runs ServerStorage.WorldBuilder.Build on a fresh clone (Edit-mode require caching
-- would otherwise reuse an old module) and returns its report. OPTS_JSON is replaced by tools/studio.py callers when needed.
local HttpService = game:GetService("HttpService")
local SS = game:GetService("ServerStorage")
local OPTS_JSON = [[__OPTS__]]
local opts = {}
if OPTS_JSON ~= "__OPTS__" and OPTS_JSON ~= "" then
	opts = HttpService:JSONDecode(OPTS_JSON)
end
local src = SS:FindFirstChild("WorldBuilder")
if not src then
	return "FAIL no ServerStorage.WorldBuilder"
end
-- Edit-mode require also caches ReplicatedStorage.Config / Shared by instance (a synced ZonesConfig colour was ignored on
-- 2026-12-07): swap in fresh clones so the build reads the synced sources. Same names and content; nothing runs in Edit.
local RS = game:GetService("ReplicatedStorage")
for _, name in { "Config", "Shared" } do
	local f = RS:FindFirstChild(name)
	if f then
		local c = f:Clone()
		f:Destroy()
		c.Parent = RS
	end
end
local old = SS:FindFirstChild("WorldBuilderRun")
if old then
	old:Destroy()
end
local tmp = src:Clone()
tmp.Name = "WorldBuilderRun"
tmp.Parent = SS
local t0 = os.clock()
local ok, res = pcall(function()
	return require(tmp:WaitForChild("Build", 5)).Build(opts)
end)
tmp:Destroy()
return string.format("%s in %.1fs\n%s", ok and "OK" or "FAIL", os.clock() - t0, tostring(res))
