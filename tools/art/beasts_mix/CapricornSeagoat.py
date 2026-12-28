"""CapricornSeagoat in the MIX look: the level pupils of a goat, forelegs of slanted blocks with silver cuffs, a dark nose, fins in clean panels, a pearl on each cuff"""
import importlib.util
import os

import numpy as np

import _fine as X
import beast_facets as F


def mate(pid):
    spec = importlib.util.spec_from_file_location("mix_" + pid, os.path.join(os.path.dirname(os.path.abspath(__file__)), pid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C, P = mate("StarclawCrab"), mate("PiscesTwins")            # their limbs of blocks, their fins
PUPIL, FIERCE, EYE = "wide", 1.0, 1.2
TILT = {"Head": 12, "Jaw": 29}
A = np.array
LIGHT = (240, 130, 255)
COAT = ((168, 176, 222), (214, 226, 250), (238, 246, 255))
SEA = ((8, 62, 84), (24, 128, 128), (110, 214, 200))


def before(b):
    P.again(b, "CapricornSeagoat", sail=P.sail, fin=None, scales=None)
    for s in "LR":
        C.skinless(b, "Arm" + s)
        C.skinless(b, "Fore" + s)
        knee = A((.86, -1.95, 4.15)) if s == "L" else A((-.86, -1.95, 3.70))
        for n in ("Fore" + s, "Fore" + s + "Glow"):         # the small greave: a cuff takes its place
            X.drop(b, n, lambda m, c, knee=knee: np.linalg.norm(m - knee) < .62)


def dress(b, M):
    for n in ("Coil2",):                         # one of its planes fell together with one of the body
        for v in b.pet.parts[n].verts:
            v.z += 0.02
    C.nose(b, M["Head"], (14, 66, 84))
    for tag, s, lift in (("L", 1, .55), ("R", -1, .10)):
        hip, knee = A((.66 * s, -1.05, 4.05)), A((.86 * s, -1.95, 3.60 + lift))
        R = F.turn((-38 if s > 0 else -14, 0, 0))
        spin = lambda q: (A(q, float) - knee) @ R.T + knee                                                       # noqa: E731, B023
        side = A((1.0, 0, 0))
        d = X.unit(knee - hip)
        ankle = spin(knee + (.02 * s, -.06, -1.16))
        q = X.unit(ankle - knee)
        b.put("Arm" + tag, C.bar(hip - d * .45, hip + d * .50, side, .50, .56, COAT, .92), C.bar(hip + d * .42, knee + d * .10, side, .39, .42, COAT, .86), studs=False)
        b.put("Fore" + tag, C.bar(knee - q * .34, knee + q * .34, side, .37, .37, COAT), C.bar(knee + q * .28, ankle, side, .27, .28, COAT, .90), studs=False)
        o = knee + q * .72                                  # the cuff lies slanted, as the leg does
        w = np.cross(side, q)
        ro = lambda t, g: X.square(o + q * t, side, w, .27 + g, .28 + g, .07)                                    # noqa: E731, B023
        dk, md, lt = X.tones("silver")
        a, m, l = X.tones(SEA)
        b.put("Fore" + tag, X.rings([ro(-.17, -.05), ro(-.17, .12), ro(-.11, .13), ro(-.10, .08), ro(.10, .08), ro(.11, .13), ro(.17, .12), ro(.17, -.05)], [md, lt, md, m, md, lt, md, dk], loop=True), studs=False)
        f = -w if w[1] > 0 else w
        set_, stone = C.lamp(o + f * .37, f, .12, LIGHT, "silver")
        b.put("Fore" + tag, set_, studs=False)
        b.put("Fore" + tag + "Glow", stone, studs=False)
