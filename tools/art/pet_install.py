"""Coordinator: install the generated Day 2 pets (qa/pets_v2/meshes.json) as Assets.Pets templates through
tools/gates/pet_install.luau.
    python tools/art/pet_install.py [Id[=yawDeg] ...]   (no ids = every generated pet)
yaw defaults to 0. generate_mesh facing varies per result (2026-12-07: 3 of 16 came out facing +Z), so check every
install with tools/pet_check.py. On a re-run of an installed pet the yaw is added to its current turn, so `MoonRabbit=180` flips it again and `MoonRabbit=0` only rescales."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
meshes = json.loads((ROOT / "qa" / "pets_v2" / "meshes.json").read_text())
args = sys.argv[1:] or list(meshes)
todo = {}
for a in args:
    pid, _, yaw = a.partition("=")
    todo[pid] = dict(meshes[pid], yaw=float(yaw or 0))
code = (ROOT / "tools" / "gates" / "pet_install.luau").read_text(encoding="utf-8")
print(studio.run(code.replace("__MAP__", json.dumps(todo)), "Edit"))
