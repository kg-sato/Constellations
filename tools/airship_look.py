"""airship_look (2026-12-28): the pet airship in the hub of the running game, for the owner's grading. One Play, about three minutes; it starts and stops it.
    python tools/studio_lock.py <you> -- python tools/airship_look.py
For every stage (ShipLook 1, 2, 3) with five pets aboard: pictures from the walk to the pier, from outside, from the launch pad and on deck, on PC and on a phone
(qa/airship/game_<device>_<stage>_<view>.png), and on PC a clip of sailing off and coming home with three crates (qa/airship/sail_<stage>.mp4).
It plays on a test save of a section 12 player (ServerStorage.TestOldSave, taken away again at the end) and sets the player's Ship... attributes on the client
only, as the server would; nothing is saved."""
import json, os, pathlib, re, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win, ui_sweep  # noqa: E402
from warp_ship_e2e import SAVE  # noqa: E402  (a section 12 player's save: he stands in the hub, the ship is unlocked)

OUT = studio.ROOT / "qa" / "airship"
LP = "local p = game:GetService('Players').LocalPlayer "
VIEWS = {"walk": ((84, 11, -82), (103, 7, -114)), "out": (((140, 22, -160)), (104, 4, -114)), "pad": ((38, 16, -100), (106, 9, -122)), "wide": ((74, 20, -72), (105, 9, -122))}  # pad = from the launch pad's side, past the Sky Tree that stands between
CREW = "SkyChick:None,WindBunny:None,CloudPuppy:None,GoldenRobin:None,BalloonPiglet:None"
CAM = LP + """local cam = workspace.CurrentCamera if _G.QAShipCam then _G.QAShipCam:Disconnect() end
local cf = CFrame.lookAt(Vector3.new(%s), Vector3.new(%s))
_G.QAShipCam = game:GetService('RunService').RenderStepped:Connect(function() cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = cf cam.FieldOfView = 50 end) return 1"""


def client(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or [""])[-1]


def look(n, crates=0, sailing=False):
    client(f"p:SetAttribute('BestZone', 12) p:SetAttribute('ShipCrew', '{CREW}') p:SetAttribute('ShipCrates', {crates}) p:SetAttribute('ShipSailing', {str(sailing).lower()}) p:SetAttribute('ShipLook', {n}) return 1")


DECK = LP + """local cam = workspace.CurrentCamera if _G.QAShipCam then _G.QAShipCam:Disconnect() end
local b = workspace.HubIsland.Airship.AirshipBerth.CFrame
local cf = CFrame.lookAt(b * Vector3.new(%s), b * Vector3.new(%s))
_G.QAShipCam = game:GetService('RunService').RenderStepped:Connect(function() cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = cf cam.FieldOfView = 70 end) return 1"""


def view(name, n=1):
    if name == "deck":                                                # on the third ship from beside the cabin, which would stand in the way
        studio.run(DECK % (("-10.5, 12, 10", "-1, 1, -6") if n == 3 else ("-9, 15, 22", "0, 1, -5")), "Client")
        return
    eye, at = VIEWS[name]
    studio.run(CAM % (", ".join(map(str, eye)), ", ".join(map(str, at))), "Client")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def main():
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is testing. Try again later.")
    OUT.mkdir(parents=True, exist_ok=True)
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(dict(SAVE, Stardust=4e14)))}) return 1", "Edit")
    print("play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
    try:
        for _ in range(90):
            if "true|Hub" in client("return tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState'))"):
                break
            time.sleep(1)
        time.sleep(5)
        for n in (1, 2, 3):
            if n > 1:                                                       # the window shows the save's own ship: buy it up to this stage, as a player does
                for key in ("Speed", "Cargo", "Speed", "Cargo", "Cabin"):
                    client(f"game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('AirshipUpgrade', {{ Key = '{key}' }}) return 1")
                    time.sleep(.5)
                time.sleep(6)
            for dev, sim in (("pc", "hd_1080"), ("phone", "samsung_galaxy_s25_ultra")):
                print(dev, ui_sweep.set_device(sim, 0, 0, "Client").strip()[-60:], flush=True)
                studio_win.run("wake")
                look(n)
                time.sleep(3)
                for name in (*VIEWS, "deck"):
                    view(name, n)
                    time.sleep(.6)
                    shot(f"game_{dev}_{n}_{name}")
                client("p:SetAttribute('QAOpenScreen', 'Airship') return 1")                    # the window, which shows the ship too
                time.sleep(1.8)
                shot(f"game_{dev}_{n}_window")
                client("p:SetAttribute('QAOpenScreen', '') return 1")
                time.sleep(.8)
                if dev == "pc":
                    view("wide")
                    print("clip", studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})[-80:], flush=True)
                    time.sleep(1)
                    look(n, 0, True)
                    time.sleep(7)
                    look(n, 3, False)
                    time.sleep(9)
                    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
                    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
                    if m:
                        shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"sail_{n}.mp4")
                    shot(f"game_{dev}_{n}_home")
                    print("stage", n, "parts", client("local f = workspace:FindFirstChild('OwnAirship', true) local n = 0 for _, d in (f and f:GetDescendants() or {}) do if d:IsA('MeshPart') then n += 1 end end return 'meshes ' .. n"), flush=True)
        print("errors", studio.run("local n, out = 0, {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError or (m.messageType == Enum.MessageType.MessageWarning and string.find(m.message, 'Airship')) then n += 1 if #out < 6 then table.insert(out, string.sub(m.message, 1, 160)) end end end return n .. ' ' .. table.concat(out, ' | ')", "Client")[-900:], flush=True)
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-20:], flush=True)
        time.sleep(2)
        studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") game:GetService("ServerStorage"):SetAttribute("TestOldSave", nil) return 1', "Edit")


if __name__ == "__main__":
    main()
