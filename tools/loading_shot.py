"""Capture the loading screen in Play: hold it with the QALoadingHold seam, then for each shot set the progress
(QALoadingAt) or a moment of the mascot's leap into the lens at 100% (QALoadingRush, seconds) on the server, wait for it and
capture; then clear the attributes (they must never be saved in the place). Run it under tools/studio_lock.py.
    python tools/loading_shot.py <out folder> [--phone] [--bare] [--clip] [shot ...]      shot = 0.4 (progress) or r1.2 (leap seconds)
--bare: as if no picture had come yet, what a slow phone sees first (QALoadingBare); with --clip the film shows them come after 1.5 s
-> <out>/loading_<pc|phone>_<shot>.png; --clip films a load of 7 seconds and the way into the game -> loading_<pc|phone>.mp4"""
import argparse
import os
import pathlib
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import review_play  # noqa: E402
import studio  # noqa: E402
import ui_sweep  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("shots", nargs="*")
    ap.add_argument("--clip", action="store_true")
    ap.add_argument("--phone", action="store_true")
    ap.add_argument("--bare", action="store_true")
    a = ap.parse_args()
    if studio.playing():
        sys.exit("Studio is in Play: the owner may be playtesting")
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    tag = ("bare_" if a.bare else "") + ("phone" if a.phone else "pc")
    if a.bare:
        studio.run("workspace:SetAttribute('QALoadingBare', true)", "Edit")
    studio.run("workspace:SetAttribute('QALoadingHold', 300) workspace:SetAttribute('QALoadingAt', 0.05)", "Edit")
    try:
        print(studio.call("start_stop_play", {"is_start": True})[-20:])
        dev = {d[0]: d for d in ui_sweep.DEVICES}["phone_20x9" if a.phone else "pc_16x9"]
        print("device", ui_sweep.set_device(dev[1], dev[2], dev[3], "Client").strip()[-30:])
        time.sleep(4)
        for shot in a.shots or ([] if a.clip else ["0.5"]):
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
        if a.clip:  # the load runs from 5% to 100%, then the hold ends and the loader goes its own way out
            studio.run("workspace:SetAttribute('QALoadingRush', nil) workspace:SetAttribute('QALoadingAt', 0.05)", "Server")
            time.sleep(3)
            review_play.front()
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            if a.bare:
                studio.run("local n, worst, last = 0, 0, os.clock() local c = game:GetService('RunService').RenderStepped:Connect(function() n += 1 worst = math.max(worst, os.clock() - last) last = os.clock() end) "
                           "task.delay(4, function() c:Disconnect() game.Players.LocalPlayer:SetAttribute('QAFrames', string.format('%.1f frames a second, the longest %.0f ms', n / 4, worst * 1000)) end)", "Client")
                studio.run("task.delay(1.5, function() workspace:SetAttribute('QALoadingBare', nil) end)", "Server")
            studio.run("local t = os.clock() while os.clock() - t < 7 do workspace:SetAttribute('QALoadingAt', 0.05 + 0.95 * (os.clock() - t) / 7) task.wait(0.05) end "
                       "workspace:SetAttribute('QALoadingAt', 1) workspace:SetAttribute('QALoadingHold', nil) task.wait(5)", "Server")
            m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
            if m:
                shutil.copyfile(m.group(1).replace("\\\\", "\\"), out / f"loading_{tag}.mp4")
            print("clip", bool(m))
        print(studio.run("local p = game.Players.LocalPlayer return 'came at ' .. tostring(p:GetAttribute('QALoadTimes')) .. ' | ' .. tostring(p:GetAttribute('QAFrames'))", "Client").strip()[-300:])
        print(studio.run("local o = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.message:find('LoadingScreen') then table.insert(o, m.message) end end return #o .. ' loader warnings ' .. table.concat(o, ' | '):sub(1, 400)", "Client").strip()[-460:])
    finally:
        print(studio.call("start_stop_play", {"is_start": False})[-20:])
        studio.run("workspace:SetAttribute('QALoadingHold', nil) workspace:SetAttribute('QALoadingAt', nil) workspace:SetAttribute('QALoadingRush', nil) workspace:SetAttribute('QALoadingBare', nil)", "Edit")


if __name__ == "__main__":
    main()
