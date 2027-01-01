"""Records what every sound of the running game really does, frame by frame, and lists the faults a player would hear.
    python tools/studio_lock.py sound -- python tools/sound_trace.py run <part ...> [tag=now] [clip]     plays a session in Play and
                       records it; parts: join (a new save: the opening film, the first flight, the fall, the pick, the reveal, home), joinskip (the same, all of it skipped) or any of
                       hub flight one films fast frost (one Play on a save past the first flight; one: a single flight; skips: one with every film
                       skipped; skipfilms: films in the hub, skipped; frost: Boreas comes, a flight, he goes), or any of
                       wing egg ship gifts (one Play on a save of section 12: the Sandglass film, three Winter Eggs, the airship goes and comes home
                       and its banner, Daily and a chest). clip also records the real output, to compare.
                       AudioController and AudioConfig go from the disk into the place first
    python tools/sound_trace.py report <tag_part> ... [--all]                                            offline: the faults of recorded
                       sessions; --all lists every one instead of the worst of each kind
    python tools/sound_trace.py table <tag_part> ...                                                     offline: every section of play of
                       recorded sessions in one line: how loud the whole, the music and the effects are, how many sounds are heard at once,
                       what repeats fastest, what covers the music (docs/SOUND_MIX.md)
    python tools/sound_trace.py selftest                                                                 known faults, no Studio needed
Traces are in qa/sound (not committed). A client script writes down, every frame, each Sound that sounds: where in the recording it is,
its volume with those of its SoundGroups, its speed, its distance; and every PlaySfx call, film shot and state. With the samples
tools/sound_measure.py keeps in its cache the whole mix is put together again from that, so a fault is judged by how loud it was against
everything else that sounded. The rules are FAULTS below."""
import base64
import bisect
import compression.zstd as zstd
import json
import pathlib
import queue
import re
import subprocess
import sys
import threading
import time

import numpy as np

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import film_mix as fm  # noqa: E402
import sound_measure as sm  # noqa: E402

OUT = TOOLS.parent / "qa" / "sound"
SR = 44100
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "

PROBE = r"""
local RS, E, SS = game:GetService("RunService"), game:GetService("EncodingService"), game:GetService("SoundService")
local me = game:GetService("Players").LocalPlayer
local out = Instance.new("Folder")
out.Name = "SoundTrace"
out.Parent = me
local T0, SIZE = os.clock(), 262144
local parts = 0
local function put(kind, text)
	for a = 1, #text, 190000 do
		parts += 1
		local v = Instance.new("StringValue")
		v.Name, v.Value = string.format("%s%05d", kind, parts), string.sub(text, a, a + 189999)
		v.Parent = out
	end
end
local function stream(kind)
	local s = { b = buffer.create(SIZE), at = 0 }
	function s.flush()
		if s.at > 0 then
			local part = buffer.create(s.at)
			buffer.copy(part, 0, s.b, 0, s.at)
			put(kind, buffer.tostring(E:Base64Encode(E:CompressBuffer(part, Enum.CompressionAlgorithm.Zstd, 1))) .. ";")
			s.at = 0
		end
	end
	return s
end
local F, R = stream("F"), stream("R")
local log, logged = {}, 0
local function say(line)
	line = string.format("%.4f %s", os.clock() - T0, line)
	table.insert(log, line)
	logged += #line
	if logged > 150000 then
		put("L", table.concat(log, "\n") .. "\n")
		table.clear(log)
		logged = 0
	end
end
local voices, list, count = {}, {}, 0
local function add(d)
	if d:IsA("Sound") and not voices[d] then
		count += 1
		voices[d] = count
		table.insert(list, d)
		say(string.format("voice %d %s %s %s %s", count, string.match(d.SoundId, "%d+") or "0", d.SoundGroup and d.SoundGroup.Name or "-", if d.Looped then "loop" else "once", d:GetFullName()))
		d:GetPropertyChangedSignal("SoundGroup"):Connect(function()
			say(string.format("regroup %d %s", voices[d], d.SoundGroup and d.SoundGroup.Name or "-"))
		end)
		d.Destroying:Connect(function()
			say(string.format("gone %d %s", voices[d], tostring(d.IsPlaying)))
			local i = table.find(list, d)
			if i then
				table.remove(list, i)
			end
		end)
	end
end
for _, place in { SS, workspace, me, game:GetService("ReplicatedStorage"), game:GetService("Lighting") } do
	place.DescendantAdded:Connect(add)
	for _, d in place:GetDescendants() do
		add(d)
	end
end
local function text(v, deep)
	if typeof(v) == "Instance" then
		local at = if v:IsA("BasePart") then v.Position elseif v:IsA("Attachment") then v.WorldPosition else nil
		return v.Name .. (if at then string.format("@%.0f", (at - workspace.CurrentCamera.CFrame.Position).Magnitude) else "")
	elseif type(v) == "table" and not deep then
		local t = {}
		for k, x in v do
			table.insert(t, tostring(k) .. "=" .. text(x, true))
		end
		return table.concat(t, ",")
	end
	return tostring(v)
end
local mod = script.Parent:WaitForChild("ClientState", 30)
local State = require(mod)
State.Signals.Sfx:Connect(function(key, opts)
	say("sfx " .. tostring(key) .. " " .. (if opts then text(opts) else ""))
end)
State.Signals.FlightStateChanged:Connect(function(new)
	say("state " .. tostring(new))
end)
for _, name in { "FilmShot", "FilmName", "ActiveState", "CineState", "SoundMark", "QARevealMarks", "RevealFilmState" } do
	local function now()
		say("attr " .. name .. " " .. tostring(me:GetAttribute(name)))
	end
	me:GetAttributeChangedSignal(name):Connect(now)
	now()
end
local known = {}
local gains = {}
local function gainOf(g)
	local v = gains[g]
	if not v then
		v = g.Volume
		local up = g.Parent
		if up and up:IsA("SoundGroup") then
			v *= gainOf(up)
		end
		gains[g] = v
	end
	return v
end
local cost, frames = 0, 0
local going
going = RS.PreRender:Connect(function(dt)
	local t = os.clock()
	table.clear(gains)
	if F.at + 10 > SIZE then
		F.flush()
	end
	local n = 0
	for _, v in list do
		local on = v.IsPlaying
		if (on or v.Playing) and v.PlaybackSpeed > 0 then -- (at speed 0 AudioController keeps a long recording ready)
			if R.at + 27 > SIZE then
				R.flush()
			end
			local b, a = R.b, R.at
			local g = v.SoundGroup
			local far = -1
			local up = v.Parent
			if up and (up:IsA("Attachment") or up:IsA("BasePart")) then
				far = ((if up:IsA("Attachment") then up.WorldPosition else up.Position) - workspace.CurrentCamera.CFrame.Position).Magnitude
			end
			buffer.writeu16(b, a, voices[v])
			buffer.writeu8(b, a + 2, (if on then 1 else 0) + (if v.IsLoaded then 2 else 0) + (if v.Playing then 4 else 0))
			buffer.writef32(b, a + 3, v.TimePosition)
			buffer.writef32(b, a + 7, v.Volume)
			buffer.writef32(b, a + 11, if g then gainOf(g) else 1)
			buffer.writef32(b, a + 15, v.PlaybackSpeed)
			buffer.writef32(b, a + 19, far)
			buffer.writef32(b, a + 23, v.PlaybackLoudness)
			R.at += 27
			n += 1
		end
	end
	buffer.writef32(F.b, F.at, t - T0)
	buffer.writef32(F.b, F.at + 4, dt)
	buffer.writeu16(F.b, F.at + 8, n)
	F.at += 10
	for g, v in gains do
		if math.abs((known[g] or -1) - v) > 0.004 then
			known[g] = v
			say(string.format("group %s %.4f", g.Name, v))
		end
	end
	cost += os.clock() - t
	frames += 1
end)
me:GetAttributeChangedSignal("SoundTraceEnd"):Connect(function()
	going:Disconnect()
	for v, i in voices do
		say(string.format("length %d %.4f %s", i, v.TimeLength, tostring(v.IsLoaded)))
	end
	say(string.format("cost %.3f ms a frame, %d frames, %d voices, %.0f MB of sound", cost / math.max(frames, 1) * 1000, frames, count,
		game:GetService("Stats"):GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.Sounds)))
	F.flush()
	R.flush()
	put("L", table.concat(log, "\n") .. "\n")
	out:SetAttribute("Parts", parts)
end)
say("probe in")
"""
ROW = np.dtype([("v", "<u2"), ("flags", "u1"), ("pos", "<f4"), ("vol", "<f4"), ("group", "<f4"), ("speed", "<f4"), ("far", "<f4"), ("loud", "<f4")])
FRAME = np.dtype([("t", "<f4"), ("dt", "<f4"), ("n", "<u2")])


# ---------- the recording --------------------------------------------------------------------------------------------------
def unpack(pieces):
    """The blocks of one stream, each ended by ';' (a reply of Studio loses spaces and line breaks at its end)"""
    return b"".join(zstd.decompress(base64.b64decode(x)) for x in "".join(pieces).split(";") if x.strip())


