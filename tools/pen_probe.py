"""Coordinator only, Studio in Edit: fill every pen in Play (attributes only, no game data), then for N seconds sample
where the pen pets are, and photograph the pen next to the player's (qa/d10_pens).
  python tools/pen_probe.py [seconds=30] [cost] [sizes]        cost = also print the script cost with all pens full (as hub_cost.py)
                                                               sizes = pets of all nine sizes in every pen, not Normal ones
Pass: nobody through a fence or the banner, no two ground pets inside each other for over a second, no bad numbers,
10 nests a plot, no glow rings."""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from flight_feel_lib import LP, ready  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "d10_pens"
SECONDS = next((int(a) for a in sys.argv[1:] if a.isdigit()), 30)
FILL = """
local P = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
local i, sizes = 0, {}
for id in P.Sizes do table.insert(sizes, id) end
table.sort(sizes, function(a, b) return P.Sizes[a].Rank < P.Sizes[b].Rank end)
for pl = 1, 8 do
	for k = 1, 10 do
		local d = workspace.Plots['Plot_' .. pl]['Pedestal_' .. k]
		local def = P.List[i % #P.List + 1]
		local size = if SIZES then sizes[i * 4 % #sizes + 1] else 'Normal'
		i += 1
		d:SetAttribute('Unlocked', true) d:SetAttribute('PetScale', P.Sizes[size].Scale) d:SetAttribute('PetSize', size) d:SetAttribute('PetMut', 'None')
		d:SetAttribute('PetRarity', def.Rarity) d:SetAttribute('IncomePerSec', 5) d:SetAttribute('PetSpecies', def.Id)
	end
end
return i"""
COUNT = """
local rings, nests = 0, 0
for _, d in workspace.Plots:GetDescendants() do
	if string.find(d.Name, '^GlowRing_') then rings += 1 elseif string.find(d.Name, '^PedestalVisual_') then nests += 1 end
end
return rings .. ' rings, ' .. nests .. ' nests'"""
SAMPLE = LP + """
local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local C = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
local folder = workspace.PetVisuals.Pedestals
local mine = p:GetAttribute('AssignedPlotIndex') %% 8 + 1 -- the server empties the player's own pen again
local f = W.PlotCFrame(mine)
local bad, worst, n, far, close, moved, last = {}, 0, 0, 0, {}, 0, {}
local t0 = os.clock()
while os.clock() - t0 < %d do
	local here = {}
	for _, m in folder:GetChildren() do
		if m:IsA('Model') and m.PrimaryPart then
			local at = m.PrimaryPart.Position
			local best, bd = 1, math.huge
			for i = 1, 8 do local d = (W.Plots[i].Center - at) * Vector3.new(1, 0, 1) if d.Magnitude < bd then best, bd = i, d.Magnitude end end
			local q = W.PlotCFrame(best):PointToObjectSpace(at)
			n += 1
			if q.X ~= q.X or math.abs(q.X) > 19.5 or math.abs(q.Z) > 19.5 then bad[m.Name .. ' out ' .. tostring(q)] = true end
			if q.Z > 16 and math.abs(q.X) < 7 then bad[m.Name .. ' in banner ' .. tostring(q)] = true end
			if best == mine then
				table.insert(here, { m, q, (C.Footprint[m.Name] or 4) * m:GetScale() / 2 })
				if last[m] then moved += (q - last[m]).Magnitude end
				last[m] = q
			end
		end
	end
	for i, a in here do for j = i + 1, #here do
		local b = here[j]
		if a[2].Y < 3.2 and b[2].Y < 3.2 then
			local key = a[1].Name .. '+' .. b[1].Name
			local d = ((a[2] - b[2]) * Vector3.new(1, 0, 1)).Magnitude
			close[key] = if d < 0.5 * (a[3] + b[3]) then (close[key] or 0) + 0.5 else 0
			if close[key] > 1 then bad['overlap ' .. key] = true end
		end
	end end
	task.wait(0.5)
end
local out = {}
for k in bad do table.insert(out, k) end
return string.format('samples %%d, that pen walked %%.0f studs, faults %%d: %%s', n, moved, #out, table.concat(out, ' | '))"""
CAM = LP + """
local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') %% 8 + 1)
p.Character:PivotTo(f * CFrame.new(-3, 6, -32))
local cam = workspace.CurrentCamera
task.spawn(function()
	local t = os.clock()
	while os.clock() - t < 14 do
		cam.CameraType = Enum.CameraType.Scriptable
		cam.CFrame = CFrame.lookAt(f * Vector3.new(%s), f * Vector3.new(%s))
		task.wait()
	end
	cam.CameraType = Enum.CameraType.Custom
end)
task.wait(1.2) return 1"""

OUT.mkdir(parents=True, exist_ok=True)
studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") task.wait(1) return 1')
studio.call("start_stop_play", {"is_start": True})
try:
    ready()
    time.sleep(4)
    studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -20)) return 1", "Server")
    print("filled", studio.run(FILL.replace("SIZES", "true" if "sizes" in sys.argv else "false"), "Server").strip().splitlines()[-1], "|", studio.run(COUNT, "Server").strip().splitlines()[-1])
    time.sleep(4)
    for name, cam, look in (("front", "0, 15, -34", "0, 3, 0"), ("inside", "12, 7, -18", "-3, 3.5, 2")):
        studio.run(CAM % (cam, look), "Client")
        for i in range(3):
            os.environ["STUDIO_SHOT"] = str(OUT / f"{name}{i}.png")
            studio.call("screen_capture", {"capture_id": f"{name}{i}"})
            time.sleep(0.6)
    print(studio.run(SAMPLE % SECONDS, "Client").strip().splitlines()[-1])
    if "cost" in sys.argv:
        read = ("local r = {} for _, k in {'AvgMs', 'P95Ms', 'MaxMs'} do r[#r + 1] = tostring(p:GetAttribute('PerfClient' .. k)) end "
                "return table.concat(r, ' ') .. ' | ' .. tostring(p:GetAttribute('PerfClientTop'))")
        for _ in range(8):
            time.sleep(1)
            print("client ms", studio.run(LP + read, "Client").strip().splitlines()[-1])
    con = studio.call("get_console_output", {})
    print("errors", sorted({x[:220] for x in con.splitlines() if "rror" in x or "attempt" in x} - {x[:220] for x in con.splitlines() if "TeamCreate" in x})[:6])
finally:
    studio.call("start_stop_play", {"is_start": False})
