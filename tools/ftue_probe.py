"""Coordinator only (starts and stops Play; Studio Play starts from a new save). Walk the first-time tutorial on one device
shape and probe the HUD at each coach step: walk to the pad, first flight and pet, pet on Pedestal 1, first wing upgrade,
Overdrive full, Overdrive on. Drives real actions plus the Studio-only seams (QAOpenScreen / QAPetSelect "*" /
QAPetAction / QAPress, TestWing, TestReceipt). Captures and report.json in qa/state_probes/ftue.
    python tools/ftue_probe.py [device label]   (a label from tools/ui_sweep.py DEVICES, default phone_20x9)"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep
LABEL = sys.argv[1] if len(sys.argv) > 1 else "phone_20x9"
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "state_probes" / "ftue"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "
M1 = (pathlib.Path(__file__).resolve().parent / "gates" / "m1_start.luau").read_text(encoding="utf-8")
COACH = LP + ("local c = p.PlayerGui:FindFirstChild('Coach', true) local t = c and c:FindFirstChildWhichIsA('TextLabel', true) "
              "return tostring(p:GetAttribute('FtueStep')) .. ' | ' .. (if c and c.Visible and t then t.Text else '-')")
rep = {}


def cli(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or [""])[-1]


def shot(name):
    out = studio.run(ui_sweep.PROBE, "Client")
    j = json.loads(out.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in out else {"raw": out[-200:]}
    coach = studio.run(COACH, "Client").strip().splitlines()[-1]
    os.environ["STUDIO_SHOT"] = str(OUT / f"{LABEL}_{name}.png")
    studio.call("screen_capture", {"capture_id": name})
    rep[name] = {"coach": coach, **j}
    print(name, coach, json.dumps(j.get("counts", j.get("raw"))),
          [re.sub(r"^.*?PlayerGui\.", "", x) for x in j.get("clipped", []) + j.get("overlaps", []) + j.get("smallText", [])][:4], flush=True)


def wait_step(n, timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if studio.run(LP + "return tostring(p:GetAttribute('FtueStep'))", "Client").strip().splitlines()[-1] == str(n):
            return True
        time.sleep(1)
    print("step", n, "not reached", flush=True)
    return False


print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL][0]
    ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
    time.sleep(3)
    shot("0_walk")
    # step 0 -> 1: stand beside the pad (inside LaunchPadRadius)
    studio.run(SP + "local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) "
               "p.Character:PivotTo(CFrame.new(W.Hub.LaunchPad + Vector3.new(0, 4, 0))) return 1", "Server")
    wait_step(1)
    time.sleep(2)
    shot("1_launch")
    # step 1 -> 3: the first flight lands pets (step 2 only shows if the landing gives none)
    studio.run(M1, "Server")
    t0 = time.time()
    while time.time() - t0 < 120 and not re.match(r"^(Done|Failed)", studio.run(LP + "return tostring(p:GetAttribute('AutoTestState'))", "Client").strip().splitlines()[-1]):
        time.sleep(2)
    wait_step(3)
    time.sleep(3)
    shot("3_pedestal")
    # step 3 -> 4: the first pet onto Pedestal 1 through the Pets screen slot picker
    cli("p:SetAttribute('QAOpenScreen', 'Pets') return 1")
    time.sleep(2)
    cli("p:SetAttribute('QAPetSelect', '*') p:SetAttribute('QAPetAction', 'Pedestal') return 1")
    time.sleep(1.5)
    slot = cli("local b = p.PlayerGui:FindFirstChild('Slot1', true) return b and (string.gsub(b:GetFullName(), '^.-PlayerGui%.', '')) or 'none'")
    cli(f"p:SetAttribute('QAPress', '') p:SetAttribute('QAPress', '{slot}') return 1")
    time.sleep(1.5)
    cli("p:SetAttribute('QAPetSelect', '') p:SetAttribute('QAPetAction', '') p:SetAttribute('QAPress', '') p:SetAttribute('QAOpenScreen', '') return 1")
    wait_step(4)
    time.sleep(2)
    shot("4_upgrade")
    # step 4 -> 5: wing tier 2 (the server then marks the tutorial done and grants Overdrive charge)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '2:300') return 1", "Server")
    wait_step(5)
    time.sleep(2)
    shot("5_charging")
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestReceipt', 'InstantOverdrive:ftue" + str(int(time.time())) + "') return 1", "Server")
    time.sleep(3)
    shot("5_overdrive_ready")
    od = cli("local b = p.PlayerGui:FindFirstChild('Overdrive', true) return b and b:IsA('GuiButton') and (string.gsub(b:GetFullName(), '^.-PlayerGui%.', '')) or 'none'")
    cli(f"p:SetAttribute('QAPress', '') p:SetAttribute('QAPress', '{od}') return 1")
    wait_step(6)
    time.sleep(2)
    shot("6_done")
    studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
finally:
    (OUT / f"report_{LABEL}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
