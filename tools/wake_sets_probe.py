"""Coordinator only, Studio in Edit: stand each wake-up set (Pets/WakeSets) up in Play, photograph it (qa/d10_sets) and
count what it costs.
  python tools/wake_sets_probe.py [zone ...] [device=hd_1080]
Views: up = the player's eyes while lying, wide = the pull-out shot, far = the empty set with its background.
Pass: at most 110 parts, 30,000 triangles (library meshes), no gameplay pause, nothing left after hiding."""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from flight_feel_lib import LP, ready  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "d10_sets"
ZONES = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1, 2, 3, 4, 5, 6]
DEV = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("device=")), "hd_1080")
VIEWS = {"up": ("0, 1.1, -1.9", "0.1, 12, -0.4", 74), "wide": ("6.5, 6.5, 10.5", "0, 1.6, -3", 50), "far": ("9, 8, 15", "0, 5, -10", 60)}
CAM = LP + """
local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local f = W.WakeSpot(p:GetAttribute('AssignedPlotIndex') or 1)
p.Character.HumanoidRootPart.Anchored = true
p.Character:PivotTo(f * CFrame.new(0, 3, 3) * CFrame.Angles(0, %s, 0))
local cam = workspace.CurrentCamera
task.spawn(function()
	local t = os.clock()
	while os.clock() - t < 5 do
		cam.CameraType = Enum.CameraType.Scriptable
		cam.FieldOfView = %d
		cam.CFrame = CFrame.lookAt(f * Vector3.new(%s), f * Vector3.new(%s), %s)
		task.wait()
	end
end)
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end
for _, d in p.Character:GetDescendants() do if d:IsA('BasePart') then d.LocalTransparencyModifier = %d end end
task.wait(%s) return tostring(p.GameplayPaused)"""
COUNT = """
local A = game:GetService('ReplicatedStorage').Assets
local m = workspace:FindFirstChild('WakeSet')
if not m then return 'no set' end
local parts, tris = 0, 0
for _, d in m:GetDescendants() do if d:IsA('BasePart') then parts += 1 end end
for _, c in m:GetChildren() do local s = c:IsA('Model') and A:FindFirstChild(c.Name, true) if s then tris += tonumber(s:GetAttribute('Tris')) or 0 end end
return string.format('parts %d tris %d', parts, tris)"""

OUT.mkdir(parents=True, exist_ok=True)
studio.run(f'game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("{DEV}") task.wait(1) return 1')
studio.call("start_stop_play", {"is_start": True})
try:
    ready()
    time.sleep(3)
    for z in ZONES:
        studio.run(f"workspace:SetAttribute('QASection', {z}) return 1", "Client")
        studio.run(LP + f"p:SetAttribute('QAWakeSet', {z}) task.wait(1) return 1", "Client")
        row = []
        for name, (at, to, fov) in VIEWS.items():
            up = "-f.LookVector * -1" if name == "up" else "Vector3.yAxis"
            r = studio.run(CAM % ("math.pi" if name == "wide" else "0", fov, at, to, up, 0 if name == "wide" else 1, "2.5" if name == "up" else "0.7"), "Client")
            row.append("paused" if r.strip().endswith("true") else "ok")
            os.environ["STUDIO_SHOT"] = str(OUT / f"z{z}_{name}{'' if DEV == 'hd_1080' else '_' + DEV}.png")
            studio.call("screen_capture", {"capture_id": f"z{z}{name}"})
        print("zone", z, studio.run(COUNT, "Client").strip().splitlines()[-1], row)
    print("hidden", studio.run(LP + "p:SetAttribute('QAWakeSet', 0) task.wait(0.2) return tostring(workspace:FindFirstChild('WakeSet')) .. ' ' .. tostring(workspace:FindFirstChildWhichIsA('Model') and (function() for _, d in workspace:GetChildren() do if string.find(d.Name, '^LandingGround') then return d.Name end end return 'none' end)())", "Client").strip().splitlines()[-1])
    con = studio.call("get_console_output", {})
    print("errors", [x[:220] for x in con.splitlines() if ("rror" in x or "attempt" in x) and "TeamCreate" not in x][:6])
finally:
    studio.call("start_stop_play", {"is_start": False})
