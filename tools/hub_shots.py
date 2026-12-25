"""Coordinator only, Edit mode (Day 19): photograph the hub as an arriving player sees it, plus the stations, the pad
and a top view, into qa/<tag>/<prefix><view>.png. Use after tools/build_world.py Hub Plots.
    python tools/hub_shots.py [tag] [prefix]      (default: d19_hub, no prefix)"""
import os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "d19_hub"
PREFIX = sys.argv[2] if len(sys.argv) > 2 else ""
# (eye, look) in world studs; the spawn view is the default camera behind a player standing on the spawn
VIEWS = {
    "spawn": ((0, 10.5, -12), (0, 5, -75)),
    "spawn_back": ((0, 10.5, -40), (0, 6, 60)),
    "landing": ((0, 9, -32), (0, 5, -50)),
    "pad_close": ((0, 9, -50), (0, 4, -75)),
    "wingshop": ((37.5, 8, -58.9), (42.5, 5, -87)),
    "dailychest": ((-45.8, 8, -57.1), (-50.8, 5, -85.3)),
    "from_plot2": ((21.7, 9, 30), (0, 5, -75)),
    "from_plot8": ((112, 9, -60.5), (0, 5, -75)),
    "train_plot1": ((-22, 8, -2), (-31, 6, 20)),
    "overview": ((0, 120, 140), (0, 0, -40)),
    "top": ((0, 330, -15.8), (0, 0, -15.85)),
}


def main():
    out = ROOT / "qa" / TAG
    out.mkdir(parents=True, exist_ok=True)
    for name, (eye, look) in VIEWS.items():
        os.environ["STUDIO_SHOT"] = str(out / f"{PREFIX}{name}.png")
        for _ in range(2):  # twice: sign boards (SurfaceGuis) draw one frame after the camera first sees them
            r = studio.call("screen_capture", {"capture_id": name, "camera_position": list(eye), "look_at_position": list(look), "datamodel_type": "Edit"})
        print(name, str(r)[-70:], flush=True)


if __name__ == "__main__":
    main()