def collect(run, name):
    """Takes the trace out of the running game and keeps it"""
    run(LP + "p:SetAttribute('SoundTraceEnd', true) task.wait(1) return 1", "Client")
    names = re.findall(r"[FRL]\d{5}", run(LP + "local o = {} for _, v in p.SoundTrace:GetChildren() do table.insert(o, v.Name) end table.sort(o) return table.concat(o, ' ')", "Client"))
    text = {}
    for n in names:
        size, got = 1, ""
        while len(got) < size:
            r = run(LP + f"local v = p.SoundTrace['{n}'].Value return #v .. ' ' .. string.sub(v, {len(got) + 1}, {len(got) + 95000})", "Client")
            size, piece = r.split(" ", 1) if " " in r else (0, "")
            size = int(size)
            piece = piece if len(got) + len(piece) <= size else piece[:size - len(got)]
            if not piece:
                break
            got += piece
        text.setdefault(n[0], []).append(got)
    OUT.mkdir(parents=True, exist_ok=True)
    kept = OUT / f"{name}.raw.json"
    kept.write_text(json.dumps(text), encoding="utf-8")  # a session takes minutes of everybody's Studio: keep it if reading it fails
    raw = {k: unpack(text.get(k, [])) for k in "FR"}
    np.savez_compressed(OUT / f"{name}.npz", frames=np.frombuffer(raw["F"], FRAME), rows=np.frombuffer(raw["R"], ROW))
    (OUT / f"{name}.log").write_text("\n".join(text.get("L", [])), encoding="utf-8")
    kept.unlink()
    print(f"trace {name}: {len(raw['F']) // FRAME.itemsize} frames, {len(raw['R']) // ROW.itemsize} rows;", (text.get("L", ["?"])[-1].strip().splitlines() or ["?"])[-1], flush=True)


