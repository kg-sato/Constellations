"""How smooth the loading screen's flyer moves, in Play (run it under tools/studio_lock.py). Holds the screen at 30%, then
jumps the load to 70% (as a real load jumps a stage) and samples the flyer's root every frame for 6 s.
    python tools/loading_motion_probe.py
Prints the worst frame-to-frame change of his on-screen velocity (screen heights/s^2, spikes = jerks) and of his turn rate
(degrees/s^2), and the fastest turn (degrees/s). Lower is smoother."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import studio  # noqa: E402

SAMPLE = r"""
local g = game.Players.LocalPlayer.PlayerGui:FindFirstChild('LoadingScreen')
local v = g and g:FindFirstChild('Flyer', true)
local wm = v and v:FindFirstChildOfClass('WorldModel')
local m = wm and wm:FindFirstChildOfClass('Model')
local hrp = m and m:FindFirstChild('HumanoidRootPart')
if not hrp then return 'NO FLYER' end
local ts, ps, rs = {}, {}, {}
local t0 = os.clock()
local con = game:GetService('RunService').RenderStepped:Connect(function()
	local c = hrp.CFrame
	table.insert(ts, os.clock() - t0) table.insert(ps, Vector2.new(c.X / -c.Z, c.Y / -c.Z)) table.insert(rs, c.Rotation)
end)
task.wait(6) con:Disconnect()
local acc, rotAcc, rotMax, lastV, lastW = 0, 0, 0, nil, nil
for i = 2, #ts do
	local dt = math.max(ts[i] - ts[i - 1], 1e-3)
	local vel = (ps[i] - ps[i - 1]) / dt
	local _, ang = (rs[i - 1]:Inverse() * rs[i]):ToAxisAngle()
	local w = math.deg(ang) / dt
	rotMax = math.max(rotMax, w)
	if lastV then acc = math.max(acc, (vel - lastV).Magnitude / dt) rotAcc = math.max(rotAcc, math.abs(w - lastW) / dt) end
	lastV, lastW = vel, w
end
return string.format('frames %d  worst velocity change %.1f  worst turn-rate change %.0f  fastest turn %.0f', #ts, acc, rotAcc, rotMax)"""


def main():
    if studio.playing():
        sys.exit("Studio is in Play: the owner may be playtesting")
    studio.run("workspace:SetAttribute('QALoadingHold', 300) workspace:SetAttribute('QALoadingAt', 0.3)", "Edit")
    try:
        studio.call("start_stop_play", {"is_start": True})
        time.sleep(8)
        studio.run("task.delay(1.5, function() workspace:SetAttribute('QALoadingAt', 0.7) end)", "Server")
        print(studio.run(SAMPLE, "Client").strip()[-120:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        studio.run("workspace:SetAttribute('QALoadingHold', nil) workspace:SetAttribute('QALoadingAt', nil) workspace:SetAttribute('QALoadingRush', nil)", "Edit")


if __name__ == "__main__":
    main()
