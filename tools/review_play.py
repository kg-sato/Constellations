"""Coordinator only: record a guided gameplay tour for outside reviewers (qa/review/clips/<NN>_<name>.mp4, local, not committed).
Starts Play, then records one clip per beat with Studio MCP video_capture while driving the game through the Studio-only QA
seams (TestWing, AutoTest, QAOpenScreen) and normal HubAction remotes. Stops Play at the end.
    python tools/review_play.py [beat ...]      beats: first30 tour menus starter route reveals mythic secret plot offer (default: all)
Day 4: a fresh profile spawns in the Launchpad scene, so "first30" records the new player's first half minute (spawn,
launch, first pet) and the hub beats step off the pad first. Reveals run longer, so Mythic has its own clip."""
import ctypes, os, pathlib, re, shutil, subprocess, sys, time
from ctypes import wintypes
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
import studio_win  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "review" / "clips"
M1_START = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "


def srv(code):
    return studio.run(SP + code, "Server").strip()[-160:]


def cli(code):
    return studio.run(LP + code, "Client").strip()[-160:]


def front():
    """Lift Studio's background frame cap for a recording (in the background it renders, and video_capture records, at
    about 15 fps). It does NOT bring Studio to the front any more: tools/studio_win.py "wake" (owner, 2026-12-10)."""
    studio_win.run("wake")
    time.sleep(0.3)


def clip(n, name, seconds, action):
    """Record the game view with Studio's own video_capture (no Studio chrome) while `action()` drives the game, then hold
    until `seconds` have passed; the finished video is copied to OUT."""
    out = OUT / f"{n:02d}_{name}.mp4"
    front()
    print(name, "start", studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})[-120:])
    t0 = time.time()
    try:
        print(name, "->", action(), flush=True)
        time.sleep(max(0, seconds - (time.time() - t0)))
    finally:
        r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
        print(name, "stop", round(time.time() - t0, 1), "s;", r[-400:], flush=True)
        m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
        if m:
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), out)
            print(name, "saved", out, flush=True)


