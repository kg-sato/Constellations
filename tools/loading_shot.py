"""Capture the loading screen in Play: hold it with the QALoadingHold seam, then for each shot set the progress
(QALoadingAt) or a moment of the rush into the camera at 100% (QALoadingRush, seconds) on the server, wait for it and
capture; then clear the attributes (they must never be saved in the place). Run it under tools/studio_lock.py.
    python tools/loading_shot.py <out folder> [--phone] [shot ...]      shot = 0.4 (progress) or r1.2 (rush seconds)
-> <out>/loading_<pc|phone>_<shot>.png"""
import argparse
import os
import pathlib
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import studio  # noqa: E402
import ui_sweep  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("shots", nargs="*", default=["0.5"])
    ap.add_argument("--phone", action="store_true")
    a = ap.parse_args()
    if studio.playing():
        sys.exit("Studio is in Play: the owner may be playtesting")
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    tag = "phone" if a.phone else "pc"
    studio.run("workspace:SetAttribute('QALoadingHold', 300) workspace:SetAttribute('QALoadingAt', 0.05)", "Edit")
    try:
        print(studio.call("start_stop_play", {"is_start": True})[-20:])
        dev = {d[0]: d for d in ui_sweep.DEVICES}["phone_20x9" if a.phone else "pc_16x9"]
        print("device", ui_sweep.set_device(dev[1], dev[2], dev[3], "Client").strip()[-30:])
        time.sleep(4)
        for shot in a.shots:
            if shot.startswith("r"):
                code = f"workspace:SetAttribute('QALoadingAt', 1) workspace:SetAttribute('QALoadingRush', {float(shot[1:])})"
            else:
                code = f"workspace:SetAttribute('QALoadingRush', nil) workspace:SetAttribute('QALoadingAt', {float(shot)})"
            studio.run(code, "Server")
            time.sleep(2.5)
            os.environ["STUDIO_SHOT"] = str(out / f"loading_{tag}_{shot}.png")
            studio.call("screen_capture", {"capture_id": "loading", "datamodel_type": "Client"})
            print(shot, studio.run("local g = game.Players.LocalPlayer.PlayerGui:FindFirstChild('LoadingScreen') "
                  "local v = g and g:FindFirstChild('Flyer', true) return (g and 'up' or 'gone') .. ' flyer ' .. tostring(v and v.Visible)", "Client").strip()[-24:])
        print(studio.run("local o = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.message:find('LoadingScreen') then table.insert(o, m.message) end end return #o .. ' loader warnings ' .. table.concat(o, ' | '):sub(1, 400)", "Client").strip()[-460:])
    finally:
        print(studio.call("start_stop_play", {"is_start": False})[-20:])
        studio.run("workspace:SetAttribute('QALoadingHold', nil) workspace:SetAttribute('QALoadingAt', nil) workspace:SetAttribute('QALoadingRush', nil)", "Edit")


if __name__ == "__main__":
    main()
