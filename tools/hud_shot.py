"""Play to the hub as a fresh save, capture the HUD (qa/d20/hub_hud.png) and print the modifier pill's rect and errors.

Usage: python tools/hud_shot.py [out.png]
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import studio  # noqa: E402
from first_run_shots import STATE, ERRORS  # noqa: E402
from tunnel_shots import TAP  # noqa: E402

PILL = """local g = game.Players.LocalPlayer.PlayerGui.HUD:FindFirstChild('Events', true)
return g and string.format('pill %s %s visible %s', tostring(g.AbsolutePosition), tostring(g.AbsoluteSize), tostring(g.Capsule.Visible)) or 'none'"""


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "qa/d20/hub_hud.png")
    if studio.playing():
        sys.exit("Studio is in Play: the owner may be playtesting")
    print(studio.call("start_stop_play", {"is_start": True})[-20:])
    try:
        t0 = time.time()
        while time.time() - t0 < 90:
            st = (studio.run(STATE, "Client").strip().splitlines() or ["?"])[-1]
            if st.startswith("Revealing"):
                studio.run(TAP, "Client")
            if st.startswith("Hub") and "intro false" in st:
                break
            time.sleep(1.5)
        time.sleep(8)
        os.environ["STUDIO_SHOT"] = out
        studio.call("screen_capture", {"capture_id": "hud", "datamodel_type": "Client"})
        print(studio.run(PILL, "Client").strip().splitlines()[-1])
        print(studio.run(ERRORS, "Client")[-600:])
    finally:
        print(studio.call("start_stop_play", {"is_start": False})[-20:])


if __name__ == "__main__":
    main()
