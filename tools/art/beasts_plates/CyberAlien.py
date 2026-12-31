"""CyberAlien of plates (docs/VOXEL_LOOK.md, 8h): the overlord of the aliens: a lean green body with four arms and the legs of a runner, a long skull swept back in five plates with light in its grooves, violet armour on
shoulders, breast and shins, a cape, and in its upper hands two thick stepped blades of light.    python tools/art/beasts_plates/CyberAlien.py"""
import numpy as np
from _plates import A, Line, Pet, along, frame, inner, turn, unit

VIEW, HEAD = 34, ((.4, -.9, 6.35), 1.9)
POSES = {"walk": {"Body": (3, 0, 4), "LegL": (-24, 0, 0), "ShinL": (18, 0, 0), "LegR": (22, 0, 0), "ShinR": (12, 0, 0), "ArmL": (14, 0, 0), "ArmR": (-14, 0, 0), "LowL": (-12, 0, 0), "LowR": (12, 0, 0), "Cape": (12, 0, 0), "Head": (0, 0, -8)},
         "attack": {"Body": (8, 0, 0), "Head": (-8, 0, 0), "Jaw": (16, 0, 0), "ArmL": (-24, 0, 10), "ForeL": (24, 0, 0), "ArmR": (-22, 0, -10), "ForeR": (20, 0, 0), "LowL": (-18, 0, 0), "LowForeL": (-20, 0, 0), "LowR": (-18, 0, 0), "LowForeR": (-20, 0, 0), "Cape": (18, 0, 0)}}
TONES = dict(green=(104, 220, 84), moss=(26, 128, 104), violet=(92, 52, 214), lilac=(150, 98, 246), night=(40, 24, 120), deep=(18, 38, 66), face=(116, 230, 94), brow=(80, 44, 200), claw=(226, 228, 250), mouth=(172, 14, 128), fang=(250, 250, 248))
LIGHT = (60, 255, 200)
UP = A([(-1, 0, 0), (0, 0, 1), (0, 1, 0)]).T                 # the frame of plates that lie on each other: along them is up, their back is behind


