"""Aero Jet (tier 4) on the folding skeleton: a sailplane with broad wings. Sailcloth in white and coral, taut between steel spars, behind it a bank of wide robot
feathers, long and level, with bent-up tips and one jet a side.
python tools/art/turn.py tools/art/fold_aerojets.py        (docs/WING_RIG.md; always with VW_OUT_ROOT; drawn in the open pose: fold_flat.py)
It folds in two moves: the elbow lays the outer half down over the back, then the last third slides into the middle one and
the feathers close along the arm under the cloth. The jets turn with it and always blow downward."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fold_flat import *  # noqa: E402,F403
from fold_flat import main, mix, mixc, smooth, lathe, ww, Geo, WHITE, fw, rad  # noqa: E402
from fold_wings import pair  # noqa: E402

CLOTH, SHADE, SKY, BLUE = (250, 251, 255), (134, 162, 226), (96, 178, 255), (30, 92, 226)
CORAL, CORAL2 = (255, 92, 60), (206, 46, 50)
DARK = {CLOTH: SHADE, CORAL: CORAL2, SKY: (36, 112, 236), BLUE: (18, 44, 150)}
STEEL, HULL, NAVY = ((40, 52, 104), (126, 148, 212)), ((150, 166, 214), (252, 253, 255)), ((24, 30, 72), (74, 92, 160))
RED, BLUE2 = ((206, 48, 44), (255, 124, 88)), ((20, 66, 206), (96, 178, 255))
ARM, FORE, HAND, RAKE = 1.75, 2.6, 2.55, 0.42
#            hangs on, joint, angles of the first one, where along it, how deep, length, how far each slides in, half width, heights of the three
FEATHERS = (("Arm", "Arm", (-81, -62, -93), (0.45, 1.3), -1.45, 1.95, (0.4, 0.4), 0.5, (-0.3, -0.37)), ("Fore", "Elbow", (-70, -68, -92), (0.34, 1.2, 2.06), -1.1, 2.3, (0, 0.5, 1.1), 0.54, (0.08, 0.005, -0.07)),
            ("Hand", "Wrist", (-67, -66, -92), (0.36, 1.18, 1.98), -0.85, 1.95, (0.1, 0.6, 1.2), 0.5, (-0.28, -0.355, -0.43)))


@pair("AeroJets", tier=4, style="jet", tune=dict(Step=0.5, Dive=[-2, 30, -2, 0.2, 0.3, 0.26, 0.85, 0, 0, 0, 0]), jets=[("Jet", (0, 1.28, 0.74), 1.1)], tint=(46, 66, 120), glow=(70, 230, 255))
def aero(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(6, -10, 0), tuck=(12, 20, -14))
    K.bone("Arm", A, "Arm", (5, 42, 19), ARM)             # it lifts the elbow while it folds, so that the outer half swings over the ground
    K.bone("Fore", "Arm", "Elbow", (6, -8, -89), FORE, K.by["Arm"]["Tail"] + Vector((0, 0, 0.2)))
    K.bone("Hand", "Fore", "Wrist", (7, -7, -89), HAND, slide=(0, -2.5, 0))
    K.bone("Boom", A, "Arm", (-40, -20, -36), 3.9, slide=(0, -2.1, 0))
    K.finger("Hem", A, [(-84, -86, -88)], (2.6,), 1.0, ch="Hem")

    def on(up, s, t):                               # a place in a bone's own axes, in the drawn pose
        b = K.by[up]
        d = (b["Tail"] - b["Head"]).normalized()
        return b["Head"] + d * s + Vector((-d.y, d.x, 0)) * t
    K.bone("Jet", "Fore", "Wrist", (-90, -90, -90), 1.2, on("Fore", 1.75, -0.85))
    # the robot feathers: broad plates under the cloth that slide in when he folds; the outer ones steer with the hand
    for up, ch, a, s0, t0, l, back, w, h in FEATHERS:
        for i, s in enumerate(s0):
            K.bone(f"{up}{'abc'[i]}", up, ch, [a[0] + 4 * i, a[1] + 4 * i, a[2]], l - 0.1 * i, on(up, s, t0), slide=(0, -back[i], 0))
    K.finger("Tip", "Hand", [(59, 45, -62)], (1.75,), 0.0)
    K.bone("Web1", "Fore", "Web", (6, -8, -89), 0.6, on("Fore", 1.4, -0.9))
    K.bone("Web2", "Hand", "Web", (7, -7, -89), 0.6, on("Hand", 1.2, -0.7))
    L = W.loc

    def bar(name, pts, r, col, h=None, sec=ww.SOFT, **kw):
        """a tube on one bone through points (s, t, h) of its own axes"""
        W.stiff(name)
        W.tube(0, [L(name, *p) for p in pts], r, col, h, sec, sm=False, **kw)

    def spar(name, s0, s1, r0, r1):
        bar(name, [(s0 + (s1 - s0) * i / 3, 0, 0) for i in range(4)], lambda t: r0 + (r1 - r0) * t, STEEL, ramp=True)

    def collar(name, s, r, w=0.13, col=HULL):
        bar(name, [(s - w, 0, 0), (s - w * 0.6, 0, 0), (s + w * 0.6, 0, 0), (s + w, 0, 0)], lambda t: r * (0.86 if t in (0, 1) else 1), col, ramp=True)

    def dye(c, u):
        return mixc(mixc(c, DARK[c], 0.9 * (1 - smooth(0.02, 0.5, u))), DARK[c], 0.4 * smooth(0.8, 1, u))

    def sails(name, web, L0, chord, cuts, cols, h, puff, belly):
        """cloth in bays between raked battens; chord(s) = how deep it hangs there"""
        P = lambda s, u, z=0.0: (s + RAKE * u, -chord(s) * u, h + puff * sin(pi * min(1, u * 1.08) ** 0.75) + z)                               # noqa: E731
        for (s0, s1), c in zip(zip(cuts, cuts[1:]), cols):
            at_ = lambda v, s0=s0, s1=s1: s0 + (s1 - s0) * v                                                              # noqa: E731

            def fn(u, v, at_=at_):
                return L(name, *P(at_(v), u * (1 - 0.1 * sin(pi * v)), 0.07 * sin(pi * v) * sin(pi * u)))

            def tie(u, v, at_=at_):
                k = belly * sin(pi * u) * sin(pi * at_(v) / L0)
                return mix((1 - k, {name: 1.0}), (k, {web: 1.0}))
            W.cloth(fn, tie, 5, 2, 0.06, lambda u, v, c=c: dye(c, u))
        for i, s in enumerate(cuts):
            end = i in (0, len(cuts) - 1)
            w = 0.12 if end else 0.07
            k = 1.06 if end else 1.03
            bar(name, [P(s, u * k, 0.05) for u in (0, 0.3, 0.65, 1)], lambda t, w=w: w * (1 - 0.35 * t), STEEL if not end else HULL, lambda t, w=w: w * (1.5 - 0.6 * t), ramp=True)
        return P

    # the inner third: cloth between the arm, the body and the root of the middle part; it folds away behind that
    arm, low = [L("Arm", 0), L("Arm", ARM)], [L("Hem_1", 2.45), L("Boom", 3.9)]
    for i, c in enumerate((CLOTH, CLOTH)):
        def fn(u, v, i=i):
            q = (i + v) / 2
            p = arm[0].lerp(arm[1], q).lerp(low[0].lerp(low[1], q), u * (1 - 0.1 * sin(pi * v)))
            return p + Vector((0, 0, -0.16 * smooth(0, 0.25, u) + 0.06 * sin(pi * u) + 0.07 * sin(pi * v) * sin(pi * u)))

        def tie(u, v, i=i):
            q = (i + v) / 2
            top = {"Arm": 1.0} if q > 0.15 else {"Arm": q / 0.15, "0_1": 1 - q / 0.15}
            return mix((1 - u, top), (u * (1 - q), {"Hem_1": 1.0}), (u * q, {"Boom": 1.0}))
        W.cloth(fn, tie, 5, 2, 0.06, lambda u, v, c=c: dye(c, u))
        us = (0, 0.3, 0.65, 1.02)
        W.cord([fn(u, 0) + Vector((0, 0, 0.05)) for u in us], [tie(min(u, 1), 0) for u in us], lambda t: 0.08 - 0.03 * t, STEEL, lambda t: 0.11 - 0.05 * t, ww.SOFT, ramp=True)
    ch1, ch2 = (lambda s: 2.05 - 0.06 * s), (lambda s: 1.85 - 0.14 * s)
    sails("Fore", "Web1", FORE, ch1, (0, 0.87, 1.74, FORE), (CLOTH, CLOTH, CORAL), 0.17, 0.17, 0.5)
    sails("Hand", "Web2", HAND, ch2, (0, 0.85, 1.7, HAND), (CLOTH, SKY, BLUE), -0.2, 0.05, 0.4)
    for (up, ch, a, s0, t0, l, back, w, h), base in zip(FEATHERS, (HULL, HULL, BLUE2)):
        for i in range(len(s0)):
            n, z, L1 = f"{up}{'abc'[i]}", h[i], l - 0.1 * i
            cut = lambda c: L1 - c - 0.4                                                                   # noqa: E731,B023
            W.slab(n, [(0.05, 0.28), (0.4, w), (L1 - 0.58, w), (cut(0.58), -w), (0.4, -w), (0.05, -0.28)], z, z + 0.06, base, 0.02, ramp=True)
            W.slab(n, [(L1 - 0.5, w), (L1 - 0.12, w), (L1, w - 0.13), (cut(0.06), -w + 0.08), (cut(0.13), -w), (cut(0.5), -w)], z - 0.012, z + 0.072, RED, 0.03, ramp=True)
            bar(n, [(L1 - 0.54, w - 0.04, z + 0.03), (cut(0.54), -w + 0.04, z + 0.03)], 0.055, WHITE, 0.034, ww.BOX, cls=True)
    # spars: each slides into the one before it
    spar("Arm", -0.1, ARM + 0.05, 0.27, 0.25)
    spar("Fore", -0.15, FORE, 0.23, 0.2)
    spar("Hand", -0.05, HAND + 0.05, 0.155, 0.12)
    for n, s, r in (("Fore", 0.56, 0.29), ("Fore", FORE - 0.05, 0.29)):
        collar(n, s, r)
    for n, s0, s1, h, r in (("Arm", 0.8, ARM - 0.4, 0.265, 0.06), ("Fore", 0.75, FORE - 0.3, 0.225, 0.055), ("Hand", 0.15, HAND - 0.1, 0.14, 0.045)):
        bar(n, [(s0, 0, h), (s1, 0, h * 0.95)], r, WHITE, 0.04, ww.BOX, cls=True)
    # joints
    W.stiff("Fore")
    lathe(W, 0, L("Fore", 0), [(0.32, -0.26), (0.4, -0.18), (0.4, 0.32), (0.29, 0.42)], NAVY, 6, sm=False, ramp=True)
    lathe(W, 0, L("Fore", 0), [(0.21, 0.38), (0.21, 0.46), (0.12, 0.52)], WHITE, 6, sm=False, cls=True)
    bar("Arm", [(-0.22, -0.06, 0.02), (0.02, -0.05, 0.04), (0.42, -0.03, 0.03), (0.8, 0, 0)], lambda t: 0.32 + 0.16 * sin(pi * min(1, t * 1.25 + 0.12)), HULL, lambda t: 0.3 + 0.1 * sin(pi * min(1, t * 1.25 + 0.12)), ramp=True)
    bar("Arm", [(0.36, -0.035, 0.03), (0.52, -0.02, 0.02)], 0.475, RED, 0.415, ramp=True)
    tip(W, L)
    jet(W, L)
    return pack(K.wings[0]["At"])


def tip(W, L):
    """the bent-up end: one swept blade that goes on where the cloth stops"""
    lead = [(HAND - 0.06, 0.14, 0.0), (HAND + 0.5, 0.2, 0.06), (HAND + 0.92, 0.56, 0.24), (HAND + 1.13, 1.12, 0.52), (HAND + 1.2, 1.68, 0.8)]
    tail = [(HAND + RAKE - 0.1, -1.62, -0.1), (HAND + 1.05, -0.98, -0.02), (HAND + 1.55, -0.12, 0.18), (HAND + 1.66, 0.76, 0.48), (HAND + 1.3, 1.72, 0.8)]
    W.stiff("Tip_1")
    for i, c in enumerate((BLUE, CORAL, CORAL, CORAL)):
        a, b, p, q = (L("Hand", *x) for x in (lead[i], lead[i + 1], tail[i], tail[i + 1]))
        W.sheet(0, lambda u, v: a.lerp(b, v).lerp(p.lerp(q, v), u) + Vector((0, 0, 0.05 * sin(pi * u))), 2, 1, 0.13, lambda u, v: dye2(c, u), sm=False)
    W.tube(0, [L("Hand", *x) for x in lead], lambda t: 0.12 - 0.06 * t, STEEL, lambda t: 0.13 - 0.06 * t, ww.SOFT, sm=False, ramp=True)
    W.tube(0, [L("Hand", *x) for x in tail[1:]], 0.045, WHITE, 0.085, ww.BOX, sm=False, cls=True)


def dye2(c, u):
    return mixc(DARK[c], c, smooth(0, 0.6, u))


def jet(W, L):
    W.stiff("Jet")
    c, ax = L("Jet", 0, 0, 0.74), W.way("Jet", 1)
    turn = lambda prof, col, **kw: lathe(W, 0, c, prof, col, 10, ax, sm=False, **(kw or dict(ramp=True)))                    # noqa: E731
    turn([(0.34, -1.12), (0.45, -1.02), (0.5, -0.66)], HULL)
    turn([(0.5, -0.66), (0.52, -0.34)], RED)
    turn([(0.52, -0.34), (0.5, 0.36)], HULL)
    turn([(0.44, 0.36), (0.5, 0.46), (0.4, 1.12), (0.31, 1.12), (0.34, 0.8)], NAVY)
    turn([(0.33, 0.76), (0.3, 1.04), (0.14, 1.28)], WHITE, cls=True)
    turn([(0.27, -1.14), (0.32, -1.1)], WHITE, cls=True)
    W.box(0, L("Jet", -0.05, 0, 0.2), (0.26, 1.0, 0.6), STEEL, ramp=True)
    for s in (1, -1):                               # two fins on the hull
        W.slab("Jet", [(-0.1, s * 0.46), (0.42, s * 0.46), (0.86, s * 0.86), (0.62, s * 0.86)], 0.6, 0.72, RED, 0.02, ramp=True)


def pack(S):
    g = Geo()
    W = ww.Wing("Mount", lambda q: Vector((q[0], q[2], q[1])), {}, (46, 66, 120))
    ring = lambda k, d, h=1.0: [(0.56 * k * x, -0.34 + 0.98 * h * z, d) for x, z in ((-1, 0.62), (-0.6, 1), (0.6, 1), (1, 0.62), (0.8, -0.7), (0.4, -1), (-0.4, -1), (-0.8, -0.7))]          # noqa: E731
    ww.loft(W, g, [ring(1, -0.36), ring(1, -0.02), ring(0.84, 0.1)], HULL, ramp=True)
    ww.loft(W, g, [ring(0.46, 0.02, 0.84), ring(0.46, 0.2, 0.84), ring(0.34, 0.26, 0.78)], NAVY, ramp=True)
    ww.loft(W, g, [ring(0.16, 0.2, 0.62), ring(0.16, 0.31, 0.62)], (120, 238, 255))
    for s in (1, -1):
        lathe(W, g, (s * S.x, S.y, 0), [(0.42, -0.34), (0.5, -0.2), (0.42, 0.0)], NAVY, 8, sm=False, ramp=True)
    return g


if __name__ == "__main__":
    main()
