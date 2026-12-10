"""Coordinator only (starts and stops Play). Day 5: do the lobby props stop a walking player? For each prop the avatar
is put a few studs away and told to walk through the prop's centre for 3 s; the check passes when it never gets closer
than `keep` studs to that centre (sideways distance), or when it ends up standing on the prop (a low prop is stepped
onto like any low Roblox part).
    python tools/collide_probe.py        prints one line per prop and the number of failures"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer "
# name, start (x, z), centre (x, z), keep
CASES = [("HubChest", (0, 33), (0, 45), 2.0), ("StarStatue", (14.5, -36), (14.5, -46), 1.4), ("ShopPillar", (30, -37.5), (42, -37.5), 1.0),
         ("ShrinePillar", (-30, -37.5), (-42, -37.5), 1.0), ("Planter", (10.5, 12), (10.5, 2.5), 1.4), ("Hedge", (36.3, 1), (46.2, 11), 1.0),
         ("PlotFenceBack", (98, -55), (106, -55), 0.4), ("PadPylon", (21.5, -70), (21.5, -81), 1.0), ("Bench", (32, 35), (32, 25.6), 0.8),
         ("Crates", (10.5, 58), (10.5, 48), 1.4)]
WALK = LP + """
local hrp = p.Character.HumanoidRootPart
local hum = p.Character:FindFirstChildOfClass('Humanoid')
local top = require(game:GetService('ReplicatedStorage').Config.WorldConfig).Hub.TopY
hrp.CFrame = CFrame.new(%f, top + 4, %f)
hrp.AssemblyLinearVelocity = Vector3.zero
task.wait(0.8)
local goal = Vector3.new(%f, top, %f)
local dir = (goal - Vector3.new(hrp.Position.X, top, hrp.Position.Z)).Unit
local best, feet, t0 = 1e9, 0, os.clock()
while os.clock() - t0 < 3 do
	hum:MoveTo(goal + dir * 6)
	local d = (Vector3.new(hrp.Position.X, 0, hrp.Position.Z) - Vector3.new(goal.X, 0, goal.Z)).Magnitude
	if d < best then
		best = d
		feet = hrp.Position.Y - hrp.Size.Y / 2 - hum.HipHeight - top
	end
	task.wait(0.05)
end
return string.format('%%.2f %%.2f %%.2f', best, feet, hum.HipHeight)
"""
print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
fails = 0
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "X"}]})
    time.sleep(2)
    for name, (sx, sz), (cx, cz), keep in CASES:
        best, feet, hip = (float(x) for x in studio.run(WALK % (sx, sz, cx, cz), "Client").strip().splitlines()[-1].split())
        # a prop lower than the avatar's step height is stepped onto, like any low Roblox part: standing on it (feet
        # 1 stud or more over the floor at the closest point) also shows that it is solid
        ok = best >= keep or feet >= 1.0
        fails += 0 if ok else 1
        how = "kept out" if best >= keep else ("stood on it" if feet >= 1.0 else "walked through")
        print(f"{name}: closest {best:.2f} studs (keep-out {keep}), feet {feet:.2f} over the floor, hip height {hip:.2f}: {how} {'PASS' if ok else 'FAIL'}", flush=True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
print("fails", fails)
