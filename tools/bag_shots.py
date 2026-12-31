"""One Play of what a reward leaves on the HUD (owner, 2026-12-22): the 2x Training of a playtime gift, claimed on the server's own
way, must stand on the dynamic island in the hub and while training; pets that join the save must fly into the Pets button.
    python tools/studio_lock.py <name> -- python tools/bag_shots.py <out folder under qa/> [pc_16x9,phone_20x9]
Prints what the island says (its clock comes from the save), the script errors, and writes stills, the films (*.mp4) and a sheet of each film."""
import json
import os
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
import studio_win  # noqa: E402
import ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / sys.argv[1]
DEVS = (sys.argv[2] if len(sys.argv) > 2 else "pc_16x9,phone_20x9").split(",")
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "LikedGame": True, "FtueStep": 6, "BestZone": 6}
ISLAND = LP + """local out = {}
for _, d in p.PlayerGui:GetDescendants() do
	if d:IsA('GuiObject') and string.find(d.Name, '^Disc%d') and d.Visible then
		local t = d:FindFirstChildWhichIsA('TextLabel', true)
		table.insert(out, d.Name .. ' ' .. (if t then t.Text else '-') .. string.format(' at %d,%d size %d,%d', d.AbsolutePosition.X, d.AbsolutePosition.Y, d.AbsoluteSize.X, d.AbsoluteSize.Y))
	end
end
return 'ISLAND bottom ' .. tostring(p:GetAttribute('IslandBottom')) .. ' | ' .. table.concat(out, ' | ')"""
CLAIM = LP + """local remote = game:GetService('ReplicatedStorage').Remotes.HubAction
for i, g in require(game:GetService('ReplicatedStorage').Config.EventsConfig).Playtime do
	if g.Kind == 'Train' then remote:FireServer('ClaimPlaytime', { Index = i }) task.wait(2) return 'claimed gift ' .. i end
end
return 'no training gift'"""
SPOT = LP + """local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0
p.Character:PivotTo(WC.TrainSpot(i) * CFrame.new(0, 3.4, -6)) task.wait(1.5) p.Character:PivotTo(WC.TrainSpot(i) + Vector3.new(0, 3.4, 0)) return 'plot ' .. i"""


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def device(label):
    d = next(x for x in ui_sweep.DEVICES if x[0] == label)
    ui_sweep.set_device(d[1], d[2], d[3], "Client")
    time.sleep(1.5)


def film(on):
    """Studio's own recorder; off: the clip"""
    import re
    v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": on, "datamodel_type": "Client"}))
    return pathlib.Path(v.group(1).replace("\\\\", "\\")) if v else None


def pets(name, given, seconds):
    studio_win.run("wake")
    film(True)
    studio.run("local S = game:GetService('ServerStorage') " + " ".join(f"S:SetAttribute('TestPet', '{x}') task.wait()" for x in given) + f" task.wait({seconds}) return 1", "Server")
    clip = film(False)
    if not clip:
        return print(name, "no film")
    f = OUT / f"{name}.mp4"
    f.write_bytes(clip.read_bytes())
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(f), "-vf", "fps=8,scale=480:-1,tile=6x7", "-frames:v", "1", str(OUT / f"{name}_sheet.jpg")])
    print(name, f.stat().st_size, flush=True)


def main():
    if studio.playing():
        raise SystemExit("Studio is in Play: somebody is testing, try later")
    OUT.mkdir(parents=True, exist_ok=True)
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
        for _ in range(40):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1.5)
        time.sleep(5)
        studio.run(SP + "p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        # 21 minutes in: the 2x Training gift is ready, and the client asks for it as the window does
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestSessionSeconds', 1270) task.wait(0.6) return 1", "Server")
        print(studio.run(CLAIM, "Client")[-60:])
        for label in DEVS:
            device(label)
            print(label, studio.run(ISLAND, "Client")[-420:], flush=True)
            shot(f"{label}_hud")
            pets(f"{label}_one", ["SkyChick:Normal"], 5)
            pets(f"{label}_three", ["BalloonPiglet:Massive", "GoldenRobin:Normal:Golden", "CloudPuppy:Normal"], 6)
            shot(f"{label}_after")
        print(studio.run(SPOT, "Client")[-40:])
        time.sleep(2.5)
        studio.run(LP + "p:SetAttribute('QATrain', 'auto') return 1", "Client")
        for label in reversed(DEVS):
            device(label)
            time.sleep(3)
            print(label, "training", studio.run(ISLAND, "Client")[-420:], flush=True)
            shot(f"{label}_training")
        print("LOG", studio.run("local out = {} for _, e in game:GetService('LogService'):GetLogHistory() do if e.messageType == Enum.MessageType.MessageError "
                                "or e.messageType == Enum.MessageType.MessageWarning then table.insert(out, string.sub(e.message, 1, 260)) end end "
                                "return #out .. ' warnings and errors\\n' .. table.concat(out, '\\n', math.max(1, #out - 20))", "Client")[-3500:])
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        studio.run("local S = game:GetService('ServerStorage') for _, a in { 'TestOldSave', 'TestSessionSeconds', 'TestPet' } do S:SetAttribute(a, nil) end return 1", "Edit")


if __name__ == "__main__":
    main()
