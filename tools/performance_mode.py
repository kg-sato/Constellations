"""Coordinator only (starts and stops Play). What Performance Mode (src/client/PerformanceMode.luau) saves: instances, triangles, draw calls,
particles and frame times in the same places with the mode off and on, and that everything still moves in it. One Play, about 6 minutes.
    python tools/performance_mode.py [auto] [hub] [switch] [moves] [film] [sections] [flight]        (none named = all seven)
auto    plays a phone whose every frame is slow (attribute QAPerfAuto): the mode has to come on by itself after 20 + 10 seconds
hub     the plaza with every other pen full of pets, looking four ways, each off and on
switch  ten quick switches: every rate, lamp, hidden part and effect of the picture has to be as before
moves   with the mode on: how many pieces of the pets, of the hub's stands and of his wings turn, and how often a second the worlds
        in the Index window take a step (0 = something stands still)
sections  three stretches of the way (sections 2, 8 and 14) from the flight's own camera, off and on: both pictures have to be the same place
film    a whole Legendary reveal, off and on (a short one first, so that nothing is still loading)
flight  one AutoTest flight that changes over every few seconds
The mode goes on and off as in the Settings window, through the server, and is off again at the end. "off" is a phone's budget of particles once
auto has run, else a computer's. "particles" is rate x life of every emitter that runs, without single bursts. Pictures (auto, hub, sections, flight)
and report.json: qa/performance_mode."""
import json, math, os, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from flight_feel_lib import FILL, LP, M1, ready, wing  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "performance_mode"
PARTS = sys.argv[1:] or ["auto", "hub", "switch", "moves", "film", "sections", "flight"]
SECTIONS = {2: 700, 8: 5650, 14: 16900}  # section: studs along the way
SAVE = '{"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": true, "IntroDone": true, "FtueStep": 6}'
LIB = LP + """
local RS, St, L = game:GetService('RunService'), game:GetService('Stats'), game:GetService('Lighting')
local function ask(on, by)
	game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { LowEffects = on, PerfBy = by or 'Player' })
end
local function mode(on) -- (no shadows = the mode is on)
	local t = os.clock()
	if L.GlobalShadows == on then ask(on) end
	while L.GlobalShadows == on and os.clock() - t < 5 do task.wait() end
	assert(L.GlobalShadows ~= on, 'the mode did not change')
end
local function look(yaw)
	local cam, at = workspace.CurrentCamera, Vector3.new(0, 22, -30)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = CFrame.lookAt(at, at + Vector3.new(math.sin(yaw), -0.25, math.cos(yaw)))
end
local function along(s) -- the flight's camera at this stretch of the way
	local cam = workspace.CurrentCamera
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = require(game:GetService('ReplicatedStorage').Shared.CorridorMath).frameAt(s) * CFrame.new(0, 7, 22)
end
-- frame after frame as long as `going` says so, counted from second `rest` on: the mean and the highest of every counter
local KEYS = { 'InstanceCount', 'SceneTriangleCount', 'SceneDrawcallCount', 'ShadowsTriangleCount', 'ShadowsDrawcallCount', 'RenderCPUFrameTime', 'RenderGPUFrameTime' }
local function sample(rest, going)
	local n, dts, all, sum, top, alive, scans, nextScan, skip, t0 = 0, {}, 0, {}, {}, 0, 0, 0, false, os.clock()
	while going(os.clock() - t0) do
		local dt = RS.RenderStepped:Wait() * 1000
		local t = os.clock() - t0
		if t > rest then
			n += 1
			if not skip then all += dt table.insert(dts, dt) end
			for _, k in KEYS do
				local ok, v = pcall(function() return St[k] end)
				if ok then sum[k], top[k] = (sum[k] or 0) + v, math.max(top[k] or 0, v) end
			end
			skip = t > nextScan
			if skip then -- (going through the whole world takes long: the frame after it does not count)
				nextScan = t + 2 scans += 1
				for _, e in workspace:GetDescendants() do
					if e:IsA('ParticleEmitter') and e.Enabled then alive += e.Rate * (e.Lifetime.Min + e.Lifetime.Max) / 2 end
				end
			end
		end
	end
	table.sort(dts)
	local r = { frames = n, particles = alive / math.max(scans, 1), ms = all / math.max(#dts, 1), p95 = dts[math.ceil(#dts * 0.95)] or 0 }
	for k, v in sum do r[k], r[k .. 'Top'] = v / n, top[k] end
	return 'PERF ' .. game:GetService('HttpService'):JSONEncode(r)
end
"""
SWITCH = """
local function picture()
	local of = { [L] = L.Ambient:ToHex() .. ' ' .. tostring(L.GlobalShadows) }
	for _, d in workspace:GetDescendants() do
		if d:IsA('ParticleEmitter') then of[d] = d.Rate
		elseif d:IsA('Light') then of[d] = d.Enabled
		elseif d:IsA('BasePart') then of[d] = d.LocalTransparencyModifier end
	end
	for _, e in L:GetChildren() do if e:IsA('PostEffect') then of[e] = e.Enabled end end
	return of
end
mode(false) task.wait(3)
local a = picture() task.wait(4)
local b = picture() -- (what changes by itself does not count)
for i = 1, 10 do ask(i % 2 == 1) task.wait(0.12) end
task.wait(4)
local c, n, bad = picture(), 0, {}
for d, v in b do
	if a[d] == v and c[d] ~= nil then
		n += 1
		if c[d] ~= v then table.insert(bad, string.format('%s.%s %s, now %s', d.Parent.Name, d.Name, tostring(v), tostring(c[d]))) end
	end
end
return string.format('SWITCH %d things looked at, %d not as before %s', n, #bad, table.concat(bad, ' | ', 1, math.min(#bad, 10)))"""
AUTO = """
p:SetAttribute('QAPerfAuto', true)
local t = os.clock()
while L.GlobalShadows and os.clock() - t < 75 do task.wait(0.1) end
return string.format('AUTO %s after %.0f s', if L.GlobalShadows then 'NOT ON (a window open?)' else 'on', os.clock() - t)"""
MOVES = """
mode(true) task.wait(2)
local lists = { pets = {}, stands = {}, wings = {} }
for _, d in workspace.PetVisuals.Pedestals:GetDescendants() do if d:IsA('BasePart') then table.insert(lists.pets, d) end end
for _, d in workspace.HubIsland:GetDescendants() do if d:IsA('BasePart') and string.find(d.Name, '^Hub%a+Wing[LR]$') then table.insert(lists.stands, d) end end
for _, d in p.Character.ConstellationWings:GetDescendants() do if d:IsA('BasePart') then table.insert(lists.wings, d) end end
local out = 'MOVES'
for name, list in lists do
	local was, n = {}, 0
	for _, d in list do was[d] = d.CFrame end
	task.wait(1)
	for d, cf in was do if d.CFrame ~= cf then n += 1 end end
	out ..= string.format(' %s %d of %d,', name, n, #list)
end
p:SetAttribute('QAOpenScreen', 'Index') task.wait(5)
out ..= string.format(' worlds (all/cards/tiles) %s, tiles take %s steps a second', tostring(p:GetAttribute('QATierScenes')), tostring(p:GetAttribute('QATierHz')))
p:SetAttribute('QAOpenScreen', '') task.wait(1)
return out"""
rows = {}