SAVE = {"WingPower": 4200, "WingTier": 2, "EquippedWingTier": 2, "Stardust": 2e9, "TotalFlights": 12, "Landings": 12, "TutorialDone": True, "IntroDone": True, "LikedGame": True, "FtueStep": 6, "BestZone": 2, "PetUidCounter": 20,
        "UnlockedIndexIds": {k: True for k in ("SkyChick", "CloverLadybug", "WindBunny", "CloudPuppy", "GoldenRobin", "BalloonPiglet", "ZephyrDragonfly")},
        "OwnedPets": {f"p{i}": {"SpeciesId": "SkyChick", "Rarity": "Common", "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1765000000, "Locked": False} for i in range(1, 7)}}


def pet(species, rarity):
    return {"Uid": "", "SpeciesId": species, "Rarity": rarity, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True}


LATE = {**SAVE, "WingPower": 4e9, "WingTier": 12, "EquippedWingTier": 12, "Stardust": 2e13, "TotalFlights": 60, "Landings": 60, "BestZone": 12, "SeenZone": 12,
        "ClaimedMilestones": {str(z): True for z in range(1, 13)}, "BagCapacity": 60}
LATER = ("wing", "egg", "ship", "gifts")


FILMS = {  # as tools/cine_clip.py plays them
    "Unbox": {"Skin": "Gift", "Title": "PLAYTIME GIFT", "Pets": [pet("CloudPuppy", "Rare")], "Tiles": [{"Icon": "icon_cash", "Text": "+$1.2K"}], "Short": False},
    "Merge": {"SpeciesId": "SkyChick", "SizeTier": "Massive", "From": "Normal", "MutMod": "None", "Short": False},
    "Wings": {"Tier": 3, "Short": False},
    "Index": {"ZoneId": 1, "Reward": "Pedestal", "Stardust": 1000, "Short": False},
}


class Drive:
    """Plays the game through its Studio seams, with a mark in the trace for every step"""

    def __init__(self):
        import studio
        self.s = studio

    def cli(self, code):
        return self.s.run(LP + code, "Client").strip()

    def srv(self, code):
        return self.s.run(SP + code, "Server").strip()

    def game(self, code):
        """runs code among the game's own scripts: what it requires is what the game uses"""
        return self.s.run(LP + "local s = Instance.new('LocalScript') s.Name = 'SoundTraceDo' s.Source = " + self.s.lstr(
            "local me, S = game:GetService('Players').LocalPlayer, script.Parent local State = require(S:WaitForChild('ClientState')) " + code) + " s.Parent = p.PlayerScripts return 1", "Client")

    def mark(self, name):
        print("  ", name, flush=True)
        self.cli(f"p:SetAttribute('SoundMark', {json.dumps(name)}) return 1")

    def set(self, key, value, dm="Client"):
        return self.s.run(LP + f"p:SetAttribute({json.dumps(key)}, {value if isinstance(value, str) and value == 'nil' else json.dumps(value)}) return 1", dm)

    def until(self, what, seconds, start=0.0):
        """waits in the client until the Luau condition holds; False when it never does"""
        t0 = time.time()
        time.sleep(start)
        while time.time() - t0 < seconds:
            r = self.cli(f"local t = os.clock() while os.clock() - t < 12 do if {what} then return 'YES' end task.wait(0.05) end return 'NO'")
            if r.endswith("YES"):
                return True
        print("   never:", what, flush=True)
        return False

    CALM = "(p:GetAttribute('CineState') or '') == '' and p:GetAttribute('FilmName') == nil and p:GetAttribute('FilmShot') == nil"

    def film(self, kind, name=None, case=None):
        """case = a row of cine_clip.py's CASES instead of one of FILMS"""
        self.mark(name or f"film {kind}")
        self.set("QACineFresh", True)
        self.cli(f"p:SetAttribute('QACine', '') task.wait(0.1) p:SetAttribute('QACine', {self.s.lstr(json.dumps(case or {'Kind': kind, 'Data': FILMS[kind]}))}) return 1")
        self.until("(p:GetAttribute('CineState') or '') ~= ''", 6)

    def over(self, seconds=110):  # a gift with a pet in it goes on into his reveal
        self.until(self.CALM, seconds)

    def click(self, x=0.5, y=0.4):
        a, b = self.cli(f"local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X * {x}, v.Y * {y})").split()[-2:]
        self.s.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(a), "y": int(b)}, {"action": "mouseButtonClick", "mouse_button": "left"}]})

    def plaza(self):
        self.srv("p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1")
        time.sleep(1)

    def rescue(self, slot=2):
        """the fall, the pick, the reveal and the way home"""
        self.until("string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' pick=', 1, true)", 70)
        time.sleep(1.2)
        self.mark("the pick")
        self.cli(f"p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', 'double:{slot}') return 1")
        self.until("p:GetAttribute('ActiveState') == 'Hub' and " + self.CALM, 90)

    # ---- the parts
    def join(self):
        self.mark("join")
        self.until("p:GetAttribute('ActiveState') == 'Flying' or p:GetAttribute('FlightState') == 'Flying'", 60)
        self.mark("first flight")
        self.rescue()
        self.mark("home, first pet")
        time.sleep(9)

    def hub(self):
        self.mark("hub")
        self.plaza()
        time.sleep(4)
        self.mark("windows opened and closed quickly")
        for n in ("Shop", "Pets", "Wings", "Index", "Daily", "Gifts", "Settings", "SkyTree"):
            self.cli(f"p:SetAttribute('QAOpenScreen', '{n}') task.wait(0.45) p:SetAttribute('QAOpenScreen', '') task.wait(0.2) return 1")
        time.sleep(1.5)
        self.mark("training")
        self.srv("local W = require(game.ReplicatedStorage.Config.WorldConfig) local i = p:GetAttribute('AssignedPlotIndex') or 1 p.Character:PivotTo(W.TrainSpot(i) * CFrame.new(0, 3.4, -6)) "
                 "task.wait(1.5) p.Character:PivotTo(W.TrainSpot(i) + Vector3.new(0, 3.4, 0)) return 1")
        time.sleep(1.5)
        self.set("QATrain", "auto")
        time.sleep(8)
        self.set("QATrain", "nil")
        self.plaza()
        self.mark("purchases and claims")
        self.game("local r = require(game.ReplicatedStorage.Shared.Remotes).Get('HubAction') for _, a in { { 'BuyLevel', { Key = 'Income' } }, { 'BuyLevel', { Key = 'Luck' } }, { 'BuyLevel', { Key = 'Nothing' } }, "
                  "{ 'ClaimDaily' }, { 'ClaimPlaytime', { Index = 1 } }, { 'CollectAll' }, { 'BuyLevel', { Key = 'Income' } } } do r:FireServer(a[1], a[2]) task.wait(0.35) end")
        time.sleep(3.5)
        self.mark("a track near its end")
        self.game("local C = require(game.ReplicatedStorage.Shared.AudioConfig) for _, s in game:GetService('SoundService'):GetChildren() do local d = s:IsA('Sound') and C.Sounds[string.sub(s.Name, 5)] "
                  "if d and d.Group == 'Music' and s.IsPlaying then s.TimePosition = (d.Till or s.TimeLength) - 3.5 end end")
        time.sleep(8)
        self.mark("the settings' sliders")
        self.game("local s = table.clone(State.Settings) for i = 1, 20 do s.MusicVolume = 1 - 0.03 * i s.SfxVolume = 1 - 0.03 * i State.Signals.SettingsChanged:Fire(s) task.wait(0.03) end task.wait(0.6) State.Signals.SettingsChanged:Fire(State.Settings)")
        time.sleep(3)
        self.mark("character reset")
        self.srv("p.Character:FindFirstChildOfClass('Humanoid').Health = 0 return 1")
        time.sleep(9)

    def fly(self, wing, auto, roll, name):
        self.mark(name)
        self.s.run(f"local ss = game:GetService('ServerStorage') ss:SetAttribute('TestWing', '{wing}') ss:SetAttribute('TestRoll', '{roll}') return 1", "Server")
        self.until(f"tostring(p:GetAttribute('WingTier')) == '{wing.split(':')[0]}'", 20)
        time.sleep(1)
        m1 = (TOOLS / "gates" / "m1_start.luau").read_text(encoding="utf-8").replace('local AUTOTEST = "1:Perfect"', f'local AUTOTEST = "{auto}"')
        print("  ", self.s.run(m1, "Server")[-60:])
        self.until("p:GetAttribute('ActiveState') == 'Flying'", 40)
        self.until("p:GetAttribute('ActiveState') ~= 'Flying'", 120)
        self.mark(name + ": the fall")
        self.rescue()
        self.mark(name + ": home")
        time.sleep(7)

    def one(self):
        self.fly("6:200000", "1:Perfect", "CosmicLion", "one flight")

    def flight(self):
        self.fly("6:200000", "1:Perfect", "CosmicLion", "perfect launch")
        self.fly("2:9000", "2:Miss", "SkyChick", "missed launch")

    def tapping(self, what, seconds):
        """taps the screen, as a player who wants to get on, until the Luau condition holds"""
        t0 = time.time()
        while time.time() - t0 < seconds:
            self.click()
            if self.cli(f"task.wait(0.5) return if {what} then 'YES' else 'NO'").endswith("YES"):
                return
        print("   never:", what, flush=True)

    def skips(self):
        """a flight of which every film is skipped as soon as it can be"""
        self.mark("all skipped: takeoff")
        self.s.run("local ss = game:GetService('ServerStorage') ss:SetAttribute('TestRoll', 'CosmicLion,CosmicLion,CosmicLion') return 1", "Server")
        print("  ", self.s.run((TOOLS / "gates" / "m1_start.luau").read_text(encoding="utf-8"), "Server")[-60:])
        self.tapping("p:GetAttribute('ActiveState') == 'Flying' and p:GetAttribute('FilmName') == nil", 30)
        self.mark("all skipped: flight")
        self.until("p:GetAttribute('ActiveState') ~= 'Flying'", 60)
        self.mark("all skipped: the fall")
        self.tapping("string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' pick=', 1, true)", 30)
        self.mark("all skipped: the pick and the reveal")
        time.sleep(1.5)
        self.cli("p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', '2') return 1")
        self.tapping("p:GetAttribute('ActiveState') == 'Hub' and " + self.CALM, 60)
        self.mark("all skipped: home")
        time.sleep(5)

    def skipfilms(self):
        """films in the hub, skipped in the middle: a pair of wings, a gift with a rare pet, an egg with a boss, a finished page"""
        self.plaza()
        cases = self.cases()
        for name in ("wings12", "unbox", "boss_AuroraWyrm", "index5"):
            self.film("", f"film {name}, skipped", cases[name])
            time.sleep(5)
            self.tapping(self.CALM, 30)
            time.sleep(3)

    def joinskip(self):
        """a new player who skips the opening film and whatever else he can"""
        self.mark("new player, all skipped: opening")
        self.tapping("p:GetAttribute('ActiveState') == 'Flying' and p:GetAttribute('FilmName') == nil", 50)
        self.mark("new player, all skipped: flight")
        self.until("p:GetAttribute('ActiveState') ~= 'Flying'", 60)
        self.mark("new player, all skipped: the fall")
        self.tapping("string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' pick=', 1, true)", 30)
        time.sleep(1.5)
        self.mark("new player, all skipped: the pick and the reveal")
        self.cli("p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', '1') return 1")
        self.tapping("p:GetAttribute('ActiveState') == 'Hub' and " + self.CALM, 60)
        self.mark("new player, all skipped: home")
        time.sleep(5)

    def films(self):
        self.plaza()
        for kind in ("Unbox", "Merge", "Wings"):
            self.film(kind)
            self.over()
            time.sleep(2.5)
        self.film("Index", name="film Index, skipped after 4 s")
        time.sleep(4)
        self.click()
        self.over()
        time.sleep(3)
        self.film("Unbox", name="one film straight after the other")
        self.film("Merge", name="the second one asked for while the first plays")
        time.sleep(3)
        self.mark("a sky event comes during a film")
        self.event("Storm")
        self.over(110)
        time.sleep(14)
        self.event("")
        self.set("QAReduced", True)
        self.film("Unbox", name="film Unbox under Reduced Motion")
        self.over()
        self.set("QAReduced", "nil")
        time.sleep(3)
        self.mark("Sky Tree film")
        self.cli("p:SetAttribute('QACineFresh', true) local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) "
                 "p.Character:PivotTo(W.StationCFrame('SkyTree') * CFrame.new(6, 3.4, -6)) task.wait(1.2) for _, d in workspace.HubIsland:GetDescendants() do "
                 "if d:IsA('ProximityPrompt') and d:GetAttribute('Station') == 'SkyTree' then d:InputHoldBegin() task.wait(0.1) d:InputHoldEnd() end end return 1")
        self.until("not (" + self.CALM + ")", 8)
        self.over()
        time.sleep(4)
        self.cli("p:SetAttribute('QAOpenScreen', 'SkyTree') p:SetAttribute('QAOpenScreen', '') return 1")  # its window is open now

    def cases(self):
        was, sys.argv = sys.argv, [sys.argv[0], "sound"]  # it reads them, too
        import cine_clip
        sys.argv = was
        return cine_clip.CASES

    def wing(self):
        self.plaza()
        time.sleep(3)
        self.film("Wings", "film Sandglass Wings", {"Kind": "Wings", "Data": {"Tier": 13, "Short": False}})
        self.over()
        time.sleep(4)

    def egg(self):
        self.film("Eggs", "film Winter Eggs, three", self.cases()["egg3"])
        self.over(150)
        time.sleep(4)

    def ship(self):
        self.srv("local b = workspace:FindFirstChild('AirshipBerth', true) p.Character:PivotTo(CFrame.new(b.Position) * CFrame.new(0, 6, 0) * CFrame.new(-b.CFrame.LookVector * 34)) return 1")
        self.cli("p:SetAttribute('ShipCrew', 'SkyChick:None,WindBunny:None') p:SetAttribute('ShipLook', math.max(p:GetAttribute('ShipLook') or 0, 1)) p:SetAttribute('ShipCrates', 0) p:SetAttribute('ShipSailing', false) return 1")
        time.sleep(5)
        self.mark("the airship leaves")
        self.set("ShipSailing", True)
        time.sleep(7)
        self.mark("the airship comes home with crates")
        self.set("ShipCrates", 2)
        self.set("ShipSailing", False)
        time.sleep(9)
        self.mark("Airship Unlocked banner")
        self.set("QAShipCard", "Show")
        time.sleep(8)
        self.set("QAShipCard", "Wait")
        self.click(0.04, 0.5)
        time.sleep(3)

    def gifts(self):
        self.plaza()
        self.mark("Daily window")
        self.set("QAOpenScreen", "Daily")
        time.sleep(3)
        self.set("QAOpenScreen", "")
        for name, case in (("Daily reward, day 2", "daily2"), ("Daily chest", "chest24")):
            self.film("Unbox", name, self.cases()[case])
            self.over()
            time.sleep(4)
        self.mark("an hourly chest, really claimed")
        self.game("require(game.ReplicatedStorage.Shared.Remotes).Get('HubAction'):FireServer('ClaimChest', { Chest = '1h' })")
        time.sleep(3)
        self.over()
        time.sleep(3)

    def event(self, name):
        self.s.run("local now = os.time() for _, d in game:GetService('ReplicatedStorage'):GetDescendants() do if d.Name == 'WorldEventUpdate' and d:IsA('RemoteEvent') then "
                   f"d:FireAllClients({{ activeEvent = {json.dumps(name) if name else 'nil'}, endsAtUnix = now + 180, surgeEndsAtUnix = 0 }}) end end return 1", "Server")

    def boreas(self, seconds):
        """his clock on the server: he comes, or goes again, in so many seconds (a visit only told to the client ends with the server's next word)"""
        self.s.run("local E = require(game:GetService('ReplicatedStorage').Config.EventsConfig) local s = E.FrostState(os.time()) "
                   f"local move = (if s.Active then s.EndsAt else s.NextAt) - os.time() - {seconds} "
                   "workspace:SetAttribute('FrostShift', (tonumber(workspace:GetAttribute('FrostShift')) or 0) + move) return 1", "Server")

    def frost(self):
        self.plaza()
        self.mark("Boreas comes")
        self.boreas(3)
        time.sleep(28)
        self.fly("6:200000", "1:Perfect", "SkyChick", "a flight while he is there")
        self.mark("Boreas goes")
        self.boreas(2)
        time.sleep(18)

    def fast(self):
        self.game("require(S.Cine.FilmSpeed).Set(true)")
        for kind in ("Unbox", "Merge", "Wings"):
            self.film(kind, name=f"film {kind} at double speed")
            self.over()
            time.sleep(2)
        self.fly("6:200000", "1:Perfect", "StormDragon", "faster films, a flight")
        self.game("require(S.Cine.FilmSpeed).Set(false)")


