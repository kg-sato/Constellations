"""Coordinator only (starts and stops Play). Quick look at the whole UI for a restyle pass: grant a wing tier and a few
pets, capture the hub HUD on each shape, then open every sidebar screen and capture it (tools/screens_sweep.py).
    python tools/ui_look.py <out-folder-under-qa> [label ...]     (default: pc_16x9 phone_20x9)
Writes qa/<out>/<label>/hub.png and <Screen>.png, a sheet.png per shape and report.json. Ends on hd_1080."""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, screens_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / sys.argv[1]
WANT = sys.argv[2:] or ["pc_16x9", "phone_20x9"]
LP = "local p = game:GetService('Players').LocalPlayer "
PETS = ["SkyUnicorn:Giant", "StormDragon:Colossal", "CloudBunny:Normal", "GalaxyShark:Normal", "CosmicLion:Normal", "SkyUnicorn:Normal"]

print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '3:4200') return 1", "Server")
    for pet in PETS:
        studio.run(f"local s = game:GetService('ServerStorage') s:SetAttribute('TestPet', '') s:SetAttribute('TestPet', '{pet}') return 1", "Server")
        time.sleep(0.6)
    time.sleep(3)
    studio.run(LP + "p.Character:PivotTo(CFrame.new(0, 7, -26)) return 1", "Client")
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in WANT:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.5)
        (OUT / label).mkdir(parents=True, exist_ok=True)
        os.environ["STUDIO_SHOT"] = str(OUT / label / "hub.png")
        studio.call("screen_capture", {"capture_id": f"look_{label}"})
    screens_sweep.OUT = OUT
    sys.argv = [sys.argv[0]] + WANT
    screens_sweep.main()
finally:
    print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") task.wait(1) return tostring(s:GetResolutionAsync())', "Client")[-40:])
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
