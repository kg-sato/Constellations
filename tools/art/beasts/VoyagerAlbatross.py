"""VoyagerAlbatross (Divine): a solar albatross. Four wings of golden panels on white arms, a dish like a sun behind its head, a beak like a probe.
MOVE: 2.4 s. It folds all four wings (.0 to .5); then WingL and WingR open (.5 to .9), Wing2L and Wing2R after them (.8 to 1.2), the tail fans out
(1.1 to 1.4), the dish (Dish) tilts forward and lights up (1.3 to 1.6), and it hangs in the light with slow, wide beats until 2.4.
EFFECT: a stripe of gold light (255, 204, 84) runs over the panels from the shoulder to the tips; a ring of blue light (60, 200, 255) from Core at 1.3
and three thin rings from Dish forward; slow gold sparks sink from TipL and TipR."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, flip, hull, loft, mix
from beasts import _mech as M
from beasts._dish import dish
from beasts._eye import eyes
from beasts._face import Face

LIGHT = (60, 200, 255)
WHITE, GOLD, NAVY = M.metal((254, 254, 255), (170, 182, 218)), M.metal((255, 214, 92), (206, 128, 26)), M.metal((56, 78, 150), (20, 28, 76))
CELLS = ((222, 140, 28), (246, 178, 46), (255, 208, 84), (255, 230, 132))


def unit(q):
    return np.asarray(q, float) / np.linalg.norm(q)


def panel(b, part, root, d, w, long, wide, m, slant=.16, cells=3, lift=0.0):
    """a wing feather of solar cells: a dark frame, golden cells on both sides, light along its cut end"""
    d = unit(d)
    w = unit(np.asarray(w, float) - d * (np.asarray(w, float) @ d))
    n = np.cross(w, d)
    o = np.asarray(root, float) + n * lift
    at = lambda x, y, z: o + w * x * wide / 2 + d * y * long + n * z                            # noqa: E731
    end = lambda x: 1 - slant * (x + 1) / 2                                                     # noqa: E731
    b.solid(part, [m(hull([at(x, y, z) for z in (-.045, .045) for x, y in ((-.62, 0), (.62, 0), (1, .14), (-1, .14), (1, end(1)), (-1, end(-1)))]))], NAVY)
    y0, step = .16, .78 / cells
    for i in range(cells):
        a, c = y0 + step * i + .012, y0 + step * (i + 1) - .012
        box = [(x, y * (end(x) + .0) / 1.0) for x, y in ((-.84, a), (.84, a), (.84, c), (-.84, c))]
        q = np.array(box)
        mid = q.mean(0)
        g = CELLS[min(i + (1 if cells < 3 else 0), 3)]
        b.solid(part, [m(hull([at(*p, z) for p in q for z in (-.062, .062)] + [at(*(mid + (p - mid) * (.80, .84)), z) for p in q for z in (-.092, .092)]))], M.metal(g, tuple(np.array(g) * .70)))
    b.solid(part + "Glow", [m(hull([at(x, end(x) + e, z) for x in (-.94, .94) for e in (-.012, .022) for z in (-.07, .07)]))], LIGHT)
    return at(0, end(0), 0)


def wing(b, name, s, joints, places, dirs, longs, n, wide, r, cover):
    """an arm of white plates with joints, panels along it, white covers over their roots"""
    m = (lambda q: q) if s > 0 else flip
    j = np.array(joints, float)
    b.part(name, "Body", "part", "flap", tuple(j[0] * (s, 1, 1)))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    u = np.linspace(places[0], places[1], n)
    key = np.linspace(places[0], places[1], len(dirs))
    on = lambda t: np.array([np.interp(t, range(len(j)), j[:, k]) for k in range(3)])           # noqa: E731
    tip = None
    for i, t in enumerate(u):
        d = np.array([np.interp(t, key, [q[k] for q in dirs]) for k in range(3)])
        w = on(min(t + .25, len(j) - 1)) - on(max(t - .25, 0))
        long = np.interp(t, key, longs)
        tip = panel(b, name, on(t), d, w, long, wide * (1 if i % 2 else .94), m, lift=.055 if i % 2 else -.055)
        if cover and i % 2 == 0:                                                                # a white cover over two roots, on both sides
            d, w_ = unit(d), unit(w)
            w_ = unit(w_ - d * (w_ @ d))
            k = np.cross(w_, d)
            c = on(min(t + .5 * (u[1] - u[0]), len(j) - 1))
            b.solid(name, [m(hull([c + w_ * x * wide * .98 + d * y * cover + k * z for z in (-.13, .13) for x, y in ((-1, -.05), (1, -.05), (.92, .62), (0, 1.0), (-.92, .62))]
                                  + [c + w_ * x * wide * .70 + d * y * cover + k * z for z in (-.19, .19) for x, y in ((-1, .05), (1, .05), (.86, .55), (0, .80), (-.86, .55))]))], WHITE)
            b.solid(name + "Glow", [m(F.gem(c + d * cover * .38 + k * z, k * np.sign(z), 4, .15, .05, .05)) for z in (-.19, .19)], LIGHT)
    for i in range(len(j) - 1):
        a, c = j[i], j[i + 1]
        q = r * (1 - .20 * i)
        b.solid(name, [m(loft([a, c], [q * .55, q * .45], 6, (0, 1, .1)))], NAVY)
        b.put(name, F.bare([m(loft([a * .90 + c * .10, a * .70 + c * .30, a * .28 + c * .72, a * .10 + c * .90], [(q * .72, q * .66), (q * 1.06, q * .96), (q * .88, q * .80), (q * .58, q * .54)], 7, (0, 1, .1)))]).paint(WHITE))
        b.solid(name, [m(M.drum(c, (0, 1, .1), q * .84, q * .72))], GOLD)
        b.solid(name, [m(M.bolt(c + unit((0, -1, -.1)) * q * .72, (0, -1, -.1), q * .34))], NAVY)
        f = unit(np.cross(c - a, (0, 1, .1)))                                                   # a line of light along the front edge
        f = f if f[2] > 0 else -f
        mid = (a + c) / 2
        e = unit(c - a) * np.linalg.norm(c - a) * .22
        b.solid(name + "Glow", [m(hull([mid + e * x + np.array((0, -1, 0)) * q * (.80 + .16 * (z == 0)) + f * z * q for x in (-1, 1) for z in (-.16, 0, .20)] + [mid + e * x for x in (-1, 1)]))], LIGHT)
    return tip * (s, 1, 1)


def build():
    b = F.Beast("VoyagerAlbatross", "Divine", 8.0, 8.5)
    b.part("Body", None, "part", "hover", (0, .1, 3.5))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    path = [(0, 1.80, 2.86), (0, 1.15, 2.92), (0, .36, 3.16), (0, -.40, 3.72), (0, -.92, 4.46), (0, -1.24, 5.22)]
    body = F.skin([loft(path, [(.30, .34), (.62, .70), (.86, .96), (.98, 1.04), (.70, .72), (.52, .52)], 9, (1, 0, 0)), *both(blob((.52, -.62, 3.86), (.46, .52, .62), (-24, 0, 0)))], 360, .055, 2, True)
    b.put("Body", body.paint(WHITE))
    b.solid("Body", F.scutes([(0, -1.14, 5.02), (0, -.92, 4.46), (0, -.62, 4.00)], [.44, .56, .66], [.50, .66, .90], lambda i: (0, -1, -.35), .12), GOLD)
    b.solid("Body", F.scutes([(0, -.26, 3.52), (0, .14, 3.24), (0, .62, 3.06), (0, 1.12, 2.94)], [.66, .60, .52, .40], [.94, .86, .74, .62], lambda i: (0, -.6, -1), .11), GOLD)
    for (y, z), q in zip(((-.30, 4.62), (.22, 4.02), (.78, 3.64), (1.30, 3.36)), (1.0, .92, .78, .60)):          # shells down its back
        b.solid("Body", [hull([(x * q, y + dy * q, z + dz * q) for x, dy, dz in ((.62, -.30, -.10), (.66, .26, -.36), (.34, -.34, .16), (.36, .34, -.10), (0, .52, -.12), (0, -.30, .24))] + [(-x * q, y + dy * q, z + dz * q) for x, dy, dz in ((.62, -.30, -.10), (.66, .26, -.36), (.34, -.34, .16), (.36, .34, -.10))])], NAVY)
        b.solid("BodyGlow", [F.gem((0, y + .10 * q, z + .16 * q), (0, .55, 1), 4, .20 * q, .07, .10)], LIGHT)
    # its flanks: golden shields, a navy seam with bolts, vents under the wing
    for (y, z), a, q in (((-.62, 4.30), 26, .92), ((-.18, 3.62), 38, 1.10), ((.50, 3.16), 62, .92)):
        up = np.array((0, -np.sin(np.radians(a)), np.cos(np.radians(a))))
        x = np.interp(y, (-.92, -.40, .36, 1.15), (.70, 1.02, .94, .68))
        look = np.array((1, -.12, .06))
        b.solid("Body", both(M.plate((x, y, z), look, up, np.array([(-.30, .26), (0, .42), (.30, .26), (.26, -.26), (0, -.46), (-.26, -.26)]) * q, .10, .74, .2)), GOLD)
        b.solid("Body", both(M.plate((x + .07, y, z), look, up, np.array([(-.15, .13), (0, .22), (.15, .13), (.13, -.13), (0, -.25), (-.13, -.13)]) * q, .08, .76, .1)), NAVY)
        b.solid("Body", both(*[M.bolt(np.array((x + .06, y, z)) + up * e * .60 * q, look, .06) for e in (1, -1)]), NAVY)
    b.solid("Body", both(*M.vent((.80, .92, 3.04), (1, .15, 0), (0, -.35, 1), .34, .36, 3)), NAVY)
    # the heart: a blue reactor in a golden frame
    c, look = np.array((0, -1.19, 3.60)), unit((0, -1, -.28))
    b.solid("Body", [M.drum(c - look * .20, look, .58, .30, 8)], NAVY)
    b.solid("Body", [M.hoop(c + look * .12, look, .47, .11, .12, 8, 22.5)], GOLD)
    b.solid("BodyGlow", [loft([c, c + look * .20, c + look * .34], [.38, .34, .14], 8, (1, 0, 0))], LIGHT)
    u = np.cross(look, (1, 0, 0))
    b.solid("Body", [M.bolt(c + (np.array((1.0, 0, 0)) * np.cos(a) + u * np.sin(a)) * .64 + look * .02, look, .07) for a in np.radians((0, 45, 135, 180, 225, 315))], WHITE)

    # the golden record it carries for whoever finds it, on a band round its neck
    q, look = np.array((0, -1.66, 4.74)), unit((0, -1, -.10))
    b.solid("Body", [M.hoop((0, -1.0, 4.86), (0, -.30, 1), .64, .06, .09, 10, 18, bevel=1)], NAVY)
    b.part("Record", "Body", "part", "sway", (0, -1.60, 4.98))
    b.solid("Record", [M.drum(q, look, .34, .05, 10)], GOLD)
    b.solid("Record", [M.hoop(q + look * .05, look, .22, .018, .02, 8, bevel=1), M.drum(q + look * .05, look, .08, .035, 6)], NAVY)

    # ---- wings
    for s, tag in ((1, "L"), (-1, "R")):
        tip = wing(b, "Wing" + tag, s, [(.70, -.32, 4.14), (1.95, .14, 5.42), (3.40, -.36, 6.56), (4.62, .02, 7.20)], (.34, 3), [(.10, .56, -.82), (.24, .56, -.79), (.46, .54, -.70), (.74, .50, -.44), (.95, .40, .02), (.76, .30, .58)],
                   (1.85, 2.15, 2.50, 2.85, 3.0, 2.55), 10, .72, .34, .95)
        b.spot("Tip" + tag, tip, "Wing" + tag)
        wing(b, "Wing2" + tag, s, [(.72, .42, 3.52), (1.80, .80, 3.60), (2.85, .82, 3.30)], (.42, 2), [(.22, .60, -.77), (.52, .60, -.60), (.90, .42, -.20)], (1.50, 1.90, 2.05), 5, .62, .26, .66)

    # ---- legs, drawn up, talons open
    for s, tag in ((1, "L"), (-1, "R")):
        hip = np.array((.48 * s, .42, 2.72))
        knee, heel, foot = hip + (.14 * s, -.50, -.42), hip + (.16 * s, -.02, -.98), hip + (.18 * s, -.42, -1.66)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        b.put("Leg" + tag, F.skin([loft([hip + (0, .05, .22), hip, knee, knee * .5 + heel * .5], [(.32, .38), (.38, .46), (.30, .33), (.20, .21)], 8, (0, -1, 0))], 90, .05, 1).paint(WHITE))
        toes, claws = F.talons(foot[0], foot[1], l=1.45, r=.17)
        toes, claws = [F.move(q, (0, 0, foot[2])) for q in toes], [F.move(q, (0, 0, foot[2])) for q in claws]
        b.put("Leg" + tag, F.skin([loft([knee * .5 + heel * .5, heel, foot + (0, 0, .16)], [.20, .21, .20], 7, (0, -1, 0)), *toes], 170, .04, 1).paint(GOLD), studs=False)
        b.solid("Leg" + tag, claws + [M.hoop(heel * .55 + foot * .45, foot - heel, .24, .06, .10, 6)], NAVY)

    # ---- tail: five panels
    b.part("Tail", "Body", "part", "swish", (0, 1.60, 2.90))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    for i in (0, 1, -1, 2, -2):
        x = i / 2
        panel(b, "Tail", (x * .34, 1.62, 2.88 - .05 * abs(i)), (x * .62, 1, -.20 - .06 * abs(i)), (1, -x * .62, 0), 2.35 - .28 * abs(i), .62, lambda q: q, .22 * (1 if i >= 0 else -1) if i else 0, 3, -.05 * abs(i))
    b.solid("Tail", [hull([(x, y, z) for x, y, z in ((.44, 1.46, 3.02), (-.44, 1.46, 3.02), (.50, 1.92, 2.92), (-.50, 1.92, 2.92), (0, 2.30, 2.92), (.44, 1.46, 2.72), (-.44, 1.46, 2.72), (.50, 1.92, 2.66), (-.50, 1.92, 2.66), (0, 2.30, 2.66))])], WHITE)

    # ---- the dish: a sun behind its head
    o, look = np.array((0, -.62, 6.02)), unit((0, -1, .22))
    b.part("Dish", "Body", "part", "float", tuple(o))
    b.part("DishGlow", "Dish", "glow", glow=LIGHT)
    ring = [(np.sin(a) * 1.50, np.cos(a) * 1.50) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)]
    bowl, bands, _ = dish(o, look, (0, .22, 1), ring, .46, .12, 3, ((.95, .89),), .035)
    b.solid("Dish", [bowl], lambda p, n: np.where((n @ look > .1)[:, None], mix((250, 252, 255), (196, 206, 236), np.linalg.norm(p - o, axis=1) / 1.9), NAVY(p, n)))
    b.solid("DishGlow", bands, LIGHT)
    b.solid("Dish", [M.hoop(o, look, 1.52, .09, .13, 14, 90)], GOLD)
    e2 = np.cross(look, (1, 0, 0))
    e2 = e2 if e2[2] > 0 else -e2
    for i in range(-4, 5):                                                                      # rays, large and small in turn, none below
        a = np.radians(i * 29)
        d = np.array((1.0, 0, 0)) * np.sin(a) + e2 * np.cos(a)
        t = np.cross(look, d)
        q, w = (1.02, .30) if i % 2 == 0 else (.62, .20)
        r0 = o + d * 1.62
        b.solid("Dish", [hull([r0 + t * x * w + d * y * q + look * z for z, k in ((-.05, 1), (.05, 1), (.09, .6)) for x, y in ((-.7 * k, 0), (.7 * k, 0), (-1 * k, .42), (1 * k, .42), (0, .42 + .58 * k))])], GOLD if i % 2 == 0 else WHITE)
        if i % 2 == 0:
            b.solid("DishGlow", [F.gem(r0 + d * .42 * q + look * .09, look, 4, .17, .06, .05)], LIGHT)

    # ---- head: a smooth white skull, dark smoky brows, a long hooked beak in three pieces
    f = Face(b, (0, -1.44, 5.62), 1.22, LIGHT, 6, hinge=(0, -.36, -.14), gape=17)
    skull = hull([(.34, .56, .34), (.46, -.40, .48), (.62, .06, .12), (.62, -.52, .02), (.42, .46, -.34), (.42, -.54, -.26), (.20, .74, .06)], True)
    head = f.skull([skull, *both(hull([(.10, -.56, .42), (.14, -.78, .34), (.62, -.58, .56), (.78, .04, .68), (.66, -.40, .42), (.14, -.70, .26), (.34, -.10, .56)]))], 340, WHITE, (150, 60, 40), .042)
    look = (-.72, .68, -.12)
    head.mark([F.window(f.at((.5, -.2, .40)), look, [(-.62, -.02), (-.40, .30), (.70, .42), (1.0, .10), (.30, .0)], deep=.7)], (40, 56, 118))
    head.mark([F.window(f.at((0, -.5, 0)), (0, 1, 0), [(-.95, .60), (.95, .60), (.80, -.20), (.40, -.44), (-.40, -.44), (-.80, -.20)], deep=.42)], (24, 34, 84), False, least=.30)          # a dark mask
    # the eyes look forward, over the root of the beak, so that they are seen from the front
    eyes(f, head, (.47, -.52, .14), (-.40, .91, -.10), [(-.27, -.19), (-.24, .12), (.26, .32), (.40, .08), (.10, -.27)], [(-.19, -.12), (-.17, .05), (.20, .23), (.29, .07), (.05, -.17)], (14, 20, 48), (150, 162, 204), .55)
    b.put("Head", head)
    seg = [([(.17, -.42, .18), (.08, -.52, .28), (.24, -.44, -.14), (.17, -.98, .14), (.09, -1.02, .22), (.22, -.98, -.10)], GOLD), ([(.17, -1.05, .14), (.08, -1.08, .22), (.22, -1.05, -.10), (.13, -1.58, .12), (.06, -1.60, .19), (.18, -1.58, -.08)], GOLD),
           ([(.12, -1.65, .11), (.05, -1.67, .18), (.16, -1.65, -.08), (.13, -1.98, .10), (.05, -2.0, .16), (.13, -2.02, -.10)], WHITE)]
    for p, col in seg:
        b.solid("Head", f.h(hull(p, True)), col)
    b.solid("Head", f.h(hull([(.15, -.96, .18), (.20, -.96, -.08), (.15, -1.07, .15), (.18, -1.07, -.08), (.05, -1.0, .20)], True), hull([(.10, -1.56, .13), (.15, -1.56, -.06), (.09, -1.67, .12), (.13, -1.67, -.06), (.04, -1.6, .15)], True),
                        F.horn([(0, -1.92, .04), (0, -2.26, .02), (0, -2.40, -.24), (0, -2.30, -.52)], .15, 5, 4, up=(1, 0, 0), full=.5), *both(M.drum((.13, -.82, .27), (.2, -1, .1), .075, .16, 6))), NAVY)
    b.solid("HeadGlow", f.h(*both(M.plate((.175, -1.32, .03), (.97, -.12, .16), (0, -.1, 1), [(-.20, .03), (.20, .025), (.20, -.025), (-.20, -.03)], .05, .8, .08))), LIGHT)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(f.hinge)))
    b.solid("Jaw", f.j(hull([(.27, -.34, -.12), (.22, -.38, -.34), (.17, -1.10, -.13), (.13, -1.10, -.30)], True), hull([(.15, -1.16, -.13), (.11, -1.16, -.29), (.09, -1.86, -.12), (.05, -1.96, -.18)], True)), GOLD)
    b.solid("Jaw", f.j(hull([(.14, -1.07, -.13), (.10, -1.07, -.29), (.13, -1.20, -.13), (.09, -1.20, -.28)], True)), NAVY)
    b.solid("Jaw", f.j(hull([(.10, -.42, -.10), (.09, -1.0, -.10), (0, -1.30, -.10), (0, -.8, -.05)], True)), (236, 104, 84))
    # the crest: three antenna blades
    for x, long, z in ((0, 1.35, 0), (.20, 1.05, -.06), (-.20, 1.05, -.06)):
        root = np.array((x, .14, .44 + z))
        cut, fire = M.blade([root, root + (x * .6, .50 * long, .34 * long), root + (x * 1.6, 1.0 * long, .46 * long)], [.13, .19, .15, 0], .06, (1, 0, 0), 4, -1, .30)
        b.solid("Head", f.h(cut), NAVY)
        b.solid("HeadGlow", f.h(fire), LIGHT)
    b.spot("Core", c + np.array((0, -.4, 0)), "Body")
    b.spot("Dish", o + (0, -.3, .2), "Dish")
    b.spot("Mouth", f.at((0, -2.0, -.2)), "Head")
    return b
