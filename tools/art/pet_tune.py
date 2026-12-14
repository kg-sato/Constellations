"""pet_tune (Day 7): choose petkit.PITCH_K per pet, the finest build lattice that keeps the pet inside its triangle
cap (sculpt_pets.CAP) with about a tenth to spare. Builds each pet a few times into a scratch folder (no views) and
prints the PITCH_K dictionary to paste into petkit.py. Nothing in assets/ is written.
With the word keep (Day 10) it starts at the pet's present PITCH_K instead and goes up only as far as needed for the
cap and for limb_contract.py (same size and seat as Day 9), so a pet that only got separate legs keeps its look.

    python tools/art/pet_tune.py [keep] [Id ...]                       (bpy from pip, Blender 4.3+ / 5.x)
    blender -b --factory-startup -P tools/art/pet_tune.py -- [keep] [Id ...]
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
import pet_seats as PS     # noqa: E402
import limb_contract as LC  # noqa: E402

PS.OUT = SP.OUT

FILL = 0.9      # aim at this share of the cap
KMIN = 0.68     # never finer than this (lattice memory and build time)
KMAX = 1.12     # Day 10: the separate legs need more faces, so a pet at its cap may use cubes up to 12 % larger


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
        k2 = round(max(KMIN, min(KMAX, want)), 3)
        if abs(k2 - k) < 0.01:
            break
        k = k2
        t, cap = tris(pid, k)
        if t <= 0.97 * cap and (best is None or k < best[0]):
            best = (k, t)
    if best is None:
        best = (k, t)
    return best + (cap,)


def keep(pid):
    k = K.PITCH_K[pid]
    while True:
        t, cap = tris(pid, k)
        if t <= cap:
            PS.seat(pid)
            if LC.check(pid, SP.OUT):
                return k, t, cap
        k = round(max(k + 0.002, k * math.sqrt(t / cap) - 0.01), 3)
        if k > KMAX:
            return float("nan"), t, cap


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ids = [a for a in argv if a in K.BUILDERS] or [i for i in K.ORDER if i in K.BUILDERS]
    res = {}
    for pid in ids:
        k, t, cap = keep(pid) if "keep" in argv else tune(pid)
        res[pid] = k
        print("TUNE %-17s k %.3f  tris %5d / %5d" % (pid, k, t, cap), flush=True)
    print("PITCH_K = {" + ", ".join('"%s": %.3f' % (i, res[i]) for i in ids) + "}")


if __name__ == "__main__":
    main()
