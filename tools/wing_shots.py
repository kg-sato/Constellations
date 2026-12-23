"""Play captures of the wing tiers on the player: every tier from behind and from the front, the poses held one by one
(gliding, flaring, hovering, tucked), its shoulders and a wrist from near, a film that goes round him while he changes
through all of them in the hub, and one of a flight in which he does the same. Starts and stops Play itself.
    python tools/studio_lock.py <name> -- python tools/wing_shots.py <out folder> [pc,phone] [views: still,pose,close,hub,shop,fly; fly last, he is still in the air after it] [tiers] [sync filters]
Prints the session's script errors, and for each tier what it draws (parts, frame rate; triangles are in the generator's report)."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, text_shots as ts  # noqa: E402  (text_shots reads the same argv: folder first)

a = sys.argv[1:]
OUT = pathlib.Path(a[0])
WANT = (a[1] if len(a) > 1 else "pc").split(",")
VIEWS = (a[2] if len(a) > 2 else "still,pose,close,hub,shop,fly").split(",")
TIERS = [int(v) for v in (a[3] if len(a) > 3 and a[3] else "1,2,3,4,5,6,7,8,9,10,11,12").split(",")]
SAVE = {"WingPower": 900000, "WingTier": 12, "EquippedWingTier": 12, "Stardust": 100, "TotalFlights": 12, "TutorialDone": True,
        "IntroDone": True, "FtueStep": 6, "BestZone": 6}
SS = "game:GetService('ServerStorage')"
HERE = "game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -26)) return 1"
EACH = 2.2  # seconds a tier is worn in the films (a capture stops at 30 s)
CHANGE = f"task.spawn(function() for _, t in {{{', '.join(map(str, TIERS))}}} do {SS}:SetAttribute('TestWing', t .. ':900000') task.wait({EACH}) end end) return 1"
# round him, over the game's own camera, which writes earlier in the frame
ORBIT = ts.LP + f"""local RS, cam, t0 = game:GetService('RunService'), workspace.CurrentCamera, os.clock()
RS:BindToRenderStep('WingShots', 3000, function()
  local root = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
  if root then
    local a = root.Orientation.Y / 57.3 + (os.clock() - t0) * 2 * math.pi / {EACH * 2}
    cam.CFrame = CFrame.lookAt(root.Position + Vector3.new(math.sin(a) * 17, 4.5, math.cos(a) * 17), root.Position + Vector3.new(0, 1.2, 0))
  end
end)
task.wait({EACH * len(TIERS)})
RS:UnbindFromRenderStep('WingShots') return 1"""


def sheet(clip, every):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-map", "0:v:0", "-vf", f"fps={every},scale=480:-1,tile=6x6",
                    "-frames:v", "1", "-q:v", "3", str(clip.with_suffix(".jpg"))])


def wear(t):
    studio.run(f"{SS}:SetAttribute('TestWing', '{t}:900000') return 1", "Server")
    time.sleep(1.6)


def cam(name, eye, look):  # he stands at (0, 6, -26) and looks to -Z (toward the pad)
    ts.os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "camera_position": eye, "look_at_position": look, "datamodel_type": "Client"})


# where a joint of the right upper wing is, and how far it has turned from its rest
JOINT = """for _, m in p.Character:GetDescendants() do if m:IsA('Motor6D') and m.Name == 'Seg' and m.Part1 and m.Part1.Name == '%s' then
  local c, _, a = (m.Part0.CFrame * m.C0).Position, m.Transform:ToAxisAngle() return string.format('%%f %%f %%f %%f', c.X, c.Y, c.Z, math.deg(a)) end end"""


def joint(name):
    return [float(v) for v in studio.run(ts.LP + JOINT % name, "Client").strip().splitlines()[-1].strip('"').split()]


def pose(dev):
    # a tool's own require() gets a second copy of ClientState, so a script of the game holds the mode for WingMotion
    studio.run(ts.LP + """local s = Instance.new('LocalScript') s.Name = 'WingPose'
