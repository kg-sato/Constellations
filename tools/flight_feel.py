"""Coordinator only (starts and stops Play). Day 10 feel checks of a flight, read from the live character every frame:
the stamina bar beside the character, the three-axis tilt, and each wing tier's beat.
    python tools/flight_feel.py beats [tier ...]     wing beat per tier: travel, downstroke share, beats a second
    python tools/flight_feel.py tilt                 hard left / straight / right, then climb / dive (tier 6 wings)
    python tools/flight_feel.py calm                 Reduced Motion on: no wing beat and no tilt while steering hard
    python tools/flight_feel.py bar [device ...]     bar place on pc_16x9, ipad_4x3 and phone_20x9 at tiers 1 and 6
Prints one PASS / FAIL line per rule; captures go to qa/d10/feel."""
import json, os, pathlib, re, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E401
from flight_feel_lib import LP, M1, ready, wing  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "d10" / "feel"
OUT.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else "beats"
ARGS = sys.argv[2:]
SAMPLE = r"""
local RS = game:GetService('RunService')
local CM = require(game:GetService('ReplicatedStorage').Shared.CorridorMath)
local t0 = os.clock()
while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t0 < 30 do task.wait(0.03) end
task.wait(WAIT)
local char = p.Character
local hrp = char.HumanoidRootPart
local seg
for _, d in char:GetDescendants() do
	if d:IsA('Motor6D') and d.Name == 'Seg' and d.Part1 and d.Part1:GetAttribute('Seg') ~= 'Outer' and (d.Part1:GetAttribute('Layer') or 'Top') == 'Top' and d.Part1:GetAttribute('Side') == 1 then seg = d end
end
local base = CFrame.lookAt(Vector3.zero, CM.DIR, CM.UP)
local gui = p.PlayerGui:FindFirstChild('FlightHUD')
local out, s = {}, os.clock()
while os.clock() - s < SECONDS and p:GetAttribute('ActiveState') == 'Flying' do
	local t = os.clock() - s
	STEER
	RS.PostSimulation:Wait()
	local rx, ry, rz = (base:Inverse() * hrp.CFrame.Rotation):ToEulerAngles(Enum.RotationOrder.YZX)
	local row = { math.floor(t * 1000) / 1000, math.floor(math.deg(rx) * 10) / 10, math.floor(math.deg(ry) * 10) / 10, math.floor(math.deg(rz) * 10) / 10 }
	if seg then
		local d = seg.Transform:VectorToWorldSpace(Vector3.xAxis)
		row[5] = math.floor(math.deg(math.asin(math.clamp(d:Dot(Vector3.new(0, math.cos(math.rad(55)), math.sin(math.rad(55)))), -1, 1))) * 10) / 10
		row[6] = math.floor(math.deg(math.asin(math.clamp(d.Z, -1, 1))) * 10) / 10
	end
	if BAR then
		local cam = workspace.CurrentCamera
		local c = cam:WorldToScreenPoint(hrp.Position)
		local b, a = gui.StaminaBar, gui.Altitude
		local g = gui.AbsoluteSize
		row[7] = { (b.AbsolutePosition.X + b.AbsoluteSize.X / 2 - c.X) / cam.ViewportSize.X, b.AbsolutePosition.X - gui.AbsolutePosition.X, b.AbsolutePosition.Y - gui.AbsolutePosition.Y, b.AbsoluteSize.X, b.AbsoluteSize.Y, a.AbsolutePosition.X - gui.AbsolutePosition.X, g.X, g.Y }
	end
	table.insert(out, row)
end
p:SetAttribute('QASteerX', nil) p:SetAttribute('QASteerY', nil)
return 'ROWS ' .. game:GetService('HttpService'):JSONEncode({ rows = out, area = p:GetAttribute('HudFlightAreaPct'), old = gui and gui:FindFirstChild('Bars') ~= nil })
"""
fails = 0


def rule(name, ok, text):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name + ": " + text, flush=True)


def fly(wait, seconds, steer="", bar=False, shot=None):
    studio.run(M1, "Server")
    code = LP + SAMPLE.replace("WAIT", str(wait)).replace("SECONDS", str(seconds)).replace("STEER", steer).replace("BAR", str(bar).lower())
    raw = studio.run(code, "Client")
    if shot:
        os.environ["STUDIO_SHOT"] = str(OUT / f"{shot}.png")
        studio.call("screen_capture", {"capture_id": shot})
    studio.run(LP + "local t = os.clock() while not tostring(p:GetAttribute('AutoTestState')):match('^Done') and not tostring(p:GetAttribute('AutoTestState')):match('^Failed') "
               "and os.clock() - t < 90 do task.wait(0.25) end p:SetAttribute('QAReveal', '') return 1", "Client")
    time.sleep(2)
    m = re.search(r"ROWS (\{.*\})", raw, re.S)
    if not m:
        print("no rows:", raw[-300:])
        return {"rows": []}
    return json.loads(m.group(1))


