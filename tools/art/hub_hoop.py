"""hub_hoop (owner, 2026-12-29: "make small details ... higher quality"): the hoop of block cloud over the launch pad that he flies through at the start,
three of them in a row (WorldBuilder/Hub.luau, "BoostRing"). They were thin wire, then a circle of loose boxes, then blocks of random size pushed into each
other ("like knotted sausages"). Now an even wreath: fat round puffs of two sizes in turn, one after the other, and in every gap on the inner side a small one
in the sky's blue. One closed skin with the light of the game's clouds baked in. In the game's axes, its middle at the origin, he flies along Z.
    blender -b --factory-startup -t 4 -P tools/art/hub_hoop.py      then: python tools/hub_props_swap.py CloudHoop"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "tools", "art"))
import numpy as np  # noqa: E402

import blockkit as K  # noqa: E402
import studlib as S  # noqa: E402
from corridor_clouds import WHITE  # noqa: E402
from film_clouds import air  # noqa: E402
from relight import mark  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402

BLUE = ((96, 178, 244), (176, 228, 255))
R = 6.7
S.new_scene()
h = K.Heap(air(WHITE, 2 * R + 3, -R - 1.5, 1.35), bevel=.3)
N = 16
for i in range(N):
    a, big = 2 * math.pi * i / N, (3.15, 2.55)[i % 2]
    turn = (0, math.degrees(-a), 0)
    h.add((R * math.cos(a), 0, R * math.sin(a)), (big, big * .92, big * 1.04), turn)
    b = 2 * math.pi * (i + .5) / N
    h.add(((R - 1.0) * math.cos(b), 0, (R - 1.0) * math.sin(b)), (1.65, 1.95, 1.65), (0, math.degrees(-b), 0), BLUE)
v, f, col, nor = K.lit([h.mesh()], most=2.4, reach=2 * R, gain=1.5)[0]
print("triangles", len(f), "size", v.max(0) - v.min(0))
K.OUT = tempfile.mkdtemp()
K.export("CloudHoop", [{"name": "CloudHoop", "mesh": (v, f, col, nor)}])
glb = os.path.join(HERE, "assets", "models", "HubProps", "CloudHoop.glb")
shutil.copy(os.path.join(K.OUT, "CloudHoop.glb"), glb)
mark(glb)
shutil.rmtree(K.OUT)
g = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]   # Blender's Z up to the game's Y up
lo, hi = v.min(0), v.max(0)
json.dump({"CloudHoop": {"objects": ["CloudHoop"], "tris": len(f), "tris_per_object": {"CloudHoop": len(f)}, "centres": {"CloudHoop": g((lo + hi) / 2)}, "stud": {"CloudHoop": False},
                         "glow_color": None, "origin": "its middle", "uv": "none (vertex colours, light baked in)"}}, open(os.path.join(HERE, "assets", "models", "HubProps", "hub_hoop.json"), "w", encoding="utf-8"), indent=1)
S.lights()
import bpy  # noqa: E402
K.ortho((0, 0, 0), 20, 900, 900)
bpy.context.scene.render.filepath = os.path.join(HERE, "qa", "hub_props", "CloudHoop_views.png")
bpy.ops.render.render(write_still=True)