def patient(keep, limit=60):
    """studio.keep with a deadline: Studio loses a reply now and then, and whoever reads it then waits for good, with the whole
    queue behind them (2026-12-22, five minutes). The call is asked again, over a connection of its own (they are per thread)."""
    def worker(jobs):
        while True:
            tool, args, back = jobs.get()
            back.put(keep(tool, args))

    def begin():
        jobs = queue.Queue()
        threading.Thread(target=worker, args=(jobs,), daemon=True).start()
        return jobs
    now = [begin()]

    def ask(tool, args):
        for _ in range(3):
            back = queue.Queue()
            now[0].put((tool, args, back))
            try:
                return back.get(timeout=limit)
            except queue.Empty:
                print(f"   no reply to {tool} in {limit} s: asked again", flush=True)
                now[0] = begin()
        raise SystemExit(f"Studio does not answer {tool}")
    return ask


def play(parts, tag, clip):
    import studio
    import studio_win
    studio.keep = patient(studio.keep)
    d, new = Drive(), bool({"join", "joinskip"} & set(parts))
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is playtesting")
    subprocess.run([sys.executable, str(TOOLS / "ship.py"), "AudioController", "AudioConfig", "--no-smoke"])  # what is on disk is what gets measured
    save = None if new else studio.lstr(json.dumps(LATE if set(parts) & set(LATER) else SAVE))
    studio.run(f"local S = game:GetService('ServerStorage') S:SetAttribute('TestOldSave', {save or 'nil'}) S:SetAttribute('TestSessionSeconds', {'nil' if new else 990}) return 1", "Edit")
    studio_win.run("show")
    name = f"{tag}_{'_'.join(parts)}"
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        try:
            for _ in range(40):
                r = studio.run(LP + "if not p then return 'none' end local s = Instance.new('LocalScript') s.Name = 'SoundTraceProbe' s.Source = " + studio.lstr(PROBE) + " s.Parent = p:WaitForChild('PlayerScripts') return 'probe'", "Client")
                if r.endswith("probe"):
                    break
                time.sleep(0.5)
            print(r[-60:], flush=True)
            if clip:
                studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            if not new:
                d.until("p:GetAttribute('ActiveState') == 'Hub' and p:GetAttribute('DataLoaded') == true", 90)
                time.sleep(4)
            for part in parts:
                getattr(d, part)()
            if clip:
                r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
                m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
                if m:
                    y = sm.clip(m.group(1).replace("\\\\", "\\"))
                    OUT.mkdir(parents=True, exist_ok=True)
                    np.savez_compressed(OUT / f"{name}_heard.npz", y=(y.mean(1) * 32767).astype(np.int16))
            collect(studio.run, name)
            con = studio.call("get_console_output", {})
            bad = [x for x in con.splitlines() if re.search(r"SoundTrace|AudioController|AudioConfig|Sfx_|rror", x) and "TeamCreate" not in x and "DataStore" not in x]
            print("\n".join(bad[-12:]), flush=True)
        finally:
            print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
    finally:
        time.sleep(1.5)
        studio.run("local S = game:GetService('ServerStorage') for _, k in { 'TestOldSave', 'TestSessionSeconds', 'TestWing', 'TestRoll' } do S:SetAttribute(k, nil) end return 1", "Edit")
    return name


# ---------- what happened, worked out offline -------------------------------------------------------------------------------
class Run:
    """One voice from the moment it sounds until it stops, is played again from somewhere else, or is destroyed"""


def parts_of(keys):
    """'Key#2' -> (key, its row, the part's row)"""
    out = {}
    for k, d in keys.items():
        for i, p in enumerate(fm.parts(d)):
            out[k + (f"#{i + 1}" if i else "")] = (k, d, p)
    return out


class Trace:
    def __init__(self, name):
        z = np.load(OUT / f"{name}.npz")
        self.name, self.frames, rows = name, z["frames"], z["rows"]
        self.t = self.frames["t"].astype(float)
        self.log, self.voices, self.calls, self.marks, self.shots, self.states = [], {}, [], [], [], []
        for line in (OUT / f"{name}.log").read_text(encoding="utf-8").splitlines():
            m = re.match(r"([\d.]+) (\w+) ?(.*)", line)
            if not m:
                continue
            t, kind, rest = float(m[1]), m[2], m[3]
            if kind == "voice":
                i, aid, group, loop, path = rest.split(" ", 4)
                self.voices[int(i)] = {"id": aid, "group": group, "loop": loop == "loop", "name": path.rsplit(".", 1)[-1].removeprefix("Sfx_"), "path": path, "length": 0.0}
            elif kind == "regroup":
                i, group = rest.split(" ")
                self.voices[int(i)].setdefault("later", []).append((t, group))
            elif kind == "length":
                i, length, _ = rest.split(" ")
                self.voices[int(i)]["length"] = float(length)
            elif kind == "sfx":
                key, _, given = rest.partition(" ")
                o = {}
                for bit in filter(None, given.split(",")):
                    k, _, v = bit.partition("=")
                    o[k] = float(v) if re.fullmatch(r"-?[\d.]+(e-?\d+)?", v) else v == "true" if v in ("true", "false") else v
                self.calls.append((t, key, o))
            elif kind == "attr" and rest.startswith("SoundMark"):
                self.marks.append((t, rest[10:]))
            elif kind == "attr" and rest.startswith("FilmShot"):
                self.shots.append((t, int(rest[9:]) if rest[9:].isdigit() else 0))
            elif kind in ("attr", "state"):
                self.states.append((t, rest))
            self.log.append((t, kind, rest))
        self.keys = fm.every()
        self.parts = parts_of(self.keys)
        self.runs = self.split(rows)

    def when(self, t):
        """'12.34 s, while ...': the session's step, and the film's shot if one runs"""
        i = bisect.bisect_right([m[0] for m in self.marks], t) - 1
        j = bisect.bisect_right([m[0] for m in self.shots], t) - 1
        return f"{t:7.2f} s ({self.marks[i][1] if i >= 0 else 'start'}{f', shot {self.shots[j][1]}' if j >= 0 and self.shots[j][1] else ''})"

    def split(self, rows):
        n = self.frames["n"].astype(int)
        frame = np.repeat(np.arange(len(n)), n)[: len(rows)]
        order = np.lexsort((frame, rows["v"]))
        rows, frame = rows[order], frame[order]
        out = []
        for v in np.unique(rows["v"]):
            a, b = np.searchsorted(rows["v"], [v, v + 1])
            r, f, info = rows[a:b], frame[a:b], self.voices[int(v)]
            on, pos, t = (r["flags"] & 1) > 0, r["pos"].astype(float), self.t[f]
            length = info["length"] or 1e9
            part = self.parts.get(info["name"], ("", {}, {}))[2]
            turn = (part.get("From", 0), part["Till"]) if info["loop"] and part.get("Till") else (0, length)  # between which places a loop goes round
            step, dt = np.diff(pos), np.diff(t)
            want = r["speed"][:-1] * dt
            wrap = info["loop"] & (step < -0.5 * (turn[1] - turn[0]))
            behind = r["speed"][:-1] * np.concatenate([[0], np.where(dt[:-1] > 0.1, dt[:-1], 0)])  # after a long frame TimePosition is as old as that frame
            cut = (np.diff(f) > 1) | ((step < -0.06) & ~wrap) | (step > want + behind + 0.35) | (on[1:] != on[:-1])
            edge = [0, *(np.flatnonzero(cut) + 1), len(r)]
            for x, y in zip(edge, edge[1:]):
                if not on[x]:
                    continue
                q = Run()
                q.v, q.info, q.name, q.id, q.group, q.turn = int(v), info, info["name"], info["id"], info["group"], turn
                q.f, q.t, q.pos = f[x:y], t[x:y], pos[x:y]
                q.vol, q.group_gain, q.speed, q.far, q.loud, q.ready = (r[k][x:y].astype(float) for k in ("vol", "group", "speed", "far", "loud", "flags"))
                q.ready = (r["flags"][x:y] & 2) > 0
                q.gain = q.vol * q.group_gain
                near = q.far >= 0
                q.att = np.where(near, np.minimum(np.minimum(12 / np.maximum(q.far, 12), 1), (np.clip(90 - q.far, 0, 78) / 78) ** 2), 1.0)  # InverseTapered, AudioController's 12 to 90 studs
                q.start, q.end = q.t[0], q.t[-1]
                q.again = y < len(r) and f[y] - f[y - 1] == 1 and on[y]  # the same voice goes on elsewhere in the recording: played again, or moved
                q.last = y == len(r) and f[-1] >= len(n) - 2  # the recording stopped, not the sound
                q.key, q.row, q.part = self.parts.get(q.name, (q.name, {}, {}))
                q.group = ([g for at, g in info.get("later", []) if at < q.start + 0.005] or [q.group])[-1]
                q.music = q.group == "Music"
                q.direct = q.group in fm.DIRECT  # round the limiter
                out.append(q)
        return sorted(out, key=lambda q: q.start)

    # ---- the mix
    def signal(self, q):
        """(first sample, what this run sounded like, its share of the recording's end left out)"""
        y, sr, _ = sm.load(q.id)
        a, b = int(q.start * SR), int((q.end + 1 / 60) * SR)
        n = max(b - a, 1)
        at = np.arange(n) / SR + q.start
        speed = np.interp(at, q.t, q.speed)
        run = np.concatenate([[0], np.cumsum(speed[:-1])]) / SR
        length = q.info["length"] or len(y) / sr
        if q.info["loop"]:
            a0, round_ = q.turn[0], (min(q.turn[1], length) - q.turn[0])
            whole = q.pos + round_ * np.cumsum(np.concatenate([[0], np.diff(q.pos) < -0.5 * round_]))
        else:
            whole = q.pos
        k = np.clip(((q.t - q.start) * SR).astype(int), 0, n - 1)
        live = np.flatnonzero(whole > whole[0] + 1e-4)  # it stands still until it has loaded
        off = float(np.median(whole[live] - run[k[live]])) if len(live) else whole[0]
        p = off + run
        if q.info["loop"]:
            p = np.where(p > a0 + round_, a0 + (p - a0) % round_, p)
        out = np.interp(p * sr, np.arange(len(y)), y, left=0, right=0) * np.interp(at, q.t, q.gain * q.att)
        q.zero = q.start - (off - q.part.get("From", 0)) / max(q.speed[0], 0.01) - q.part.get("Wait", 0)  # when its start would have been heard
        q.place = max(q.pos[-1], float(p[-1]))  # how far it came in its recording: after a long frame TimePosition is as old as that frame
        return a, out

    def mix(self):
        n = int((self.t[-1] + 1) * SR)
        self.music = np.zeros(n)
        fx, loops = np.zeros((2, n))
        for q in self.runs:
            try:
                a, y = self.signal(q)
            except FileNotFoundError:
                q.y = None
                continue
            y = y[: n - a]
            q.a, q.y = a, y.astype(np.float32)
            (self.music if q.music else loops if q.direct else fx)[a:a + len(y)] += y
        if hasattr(fm, "levelled"):
            self.out, self.cut = fm.limited((fx, loops, self.music))
            self.music = fm.levelled(self.music)
        else:  # the game before 2026-12-22, with film_mix as it was
            self.out, self.cut = fm.limited((fx, self.music))
        self.all = fx + loops + self.music
        return self


