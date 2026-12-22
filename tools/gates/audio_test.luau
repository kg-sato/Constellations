--!nocheck
-- audio_test (Play, Client datamodel; run by tools/audio_check.py): AudioController's film options on a second controller of its
-- own, driven through a stand-in ClientState, while the game's own is silenced. Returns one PASS / FAIL line per behaviour, the
-- last for every key played once. Leaves _G.AudioMoment(cues, seconds) behind for the recordings.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local me = Players.LocalPlayer
local theirs = SoundService:FindFirstChild("Master")
if theirs then
	theirs.Volume = 0
end
local before = {}
for _, x in SoundService:GetChildren() do
	before[x] = true
end

local signals = {}
for _, name in { "Sfx", "Duck", "LaunchResolved", "FlightStateChanged", "RunStarted", "SettingsChanged", "Saluted", "HubActionResult", "Toast" } do
	local e = Instance.new("BindableEvent")
	signals[name] = { Connect = function(_, fn)
		return e.Event:Connect(fn)
	end, Fire = function(_, ...)
		e:Fire(...)
	end }
end
local source = me:WaitForChild("PlayerScripts"):FindFirstChild("AudioController", true)
local copy = source:Clone()
copy.Name = "AudioControllerTest"
copy.Parent = source.Parent
local Audio = require(copy)
local Config = require(ReplicatedStorage.Shared.AudioConfig)
local context = { State = { Signals = signals, Settings = { MusicVolume = 1, SfxVolume = 1, AmbienceVolume = 1 } }, PerfStats = { Wrap = function(_, fn)
	return fn
end } }
Audio.Init(context)
local master
for _, x in SoundService:GetChildren() do
	if not before[x] and x.Name == "Master" then
		master = x
	end
end
Audio.Start(context) -- returns when every sound is loaded

local lines = {}
local function check(name, ok, got)
	table.insert(lines, (if ok then "PASS " else "FAIL ") .. name .. (if got then ": " .. tostring(got) else ""))
end
local function sfx(key, opts)
	signals.Sfx:Fire(key, opts)
	task.wait() -- signals may be deferred to the end of the frame
end
local function voices(name)
	local found = {}
	for _, x in SoundService:GetChildren() do
		if not before[x] and x:IsA("Sound") and x.Name == "Sfx_" .. name then
			table.insert(found, x)
		end
	end
	return found
end
local function live(name) -- the voice of that name that is sounding
	for _, v in voices(name) do
		if v.IsPlaying then
			return v
		end
	end
	return nil
end
local function near(a, b, d)
	return math.abs(a - b) <= d
end
local function quiet()
	signals.Sfx:Fire("FilmEnd", { FadeOut = 0.05 })
	for key in Config.Films do
		signals.Sfx:Fire(key, { Stop = true, FadeOut = 0.05 })
	end
	task.wait(0.25)
end

-- the limiter on everything, with the values asked for (the engine clamps what it does not take)
local limiter = master and master:FindFirstChildOfClass("CompressorSoundEffect")
local set = limiter ~= nil
for prop, v in Config.Limiter do
	set = set and near(limiter[prop], v, 1e-4)
end
check("the limiter is on, as set", set, limiter and limiter.Attack)

