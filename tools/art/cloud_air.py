"""cloud_air (owner, 2027-01-01: "the clouds now with the new shaders / lighting feel too solid / opaque"): the light baked into the films' clouds went so
deep into violet (half of their faces under 60 % white) that the game's own shade, laid over it once more, made blue stone of them. This lifts every
baked colour toward white by LIFT: the shade stays where it is and stays cool, it is only as light as in a cloud that lets light through.
    blender -b --factory-startup -P tools/art/cloud_air.py        after film_clouds.py and film_props.py have written their files new
Rewrites FilmClouds.glb (all) and FilmProps.glb (Wall.., Sea.., Head1) in assets/models/Cutscene once (a lifted file is marked);
then python tools/cutscene_swap.py FilmClouds FilmProps"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import relight as L  # noqa: E402

LIFT = .5
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "models", "Cutscene")
for name, mine in (("FilmClouds", ".*"), ("FilmProps", r"Wall\d|Sea\d|Head1")):
    path = os.path.join(DIR, name + ".glb")
    j, blob = L.read(path)
    if j["asset"].get("extras", {}).get("air"):
        print("AIR", name, "has it already")
        continue
    n = 0
    for node in j["nodes"]:
        if "mesh" in node and re.match(mine, node["name"]):
            for q in j["meshes"][node["mesh"]]["primitives"]:
                c = L.get(j, blob, q["attributes"]["COLOR_0"])
                c[:, :3] = 1 - (1 - c[:, :3]) * LIFT
                q["attributes"]["COLOR_0"] = L.put(j, blob, c, 5126, "VEC%d" % c.shape[1], 34962)
                n += 1
    L.write(path, j, L.pack(j, blob))
    j, blob = L.read(path)
    j["asset"]["extras"]["air"] = LIFT
    L.write(path, j, blob)
    print("AIR", name, n, "pieces")
