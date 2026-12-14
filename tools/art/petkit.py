"""petkit (Day 6): what a species file in tools/art/pets5/ imports. See tools/art/sculpt.py for the sculpting calls and
tools/art/sculpt_pets.py for how to run a build.

    from petkit import *

    @species
    def SkyChick():
        p = new_pet("SkyChick", pitch=0.125, beak=(255, 150, 40))     # extra palette keys by name
        B = p.part("Body", motion="breathe")
        v = sculpt(p, B)
        ...
        return p
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studlib as S                                                                   # noqa: E402,F401
from studlib import bolt_pts, star_pts, crescent_pts                                  # noqa: E402,F401
from sculpt import (sculpt, emit_all, face_on, pix, eyes, rich_ramp, s_ell, s_box, s_cap, s_cyl, s_fn,  # noqa: E402,F401
                    s_all)
from stud_pets import SPEC, ORDER                                                     # noqa: E402,F401

BUILDERS = {}

# Day 6, second pass: a real animal is slimmer than the mascot it replaces. The blueprint size sets the pet's larger
# side (height or length), so the long, low and narrow animals came out small beside the player and with a back too
# narrow for the rider who lands on the rarest pet. These grow the whole pet so it keeps the presence its rarity had.
GROW = {"PrismFox": 1.35, "SparkWolf": 1.4, "StormDragon": 1.3, "GalaxyShark": 1.3, "CosmicLion": 1.4, "NebulaDragon": 1.2,
        "RainbowPegasus": 1.1}


# Day 7 kit pass ("the pet models need work"): every pet is built on a finer lattice than it was authored on. A
# species file still gives its authored pitch to new_pet; the build pitch is that times PITCH_K (default 1), chosen per
# pet to use the triangle cap it has (sculpt_pets.CAP) with about a tenth to spare. Authored sizes keep their size:
# stamps (eyes, marks) are resampled, studs keep their size, and sculpt.FLOOR keeps limbs, fins and wings at least
# two authored cubes thick. tools/art/pet_tune.py measures these; re-run it after changing a species. Day 10 (separate
# legs) went up only where the cap or the Day 9 size asked for it (pet_tune.py keep): a small step here already moves
# cubes in a face.
PITCH_K = {"SkyChick": 0.769, "WindBunny": 0.770, "CloudPuppy": 0.888, "GoldenRobin": 0.894, "CloudSlime": 1.000,
           "PrismFox": 0.680, "SkyUnicorn": 0.680, "RainbowPegasus": 1.000, "SparkWolf": 0.680, "ThunderOwl": 0.810,
           "LightningGriffin": 0.941, "StormDragon": 1.000, "OrbitDrone": 0.931, "StarHamster": 0.827, "MechaDog": 0.703,
           "AstroCat": 0.769, "AlienJelly": 1.000, "MoonRabbit": 0.692, "CraterGolem": 1.014, "LunarWolf": 0.826,
           "GalaxyShark": 0.680, "CosmicLion": 1.031, "StarlightPhoenix": 0.910, "NebulaDragon": 1.025}

# The models these five shipped with (Day 7) have larger eyes than sculpt.EYE_GROW gives; a rebuild keeps them.
EYE = {"GalaxyShark": 1.25, "MoonRabbit": 1.25, "CraterGolem": 1.25, "LunarWolf": 1.25, "NebulaDragon": 1.25}

# Day 10: these need larger cubes to pay for their separate legs. Their head, jaw, ears and wings (sculpt.FINE) keep the
# Day 9 cube: there a step of one percent already moves an eye, hides the teeth or shortens a wing tip.
FINE_K = {"MechaDog": 0.680, "AstroCat": 0.745, "CraterGolem": 1.000, "LunarWolf": 0.769,
          "CosmicLion": 0.903, "NebulaDragon": 0.985}


def species(fn):
    BUILDERS[fn.__name__] = fn
    return fn


def new_pet(pid, pitch=0.125, **extra):
    """studlib.Pet with the PetsConfig colours as palette keys P, S, A (SPEC in stud_pets.py) plus `extra` keys.
    pitch = the cube size in design units. The finished pet is scaled so its larger side (height or length) is the
    blueprint size, so aim for 24 to 40 cubes along that side."""
    rar, size, _, P, Sc, A = SPEC[pid]
    pal = {"P": P, "S": Sc, "A": A}
    pal.update(extra)
    pal = {k: (v if isinstance(v, list) else rich_ramp(v)) for k, v in pal.items()}   # a list = your own four tones
    p = S.Pet(pid, rar, size * GROW.get(pid, 1.0), pal)
    p.pitch0 = pitch
    p.pitch = pitch * PITCH_K.get(pid, 1.0)
    if pid in FINE_K:
        p.fine_pitch = pitch * FINE_K[pid]
    if pid in EYE:
        p.eye_grow = EYE[pid]
    return p


# Day 10: every leg is its own hinged part. A hinge sits at a joint point of the limb, where its capsule ends in a ball;
# the parent carries the same ball (r = the limb's radius there), so the join is closed at every angle and the resting
# animal keeps its shape (a wider collar would show as a knob on every hip and knee).

def leg1(p, s, tag, pivot, r, pal):
    """a one-part leg Leg<tag><L|R> (tag "", "F" or "H") hinged on Body at pivot, where its radius is r. Returns its
    sculpt, still empty; .part takes studlib primitives (claws)"""
    part = p.part("Leg" + tag + ("L" if s > 0 else "R"), parent="Body", motion="leg", pivot=pivot)
    part.ball = r
    sculpt(p, "Body").ell(pivot, r, pal, keep=True)
    return sculpt(p, part)


def leg2(p, s, tag, pts, rads, pal, split=1):
    """a two-part leg through the joint points pts with radii rads; pal = one key or a list per segment.
    Leg<tag><L|R> (tag "F" or "H") hinges on Body at pts[0], Shin<tag><L|R> hinges on it at pts[split]. Returns (upper
    sculpt, lower sculpt): thigh shapes go on the first, paws and claws on the second. Points after pts[split] may be
    left out and drawn by the caller on the second."""
    def pk(i):
        return pal if isinstance(pal, str) else pal[i]
    u = leg1(p, s, tag, pts[0], rads[0], pk(0))
    lo = p.part(u.part.name.replace("Leg", "Shin"), parent=u.part.name, motion="shin", pivot=pts[split])
    lo.ball = rads[split]
    l = sculpt(p, lo)
    for i in range(len(pts) - 1):
        (u if i < split else l).cap(pts[i], pts[i + 1], rads[i], rads[i + 1], pk(i))
    return u, l
