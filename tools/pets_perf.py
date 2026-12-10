"""Coordinator only (starts and stops Play). Day 6: what a full hub of pets costs to draw. 80 pets is the most the
plots can show (8 plots x 10 pedestals). The probe clones the 24 pet templates round-robin into a block in front of
the player, 80 of them, all in view, and reads the scene triangle and draw-call counts and the frame rate before and
after (Stats service, client). Studio must be awake (tools/studio.py wakes it on Play start).
    python tools/pets_perf.py [count]       -> qa/pets_v5/perf.json"""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio

ROOT = pathlib.Path(__file__).resolve().parents[1]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 80
LP = "local p = game:GetService('Players').LocalPlayer "
READ = """
local Stats = game:GetService('Stats')
local RunService = game:GetService('RunService')
local n, t0 = 0, os.clock()
while os.clock() - t0 < 4 do RunService.RenderStepped:Wait() n += 1 end
local function g(k) local ok, v = pcall(function() return Stats[k] end) return ok and v or -1 end
return game:GetService('HttpService'):JSONEncode({ fps = n / 4, tris = g('SceneTriangleCount'), draws = g('SceneDrawcallCount'),
	shadowTris = g('ShadowsTriangleCount'), mem = math.floor(Stats:GetTotalMemoryUsageMb()) })
"""
SPAWN = LP + """
local f = Instance.new('Folder') f.Name = 'QA_PetPerf' f.Parent = workspace
local pets = game:GetService('ReplicatedStorage').Assets.Pets:GetChildren()
table.sort(pets, function(a, b) return a.Name < b.Name end)
local root = p.Character.HumanoidRootPart
local base = root.CFrame * CFrame.new(0, 0, -30)
local tris = 0
for i = 1, %d do
	local m = pets[(i - 1) %% #pets + 1]:Clone()
	local col, row = (i - 1) %% 10, math.floor((i - 1) / 10)
	m:PivotTo(base * CFrame.new((col - 4.5) * 8, row * 7 - 2, -row * 6) * CFrame.Angles(0, math.pi, 0))
	m.Parent = f
end
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt((root.CFrame * CFrame.new(0, 22, 40)).Position, (base * CFrame.new(0, 22, -20)).Position)
return #f:GetChildren()
"""
CLEAN = "local f = workspace:FindFirstChild('QA_PetPerf') if f then f:Destroy() end workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1"

out = {"count": N}
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(3)
    cam = LP + "local r = p.Character.HumanoidRootPart local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable c.CFrame = CFrame.lookAt((r.CFrame * CFrame.new(0, 22, 40)).Position, (r.CFrame * CFrame.new(0, 22, -50)).Position) return 1"
    studio.run(cam, "Client")
    time.sleep(1.5)
    out["before"] = json.loads(studio.run(READ, "Client").strip().splitlines()[-1])
    print("before", out["before"], flush=True)
    print("spawned", studio.run(SPAWN % N, "Client").strip().splitlines()[-1], flush=True)
    time.sleep(3)
    out["after"] = json.loads(studio.run(READ, "Client").strip().splitlines()[-1])
    print("after", out["after"], flush=True)
    os.environ["STUDIO_SHOT"] = str(ROOT / "qa" / "pets_v5" / "perf_80.png")
    studio.call("screen_capture", {"capture_id": "perf_80"})
    studio.run(CLEAN, "Client")
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
(ROOT / "qa" / "pets_v5" / "perf.json").write_text(json.dumps(out, indent=1))
