"""CloudSlime of plates (docs/VOXEL_LOOK.md, 8h): one great soft heap of jelly: a dome in wide steps that grows broader to the ground and runs out into a puddle with three tongues; shoulders and arms are heaps of their own
with a gap under the arm, the hands rest on the ground; round puffs of cloud lie on its head and shoulders; one light burns in its breast.    python tools/art/beasts_plates/CloudSlime.py"""
import numpy as np
from _plates import A, Pet, frame

VIEW, HEAD = 34, ((-.13, -1.3, 3.75), 1.9)
POSES = {"wobble": {"Body": (0, 4, 0), "Head": (6, 0, 8), "ArmL": (-14, 0, 0), "ArmR": (12, 0, 0)},
         "attack": {"Head": (-10, 0, 0), "Jaw": (14, 0, 0), "ArmL": (-26, 0, 0), "ArmR": (-26, 0, 0)}}
TONES = dict(jelly=(255, 92, 162), berry=(216, 20, 104), face=(255, 92, 162), brow=(216, 20, 104), deep=(112, 10, 108), cloud=(248, 250, 255), mist=(196, 216, 250), mouth=(96, 10, 104), ice=(90, 226, 255), fang=(250, 250, 248))
LIGHT = (130, 240, 255)


def heap(p, part, o, eggs, h=.24, tone="jelly", low=0.0, power=2.8):
    """round lumps that grow together, in steps of one square where they are steep and of several where they are flat; low = where the ground cuts them. eggs = ((x, y, z), (half width, depth, height)[, tone])"""
    b = p.block(part, o, None, h)
    for c, r, *t in eggs:                                   # centres and sizes in whole squares: then no small pad stands on the middle of a side
        c, r = np.round(A(c) / h) * h, (np.floor(A(r) / h + .5) + .1) * h
        b.egg(c, r, t[0] if t else tone, power=power)
    return b.box((-99, 99), (-99, 99), (-99, low - b.o[2]), 0, cut=True)


