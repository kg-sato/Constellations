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
	theirs.Volume, theirs.Name = 0, "Theirs" -- (by its name the second controller would take it for its own)
end
local before = {}
for _, x in SoundService:GetChildren() do
	before[x] = true
end

local signals = {}
for _, name in { "Sfx", "LaunchResolved", "FlightStateChanged", "RunStarted", "SettingsChanged", "HubActionResult", "Toast" } do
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
_G.AudioLines = lines -- if the test stops, audio_check.py still has what it found until then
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
local function sounds(v) -- a long one that only stands ready has no speed
	return v and v.IsPlaying and v.PlaybackSpeed > 0
end
local function live(name) -- the voice of that name that is sounding
	for _, v in voices(name) do
		if sounds(v) then
			return v
		end
	end
	return nil
end
local function begun(name) -- the same for one that was just asked for: a long recording needs a moment before it sounds
	local till = os.clock() + 1
	while not live(name) and os.clock() < till do
		task.wait()
	end
	return live(name)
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

-- the limiter on what rings out and not on what goes on sounding, with the values asked for (the engine clamps what it does not take)
local effects = master and master:FindFirstChild("Effects")
local limiter = effects and effects:FindFirstChildOfClass("CompressorSoundEffect")
local set = limiter ~= nil and not master:FindFirstChildOfClass("CompressorSoundEffect")
for _, name in { "Score", "Loop", "Bed", "Ambience" } do
	set = set and master:FindFirstChild(name) ~= nil
end
local level = set and master.Score:FindFirstChild("Level")
local leveller = level and level:FindFirstChildOfClass("CompressorSoundEffect")
local even = leveller ~= nil and level:FindFirstChild("Music") ~= nil
for prop, v in Config.Level do
	even = even and near((leveller :: any)[prop], v, 0.001)
end
check("the music goes through its leveller, inside the slider's group, as set", even)
for prop, v in Config.Limiter do
	set = set and near(limiter[prop], v, 1e-4)
end
check("the limiter is on what rings out alone, as set", set, limiter and limiter.Attack)

