"""AmbrosiaBee in the MIX look: square armoured limbs, eight-sided golden rings with rims round the hind body so that every honeycomb cell lies flat on its side, a cuirass of dark steel with a cell
of light, cells in the towers of the crown, a stone in the guard of the lance"""
import numpy as np

import _fine as X
import beast_facets as F

PUPIL, FIERCE, EYE = "slit", 1.0, 1.1
LEAN, COUNT = 3, 36
A = np.array
LIGHT = (255, 176, 40)
HONEY = ((158, 88, 20), (240, 172, 40), (255, 232, 132))
DARK = ((34, 22, 28), (74, 50, 46), (255, 206, 92))
SHELL = A((66, 48, 52.0))
gold = lambda mid, col: col[0] > 110 and col[0] - col[2] > 70                                                   # noqa: E731
dark = lambda mid, col: col[0] < 112 and col[0] - col[2] < 45                                                    # noqa: E731
# limbs and hind body as in tools/art/beasts/AmbrosiaBee.py: joints and half widths
LIMBS = {"ArmL": [((.92, -.15, 5.05), (1.62, -.55, 4.35), (1.62, -1.55, 4.72)), (.27, .25)], "ArmR": [((-.92, -.15, 5.05), (-1.72, -.30, 4.30), (-1.95, -1.30, 4.75)), (.27, .25)]}
for s_, t_ in ((1, "L"), (-1, "R")):
    LIMBS["Leg1" + t_] = [tuple(A(p) * (s_, 1, 1) for p in ((.62, -.10, 4.25), (1.35, -.55, 3.55), (.98, -.95, 2.50))), (.24, .19)]
    LIMBS["Leg2" + t_] = [tuple(A(p) * (s_, 1, 1) for p in ((.52, .25, 3.85), (1.30, .30, 2.95), (.95, .05, 1.75))), (.26, .20)]
LINE = F.curve([(0, .15, 3.80), (0, .75, 3.35), (0, 1.55, 2.60), (0, 1.90, 1.60), (0, 1.55, .80), (0, .85, .45)], 10)
WIDE = np.interp(np.arange(11), (0, 1, 3, 5, 7, 9, 10), (.42, .78, 1.30, 1.38, 1.02, .48, .28))
WAY = np.gradient(LINE, axis=0)
WAY /= np.linalg.norm(WAY, axis=1, keepdims=True)


def before(b):
    X.drop(b, "Body", lambda mid, col: gold(mid, col) and mid[1] < -.80 and 3.6 < mid[2] < 5.45 and abs(mid[0]) < .95)
    X.drop(b, "BodyGlow", lambda mid, col: mid[1] < -.8)
    grip = A((-1.95, -1.48, 4.75))
    for n in LIMBS:
        X.drop(b, n, lambda mid, col: dark(mid, col) and (n != "ArmR" or np.linalg.norm(mid - grip) > .17) and np.linalg.norm(mid - A((1.82, -1.78, 4.55))) > .3)      # noqa: B023
        if n[0] == "A":
            X.drop(b, n, lambda mid, col: gold(mid, col) and mid[2] > 4.80 and mid[1] > -.75)
    X.drop(b, "Tail", lambda mid, col: gold(mid, col) and np.linalg.norm(LINE - mid, axis=1).min() < .42 and mid[2] > .70)
    for n in ("WingL", "WingR", "UnderL", "UnderR"):        # the veins: darker than the glass
        p = b.pet.parts[n]
        v = A([tuple(q) for q in p.verts])
        for g in X.groups_of(p.faces):
            if np.ptp(v[sorted({j for i in g for j in p.faces[i]})], 0).max() < 2.4 and gold(0, np.mean([p.cols[i] for i in g], 0)):
                for i in g:
                    p.cols[i] = tuple(A(p.cols[i]) * (.72, .58, .45))


def bar(a, z, ra, rz, colour, side=(0, 1, 0)):
    """a limb between two joints: a square beam that is thickest in its upper third"""
    a, z = A(a, float), A(z, float)
    t = X.unit(z - a)
    x = X.unit(np.cross(t, side))
    y, n = np.cross(t, x), np.linalg.norm(z - a)
    ro = lambda q, r: X.square(a + t * n * q, x, y, r, r, r * .30)                                               # noqa: E731
    return X.rings([ro(0, ra * .86), ro(.10, ra * 1.08), ro(.42, ra * 1.08), ro(.50, ra * .90), ro(.92, rz), ro(1, rz * .8)], [X.lighter(colour, .22), colour, X.lighter(colour, .16), colour, X.lighter(colour, .22)])


