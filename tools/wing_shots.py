"""Play captures of the wing tiers on the player: every tier from behind (back = a little from one side,
square = straight), the front and the side, the poses held one by one
(gliding, flaring, hovering, tucked), the bottom of the films' hardest blow held from behind and from below and four such
blows as a film (beat), its shoulders and a wrist from near, a film that goes round him while he changes through all of them
in the hub, a fixed walk in each with how smoothly the tips move (walk), each on its card in the Wings window (card) and on the
offer card (offer), the start of a flight in each (launch), and one of a flight in which he changes through them. Starts and stops Play itself.
    python tools/studio_lock.py <name> -- python tools/wing_shots.py <out folder> [pc,phone] [views: still,pose,beat,close,hub,walk,card,offer,shop,launch,fly; fly last, he is still in the air after it; a list for each device: a,b/c,d] [tiers] [sync filters]
Prints the session's script errors, and for each tier what it draws (parts, frame rate; triangles are in the generator's report)."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, text_shots as ts  # noqa: E402  (text_shots reads the same argv: folder first)

a = sys.argv[1:]
OUT = pathlib.Path(a[0])
WANT = (a[1] if len(a) > 1 else "pc").split(",")
VIEWS = [v.split(",") for v in (a[2] if len(a) > 2 else "still,pose,close,hub,shop,fly").split("/")]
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

# the walk of the `walk` view: seconds, what he does, which way (its length: how far the stick is pushed)
WALK = ts.LP + """local RS, cam, char = game:GetService('RunService'), workspace.CurrentCamera, p.Character
local hum, hrp, tips, legs = char.Humanoid, char.HumanoidRootPart, {}, {}
local plan = { {1, 'stand'}, {1.5, 'run', 1, 0}, {1.5, 'run', -1, 0}, {1.2, 'stand'}, {3.14, 'circle'}, {0.45, 'turns', 0, -1}, {0.45, 'turns', 1, 0}, {0.45, 'turns', 0, 1},
  {0.45, 'turns', -1, 0}, {1, 'stand'}, {0.05, 'jump'}, {1.2, 'jump'}, {1.2, 'slow', 0.5, 0}, {1.2, 'slow', -0.5, 0}, {1, 'stand'} }
for _, m in char:GetDescendants() do
  local d = m:IsA('Motor6D') and m.Name == 'Seg' and m.Part1
  if d and d:GetAttribute('Seg') == 'Outer' then
    table.insert(tips, { part = d, at = if d:GetAttribute('Tip') then d:GetAttribute('Tip') * d.Size else -m.C1.Position * 0.9 })
  end
end
local n, since, t0 = 0, 0, os.clock()
RS:BindToRenderStep('WingWalk', Enum.RenderPriority.Input.Value + 1, function() -- after the game's own controls
  while n == 0 or plan[n] and os.clock() - t0 - since >= plan[n][1] do
    since += if n == 0 then 0 else plan[n][1]
    n += 1
    hum.Jump = plan[n] ~= nil and plan[n][2] == 'jump' and plan[n][1] < 0.1
  end
  local s, a = plan[n] or {}, 2 * (os.clock() - t0 - since)
  p:Move(if s[2] == 'circle' then Vector3.new(math.sin(a), 0, -math.cos(a)) else Vector3.new(s[3] or 0, 0, s[4] or 0), false)
end)
RS:BindToRenderStep('WingWalkSeen', 3000, function(dt) -- a camera that follows his place and does not turn with him
  cam.CFrame = CFrame.lookAt(hrp.Position + Vector3.new(7, 6.5, 18), hrp.Position + Vector3.new(0, 1.2, 0))
  local L = plan[n] and (legs[plan[n][2]] or { 0, 0, 0, 0 })
  for _, t in tips do
    local at = t.part.CFrame * t.at - hrp.Position
    local v = if t.last then (at - t.last) / (dt * 60) else Vector3.zero
    if L and t.v then
      local jerk = (v - t.v).Magnitude
      L[1], L[2], L[3], L[4], legs[plan[n][2]] = math.max(L[1], v.Magnitude), math.max(L[2], jerk), L[3] + jerk, L[4] + 1, L
    end
    t.last, t.v = at, v
  end
end)
while plan[math.max(n, 1)] do RS.Heartbeat:Wait() end
RS:UnbindFromRenderStep('WingWalk') RS:UnbindFromRenderStep('WingWalkSeen') p:Move(Vector3.zero, false)
local say = {}
for k, L in legs do table.insert(say, string.format('%s %.2f %.2f %.3f', k, L[1], L[2], L[3] / L[4])) end
table.sort(say) return table.concat(say, ' | ')"""


def sheet(clip, every, last=None):  # last: only the clip's last seconds
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *(["-sseof", f"-{last}"] if last else []), "-i", str(clip), "-map", "0:v:0", "-vf", f"fps={every},scale=480:-1,tile=6x6",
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


def hold(mode, blow=0):
    """holds the wings in a mode of WingMotion (None: lets go); in "train" a blow lands every `blow` seconds, 0 = its bottom is held.
    A tool's own require() gets a second copy of ClientState, so a script of the game does it"""
    studio.run(ts.LP + f"""local s = p.PlayerScripts:FindFirstChild('WingPose')
if not s then
  s = Instance.new('LocalScript') s.Name = 'WingPose'
  s.Source = [[local S, held = require(script.Parent:WaitForChild('ClientState')), false game:GetService('RunService').PreSimulation:Connect(function()
    local m, b, now = script:GetAttribute('Mode'), script:GetAttribute('Blow'), os.clock()
    if m == 'train' then S.TrainAmp, S.TrainFlapAt = 1.8, if b > 0 then now - now % b else now end
    if m then S.CineWings, held = m, true elseif held then S.CineWings, S.TrainAmp, held = nil, nil, false end
  end)]]
end
s:SetAttribute('Blow', {blow}) s:SetAttribute('Mode', {f"'{mode}'" if mode else 'nil'})
s.Parent = p.PlayerScripts return 1""", "Client")