BANDS = (90, 250, 700, 2000, 6000)


def bands(y):
    """Level of a short stretch in six bands, dBFS"""
    if len(y) < 64:
        return np.full(6, -120.0)
    p = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2 / (len(y) ** 2 * 0.09375)
    f = np.fft.rfftfreq(len(y), 1 / SR)
    edge = np.searchsorted(f, [20, *BANDS, 16000])
    return np.array([10 * np.log10(p[a:b].sum() + 1e-12) for a, b in zip(edge, edge[1:])])


WEIGHT = np.array([-14, -5, 0, 0, 2, -3])  # how much less than the middle a small speaker and the ear make of each band


def stands_out(own, rest):
    """By how many dB the best band of one sound is over everything else (and over silence at -58 dBFS)"""
    own, rest = own + WEIGHT, np.maximum(rest + WEIGHT, -58)
    return float((own - rest).max())


def level(y):
    return float(10 * np.log10(np.mean(np.asarray(y, float) ** 2) + 1e-12)) if len(y) else -120.0


def fades(q):
    """Every place where the run's own volume falls by 20 dB or more, or the run stops while it is up: (second it begins to fall, seconds it takes, dB at the
    beginning under its loudest, what did it)"""
    g = 20 * np.log10(np.maximum(q.gain * q.att, 1e-5))
    out, i, n = [], 0, len(g)
    top = g.max()
    while i < n - 1:
        if g[i] > top - 26 and g[i + 1] < g[i] - 0.15:
            j = i + 1
            while j < n - 1 and g[j + 1] < g[j] + 0.02:
                j += 1
            low = np.flatnonzero(g[i:j + 1] <= g[i] - 20)
            if len(low):
                own = 20 * np.log10(np.maximum(q.vol, 1e-5))
                far = 20 * np.log10(np.maximum(q.att, 1e-5))
                k = i + low[0]
                why = "its own volume" if own[i] - own[k] > 12 else "it went away" if far[i] - far[k] > 12 else "its group"
                out.append((q.t[i], q.t[k] - q.t[i], g[i] - top, why))
            i = j
        else:
            i += 1
    return out


def over_by_itself(q, t):
    """Whether the recording, whatever the voice's volume does, has died away by second t: 20 dB under its loudest until then"""
    own = np.interp(np.arange(len(q.y)) / SR + q.start, q.t, q.gain * q.att)
    _, e = sm.envelope(q.y / np.maximum(own, 0.05 * own.max() + 1e-9), SR, 10, 5)
    k = min(max(int((t - q.start) / 0.005), 2), len(e))
    return len(e) > 3 and e[max(k - 3, 0):k + 2].min() < 0.1 * e[:k + 2].max()


# ---------- the faults ------------------------------------------------------------------------------------------------------
FAULTS = {
    "cut": "a sound stops, or falls by 20 dB in under 0.15 s, while it is over 3 dB over everything else",
    "pulled down": "a held breath or another group change takes 20 dB off a sound that stands out in under 0.3 s (a loop: 0.15 s)",
    "late": "a part of a key is heard over 40 ms away from where it was due (a loop or a bed, which marks no moment: 0.25 s)",
    "missing": "a part of a key never sounded",
    "doubled": "one recording is on twice within 12 ms: it phases",
    "pumping": "the limiter takes over 6 dB off a loop or bed that is heard (off the tail of a hit: for 0.4 s or more), because of another sound",
    "clips": "the mix goes over full scale",
    "buried": "a hit, a voice or a reward, with all that starts with it, is never less than 3 dB under the rest by the time it is loudest",
    "seam": "a loop dips by 9 dB or more where it starts over",
    "left over": "a film's loop or bed goes on for over 3 s after the film",
    "after a skip": "an effect of the skipped part is heard over 0.35 s after the skip, or over three effects begin within half a second of it",
    "gone far": "a 3D sound is lost because the camera went away",
    "music gap": "no music for over 50 ms",
    "music dips": "the music is 5 dB or more under its own level for over 0.6 s",
    "music jumps": "a tune goes on from another place than where it was left",
    "music restarts": "a tune that was in progress begins again (the reveals' always begins anew)",
    "two tracks": "two pieces of music at once for longer than a crossfade (1.8 s)",
}
IMPORTANT = re.compile(r"^(Hit|Timing|Purchase|CoinGain|UIError|Reveal|Pet|Monster|Fanfare|EventStart|Landing|Launch|Whack|Notify|Ring|Pickup|CloudHit|GateShatter)")


def around(tr, q, t, seconds, before=False):
    """(this run's own bands, everything else's) over `seconds` from second t on, or up to it"""
    a = int((t - seconds if before else t) * SR)
    b = a + int(seconds * SR)
    own = np.zeros(b - a)
    x, y = max(a, q.a), min(b, q.a + len(q.y))
    if y > x:
        own[x - a:y - a] = q.y[x - q.a:y - q.a]
    whole = tr.all[max(a, 0):b]
    rest = whole - own[-len(whole):] if len(whole) else own * 0
    return bands(own), bands(rest)


def expected(call, d, part, first, speed):
    """The second at which the part's own start would be heard, had everything gone as asked"""
    t, _, o = call
    zero = t
    if isinstance(o.get("Land"), float) and d.get("Hit"):
        begin = o.get("From", d.get("From", 0))
        zero += o["Land"] - (d["Hit"] * d.get("Pitch", 1) - begin + d.get("From", 0)) / (speed * d.get("Pitch", 1))
    if first and "From" in o:
        zero -= (o["From"] - d.get("From", 0)) / (speed * d.get("Pitch", 1))
    return zero


