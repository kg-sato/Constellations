"""Coordinator only (starts and stops Play). The Reduced Motion switch in the middle of things: nothing of it may be left behind.
    python tools/studio_lock.py <name> -- python tools/calm_switch.py [hub] [film] [flight]        (none named = all three)
hub     five times on and off      film   on, off and on again while the film of new wings runs
flight  a launch with it on that goes over the sections he knows (Flight/WarpLaunch: clouds instead of a rush), filmed to the landing: qa/calm/warp.mp4.
        Then a second flight in which it changes every three seconds until he is home
After each part the camera, the light, its effects, the screens and he himself have to be as before; what is not is printed as LEFT."""
import json, pathlib, re, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from flight_feel_lib import LP, M1, ready  # noqa: E402

PARTS = sys.argv[1:] or ["hub", "film", "flight"]
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "calm"
SAVE = {"WingPower": 900000, "WingTier": 12, "EquippedWingTier": 12, "Stardust": 5e6, "TotalFlights": 40, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 9, "SeenZone": 9}
HOW = LP + """local L, c, h = game:GetService('Lighting'), workspace.CurrentCamera, p.Character and p.Character:FindFirstChildOfClass('Humanoid')
local t = { camera = c.CameraType.Name .. ' ' .. math.floor(c.FieldOfView + 0.5), exposure = string.format('%.2f', L.ExposureCompensation), brightness = string.format('%.1f', L.Brightness), clock = string.format('%.0f', L.ClockTime) }
for _, e in L:GetChildren() do if e:IsA('PostEffect') then t['effect ' .. e.Name] = if e:IsA('ColorCorrectionEffect') then string.format('%s %.2f %.2f %.2f', tostring(e.Enabled), e.Brightness, e.Contrast, e.Saturation) elseif e:IsA('BlurEffect') then tostring(e.Enabled) .. ' ' .. math.floor(e.Size) else tostring(e.Enabled) end end
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then t['screen ' .. g.Name] = tostring(g.Enabled) end end
if h then t.he = string.format('walks %d, limp %s, anchored %s', h.WalkSpeed, tostring(h.PlatformStand), tostring(p.Character.HumanoidRootPart.Anchored)) end
return 'HOW ' .. game:GetService('HttpService'):JSONEncode(t)"""


def how():
    return json.loads(re.search(r"HOW (\{.*\})", studio.run(HOW, "Client"))[1])


def left(part, was):
    time.sleep(3)
    now = how()
    odd = [f"{k}: {was.get(k)} -> {now.get(k)}" for k in sorted(set(was) | set(now)) if was.get(k) != now.get(k) and not (k not in was and now[k] in ("false", "false 0"))]
    print(("PASS  " if not odd else "LEFT  ") + part, "; ".join(odd), flush=True)


def ask(on):
    studio.run(f"game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', {{ ReducedMotion = {'true' if on else 'false'} }}) return 1", "Client")


def said(name):
    return re.search(r"<(.*)>", studio.run(LP + f"return '<' .. tostring(p:GetAttribute('{name}')) .. '>'", "Client"))[1]


def flight(change):
    studio.run(M1, "Server")
    t0, on = time.time(), True
    while time.time() - t0 < 100:
        time.sleep(1)
        if change and int(time.time() - t0) % 3 == 0:
            on = not on
            ask(on)
        if time.time() - t0 > 12 and said("ActiveState") == "Hub":
            break
    studio.run("game:GetService('Players'):GetPlayers()[1]:SetAttribute('AutoTest', nil) return 1", "Server")
    print("  home after", int(time.time() - t0), "s, state", said("ActiveState"), flush=True)
    time.sleep(5)


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1")
        studio.call("start_stop_play", {"is_start": True})
        ready()
        time.sleep(8)
        studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(3)
        was = how()
        if "hub" in PARTS:
            for i in range(10):
                ask(i % 2 == 0)
                time.sleep(0.7)
            left("hub, five times on and off", was)
        if "film" in PARTS:
            studio.run(LP + """p:SetAttribute('QACineFresh', true) p:SetAttribute('QACine', '') task.wait(0.1) p:SetAttribute('QACine', '{"Kind":"Wings","Data":{"Tier":2,"Short":false}}') return 1""", "Client")
            for i, wait in enumerate((5, 5, 5)):
                time.sleep(wait)
                ask(i % 2 == 0)
            t0 = time.time()
            while time.time() - t0 < 60 and said("CineState") not in ("", "nil"):
                time.sleep(0.5)
            ask(False)
            left("a film of new wings, on, off, on", was)
        if "flight" in PARTS:
            ask(True)
            time.sleep(1)
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            flight(False)
            m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
            if m:
                shutil.copyfile(m[1].replace("\\\\", "\\"), OUT / "warp.mp4")
            ask(False)
            studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
            left("a whole flight with it on", was)
            flight(True)
            ask(False)
            studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
            left("a flight with a change every three seconds", was)
        log = studio.call("get_console_output", {})
        for line in dict.fromkeys(x for x in log.splitlines() if re.search(r"Stack Begin|attempt to|infinite yield|Players\..*:\d+:|failed", x)):
            print("CONSOLE", line[:230], flush=True)
    finally:
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1")
    print("CALM SWITCH DONE", flush=True)


if __name__ == "__main__":
    main()
