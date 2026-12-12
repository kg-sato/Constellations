"""pet_tune (Day 7): choose petkit.PITCH_K per pet, the finest build lattice that keeps the pet inside its triangle
cap (sculpt_pets.CAP) with about a tenth to spare. Builds each pet a few times into a scratch folder (no views) and
prints the PITCH_K dictionary to paste into petkit.py. Nothing in assets/ is written.

    python tools/art/pet_tune.py [Id ...]                       (bpy from pip, Blender 4.3+ / 5.x)
    blender -b --factory-startup -P tools/art/pet_tune.py -- [Id ...]
"""
import contextlib
import io
import math
import os
import sys
import tempfile

os.environ.setdefault("SCULPT_OUT", os.path.join(tempfile.gettempdir(), "pet_tune_out"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculpt_pets as SP   # noqa: E402
import petkit as K         # noqa: E402

FILL = 0.9      # aim at this share of the cap
KMIN = 0.68     # never finer than this (lattice memory and build time)


def tris(pid, k):
    K.PITCH_K[pid] = k
    with contextlib.redirect_stdout(io.StringIO()):
        d = SP.build(pid, views=False)
    return d["tris"], SP.CAP.get(d["rarity"], SP.CAP_DEFAULT)


def tune(pid):
    k = 1.0
    t, cap = tris(pid, k)
    best = (k, t) if t <= cap else None
    for _ in range(4):
        want = math.sqrt(t / (FILL * cap)) * k
        k2 = round(max(KMIN, min(1.0, want)), 3)
        if abs(k2 - k) < 0.01:
            break
        k = k2
        t, cap = tris(pid, k)
        if t <= 0.97 * cap and (best is None or k < best[0]):
            best = (k, t)
    if best is None:
        best = (k, t)
    return best + (cap,)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ids = [a for a in argv if a in K.BUILDERS] or [i for i in K.ORDER if i in K.BUILDERS]
    res = {}
    for pid in ids:
        k, t, cap = tune(pid)
        res[pid] = k
        print("TUNE %-17s k %.3f  tris %5d / %5d" % (pid, k, t, cap), flush=True)
    print("PITCH_K = {" + ", ".join('"%s": %.3f' % (i, res[i]) for i in ids) + "}")


if __name__ == "__main__":
    main()
