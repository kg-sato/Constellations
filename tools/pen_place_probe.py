"""Coordinator only (starts and stops Play; Studio must be in Edit): Day 20 pens without equipping. Grants 10 test pets (the
first ones fill the free pen spaces, the rest go to the bag), sends PlaceBest from the client, checks the pen then holds
the best earners and photographs the Pets screen on each device and the pen from above.
    python tools/pen_place_probe.py [device labels ...]   (default pc_16x9 phone_20x9; writes qa/pen_place)"""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

WANT = sys.argv[1:] or ["pc_16x9", "phone_20x9"]
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "pen_place"
OUT.mkdir(parents=True, exist_ok=True)
PETS = ["SkyChick:Normal", "SkyChick:Normal:Golden", "PrismFox:Giant", "StormDragon:Normal:Rainbow", "ThunderOwl:Colossal",
        "SkyChick:Giant:Diamond", "RainbowPegasus:Normal:Cosmic", "SparkWolf:Normal", "LightningGriffin:Colossal:Golden", "BalloonPiglet:Giant:Ruby"]
LP = "local p = game:GetService('Players').LocalPlayer "
GRANT = """local SS = game:GetService('ServerStorage')
for _, id in game:GetService('HttpService'):JSONDecode('%s') do
  SS:SetAttribute('TestPet', '') task.wait(0.05)
  SS:SetAttribute('TestPet', id) task.wait(0.15)
end
SS:SetAttribute('TestPet', '')
return 'GRANTED'"""
# the pen as the server shows it (pedestal attributes) against the best earners of PETS by LuckMath, as the server sorts
READ = LP + """
local LM = require(game:GetService('ReplicatedStorage').Shared.LuckMath)
local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
local open, pen = 0, {}
for k = 1, 10 do
  local d = plot:FindFirstChild('Pedestal_' .. k)
  if d and d:GetAttribute('Unlocked') ~= false then
    open += 1
    if (d:GetAttribute('PetSpecies') or '') ~= '' then
      table.insert(pen, d:GetAttribute('PetSpecies') .. ':' .. tostring(d:GetAttribute('PetSize')) .. ':' .. tostring(d:GetAttribute('PetMut')))
    end
  end
end
local list = {}
for _, id in game:GetService('HttpService'):JSONDecode('%s') do
  local a = string.split(id, ':')
  local pet = { SpeciesId = a[1], SizeTier = a[2], MutMod = a[3] or 'None' }
  table.insert(list, { inc = LM.PedestalIncome(pet, 0, 0), sp = a[1] .. ':' .. a[2] .. ':' .. (a[3] or 'None') })
end
table.sort(list, function(x, y) return x.inc > y.inc end)
local want = {}
for k = 1, math.min(open, #list) do want[k] = list[k].sp end
table.sort(pen) table.sort(want)
return 'PEN ' .. game:GetService('HttpService'):JSONEncode({ open = open, pen = pen, best = want, bestInPen = table.concat(pen, ',') == table.concat(want, ','),
  pets = p:GetAttribute('PetCount') })"""


def jline(out, tag):
    return json.loads(out.split(tag, 1)[1].strip().splitlines()[0]) if tag in out else {"raw": out[-300:]}


if studio.playing():
    sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
rep = {}
print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    # a new save flies the intro and gets its first rescue: wait until it is back in the hub with no rescue on screen
    for _ in range(60):
        if studio.run(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    print(studio.run(GRANT % json.dumps(PETS), "Server").strip().splitlines()[-1], flush=True)
    time.sleep(1.5)
    rep["before"] = jline(studio.run(READ % json.dumps(PETS), "Client"), "PEN ")
    print("before", rep["before"], flush=True)
    studio.run("require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('PlaceBest') return 1", "Client")
    time.sleep(1.5)
    rep["after"] = jline(studio.run(READ % json.dumps(PETS), "Client"), "PEN ")
    print("after", rep["after"], flush=True)
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in WANT:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.5)
        studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Pets') return 1", "Client")
        time.sleep(2.5)
        studio.run(LP + "p:SetAttribute('QAPetSelect', '') p:SetAttribute('QAPetSelect', '*') return 1", "Client")
        time.sleep(1.5)
        os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_pets.png")
        studio.call("screen_capture", {"capture_id": f"{label}_pets", "datamodel_type": "Client"})
        pr = studio.run(ui_sweep.PROBE, "Client")
        rep[label] = jline(pr, "UIPROBE ").get("counts", pr[-200:])
        print(label, json.dumps(rep[label]), flush=True)
        # the grid with nothing picked (on a phone the picked pet's card covers it)
        studio.run(LP + "p:SetAttribute('QAPetSelect', '') return 1", "Client")
        time.sleep(1)
        os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_pets_grid.png")
        studio.call("screen_capture", {"capture_id": f"{label}_pets_grid", "datamodel_type": "Client"})
        studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(1.5)
        # the HUD with the boost pill at the top centre
        os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_hud.png")
        studio.call("screen_capture", {"capture_id": f"{label}_hud", "datamodel_type": "Client"})
    # the pen from above: no nests, pets free inside the fence
    studio.run(LP + """local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
local cam = workspace.CurrentCamera cam.CameraType = Enum.CameraType.Scriptable
local c = plot.PrimaryPart.Position cam.CFrame = CFrame.lookAt(c + Vector3.new(0, 34, -30), c) return 1""", "Client")
    time.sleep(3)
    os.environ["STUDIO_SHOT"] = str(OUT / "pen_top.png")
    studio.call("screen_capture", {"capture_id": "pen_top", "datamodel_type": "Client"})
    rep["nests"] = studio.run(LP + """local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
local n = 0 for _, d in plot:GetChildren() do if string.find(d.Name, '^PedestalVisual_') then n += 1 end end return 'NESTS ' .. n""", "Client").strip()[-12:]
    print(rep["nests"], flush=True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