def beats():
    for tier in [int(a) for a in ARGS] or [1, 2, 3, 4, 5, 6]:
        wing(tier)
        rows = fly(2.0, 4.0, "p:SetAttribute('QASteerX', 0)", shot=f"beat_t{tier}")["rows"]
        if len(rows) < 30:
            rule(f"tier {tier}", False, f"only {len(rows)} samples")
            continue
        t, a, sw = [r[0] for r in rows], [r[4] for r in rows], [r[5] for r in rows]
        # peaks and troughs with a 5 degree hysteresis
        ext, way, best = [], 1, 0
        for i in range(1, len(a)):
            if (a[i] - a[best]) * way > 0:
                best = i
            elif (a[best] - a[i]) * way > 5:
                ext.append((best, way))
                way, best = -way, i
        tops = [i for i, w in ext if w > 0]
        down = [t[ext[k + 1][0]] - t[ext[k][0]] for k in range(len(ext) - 1) if ext[k][1] > 0]
        cyc = [t[b] - t[c] for c, b in zip(tops, tops[1:])]
        cyc = [c for c in cyc if c < 1.6 * sorted(cyc)[len(cyc) // 2]]  # a glide is not a beat
        travel = max(a) - min(a)
        rate = len(cyc) / sum(cyc) if cyc else 0
        share = sorted(down)[len(down) // 2] * rate if down and rate else 0
        text = f"travel {travel:.0f} deg, {rate:.2f} beats/s, downstroke {share:.2f} of a beat, sweep {max(sw) - min(sw):.0f} deg, {len(rows)} samples"
        if tier == 4:
            rule("tier 4 jet", 20 <= travel <= 45 and rate < 2, text)
        elif tier == 5:
            rule("tier 5 crystal", 28 <= travel <= 55 and rate < 1.4, text)
        else:
            rule(f"tier {tier} feather", travel >= 45 and 1.1 <= rate <= 2.6 and 0.28 <= share <= 0.47, text)


def setting(key, on):
    studio.run("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { %s = %s }) task.wait(1.5) return 1" % (key, str(on).lower()), "Client")


def tilt():
    wing(6)
    for axis, col, cap in (("X", 3, 20.5), ("Y", 1, 9.5)):
        steer = f"p:SetAttribute('QASteer{axis}', if t < 0.8 then 0 elseif t < 2.3 then -1 elseif t < 3.8 then 0 elseif t < 5.3 then 1 else 0)"
        rows = fly(2.0, 6.0, steer, shot=f"tilt_{axis}")["rows"]
        if len(rows) < 60:
            rule(f"tilt {axis}", False, f"only {len(rows)} samples")
            continue
        base = -55 if axis == "Y" else 0
        v = [r[col] - base for r in rows]
        yaw = [r[2] for r in rows]
        t = [r[0] for r in rows]
        for s0, s1, name in ((0.8, 2.3, "first"), (3.8, 5.3, "second")):
            seg = [(a - s0, b) for a, b in zip(t, v) if s0 <= a < s1]
            settled = sum(b for a, b in seg if a > 1.1) / max(1, sum(1 for a, b in seg if a > 1.1))
            start = seg[0][1]
            rise = next((a for a, b in seg if abs(b - start) >= 0.9 * abs(settled - start)), 9)
            peak = max(abs(b - start) for a, b in seg)
            over = peak / max(0.01, abs(settled - start)) - 1
            rule(f"tilt {axis} {name}", rise <= 0.45 and 0.02 <= over <= 0.35 and abs(settled) > 3, f"settles at {settled:.1f} deg, 90 % after {rise:.2f} s, overshoot {over * 100:.0f} %")
        rule(f"tilt {axis} cap", max(map(abs, v)) <= cap and max(map(abs, yaw)) <= 10.5, f"max {max(map(abs, v)):.1f} deg, yaw {max(map(abs, yaw)):.1f} deg")


def calm():
    wing(6)
    setting("ReducedMotion", True)
    for axis, col in (("X", 3), ("Y", 1)):
        steer = f"p:SetAttribute('QASteer{axis}', if t < 0.8 then 0 elseif t < 2.3 then -1 elseif t < 3.8 then 1 else 0)"
        rows = fly(2.0, 5.0, steer)["rows"]
        if len(rows) < 60:
            rule(f"calm {axis}", False, f"only {len(rows)} samples")
            continue
        base = -55 if axis == "Y" else 0
        lean, wings = max(abs(r[col] - base) for r in rows), max(r[4] for r in rows) - min(r[4] for r in rows)
        rule(f"calm {axis}", lean <= 0.5 and wings <= 0.5, f"lean {lean:.1f} deg, wing travel {wings:.1f} deg, {len(rows)} samples")
    setting("ReducedMotion", False)


def bar():
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in (ARGS or ["pc_16x9", "ipad_4x3", "phone_20x9"]):
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        for tier in (1, 6):
            wing(tier)
            steer = "p:SetAttribute('QASteerX', if t < 1.5 then -1 elseif t < 3 then 1 else 0)"
            j = fly(1.0, 4.0, steer, bar=True, shot=f"bar_{label}_t{tier}")
            rows = [r[6] for r in j["rows"] if len(r) > 6]
            if not rows:
                rule(f"bar {label} t{tier}", False, "no samples")
                continue
            dx = [r[0] for r in rows]
            inside = all(r[1] >= 0 and r[2] >= 0 and r[1] + r[3] <= r[6] and r[2] + r[4] <= r[7] for r in rows)
            clear = all(r[1] + r[3] <= r[5] for r in rows)
            rule(f"bar {label} t{tier}", min(dx) > 0.03 and max(dx) < 0.18 and inside and clear and not j["old"] and (j["area"] or 99) <= 12,
                 f"{min(dx):.3f} to {max(dx):.3f} of the width right of the character, inside {inside}, clear of the altitude bar {clear}, HUD area {j['area']} %")
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")


print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    ready()
    setting("AimAssist", False)  # the stick flies as it is held here
    try:
        {"beats": beats, "tilt": tilt, "bar": bar, "calm": calm}[MODE]()
    finally:
        setting("AimAssist", True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
print("ALL PASS" if fails == 0 else f"{fails} FAIL")
sys.exit(1 if fails else 0)
