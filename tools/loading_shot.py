"""Capture the loading screen in Play: holds it with the QALoadingHold / QALoadingAt seam at each progress given,
captures qa/d20/loading_<pct>.png, then clears the attributes (they must never be saved in the place).
    python tools/loading_shot.py [0.5 1 ...]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import studio  # noqa: E402


def main():
    if studio.playing():
        sys.exit("Studio is in Play: the owner may be playtesting")
    for at in [float(a) for a in sys.argv[1:]] or [0.5]:
        studio.run("workspace:SetAttribute('QALoadingHold', 12) workspace:SetAttribute('QALoadingAt', %s)" % at, "Edit")
        try:
            print(studio.call("start_stop_play", {"is_start": True})[-20:])
            time.sleep(6)
            os.environ["STUDIO_SHOT"] = os.path.abspath("qa/d20/loading_%d.png" % round(at * 100))
            studio.call("screen_capture", {"capture_id": "loading", "datamodel_type": "Client"})
            print(studio.run("local g = game.Players.LocalPlayer.PlayerGui:FindFirstChild('LoadingScreen') return g and 'up' or 'gone'", "Client").strip()[-10:])
        finally:
            print(studio.call("start_stop_play", {"is_start": False})[-20:])
            studio.run("workspace:SetAttribute('QALoadingHold', nil) workspace:SetAttribute('QALoadingAt', nil)", "Edit")


if __name__ == "__main__":
    main()