def pose(dev):
    for t in TIERS:
        wear(t)
        turned = []
        for m in ("fly", "flare", "hover", "ride"):
            hold(m)
            time.sleep(0.9)
            cam(f"{dev}_t{t:02d}_{m}", [2.5, 9.5, -13], [0, 7, -26])
            turned.append("%s %.0f" % (m, joint("TopInnerR")[3]))
        print(dev, t, "shoulder turned by", ", ".join(turned), "degrees", flush=True)
        hold(None)


def beat(dev):
    for t in TIERS:
        wear(t)
        hold("train")
        time.sleep(0.9)
        cam(f"{dev}_t{t:02d}_down_back", [0, 9, -11], [0, 5, -26])
        cam(f"{dev}_t{t:02d}_down_front", [3, 3.5, -40], [0, 5, -26])
        hold(None)
    clip = OUT / f"{dev}_beat.mp4"
    hold("train", 0.6)
    with ts.filmed(clip):
        studio.run(CHANGE, "Server")
        time.sleep(EACH * len(TIERS))
    hold(None)
    sheet(clip, 36 / (EACH * len(TIERS)), EACH * len(TIERS))


def card(dev):  # the Wings window opens at the pair he wears
    for t in TIERS:
        wear(t)
        studio.run(ts.LP + "p:SetAttribute('QAOpenScreen', 'Wings') return 1", "Client")
        time.sleep(1.6)
        ts.shot(f"{dev}_card{t:02d}")
        studio.run(ts.LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(0.5)


def offer(dev):  # the next pair is offered, so nobody is ever offered the first one
    for t in TIERS:
        if t > 1:
            wear(t - 1)
            studio.run(ts.LP + "p:SetAttribute('QAOffer', 'Wing') return 1", "Client")
            time.sleep(2)
            ts.shot(f"{dev}_offer{t:02d}")
            studio.run(ts.LP + "p:SetAttribute('QAOffer', nil) return 1", "Client")
            time.sleep(0.5)


def launch(dev):
    import flight_feel_lib as fl
    for t in TIERS:
        fl.POWER.setdefault(t, 90000)
        fl.wing(t)
        clip = OUT / f"{dev}_launch{t:02d}.mp4"
        with ts.filmed(clip):
            studio.run(fl.M1, "Server")
            studio.run(ts.LP + "local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 20 do task.wait() end task.wait(2) return 1", "Client")
        sheet(clip, 9, 4)
        studio.run("game:GetService('Players'):GetPlayers()[1]:LoadCharacter() return 1", "Server")  # ends the run without its reveal
        time.sleep(3)


def close(dev):
    for t in TIERS:
        wear(t)
        cam(f"{dev}_t{t:02d}_shoulder", [1.4, 8.2, -20.8], [0, 6.2, -25.6])
        x, y, z, _ = joint("TopOuterR")
        cam(f"{dev}_t{t:02d}_wrist", [x - 1.5, y + 1.5, z + 6], [x, y, z])


def still(dev):
    for t in TIERS:
        wear(t)
        r = studio.run(ts.LP + """local w for _, m in p.Character:GetChildren() do if m:IsA('Model') and (m:GetAttribute('Rig') == 'InnerOuter' or m:GetAttribute('Rig') == 'Fold') then w = m end end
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
        cam(f"{dev}_t{t:02d}_side", [19, 7.5, -21], [0, 6.4, -25])
        cam(f"{dev}_t{t:02d}_square", [0, 7, -6], [0, 7, -26])  # straight from behind, to lay beside a reference


def hub(dev):
    with ts.filmed(OUT / f"{dev}_hub.mp4"):
        studio.run(CHANGE, "Server")
        studio.run(ORBIT, "Client")
    sheet(OUT / f"{dev}_hub.mp4", 1.3)


def walk(dev):
    for t in TIERS:
        wear(t)
        studio.run(HERE.replace("0, 6, -26", "-21, 6, -32"), "Server")  # open ground for 42 studs to his right, well short of the pad
        time.sleep(1.2)
        clip = OUT / f"{dev}_walk{t:02d}.mp4"
        with ts.filmed(clip):
            r = studio.run(WALK, "Client").strip().splitlines()[-1].strip('"')
        print(dev, t, "tips, studs a frame: largest step, largest and mean change of step:", r, flush=True)
        sheet(clip, 2.2)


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
        for i, dev in enumerate(WANT):
            ui_sweep.set_device(ts.DEV[dev], 0, 0, "Client")
            studio.run(HERE, "Server")
            time.sleep(2)
            for v in VIEWS[i % len(VIEWS)]:
                try:
                    {"still": still, "pose": pose, "beat": beat, "close": close, "hub": hub, "walk": walk, "card": card, "offer": offer, "shop": shop, "launch": launch, "fly": fly}[v](dev)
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
