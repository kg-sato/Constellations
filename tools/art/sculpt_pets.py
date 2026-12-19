"""sculpt_pets (Day 6): the 24 Constellation pets as voxel-sculpted stud-blocky creatures (tools/art/sculpt.py).

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/sculpt_pets.py -- [Id ...] [noviews] [lineup]

No ids = every species that has a builder. Species live in tools/art/pets5/*.py (one file per section, see petkit.py).
Per species: assets/models/SculptPets/<Id>.glb + <Id>.json and qa/pets_v5/<Id>_views.png.
"lineup" (alone or after ids) renders qa/pets_v5/lineup_s1..s6.png, lineup_all.jpg and silhouettes.png from the GLBs
that exist (a species without a new GLB is left out).

The export contract is stud_pets.py's (same GLB nodes, JSON fields and StudUV v1), so tools/stud_pets_swap.py installs
these files unchanged. Each build is checked against the Day 4 pet of the same id (assets/models/StudPets/<Id>.json):
every old part must still be there with the same parent, kind and motion (new <Parent>Face / <Parent>Glow pieces are
fine), and the triangle count must be inside the Day 6 cap. Day 10: the old merged Legs / Feet part is replaced by one
part per leg, Leg<F|H><L|R>, with a lower Shin<F|H><L|R> on the four-legged walkers (petkit.leg1, leg2).
"""
import glob
import importlib.util
import json
import os
import re
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "pets5"))
import studlib as S          # noqa: E402
import petkit as K           # noqa: E402
from petkit import SPEC, ORDER  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.environ.get("SCULPT_OUT") or os.path.join(ROOT, "assets", "models", "SculptPets")
QA = os.environ.get("SCULPT_QA") or os.path.join(ROOT, "qa", "pets_v5")
OLD = os.path.join(ROOT, "assets", "models", "StudPets")
# Day 6 triangle caps (Day 4: 1,500, and 2,200 for Mythic and Secret). A stepped sculpture needs more faces than a few
# boxes; the caps keep a full hub (80 pedestal pets) near half a million pet triangles.
CAP = {"Common": 6000, "Uncommon": 6000, "Rare": 8000, "Epic": 8000, "Legendary": 9500, "Mythic": 12000, "Sacred": 12000, "Divine": 12000,
       "Celestial": 12000, "Eternal": 12000, "Cosmic": 12000, "Supreme": 12000, "Secret": 12000}  # Day 17: 13 rarities
CAP_DEFAULT = 8000

# One broken species file must not stop the others (several files are written at the same time).
BROKEN = {}
for folder in ("pets5", "pets11"):           # Day 11: a fat and cute builder in pets11 replaces the one in pets5
    for f in sorted(glob.glob(os.path.join(HERE, folder, "*.py"))):
        name = folder + "_" + os.path.splitext(os.path.basename(f))[0]
        try:
            spec = importlib.util.spec_from_file_location(name, f)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        except Exception:
            BROKEN[name] = traceback.format_exc()


LIMB = re.compile(r"^(Leg|Shin)([FH]?[LR])$")


def check(pid, data):
    """contract against the Day 4 pet; returns a list of problems"""
    bad = []
    limbs = {e["name"]: e for e in data["parts"] if e["name"].startswith(("Leg", "Shin"))}
    for n, e in limbs.items():
        m = LIMB.match(n)
        want = m and (("Body", "leg") if m[1] == "Leg" else ("Leg" + m[2], "shin"))
        if (e["parent"], e["motion"]) != want or (m[1] == "Shin" and "Leg" + m[2] not in limbs):
            bad.append("limb %s: parent %s, motion %s" % (n, e["parent"], e["motion"]))
    old_f = os.path.join(OLD, pid + ".json")
    if os.path.exists(old_f):
        old = {e["name"]: e for e in json.load(open(old_f))["parts"]}
        new = {e["name"]: e for e in data["parts"]}
        for n, e in old.items():
            if n not in new:
                if e["kind"] == "part" and not (n in ("Legs", "Feet") and limbs):
                    bad.append("part %s is missing" % n)
                continue
            for k in ("parent", "kind", "motion"):
                if new[n][k] != e[k]:
                    bad.append("%s.%s is %s, was %s" % (n, k, new[n][k], e[k]))
        for n, e in new.items():
            if n not in old and e["kind"] == "part" and not LIMB.match(n):
                bad.append("new articulated part %s (only Face / Glow pieces may be added)" % n)
    cap = CAP.get(data["rarity"], CAP_DEFAULT)
    if data["tris"] > cap:
        bad.append("%d triangles, cap %d" % (data["tris"], cap))
    for e in data["parts"]:
        if e["tris"] > 20000:
            bad.append("part %s has %d triangles (Roblox mesh limit 20,000)" % (e["name"], e["tris"]))
    return bad


def build(pid, views=True):
    S.new_scene()
    p = K.BUILDERS[pid]()
    K.emit_all(p)
    data = p.finish(OUT)
    bad = check(pid, data)
    print("PET %s tris %d (cap %d) h %.2f len %.2f w %.2f cube %.3f studs, %d studs  %s" % (
        pid, data["tris"], CAP.get(data["rarity"], CAP_DEFAULT), data["height"], data["length"], data["width"],
        getattr(p, "pitch", 0.1) * data["scale_from_design"], p.__dict__.get("studs", 0),
        "CONTRACT OK" if not bad else "CONTRACT FAIL: " + "; ".join(bad)))
    print("   parts " + ", ".join("%s %d" % (e["name"], e["tris"]) for e in data["parts"]))
    print("   lids " + ("; ".join(p.__dict__.get("lids", [])) or "none (no eye stamped onto a Face / Glow piece)"))
    if views:
        os.makedirs(QA, exist_ok=True)
        S.views_sheet(OUT, pid, os.path.join(QA, pid + "_views.png"))
    return data


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = [a for a in argv if a in SPEC]
    if not ids and "lineup" not in argv:
        ids = [i for i in ORDER if i in K.BUILDERS]
    for name, tb in BROKEN.items():
        print("BROKEN FILE pets5/%s.py (its species are skipped):" % name)
        print(tb)
    for pid in ids:
        if pid not in K.BUILDERS:
            print("SKIP %s (no builder yet)" % pid)
            continue
        try:
            build(pid, "noviews" not in argv)
        except Exception:
            print("BUILD FAILED %s" % pid)
            print(traceback.format_exc())
    if "lineup" in argv:
        import stud_lineup
        have = [i for i in ORDER if os.path.exists(os.path.join(OUT, i + ".json"))]
        stud_lineup.run(OUT, QA, have, SPEC)


if __name__ == "__main__":
    main()
