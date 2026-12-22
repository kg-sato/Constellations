"""Coordinator only (starts and stops Play; Studio Play starts from a new save): frames of Flap Training (on the bar of
the Workshop) at the player's own pen. Waits for the hub (taps through the intro's reveal), stands the player on their
training spot, flaps with the Studio seam QATrain = "auto" and captures a frame every 1.5 s beside the climb's numbers.
    python tools/train_shots.py [tag] [seconds of training] [device label]     (default: d19_train, 30, pc_16x9)
Writes qa/<tag>/tNN.png; then prints the last warnings and errors of the session."""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402
from first_run_shots import ERRORS, STATE  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "d19_train"
SECONDS = float(sys.argv[2]) if len(sys.argv) > 2 else 30
LABEL = sys.argv[3] if len(sys.argv) > 3 else "pc_16x9"
OUT = ROOT / "qa" / TAG
TAP = ("local v = game:GetService('VirtualInputManager') local s = workspace.CurrentCamera.ViewportSize "
       "v:SendMouseButtonEvent(s.X / 2, s.Y / 2, 0, true, game, 0) task.wait(0.05) v:SendMouseButtonEvent(s.X / 2, s.Y / 2, 0, false, game, 0) return 1")
# onto the own spot: TrainingClient's ring check starts training there. Two hops: first beside the spot, so the server
# has seen the player near it before the client asks to train (it asks the moment the player is on the spot, once)
STEP_IN = ("local p = game:GetService('Players').LocalPlayer local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig) "
           "local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0 if not WC.Plots[i] or not p.Character then return 'no plot' end "
           "p.Character:PivotTo(WC.TrainSpot(i) * CFrame.new(0, 3.4, -6)) task.wait(1.5) p.Character:PivotTo(WC.TrainSpot(i) + Vector3.new(0, 3.4, 0)) return 'plot ' .. i")
INFO = ("local p = game:GetService('Players').LocalPlayer local c = p.Character local h = c and c:FindFirstChildOfClass('Humanoid') "
        "local root = c and c:FindFirstChild('HumanoidRootPart') local plots = workspace:FindFirstChild('Plots') "
        "local m = plots and plots:FindFirstChild('Plot_' .. tostring(p:GetAttribute('AssignedPlotIndex'))) local rig = m and m:FindFirstChild('TrainRig') local look = '-' "
        "for _, x in (if rig then rig:GetChildren() else {}) do local g = x:FindFirstChild(x.Name .. 'Glow') if g and g:IsA('BasePart') and g.Transparency < 1 then look = x.Name end end "
        "return string.format('train %s | power %s | rootY %.2f | hip %.2f | look %s | %s', tostring(p:GetAttribute('Training')), tostring(p:GetAttribute('WingPower')), "
        "root and root.Position.Y or -1, h and h.HipHeight or -1, look, tostring(p:GetAttribute('QATrainCount')))")


def last(code):
    return (studio.run(code, "Client").strip().splitlines() or ["?"])[-1]


def main():
    if studio.playing():
        raise SystemExit("Studio is already in Play: stop it first (the owner may be playtesting)")
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("t*.png"):
        f.unlink()
    print("play", studio.call("start_stop_play", {"is_start": True})[-30:])
    try:
        dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL]
        if dev and LABEL != "pc_16x9":
            ui_sweep.set_device(dev[0][1], dev[0][2], dev[0][3], "Client")
        t0 = time.time()
        while time.time() - t0 < 90:  # the intro flight, the landing and its reveal
            st = last(STATE)
            if st.startswith("Revealing"):
                studio.run(TAP, "Client")
            if st.startswith("Hub") and "intro false" in st:
                break
            time.sleep(1.5)
        print(f"hub after {time.time() - t0:.0f}s: {st}", flush=True)
        time.sleep(3)
        print("step in:", last(STEP_IN), flush=True)
        time.sleep(2.5)
        studio.run("game:GetService('Players').LocalPlayer:SetAttribute('QATrain', 'auto') return 1", "Client")
        t1, i = time.time(), 0
        while time.time() - t1 < SECONDS:
            os.environ["STUDIO_SHOT"] = str(OUT / f"t{i:02d}.png")
            studio.call("screen_capture", {"capture_id": f"tr{i}", "datamodel_type": "Client"})
            print(f"t{i:02d} {time.time() - t1:5.1f}s {last(INFO)}", flush=True)
            i += 1
        studio.run("game:GetService('Players').LocalPlayer:SetAttribute('QATrain', nil) return 1", "Client")
        print("--- warnings and errors (server) ---")
        print(studio.run(ERRORS, "Server"))
        print("--- warnings and errors (client) ---")
        print(studio.run(ERRORS, "Client"))
    finally:
        studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])


if __name__ == "__main__":
    main()
