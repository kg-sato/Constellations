"""Coordinator only (Day 20): check that the hub props' own pieces move in Play (HubAmbience: the launch pad's wings,
the Wing Shop's mantling wings, the Sky Gift's wings and lid) and photograph each prop three times, a beat apart.
Starts Play itself (refuses if Studio is already playing), and with --screens also runs tools/screens_sweep.py in the
same Play. Writes qa/<tag>/motion_<Prop>_<k>.png and prints MOTION <part> <max move in studs> per moving piece.
    python tools/hub_motion_shots.py [tag] [--screens]      (default tag: d20_hub)"""
import os, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = ROOT / "qa" / (args[0] if args else "d20_hub")
OUT.mkdir(parents=True, exist_ok=True)

# where to look from, per prop: the camera sits in front of the prop's front (-Z of its pivot), a little above
SAMPLE = r"""
local island = workspace:FindFirstChild("HubIsland")
local out = {}
for _, d in (island and island:GetDescendants() or {}) do
	if d:IsA("BasePart") and (string.match(d.Name, "^Hub%a-Wing[LR]") or d.Name == "HubGiftStandLid") then
		table.insert(out, d.Name .. "@" .. d:GetFullName() .. "=" .. string.format("%.3f,%.3f,%.3f", d.Position.X, d.Position.Y, d.Position.Z))
	end
end
return table.concat(out, ";")
"""
CAM = r"""
local island = workspace:FindFirstChild("HubIsland")
local target
for _, d in (island and island:GetDescendants() or {}) do
	if d:IsA("Model") and d.Name ~= "%s" and d:FindFirstChild("%s") then target = d break end
end
if not target then return "none" end
local cam = workspace.CurrentCamera
local cf, size = target:GetBoundingBox()
local pv = target:GetPivot()
local eye = pv.Position + pv.LookVector * (size.Magnitude * 0.95) + Vector3.new(0, size.Y * 0.55, 0)
local shot = CFrame.lookAt(eye, cf.Position)
local rs = game:GetService("RunService")
pcall(function() rs:UnbindFromRenderStep("QAMotionShot") end)
-- the hub's own camera code moves the camera every frame: hold it here after everything else, and hide the player
rs:BindToRenderStep("QAMotionShot", Enum.RenderPriority.Last.Value + 10, function()
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = shot
	local c = game.Players.LocalPlayer.Character
	for _, d in (c and c:GetDescendants() or {}) do
		if d:IsA("BasePart") then d.LocalTransparencyModifier = 1 end
	end
end)
return "ok"
"""
PROPS = [("HubLaunchPad", "HubLaunchPadWingL"), ("HubWingStand", "HubWingStandWingL"), ("HubGiftStand", "HubGiftStandLid")]


def sample():
    res = {}
    for item in studio.run(SAMPLE, "Client").strip().splitlines()[-1].split(";"):
        if "=" in item:
            k, v = item.rsplit("=", 1)
            res[k] = tuple(float(x) for x in v.split(","))
    return res


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    print(studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
    try:
        for _ in range(30):
            if studio.run("return tostring(workspace:FindFirstChild('HubIsland') ~= nil and game.Players.LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        # a new save flies the intro and gets its first rescue: wait until it is back in the hub with no rescue on screen
        for _ in range(60):
            if studio.run("local p = game.Players.LocalPlayer return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil)", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        if "--screens" in sys.argv:
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "screens_sweep.py"), "pc_16x9", "phone_20x9"], capture_output=True, text=True)
            print("\n".join(r.stdout.strip().splitlines()[-6:]), flush=True)
        a = sample()
        moved = {k: 0.0 for k in a}
        for _ in range(6):
            time.sleep(0.4)
            b = sample()
            for k in a:
                if k in b:
                    moved[k] = max(moved[k], sum((x - y) ** 2 for x, y in zip(a[k], b[k])) ** 0.5)
        for k, v in sorted(moved.items()):
            print("MOTION %s %.3f" % (k.split("@")[0], v), flush=True)
        for name, child in PROPS:
            if studio.run(CAM % ("Visual-none", child), "Client").strip().endswith("none"):  # (Visual-none: no model is skipped by name)
                print("CAM none", name)
                continue
            time.sleep(0.6)
            for k in range(3):
                os.environ["STUDIO_SHOT"] = str(OUT / f"motion_{name}_{k}.png")
                studio.call("screen_capture", {"capture_id": f"motion_{name}_{k}", "datamodel_type": "Client"})
                time.sleep(0.45)
        studio.run("game:GetService('RunService'):UnbindFromRenderStep('QAMotionShot') return 1", "Client")
        print("MOTION_FAIL" if not moved or min(moved.values()) < 0.02 else "MOTION_OK", len(moved), "pieces")
    finally:
        print(studio.call("start_stop_play", {"is_start": False})[-30:])


if __name__ == "__main__":
    main()