s.Source = "local S = require(script.Parent:WaitForChild('ClientState')) game:GetService('RunService').PreSimulation:Connect(function() S.CineWings = script:GetAttribute('Mode') end)"
s.Parent = p.PlayerScripts return 1""", "Client")
    for t in TIERS:
        wear(t)
        turned = []
        for m in ("fly", "flare", "hover", "ride"):
            studio.run(ts.LP + f"p.PlayerScripts.WingPose:SetAttribute('Mode', '{m}') return 1", "Client")
            time.sleep(0.9)
            cam(f"{dev}_t{t:02d}_{m}", [2.5, 9.5, -13], [0, 7, -26])
            turned.append("%s %.0f" % (m, joint("TopInnerR")[3]))
        print(dev, t, "shoulder turned by", ", ".join(turned), "degrees", flush=True)
        studio.run(ts.LP + "p.PlayerScripts.WingPose:SetAttribute('Mode', nil) return 1", "Client")


def close(dev):
    for t in TIERS:
        wear(t)
        cam(f"{dev}_t{t:02d}_shoulder", [1.4, 8.2, -20.8], [0, 6.2, -25.6])
        x, y, z, _ = joint("TopOuterR")
        cam(f"{dev}_t{t:02d}_wrist", [x - 1.5, y + 1.5, z + 6], [x, y, z])


def still(dev):
    for t in TIERS:
        wear(t)
        r = studio.run(ts.LP + """local w for _, m in p.Character:GetChildren() do if m:IsA('Model') and m:GetAttribute('Rig') == 'InnerOuter' then w = m end end
if not w then return 'no wings' end
local n, spin = 0, 0
for _, d in w:GetDescendants() do if d:IsA('BasePart') then n += 1 if d:GetAttribute('SpinAxis') then spin += 1 end end end
local cf, s = w:GetBoundingBox()
local f, t0 = 0, os.clock()
while os.clock() - t0 < 3 do game:GetService('RunService').RenderStepped:Wait() f += 1 end
return string.format('%s: %d parts, %d turn, %.1f x %.1f x %.1f, %.0f frames a second', w.Name, n, spin, s.X, s.Y, s.Z, f / (os.clock() - t0))""", "Client").strip().splitlines()[-1]
        print(dev, t, r, flush=True)
        ts.shot(f"{dev}_t{t:02d}_back")
        cam(f"{dev}_t{t:02d}_front", [6, 7, -44], [0, 6.4, -26])


def hub(dev):
    with ts.filmed(OUT / f"{dev}_hub.mp4"):
        studio.run(CHANGE, "Server")
        studio.run(ORBIT, "Client")
    sheet(OUT / f"{dev}_hub.mp4", 1.3)


def fly(dev):
    import flight_feel_lib as fl
    fl.POWER[12] = 900000
    fl.wing(12)
    studio.run(fl.M1, "Server")
    studio.run(ts.LP + "local t = os.clock() while (p:GetAttribute('ActiveState') ~= 'Flying' or p:GetAttribute('FilmName') or p:GetAttribute('FilmShot')) and os.clock() - t < 45 do task.wait(0.05) end return 1", "Client")
    with ts.filmed(OUT / f"{dev}_fly.mp4"):
        studio.run(CHANGE, "Server")
        time.sleep(EACH * len(TIERS))
    sheet(OUT / f"{dev}_fly.mp4", 1.3)


def shop(dev):  # the three on show at the Wing Shop are the next three tiers, at most the last three
    spot = studio.run("local cf = require(game:GetService('ReplicatedStorage').Config.WorldConfig).StationCFrame('WingShop') "
                      "local a, b = cf * Vector3.new(0, 9, -19), cf * Vector3.new(0, 6, 5) return string.format('%f %f %f %f %f %f', a.X, a.Y, a.Z, b.X, b.Y, b.Z)", "Client")
    spot = [float(v) for v in spot.strip().splitlines()[-1].strip('"').split()]
    for t in (1, 4, 7, 12):
        wear(t)
        cam(f"{dev}_shop_after{t:02d}", spot[:3], spot[3:])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if len(a) > 4:
        studio.sync(a[4].split(","))
    studio.run(f"{SS}:SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    try:
        for _ in range(25):
            if studio.run(ts.LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1.5)
        time.sleep(6)
        for dev in WANT:
            ui_sweep.set_device(ts.DEV[dev], 0, 0, "Client")
            studio.run(HERE, "Server")
            time.sleep(2)
            for v in VIEWS:
                try:
                    {"still": still, "pose": pose, "close": close, "hub": hub, "fly": fly, "shop": shop}[v](dev)
                except Exception as e:  # one view that breaks does not cost the others their turn
                    print(dev, v, "FAILED", repr(e)[:300], flush=True)
        lines = studio.call("get_console_output", {}).splitlines()
        bad = [i for i, x in enumerate(lines) if ts.ERR.search(x)]
        print("console errors:", len(bad), *("\n    ".join(lines[max(0, i - 2):i + 5]) for i in bad[:8]), sep="\n  ")
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run(f"{SS}:SetAttribute('TestOldSave', nil) return 1", "Edit")


if __name__ == "__main__":
    main()
