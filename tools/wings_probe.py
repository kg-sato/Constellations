"""Coordinator only (starts and stops Play). Day 3 P4 wing probe: equips each wing tier through the Studio TestWing seam
and captures it from behind in the hub (idle) and on the Launchpad scene (charge), with the rig's joint counts and how far
each segment sits from the torso. Captures + report.json in qa/day3_wings/.
    python tools/wings_probe.py [tier ...]"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "day3_wings"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SCRUB = lambda s: re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)
TIERS = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4, 5, 6]
RIG = LP + """local c = p.Character local w = c and c:FindFirstChild('ConstellationWings') local t = c and c:FindFirstChild('UpperTorso')
if not w or not t then return 'no wings' end
local seg, spin, far, n = 0, 0, 0, 0
for _, d in w:GetDescendants() do
	if d:IsA('Motor6D') and d.Name == 'Seg' then seg += 1 elseif d:IsA('Motor6D') and d.Name == 'Spin' then spin += 1 end
	if d:IsA('BasePart') then n += 1 far = math.max(far, (d.Position - t.Position).Magnitude) end
end
return string.format('tier=%s parts=%d seg=%d spin=%d farthest=%.1f', tostring(p:GetAttribute('WingTier')), n, seg, spin, far)"""
CAM = LP + """local cam = workspace.CurrentCamera local r = p.Character.HumanoidRootPart
local conn = game:GetService('RunService').RenderStepped:Connect(function()
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = CFrame.lookAt(r.Position + r.CFrame.LookVector * -13 + r.CFrame.RightVector * 6 + Vector3.new(0, 3, 0), r.Position + Vector3.new(0, 1.5, 0))
end)
task.delay(2.2, function() conn:Disconnect() cam.CameraType = Enum.CameraType.Custom end) return 1"""
def shot(n):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
    studio.call("screen_capture", {"capture_id": n})
rep = {}
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    for tier in TIERS:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{tier}:200000') return 1", "Server")
        for _ in range(15):
            if studio.run(LP + "return tostring(p:GetAttribute('WingTier'))", "Client").strip().endswith(str(tier)):
                break
            time.sleep(0.5)
        time.sleep(1.2)
        studio.run(LP + "p.Character:PivotTo(CFrame.new(16, 7, -10)) return 1", "Client")
        time.sleep(0.8)
        rep[f"t{tier}_rig"] = studio.run(RIG, "Client").splitlines()[-1]
        print(rep[f"t{tier}_rig"])
        studio.run(CAM, "Client")
        time.sleep(0.4)
        shot(f"t{tier}_hub_idle")
        studio.run(LP + "p.Character:PivotTo(CFrame.new(5, 7, -64)) return 1", "Client")
        time.sleep(1.2)
        shot(f"t{tier}_pad_charge")
        studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "X"}]})
        time.sleep(0.4)
    con = studio.call("get_console_output", {})
    lines = [SCRUB(x) for x in con.splitlines()]
    rep["errors"] = [x for x in lines if re.search(r"error|Error|Stack Begin|attempt to|failed", x) and "TeamCreate" not in x][-20:]
    print("errors", len(rep["errors"]), rep["errors"][:8])
finally:
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
