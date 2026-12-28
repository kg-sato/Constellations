"""Coordinator only (one Play, about two minutes; starts and stops it). Is the section his wings reach whole before he sees it? (owner, 2026-12-27: "your
going so fast the map begins to load slowly so theres a moment where everything is blank"; Systems/SectionAhead, Flight/SectionReady, Flight/WarpLaunch)
A player of section 14 joins anew: how many pieces of every section are on his device, second by second, while he stands in the hub; then he launches,
and what is there in the frame in which the clouds begin to open; then a launch with little power, to a section nobody had loaded.
    python tools/studio_lock.py main -- python tools/ahead_probe.py"""
import json, re, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win, frost_e2e as F, warp_ship_e2e as S, workshop_e2e as W  # noqa: E402

LP = W.LP
PIECES = LP + """
local out = {}
for _, f in workspace.SkyCorridor.FloatingDecor:GetChildren() do table.insert(out, f.Name:sub(6) .. '=' .. #f:GetChildren() .. '/' .. tostring(f:GetAttribute('Pieces'))) end
table.sort(out, function(a, b) return tonumber(a:match('^%d+')) < tonumber(b:match('^%d+')) end)
return 'PIECES ' .. table.concat(out, ' ')"""
WATCH = LP + """
local CC = require(p.PlayerScripts.UI.CloudCover) local SR = require(p.PlayerScripts.Flight.SectionReady)
local Z = require(game:GetService('ReplicatedStorage').Config.ZonesConfig) local CM = require(game:GetService('ReplicatedStorage').Shared.CorridorMath)
local shut, t0, was = nil, os.clock(), false
if _G.QAAhead then _G.QAAhead:Disconnect() end
_G.QAAhead = game:GetService('RunService').RenderStepped:Connect(function()
	local on = CC.Covered()
	if on and not was then shut = os.clock() end
	if was and not on and p:GetAttribute('ActiveState') == 'Flying' then
		local s = CM.toCorridor(p.Character.HumanoidRootPart.Position)
		local z = Z.ZoneAt(s)
		local function n(q) local f = workspace.SkyCorridor.FloatingDecor:FindFirstChild('Zone_' .. q) return q .. ':' .. (f and #f:GetChildren() .. '/' .. tostring(f:GetAttribute('Pieces')) or '-') .. (SR.Is(q) and ' ready' or ' NOT READY') end
		p:SetAttribute('QAAhead', string.format('clouds %.2f s, he is at %d; %s; %s', os.clock() - shut, s, n(z), n(math.min(z + 1, 16))))
	end
	was = on
end)
return 'WATCH'"""


def run(code, where="Client"):
    return (studio.run(code, where).strip().splitlines() or [""])[-1]


W.LOCK.mkdir()
try:
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(S.SAVE))}) return 1", "Edit")
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    t0 = time.time()
    for _ in range(4):
        try:
            print(f"{time.time() - t0:5.1f} s", run(PIECES))
        except Exception as e:  # noqa: BLE001  the client is not there yet
            print("...", str(e)[:60])
        time.sleep(1)
    studio_win.run("wake")
    print(run(WATCH))
    for _ in range(5):
        W.idle()
    F.OUT = S.OUT = studio.ROOT / "qa" / "ahead"
    F.OUT.mkdir(parents=True, exist_ok=True)
    for name, launch in (("best", None), ("low", "RS.Remotes.LaunchRequest:FireServer(0.45, 'Perfect') return 1")):  # a real click; then less power, asked for directly
        F.client("p:SetAttribute('QAAhead', nil) p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) return 1")
        time.sleep(2.2)
        print(name, F.client(launch) if launch else F.press(".launch ")[:60])
        F.wait("p:GetAttribute('ActiveState') == 'Flying'", 8)
        t1 = time.time()
        for k in range(22):
            F.shot(f"{name}_{k:02d}_{time.time() - t1:.1f}")
            if time.time() - t1 > 11:
                break
        print(name, run(LP + "return tostring(p:GetAttribute('QAAhead'))"))
        F.wait("p:GetAttribute('ActiveState') ~= 'Flying'", 60)
        F.client("p:SetAttribute('AutoTest', '1:Perfect') return 1")  # picks the pet and goes home
        F.client("local t = os.clock() while os.clock() - t < 70 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end p:SetAttribute('AutoTest', nil) return 1")
        any(W.idle() for _ in range(4))
    print("errors", json.dumps(W.errors())[:600])
finally:
    studio.call("start_stop_play", {"is_start": False})
    time.sleep(2)
    W.clear_seed()
    W.LOCK.rmdir()
