"""IcefallKoi of plates (docs/VOXEL_LOOK.md, 8h): a koi that swims like a dragon, long and slim in one clear S: white with three large orange patches and a blue belly, great flowing fins of long rays in three clear bands,
orange at the root, then white, blue at the hem; two blue horns with tips of ice.    python tools/art/beasts_plates/IcefallKoi.py"""
import numpy as np
from _plates import A, Line, Pet, frame, turn, unit

VIEW, HEAD = 56, ((0, -2.8, 2.9), 1.75)
POSES = {"swim": {"Body": (-5, 0, 6), "Head": (5, 0, -8), "Tail": (0, 0, 14), "Tail2": (0, 0, 16), "FinL": (0, -18, 0), "FinR": (0, 18, 0)},
         "attack": {"Body": (10, 0, 0), "Head": (-14, 0, 0), "Jaw": (12, 0, 0), "Tail": (-10, 0, 0), "Tail2": (-16, 0, 0), "FinL": (0, 20, 16), "FinR": (0, -20, -16)}}
TONES = dict(white=(242, 244, 252), orange=(250, 98, 24), blue=(30, 92, 226), sea=(36, 60, 176), ice=(170, 226, 255), deep=(18, 34, 110), face=(246, 247, 253), brow=(236, 84, 20), gold=(255, 176, 36), mouth=(206, 30, 60), fang=(250, 250, 244))
LIGHT = (130, 240, 255)
# its middle line from the root of the tail fin to the back of the head: (x, y, z, half its width, half its height)
LINE = [(.12, 3.45, 2.20, .20, .26), (.26, 2.85, 1.98, .29, .37), (.08, 2.15, 1.94, .39, .47), (-.24, 1.38, 1.70, .48, .55), (-.06, .58, 1.18, .56, .61), (.24, -.22, .90, .61, .65), (.24, -.98, 1.04, .63, .67), (.06, -1.62, 1.62, .59, .65), (-.02, -2.10, 2.40, .50, .56), (-.02, -2.40, 2.95, .46, .50)]


BANDS = (("orange", .40, ((.55, .5), (.78, .5))), ("white", .34, ((.80, .45), (.92, .55))), ("blue", .26, ((1, .34), (.78, .26), (.5, .22), (.25, .18))))             # colour, share of the length, steps (width, share)


def veil(p, part, o, R, rays, h=.12, plain=None):
    """a flowing fin: a thin web and on it long rays, each of three plates that bend on from the one before: orange at the root, then white, blue at the hem, so that clear bands lie across the whole fin; between
    their ends are notches. rays = ((angle, length, half width, bend), ...), 0 degrees = straight outwards; plain = one colour for all of it"""
    ends = []
    for i, (a, long, wide, bend) in enumerate(rays):
        at = np.zeros(2)
        for k, (tone, share, steps) in enumerate(BANDS):
            w = np.radians(a + bend * (k - 1) / 2)
            d, z = A(np.cos(w), np.sin(w)), 0
            out = R[:, 1] * d[0] + R[:, 2] * d[1]
            b = p.block(part, A(o) + R @ A(0, *at), np.stack([np.cross(R[:, 0], out), R[:, 0], out], 1), h)
            for x, u in steps:
                n = max(1, round(u * share * long / h)) * h
                x, thick = max(.5, round(x * wide / h * 2) / 2) * h * 1.01, (2.6 - .5 * k - .5 * (i % 2)) * h
                b.box((-x, x), (-thick, thick), (z - (h if k and not z else 0), z + n), 0, plain or tone)
                z += n
            at = at + d * z
            if k == 1:
                ends.append(at - d * z * .8)
    P = A([(-.2, ends[0][1] * .4), *ends, (-.2, ends[-1][1] * .4)])
    far = max(q[1] for q in rays) * BANDS[0][1]
    p.block(part, o, R, h).outline((-.6 * h, .6 * h), P, plain or "white").stripe((-9, 9), [(far * np.cos(w), far * np.sin(w)) for w in np.linspace(0, 2 * np.pi, 25)[:-1]], plain or "orange")


