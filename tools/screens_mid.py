"""Coordinator only (starts and stops Play itself). Mid-game save captures for the review kit: grant wings and a pet collection through the Studio-only TestWing /
TestPet seams, then capture Pets, Index, Wings and Odds per device into qa/screens_mid (an empty save hid tile badge and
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
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