def find(tr):
    out = []

    def add(kind, t, what, size):
        out.append((kind, t, what, float(size)))

    ends = [t for t, k, _ in tr.calls if k == "FilmEnd"] + [t for t, n in tr.shots if n == 0]
    sounding = [q for q in tr.runs if q.y is not None]

    # cut, pulled down, gone far
    for q in sounding:
        left = (q.info["length"] - q.place) / max(q.speed[-1], 0.01)
        stopped = not q.last and (q.info["loop"] or left > 0.08) and q.gain[-1] > 0.6 * q.gain[-4:].max()
        falls = fades(q)
        if stopped and not q.music and 20 * np.log10(max(q.gain[-1] * q.att[-1], 1e-5)) > 20 * np.log10(max((q.gain * q.att).max(), 1e-5)) - 20:
            own, _ = around(tr, q, q.end, 0.06, True)
            _, rest = around(tr, q, q.end, 0.15)
            over = stands_out(own, rest)
            if over > 3 and not over_by_itself(q, q.end):
                add("cut", q.end, f"{q.name} {'played again' if q.again else 'stopped'} {q.end - q.start:.2f} s in, {left:.2f} s before its end", over)
        for t, took, _, why in falls:
            if q.music:
                continue
            own, rest = around(tr, q, t + 0.02, 0.08, True)
            over = stands_out(own, rest)
            if over <= 0:
                continue
            if why == "it went away":
                add("gone far", t, f"{q.name} fades by 20 dB in {took:.2f} s", over)
            elif why == "its group" and took < (0.15 if q.info["loop"] else 0.3):  # (that is what a held breath does to a loop)
                add("pulled down", t, f"{q.name} loses 20 dB in {took:.2f} s with its group", over)
            elif took < 0.15 and over > 3 and not over_by_itself(q, t + took):
                add("cut", t, f"{q.name} falls by 20 dB in {took * 1000:.0f} ms", over)

    # late, missing
    taken, before = set(), {}
    films = fm.config()[0]
    full = fm.crowded([(t, k, o.get("Volume", 1) / (1 if k in films or "Volume" not in o else tr.keys.get(k, {}).get("Volume", 1)), o) for t, k, o in tr.calls])
    for i, call in enumerate(tr.calls):
        t, key, o = call
        d = tr.keys.get(key)
        was, before[key] = before.get(key, -1), t
        if i in full:
            continue  # its moment had a sound that leads and one that supports it already
        if t - was < 0.04 and not any(x in o for x in ("Land", "At", "Stop")):
            continue  # the same moment, asked for by two parts of the game: AudioController plays it once
        if not d or o.get("Stop") or d.get("Group") == "Music" or o.get("Volume", 1) < 0.01:
            continue
        for k, dd in [(key, d)] + ([(d["Pair"], tr.keys[d["Pair"]])] if d.get("Pair") else []):
            for i, part in enumerate(fm.parts(dd)):
                name = k + (f"#{i + 1}" if i else "")
                if dd.get("Long") and dd.get("Hit", 0) + dd["Long"] - part.get("Wait", 0) < 0.15:
                    continue  # its kind's time is over before this layer would come
                if dd.get("Looped") and any(q.name == name and q.start < t - 0.02 and q.end > t for q in sounding):
                    continue
                begins = expected(call if k == key else (t, k, {}), dd, part, i == 0, 1.0) + part.get("Wait", 0) - part.get("From", 0) / part.get("Pitch", 1)
                if any(q.id == part["Id"] and (q.name != name or id(q) in taken) and abs(q.start - q.pos[0] / q.speed[0] - begins) < 0.09 for q in sounding) and not any(q.name == name and id(q) not in taken and abs(q.start - q.pos[0] / q.speed[0] - begins) < 0.02 for q in sounding):
                    continue  # that recording sounds at that place already, for this key or another: AudioController starts it once
                due = t + part.get("Wait", 0) + max(o.get("Land", 0) - dd.get("Hit", 0), 0) if isinstance(o.get("Land", 0), float) or not o.get("Land") else t
                best = None
                for q in sounding:
                    if q.name == name and id(q) not in taken and -0.03 < q.start - t < 25:
                        off = q.zero - expected(call if k == key else (t, k, {}), dd, part, i == 0, q.speed[0] / part.get("Pitch", 1))
                        apart = abs(off) + 0.2 * abs(q.start - due)  # (another play may be at the same place of the recording by chance)
                        if abs(off) < 1.5 and (best is None or apart < best[2]):
                            best = off, q, apart
                if best:
                    taken.add(id(best[1]))
                    frame = np.diff(tr.t[max(best[1].f[0] - 3, 0):best[1].f[0] + 1]).max(initial=0)  # a long frame holds up its picture as much
                    if abs(best[0]) > (0.25 if dd.get("Looped") or dd.get("Group") == "Bed" else 0.04) + max(frame - 0.04, 0):
                        add("late", best[1].start, f"{name} is {best[0] * 1000:+.0f} ms from where it was due", abs(best[0]) * 1000)
                elif due < tr.t[-1] - 0.5 and not any(t - 0.05 < e < due + 0.1 for e in ends) and o.get("For", 1) > 0.05:
                    add("missing", t, f"{name} never sounded", 0)

    # doubled
    for i, q in enumerate(sounding):
        for r in sounding[i + 1:]:
            if r.start > q.end:
                break
            if r.id == q.id and not q.music and r.v != q.v and abs(r.speed[0] / q.speed[0] - 1) < 0.04:
                apart = (r.start - r.pos[0] / r.speed[0]) - (q.start - q.pos[0] / q.speed[0])
                if abs(apart) < 0.012 and not (q.far[0] > 0 and r.far[0] > 0 and abs(apart) < 0.002):  # (two places in the world at the same moment: one wide sound)
                    a, b = max(q.a, r.a), min(q.a + len(q.y), r.a + len(r.y), max(q.a, r.a) + int(0.4 * SR))
                    x, y = q.y[a - q.a:b - q.a], r.y[a - r.a:b - r.a]
                    if min(level(x), level(y)) > max(level(x), level(y)) - 12 and max(level(x), level(y)) > -50:
                        _, rest = around(tr, q, a / SR, 0.4)
                        add("doubled", a / SR, f"{q.name} and {r.name} play recording {q.id} {apart * 1000:+.0f} ms apart", level(x + y) - max(level(x), level(y)))

    # the limiter
    step = SR // 20
    cut = tr.cut[: len(tr.cut) // step * step].reshape(-1, step).max(1)
    for a, b in stretches(cut > 6, 1):
        for q in sounding:
            # a loop is meant to be steady; a hit's long tail may give way for a moment when the next hit lands
            if not q.direct and (q.info["loop"] or (q.end - q.start > 4 and b - a >= 8)) and q.start < a * 0.05 - 0.4 and q.end > a * 0.05:
                own, rest = around(tr, q, a * 0.05, 0.3, True)
                during = around(tr, q, a * 0.05, max((b - a) * 0.05, 0.1))  # what the loud one covers anyway, nobody hears go down
                if stands_out(own, rest) > 0 and stands_out(*during) > 0:
                    add("pumping", a * 0.05, f"{q.name} goes down by {cut[a:b].max():.1f} dB for {(b - a) * 0.05:.2f} s", cut[a:b].max())
    peak = np.abs(tr.out[: len(tr.out) // step * step]).reshape(-1, step).max(1)
    for a, b in stretches(peak > 1, 1):
        add("clips", a * 0.05, f"peak {sm.db(peak[a:b].max()):+.1f} dBFS", sm.db(peak[a:b].max()))

    # buried
    asked = {k for _, k, _ in tr.calls}
    for q in sounding:
        if q.key not in asked or q.vol.max() < 0.5 * q.part.get("Volume", 1) * q.row.get("Gain", 1):
            continue  # only another key's partner, or asked for softly
        if IMPORTANT.match(q.key) and "#" not in q.name and q.far[0] < 0 and q.end - q.start > 0.1:
            # its own layers and what starts with it are one event to the ear: they do not bury it
            same = [r for r in sounding if (r.key == q.key and r.start < q.start + 0.4 and r.end > q.start) or abs(r.start - q.start) < 0.07]
            w = int(0.05 * SR)
            a = max(int(q.start * SR) - w // 2, 0)  # from half a window before it: each window fades in, and a click is over in 10 ms
            swell = np.abs(q.y[: int(1.5 * SR)]).argmax() if len(q.y) else 0  # a breath or a creak gets loud later than a click
            own = np.zeros(max(int(0.4 * SR), swell + 3 * w))
            for r in same:
                piece = r.y[max(0, a - r.a):][: len(own)]
                at = max(0, r.a - a)
                piece = piece[: max(len(own) - at, 0)]
                own[at:at + len(piece)] += piece
            whole = tr.all[a:a + len(own)]
            own = own[: len(whole)]  # in steps of 50 ms: a click stands out by its peak, not by its average
            over = max((stands_out(bands(own[j:j + w]), bands((whole - own)[j:j + w])) for j in range(0, len(own) - w + 1, w // 2)), default=0)
            if over < -3:
                add("buried", q.start, f"{q.key} is {-over:.0f} dB under the rest in its best band", -over)

    # seams
    for q in sounding:
        if q.info["loop"]:
            for k in np.flatnonzero(np.diff(q.pos) < -0.5 * (min(q.turn[1], q.info["length"]) - q.turn[0])):
                c = int((q.t[k + 1] - q.start) * SR)
                y = q.y[max(0, c - SR):c + SR].astype(float)
                own = np.interp(np.arange(max(0, c - SR), max(0, c - SR) + len(y)) / SR + q.start, q.t, q.gain * q.att)
                _, e = sm.envelope(y / np.maximum(own, 0.05 * own.max() + 1e-9), SR, 50, 10)  # the recording alone: the voice may be fading out just then
                if len(e) > 60 and sm.db(e[20:-20].min() / max(np.median(e), 1e-9)) < -9 and level(y) > -55:
                    own, rest = around(tr, q, q.t[k + 1] - 0.3, 0.5, True)
                    if stands_out(own, rest) > 0:
                        add("seam", q.t[k + 1], f"{q.name} dips by {-sm.db(e[20:-20].min() / np.median(e)):.0f} dB as it starts over", -sm.db(e[20:-20].min() / np.median(e)))

    # what stays after a film
    for t, n in tr.shots:
        if n == 0 and not any(0 <= s - t < 3 and m for s, m in tr.shots):
            for q in sounding:
                kept = any(k == q.key and o.get("Keep") and at < t + 3 for at, k, o in tr.calls)  # asked to go on after the film
                if (q.row.get("Film") or q.group == "Bed") and q.start < t and q.end > t + 3 and not kept:
                    add("left over", t, f"{q.name} for {q.end - t:.1f} s after the film", q.end - t)

    # what stays after a skip
    for t, k, _ in tr.calls:
        if k == "FilmEnd":
            for q in sounding:
                if not q.music and q.group not in ("UI", "Ambience") and not q.info["loop"] and q.start < t - 0.02 and q.end > t + 0.35:
                    add("after a skip", t, f"{q.name} goes on for {q.end - t:.2f} s", q.end - t)
            new = {q.key for q in sounding if not q.music and q.group != "UI" and not q.info["loop"] and t <= q.start < t + 0.5} - {d.get("Pair") for d in tr.keys.values()}
            if len(new) > 3:
                add("after a skip", t, f"{len(new)} effects begin: " + ", ".join(sorted(new)), len(new))

    music(tr, add)
    return sorted(out, key=lambda f: f[1])


def stretches(on, least):
    edge = np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(on, int), [0]])))
    return [(a, b) for a, b in zip(edge[::2], edge[1::2]) if b - a >= least]


def music(tr, add):
    runs = [q for q in tr.runs if q.music and q.y is not None]
    if not runs:
        return add("music gap", 0, "no music at all", 99)
    hop = 0.01
    n = int(tr.t[-1] / hop)
    grid = np.arange(n) * hop
    power, heard = np.zeros(n), np.zeros(n)
    for q in runs:
        ask = q.row.get("Volume", 1)
        share = np.interp(grid, q.t, q.vol / ask, left=0, right=0)
        power += share ** 2
        heard += share > 0.1
    first = int(runs[0].start / hop) + 160  # the first track fades in
    for a, b in stretches(power[first:] < 1e-3, 5):
        add("music gap", (a + first) * hop, f"for {(b - a) * hop:.2f} s", b - a)
    for a, b in stretches((power[first:] >= 1e-3) & (power[first:] < 10 ** -0.5), 60):
        add("music dips", (a + first) * hop, f"set {-10 * np.log10(power[a + first:b + first].min()):.0f} dB under its level, {(b - a) * hop:.2f} s", -10 * np.log10(power[a + first:b + first].min()))
    for a, b in stretches(heard > 1, 180):
        add("two tracks", a * hop, f"for {(b - a) * hop:.1f} s: " + ", ".join(sorted({q.name for q in runs if q.start < b * hop and q.end > a * hop})), (b - a) * hop)
    loud = sm.loudness(tr.music, SR, 1.0)  # what the ear gets, the recordings' own quiet places included
    mid = np.array([np.median(loud[max(0, i - 160):i + 160]) for i in range(len(loud))])
    slid = [t for t, m in tr.marks if m == "the settings' sliders"]
    for a, b in stretches((loud < mid - 5)[int(first * hop / 0.05):int((tr.t[-1] - 1.2) / 0.05)], 12):
        a, b = a + int(first * hop / 0.05), b + int(first * hop / 0.05)
        if any(-1 < a * 0.05 - t < 5 for t in slid):
            continue  # the player turned it down
        add("music dips", a * 0.05, f"heard {(mid - loud)[a:b].max():.0f} dB under the music round it, {(b - a) * 0.05:.1f} s: " + ", ".join(sorted({q.name for q in runs if q.start < b * 0.05 and q.end > a * 0.05})), (mid - loud)[a:b].max())
    last, own = {}, [t for t, m in tr.marks if m == "a track near its end"]  # there this tool moves the track itself
    for q in runs:
        was = last.get(q.key)
        if was is not None and q.key not in ("MusicReveal", "MusicRise"):
            moved = q.pos[0] - was.place  # (it is left where its fade begins: up to a crossing before it is silent)
            round_ = was.place > q.row.get("Till", 1e9) - 0.5 and abs(q.pos[0] - q.row.get("From", 0)) < 0.5
            if not round_ and not -1.6 < moved < 0.3 and not any(0 <= q.start - t < 3 for t in own):
                add("music restarts" if abs(q.pos[0] - q.row.get("From", 0)) < 0.5 else "music jumps", q.start, f"{q.name} from {was.place:.1f} s to {q.pos[0]:.1f} s", abs(moved))
        last[q.key] = q


def tunes(tr):
    """Every tune of the session as [second, name], a change counted where the new one comes in; a tune that starts over is no change"""
    out = []
    for q in sorted((q for q in tr.runs if q.music and q.end - q.start > 0.3), key=lambda q: q.start):
        if not out or out[-1][1] != q.key:
            out.append([q.start, q.key])
    return out


def report(names, every=False):
    bad = 0
    for name in names:
        tr = Trace(name).mix()
        found = find(tr)
        bad += len(found)
        slow = tr.frames["dt"]
        print(f"\n{name}: {tr.t[-1]:.0f} s, {len(tr.runs)} sounds, {len(tr.calls)} calls, frames over 100 ms: {int((slow > 0.1).sum())}, limiter at most {tr.cut.max():.1f} dB, loudest {sm.loudness(tr.out, SR).max():.1f} LUFS")
        print("  tunes: " + ", ".join(f"{t:.1f} s {k}" for t, k in tunes(tr)))
        for kind, what in FAULTS.items():
            rows = sorted((f for f in found if f[0] == kind), key=lambda f: -f[3])
            if rows:
                print(f"  {kind.upper()} x{len(rows)}: {what}")
                for _, t, text, size in sorted(rows if every else rows[:6], key=lambda f: f[1]):
                    print(f"      {tr.when(t)}: {text} [{size:.0f}]")
    print("\nSOUND TRACE " + (f"{bad} faults" if bad else "PASS, no fault"))
    return bad


# ---------- how full every section of play is ---------------------------------------------------------------------------------
HEARD = 15.0  # dB: a sound this much under the whole mix in a tenth of a second is covered: it is not counted as heard


def sections(tr):
    """[(name, from, to)]: a new one at every step of the session, film, state of the flight and step of the rescue"""
    now, out = {"mark": "start", "film": None, "state": "", "rescue": ""}, []
    for t, kind, rest in tr.log:
        what, _, v = rest.partition(" ")
        if kind == "state":
            now["state"], now["rescue"] = rest, "" if rest != "Revealing" else "the fall"
        elif kind != "attr":
            continue
        elif what == "SoundMark":
            now["mark"] = v
        elif what in ("FilmName", "CineState"):
            now["film"] = None if v in ("nil", "") else v
        elif what == "QARevealMarks" and now["state"] == "Revealing":
            last = v.split()[-1].split("=")[0] if v else ""
            now["rescue"] = {"pick": "the pick", "tap": "the reveal", "wipe": "the way home"}.get(last, now["rescue"])
        name = f"{now['mark']}: {now['rescue'] or now['film'] or now['state'] or 'on foot'}"
        if not out or out[-1][0] != name:
            out.append([name, t, tr.t[-1]])
            if len(out) > 1:
                out[-2][2] = t
    return [s for s in out if s[2] - s[1] >= 1.5]


def crowd(tr, a, b):
    """(sounds heard at once, tenth by tenth; how often each key is the loudest effect; starts of every key)"""
    hop = SR // 10
    whole = np.array([level(tr.out[i:i + hop]) for i in range(int(a * SR), int(b * SR) - hop, hop)])
    heard, first = [set() for _ in whole], [(-99.0, "")] * len(whole)
    for q in tr.runs:
        if q.y is None or q.music or q.end < a or q.start > b:
            continue
        cut = tr.cut[q.a:q.a + len(q.y)] if not q.direct else 0
        y = q.y[:len(cut)] * 10 ** (-cut / 20) if not q.direct else q.y
        for i in range(max(0, int((q.start - a) * 10)), min(len(whole), int((q.end - a) * 10) + 1)):
            k = int(a * SR) + i * hop - q.a
            own = level(y[max(k, 0):max(k + hop, 0)])
            if own > max(whole[i] - HEARD, -60):
                heard[i].add(q.key)
                first[i] = max(first[i], (own, q.key))
    return [len(h) for h in heard], [k for _, k in first if k], [(t, k) for t, k, o in tr.calls if a <= t < b and k in tr.keys and not o.get("Stop")]


def tabled(names):
    print(f"{'section':58} {'s':>4} | {'whole':>6} {'top':>6} | {'music':>6} {'effects':>7} {'top':>6} | over the music | at once: mean, most | starts/s, most in 1 s | what is loudest most often; what repeats fastest")
    for name in names:
        tr = Trace(name).mix()
        effects = tr.out - tr.music
        rows = [("ALL OF " + name, 0.5, float(tr.t[-1])), *sections(tr)]
        for title, a, b in rows:
            cutout = lambda y: sm.loudness(y[int(a * SR):int(b * SR)], SR)  # noqa: E731
            whole, music, fx = cutout(tr.out), cutout(tr.music), cutout(effects)
            gate = whole > max(-70, whole.max() - 25)
            n, tops, starts = crowd(tr, a, b)
            most = max((sum(t <= u < t + 1 for u, _ in starts) for t, _ in starts), default=0)
            fast = {k: max(sum(t <= u < t + 1 for u, j in starts if j == k) for t, i in starts if i == k) for k in {k for _, k in starts}}
            loud = sorted({(-tops.count(k), k) for k in tops})[:3]
            print(f"{title[:58]:58} {b - a:4.0f} | {10 * np.log10(np.mean(10 ** (whole[gate] / 10))):6.1f} {whole.max():6.1f} | {np.median(music):6.1f} {np.percentile(fx, 75):7.1f} {fx.max():6.1f} | {np.mean(fx > music) * 100:10.0f} %  | "
                  f"{np.mean(n) if n else 0:9.1f} {max(n, default=0):8d}  | {len(starts) / (b - a):9.1f} {most:8d}   | "
                  + ", ".join(f"{k} {-c * 100 // max(len(n), 1)} %" for c, k in loud) + "; " + ", ".join(f"{k} {v}" for k, v in sorted(fast.items(), key=lambda x: -x[1])[:3] if v > 1))


# ---------- self-check, no Studio -------------------------------------------------------------------------------------------
def selftest():
    """Made-up sessions with one known fault each: the fault is found, and a clean session has none"""
    import tempfile
    global OUT
    rng = np.random.default_rng(1)
    noise = lambda s: rng.uniform(-0.5, 0.5, int(s * SR))  # noqa: E731
    gap = noise(4.0)
    gap[: SR // 2] = gap[-SR // 2:] = 0
    word = noise(3)
    word[int(0.2 * SR): int(0.3 * SR)] = 0  # two syllables
    recordings = {"1": noise(60), "6": word, "2": noise(3) * np.exp(-np.arange(3 * SR) / SR / 0.8), "3": gap, "4": noise(3) * np.exp(-np.arange(3 * SR) / SR / 0.8), "5": noise(4)}
    keys = {"Tune": {"Id": "1", "Group": "Music", "Volume": 0.1}, "Hit": {"Id": "2", "Group": "SFX", "Volume": 1, "Layers": {1: {"Id": "4", "Volume": 1}}},
            "Air": {"Id": "3", "Group": "SFX", "Volume": 1, "Looped": True}, "Twin": {"Id": "2", "Group": "SFX", "Volume": 1},
            "Rain": {"Id": "5", "Group": "SFX", "Volume": 1, "Looped": True, "Film": True}, "Burst": {"Id": "5", "Group": "SFX", "Volume": 1}, "Word": {"Id": "6", "Group": "SFX", "Volume": 1}}
    lost = [1]  # the first call is never answered
    slow = patient(lambda tool, args: threading.Event().wait() if lost and lost.pop() else tool, 0.2)
    assert [slow("a", {}), slow("b", {})] == ["a", "b"]
    real = sm.load, fm.every, OUT
    sm.load, fm.every, OUT = (lambda i: (recordings[str(i)], SR, len(recordings[str(i)]) / SR)), (lambda: keys), pathlib.Path(tempfile.mkdtemp())

    def session(voices, calls=(), dip=None, more=()):
        """voices: (part name, starts at, sounds for, from where in the recording, by how much its last place is out of date)"""
        t = np.arange(0, 20, 1 / 60)
        rows, n, log = [], np.zeros(len(t), int), []
        ids = {}
        for name, *_ in voices:
            key, _, part = name.partition("#")
            d = keys[key]["Layers"][1] if part else keys[key]
            ids.setdefault(name, len(ids) + 1)
            log.append(f"0.0 voice {ids[name]} {d['Id']} {keys[key]['Group']} {'loop' if keys[key].get('Looped') else 'once'} SoundService.Sfx_{name}")
            log.append(f"20.0 length {ids[name]} {len(recordings[d['Id']]) / SR:.4f} true")
        for i, now in enumerate(t):
            for name, at, last, begin, *old in voices:
                key, _, part = name.partition("#")
                d = keys[key]["Layers"][1] if part else keys[key]
                length = len(recordings[d["Id"]]) / SR
                pos = now - at + begin - (old[0] if old and now > at + last - 0.02 else 0)
                if at <= now < at + last and (keys[key].get("Looped") or pos < length):
                    low = 0.02 if dip and keys[key]["Group"] != "Music" and dip <= now else 1.0
                    rows.append((ids[name], 7, pos % length, d["Volume"], low, 1.0, -1.0, 0.0))
                    n[i] += 1
        log += [f"{at} sfx {key} {o}" for at, key, o in calls] + list(more)
        np.savez_compressed(OUT / "made.npz", frames=np.array(list(zip(t, np.full(len(t), 1 / 60), n)), FRAME), rows=np.array(rows, ROW))
        (OUT / "made.log").write_text("\n".join(log), encoding="utf-8")
        return {f[0] for f in find(Trace("made").mix())}

    blocks = [rng.bytes(3000), rng.bytes(500), rng.bytes(9)]
    packed = "".join(base64.b64encode(zstd.compress(b)).decode() + ";" for b in blocks)
    if unpack([packed[:1700].strip(), packed[1700:].strip()]) != b"".join(blocks):
        raise SystemExit("FAIL  a trace of several blocks does not come back whole")

    tune = ("Tune", 0, 20, 0)
    hit = [("Hit", 5, 3, 0), ("Hit#2", 5, 3, 0)]
    call = [(5, "Hit", "")]
    film = ["6.0 attr FilmShot 1", "10.0 attr FilmShot 0"]
    cases = {
        "a clean session": (set(), session([tune, *hit], call)),
        "stopped while loud": ({"cut"}, session([tune, ("Hit", 5, 0.4, 0), ("Hit#2", 5, 0.4, 0)], call)),
        "stopped where the recording pauses, no fault": (set(), session([tune, ("Word", 5, 0.25, 0)], [(5, "Word", "")])),
        "a part 100 ms late": ({"late"}, session([tune, hit[0], ("Hit#2", 5.1, 2.8, 0)], call)),
        "a loop that begins 70 ms late, no fault": (set(), session([tune, ("Air", 17.07, 3, 0)], [(17, "Air", "")])),
        "a part that never comes": ({"missing"}, session([tune, hit[0]], call)),
        "one recording twice, 8 ms apart": ({"doubled"}, session([tune, *hit, ("Twin", 5.008, 2.9, 0)], [*call, (5.008, "Twin", "")])),
        "a group pulled down": ({"pulled down"}, session([tune, *hit], call, dip=5.3)),
        "a loop with silent ends": ({"seam"}, session([tune, ("Air", 3, 17, 0)], [(3, "Air", "")])),
        "a loop that fades out as it starts over, no seam": ({"pulled down"}, session([tune, ("Rain", 3, 4.8, 0)], [(3, "Rain", "")], dip=7.4)),
        "a natural end in a long frame, no fault": (set(), session([tune, ("Burst", 5, 3.95, 0, 0.2)], [(5, "Burst", "")])),
        "a film's loop goes on after it": ({"left over"}, session([tune, ("Rain", 8, 12, 0)], [(8, "Rain", "")], more=film)),
        "a loop that was asked to go on": (set(), session([tune, ("Rain", 8, 12, 0)], [(8, "Rain", "Keep=true")], more=film)),
        "0.4 s without music": ({"music gap"}, session([("Tune", 0, 8, 0), ("Tune", 8.4, 11.6, 8)])),
        "music that begins again": ({"music restarts"}, session([("Tune", 0, 8, 0), ("Tune", 8, 12, 0)])),
    }
    sm.load, fm.every, OUT = real
    for name, (want, got) in cases.items():
        print(f"{'PASS' if want == got else 'FAIL'}  {name}: want {sorted(want) or 'nothing'}, found {sorted(got) or 'nothing'}")
    return all(want == got for want, got in cases.values())


def main(a):
    if a[:1] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    if a[:1] == ["report"] and len(a) > 1:
        sys.exit(1 if report([x for x in a[1:] if x != "--all"], "--all" in a) else 0)
    if a[:1] == ["table"] and len(a) > 1:
        return tabled(a[1:])
    parts = [x for x in a[1:] if x in ("join", "joinskip", "hub", "flight", "one", "skips", "skipfilms", "films", "fast", "frost", *LATER)]
    if a[:1] != ["run"] or not parts:
        raise SystemExit(__doc__)
    report([play(parts, next((x[4:] for x in a if x.startswith("tag=")), "now"), "clip" in a)])


if __name__ == "__main__":
    main(sys.argv[1:])