def client(code):
    return studio.run(LIB + code, "Client").strip()


def last(code):
    return (client(code).splitlines() or ["no answer"])[-1]


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name})


def step(place, on, rest, going, first=""):
    """the mode off or on, then the frames `going` lets through; False when there were none"""
    raw = client(f"mode({str(on).lower()}) {first} return sample({rest}, function(t) {going} end)")
    m = re.search(r"PERF (\{.*\})", raw)
    r = json.loads(m.group(1)) if m else {"frames": 0}
    if r["frames"]:
        rows.setdefault(place, {False: [], True: []})[on].append(r)
    elif not m:
        print(place, "on" if on else "off", "no numbers:", raw[-200:])
    return r["frames"] > 0


def mean(rs, k):
    return sum(r.get(k, 0) * r["frames"] for r in rs) / max(1, sum(r["frames"] for r in rs))


def top(rs, k):
    return max((r.get(k, 0) for r in rs), default=0)


def table():
    for place, r in rows.items():
        print(f"\n{place:20}{'off':>12}{'on':>12}{'less':>7}   ({len(r[False])} and {len(r[True])} looks)")
        for name, k, how in (("instances", "InstanceCount", mean), ("triangles", "SceneTriangleCount", mean), ("  at most", "SceneTriangleCountTop", top),
                             ("draw calls", "SceneDrawcallCount", mean), ("  at most", "SceneDrawcallCountTop", top),
                             ("shadow triangles", "ShadowsTriangleCount", mean), ("shadow draw calls", "ShadowsDrawcallCount", mean),
                             ("particles", "particles", mean), ("render CPU ms", "RenderCPUFrameTime", mean), ("render GPU ms", "RenderGPUFrameTime", mean),
                             ("frame ms", "ms", mean), ("  slow ones (p95)", "p95", top)):
            off, on = how(r[False], k), how(r[True], k)
            print(f"{name:20}{off:12,.1f}{on:12,.1f}{100 * (1 - on / off) if off else 0:6.0f}%")


