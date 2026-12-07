"""Coordinator only: rebuild the world in Edit with the uploaded stud textures.
  python tools/build_world.py [Hub Plots Corridor Biomes Lighting ...]   (no names = everything)"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
opts = {"TextureIds": json.loads((ROOT / "assets" / "textures" / "uploads.json").read_text(encoding="utf-8"))}
if sys.argv[1:]:
    opts["Only"] = sys.argv[1:]
code = (ROOT / "tools" / "gates" / "build_world.luau").read_text(encoding="utf-8")
print(studio.run(code.replace("__OPTS__", json.dumps(opts), 1), "Edit"))  # first placeholder only: line 8 compares to it
