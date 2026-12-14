"""Coordinator only: equip each wing tier on the Play character through the real HubServer.AttachWing, capture a back
view in the hub and (for the tiers given with --fly) a mid-flight frame. Starts and stops Play itself.
    python tools/wing_check.py [--fly 4 6]      -> qa/wings_v2/hub_t<N>.png, fly_t<N>.png and a printed rig summary"""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "wings_v2"
M1_START = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
SP = "local p = game:GetService('Players'):GetPlayers()[1] "
LP = "local p = game:GetService('Players').LocalPlayer "

EQUIP = SP + """
game:GetService('ServerStorage'):SetAttribute('TestWing', '%d:%d')
task.wait(0.5)
local w = p.Character:FindFirstChild('ConstellationWings')
local n, flaps, spins, vis = 0, 0, 0, 0
for _, d in w:GetDescendants() do
  if d:IsA('BasePart') then n += 1 if d.Transparency < 1 then vis += 1 end end
  if d:IsA('Motor6D') then if d.Name == 'Flap' then flaps += 1 else spins += 1 end end
end
return string.format('tier %%d parts=%%d visible=%%d flaps=%%d spins=%%d', %d, n, vis, flaps, spins)"""

BACK = LP + """
local RunService = game:GetService('RunService')
p.Character:PivotTo(CFrame.new(0, 6, -26))
pcall(function() RunService:UnbindFromRenderStep('QAWingCam') end)
RunService:BindToRenderStep('QAWingCam', Enum.RenderPriority.Camera.Value + 1, function()
  local cam, hrp = workspace.CurrentCamera, p.Character and p.Character:FindFirstChild('HumanoidRootPart')
  if not hrp or p:GetAttribute('QAWingCam') ~= true then return end
  cam.CameraType = Enum.CameraType.Scriptable
  cam.CFrame = CFrame.lookAt((hrp.CFrame * CFrame.new(3, 3.5, 15)).Position, (hrp.CFrame * CFrame.new(0, 2, 0)).Position)
end)
p:SetAttribute('QAWingCam', true)
return 'cam'"""


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    return studio.call("screen_capture", {"capture_id": name})[-80:]


def main():
    fly = [int(x) for x in sys.argv[sys.argv.index("--fly") + 1:]] if "--fly" in sys.argv else []
    OUT.mkdir(parents=True, exist_ok=True)
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        for t in range(1, 7):
            print(studio.run(EQUIP % (t, 0, t), "Server").strip()[-120:])
            time.sleep(1.2)
            studio.run(BACK, "Client")
            time.sleep(0.8)
            print(shot(f"hub_t{t}"))
        studio.run(LP + "p:SetAttribute('QAWingCam', false) workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1", "Client")
        for t in fly:
            print(studio.run(EQUIP % (t, 200000, t), "Server").strip()[-120:])
            time.sleep(1)
            studio.run(M1_START, "Server")
            for _ in range(40):
                if studio.run(LP + "return tostring(p:GetAttribute('ActiveState'))", "Client").strip().endswith("Flying"):
                    break
                time.sleep(0.25)
            time.sleep(1.6)
            print(shot(f"fly_t{t}"))
            for _ in range(60):
                v = studio.run(LP + "return tostring(p:GetAttribute('AutoTestState'))", "Client").strip()
                if v.endswith("Done") or "Failed" in v:
                    break
                time.sleep(2)
        print("console", studio.call("get_console_output", {})[-1200:])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])


if __name__ == "__main__":
    main()