def dress(b, M):
    B = M["Body"]
    for n, ((a, k, z), (ra, rz)) in LIMBS.items():
        a, k, z = A(a, float), A(k, float), A(z, float)
        end = z if n[0] == "A" else k + (z - k) * .92
        t = X.unit(end - k)
        joint = X.rings([X.square(k + A((0, 0, 1)) * h, A((1.0, 0, 0)), A((0, 1.0, 0)), ra * g, ra * g, ra * .3) for h, g in ((-ra * 1.05, .8), (-ra * .8, 1.05), (ra * .8, 1.05), (ra * 1.05, .8))], [X.lighter(SHELL, .3), SHELL, X.lighter(SHELL, .3)])
        b.put(n, bar(a, k, ra, ra * .8, SHELL), joint, bar(k, end, rz, rz * .82, SHELL), studs=False)
        if n[0] == "A":                                     # the fist round shaft and shield
            x = X.unit(np.cross(t, (0, 0, 1)))
            b.put(n, X.rings([X.square(z + t * h, x, np.cross(t, x), .27 * g, .27 * g, .08) for h, g in ((-.20, .8), (-.14, 1), (.16, 1), (.22, .84))], [X.lighter(SHELL, .3), SHELL, X.lighter(SHELL, .3)]), studs=False)
    for i in range(1, 9, 2):                                # the rings of the hind body, flat where the cells sit
        p, c, r = LINE[i], LINE[i + 1], (WIDE[i] + WIDE[i + 1]) / 2
        u = np.cross((1.0, 0, 0), WAY[i])
        ro = lambda q, g: X.ring_of(8, p * (1 - q) + c * q, A((1.0, 0, 0)), u, ((1 - q) * WIDE[i] + q * WIDE[i + 1]) * g / .924)      # noqa: E731, B023
        d, m, l = X.tones(HONEY)
        b.put("Tail", X.rings([ro(-.22, .86), ro(-.22, 1.02), ro(-.14, 1.09), ro(-.02, 1.09), ro(.06, 1.03), ro(.84, 1.03), ro(.92, 1.10), ro(1.06, 1.10), ro(1.12, 1.02), ro(1.12, .86)], [d, l, l, d, m, l, l, m, d, d], loop=True), studs=False)
    e, d = LINE[-1], WAY[-1]                                # what holds the sting
    b.put("Tail", bar(LINE[8] - WAY[8] * .1, e + d * .12, .66, .34, SHELL, (1, 0, 0)), studs=False)
    y = min(B.face((x, 0, z), (0, -1, 0))[1] for x in (-.35, 0, .35) for z in (4.0, 4.3, 4.6)) - .08
    b.put("Body", X.plate((0, y, 4.74), (0, -1, -.10), (0, 0, -1), .62, .98, DARK, .10, .18, ridge=False), studs=False)
    frame, light = X.panel((0, y - .12, 4.28), (0, -1, -.10), .25, LIGHT, "night", "gold", 3)
    b.put("Body", frame, studs=False)
    b.put("BodyGlow", light, studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        sh = A((.92 * s, -.15, 5.05))
        b.put("Arm" + tag, X.lames(sh + (.34 * s, -.04, .30), (s, -.20, .40), (.35 * s, -.05, -1), .40, .46, 3, HONEY, .08), studs=False)
    f = b.heads[0]
    t = np.radians(8)
    for x, y_, z, r in ((0, -.735, 1.02, .12), (.36, -.49, .86, .09), (-.36, -.49, .86, .09)):       # a cell of light in each front tower
        frame, light = X.panel(f.at((x, y_, z)), (x * .5, -np.cos(t), -np.sin(t) + .22), r * 1.36, LIGHT, HONEY, "gold", 5, long=1.3)
        b.put("Head", frame, studs=False)
        b.put("HeadGlow", light, studs=False)
    d = X.unit((-.10, -.34, 1.0))                            # the guard of the lance
    grip = A((-1.95, -1.48, 4.75))
    o = X.unit(A((0, -1, 0)) - d * (A((0, -1, 0)) @ d))
    set_, stone = X.jewel(grip + d * .72 + o * .22, o, .13, LIGHT, "gold", 6, up=d)
    b.put("ArmR", set_, studs=False)
    b.put("ArmRGlow", stone, studs=False)
    at, look = A((1.82, -1.78, 4.55)), X.unit((.42, -1, .05))
    r = X.unit(np.cross((0, 0, 1), look))
    u = np.cross(look, r)
    for i in range(6):
        a = np.pi / 3 * i
        b.put("ArmL", X.stud(at + (r * np.sin(a) + u * np.cos(a)) * 1.04 + look * .10, look, .085, "gold"), studs=False)
