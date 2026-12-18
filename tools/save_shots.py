"""Coordinator only (starts and stops Play; Studio Play starts from a new save): frames of the first rescue's save.
Waits for the bubbles, double-clicks one (the Day 22 double-click save), then films the save cutscene as fast as
screen_capture allows. Holds qa/.play_lock while Play runs, so parallel workers never start Play at the same time.
    python tools/save_shots.py [tag] [slot] [device label] [offset]     (default: d22_save, 2, pc_16x9, 0)
Writes qa/<tag>/sNN_<seconds>.png, prints one line per frame, then the session's warnings and errors."""
import os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402
from first_run_shots import ERRORS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "d22_save"
SLOT = int(sys.argv[2]) if len(sys.argv) > 2 else 2
LABEL = sys.argv[3] if len(sys.argv) > 3 else "pc_16x9"
OFFSET = float(sys.argv[4]) if len(sys.argv) > 4 else 0  # seconds after the double click before the first frame
OUT = ROOT / "qa" / TAG
LOCK = ROOT / "qa" / ".play_lock"

FIND = ("for _, d in workspace:GetDescendants() do if d.Name == 'Bubble' and d:IsA('BasePart') then return 'yes' end end return 'no'")
# the plugin thread may not send mouse input (VirtualInputManager needs RobloxScript), so the double click goes through
# the QA seam: CutsceneClient QARescueTap "double:n" -> WakeReveal.QATap -> OnTap(n) + OnDouble(n), the same path a click takes
DOUBLE = ("local p = game:GetService('Players').LocalPlayer p:SetAttribute('QARescueTap', '') "
          "p:SetAttribute('QARescueTap', 'double:%d') return 'double-clicked'")


def shot(name: str) -> None:
    path = OUT / f"{name}.png"
    os.environ["STUDIO_SHOT"] = str(path)
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def main():
    if studio.run("return tostring(game:GetService('RunService'):IsRunning())", "Edit").strip().endswith("true"):
        sys.exit("Studio is already in Play (the owner may be testing): not starting")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: retry later")
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("s*.png"):
        f.unlink()
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-30:])
        dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL]
        if dev and LABEL != "pc_16x9":
            ui_sweep.set_device(dev[0][1], dev[0][2], dev[0][3], "Client")
        t0 = time.time()
        while time.time() - t0 < 90 and studio.run(FIND, "Client").strip().splitlines()[-1:] != ["yes"]:
            time.sleep(0.5)
        time.sleep(4.5)  # the eyes open and the teasers pop in
        shot("s00_choice")
        print(studio.run(DOUBLE % SLOT, "Client").strip().splitlines()[-1:])
        t1 = time.time()
        time.sleep(OFFSET)
        i = 1
        while time.time() - t1 < 7:
            shot(f"s{i:02d}_{time.time() - t1:04.1f}")
            print(f"s{i:02d} {time.time() - t1:4.1f}s", flush=True)
            i += 1
        print("--- warnings and errors (server) ---")
        print(studio.run(ERRORS, "Server"))
        print("--- warnings and errors (client) ---")
        print(studio.run(ERRORS, "Client"))
    finally:
        studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])
        LOCK.rmdir()


if __name__ == "__main__":
    main()
