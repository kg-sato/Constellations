"""Coordinator only, Edit mode (Day 12): photograph the hub's edges as a player sees them, plus an overview and a look at
where the island meets the hub floor, into qa/<tag>/edge_<view>.png. Use after tools/build_world.py Hub.
    python tools/hub_edge_shots.py [tag]      (default: d12_island)"""
import os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "d12_island"
# (eye, look) in world studs; eye height 9 = a standing player's head over the floor top (2)
VIEWS = {
    "south": ((0, 9, 70), (0, -6, 300)),
    "west": ((-85, 9, -50), (-320, -10, -40)),
    "east": ((85, 9, 10), (320, -2, 30)),
    "launch": ((0, 9, -90), (0, -20, -330)),
    "corner_sw": ((-90, 9, 85), (-300, -20, 300)),
    "join": ((175, 14, -10), (60, -4, -10)),
    "overview": ((0, 300, 480), (0, -20, -20)),
}


def main():
    out = ROOT / "qa" / TAG
    out.mkdir(parents=True, exist_ok=True)
    for name, (eye, look) in VIEWS.items():
        os.environ["STUDIO_SHOT"] = str(out / f"edge_{name}.png")
        r = studio.call("screen_capture", {"capture_id": f"edge_{name}", "camera_position": list(eye), "look_at_position": list(look)})
        print(name, str(r)[-60:], flush=True)


if __name__ == "__main__":
    main()