def film(short):
    """starts a reveal and waits until its first frame"""
    q = json.dumps({"Rarity": "Legendary", "Short": short})
    return (f"p:SetAttribute('QARevealFilm', '') task.wait(0.5) p:SetAttribute('QARevealFilm', '{q}') local t0 = os.clock() "
            "while p:GetAttribute('RevealFilmState') ~= 'play' and os.clock() - t0 < 20 do task.wait() end")


def seed(save):
    """ProfileManager's Studio seam: a new player's own first flight would start instead of the AutoTest's"""
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(save) if save else 'nil'}) return 1", "Edit")


def measure():
    ready()
    client("local t = os.clock() while not p:GetAttribute('ClientReady') and os.clock() - t < 30 do task.wait(0.25) end p.Character:PivotTo(CFrame.new(0, 7, -26)) return 1")
    if "auto" in PARTS:
        print(last(AUTO), flush=True)
        shot("auto")  # the notice stands for six seconds
    if "hub" in PARTS:
        print("pens filled:", studio.run(FILL.replace("SIZES", "false"), "Server").strip().splitlines()[-1])
        time.sleep(6)
        for on in (False, True):
            for way in range(4):  # (after a change the particles thrown before it are still there: the first look waits)
                step("hub", on, 6 if way == 0 else 0.5, f"look({way * math.pi / 2}) return t < {8 if way == 0 else 2.5}")
            client("task.spawn(function() local t = os.clock() while os.clock() - t < 6 do look(0) task.wait() end end) task.wait(0.5) return 1")
            shot("hub_on" if on else "hub_off")
        client("task.wait(6) workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1")
    if "switch" in PARTS:
        print(last(SWITCH), flush=True)
    if "moves" in PARTS:
        print(last(MOVES), flush=True)
    if "film" in PARTS:
        client(f"{film(True)} while p:GetAttribute('RevealFilmState') == 'play' do task.wait(0.1) end task.wait(2) return 1")
        for on in (False, True):
            step("film", on, 0, "return p:GetAttribute('RevealFilmState') == 'play'", film(False))
            time.sleep(3)
        client("p:SetAttribute('QARevealFilm', '') task.wait(1.5) return 1")
    if "sections" in PARTS:
        for z, s in SECTIONS.items():
            client(f"p:RequestStreamAroundAsync(require(game:GetService('ReplicatedStorage').Shared.CorridorMath).worldPos({s}, 0, 0)) return 1")
            for on in (False, True):
                step(f"section {z}", on, 4, f"along({s}) return t < 7")
                client(f"task.spawn(function() local t = os.clock() while os.clock() - t < 6 do along({s}) task.wait() end end) task.wait(0.5) return 1")
                shot(f"section_{z}_{'on' if on else 'off'}")
        client("task.wait(6) workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1")
    if "flight" in PARTS:
        wing(6)
        print(studio.run(M1, "Server")[-60:])
        client("local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 45 do task.wait(0.1) end return 1")
        n = 0
        while step("flight", n % 2 == 1, 1.2, "return t < 2.4 and p:GetAttribute('ActiveState') == 'Flying'"):
            n += 1
            if n in (3, 4):
                shot("flight_on" if n == 4 else "flight_off")
    table()
    (OUT / "report.json").write_text(json.dumps({k: {"off": v[False], "on": v[True]} for k, v in rows.items()}, indent=1), encoding="utf-8")
    con = studio.call("get_console_output", {})
    print("\nerrors", sorted({x[:220] for x in con.splitlines() if ("rror" in x or "attempt" in x) and "TeamCreate" not in x})[:8])


OUT.mkdir(parents=True, exist_ok=True)
seed(SAVE)
try:
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:])  # (refuses while somebody plays: then nothing is stopped)
    try:
        measure()
    finally:
        try:
            client("ask(false, 'None') task.wait(1) return 1")
        finally:
            print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
finally:
    seed(None)
