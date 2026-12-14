"""Coordinator only (starts and stops Play itself). Full mid-game hub HUD per device: grant a wing tier (ends the tutorial,
so every sidebar button shows) and one pet, then run tools/gates/ui_probe.luau and capture each shape.
    python tools/hud_shots.py <out-folder-under-qa> [label ...]     writes qa/<out>/<label>.png and report.json"""
import json, os, re, sys, time, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E401

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / sys.argv[1]
WANT = set(sys.argv[2:])
LP = "local p = game:GetService('Players').LocalPlayer "
OUT.mkdir(parents=True, exist_ok=True)
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
report = {}
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '3:4200') return 1", "Server")
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestPet', '') return 1", "Server")
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestPet', 'SkyUnicorn:Giant') return 1", "Server")
    time.sleep(4)
    # a new Studio player starts on the Launch Pad, whose screen replaces the hub HUD: step off to the plaza first
    studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -26)) return 1", "Server")
    time.sleep(3)
    for label, dev, w, h in ui_sweep.DEVICES:
        if WANT and label not in WANT:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.5)
        probe = re.sub(r"Players\.[^.\s\"]+\.PlayerGui", "Players.Player1.PlayerGui", studio.run(ui_sweep.PROBE, "Client"))  # no account name in qa/
        j = json.loads(probe.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in probe else {"raw": probe[-300:]}
        # share of the screen the hub HUD clusters cover (their bounding boxes, coach pill included when shown)
        j["hudArea"] = studio.run(LP + "local hud = p.PlayerGui:FindFirstChild('HUD') local vp = workspace.CurrentCamera.ViewportSize local out = {} local sum = 0 "
                                  "for _, n in {'Sidebar', 'Right', 'Currency', 'Coach'} do local g = hud and hud:FindFirstChild(n) "
                                  "if g and g.Visible then local a = g.AbsoluteSize.X * g.AbsoluteSize.Y / (vp.X * vp.Y) sum += a table.insert(out, string.format('%s %.1f%%', n, a * 100)) end end "
                                  "return string.format('%.1f%% (', sum * 100) .. table.concat(out, ', ') .. ')'", "Client").strip()[-120:]
        report[label] = j
        os.environ["STUDIO_SHOT"] = str(OUT / f"{label}.png")
        studio.call("screen_capture", {"capture_id": f"hud_{label}"})
        print(label, json.dumps(j)[:300])
finally:
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
    (OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
