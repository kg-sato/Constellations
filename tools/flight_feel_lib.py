"""Shared bits of flight_feel.py and flight_clip.py: wait for the profile, put a test wing on."""
import pathlib, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer "
M1 = (pathlib.Path(__file__).resolve().parent / "gates" / "m1_start.luau").read_text(encoding="utf-8")
POWER = {1: 0, 2: 600, 3: 4200, 4: 9000, 5: 30000, 6: 90000, 12: 900000}


def ready():
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            return
        time.sleep(2)


def wing(tier):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{tier}:{POWER[tier]}') return 1", "Server")
    for _ in range(20):
        if studio.run(LP + "return tostring(p:GetAttribute('EquippedWingTier'))", "Client").strip().endswith(str(tier)):
            break
        time.sleep(1)
    time.sleep(1.5)