def build():
    p = Pet("CloudSlime", TONES, .12)
    m = p.mid
    def cloud(part, o, puffs):
        """round puffs of cloud, balls in steps: ((x, y, z), half their size); brighter than all else"""
        o = A(o)
        def tint(name, V, N):                               # noqa: E306
            u = np.clip((V[:, 2:] - o[2] + .5) / 1.4, 0, 1)
            return (p.hue("mist") * (1 - u) + p.hue("cloud") * u) * (.55 + .45 * p.plain("255,255,255", V, N) / 255)
        for c, k in puffs:
            p.block(part, o + c, None, .19, tint).egg((0, 0, 0), (np.floor(A(k) / .19 + .5) + .1) * .19, "cloud", power=2.3)

    # the heap, the deeper of the two pinks
    round_ = lambda k, of=lambda w: 1: A([(k * np.cos(w) * of(w), k * .92 * np.sin(w) * of(w)) for w in np.linspace(0, 2 * np.pi, 61)[:-1]])                          # noqa: E731
    flat = lambda z, h: p.block("Body", (m, .15, z), A([(0, 0, 1), (1, 0, 0), (0, 1, 0)]).T, h)                  # noqa: E731    a plate that lies: (up, to its left, behind)
    b, z = flat(0, .24), 0
    for high, k in ((.48, 2.16), (.48, 1.92), (.72, 1.70), (.96, 1.48), (.48, 1.30), (.24, 1.08), (.24, .80)):     # wide steps: high ones where it is steep, low ones where it is flat
        b.outline((z, z + high), round_(k), "berry")
        z += high
    tongue = lambda w: 1 + sum(k * np.exp(-(((w - at + np.pi) % (2 * np.pi) - np.pi) / .26) ** 2) for at, k in ((4.95, .36), (.75, .34), (2.5, .30)))                    # noqa: E731
    flat(0, .22).outline((0, .22), round_(2.36, tongue), "berry")
    # its core: a round window in the breast with the light in it
    o, F = A(m, -1.20, 1.98), frame((0, 0, 1), (0, 1, 0))
    p.block("Body", o, F, .12).box((-.60, .60), (-.12, .5), (-.36, .36), 0, "jelly").box((-.36, .36), (-.12, .5), (-.60, .60), 0, "jelly").box((-.48, .48), (-.12, .5), (-.48, .48), 0, "jelly")
    p.light("BodyGlow", LIGHT, o, F, .12).box((-.36, .36), (-.24, .2), (-.24, .24), 0).box((-.24, .24), (-.24, .2), (-.36, .36), 0)
    for s, t in ((1, "L"), (-1, "R")):
        # an arm: the heap of its shoulder, the upper arm, a thick forearm that grows to the hand, four round fingers
        a, k = p.hinge["Arm" + t], p.spot["Fist" + t] * (1, 1, 0)
        c = A(m + s * 1.98, .05, 3.08)
        e = (c + k + (0, .3, .4)) / 2 + (s * .16, .12, -.10)
        heap(p, "Arm" + t, (0, 0, 0), ((c, (.84, .88, .80)), (e, (.70, .74, .98)), (k + (0, .10, .38), (.94, .90, .62))), h=.2, power=2.4)
        q = p.block("Arm" + t, k + (0, 0, .04), None, .09)
        for x, y in ((-.60, -.95), (0, -1.10), (.60, -.95)):                                                        # thick fingers, round in steps
            q.box((x - .27, x + .27), (y, 0), (0, .45), 0, "jelly").box((x - .18, x + .18), (y, 0), (0, .54), 0, "jelly").box((x - .18, x + .18), (y - .09, 0), (0, .36), 0, "jelly")
        q.box(sorted((-s * 1.08, -s * .6)), (-.36, .18), (0, .36), 0, "jelly").box(sorted((-s * 1.17, -s * .6)), (-.27, .09), (0, .27), 0, "jelly")
        cloud("Puff" + t, p.hinge["Puff" + t] + (s * .46, 0, .16), (((0, 0, 0), (.92, .90, .70)),))
    # the head: low and broad between its shoulders, a great under jaw
    b = heap(p, "Head", (m, -1.0, 3.90), (((0, 0, 0), (1.14, 1.10, .78)), ((0, -.10, -.18), (1.10, 1.02, .52))), h=.13, tone="face").box((-9, 9), (-9, 9), (-9, -.45), 0, cut=True)
    p.eye(b, (m + .60, -1.90, 3.98), (.42, -1, .06), .80, (47, 216, 239), slant=15, brow=3.4, beam=2)
    for q in (p.cells["Head"][-1], p.cells["Head"][-3]):    # short brows: they end where the eye ends
        q.ops = [(k, A([np.clip(v[0], -6.2 * q.h, 6.2 * q.h), *v[1:]]) if k == "box" else v, *rest) for k, v, *rest in q.ops]
    j = heap(p, "Jaw", (m, -1.16, 2.98), (((0, 0, 0), (1.22, 1.10, .50)),), h=.13, tone="face").box((-9, 9), (-9, 9), (.20, 9), 0, cut=True)
    j.egg((0, 0, .25), (1.0, .90, .24), "cut", True)
    p.block("Jaw", (m, -1.16, 2.98), None, .13).egg((0, 0, 0), (1.04, .92, .14), "mouth", power=2.25)
    p.block("Head", (m, -1.0, 3.45), None, .13).egg((0, 0, 0), (1.0, .95, .16), "mouth", power=2.25)
    down, up = frame((0, 0, 1), (0, 1, 0)), frame((0, -.12, 1), (0, 1, 0))
    peg = ((.62, 1), (.38, .74))
    for s in (1, -1):
        for x, y, long in ((.62, -1.76, .42), (.21, -1.94, .34)):
            p.fang("HeadFace", (m + s * x, y, 3.50), down, long, .30, lean=0, bend=0, steps=peg)
        p.fang("JawFace", (m + s * .88, -1.76, 3.14), up, .60, .36, True, tones=("ice", "ice", "fang"), lean=0, bend=6, steps=((.5, 1), (.28, .78), (.22, .52)))
    p.speck("HeadGlow")
    # the crown: a great puff of cloud and a smaller one on each side of it
    cloud("Crown", (m, -.80, 4.95), (((0, .10, .28), (1.10, 1.0, .98)), ((1.12, .0, .02), (.70, .68, .62)), ((-1.10, -.08, -.04), (.64, .64, .58))))
    return p


if __name__ == "__main__":
    build().save()
