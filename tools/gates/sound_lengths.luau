--!nocheck
-- sound_lengths (S6 gate, Edit datamodel): creates every AudioConfig sound in a temp folder under SoundService, waits
-- for IsLoaded (10 s for all), compares TimeLength / Pitch with the key's MaxSeconds (+0.05 s), deletes the folder.
-- Returns "SOUNDS ok=<n> long=<n> failed=<n> empty=<n>" then one line per offender (LONG / FAILED / NOMAX), then
-- one OK line per key with its measured length (copy those into assets/audio/PICKS.md).
-- Run: python tools/check_sound_lengths.py (injects the on-disk src/shared/AudioConfig.luau as CONFIG_SRC, no sync
-- needed). Run directly with tools/studio.py luau, it reads the synced ReplicatedStorage.Shared.AudioConfig instead.
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")

local TIMEOUT = 10
local SLACK = 0.05

local src = CONFIG_SRC
if not src then
	local shared = game:GetService("ReplicatedStorage"):FindFirstChild("Shared")
	local ms = shared and shared:FindFirstChild("AudioConfig")
	if not ms then
		return "SOUNDS ok=0 long=0 failed=1 empty=0\nFAILED AudioConfig not found (sync src first)"
	end
	src = ms.Source
end
local fn, err = loadstring(src, "=AudioConfig")
if not fn then
	return "SOUNDS ok=0 long=0 failed=1 empty=0\nFAILED AudioConfig compile: " .. tostring(err)
end
local okRun, cfg = pcall(fn)
if not okRun or type(cfg) ~= "table" or type(cfg.Sounds) ~= "table" then
	return "SOUNDS ok=0 long=0 failed=1 empty=0\nFAILED AudioConfig run: " .. tostring(cfg)
end

local old = SoundService:FindFirstChild("_SoundLengthGate")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "_SoundLengthGate"
folder.Parent = SoundService

local keys = {}
for key in cfg.Sounds do
	table.insert(keys, key)
end
table.sort(keys)

local byId = {} -- one Sound per asset id (several keys reuse an id)
local items = {}
local counts = { ok = 0, long = 0, failed = 0, empty = 0 }
local bad, good = {}, {}
for _, key in keys do
	local def = cfg.Sounds[key]
	local id = def.Id
	if type(id) ~= "string" or id == "" then
		counts.empty += 1
		table.insert(good, "EMPTY " .. key)
	elseif not string.match(id, "^rbxassetid://%d+$") then
		counts.failed += 1
		table.insert(bad, "FAILED " .. key .. " bad id format: " .. id)
	else
		if not byId[id] then
			local s = Instance.new("Sound")
			s.Name = key
			s.SoundId = id
			s.Volume = 0
			s.Parent = folder
			byId[id] = s
		end
		table.insert(items, { key = key, def = def, sound = byId[id] })
	end
end

local status = {}
task.spawn(function()
	pcall(function()
		ContentProvider:PreloadAsync(folder:GetChildren(), function(contentId, fetchStatus)
			status[contentId] = fetchStatus
		end)
	end)
end)
local t0 = os.clock()
while os.clock() - t0 < TIMEOUT do
	local all = true
	for _, s in byId do
		if not s.IsLoaded then
			all = false
			break
		end
	end
	if all then
		break
	end
	task.wait(0.2)
end

for _, it in items do
	local s, max, id = it.sound, it.def.MaxSeconds, it.def.Id
	local len = s.TimeLength / (it.def.Pitch or 1) -- as heard: a faster PlaybackSpeed is shorter
	if not s.IsLoaded or len <= 0 then
		counts.failed += 1
		table.insert(bad, string.format("FAILED %s %s not loaded in %ds (fetch %s)", it.key, id, TIMEOUT, tostring(status[id])))
	elseif type(max) ~= "number" then
		counts.failed += 1
		table.insert(bad, string.format("NOMAX %s %s %.2fs (add MaxSeconds)", it.key, id, len))
	elseif len > max + SLACK then
		counts.long += 1
		table.insert(bad, string.format("LONG %s %s %.2fs > MaxSeconds %.2f", it.key, id, len, max))
	else
		counts.ok += 1
		table.insert(good, string.format("OK %s %s %.2fs <= %.2f", it.key, id, len, max))
	end
end
folder:Destroy()

local out = { string.format("SOUNDS ok=%d long=%d failed=%d empty=%d", counts.ok, counts.long, counts.failed, counts.empty) }
for _, line in bad do
	table.insert(out, line)
end
for _, line in good do
	table.insert(out, line)
end
return table.concat(out, "\n")
