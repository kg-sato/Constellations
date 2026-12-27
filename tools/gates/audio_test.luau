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
local even = leveller ~= nil and level:FindFirstChild("Music") ~= nil and level:FindFirstChild("Cue") ~= nil
for prop, v in Config.Level do
	even = even and near((leveller :: any)[prop], v, 0.001)
end
check("the music and the cues go through one leveller, inside the slider's group, as set", even)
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
sfx("BodyThud", { Volume = 0.35 })
check("Gain lifts a quiet recording", live("BodyThud") and near(live("BodyThud").Volume, 0.35 * Config.Sounds.BodyThud.Gain, 0.01), live("BodyThud") and live("BodyThud").Volume)
quiet()

-- From, FadeIn, For, FadeOut on a long sound
local cue = Config.Films.CueHero
local since = os.clock()
while not (voices("CueHero")[1] and voices("CueHero")[1].IsLoaded) and os.clock() - since < 30 do
	task.wait() -- the films' music loads last
end
since = os.clock()
sfx("CueHero", { From = 5, FadeIn = 1.5, For = 3.5, FadeOut = 0.6 }) -- (a cue comes in over the 1.5 s of a crossing)
local c = begun("CueHero")
task.wait(0.1)
check("From starts part way in, and in time", c and near(c.TimePosition, 5 + os.clock() - since, 0.05), c and c.TimePosition - 5 - os.clock() + since)
local rising = c and c.Volume
check("FadeIn climbs from nothing", c and rising > 0.02 * cue.Volume and rising < 0.95 * cue.Volume, rising)
task.wait(1.3)
check("then its full volume", c and near(c.Volume, cue.Volume, 0.01), c and c.Volume)
task.wait(2)
check("For ends it", c and not sounds(c), c and c.Volume)

-- the music keeps one level (owner, 2026-12-22): 1 = as set in AudioConfig, two pieces that cross added up
local function track(state)
	for _, name in Config.Playlists[state or "Hub"] do
		local v = live(name)
		if v and not v.IsPaused then
			return v
		end
	end
	return nil
end
local function lowest(seconds) -- of the music's level over that time
	local low, till = math.huge, os.clock() + seconds
	repeat
		task.wait()
		local sum = 0
		for _, v in SoundService:GetChildren() do
			local def = not before[v] and v:IsA("Sound") and v.IsPlaying and v.IsLoaded and Config.Sounds[string.sub(v.Name, 5)]
			if def and (def.Group == "Music" or def.Group == "Cue") then
				sum += (v.Volume / def.Volume * v.SoundGroup.Volume / Config.Groups[def.Group]) ^ 2
			end
		end
		low = math.min(low, math.sqrt(sum))
	until os.clock() > till
	return low
end
quiet()
task.wait(2.2)
check("the playlist plays without a cue", track() ~= nil)
sfx("HitBoom")
sfx("Hush", { For = 0.6 })
sfx("LaunchThump")
local low = lowest(1)
check("the music keeps its level under a hit and a held breath", low > 0.97, low)
signals.FlightStateChanged:Fire("Launching")
low = lowest(1.8)
check("a launch crosses into the flight's music", low > 0.9 and track("Flight") and not track(), low)
signals.FlightStateChanged:Fire("Revealing")
task.wait(0.3)
check("which plays on until the fall's film brings its own", track("Flight") and not track())
signals.FlightStateChanged:Fire("Hub")
low = lowest(1.8)
local piece = track()
check("and the hub's comes back", low > 0.9 and piece and not track("Flight"), low)
if piece then
	piece.TimePosition = piece.TimeLength - 2
	low = lowest(2.5)
	local after = track()
	local from = after and Config.Sounds[string.sub(after.Name, 5)].From or 0
	check("a track near its end crosses into the next one, past its quiet start", low > 0.9 and after and after ~= piece and after.TimePosition >= from, low)
end
-- the flight's music grows with the player: a chapter further on it is another one from the next launch, and the one before is not kept
local function chapters()
	local found = {}
	for _, name in Config.Playlists.Flight do
		local v = voices(name)[1]
		if v then
			found[Config.Sounds[name].Chapter] = (found[Config.Sounds[name].Chapter] or 0) + (if v.IsLoaded then 1 else 0)
		end
	end
	return found
end
local best = me:GetAttribute("BestZone")
local far = if (best or 0) >= Config.Chapters[4] then 1 else 4
me:SetAttribute("BestZone", Config.Chapters[far]) -- (on this client alone)
since = os.clock()
while (chapters()[far] or 0) < 2 and os.clock() - since < 30 do
	task.wait()
end
signals.FlightStateChanged:Fire("Launching")
low = lowest(1.8)
local flying = track("Flight")
local kept = 0
for _ in chapters() do
	kept += 1
end
check("a new chapter's music begins with the launch, and only its own tracks are kept", low > 0.9 and flying and Config.Sounds[string.sub(flying.Name, 5)].Chapter == far and kept == 1, low .. ", " .. kept .. " chapters")
me:SetAttribute("BestZone", best)
signals.FlightStateChanged:Fire("Hub")
task.wait(1.8)
-- Boreas (Flight/EventSky) brings his music, into the hub and into the flight, and takes it with him
sfx("Boreas")
low = lowest(4.5)
local festive = track("Frost")
check("Boreas' music crosses in over the hub's", low > 0.9 and festive and not track(), low)
signals.FlightStateChanged:Fire("Launching")
low = lowest(1.8)
check("a launch leaves it alone", low > 0.97 and track("Frost") == festive and not track("Flight"), low)
sfx("Boreas", { Stop = true })
low = lowest(4.5)
check("he goes: the music of where the player is comes back", low > 0.9 and track("Flight") and not track("Frost"), low)
signals.FlightStateChanged:Fire("Hub")
lowest(1.8)
sfx("CueHero")
low = lowest(0.9)
check("a cue crosses in over the playlist", low > 0.9 and not track() and live("CueHero"), low)
sfx("CueDread", { Over = true })
low = lowest(1)
check("a second cue replaces the first, also one called over everything", low > 0.9 and live("CueHero") == nil and live("CueDread"), low)
sfx("CueDread", { Stop = true })
low = lowest(1.7)
check("and the playlist crosses back in", low > 0.85 and track() and live("CueDread") == nil, low)

