"""Coordinator only (starts and stops Play; Studio Play starts from a new save): frames of a new player's first session,
from the loading screen through the intro flight and the landing reveal into the hub, with the client's state at each
frame. After the landing it clicks on (cine_clip.go_on: the pet's green button, "tap to continue").
    python tools/first_run_shots.py [tag] [seconds] [device label]     (default: d19_first_run, 75, pc_16x9)
Writes qa/<tag>/fNN_<state>.png and prints one line per frame; then the last warnings and errors of the session."""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ARGV, sys.argv = sys.argv, [sys.argv[0], "qa/first_run"]
import cine_clip  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = ARGV[1] if len(ARGV) > 1 else "d19_first_run"
SECONDS = float(ARGV[2]) if len(ARGV) > 2 else 75
LABEL = ARGV[3] if len(ARGV) > 3 else "pc_16x9"
OUT = ROOT / "qa" / TAG
STATE = ("local p = game:GetService('Players').LocalPlayer local pg = p:FindFirstChild('PlayerGui') "
         "local function on(n) local g = pg and pg:FindFirstChild(n) return g ~= nil and g.Enabled ~= false end "
         "return string.format('%s|step %s|intro %s|modal %s|loading %s|train %s', tostring(p:GetAttribute('ActiveState')), tostring(p:GetAttribute('FtueStep')), "
         "tostring(p:GetAttribute('IntroPending')), tostring(p:GetAttribute('UIModalOpen')), tostring(on('LoadingScreen')), tostring(p:GetAttribute('Training')))")
ERRORS = ("local out = {} for _, m in game:GetService('LogService'):GetLogHistory() do if (m.messageType == Enum.MessageType.MessageError or m.messageType == "
          "Enum.MessageType.MessageWarning) and not m.message:find('Assistant') then table.insert(out, m.message:sub(1, 220)) end end "
          "return table.concat(out, '\\n', math.max(1, #out - 20))")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("f*.png"):
        f.unlink()
    t0 = time.time()
    studio.run("workspace:SetAttribute('QADaily', true) return 1", "Edit")  # day 1's calendar opens as it does for a player (HUDController, today)
    print("play", studio.call("start_stop_play", {"is_start": True})[-30:])
    try:
        dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL]
        if dev and LABEL != "pc_16x9":
            ui_sweep.set_device(dev[0][1], dev[0][2], dev[0][3], "Client")
        i, hub_since, clicked = 0, None, 0
        while time.time() - t0 < SECONDS:
            # the picture first: the loading screen is up for the first seconds only, and the state query costs one
            shot = OUT / f"f{i:02d}.png"
            os.environ["STUDIO_SHOT"] = str(shot)
            studio.call("screen_capture", {"capture_id": f"fr{i}", "datamodel_type": "Client"})
            at = time.time() - t0
            st = (studio.run(STATE, "Client").strip().splitlines() or ["?"])[-1]
            state = st.split("|")[0]
            if shot.exists():
                shot.rename(OUT / f"f{i:02d}_{state if state.isalnum() else 'x'}.png")
            print(f"f{i:02d} {at:5.1f}s {st}", flush=True)
            if state in ("Landing", "Revealing") and time.time() - clicked > 1:
                if not clicked:
                    cine_clip.aim()
                cine_clip.go_on()
                clicked = time.time()
            if state == "Hub" and clicked:  # home from his first landing
                hub_since = hub_since or time.time()
                if time.time() - hub_since > 16:
                    break
            i += 1
        print("--- warnings and errors (server) ---")
        print(studio.run(ERRORS, "Server"))
        print("--- warnings and errors (client) ---")
        print(studio.run(ERRORS, "Client"))
    finally:
        studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])
        studio.run("workspace:SetAttribute('QADaily', nil) return 1", "Edit")


if __name__ == "__main__":
    main()
