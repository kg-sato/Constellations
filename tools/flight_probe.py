"""Coordinator only (starts and stops Play). Probe the in-flight HUD per device: a strong test wing (TestWing 3:4200) so the
flight crosses Sections 1-5 (section and breakthrough banners, currency floats), one ui_probe per flight at 0.5, 3.5, 6.5 and 9.5 s into the Flying state.
Captures and report.json in qa/state_probes/flight.
    python tools/flight_probe.py [device label ...]   (labels from tools/ui_sweep.py DEVICES)"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep
WANT = sys.argv[1:] or ["phone_16x9", "phone_20x9", "pc_16x9", "ipad_4x3"]
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "state_probes" / "flight"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
DELAYS = (0.5, 3.5, 6.5, 9.5)  # seconds after the Flying state starts
M1 = (pathlib.Path(__file__).resolve().parent / "gates" / "m1_start.luau").read_text(encoding="utf-8")


print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
rep = {}
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '3:4200') return 1", "Server")
    for _ in range(20):  # launch only once the test wing is on, or the flight is a short tier 1 hop
        if studio.run(LP + "return tostring(p:GetAttribute('WingTier'))", "Client").strip().endswith("3"):
            break
        time.sleep(1)
    time.sleep(2)
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in WANT:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.5)
        # one probe per flight, a few seconds later each time: every Studio call costs about 3.5 s, so a probe loop
        # caught one moment of a 12 s flight. The wait runs in the probe's own call, inside the client.
        for i, delay in enumerate(DELAYS):
            print(label, "start", studio.run(M1, "Server").strip()[-40:])
            wait = ("do local p = game:GetService('Players').LocalPlayer local t = os.clock() "
                    "while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 30 do task.wait(0.05) end "
                    f"task.wait({delay}) if p:GetAttribute('ActiveState') ~= 'Flying' then "
                    "return 'NOTFLYING ' .. tostring(p:GetAttribute('ActiveState')) end end" + chr(10))
            out = studio.run(wait + ui_sweep.PROBE, "Client")
            j = json.loads(out.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in out else {"raw": out[-200:]}
            n = f"{label}_{delay}s"
            os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")  # the capture lands about 3 s after the probe
            studio.call("screen_capture", {"capture_id": n})
            rep[n] = j
            print(n, json.dumps(j.get("counts", j.get("raw"))),
                  [re.sub(r"^.*?PlayerGui\.", "", x) for x in j.get("clipped", []) + j.get("overlaps", []) + j.get("smallText", [])][:4], flush=True)
            studio.run(LP + "local t = os.clock() while not tostring(p:GetAttribute('AutoTestState')):match('^Done') and "
                       "not tostring(p:GetAttribute('AutoTestState')):match('^Failed') and os.clock() - t < 90 do task.wait(0.25) end "
                       "p:SetAttribute('QAReveal', '') return 1", "Client")
            time.sleep(3)
    studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
finally:
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
