"""One Play, about two minutes; starts and stops it. Is the map whole in front of a very fast player? (owner, 2026-12-28: "if your speed becomes fast enough the
map doesnt load in time"). A player with the fastest wings who has seen only the first section joins, launches as soon as he can, and flies through all sections
without the skip: for every section, how much of it is on his device when he can first see it (LOOK studs before) and when he enters it. Then the same once more.
    python tools/studio_lock.py main -- python tools/fast_probe.py [wait seconds in the hub] [tier]"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win, frost_e2e as F, warp_ship_e2e as S, workshop_e2e as W  # noqa: E402

LP = W.LP
STAY, TIER = float(sys.argv[1]) if len(sys.argv) > 1 else 0, int(sys.argv[2]) if len(sys.argv) > 2 else 16
WATCH = LP + """
local SR = require(p.PlayerScripts.Flight.SectionReady)
local RS = game:GetService('ReplicatedStorage') local Z = require(RS.Config.ZonesConfig) local CM = require(RS.Shared.CorridorMath)
local LOOK = 900
if _G.QAFast then _G.QAFast:Disconnect() end
local rows, t0, lastS, worst, frames, slow = {}, nil, 0, 0, 0, 0
_G.QAFastRows = rows
local function have(q)
	local f = workspace.SkyCorridor.FloatingDecor:FindFirstChild('Zone_' .. q)
	local n, all = f and #f:GetChildren() or 0, f and f:GetAttribute('Pieces') or -1
	return string.format('%d/%d%s', n, all, SR.Is(q) and '' or '*')
end
_G.QAFast = game:GetService('RunService').RenderStepped:Connect(function(dt)
	if p:GetAttribute('ActiveState') ~= 'Flying' then return end
	t0 = t0 or os.clock()
	local s = CM.toCorridor(p.Character.HumanoidRootPart.Position)
	frames += 1 if dt > 0.034 then slow += 1 end worst = math.max(worst, dt)
	for i, z in Z.List do
		local r = rows[i] or {} rows[i] = r
		if not r.see and s > z.StartS - LOOK then r.see = have(i) r.t = os.clock() - t0 end
		if not r.enter and s > z.StartS then r.enter = have(i) r.v = (s - lastS) / dt end
		if (r.see or r.enter) and not r.whole and SR.Is(i) then r.whole = os.clock() - t0 end
		if r.enter and not r.out and s > z.EndS then r.out = os.clock() - t0 end
	end
	lastS = s
	p:SetAttribute('QAFast', string.format('%d frames, %d over 34 ms, worst %.0f ms', frames, slow, worst * 1000))
end)
return 'WATCH'"""
ROWS = LP + """
local o = {} for i, r in _G.QAFastRows do table.insert(o, string.format('%d: seen %s at %.1f s, entered %s at %.0f/s, whole %s, left %s', i, r.see or '-', r.t or -1, r.enter or '-', r.v or 0, r.whole and string.format('%.1f s', r.whole) or 'NEVER', r.out and string.format('%.1f s', r.out) or '-')) end
return table.concat(o, ' ## ') .. ' ## ' .. tostring(p:GetAttribute('QAFast')) .. string.format(' ## memory %.0f MB, meshes %.0f, textures %.0f', game:GetService('Stats'):GetTotalMemoryUsageMb(), game:GetService('Stats'):GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsMeshParts), game:GetService('Stats'):GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture))"""


def run(code, where="Client"):
    return (studio.run(code, where).strip().splitlines() or [""])[-1]


SAVE = dict(S.SAVE, WingTier=TIER, EquippedWingTier=TIER, BestZone=1, SeenZone=1, ClaimedMilestones={"1": True})
W.LOCK.mkdir()
try:
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    t0 = time.time()
    studio_win.run("wake")
    F.wait("p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub'", 30)
    print(f"in the hub after {time.time() - t0:.1f} s")
    F.OUT = S.OUT = studio.ROOT / "qa" / "fast"
    F.OUT.mkdir(parents=True, exist_ok=True)
    time.sleep(STAY)
    for name in ("first", "second"):
        print(run(WATCH))
        print(name, F.client("p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) task.wait(0.4) RS.Remotes.LaunchRequest:FireServer(1, 'Perfect') return 1"))
        F.wait("p:GetAttribute('ActiveState') == 'Flying'", 8)
        t1 = time.time()
        for k in range(60):
            F.shot(f"{name}_{k:02d}_{time.time() - t1:.1f}")
            if time.time() - t1 > 24:
                break
        print(run(ROWS).replace(" ## ", "\n  "))
        F.wait("p:GetAttribute('ActiveState') ~= 'Flying'", 60)
        F.client("p:SetAttribute('AutoTest', '1:Perfect') local t = os.clock() while os.clock() - t < 70 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end p:SetAttribute('AutoTest', nil) return 1")
        any(W.idle() for _ in range(4))
    print("errors", json.dumps(W.errors())[:600])
finally:
    studio.call("start_stop_play", {"is_start": False})
    time.sleep(2)
    W.clear_seed()
    W.LOCK.rmdir()
