"""Coordinator only (starts and stops Play): fill the pet bag to its 50-pet cap through the Studio-only TestPet seam (all 24
species, mixed sizes and variants), then open the Pets screen on each device shape and measure how long the grid takes
to draw every picture, the client frame time before and while it is open, PerfStats and the UI probe; one capture each.
    python tools/fullbag_probe.py [device labels ...]   (default phone_20x9 pc_16x9; writes qa/state_probes/fullbag)"""
import sys, time, os, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep
WANT = sys.argv[1:] or ["phone_20x9", "pc_16x9"]
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "state_probes" / "fullbag"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
GRANT = """local SS = game:GetService('ServerStorage')
local PC = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
local ids = {}
for _, d in PC.List do table.insert(ids, d.Id) end
local sizes, muts = { 'Normal', 'Giant', 'Colossal' }, { '', '', ':Golden', ':Rainbow', ':Cosmic' }
local p = game:GetService('Players'):GetPlayers()[1]
for i = 1, 60 do
  SS:SetAttribute('TestPet', '') task.wait(0.05)
  SS:SetAttribute('TestPet', ids[(i - 1) % #ids + 1] .. ':' .. sizes[(i - 1) % 3 + 1] .. muts[(i - 1) % 5 + 1]) task.wait(0.1)
end
SS:SetAttribute('TestPet', '')
task.wait(1)
return 'GRANTED pets=' .. tostring(p:GetAttribute('PetCount')) .. ' cap=' .. tostring(p:GetAttribute('BagCapacity'))"""
# frame time over a window, then open Pets and time the grid pictures; all inside one client call
MEASURE = LP + """
local RS = game:GetService('RunService')
local first = {}
local function frames(sec)
  local n, sum, worst, t0 = 0, 0, 0, os.clock()
  local c = RS.Heartbeat:Connect(function(dt) n += 1 sum += dt worst = math.max(worst, dt)
    if #first < 10 then table.insert(first, math.floor(dt * 1000)) end end)
  task.wait(sec) c:Disconnect()
  return math.floor(sum / math.max(n, 1) * 10000) / 10, math.floor(worst * 10000) / 10
end
local idleAvg, idleWorst = frames(2)
table.clear(first)
local t0 = os.clock()
p:SetAttribute('QAOpenScreen', 'Pets')
local tiles, drawn, inPen = 0, 0, 0
local openAvg, openWorst
local done = false
task.spawn(function() openAvg, openWorst = frames(3) done = true end)
local tDrawn
while os.clock() - t0 < 8 do
  -- the grid makes tiles only near its view (PetsScreen fill), so: every placed pet has its tile in the pen row, the grid has
  -- some, and all of them are drawn in two looks a quarter second apart
  local before = tiles + inPen
  tiles, drawn, inPen = 0, 0, 0
  for _, v in p.PlayerGui:GetDescendants() do
    if v:IsA('ViewportFrame') and v.Name == 'View' and v.Parent and v.Parent.Name == 'Inner' then
      if v:FindFirstAncestor('PenRow') then inPen += 1 else tiles += 1 end
      if #v:GetChildren() > 0 or not v.Visible then drawn += 1 end -- (hidden: Pets/PetPicture shows it)
    end
  end
  if tiles > 0 and drawn == tiles + inPen and drawn == before then tDrawn = os.clock() - t0 break end
  task.wait(0.25)
end
while not done do task.wait(0.1) end
local firstFrames = table.concat(first, ',')
local held = frames(2)
return 'BAG ' .. game:GetService('HttpService'):JSONEncode({ firstMs = firstFrames, tiles = tiles, inPen = inPen, drawn = drawn,
  drawnSec = tDrawn and math.floor(tDrawn * 100) / 100, idleAvgMs = idleAvg, idleWorstMs = idleWorst, openAvgMs = openAvg,
  openWorstMs = openWorst, heldAvgMs = held, perfAvg = p:GetAttribute('PerfClientAvgMs'), perfP95 = p:GetAttribute('PerfClientP95Ms'),
  perfMax = p:GetAttribute('PerfClientMaxMs'), pets = p:GetAttribute('PetCount') })"""
rep = {}
print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    # baseline: the same open with an empty bag (the frame cost of the menu itself)
    for _ in range(2):
        out = studio.run(MEASURE, "Client")
        studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(1)
        rep.setdefault("empty", []).append(json.loads(out.split("BAG ", 1)[1].strip().splitlines()[0]) if "BAG " in out else out[-200:])
        print("empty", json.dumps(rep["empty"][-1]), flush=True)
    print(studio.run(GRANT, "Server").strip().splitlines()[-1], flush=True)
    time.sleep(2)
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in WANT:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(2)
        out = studio.run(MEASURE, "Client")
        m = json.loads(out.split("BAG ", 1)[1].strip().splitlines()[0]) if "BAG " in out else {"raw": out[-300:]}
        pr = studio.run(ui_sweep.PROBE, "Client")
        j = json.loads(pr.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in pr else {"raw": pr[-200:]}
        os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_pets.png")
        studio.call("screen_capture", {"capture_id": f"{label}_fullbag"})
        studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(1)
        rep[label] = {**m, "counts": j.get("counts", j.get("raw"))}
        print(label, json.dumps(rep[label]), flush=True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