-- a key's layers together, scaled together
local boom = Config.Films.HitBoom
sfx("HitBoom")
task.wait(0.2)
check("a layered key plays all its parts", live("HitBoom") and live("HitBoom#2") and live("HitBoom#3"), #voices("HitBoom"))
quiet()
sfx("HitBoom", { Volume = 0.5, Pitch = 1.5 })
task.wait(0.05)
local a, b = live("HitBoom"), live("HitBoom#2")
check("Volume and Pitch are factors on every part", a and b and near(a.Volume, boom.Volume * boom.Gain / 2, 0.01) and near(b.Volume, boom.Layers[1].Volume * boom.Gain / 2, 0.01)
	and near(b.PlaybackSpeed, (boom.Layers[1].Pitch or 1) * 1.5, 0.01), b and b.Volume)
quiet()

-- an older key: a call's Volume is a volume; its layer follows, and Gain lifts a quiet recording whatever the call asks for
sfx("LandingBoom", { Volume = 0.5 })
task.wait(0.1)
local thump, ground = live("LandingBoom"), live("LandingBoom#2")
check("an older key's layer follows the call's Volume", thump and ground and near(thump.Volume, 0.5 * Config.Sounds.LandingBoom.Gain, 0.01) and near(ground.Volume, 0.5 * Config.Sounds.LandingBoom.Gain * Config.Sounds.LandingBoom.Layers[1].Volume, 0.01),
	ground and ground.Volume)
local chime = live("LandingChime")
check("and so does its pair", chime and near(chime.Volume, 0.5 * Config.Sounds.LandingChime.Gain * Config.Sounds.LandingChime.Volume, 0.01), chime and chime.Volume)
quiet()
task.wait(Config.Fresh) -- what played before this must not count
sfx("BodyThud", { Volume = 0.35 })
check("Gain lifts a quiet recording", live("BodyThud") and near(live("BodyThud").Volume, 0.35 * Config.Sounds.BodyThud.Gain, 0.01), live("BodyThud") and live("BodyThud").Volume)
quiet()

-- From, FadeIn, For, FadeOut on a long sound
Config.Sounds.TestLong = { Id = Config.Sounds.MusicSky.Id, Group = "SFX", Kind = "None", Volume = 0.3, MaxSeconds = 999 }
local since = os.clock()
sfx("TestLong", { Volume = 0.01, For = 0.5 })
while not voices("TestLong")[2].IsLoaded and os.clock() - since < 30 do
	task.wait()
end
task.wait(1)
since = os.clock()
sfx("TestLong", { From = 5, FadeIn = 1.5, For = 3.5, FadeOut = 0.6 })
local c = begun("TestLong")
task.wait(0.1)
check("From starts part way in, and in time", c and near(c.TimePosition, 5 + os.clock() - since, 0.05), c and c.TimePosition - 5 - os.clock() + since)
local climbs = c and c.Volume
check("FadeIn climbs from nothing", c and climbs > 0.006 and climbs < 0.28, climbs)
task.wait(1.3)
check("then its full volume", c and near(c.Volume, 0.3, 0.01), c and c.Volume)
task.wait(2)
check("For ends it", c and not sounds(c), c and c.Volume)
Config.Sounds.TestLong = nil

-- short: a hit is over in its kind's time, and only the crash, a rare pet, a new section and a purchase are big (owner, 2027-01-01)
quiet()
sfx("HitBoom")
task.wait(0.1)
local small = live("HitBoom") and live("HitBoom").Volume
task.wait(Config.Kinds.Hit.Long)
check("a hit is over soon", small and not live("HitBoom"))
task.wait(0.4)
sfx("HitBoom", { Big = true })
task.wait(0.1)
local big = live("HitBoom") and live("HitBoom").Volume
task.wait(Config.Kinds.Hit.Long)
check("a big one is louder and lasts longer", big and small and near(big / small, 10 ^ ((Config.Kinds.Big.Level - Config.Kinds.Hit.Level) / 20), 0.03) and live("HitBoom") ~= nil, big and small and big / small)
task.wait(1)
check("but not over two seconds", live("HitBoom") == nil)

-- the tunes: one at a time, every change a crossing at one level (1 = as set in AudioConfig, two that cross added up)
local function lowest(seconds)
	local low, till = math.huge, os.clock() + seconds
	repeat
		task.wait()
		local sum = 0
		for _, v in SoundService:GetChildren() do
			local def = not before[v] and v:IsA("Sound") and sounds(v) and v.IsLoaded and Config.Sounds[string.sub(v.Name, 5)]
			if def and def.Group == "Music" then
				sum += (v.Volume / def.Volume * v.SoundGroup.Volume / Config.Groups.Music) ^ 2
			end
		end
		low = math.min(low, math.sqrt(sum))
	until os.clock() > till
	return low
end
local function tunes() -- what sounds, by name
	local found = {}
	for _, v in SoundService:GetChildren() do
		if not before[v] and v:IsA("Sound") and sounds(v) and v.SoundGroup and v.SoundGroup.Name == "Music" then
			table.insert(found, string.sub(v.Name, 5))
		end
	end
	table.sort(found)
	return table.concat(found, " ")
end
local best = tonumber(me:GetAttribute("BestZone")) or 0
local flying = Config.Tunes.Flight[1]
for i, first in Config.Chapters do
	flying = if best >= first then Config.Tunes.Flight[i] else flying
end
local CROSSED = Config.Cross + 1.2 -- s: by then a change is over, its wait for the beat too
quiet()
task.wait(1)
check("the hub's tune plays", tunes() == "MusicHub", tunes())
sfx("HitBoom")
sfx("Hush", { For = 0.6 })
sfx("LaunchThump")
local low = lowest(1)
check("the music keeps its level under a hit and a held breath", low > 0.97, low)
local hub = live("MusicHub")
local leftAt = hub.TimePosition
since = os.clock()
signals.FlightStateChanged:Fire("Launching")
low = lowest(CROSSED)
check("a launch crosses into the flight's tune", low > 0.9 and tunes() == flying, low .. " " .. tunes())
signals.FlightStateChanged:Fire("Revealing")
low = lowest(1.5)
check("which plays on through the fall", low > 0.97 and tunes() == flying, tunes())
sfx("MusicReveal")
low = lowest(CROSSED)
local calm = live("MusicReveal")
check("the pick crosses into the reveals' tune, at its beginning", low > 0.9 and tunes() == "MusicReveal" and calm.TimePosition < Config.Sounds.MusicReveal.From + CROSSED, low .. " " .. tunes())
me:SetAttribute("FilmShot", 1)
sfx("HitBoom")
sfx("FilmEnd")
low = lowest(1)
check("a skip leaves it alone", low > 0.97 and live("MusicReveal") == calm, low)
since = os.clock()
sfx("MusicReveal", { Land = 2.5 })
low = lowest(2.5)
local rise = live("MusicRise")
check("a rare pet brings its whole orchestra, on the second", rise and near(rise.TimePosition, Config.Sounds.MusicRise.Hit + os.clock() - since - 2.5, 0.06), rise and rise.TimePosition)
low = math.min(low, lowest(1.4))
check("and that is a crossing, too", low > 0.85 and tunes() == "MusicRise", low .. " " .. tunes())
me:SetAttribute("FilmShot", nil)
low = lowest(2)
check("it plays on after the film", low > 0.97 and tunes() == "MusicRise", tunes())
signals.FlightStateChanged:Fire("Hub")
low = lowest(CROSSED)
hub = live("MusicHub")
check("at home the hub's tune goes on where it was left", low > 0.9 and tunes() == "MusicHub" and hub.TimePosition > leftAt and hub.TimePosition < leftAt + 2 * CROSSED, string.format("%.2f, left at %.1f s, now %.1f s", low, leftAt, hub.TimePosition))
signals.FlightStateChanged:Fire("Launching")
task.wait(1.3) -- in the middle of the crossing
leftAt, since = hub.TimePosition, os.clock()
signals.FlightStateChanged:Fire("Hub")
low = lowest(CROSSED)
check("there and back at once: nobody notices", low > 0.8 and live("MusicHub") == hub and near(hub.TimePosition, leftAt + os.clock() - since, 0.1), low)
hub.TimePosition = Config.Sounds.MusicHub.Till - 1
low = lowest(2.4)
local round = live("MusicHub")
check("a tune near its end crosses into its beginning", low > 0.9 and round and round ~= hub and round.TimePosition < Config.Sounds.MusicHub.From + 2.4, low)
me:SetAttribute("FilmShot", 1)
sfx("MusicReveal", { Land = 0.3 })
low = lowest(2)
check("a rare pet in a film in the hub brings the orchestra", low > 0.8 and tunes() == "MusicRise", low .. " " .. tunes())
me:SetAttribute("FilmShot", nil)
low = lowest(1.2 + CROSSED)
check("and the hub's tune comes back after the film", low > 0.9 and tunes() == "MusicHub", low .. " " .. tunes())
signals.SettingsChanged:Fire({ MusicVolume = 0, SfxVolume = 1, AmbienceVolume = 1 })
task.wait(1.5)
local off0 = tunes()
signals.SettingsChanged:Fire({ MusicVolume = 1, SfxVolume = 1, AmbienceVolume = 1 })
task.wait(1.6)
check("the slider at 0 stops the music, and brings it back", off0 == "" and tunes() == "MusicHub", off0 .. " " .. tunes())

-- what sounds is left to ring: by the next one of its kind, by its part going away, by a stop
local at, was, again, faded = {}, {}, 0, {} -- per voice: where it was a frame ago, and how loud against its full volume
for _ = 1, 12 do -- rings as close together as the fastest wings fly through them
	sfx("RingChime")
	local till = os.clock() + 0.18
	repeat
		for _, v in voices("RingChime") do
			local now = v.IsPlaying and v.TimePosition or nil
			if now and at[v] and now < at[v] and at[v] < v.TimeLength - 0.1 then -- (one that has just ended may start again)
				table.insert(faded, string.format("%.2f", was[v]))
				again += if was[v] > 0.25 then 1 else 0 -- the oldest of five fades out before its voice is used again: only one still heard is cut
			end
			at[v], was[v] = now, v.Volume / (Config.Sounds.RingChime.Volume * Config.Sounds.RingChime.Gain)
		end
		task.wait()
	until os.clock() > till
end
check("a repeated sound leaves the one before it alone", again == 0 and #voices("RingChime") > 3, #voices("RingChime") .. " voices, used again at " .. (if #faded > 0 then table.concat(faded, " ") else "none") .. " of their volume")
local part = Instance.new("Part")
part.Anchored, part.CanCollide, part.Transparency = true, false, 1
part.CFrame = workspace.CurrentCamera.CFrame * CFrame.new(0, 0, -8)
part.Parent = workspace
task.wait(Config.Fresh)
sfx("CrystalRing", { At = part })
task.wait(0.3)
part:Destroy()
task.wait(0.3)
local spot
for _, x in workspace.Terrain:GetDescendants() do
	spot = if x:IsA("Sound") and x.Name == "Sfx_CrystalRing" and x.IsPlaying then x else spot
end
check("a 3D sound rings out when its part is gone", spot ~= nil and spot.TimePosition > 0.4, spot and spot.TimePosition)
sfx("ChoirSwell", { Within = 0.5 })
task.wait(0.2)
local swelling = live("ChoirSwell") ~= nil and live("ChoirSwell#2") ~= nil
task.wait(0.4)
check("Within ends all parts of a sound", swelling and not (live("ChoirSwell") or live("ChoirSwell#2")))
sfx("RainLoop")
task.wait(0.4)
local rain = live("RainLoop")
sfx("RainLoop", { Stop = true })
task.wait(0.5)
local still = rain and rain.Volume
task.wait(1)
check("a stopped loop takes a second to go", rain and still > 0.6 * Config.Films.RainLoop.Volume and not rain.IsPlaying, still)

-- Land
local riser = Config.Films.RiserLong
since = os.clock()
sfx("RiserLong", { Land = 1 })
local r = begun("RiserLong")
local place = (riser.From or 0) + (riser.Hit - 1 + os.clock() - since) * (riser.Pitch or 1)
check("Land soon: it starts part way in", r and near(r.TimePosition, place, 0.05), r and r.TimePosition - place)
quiet()
local asked = os.clock()
sfx("RiserLong", { Land = riser.Hit + 0.5 })
local early = live("RiserLong")
while not live("RiserLong") and os.clock() - asked < 2 do
	task.wait()
end
r = live("RiserLong")
place = r and os.clock() - asked - (r.TimePosition - (riser.From or 0)) / r.PlaybackSpeed
check("Land later: it waits", not early and place and near(place, 0.5, 0.05), place)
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
local shots, loops, beds = effects:FindFirstChild("SFX"), master:FindFirstChild("Loop"), master:FindFirstChild("Bed")
sfx("Hush", { For = 2 })
task.wait(0.2)
check("Hush does not snap (owner, 2026-12-22: cut off)", shots.Volume > 0.15 * Config.Groups.SFX and loops.Volume > 0.15 * Config.Groups.Loop, shots.Volume)
task.wait(0.5)
check("Hush lets the effects, the loops and the bed die away", shots.Volume < 0.05 and loops.Volume < 0.05 and beds.Volume < 0.05, shots.Volume)
sfx("HitThunder2", { Volume = 0.2 })
check("a hit played softly leaves it", loops.Volume < 0.05, loops.Volume)
sfx("HitBoom")
check("a hit ends it in the same frame", near(loops.Volume, Config.Groups.Loop, 0.02), loops.Volume)
check("and brings the bed back with it", near(beds.Volume, Config.Groups.Bed, 0.02), beds.Volume)
sfx("Hush", { For = 0.4 })
task.wait(0.6)
check("Hush runs out by itself", near(shots.Volume, Config.Groups.SFX, 0.02) and near(loops.Volume, Config.Groups.Loop, 0.02), shots.Volume)
quiet()

-- one recording under two keys, and a key played again: once and at once
local fresh = Config.Fresh
Config.Fresh = 0 -- (or the second would not start)
signals.Sfx:Fire("HitCrater")
sfx("HitBraam") -- in the same frame: both have the same deep swell under them
local swell, twins, loud, both = Config.Films.HitBraam.Layers[3].Id, 0, 0, 0
for _, key in { "HitCrater", "HitBraam" } do
	for _, layer in Config.Films[key].Layers do
		both += if layer.Id == swell then layer.Volume * (Config.Films[key].Gain or 1) else 0
	end
end
task.wait(0.2)
for _, v in SoundService:GetChildren() do
	if not before[v] and v:IsA("Sound") and sounds(v) and v.SoundId == swell then
		twins, loud = twins + 1, v.Volume
	end
end
Config.Fresh = fresh
check("two keys that share a recording play it once, as loud as the two", twins == 1 and near(loud, both, 0.01), loud)
quiet()
sfx("CrystalRing")
task.wait(0.5)
local ready = true
for _, v in voices("CrystalRing") do
	ready = ready and v.IsLoaded
end
signals.Sfx:Fire("UIClick")
sfx("UIClick")
local clicks = 0
for _, v in voices("UIClick") do
	clicks += if sounds(v) then 1 else 0
end
check("a key asked for twice at once is one voice, whatever its Jitter", clicks == 1, clicks)
sfx("RevealPop", { Volume = 0.3 })
sfx("RevealPop", { Volume = 0.3 }) -- a frame later, from another part of the game
local pops, pop = 0, 0
for _, v in voices("RevealPop") do
	if sounds(v) then
		pops, pop = pops + 1, v.Volume
	end
end
quiet()
task.wait(Config.Fresh) -- what played before this must not count
local six, on6 = { "PetJoy", "SparkleRise", "BellToll", "WhooshBig", "HitBoom", "CloudCrackle" }, {}
for _, key in six do -- in one frame
	signals.Sfx:Fire(key)
end
task.wait(0.15)
for _, key in six do
	table.insert(on6, if live(key) then key else nil)
end
check("one sound leads, a pet and a hit always come (AudioConfig.Kinds)", live("PetJoy") and live("SparkleRise") and live("HitBoom") and not (live("BellToll") or live("WhooshBig") or live("CloudCrackle")), table.concat(on6, " "))
task.wait(0.4)
sfx("BellToll")
check("and the next moment has room again", live("BellToll") ~= nil)
quiet()
local ticks = 0
for _ = 1, 30 do -- a number that counts up asks for one in every frame
	sfx("TimingTick")
end
for _, v in voices("TimingTick") do
	ticks += if v.IsPlaying then 1 else 0
end
check("a tick in every frame is thinned out", ticks >= 1 and ticks <= 4, ticks)
check("the same sound twice in one moment is one, no louder", pops == 1 and near(pop, 0.3 * (Config.Sounds.RevealPop.Gain or 1), 0.01), pops)
check("the next voice of a key waits loaded", ready and #voices("CrystalRing") > 1, #voices("CrystalRing"))
sfx("TornadoLoop")
local tornado, turn = begun("TornadoLoop"), Config.Films.TornadoLoop
tornado.TimePosition = turn.Till - 0.2
task.wait(0.5)
check("a loop goes back to From at Till", tornado.IsPlaying and tornado.TimePosition >= turn.From and tornado.TimePosition < turn.From + 1, tornado.TimePosition)
quiet()

-- the end of a film
me:SetAttribute("FilmShot", 1)
sfx("BedStorm")
sfx("RainLoop")
sfx("WindHiss")
sfx("RiserLong")
sfx("HitBoom")
task.wait(0.5)
me:SetAttribute("FilmShot", nil)
task.wait(0.15)
check("a hit rings on after the film", live("HitBoom") ~= nil)
task.wait(1.35)
check("bed, loop and riser end with the film", not (live("BedStorm") or live("RainLoop") or live("WindHiss") or live("RiserLong")))
quiet() -- the last film's hit still rings, as it should
me:SetAttribute("FilmShot", 3)
sfx("BedStorm")
sfx("HitBoom", { Big = true })
sfx("WhooshBig", { Land = 1.9 }) -- would start a second from now
task.wait(0.8) -- (by now the hit dies away by itself, for a second more)
sfx("FilmEnd")
task.wait(0.3)
local gone = not (live("BedStorm") or live("HitBoom"))
task.wait(0.8)
check("FilmEnd fades out all of it in 0.3 s, and what still waits does not start", gone and not live("WhooshBig"))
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
sfx("Hush", { For = 1 })
task.wait(0.8)
sfx("RainLoop", { For = 0.6, FadeOut = 0.2, Volume = 0.6 }) -- again while it is still on: the last call counts
local on = live("RainLoop") ~= nil and live("RiserReverse") ~= nil and loops.Volume < 0.05
task.wait(2.4)
check("without a film they sound, and end by themselves", on and not (live("RainLoop") or live("RainLoop#2") or live("RiserReverse"))
	and near(loops.Volume, Config.Groups.Loop, 0.02))

-- a phone loads the longer sounds when they are first played: this track is in no key, so it has not been loaded
Config.Sounds.TestLate = { Id = "rbxassetid://9048112554", Group = "SFX", Kind = "None", Volume = 0.2, From = 3, MaxSeconds = 999 }
since = os.clock()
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

-- stopped before it could sound (a film skipped at once): nothing may go on with it afterwards, or its next play begins somewhere inside
Config.Sounds.TestGone = { Id = "rbxassetid://1836058127", Group = "SFX", Kind = "None", Volume = 0.2, From = 3, MaxSeconds = 999 }
local function off() -- plays it: how far it is from where it should be
	task.wait(0.5)
	sfx("TestGone")
	local t0 = os.clock()
	task.wait(0.2)
	local by = voices("TestGone")[1].TimePosition - 3 - (os.clock() - t0)
	sfx("TestGone", { Stop = true, FadeOut = 0.05 })
	task.wait(0.3)
	return math.abs(by)
end
sfx("TestGone")
sfx("TestGone", { Stop = true, FadeOut = 0.05 }) -- before it had loaded
since = os.clock()
while not voices("TestGone")[1].IsLoaded and os.clock() - since < 10 do
	task.wait()
end
local unloaded = off()
sfx("TestGone", { From = 8 }) -- part way in it needs a moment
sfx("TestGone", { Stop = true, FadeOut = 0.05 })
local unready = off()
check("a sound stopped before it sounds starts at its start the next time", unloaded < 0.2 and unready < 0.2, string.format("%.2f, %.2f s off", unloaded, unready))
Config.Sounds.TestGone = nil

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
local window = Config.Fresh
Config.Fresh = 0 -- one right after the other: here the rule of lead and support (checked above) would turn most of them away
local function heardNow(id) -- two keys with one recording at the same place share a voice
	for _, v in SoundService:GetChildren() do
		if not before[v] and v:IsA("Sound") and v.SoundId == id and sounds(v) and v.IsLoaded and v.TimeLength > 0 then
			return true
		end
	end
	return false
end
table.sort(keys, function(a, b) -- the beds first: only one of them sounds at a time
	local x, y = Config.Sounds[a].Group == "Bed", Config.Sounds[b].Group == "Bed"
	return if x == y then a < b else x
end)
local i = 1
while i <= #keys do
	local wait, last = {}, if Config.Sounds[keys[i]].Group == "Bed" then i else math.min(i + 11, #keys)
	for k = i, last do
		local def = Config.Sounds[keys[k]]
		wait[keys[k]] = def.Id
		for n, layer in def.Layers or {} do
			wait[keys[k] .. "#" .. n + 1] = if layer.Wait and layer.Wait > 0.5 then nil else layer.Id -- (a late one may be left out: its kind's time is over)
		end
		signals.Sfx:Fire(keys[k])
	end
	for _ in wait do
		parts += 1
	end
	local t0 = os.clock()
	while next(wait) and os.clock() - t0 < 1.5 do
		task.wait()
		for name, id in wait do
			if heardNow(id) then
				wait[name] = nil
			end
		end
	end
	for name in wait do
		table.insert(bad, name .. " did not play")
	end
	for k = i, last do
		signals.Sfx:Fire(keys[k], { Stop = true, FadeOut = 0.03 })
	end
	task.wait(0.05)
	i = last + 1
end
Config.Fresh = window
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
