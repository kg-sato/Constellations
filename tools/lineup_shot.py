"""Coordinator only: line up ReplicatedStorage.Assets.<Folder> models (tools/gates/lineup.luau) and capture them from the
front (and back for wings) into qa/shots/lineup_<tag>_<view>.png, then clear the lineup.
    python tools/lineup_shot.py <Folder> <tag> [Name,Name,...]"""
import os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
LUAU = (ROOT / "tools" / "gates" / "lineup.luau").read_text(encoding="utf-8")


def main():
    folder, tag = sys.argv[1], sys.argv[2]
    names = sys.argv[3] if len(sys.argv) > 3 else ""
    res = studio.run(LUAU.replace("__FOLDER__", folder).replace("__NAMES__", names))
    print(res.strip()[-120:])
    width = float(re.search(r"row width ([\d.]+)", res).group(1))
    dist = max(10.0, width * 0.42)  # ~100 deg horizontal FOV at 16:9
    views = {"front": -dist, "back": dist} if folder == "Wings" else {"front": -dist}
    for view, dz in views.items():
        os.environ["STUDIO_SHOT"] = str(ROOT / "qa" / "shots" / f"lineup_{tag}_{view}.png")
        r = studio.call("screen_capture", {"capture_id": f"{tag}_{view}", "camera_position": [0, 404 + dist * 0.18, 600 + dz],
                                           "look_at_position": [0, 403, 600]})
        print(view, r[-70:])
    print(studio.run(LUAU.replace("__FOLDER__", "CLEAR").replace("__NAMES__", "")).strip()[-40:])


if __name__ == "__main__":
    main()
