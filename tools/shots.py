"""Coordinator only: edit-time world screenshots from fixed cameras for reference comparison (qa/shots/<name>.png).
    python tools/shots.py [name ...]      names: hub, pad, plots, stations, zone1..zone6, sky1..sky6 (default: all)"""
import math, os, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "shots"
ORIGIN = (0.0, 12.0, -90.0)
A = math.radians(20)
DIR = (0.0, math.sin(A), -math.cos(A))
ZONE_MID = [225, 712, 1275, 1950, 2738, 3600]


def wp(s, ox=0.0, oy=0.0):
    return [ORIGIN[0] + DIR[0] * s + ox, ORIGIN[1] + DIR[1] * s + oy, ORIGIN[2] + DIR[2] * s]


SHOTS = {
    "hub": ([0, 70, 110], [0, 0, -30]),
    "pad": ([25, 18, -35], [0, 2, -80]),
    "plots": ([-20, 45, 60], [-85, 2, 20]),
    "stations": ([0, 20, 25], [0, 4, -25]),
}
for i, s in enumerate(ZONE_MID, 1):
    SHOTS[f"zone{i}"] = (wp(s - 90, 0, 22), wp(s + 120))
for i, s in enumerate(ZONE_MID, 1):  # Day 3: no ground slabs; look down past the tunnel into the sky
    SHOTS[f"sky{i}"] = (wp(s - 60, 30, -10), wp(s + 160, 0, -160))


def main():
    names = sys.argv[1:] or list(SHOTS)
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, r"C:\Users\kgsat\Documents\Roblox\tools\studio_window.py", "9"], capture_output=True)
    for n in names:
        cam, look = SHOTS[n]
        os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
        r = studio.call("screen_capture", {"capture_id": n, "camera_position": cam, "look_at_position": look})
        print(n, r[-80:])


if __name__ == "__main__":
    main()
