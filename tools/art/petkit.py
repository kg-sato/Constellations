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
    p = S.Pet(pid, rar, size, pal)
    p.pitch = pitch
    return p