def build():
    p = Pet("CyberAlien", TONES, .1)
    m = p.mid
    calm = dict(edge=None, dull=.84, shine=.10)
    p.fade["green"] = "moss", (0, 0, 3.4), (0, 0, .9)
    # the trunk: hips, a slim waist, the breast like a wedge, the neck
    st = lambda y, z, w, front, behind: (A(m, y, z), UP, w, (front, behind))                                    # noqa: E731
    p.ring("Body", st(.12, 2.75, .62, .40, .42), st(.12, 3.45, .78, .46, .48), "violet", gap=0, **calm)
    p.ring("Body", st(.12, 3.42, .54, .36, .38), st(.06, 4.15, .60, .40, .40), "green", core=("BodyGlow", LIGHT), **calm)
    p.ring("Body", st(.06, 4.12, .84, .52, .50), st(-.02, 5.28, 1.22, .66, .62), "green", rc=.45, **calm)
    p.ring("Body", (A(m, -.10, 5.15), along((0, 0, 0), (0, -.55, .8)), .54, .46), (A(m, -.66, 5.95), along((0, 0, 0), (0, -.55, .8)), .50, .44), "green", gap=0, **calm)
    F = frame((0, 0, 1), (0, 1, 0))
    b = p.block("Body", (m, -.62, 4.72), F, .1)             # the plate on its breast with one sign of light
    b.box((-.9, .9), (-.15, .3), (-.1, .5), 0, "violet").box((-.7, .7), (-.15, .3), (-.3, 0), 0, "violet").box((-.4, .4), (-.15, .3), (-.6, -.2), 0, "violet")
    p.light("BodyGlow", LIGHT, (m, -.62, 4.72), F[:, [1, 2, 0]], .1).outline((-.25, .1), [(.40, -.74), (.40, -.44), (-.12, 0), (.40, .44), (.40, .74), (-.50, .03), (-.50, -.03)])
    def limb(part, a, b, wa, wb, tone, n=1, **how):
        """a limb with a joint of its own colour that does not stand out of it"""
        p.joint(part, a, float(np.min(wa)) * .92, along(a, b), tone="moss")
        return p.limb(part, a, b, wa, wb, tone, n, ball=False, **{**calm, **how})
    # legs: a thigh in two plates, the shin under a violet greave, a long foot on three toes
    for s, t in ((1, "L"), (-1, "R")):
        a, k = p.hinge["Leg" + t], p.hinge["Shin" + t]
        e = k + (s * .08, .86, -1.36)
        foot = A(e[0], e[1] - .62, 0)
        limb("Leg" + t, a, k + unit(k - a) * .10, (.50, .56), (.38, .42), "green", 2)
        limb("Shin" + t, k, e, (.36, .40), (.24, .27), "green")
        R = along(k, e)
        g = p.block("Shin" + t, k, R, .1).box((-.4, .4), (-.35, .75), (-.56, -.1), 0, "violet").box((-.3, .3), (.6, 1.05), (-.50, -.1), 0, "violet").box((-.3, .3), (-.55, -.2), (-.56, -.1), 0, "violet")      # noqa: F841
        p.light("Shin%sGlow" % t, LIGHT, k, R, .1).box((-.1, .1), (-.15, .65), (-.66, -.4), 0)
        limb("Shin" + t, e, foot + (0, .10, .26), (.24, .24), (.30, .20), "moss")
        f = p.block("Shin" + t, foot, None, .08).box((-.36, .36), (-.24, .40), (0, .32), 0, "moss")
        for x in (-1, 0, 1):
            f.box((x * .26 - .11, x * .26 + .11), (-.56 - .08 * (x == 0), -.1), (0, .24), 0, "moss")
            p.fang("Shin" + t, foot + (x * .26, -.52 - .08 * (x == 0), .13), frame((0, 1, -.12), (0, 0, 1)), .36, (.18, .20), tones=("claw",), lean=0, bend=10)

    def hand(part, o, R, open_):
        """a palm, three fingers and a thumb; R = (across the fingers, along them, out of its back). open_ = the fingers reach out with claws, else they close round a grip"""
        b = p.block(part, o, R, .08).box((-.28, .28), (-.10, .36), (-.13, .13), 0, "face")
        for x in (-1, 0, 1):
            if open_:
                b.box((x * .20 - .08, x * .20 + .08), (.3, .70), (-.13, .05), 0, "face")
                p.fang(part, b.at((x * .20, .66, -.04)), R @ A([(1, 0, 0), (0, 0, 1), (0, -1, 0)]).T, .44, .15, tones=("claw",), lean=8, bend=14)
            else:
                b.box((x * .20 - .08, x * .20 + .08), (.3, .56), (-.37, .13), 0, "face")
        return b
    for s, t in ((1, "L"), (-1, "R")):
        # the upper arms: a shoulder of violet, a bracer with light in its groove, the hand round the grip of a blade
        a, e = p.hinge["Arm" + t], p.hinge["Fore" + t]
        h, tip = (A(3.18, -.98, 5.20), A(4.72, -2.05, 7.72)) if s > 0 else (A(-2.52, -1.02, 4.12), A(-4.42, -2.42, 3.72))
        limb("Arm" + t, a, e, .42, .36, "green", 2)
        q = p.block("Arm" + t, a + (s * .26, .02, .30), turn(y=s * 18), .12)
        q.box((-.60, .60), (-.60, .60), (-.36, .24), 0, "violet").box((-.48, .48), (-.48, .48), (.1, .48), 0, "violet").box(sorted((s * .4, s * .72)), (-.48, .48), (-.48, .12), 0, "violet")
        p.light("Arm%sGlow" % t, LIGHT, q.o, q.R, .12).box(sorted((s * .5, s * .84)), (-.12, .12), (-.36, .0), 0)
        d = unit(h - e)
        limb("Fore" + t, e, h - d * .15, .34, .27, "green")
        w = [(e + d * u, along(e, h), .42, .42) for u in (.30, 1.0)]
        p.ring("Fore" + t, *w, "violet", gap=0, h=.1, **calm)
        c = unit(tip - h)                                   # the blade: thick, in broad steps, its back a violet beam
        B = frame(c, (-.35, -1, .3) if s > 0 else (.4, -1, 1))[:, [1, 2, 0]]
        long = np.linalg.norm(tip - h)
        hand("Fore" + t, h, _square(c, d), False)
        z = lambda P: A(P) * (long / 2.9, 1)                # noqa: E731, B023
        p.block("Fore" + t, h, B, .1).box((-.15, .15), (-.15, .5), (-.15, .15), 0, "night").box((-.25, .25), (.4, .6), (-.45, .45), 0, "violet")
        p.light("Fore%sGlow" % t, LIGHT, h, B, .13).outline((-.14, .14), z([(.55, -.36), (1.5, -.46), (2.3, -.40), (2.95, .18), (2.8, .32), (.55, .32)]))
        p.block("Fore" + t, h, B, .13).outline((-.20, .20), z([(.55, .18), (1.5, .18), (1.5, .44), (.55, .44)]), "violet")
        # the lower arms, slimmer, with open hands
        a, e, h = p.hinge["Low" + t], p.hinge["LowFore" + t], p.spot["Palm" + t] + (0, .28, .02)
        limb("Low" + t, a, e, .31, .27, "green")
        d = unit(h - e)
        limb("LowFore" + t, e, h, .30, .24, "green", 2, core=lambda i: ("LowFore%sGlow" % t, LIGHT), h=.08)                  # noqa: B023
        hand("LowFore" + t, h, _square(A(s, 0, .25), d), True)
    # the cape: one broad sheet with three points
    hem = A([(.1, .85), (-2.6, 1.25), (-4.45, 1.30), (-3.9, .62), (-4.75, .0), (-3.9, -.62), (-4.45, -1.30), (-2.6, -1.25), (.1, -.85)])
    d = unit((0, -1.75, 4.1))
    n = np.cross((1, 0, 0), d)
    p.fin("Cape", p.hinge["Cape"] + (0, .10, .05), np.stack([n, d, np.cross(n, d)], 1), hem, inner(hem, .92, (-.3, 0)), [((-1.6, e * .52), (-3.7, e * .74), .10, .24, "lilac") for e in (1, -1)], rim="lilac", tone="violet", h=.1)
    # the skull: five plates from the brow back to its end, light in two grooves, a violet ridge
    line = Line([(m, 1.72, 7.02, .40, .40), (m, 1.05, 7.34, .60, .58), (m, .15, 7.28, .76, .70), (m, -.65, 6.86, .84, .76), (m, -1.22, 6.40, .76, .66)], up=lambda s: (0, .4, 1))
    q = [line.at(u) for u in np.linspace(0, 1, 6)]
    for i, (a, z) in enumerate(zip(q, q[1:])):              # each keeps one size: a clear step from plate to plate
        size = [(a[j] + z[j]) / 2 for j in (2, 3)]
        p.h = np.linalg.norm(z[0] - a[0]) / max(2, round(np.linalg.norm(z[0] - a[0]) / .2)) / 2          # an even number of squares along a plate: with an odd one ring() lays the groove shut
        b = p.ring("Head", (*a[:2], *size), (*z[:2], *size), "face", core=("HeadGlow", LIGHT), gap=int(i in (2, 4)), h=.12, **calm)
        if i in (2, 4):                                     # its core of light ends where the plate ends
            core = p.cells["HeadGlow"][-1].ops[0][1]
            core[:, 0] = np.maximum(core[:, 0], -b.ops[0][1][:, 0].max())
    p.h = .1
    p.horn("Head", Line([(*(c + R[:, 2] * (t - .02)), .26, .16) for c, R, w, t in q], up=lambda s: (0, .4, 1)), 5, lambda i: "violet", .24, edge=None)
    o = p.hinge["Head"]
    b = p.block("Head", o, None, .1)
    b.box((-.70, .70), (-.8, .2), (-.3, .6), 0, "face").box((-.60, .60), (-1.1, 0), (-.3, .3), 0, "face").box((-.40, .40), (-1.4, -.5), (-.3, .2), 0, "face").box((.1, .3), (-1.5, -1.3), (-.1, .0), 0, cut=True, both=True)
    b.box((-.3, .3), (-1.2, .1), (-.4, -.2), 0, cut=True).paint((-9, 9), (-9, -.4), (-.31, -.2), "brow").paint((-.35, .35), (-1.31, -1.1), (-.15, .05), "deep")
    p.eye(b, (m + .66, -1.60, 6.12), (1, -.95, .04), .72, (47, 239, 185), slant=20, brow=3.0)
    p.block("Head", o, None, .1).box((-.45, .45), (-1.2, -.4), (.2, .7), 0, "face")
    J = turn(x=20)
    j = p.block("Jaw", p.hinge["Jaw"], J, .1)
    j.box((-.5, .5), (-.35, .3), (-.42, -.08), 0, "face").box((-.36, .36), (-.75, -.2), (-.42, -.08), 0, "face").box((-.22, .22), (-.6, .2), (-.24, .1), 0, cut=True).paint((-.25, .25), (-.65, .2), (-.38, -.22), "mouth")
    for s in (1, -1):
        p.fang("HeadFace", o + (s * .32, -1.24, -.26), np.eye(3), .46, .18)
        p.fang("JawFace", j.at((s * .28, -.62, -.1)), J, .34, .18, True)
    return p


def _square(x, y):
    """a frame whose first axis is x, whose second is as near to y as it can be"""
    x = unit(x)
    y = unit(A(y) - x * (A(y) @ x))
    return np.stack([x, y, np.cross(x, y)], 1)


if __name__ == "__main__":
    build().save()
