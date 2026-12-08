"""Coordinator only (starts and stops Play itself). Mid-game save captures for the review kit: grant wings and a pet collection through the Studio-only TestWing /
TestPet seams, then capture Pets, Index, Wings, Odds and the Pets stats card per device into qa/screens_mid (an empty save hid tile badge and
Index name clipping).
    python tools/screens_mid.py [label ...]"""
import sys, time, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, screens_sweep
LP = "local p = game:GetService('Players').LocalPlayer "
PETS = ["SkyChick:Normal", "WindBunny:Normal", "CloudPuppy:Giant", "GoldenRobin:Normal:Golden", "CloudSlime:Normal",
        "PrismFox:Normal", "SkyUnicorn:Giant", "SparkWolf:Normal", "ThunderOwl:Normal:Rainbow", "LightningGriffin:Normal",
        "OrbitDrone:Normal", "StarHamster:Normal", "RainbowPegasus:Normal", "StormDragon:Colossal"]
WANT = sys.argv[1:]  # device labels from tools/ui_sweep.py DEVICES (default: all)
screens_sweep.BUTTONS = {k: screens_sweep.BUTTONS[k] for k in ("Pets", "Index", "Wings", "Odds")}
screens_sweep.OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "screens_mid"
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(3)
    print("before", studio.run("local pl = game:GetService('Players'):GetPlayers()[1] return tostring(pl:GetAttribute('WingTier')) .. ' ' .. tostring(pl:GetAttribute('PetCount'))", "Server").strip()[-40:])
    print("wing", studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '3:4200') return 1", "Server")[-10:])
    for s in PETS:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestPet', '{s}') return 1", "Server")
        time.sleep(0.6)
    time.sleep(3)
    sys.argv = ["x"] + (WANT or [d[0] for d in __import__("ui_sweep").DEVICES])
    screens_sweep.main()
    # the stats card with a pet selected (the phone overlay card has its own layout): Studio-only QAPetSelect seam
    import json, os, ui_sweep  # noqa: E401
    rep_path = screens_sweep.OUT / "report.json"
    rep = json.loads(rep_path.read_text(encoding="utf-8"))
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in sys.argv[1:]:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.0)
        studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Pets') return 1", "Client")
        time.sleep(2.0)
        studio.run(LP + "p:SetAttribute('QAPetSelect', 'StormDragon') return 1", "Client")
        time.sleep(1.5)
        probe = studio.run(ui_sweep.PROBE, "Client")
        j = json.loads(probe.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in probe else {"raw": probe[-300:]}
        os.environ["STUDIO_SHOT"] = str(screens_sweep.OUT / label / "Pets_card.png")
        studio.call("screen_capture", {"capture_id": f"{label}_Pets_card"})
        studio.run(LP + "p:SetAttribute('QAPetSelect', '') p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(0.8)
        rep[f"{label}/Pets_card"] = j
        print(label, "Pets_card", json.dumps(j.get("counts", j.get("raw", ""))))
    studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
    rep_path.write_text(json.dumps(rep, indent=1), encoding="utf-8")
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
