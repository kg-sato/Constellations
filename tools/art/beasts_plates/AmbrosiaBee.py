"""AmbrosiaBee of plates (docs/VOXEL_LOOK.md, 8h): a bee that hangs in the air: one large banded hind body with honey in its grooves, a cream collar of plates, a crown of three cells of honeycomb, four wings with
two broad stripes. No lance, no shield, no fur.    python tools/art/beasts_plates/AmbrosiaBee.py"""
import numpy as np
from _plates import A, Line, Pet, along, frame, turn, unit

VIEW, HEAD = 38, ((0, -1.3, 6.4), 1.75)
POSES = {"fly": {"WingL": (0, -24, 0), "WingR": (0, 24, 0), "UnderL": (0, -16, 0), "UnderR": (0, 16, 0), "Tail": (6, 0, 0), "Leg1L": (10, 0, 0), "Leg2R": (-10, 0, 0), "Head": (4, 0, 8)},
         "attack": {"Body": (14, 0, 0), "Tail": (-25, 0, 0), "Head": (-12, 0, 0), "ArmL": (-20, 0, -12), "ArmR": (-20, 0, 12), "WingL": (0, 20, 10), "WingR": (0, -20, -10), "EarL": (-8, 0, 0), "EarR": (-8, 0, 0)}}
TONES = dict(gold=(255, 170, 28), ember=(232, 104, 26), brown=(92, 46, 40), rust=(176, 84, 36), face=(255, 176, 40), brow=(96, 40, 34), deep=(56, 26, 30), cream=(255, 234, 190), amber=(238, 124, 28), claw=(255, 150, 40), honey=(255, 214, 96))
LIGHT, PALE = (255, 190, 48), (255, 232, 164)         # honey, and the paler light of its wings
CALM = dict(edge=None, dull=.80, shine=.12)


def plane(out, up):
    """the frame of a sheet: (through it, outwards, up in it)"""
    d = unit(A(out))
    u = unit(A(up) - d * (A(up) @ d))
    return np.stack([np.cross(d, u), d, u], 1)


