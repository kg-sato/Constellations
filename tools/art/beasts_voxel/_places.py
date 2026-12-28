"""_places: hinges, effect places and box of every creature in the units of its carved builder (tools/art/beasts/<Id>.py) -> places.json, which the kit reads. Run again when one changes:
    python tools/art/turn.py tools/art/beasts_voxel/_places.py"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path[:0] = [ART, os.path.join(ART, "beasts"), os.path.join(ART, "beasts_mix")]
import numpy as np  # noqa: E402

import beast_mix as BM  # noqa: E402
import studlib as S  # noqa: E402

out = {}
for f in sorted(glob.glob(os.path.join(ART, "beasts", "*.py"))):
    pid = os.path.basename(f)[:-3]
    if pid.startswith("_"):
        continue
    try:
        S.new_scene()
        b = BM.load(f, pid).build()
        v = np.vstack([[tuple(q) for q in p.verts] for p in b.pet.parts.values() if p.kind != "lid" and p.verts])
    except Exception as e:                                  # some files hold several creatures or none
        print("LEFT OUT", pid, type(e).__name__, e)
        continue
    r = lambda q: [round(float(x), 4) for x in q]                                                               # noqa: E731
    out[pid] = {"low": r(v.min(0)), "top": r(v.max(0)), "game": b.game, "hinges": {n: r(p.pivot) for n, p in b.pet.parts.items() if p.pivot is not None},
                "box": {n: [r(np.min([tuple(q) for q in p.verts], 0)), r(np.max([tuple(q) for q in p.verts], 0))] for n, p in b.pet.parts.items() if p.verts}, "spots": {n: r(q) for n, q in b.emit.items()}}
with open(os.path.join(HERE, "places.json"), "w") as f:
    f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(q, separators=(",", ":"))) for k, q in out.items()) + "\n}\n")
print("PLACES", len(out))