-- a cue that never loads, as on a phone with a bad line
Config.Sounds.TestNever = { Id = "rbxassetid://0", Group = "Cue", Kind = "Cue", Volume = 0.7 }
sfx("CueDread")
task.wait(1)
sfx("TestNever")
low = lowest(1)
check("a cue that never loads: the one before it plays on", low > 0.9 and live("CueDread") and not track(), low)
sfx("CueHero")
low = lowest(1)
check("until the next one comes", low > 0.9 and live("CueDread") == nil and live("CueHero"), low)
sfx("TestNever")
task.wait(0.3)
sfx("TestNever", { Stop = true })
low = lowest(1.7)
check("or the playlist does", low > 0.85 and track() and live("CueHero") == nil, low)
Config.Sounds.TestNever = nil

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
sfx("CrystalRing", { At = part })
task.wait(0.3)
part:Destroy()
task.wait(0.3)
local spot
for _, x in workspace.Terrain:GetDescendants() do
	spot = if x:IsA("Sound") and x.Name == "Sfx_CrystalRing" and x.IsPlaying then x else spot
end
check("a 3D sound rings out when its part is gone", spot ~= nil and spot.TimePosition > 0.4, spot and spot.TimePosition)
sfx("ChoirSwell", { Within = 1.4 }) -- (alone it sounds for over seven seconds)
task.wait(0.3)
local swelling = live("ChoirSwell") ~= nil and live("ChoirSwell#2") ~= nil
task.wait(1.3)
check("Within ends all parts of a long sound", swelling and not (live("ChoirSwell") or live("ChoirSwell#2")))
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

local epic = Config.Films.CueEpic
since = os.clock()
sfx("CueEpic", { Land = 2 })
local e = begun("CueEpic")
place = epic.From + (epic.Hit - 2 + os.clock() - since) * (epic.Pitch or 1)
check("Land on a cue: its build-up comes first, in time", e and near(e.TimePosition, place, 0.05), e and e.TimePosition - place)
if e then
	e.TimePosition = epic.Lift[2] - 0.1
end
task.wait(0.05)
local lifted = level.Cue.Volume
quiet()
check("a cue's own quiet place is played louder, and only that", near(lifted, Config.Groups.Cue * epic.Lift[3], 0.15) and near(level.Cue.Volume, Config.Groups.Cue, 0.001), lifted)
sfx("CueEpic", { Land = epic.Lead + epic.Hit + 1 }) -- longer than the part of its build-up that is as loud as the music
check("before that the playlist plays on", live("CueEpic") == nil and track() ~= nil)
low = lowest(2.8)
check("and the cue crosses in where it is loud enough", low > 0.9 and live("CueEpic") and not track(), low)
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
check("one sound leads, one supports it, a hit always comes (AudioConfig.Kinds)", live("PetJoy") and live("SparkleRise") and live("HitBoom") and not (live("BellToll") or live("WhooshBig") or live("CloudCrackle")), table.concat(on6, " "))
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
sfx("CueDread")
sfx("HitBoom")
task.wait(0.5)
me:SetAttribute("FilmShot", nil)
task.wait(0.15)
check("a hit rings on after the film", live("HitBoom") ~= nil)
task.wait(0.75)
check("its cue waits for the next film's", live("CueDread") and near(live("CueDread").Volume, Config.Films.CueDread.Volume, 0.01))
task.wait(0.6)
check("bed, loop and riser end with the film", not (live("BedStorm") or live("RainLoop") or live("WindHiss") or live("RiserLong")))
low = lowest(1.6)
check("then the playlist takes over from the cue", low > 0.9 and track() and not live("CueDread"), low)
me:SetAttribute("FilmShot", 1)
sfx("CueDread")
local dread = begun("CueDread")
dread.TimePosition = Config.Films.CueDread.Till - 2
low = lowest(2.4)
check("a film longer than its cue hears it once more", low > 0.9 and live("CueDread") and not sounds(dread) and not track(), low)
sfx("CueHero")
task.wait(0.9)
me:SetAttribute("FilmShot", nil)
task.wait(0.8)
me:SetAttribute("FilmShot", 1)
low = lowest(1.6)
check("the next film keeps the cue until its own", low > 0.97 and live("CueHero") and not track(), low)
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
sfx("Hush", { For = 1 })
task.wait(0.8)
sfx("RainLoop", { For = 0.6, FadeOut = 0.2, Volume = 0.6 }) -- again while it is still on: the last call counts
local on = live("RainLoop") ~= nil and live("RiserReverse") ~= nil and loops.Volume < 0.05
task.wait(2.4)
check("without a film they sound, and end by themselves", on and not (live("RainLoop") or live("RainLoop#2") or live("RiserReverse"))
	and near(loops.Volume, Config.Groups.Loop, 0.02))

-- a phone loads the longer sounds when they are first played: this track is in no key, so it has not been loaded
Config.Sounds.TestLate = { Id = "rbxassetid://9048112554", Group = "SFX", Kind = "Action", Volume = 0.2, From = 3, MaxSeconds = 999 }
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
Config.Sounds.TestGone = { Id = "rbxassetid://1836058127", Group = "SFX", Kind = "Action", Volume = 0.2, From = 3, MaxSeconds = 999 }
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
