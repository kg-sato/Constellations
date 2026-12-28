"""What a hub full of pets costs a client (starts and stops Play): the pens themselves are filled, 80 pets being the most they hold (8 plots x 10), and
the pets live there as in the game: they walk, make their moves, wear their auras. Measured from above, where all pens are in the picture, and from the
gate of a full pen. The player's own pen stays as his save has it (empty), so 80 asks for 80 and shows 70.
    python tools/studio_lock.py <name> -- python tools/pets_perf.py [count ...] [Id ...] [bare]     counts: default 0 40 80; bare = each count a second time without the
                                                                                              constant effects and the marks of rarity; Ids: only these species, else all with
                                                                                              a new model
Prints and writes qa/pets_v5/perf.json: frames a second (Studio stops at 60), the CPU's and the GPU's ms a frame, the game's own script ms a frame (mean,
95 %, and the mean of its quietest second: least, to compare two versions while the PC is busy), triangles, draw calls, memory. A picture of each view: qa/pets_v5/perf_<count>_<view>.jpg"""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "pets_v5"
COUNTS = [int(a) for a in sys.argv[1:] if a.isdigit()] or [0, 40, 80]
IDS = [a for a in sys.argv[1:] if not a.isdigit() and a != "bare"]
LP = "local p = game:GetService('Players').LocalPlayer "
FILL = """local P, H = require(game.ReplicatedStorage.Config.PetsConfig), game:GetService('HttpService')
local only, list = H:JSONDecode('%s'), {}
for _, d in P.List do local m = game.ReplicatedStorage.Assets.Pets:FindFirstChild(d.Id)
	if m and (if #only > 0 then table.find(only, d.Id) else m:GetAttribute('GameHeight')) then table.insert(list, d) end end
local n = 0
for k = 1, 10 do for pl = 1, 8 do
	local ped, d = workspace.Plots['Plot_' .. pl]['Pedestal_' .. k], nil
	if n < %d then d = list[n %% #list + 1] n += 1 end
	ped:SetAttribute('Unlocked', true) ped:SetAttribute('PetScale', 1) ped:SetAttribute('PetSize', 'Normal') ped:SetAttribute('PetMut', 'None')
	ped:SetAttribute('PetRarity', if d then d.Rarity else 'Common') ped:SetAttribute('PetSpecies', if d then d.Id else '')
end end
return 'FILLED ' .. n .. ' of ' .. #list .. ' kinds'"""
VIEW = LP + """local W = require(game.ReplicatedStorage.Config.WorldConfig) local mid, far = Vector3.zero, 0
for i = 1, 8 do mid += W.PlotCFrame(i).Position / 8 end for i = 1, 8 do far = math.max(far, (W.PlotCFrame(i).Position - mid).Magnitude) end
local f = W.PlotCFrame((p:GetAttribute('AssignedPlotIndex') or 1) %% 8 + 1) --[[ the pen next to his: the server writes his own from the save ]]
local at = if '%s' == 'above' then CFrame.lookAt(mid + Vector3.new(0, 0.9 * far, 1.5 * far), mid) else CFrame.lookAt(f * Vector3.new(0, 9, -34), f * Vector3.new(0, 3, 4))
p.Character:PivotTo(f * CFrame.new(-14, 5, -30))
game:GetService('RunService'):BindToRenderStep('QAPerf', 3000, function() local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 70 c.CFrame = at end) return 1"""
READ = LP + """local Stats, RunService = game:GetService('Stats'), game:GetService('RunService')
local function g(k) local ok, v = pcall(function() return Stats[k] end) return if ok then v else -1 end
local n, t0, cpu, gpu, avg, p95, s, least = 0, os.clock(), 0, 0, 0, 0, 0, 1e9
while os.clock() - t0 < 8 do RunService.RenderStepped:Wait() n += 1 cpu += g('RenderCPUFrameTime') gpu += g('RenderGPUFrameTime')
	if n % 60 == 0 then avg += p:GetAttribute('PerfClientAvgMs') or 0 least = math.min(least, p:GetAttribute('PerfClientAvgMs') or 1e9) p95 = math.max(p95, p:GetAttribute('PerfClientP95Ms') or 0) s += 1 end end
local models = 0 for _, m in workspace.PetVisuals.Pedestals:GetChildren() do models += 1 end
return game:GetService('HttpService'):JSONEncode({ pets = models, fps = n // 8, cpu_ms = 1000 * cpu / n, gpu_ms = 1000 * gpu / n, script_ms = avg / math.max(1, s), script_least = least, script_p95 = p95,
	tris = g('SceneTriangleCount'), draws = g('SceneDrawcallCount'), mem_mb = math.floor(Stats:GetTotalMemoryUsageMb()) })"""


def cli(code):
    return studio.run(code, "Client").strip()


def main():
    out = {}
    save = {"WingPower": 42000, "WingTier": 3, "EquippedWingTier": 3, "TotalFlights": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 6}
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1")
        studio.call("start_stop_play", {"is_start": True})
        for _ in range(60):
            if cli(LP + "return tostring(p:GetAttribute('DataLoaded') and p:GetAttribute('ActiveState') == 'Hub')").endswith("true"):
                break
            time.sleep(1)
        time.sleep(6)
        for n, bare in [(n, b) for n in COUNTS for b in ((False, True) if "bare" in sys.argv and n else (False,))]:
            studio.run("workspace:SetAttribute('QANoAura', %s) return 1" % str(bare).lower(), "Server")
            if bare:                            # the same pets come again
                studio.run(FILL % (json.dumps(IDS), 0), "Server")
                time.sleep(3)
            print(studio.run(FILL % (json.dumps(IDS), n), "Server").strip().splitlines()[-1], "without effects" if bare else "", flush=True)
            time.sleep(8 + n / 10)              # one model a frame, and their meshes load
            for view in ("above", "gate"):
                cli(VIEW % view)
                time.sleep(4)
                row = out[f"{n} {view}{' bare' * bare}"] = {k: round(v, 2) for k, v in json.loads(cli(READ).splitlines()[-1]).items()}
                print(n, view, "bare" if bare else "", row, flush=True)
                png = OUT / f"perf_{n}_{view}{'_bare' * bare}.png"
                os.environ["STUDIO_SHOT"] = str(png)
                studio.call("screen_capture", {"capture_id": png.stem, "datamodel_type": "Client"})
                if png.exists():
                    Image.open(png).convert("RGB").save(png.with_suffix(".jpg"), quality=88)
                    png.unlink()
        cli("game:GetService('RunService'):UnbindFromRenderStep('QAPerf') return 1")
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1")
    (OUT / "perf.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