def wait_attr(key, done, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        v = cli(f"return tostring(p:GetAttribute('{key}'))").splitlines()[-1]
        if done(v):
            return v
        time.sleep(2)
    return "TIMEOUT " + v


def tour():  # client camera glides over the hub stations, then hands the camera back
    return cli("""
local cam, TS = workspace.CurrentCamera, game:GetService('TweenService')
local shots = { {Vector3.new(0,80,120), Vector3.new(0,0,-40)}, {Vector3.new(8,12,-13), Vector3.new(28,9,-26)},
  {Vector3.new(-8,12,-13), Vector3.new(-28,9,-26)}, {Vector3.new(-5,45,5), Vector3.new(-66,2,-35)}, {Vector3.new(0,24,10), Vector3.new(0,70,-170)} }
local hold = game:GetService('RunService').RenderStepped:Connect(function() cam.CameraType = Enum.CameraType.Scriptable end)
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(shots[1][1], shots[1][2])
task.wait(1)
for i = 2, #shots do
  local tw = TS:Create(cam, TweenInfo.new(4, Enum.EasingStyle.Sine), {CFrame = CFrame.lookAt(shots[i][1], shots[i][2])})
  tw:Play() tw.Completed:Wait() task.wait(0.6)
end
hold:Disconnect()
cam.CameraType = Enum.CameraType.Custom
return 'tour done'""")


def menus():
    # each screen takes about 6 s with the call, and the 30 s capture holds four: the empty Pets screen and the
    # settings list go last
    for s in ["Shop", "Wings", "Index", "Odds", "Daily", "Pets", "Settings"]:
        cli(f"p:SetAttribute('QAOpenScreen', '{s}') return 'ok'")
        time.sleep(3.2)
    return cli("p:SetAttribute('QAOpenScreen', '') return 'closed'")


def set_wing(wing, to_hub=False):
    """Swap the test wing before the clip starts: a swap during recording showed the old wing, then a grey new one.
    to_hub: also step off the Launchpad scene first (the staged reveal beats start from the plaza)."""
    if to_hub:
        hub()
    print("testwing", studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{wing}') return 'set'", "Server")[-20:])
    time.sleep(4)  # the attach, plus the new mesh and texture loading on the client


def start_flight():
    # env TEST_ROLL (Studio seam, FlightServer, display only): "SpeciesId[:SizeTier],..." fixes the reveal for the clip
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestRoll', '{os.environ.get('TEST_ROLL', '')}') return 1", "Server")
    print("start", studio.run(M1_START, "Server").strip()[-80:])


def flight_wait():
    return wait_attr("AutoTestState", lambda v: v == "Done" or v.startswith("Failed"), 150)


def flight():
    start_flight()
    return flight_wait()


def give(*pets):
    for p in pets:  # Studio seam (HubServer): "Species:Size[:Mutation]"
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestPet', '{p}') return 1", "Server")
        time.sleep(0.8)


def offer():
    """The teleport card: the next wings become affordable, TELEPORT goes to the shop with its screen open."""
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '2:500:99999999') return 1", "Server")
    time.sleep(4)
    cli("p:SetAttribute('QAPress', nil) task.wait() p:SetAttribute('QAPress', 'HUD.OfferCard.Body.Teleport') return 1")
    time.sleep(5)
    return cli("p:SetAttribute('QAOpenScreen', 'Wings') task.wait() p:SetAttribute('QAOpenScreen', '') return 'closed'")


def plot():
    """Nobody places anything: pets granted during the clip walk onto the pedestals by themselves, biggest in the middle."""
    import threading
    threading.Timer(0.5, lambda: give("CosmicLion:Giant:Rainbow", "ThunderOwl:Normal", "SkyChick:Colossal:Golden", "PrismFox:Normal")).start()
    return cli("""
local cam = workspace.CurrentCamera
local i = p:GetAttribute('AssignedPlotIndex') or 1
local c = require(game:GetService('ReplicatedStorage').Config.WorldConfig).Plots[i].Center + Vector3.new(0, 3, 0)
cam.CameraType = Enum.CameraType.Scriptable
for a = 0, 360, 2 do
  cam.CameraType = Enum.CameraType.Scriptable
  local b = math.rad(90 + 35 * math.sin(math.rad(a))) -- swings across the plot's open front (plots 1 and 3 face +X)
  cam.CFrame = CFrame.lookAt(c + Vector3.new(math.sin(b) * 36, 15, math.cos(b) * 36), c + Vector3.new(0, 5, 0))
  task.wait(1 / 15)
end
cam.CameraType = Enum.CameraType.Custom
return 'orbit done'""")


# seconds per case = the reveal (tools/reveal_time.py) + the 3 s QA summary + the clean-up
# Day 5: the rarest pet swoops in for the catch, so every reveal is about 0.6 s longer
COMMON_LEG = (("Common", "Normal", 10), ("Legendary", "Normal", 15))
MYTHIC = (("Mythic", "Giant", 17.5),)
SECRET = (("Secret", "Colossal", 19.5),)


def first30():
    """The fresh profile is already in the Launchpad scene: the client's AutoTest presses LAUNCH 1.2 s later."""
    cli("p:SetAttribute('AutoTest', '1:Perfect') return 'auto'")
    r = wait_attr("AutoTestState", lambda v: v == "Done" or v.startswith("Failed"), 40)
    # clear the client's own copies: the server's later AutoTest (m1_start) replicates only as a change, and a stale
    # "Done" would end the next flight's wait at once (the route clip showed 30 s of the pad)
    cli("p:SetAttribute('AutoTest', nil) p:SetAttribute('AutoTestState', nil) return 'cleared'")
    return r


def hub():
    """Hub beats need the hub: step off the Launchpad scene (a fresh profile spawns in it) to the plaza spawn."""
    cli("if p.Character then p.Character:PivotTo(CFrame.new(0, 7, -26)) end return 'plaza'")
    time.sleep(2.5)


def reveals(cases=COMMON_LEG):  # staged reveals through the Studio-only QAReveal seam (tools/reveal_check.py)
    import json
    from reveal_check import payload as _payload

    def payload(case, size):
        if case == "Common":
            return {"FinalS": 300, "ZoneId": 1, "RolledPets": [{"Uid": "qa1", "SpeciesId": "SkyChick", "Rarity": "Common", "SizeTier": size,
                    "Scale": 1, "MutMod": "None", "IsNew": True}], "NewIndexIds": [], "Breakthrough": None, "Rewards": {"Stardust": 150, "WingPower": 15}}
        return _payload(case, size)
    # one client call schedules all three (an MCP round trip can take 3-5 s, which drifted per-step timing)
    code, at = "", 0.3
    for case, size, secs in cases:
        raw = json.dumps(payload(case, size))
        code += (f"task.delay({at - 0.2:.1f}, function() p:SetAttribute('QAReveal', '') end) "
                 f"task.delay({at:.1f}, function() p:SetAttribute('QAReveal', '{raw}') end) ")
        at += secs
    cli(code + "return 1")
    time.sleep(at)
    return "reveals done"


BEATS = [  # (name, record seconds, action[, setup run before recording])
    ("first30", 30, first30),
    ("tour", 20, tour, hub),
    ("menus", 26, menus, hub),
    ("starter", 26, flight, lambda: set_wing("1:0")),  # Day 3: flights 1.5x longer, plus the Launchpad scene
    # started before the capture (the start call alone can take 4 s): the whole route, stall, catch and summary fit in
    # the 30 s video_capture limit; the starter beat shows the Launchpad scene
    ("route", 30, flight_wait, lambda: set_wing("6:200000"), start_flight),
    ("reveals", 26, reveals, lambda: set_wing("6:200000", True)),  # own T6 setup, so the beat can be re-recorded alone
    ("mythic", 19, lambda: reveals(MYTHIC), lambda: set_wing("6:200000", True)),
    ("secret", 22, lambda: reveals(SECRET), lambda: set_wing("6:200000", True)),  # Studio video_capture stops at 30 s
    ("plot", 16, plot, hub),
    ("offer", 14, offer, hub),  # record it in a run of its own: the card rests for a while after any offer
]


def main():
    want = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    studio_win.run("big")  # maximised
    # the device simulator keeps the last device across Play sessions: after a phone check the clips came out 688 x 304
    print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                               'task.wait(1) return tostring(s:GetResolutionAsync())', "Edit").strip()[-12:])
    print("play", studio.call("start_stop_play", {"is_start": True})[-80:])
    try:
        print("loaded", wait_attr("DataLoaded", lambda v: v == "true", 60))
        time.sleep(3)
        for n, (name, secs, action, *setup) in enumerate(BEATS, 1):
            if not want or name in want:
                for f in setup:
                    f()
                clip(n, name, secs, action)
                time.sleep(1)
        print("console", studio.call("get_console_output", {})[-1500:])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-80:])


if __name__ == "__main__":
    main()