-- a key's layers together, scaled together
local boom = Config.Films.HitBoom
sfx("HitBoom")
task.wait(0.2)
check("a layered key plays all its parts", live("HitBoom") and live("HitBoom#2") and live("HitBoom#3"), #voices("HitBoom"))
quiet()
sfx("HitBoom", { Volume = 0.5, Pitch = 1.5 })
task.wait(0.05)
local a, b = live("HitBoom"), live("HitBoom#2")
check("Volume and Pitch are factors on every part", a and b and near(a.Volume, boom.Volume / 2, 0.01) and near(b.Volume, boom.Layers[1].Volume / 2, 0.01)
	and near(b.PlaybackSpeed, (boom.Layers[1].Pitch or 1) * 1.5, 0.01), b and b.Volume)
quiet()

-- an older key: a call's Volume is a volume; its layer follows, and Gain lifts a quiet recording whatever the call asks for
sfx("LandingBoom", { Volume = 0.5 })
task.wait(0.1)
local thump, ground = live("LandingBoom"), live("LandingBoom#2")
check("an older key's layer follows the call's Volume", thump and ground and near(thump.Volume, 0.5, 0.01) and near(ground.Volume, 0.5 * Config.Sounds.LandingBoom.Layers[1].Volume, 0.01),
	ground and ground.Volume)
local chime = live("LandingChime")
check("and so does its pair", chime and near(chime.Volume, 0.5 * Config.Sounds.LandingChime.Volume, 0.01), chime and chime.Volume)
sfx("BodyThud", { Volume = 0.35 })
check("Gain lifts a quiet recording", live("BodyThud") and near(live("BodyThud").Volume, 0.35 * Config.Sounds.BodyThud.Gain, 0.01), live("BodyThud") and live("BodyThud").Volume)
quiet()

-- From, FadeIn, For, FadeOut on a long sound
local cue = Config.Films.CueHero
sfx("CueHero", { From = 5, FadeIn = 0.6, For = 2, FadeOut = 0.6 })
local c = live("CueHero")
task.wait(0.2)
check("From starts part way in", c and c.TimePosition > 5 and c.TimePosition < 5.6, c and c.TimePosition)
local rising = c and c.Volume
check("FadeIn climbs from nothing", c and rising > 0.02 * cue.Volume and rising < 0.95 * cue.Volume, rising)
task.wait(0.8)
check("then its full volume", c and near(c.Volume, cue.Volume, 0.01), c and c.Volume)
task.wait(1.3)
check("For ends it", c and not c.IsPlaying, c and c.Volume)

-- a cue takes the playlist's place and gives it back
local function track()
	for _, name in { "MusicHub", "MusicHub2" } do
		local v = live(name)
		if v and not v.IsPaused then
			return v
		end
	end
	return nil
end
quiet()
task.wait(2.2)
check("the playlist plays without a cue", track() ~= nil)
sfx("CueHero")
task.wait(0.9)
check("a cue silences the playlist", track() == nil and live("CueHero") ~= nil)
sfx("CueDread")
task.wait(1)
check("a second cue replaces the first", live("CueHero") == nil and live("CueDread") ~= nil)
sfx("CueDread", { Stop = true, FadeOut = 0.3 })
task.wait(0.8)
check("and the playlist comes back", track() ~= nil and live("CueDread") == nil)

-- Land
local riser = Config.Films.RiserLong
sfx("RiserLong", { Land = 1 })
local r = live("RiserLong")
check("Land soon: it starts part way in", r and near(r.TimePosition, (riser.From or 0) + (riser.Hit - 1) * (riser.Pitch or 1), 0.12), r and r.TimePosition)
quiet()
local asked = os.clock()
sfx("RiserLong", { Land = riser.Hit + 0.5 })
local early = live("RiserLong")
while not live("RiserLong") and os.clock() - asked < 2 do
	task.wait()
end
check("Land later: it waits", not early and near(os.clock() - asked, 0.5, 0.06), os.clock() - asked)
quiet()

local epic = Config.Films.CueEpic
sfx("CueEpic", { Land = 5 })
local e = live("CueEpic")
check("Land on a cue: its build-up comes first", e and near(e.TimePosition, epic.From + (epic.Hit - 5) * (epic.Pitch or 1), 0.12), e and e.TimePosition)
quiet()

-- beds: one at a time, and the world's own ambience stands back
local ambience = master:FindFirstChild("Ambience")
sfx("BedStorm")
task.wait(1.4)
check("a bed silences the ambience", ambience.Volume < 0.01 and live("BedStorm") ~= nil, ambience.Volume)
sfx("BedSky")
task.wait(1.5)
check("a new bed takes over", live("BedStorm") == nil and live("BedSky") ~= nil)

-- the held breath
local shots, beds = master:FindFirstChild("SFX"), master:FindFirstChild("Bed")
sfx("Hush", { For = 2 })
task.wait(0.15)
check("Hush drops everything", shots.Volume < 0.05 and beds.Volume < 0.05, shots.Volume)
sfx("HitThunder2", { Volume = 0.2 })
check("a hit played softly leaves it", shots.Volume < 0.05, shots.Volume)
sfx("HitBoom")
check("a hit ends it in the same frame", near(shots.Volume, Config.Groups.SFX, 0.02), shots.Volume)
task.wait(0.05)
check("and the bed steps back under the hit", beds.Volume < Config.Groups.Bed * 0.7 and beds.Volume > Config.Groups.Bed * 0.4, beds.Volume)
task.wait(1)
check("then returns", near(beds.Volume, Config.Groups.Bed, 0.02), beds.Volume)
sfx("HitSub")
task.wait(0.1)
sfx("Hush", { For = 0.6 }) -- the music's way back up after the hit falls into this breath
task.wait(0.2)
check("a breath right after a hit is as quick", shots.Volume < 0.05 and beds.Volume < 0.05, shots.Volume)
task.wait(0.6)
sfx("Hush", { For = 0.4 })
task.wait(0.7)
check("Hush runs out by itself", near(shots.Volume, Config.Groups.SFX, 0.02), shots.Volume)
quiet()

-- the end of a film
me:SetAttribute("FilmShot", 1)
sfx("BedStorm")
sfx("RainLoop")
sfx("RiserLong")
sfx("CueDread")
sfx("HitBoom")
task.wait(0.5)
me:SetAttribute("FilmShot", nil)
task.wait(0.15)
check("a hit rings on after the film", live("HitBoom") ~= nil)
task.wait(1.6)
check("bed, loop, riser and cue end with the film", not (live("BedStorm") or live("RainLoop") or live("RiserLong") or live("CueDread")))
quiet() -- the last film's hit still rings, as it should
me:SetAttribute("FilmShot", 3)
sfx("BedStorm")
sfx("HitBoom")
sfx("WhooshBig", { Land = 1.6 }) -- would start 0.75 s from now
task.wait(0.4)
sfx("FilmEnd")
task.wait(0.5)
check("FilmEnd fades out all of it, and what still waits does not start", not (live("BedStorm") or live("HitBoom") or live("WhooshBig")))
sfx("BedStorm")
task.wait(0.7)
sfx("BedSky") -- the next film's first cue, just before its first picture
me:SetAttribute("FilmShot", 1)
task.wait(1.6)
check("one film straight into the next keeps the next one's bed", live("BedSky") ~= nil and live("BedStorm") == nil)
me:SetAttribute("FilmShot", nil)
quiet()

-- the sky's events (Flight/EventArrival) play the films' keys while no film runs: they sound, and end by themselves
sfx("RainLoop", { For = 5, Volume = 0.6 })
sfx("RiserReverse", { Land = 1 })
sfx("Hush", { For = 0.3 })
task.wait(0.2)
sfx("RainLoop", { For = 0.6, FadeOut = 0.2, Volume = 0.6 }) -- again while it is still on: the last call counts
local on = live("RainLoop") ~= nil and live("RiserReverse") ~= nil and shots.Volume < 0.05
task.wait(2.4)
check("without a film they sound, and end by themselves", on and not (live("RainLoop") or live("RainLoop#2") or live("RiserReverse"))
	and near(shots.Volume, Config.Groups.SFX, 0.02))

-- a phone loads the longer sounds when they are first played: this track is in no key, so it has not been loaded
Config.Sounds.TestLate = { Id = "rbxassetid://9048112554", Group = "SFX", Volume = 0.2, From = 3, MaxSeconds = 999 }
local since = os.clock()
sfx("TestLate")
local lateVoice = voices("TestLate")[1]
local wasLoaded = lateVoice.IsLoaded
while not lateVoice.IsLoaded and os.clock() - since < 10 do
	task.wait()
end
local took = os.clock() - since
task.wait(0.3)
check(string.format("a long sound that loads late (%.2f s) joins in where it should be", took), not wasLoaded and lateVoice.IsPlaying
	and near(lateVoice.TimePosition, 3 + os.clock() - since, 0.15), string.format("%.2f after %.2f s", lateVoice.TimePosition, os.clock() - since))
sfx("TestLate", { Stop = true, FadeOut = 0.05 })
Config.Sounds.TestLate = nil

-- every key once
local keys, bad, parts = {}, {}, 0
for key, def in Config.Sounds do -- the films' keys are in it too
	if def.Id == "" then
		table.insert(bad, key .. " has no asset")
	elseif def.Group ~= "Music" then
		table.insert(keys, key)
	end
end
table.sort(keys)
for _, key in keys do
	local def = Config.Sounds[key]
	sfx(key)
	local t0 = os.clock()
	local last = 0
	for _, layer in def.Layers or {} do
		last = math.max(last, layer.Wait or 0)
	end
	local names = { key }
	for n in def.Layers or {} do
		table.insert(names, key .. "#" .. n + 1)
	end
	local heard = {}
	while os.clock() - t0 < last + 1 do
		local all = true
		for _, name in names do
			local v = live(name)
			if v and v.IsLoaded and v.TimeLength > 0 then
				heard[name] = true
			end
			all = all and heard[name]
		end
		if all then
			break
		end
		task.wait()
	end
	for _, name in names do
		parts += 1
		if not heard[name] then
			table.insert(bad, name .. " did not play")
		end
	end
	sfx(key, { Stop = true, FadeOut = 0.03 })
end
check(#keys .. " keys (" .. parts .. " sounds) play", #bad == 0, table.concat(bad, ", "))
quiet()

-- plays { { second, key, options }, ... }, as one film if it is one, and returns when it is over
_G.AudioMoment = function(cues, seconds, film)
	me:SetAttribute("FilmShot", film and 1 or nil)
	for _, c in cues do
		task.delay(c[1], function()
			signals.Sfx:Fire(c[2], c[3])
		end)
	end
	task.wait(seconds)
	me:SetAttribute("FilmShot", nil)
	quiet()
end
local stats = game:GetService("Stats")
table.insert(lines, string.format("INFO sound memory %.0f MB, all loaded", stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.Sounds)))
return table.concat(lines, "\n")
