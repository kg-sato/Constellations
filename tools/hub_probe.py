"""Coordinator only (starts and stops Play). Day 5 lobby check: the player can stand at and walk to every station (the
prop meshes carry their own collision), the Wing Shop shows its wing displays, and three photos of the stations as a
player sees them.
    python tools/hub_probe.py [out-folder-under-qa]     (default: d5_hub)   prints one line per check, 0 = none failed"""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / (sys.argv[1] if len(sys.argv) > 1 else "d5_hub")
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
STAND = LP + """
local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local hrp = p.Character.HumanoidRootPart
local hum = p.Character:FindFirstChildOfClass('Humanoid')
local out = {}
for _, key in {'WingShop', 'Shrine', 'DailyChest'} do
	local at = WC.Hub[key]
	-- drop onto the station point
	hrp.CFrame = CFrame.new(at.X, WC.Hub.TopY + 9, at.Z)
	hrp.AssemblyLinearVelocity = Vector3.zero
	task.wait(1.6)
	local d = hrp.Position - Vector3.new(at.X, hrp.Position.Y, at.Z)
	local feet = hrp.Position.Y - hrp.Size.Y / 2 - hum.HipHeight - WC.Hub.TopY
	-- then walk to it from 16 studs toward the hub centre
	local from = Vector3.new(at.X - math.sign(at.X) * 16, WC.Hub.TopY + 4, at.Z - (if key == 'DailyChest' then 16 else 0))
	hrp.CFrame = CFrame.new(from)
	task.wait(0.5)
	hum:MoveTo(Vector3.new(at.X, WC.Hub.TopY, at.Z))
	local t0 = os.clock()
	local best = 1e9
	while os.clock() - t0 < 5 do
		best = math.min(best, (Vector3.new(hrp.Position.X, 0, hrp.Position.Z) - Vector3.new(at.X, 0, at.Z)).Magnitude)
		task.wait(0.1)
	end
	table.insert(out, string.format('%s drop_drift=%.1f feet_over_floor=%.2f walk_closest=%.1f', key, d.Magnitude, feet, best))
end
local shown = workspace:FindFirstChild('HubAmbience') and workspace.HubAmbience:FindFirstChild('WingDisplays')
local names = {}
for _, m in (if shown then shown:GetChildren() else {}) do table.insert(names, m.Name) end
table.insert(out, 'displays=' .. table.concat(names, ','))
return table.concat(out, ' | ')
"""
SHOT = LP + """
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(Vector3.new(%s), Vector3.new(%s))
cam.FieldOfView = 60
task.wait(0.6)
return 'cam'
"""
SHOTS = {"shop_front": ("20, 9, -28", "46, 7, -28"), "shrine_front": ("-20, 9, -28", "-46, 8, -28"),
         "pad_back": ("0, 12, -38", "0, 8, -80"), "chest": ("0, 8, 30", "0, 4, 46"), "spawn_view": ("0, 9, 34", "0, 9, -60")}

print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '2:4200') return 1", "Server")
    time.sleep(3)
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "X"}]})  # leave the first-launch scene
    time.sleep(2)
    res = studio.run(STAND, "Client").strip().splitlines()[-1]
    print(res, flush=True)
    for name, (pos, look) in SHOTS.items():
        studio.run(SHOT % (pos, look), "Client")
        os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
        studio.call("screen_capture", {"capture_id": f"hub_{name}"})
    con = studio.call("get_console_output", {})
    errs = [x for x in con.splitlines() if ("error" in x.lower() or "Stack Begin" in x or "attempt to" in x) and "TeamCreate" not in x]
    print("errors", len(errs), errs[-5:], flush=True)
    (OUT / "report.json").write_text(json.dumps({"checks": res, "errors": errs[-10:]}, indent=1), encoding="utf-8")
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
