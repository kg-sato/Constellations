"""CircuitCobra (Divine): a king cobra made of circuits. It stands on its coils, its hood is two glowing boards with an eye on each, chips float over it.
MOVE: 2.3 s. It sinks back (Neck 12 degrees, .0 to .4), the hood snaps wide open (HoodL and HoodR 25 degrees outward, .4 to .6), the jaw opens to its
limit; it sways once from side to side while the light climbs (.6 to 1.3), then strikes: Neck and Head shoot forward (1.3 to 1.5), snap shut, and swing
back slowly while the hood half closes (1.6 to 2.3). The chips (Halo) spin four times as fast from .4 to 1.5.
EFFECT: green (90, 255, 150) square sparks run from Plug along the coils up to HoodL and HoodR, both eyes on the hood flash once, then two thin arcs
of light jump between FangL and FangR and a drop of green light falls from each; at the bite a ring of right-angled conductor paths on the ground."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, hull, horn, loft, mix
from beasts import _gear as G
from beasts import _insect as I
from beasts import _mech as M
from beasts import _s9_cyber as C
from beasts._eye import eyes
from beasts._face import Face, row

LIGHT = (90, 255, 150)
BASE, TOP, DEEP = (58, 46, 124), (96, 80, 188), (24, 18, 56)
BOARD, BONE = (18, 96, 92), (240, 244, 255)
VIOLET, DARK, STEEL = M.metal((184, 112, 255), (82, 38, 168)), M.metal((66, 56, 112), (22, 16, 46)), M.metal((216, 214, 250), (120, 112, 180))
hide = C.tone(TOP, BASE, DEEP)


def hood(b, s, tag, neck):
    """one half of the hood: a curved board between four ribs, conductor paths and an eye on its front, a violet rim"""
    m = C.side(s)
    b.part("Hood" + tag, "Neck", "part", "flap", (.30 * s, .62, 5.3))
    b.part("Hood" + tag + "Glow", "Hood" + tag, "glow", glow=LIGHT)
    z = np.array([3.10, 4.00, 5.00, 6.00, 7.00, 7.90, 8.50])
    wide = np.array([.12, 2.00, 3.60, 4.60, 4.60, 3.40, 1.10])
    y = np.interp(z, neck[:, 2], neck[:, 1]) + np.array([0, 0, .05, .15, .45, .95, 1.35])          # its top lies behind the head
    at = lambda i, u: np.array((.16 + (wide[i] - .16) * u, y[i] - .12 - .56 * u ** 2 * wide[i] / 2.6 + .10 * u, z[i] + .20 * u * (wide[i] / 2.6)))      # noqa: E731
    grid = np.array([[at(i, u) for u in np.linspace(0, 1, 6)] for i in range(7)])
    sheet = I.sheet(grid, .13)
    board = F.bare([sheet])
    board.paint(lambda c, n: np.where((n[:, 1] < .1)[:, None], mix(BOARD, (32, 150, 128), np.clip((c[:, 2] - 3.4) / 9, 0, 1)), hide(c, n)))
    look, mid = (0, 1, 0), (2.55, 0, 5.95)
    paths = [[(-.95, -.95), (-.62, -.62), (-.62, -.30)], [(-.70, -1.30), (-.30, -.90), (-.30, -.52)], [(-.95, .10), (-.56, .10)], [(-.95, .66), (-.68, .66), (-.42, .42)],
             [(-.80, 1.10), (-.30, 1.10), (-.02, .82), (-.02, .56)], [(.95, .74), (.64, .74), (.36, .46)], [(1.10, .16), (.56, .16)], [(.74, -.62), (.52, -.40)], [(.18, -1.05), (.18, -.52)]]
    glow = board.inlay(C.trace(mid, look, paths, .075, .09, size=1.74), LIGHT, .05, False)
    near = sorted((p for p in board.q if F.normal(p)[1] < -.2), key=lambda p: np.hypot(*(p.mean(0) - mid)[[0, 2]]))[:8]
    out = sum(F.normal(p) for p in near)                    # the chip lies flat on the board, whatever way it leans there
    out /= np.linalg.norm(out)
    side = np.cross((0, 0, 1), -out)
    side /= np.linalg.norm(side)
    up = np.cross(-out, side)
    up = up if up[2] > 0 else -up
    q = np.array((mid[0], 0, mid[2]), float)
    c = near[0].mean(0)
    q[1] = c[1] - ((q - c)[[0, 2]] @ out[[0, 2]]) / out[1]
    q += out * .06
    b.put("Hood" + tag, board if s > 0 else F.Skin([p[::-1] * (-1, 1, 1) for p in board.q], board.c), studs=False)
    b.put("Hood" + tag + "Glow", glow if s > 0 else F.Skin([p[::-1] * (-1, 1, 1) for p in glow.q], glow.c))
    # the eye on the board: a chip with eight pins, a ring of light, a slit
    b.solid("Hood" + tag, [m(M.drum(q, out, .70, .12, 8)), *[m(hull([q + side * (np.cos(a) * r - np.sin(a) * w) + up * (np.sin(a) * r + np.cos(a) * w) + out * e for r in (.60, .92) for w in (-.07, .07) for e in (-.06, .06)])) for a in np.radians(np.arange(8) * 45)]], DARK)
    b.solid("Hood" + tag + "Glow", [m(M.hoop(q + out * .13, out, .52, .08, .06, 8, 22.5, bevel=1)), m(hull([q + out * .20 + side * x + up * v for x, v in ((-.13, 0), (.13, 0), (-.05, .39), (.05, -.39))] + [q + out * .10 + side * x + up * v for x, v in ((-.17, 0), (.17, 0), (-.07, .44), (.07, -.44))]))], LIGHT)
    # ribs behind, a rim with hooks
    for i in (1, 2, 3, 4, 5):
        p = grid[i] + (0, .30, .12)
        b.solid("Hood" + tag, [m(loft(p[[0, 2, 4, 5]], [.19, .16, .12, .08], 5, (0, 0, 1)))], VIOLET)
    rim = curve(grid[:, -1], 12)
    b.solid("Hood" + tag, [m(loft(rim, [.06, .12, .16, .18, .20, .21, .22, .22, .22, .21, .18, .14, .06], 6, (0, 1, 0)))], VIOLET)
    for i, k in ((3, .62), (5, .84), (7, 1.0), (9, .80), (11, .5)):
        p, d = rim[i], np.array((1, -.25, .30 + .10 * (i - 6)))
        b.solid("Hood" + tag, [m(I.thorn(p, p + d / np.linalg.norm(d) * .84 * k, rim[i + 1] - rim[i - 1], .34 * k, .5))], STEEL)
    b.spot("Hood" + tag, q * (s, 1, 1) + (0, -.3, 0), "Hood" + tag)


def build():
    b = F.Beast("CircuitCobra", "Divine", 7.8, 8.5)
    b.part("Body", None, "part", "breathe", (0, .8, 1.0))
    # ---- the coils: three rounds, each on the one below; the neck is a column that rises out of their middle
    turns = np.radians(np.linspace(-60, 960, 42))
    t = np.linspace(0, 1020 / 360, 42)
    mid, rad, up = np.array((0, 1.30)), np.where(t < 2.25, 3.15 - .86 * t, np.interp(t, [2.25, 2.84], [1.215, .10])), .70 + .70 * np.clip(t - .45, 0, 1.9)
    coil = np.c_[mid[0] + np.cos(turns) * rad, mid[1] + np.sin(turns) * rad, up]
    thick = np.interp(t, [0, .3, 1, 2.9], [.62, .74, .78, .70])
    column = np.array([(0, 1.34, 1.50), (0, 1.42, 2.40), (0, 1.40, 2.95), (0, 1.30, 3.40)])
    b.put("Body", F.skin([loft(column, [1.16, 1.02, .92, .86], 8, (0, 1, 0)), blob(column[-1], (.86,) * 3)], 170, .06, 1).paint(hide))
    pieces = ((28, 41, "Coil", "Body"), (14, 28, "Coil2", "Coil"), (0, 14, "Coil3", "Coil2"))      # each round glides along itself, the wave runs from the neck down to the plug
    of = lambda i: next(n for z, _, n, _ in pieces if i >= z)                                                     # noqa: E731
    for i0, i1, name, up in pieces:
        b.part(name, up, "part", "slither", (0, 1.30, coil[(i0 + i1) // 2][2]))
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        j0, j1 = max(i0 - 1, 0), min(i1 + 1, 41)              # its ends reach one step into the next round, a little thinner there
        k = [.86 if i < i0 or i > i1 else 1 for i in range(j0, j1 + 1)]
        b.put(name, F.skin([loft(coil[j0:j1 + 1], [(q * a, q * .92 * a) for q, a in zip(thick[j0:j1 + 1], k)], 8)], 28 * (i1 - i0), .06, 1).paint(hide))

    # conductor paths that run round the coils with right-angled steps, chips between them
    def lane(i0, i1, high, step, r=.06):
        p, out = [], np.c_[np.cos(turns), np.sin(turns), 0 * turns]
        for i in range(i0, i1):
            z = high + (step if (i // 2) % 2 else 0)
            q = thick[i] * np.sqrt(max(0, 1 - (z / (thick[i] * .92)) ** 2))
            p.append(coil[i] + out[i] * q + (0, 0, z))
        p = np.array(p)
        fine = np.vstack([a * (1 - k) + c * k for a, c in zip(p, p[1:]) for k in (.12, .88)])
        return loft(fine, [r] * len(fine), 4)
    b.solid("Coil3Glow", [lane(2, 14, .06, .17), lane(3, 13, -.24, -.13, .045)], LIGHT)
    b.solid("Coil2Glow", [lane(16, 28, .20, .15)], LIGHT)
    b.solid("CoilGlow", [lane(30, 40, .24, .13)], LIGHT)
    for i in range(3, 38, 4):
        o = np.array((np.cos(turns[i]), np.sin(turns[i]), .55))
        o /= np.linalg.norm(o)
        d = coil[i + 1] - coil[i - 1]
        p = coil[i] + o * thick[i] * .92
        k = 1.25 if i % 8 == 3 else .92
        b.solid(of(i), [M.plate(p, o, np.cross(o, d), [(-.34 * k, .22 * k), (.34 * k, .22 * k), (.34 * k, -.22 * k), (-.34 * k, -.22 * k)], .13, .82, .14)], DARK)
        b.solid(of(i), [M.plate(p + o * .12, o, np.cross(o, d), [(-.16 * k, .12 * k), (.16 * k, .12 * k), (.16 * k, -.12 * k), (-.16 * k, -.12 * k)], .06, .8, .02)], VIOLET)
    # ---- the tail ends in a plug
    b.part("Tail", "Coil3", "part", "slither", tuple(coil[0]))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    tail = curve([coil[1], coil[0], (.45, -2.26, .60), (-1.10, -2.62, .54), (-2.55, -2.36, .62), (-3.30, -2.00, 1.24), (-3.52, -1.84, 2.02)], 9)
    r = np.linspace(.64, .27, 10)
    b.put("Tail", F.skin([loft(tail, r, 8)], 190, .045, 1).paint(hide))
    d = np.array((-.22, .10, .97))
    d /= np.linalg.norm(d)
    e = tail[-1]
    b.solid("Tail", [loft([e - d * .24, e + d * .06, e + d * .52, e + d * .64], [.30, .47, .47, .35], 8, (0, 1, 0)), M.hoop(tail[-2], tail[-1] - tail[-3], .32, .09, .10, 8, 22.5), M.hoop(tail[-3], tail[-2] - tail[-4], .36, .08, .09, 8, 22.5)], VIOLET)
    b.solid("TailGlow", [hull([e + d * a + np.array((x, y, 0)) for a, w in ((.58, .09), (1.26, .09), (1.42, .05)) for x in (q - w, q + w) for y in (-.11, .11)]) for q in (-.21, .21)], LIGHT)
    b.spot("Plug", e + d * 1.45, "Tail")

    # ---- the neck: belly plates in front, cooling fins down its back
    neck = curve([(0, 1.30, 3.40), (0, 1.14, 4.30), (0, .72, 5.30), (0, .08, 6.20), (0, -.62, 6.95)], 9)
    b.part("Neck", "Body", "part", "nod", (0, 1.30, 3.40))
    b.part("NeckGlow", "Neck", "glow", glow=LIGHT)
    tn = np.linspace(.85, .66, 10)
    b.put("Neck", F.skin([blob(neck[0], (.84,) * 3), loft(neck, [(t * 1.12, t) for t in tn], 8, (0, 1, 0))], 260, .05, 1).paint(hide))
    b.solid("Neck", F.scutes(neck[:9], np.linspace(1.14, .84, 9), np.linspace(.77, .62, 9), lambda i: (0, -1, -.55), .12), STEEL)
    for i in range(1, 9):
        p, t, _ = F.along(neck, i)
        back = np.cross((1, 0, 0), t)
        back = back if back[1] > 0 else -back
        k = (.60, 1.0, .72)[i % 3]
        b.solid("Neck", [C.fin(p + back * tn[i] * .8 + (x, 0, 0), p + back * (tn[i] + .80 * k) + t * .36 * k + (x * 1.25, 0, 0), -t, .52 * k, .06, .55) for x in ((-.21, 0, .21) if k > .7 else (-.12, .12))], VIOLET if i % 3 == 1 else DARK)
        b.solid("NeckGlow", both(M.plate(p + (tn[i] * 1.05, 0, 0) + back * .06, (1, .2, 0), t, [(-.05, .17), (.05, .17), (.05, -.17), (-.05, -.17)], .06, .8)) if i % 2 else [], LIGHT)
    hood(b, 1, "L", neck)
    hood(b, -1, "R", neck)

    # ---- head: a broad wedge under armour, the jaw torn wide open
    f = Face(b, (0, -.96, 7.38), 1.86, LIGHT, 10, "Neck", gape=42)
    skull = hull([(.36, .62, .34), (.44, -.10, .46), (.78, .22, .10), (.72, -.44, .06), (.56, .58, -.22), (.52, -.52, -.20)], True)
    snout = hull([(.30, -.44, .38), (.26, -1.20, .24), (.36, -1.34, .06), (.42, -1.10, -.10), (.28, -1.36, -.12), (.58, -.5, -.18)], True)
    brow = hull([(.14, -.86, .36), (.20, -1.02, .30), (.70, -.52, .46), (.86, -.06, .52), (.76, -.42, .24), (.20, -.92, .20), (.40, .0, .50)])
    cheek = hull([(.56, -.60, .0), (.90, -.10, .10), (.84, .34, .0), (.62, .2, -.30), (.52, -.4, -.24)])
    head = f.skull([skull, snout, *both(brow, cheek)], 340, hide, (150, 30, 120), .045)
    eyes(f, head, (.50, -.74, .16), (-.58, .78, -.14), [(-.36, -.12), (-.22, .15), (.32, .25), (.40, .0), (.05, -.22)], [(-.24, -.08), (-.15, .06), (.23, .16), (.27, .02), (.02, -.12)], (10, 8, 26), DEEP)
    b.put("HeadGlow", head.inlay(C.trace(f.at((0, -.2, .5)), (0, .25, -1), [[(.12, -.50), (.12, .06), (.30, .26), (.30, .60)]], .08, .09, up=(0, -1, 0)), LIGHT, .035))
    b.put("Head", head)
    # a crest of armour: a pointed plate over the brow, two blades swept back
    b.solid("Head", f.h(hull([(.05, -1.06, .36), (.16, -.60, .54), (.22, .10, .62), (.04, .66, .60), (.04, -.98, .44), (.10, -.56, .66), (.10, .10, .78), (.02, .50, .80)], True)), VIOLET)
    metal = [(0, (110, 104, 170)), (.5, (190, 184, 232)), (1, (246, 244, 255))]
    C.wear(b, "Head", G.place(G.jewel(.20, LIGHT, metal, LIGHT), f.at((0, -.46, .70)), (0, -.62, .78)), LIGHT)
    for s in (1, -1):
        cut, fire = C.sword((.46, -.02, .44), (1.02, 1.62, .66), (.5, 0, 1), .27, .08, 1)
        b.solid("Head", f.h(C.side(s)(cut)), STEEL)
        b.solid("HeadGlow", f.h(C.side(s)(fire)), LIGHT)
        cut, _ = C.sword((.74, .10, .08), (1.18, 1.10, .20), (.3, 0, 1), .18, .07, 1)
        b.solid("Head", f.h(C.side(s)(cut)), VIOLET)
    fang = both(horn([(.27, -1.16, -.08), (.30, -1.30, -.46), (.28, -1.20, -.98)], .12, 5, 4, up=(0, 1, 0), full=.5))
    b.solid("HeadFace", f.h(*fang, *row((.42, -.94, -.12), (.54, -.52, -.16), 3, .06, .20)), BONE)
    b.solid("HeadGlow", f.h(*both(gem((.28, -1.19, -1.06), (0, -1, 0), 4, .16, .07, .07))), LIGHT)
    f.jaw([hull([(.54, -.16, -.20), (.50, -.28, -.42), (.30, -1.22, -.22), (.26, -1.28, -.34), (.22, -1.10, -.46), (.56, -.55, -.24)], True)], 170, hide, (150, 30, 120))
    b.solid("JawFace", f.j(*both(horn([(.21, -1.16, -.24), (.22, -1.22, -.02), (.21, -1.14, .22)], .085, 5, 3, up=(0, 1, 0), full=.45)), *row((.32, -.98, -.22), (.46, -.52, -.22), 4, .055, -.18)), BONE)
    b.solid("Jaw", f.j(*both(M.plate((.46, -.66, -.34), (1, -.2, -.2), (0, 0, 1), [(-.36, .10), (.34, .12), (.28, -.12), (-.22, -.14)], .08, .76))), VIOLET)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    tongue = [(0, -.40, -.16), (0, -.90, -.06), (0, -1.36, -.10)]
    b.solid("JawGlow", f.j(loft(tongue, [(.12, .04), (.11, .04), (.08, .035)], 6), *both(loft([(.02, -1.32, -.10), (.10, -1.62, -.02), (.24, -1.86, .10)], [(.06, .03), (.05, .025), 0], 4))), LIGHT)

    # ---- chips float round over its head like a crown
    c = f.at((0, .10, .98))
    b.part("Halo", "Head", "part", "spin", tuple(c))
    b.part("HaloGlow", "Halo", "glow", glow=LIGHT)
    for i in range(6):
        a = np.radians(60 * i + 30)
        d, t = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a), np.cos(a), 0))
        k = 1.0 if i % 2 else .72
        p = c + d * 1.10 + (0, 0, .10 * (i % 2))
        b.solid("Halo", [M.plate(p, d, (0, 0, 1), [(-.24 * k, .20 * k), (0, .56 * k), (.24 * k, .20 * k), (.18 * k, -.24 * k), (-.18 * k, -.24 * k)], .10, .76, .08)], VIOLET if i % 2 else STEEL)
        b.solid("HaloGlow", [gem(p + d * .11, d, 4, .19 * k, .07 * k, .05)], LIGHT)
    b.solid("HaloGlow", [M.hoop(c - (0, 0, .10), (0, 0, 1), 1.06, .045, .045, 18, bevel=1)], LIGHT)
    for s, tag in ((1, "L"), (-1, "R")):
        b.spot("Fang" + tag, f.at((.28 * s, -1.2, -1.1)), "Head")
    b.spot("Mouth", f.at((0, -1.1, -.35)), "Jaw")
    b.spot("Coils", (0, 1.3, 1.4), "Body")
    return b