def build():
    p = Pet("IcefallKoi", TONES, .1)
    x0 = p.mid = p.hinge["Head"][0]
    calm = dict(edge=None, dull=.86, shine=.08)
    at = lambda s: A([np.interp(s, np.linspace(0, 1, 400), c) for c in line.p.T])                               # noqa: E731
    line = Line(LINE, lambda s: (0, .45, 1))
    m, count = line.mark, 0
    patch = "oO.oOOo.oOOo"                                  # which plates bear an orange patch: O = all along its back, o = the half next to that one

    def plates(part, s):
        """white plates that keep half of their taper, the blue belly with bars of ice light, the patches of a koi over their backs"""
        nonlocal count
        q = [line.at(u) for u in s]
        for i, (a, z) in enumerate(zip(q, q[1:])):
            size = lambda e: [(a[j] + z[j]) / 2 + (e[j] - (a[j] + z[j]) / 2) * .45 for j in (2, 3)]              # noqa: E731, B023
            p.h = np.linalg.norm(z[0] - a[0]) / max(2, round(np.linalg.norm(z[0] - a[0]) / .2)) / 2          # an even number of squares along a plate: with an odd one ring() lays the groove shut
            b = p.ring(part, (*a[:2], *size(a)), (*z[:2], *size(z)), "white", gap=0, h=.12, band=dict(on="below", wide=.45, tone="ice", border="blue", ends=0, glow=(part + "Glow", LIGHT)), **calm)
            y, t = b.ops[0][1][:, 0], b.ops[0][1][:, 4].max()
            half, kind, side = y.max(), patch[count % len(patch)], 1 if patch[(count + 1) % len(patch)] == "O" else -1
            if kind != ".":
                for u, low in ((9, -.15), (0, .25)) if kind == "O" else ((0, .25), (.45, -.15)):
                    b.paint((-9, 9), (-9, 9) if kind == "O" else sorted((side * u * half, side * 9)), (low * t, 9), "orange")
            b.ops.insert(1, ("paint", A([(-9, 9), (-9, 9), (-9, -t * .62)]), 0, 2, "blue", None))
            count += 1
        p.h = .1
    plates("Tail2", np.linspace(0, m[3], 5))
    plates("Tail", np.linspace(m[3], m[5], 4))
    plates("Body", np.linspace(m[5], m[8], 6))
    for part, k in (("Tail2", 3), ("Tail", 5)):
        p.joint(part, line.at(m[k])[0], line.at(m[k])[2] * .70, line.at(m[k])[1], long=.6)
    p.joint("Head", line.at(.97)[0], .44, line.at(.97)[1], long=.7)
    # the fin of its back: three rays that rise from the hump of the S and lie back
    c, T = line.at(m[3] - .02)[:2]
    veil(p, "Tail2", c + T[:, 2] * .30, frame(T[:, 2], -T[:, 1]), ((74, 1.05, .22, -30), (46, 1.30, .23, -28), (20, 1.35, .22, -16)), h=.11, plain="blue")
    # two great fins at its sides, the tail fin twice as large and open, in two halves
    for s, t in ((1, "L"), (-1, "R")):
        veil(p, "Fin" + t, p.hinge["Fin" + t] + (s * .20, .05, -.05), frame((0, -.35, .95), (s * .86, .50, -.05)), ((52, 1.9, .26, -34), (26, 2.45, .29, -28), (0, 2.7, .30, -22), (-26, 2.45, .29, -16), (-52, 1.9, .26, -10)))
        veil(p, "Tail2", line.at(0)[0] + (s * .10, -.12, .02), frame((0, -.42, .9), (s * .42, .88, .16)), ((58, 2.1, .27, 16), (30, 2.65, .30, 10), (2, 2.85, .31, 0), (-26, 2.65, .30, -10), (-54, 2.1, .27, -16)))
    # the head: white, an orange patch on its crown that runs down the bridge; a blue lip
    R, o = turn(x=6), p.hinge["Head"]
    b = p.block("Head", o, R, .1)
    b.box((-.60, .60), (-.9, .4), (-.1, .8), 0, "face").box((-.50, .50), (-1.3, 0), (-.1, .5), 0, "face").box((-.40, .40), (-1.8, -1.0), (-.1, .3), 0, "face").box((-.40, .40), (-.7, .3), (.7, .9), 0, "orange")
    b.paint((-.40, .40), (-.91, .4), (.4, 9), "orange").paint((-.20, .20), (-1.5, 0), (.1, 9), "orange")
    b.box((.1, .3), (-1.9, -1.7), (.0, .2), 0, cut=True, both=True).paint((-.35, .35), (-1.71, -1.5), (-.05, .25), "deep")
    b.box((-.3, .3), (-1.6, .2), (-.3, .0), 0, cut=True).paint((-9, 9), (-9, -.3), (-.11, .0), "blue")
    p.eye(b, b.at((.57, -1.0, .40)), R @ A(1, -.95, .06), .76, (47, 216, 239), up=R @ A(0, 0, 1), slant=18, brow=3.2, beam=2)
    p.block("Head", o, R, .1).box((-.45, .45), (-1.4, -.6), (.5, .8), 0, "orange")
    J = R @ turn(x=22)
    j = p.block("Jaw", p.hinge["Jaw"], J, .1)
    j.box((-.5, .5), (-.5, .3), (-.45, -.05), 0, "face").box((-.38, .38), (-1.2, -.4), (-.45, -.05), 0, "face").box((-.25, .25), (-1.0, .2), (-.25, .2), 0, cut=True).paint((-.3, .3), (-1.05, .2), (-.4, -.24), "mouth").paint((-9, 9), (-9, -.1), (-.15, .1), "blue")
    for s in (1, -1):
        p.fang("HeadFace", b.at((s * .32, -1.62, -.06)), R, .48, .20)
        p.fang("JawFace", j.at((s * .28, -1.06, -.08)), J, .30, .18, True)
        # two horns, each with one branch; the two barbels of a koi, short and thick
        horn = Line([(x0 + s * .34, -1.78, 3.50, .20, .22), (x0 + s * .54, -1.40, 3.86, .17, .18), (x0 + s * .82, -.86, 4.08, .13, .14), (x0 + s * .98, -.36, 4.32, .08, .09)], up=lambda u: (0, -1, 1))
        p.horn("Head", horn, 5, lambda i: "blue" if i < 3 else "ice", .22, 6, edge=None, h=.06)
        c, T, w, _ = horn.at(.42)
        p.fang("Head", c, frame((s * .1, -.35, 1), (0, 1, 0)), .46, .22, True, tones=("blue", "blue", "ice", "ice"), lean=0, bend=6)
        barb = Line([(x0 + s * .36, -3.62, 2.52, .11, .11), (x0 + s * .74, -3.60, 2.36, .10, .10), (x0 + s * 1.08, -3.34, 2.10, .08, .08), (x0 + s * 1.24, -2.96, 2.0, .05, .05)], up=lambda u: (0, 0, 1))
        p.horn("Whiskers", barb, 5, lambda i: "gold", .15, 6, edge=None, h=.05)
    p.speck("HeadGlow", p.hinge["Head"] + (0, 0, .2)), p.speck("Pearl", p.hinge["Head"] + (0, 0, .76)), p.speck("PearlGlow", p.hinge["Head"] + (0, .1, .3))
    return p


if __name__ == "__main__":
    build().save(dict(TailTip=A(.12, 5.0, 2.55)))
