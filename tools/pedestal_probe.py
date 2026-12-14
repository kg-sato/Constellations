"""Coordinator only, Studio in Edit: grant test pets in Play, then print what each pedestal of the player's plot holds and
shows, and photograph the plot (qa/pedestals). Expected: the widest pet in the 20-stud bay, no equipped pet placed.
  python tools/pedestal_probe.py [Species:Size[:Mutation] ...]      the last one granted is the equipped pet"""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "pedestals"
PETS = sys.argv[1:] or ["NebulaDragon:Normal", "SkyChick:Colossal:Golden", "CosmicLion:Giant:Rainbow", "StormDragon:Colossal", "SkyChick:Normal"]
LP = "local p = game:GetService('Players').LocalPlayer "
READ = LP + """
local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
local out = { 'equipped ' .. tostring(p:GetAttribute('EquippedPetSpecies')) }
for k = 1, 10 do
	local d = plot['Pedestal_' .. k]
	local sign = d:FindFirstChild('Sign')
	local tags = sign and sign:FindFirstChild('Tags', true)
	table.insert(out, string.format('%d bay %s %s %s %s +%s/s top %s sign %.1f tags [%s] %s', k, tostring(d:GetAttribute('Bay')), d:GetAttribute('Unlocked') and 'open' or 'locked',
		tostring(d:GetAttribute('PetSpecies')), tostring(d:GetAttribute('PetSize')), tostring(d:GetAttribute('IncomePerSec')), tostring(d:GetAttribute('ShownTop')), sign and sign.StudsOffset.Y or 0,
		tags and tags.Visible and tags.Text or '', sign and sign.Enabled and 'on' or 'off'))
end
return table.concat(out, '\\n')"""
CAM = LP + """
local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex'))
p.Character:PivotTo(f * CFrame.new(-34, 6, -30))
local cam = workspace.CurrentCamera
task.spawn(function() -- held for the capture: the hub camera takes over again after a teleport
	local t = os.clock()
	while os.clock() - t < 7 do
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = CFrame.lookAt(f * Vector3.new(%s), f * Vector3.new(%s))
		task.wait()
	end
	cam.CameraType = Enum.CameraType.Custom
end)
task.wait(1.2) return 1"""

OUT.mkdir(parents=True, exist_ok=True)
studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") task.wait(1) return 1')  # a sweep may leave a phone
studio.call("start_stop_play", {"is_start": True})
try:
    for _ in range(30):
        if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(4)
    studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -20)) return 1", "Server")
    for pet in PETS:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestPet', '{pet}') return 1", "Server")
        time.sleep(0.8)
    time.sleep(2)
    for name, cam, look in (("front", "0, 13, -27", "0, 6, 6"), ("side", "20, 9, -14", "-3, 6, 8")):
        studio.run(CAM % (cam, look), "Client")
        os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
        studio.call("screen_capture", {"capture_id": name})
    print(studio.run(READ, "Client").strip())
    s0 = studio.run(LP + "return tostring(p:GetAttribute('Stardust'))", "Client").strip().splitlines()[-1]
    time.sleep(6)
    print("stardust", s0, "->", studio.run(LP + "return tostring(p:GetAttribute('Stardust'))", "Client").strip().splitlines()[-1])
    con = studio.call("get_console_output", {})
    print("errors", [x[:200] for x in con.splitlines() if "rror" in x and "TeamCreate" not in x][:6])
finally:
    studio.call("start_stop_play", {"is_start": False})
