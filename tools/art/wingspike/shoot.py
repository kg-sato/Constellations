"""wingspike shoot (coordinator, THROWAWAY spike 2026-12-07): stage spike wings on R15 avatars and capture them.
  python tools/art/wingspike/shoot.py '<json list of {name, src, offset, rot, scale}>'
Avatars stand 24 studs apart at y 300 facing -Z; per avatar: back, 3/4 back and front captures into qa/wingspike/."""
import json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import studio  # noqa: E402

OUT = ROOT / "qa" / "wingspike"


def main():
    items = json.loads(sys.argv[1])
    spec = []
    for i, it in enumerate(items):
        spec.append(dict(src=it["src"], pos=[i * 24, 300, 0], yaw=0, offset=it.get("offset", [0, 0.8, 0.9]),
                         rot=it.get("rot", [0, 0, 0]), scale=it.get("scale", 1)))
    code = (HERE / "stage.luau").read_text(encoding="utf-8").replace("__SPEC__", studio.lstr(json.dumps(spec)))
    print(studio.run(code))
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, r"C:\Users\kgsat\Documents\Roblox\tools\studio_window.py", "9"], capture_output=True)
    for i, it in enumerate(items):
        x = i * 24
        for view, cam in (("back", [x, 302.5, 17]), ("q34", [x + 12, 303, 12]), ("front", [x, 301.5, -15])):
            n = f"{it['name']}_{view}"
            os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
            studio.call("screen_capture", {"capture_id": n, "camera_position": cam, "look_at_position": [x, 301.5, 0]})
            print("shot", n)


if __name__ == "__main__":
    main()