def inset(P, d):
    """an outline drawn in by d on every side, also where it bends inwards: the heart of a wing whose rim is as wide everywhere"""
    P = A(P)
    e = unit(np.roll(P, -1, 0) - P)
    n = np.c_[-e[:, 1], e[:, 0]] * np.sign((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum())
    m = np.roll(n, 1, 0)
    return P + (n + m) * d / np.maximum(1 + (n * m).sum(1, keepdims=True), .45)


def streak(p, b, part, colour, P, tone):
    """a stripe of light in any outline on both sides of a sheet b that fin() made, with a dark border: fin() itself only draws straight ones"""
    b.stripe((-9, 9), inset(P, -b.h * 1.05), tone)
    for e in (1, -1):
        p.light(part, colour, b.o + b.R @ A(e * 1.5, .07, .09) * b.h, b.R, b.h).outline((0, b.h) if e > 0 else (-b.h, 0), P)


def bar(a, z, y, w, h):
    """a broad bar from a to z round the height y, half as wide as w, its ends one square narrower"""
    q = [(a, w - h), (a + h, w - h), (a + h, w), (z - h, w), (z - h, w - h), (z, w - h)]
    return A([(x, y + v) for x, v in q] + [(x, y - v) for x, v in q[::-1]])


def oval(d, back):
    """the frame of a trunk along d, its third axis as near to back as it can be"""
    d = unit(A(d))
    b = unit(A(back) - d * (A(back) @ d))
    return np.stack([np.cross(d, b), d, b], 1)


def claws(p, part, e, out, tone, long=.5, wide=.2, spread=(-30, 0, 30), up=(0, 0, 1), bend=14):
    """blunt claws that stand out from the end e of a limb towards out, bent down away from up"""
    for y in spread:
        a = np.radians(y)
        w = unit(np.cos(a) * unit(out) + np.sin(a) * unit(np.cross(up, unit(out))))
        p.fang(part, A(e), frame(-w, -A(up)), long, wide, tones=(tone,), lean=0, bend=bend)


def leg(p, part, *places, wide, tones, knee=1.12, **more):
    """a jointed insect's leg in one part: places = its joints, wide = half its width at each of them, one plate a stretch and a ball in every joint"""
    for i, (a, b) in enumerate(zip(places, places[1:])):
        d = unit(A(b) - a)
        w = wide[i] * (knee if i else 1)
        p.joint(part, a, w * (.94 if i else 1.02), along(a, b), tones[i] + "*.72")
        p.limb(part, A(a) - d * w * .3 * bool(i), b, w, wide[i + 1], tones[i], 1, ball=False, **{**CALM, **more})


def stride(p, upper, lower, a, k, f, wide, tones, rim, claw, toe, apex=1.5):
    """a leg to stand on: a thick thigh from the hip a to the knee k, a knee that stands out (apex = how far), a thin shin, a foot on the ground at f with two block claws that point to toe.
    wide = half the width of (thigh, shin, foot), tones = their colours; each plate has one groove behind it, dark there, and one pale edge in front"""
    a, k, f, (thigh, shin, foot) = A(a), A(k), A(f) * (1, 1, 0), wide
    d, e = unit(k - a), unit(f + (0, 0, foot) - k)
    plate = lambda part, q, z, w0, w1, tone: p.limb(part, q, z, w0, w1, tone, 1, ball=False, gap=1, edge=rim, dull=.60, shine=.20, h=max(.06, w1 / 2.5))          # noqa: E731
    p.joint(upper, a, thigh * .84, along(a, k), tones[0] + "*.6")
    plate(upper, a, k - d * thigh * .95, thigh * .84, thigh, tones[0])
    out = unit(d - e)                                       # the knee points away from both
    side = unit(np.cross(d, e))
    b = p.block(lower, k, np.stack([side, out, np.cross(side, out)], 1), thigh / 3)
    b.box((-thigh * 1.1, thigh * 1.1), (-thigh, thigh * .8), (-thigh * .8, thigh * .8), 0, tones[0] + "*1.18").box((-thigh * .6, thigh * .6), (0, thigh * apex), (-thigh * .6, thigh * .6), 0, tones[0] + "*1.18")
    q = lambda z: k + (f - k) * (1 - z / k[2])               # noqa: E731    where the shin is at a height
    p.joint(lower, q(foot * 2.2), shin * .9, along(k, f), tones[1] + "*.6")
    plate(lower, k + e * thigh * .8, q(foot * 2.5), shin, shin, tones[1])
    T = plane(toe, (0, 0, 1))
    b = p.block(lower, f, T, foot / 3)                      # through it = to its side, outwards = to the toes, up
    b.box((-foot, foot), (-foot, foot), (0, foot * 2.2), 0, tones[2]).box((-foot * 1.33, foot * 1.33), (foot * .3, foot * 1.8), (0, foot * 1.33), 0, tones[2] + "*1.2")
    for s in (1, -1):
        w = unit(T[:, 1] + T[:, 0] * s * .22 - (0, 0, .10))
        p.fang(lower, f + T @ A(s * foot * .72, foot * 1.6, foot * .72), frame(-w, (0, 0, -1)), foot * 2.6, (foot * 1.05, foot * 1.1), tones=(claw,), lean=0, bend=10)


def build():
    p = Pet("AmbrosiaBee", TONES, .11)
    p.fade["gold"] = "ember", (0, 0, 2.6), (0, 0, .7)
    # the hind body: a full oval that hangs down under it, two brown belts on gold, honey in its grooves, and the sting that points forward
    foot, top = A(0, 1.30, .72), A(0, .30, 3.98)
    R, full = oval(top - foot, (0, 1, .4)), ((0, .62), (.10, .98), (.22, 1.22), (.36, 1.38), (.52, 1.42), (.68, 1.36), (.82, 1.16), (.93, .86), (1, .60))
    st = lambda u: (foot * (1 - u) + top * u, R, np.interp(u, *zip(*full)) * 1.03, np.interp(u, *zip(*full)))                    # noqa: E731
    cut = (0, .17, .43, .57, .86, 1)
    p.row("Tail", [st(u) for u in cut], lambda i: ("brown", "gold")[i % 2], h=.21, rc=.62, core=lambda i: ("TailGlow", LIGHT), gap=lambda i: int(i > 0), **CALM,
          by=lambda i: [((u - cut[i]) / (cut[i + 1] - cut[i]), *st(u)[2:]) for u, _ in full if cut[i] < u < cut[i + 1]])
    p.horn("Tail", Line([(0, 1.25, .86, .62), (0, .55, .56, .44), (0, -.10, .32, .28), (0, -.74, .22, .17)], up=(0, -.3, -1)), 4, lambda i: "brown" if i < 3 else "amber", .44, -8, edge=None)
    # the chest in two plates, the collar in one of cream
    chest = lambda y, z, w, t, lean: (A(0, y, z), oval((0, -np.sin(np.radians(lean)), np.cos(np.radians(lean))), (0, 1, 0)), w, t)                                   # noqa: E731
    p.ring("Body", chest(.16, 3.72, .66, .60, 12), chest(-.02, 4.30, .96, .84, 20), "brown*.85", gap=0, h=.2, **CALM)
    p.ring("Body", chest(-.02, 4.28, 1.02, .92, 20), chest(-.34, 5.02, 1.12, .98, 26), "brown", h=.24, **CALM)
    p.ring("Body", chest(-.33, 5.00, 1.18, 1.04, 26), chest(-.66, 5.62, 1.00, .84, 30), "cream", h=.24, **CALM)
    p.speck("BodyGlow")
    # the head: a wide brow, a narrow face, jaws below
    b = p.block("Head", (0, -1.30, 6.02), None, .1)
    b.box((-.85, .85), (-.55, .65), (-.40, .60), 0, "face").box((-.65, .65), (-.55, .55), (-.70, -.3), 0, "face").box((-.45, .45), (-.75, 0), (-.80, .25), 0, "face").box((-.25, .25), (-.70, .6), (.2, .70), 0, "face*1.1").box((-.35, .35), (-.80, .1), (-1.0, -.60), 0, "brow")
    p.eye(b, (.80, -1.76, 6.18), (.75, -1, .06), .84, (239, 165, 37))
    for s in (1, -1):
        p.fang("HeadFace", (s * .46, -1.86, 5.36), frame((-s * .30, .10, .95), (-s, .2, 0)), .80, (.26, .30), tones=("brown", "brown", "amber", "amber"), lean=0, bend=22)
    # its crown: cells of a honeycomb, built together, the middle one high, those at the sides laid back round its head
    r = .60
    six = lambda k: A([(np.cos(np.radians(a)) * r * k, np.sin(np.radians(a)) * r * k) for a in range(0, 360, 60)])                                             # noqa: E731
    for x, z, w in ((0, 0, 0), (1.5, -.866, 24), (-1.5, -.866, -24)):
        c = turn(x=-10) @ (A(x * .5, 0, z) + turn(z=w) @ A(x * .5, 0, 0)) * r + (0, -.98, 7.50)
        R = turn(x=-10) @ turn(z=w) @ A([(0, 1, 0), (1, 0, 0), (0, 0, 1)]).T
        p.fin("Head", c, R, six(1.04), six(.78), rim="gold", tone="brown", h=.09)
        p.light("HeadGlow", LIGHT, c, R, .09).outline((-.27, .27), six(.52))
    p.block("Head", (0, -.94, 6.90), turn(x=-10), .09).box((-.36, .36), (-.16, .16), (-.5, .2), 0, "gold*.9")
    for s, t in ((1, "L"), (-1, "R")):
        # feelers with an elbow, as thick as fingers
        e = p.hinge["Ear" + t] + (s * .10, -.05, .10)
        p.horn("Ear" + t, Line([(*e, .17), (e[0] + s * .80, e[1] - .24, e[2] + .40, .17), (e[0] + s * 1.15, e[1] - .42, e[2] + .46, .17), (e[0] + s * 1.95, e[1] - .80, e[2] + .22, .14)], up=(0, -.6, 1)), 5, lambda i: "brown" if i < 4 else "amber", .30, 8, edge=None)
        # four wings
        for part, tip, up, line, bars in (("Wing", (3.77, 1.14, 2.15), (-.4, .1, 1), [(0, .20), (1.1, .62), (2.5, .86), (3.7, .76), (4.4, .30), (4.42, -.25), (3.7, -.85), (2.4, -.90), (1.1, -.52), (0, -.22)], [(1.08, 3.84, .24, .36), (1.56, 3.36, -.48, .18)]),
                                          ("Under", (3.18, 1.08, -.33), (0, .1, 1), [(0, .20), (1.0, .56), (2.2, .66), (3.1, .40), (3.35, -.10), (3.0, -.62), (1.9, -.80), (.8, -.50), (0, -.20)], [(.84, 2.88, 0, .36)])):
            line = A(line)
            b = p.fin(part + t, p.hinge[part + t] + (s * .10, .1, 0), plane((s * tip[0], *tip[1:]), (s * up[0], *up[1:])), line, inset(line, .16), rim="gold", tone="brown", h=.12)
            for q in bars:
                streak(p, b, "%s%sGlow" % (part, t), PALE, bar(*q, .12), "brown*.42")
        # six legs: the first pair raised like a fighter's fists
        a = p.hinge["Arm" + t]
        k, f = A(s * 1.72, -1.02, 4.58), A(s * 1.52, -2.02, 4.90)
        leg(p, "Arm" + t, a, k, f, wide=(.32, .27, .24), tones=("brown", "rust"))
        claws(p, "Arm" + t, f, (-s * .12, -1, .28), "claw", .60, .24, (-26, 26), up=(0, -.3, 1), bend=18)
        for q, k, f in (("Leg1", (1.34, -1.16, 3.86), (1.10, -1.44, 2.86)), ("Leg2", (1.42, -.62, 3.16), (1.24, -.96, 2.02))):
            leg(p, q + t, p.hinge[q + t], (s * k[0], *k[1:]), (s * f[0], *f[1:]), wide=(.27, .25, .20), tones=("brown", "rust"))
            claws(p, q + t, (s * f[0], *f[1:]), (0, -.25, -1), "claw", .54, .22, (-26, 26), up=(0, -1, 0), bend=-12)
        p.speck("Arm%sGlow" % t)
    return p


if __name__ == "__main__":
    build().save(spots=dict(LanceTip=A(-1.52, -2.5, 5.0), Sting=A(0, -1.13, .5)))
