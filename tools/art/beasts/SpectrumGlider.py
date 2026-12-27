"""SpectrumGlider (Sacred): a sky serpent with the wings of a manta. It hovers with its neck drawn up like a cobra, bands of light run along
its broad skins, a crown of fins stands round its head and two whip tails trail behind.
It has no legs and never lands: PetGait should list it as { "hover", "walk", "walk", "swim" }.
MOVE: 2.4 s. 0 to 0.8 s it banks 40 degrees to its left with that wing low, 0.8 to 1.6 s over to the right, 1.6 to 2.0 s it levels out with one
great beat of both wings and the Head snaps forward, Jaw open 20 degrees; the tails (TailL, TailR) lag 0.3 s behind.
EFFECT: while it banks, the light runs over the wings: WingLGlow, WingLGlow2, WingLGlow3 (and R) take the colours of the spectrum one after the
other from the root to the tip, 0.12 s apart, twice, and the floating collar (Halo) lights up from its middle outwards; ribbons in pink, violet and cyan trail from TipL and TipR; at the beat a flat wave of three
bands (pink, violet, cyan) rolls out under it from Chest."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, ramp, star, window
from beasts import _cloudlands as E
from beasts import _gear as G

NIGHT, INDIGO, VIOLET, LILAC, PALE = (38, 26, 104), (74, 48, 176), (126, 88, 236), (184, 160, 255), (236, 226, 255)
ROSE, HOT = (255, 104, 196), (214, 44, 156)
PINK_L, VIOLET_L, CYAN_L = (255, 120, 206), (176, 140, 255), (110, 232, 255)
MOUTH = (150, 24, 110)
SILVER = [(0, (104, 92, 180)), (.5, (190, 180, 240)), (1, (250, 246, 255))]


def hide(c, n):
    return mix(mix(VIOLET, LILAC, np.clip(n[:, 2], 0, 1) * .55), INDIGO, np.clip(-n[:, 2], 0, 1) * .9)


def bone(c, n):
    return mix(LILAC, PALE, .5 + .5 * n[:, 2])


# ---- one wing: rows of chords from the body to the tip. Every chord runs from its front edge to its back edge
FRONT = [(.35, -1.55, 4.70), (1.85, -1.60, 5.90), (3.30, -1.10, 7.05), (4.70, -.25, 7.95), (5.95, .85, 8.60), (6.95, 2.10, 9.10), (7.45, 3.40, 9.70)]
BACK = [(.30, 2.25, 2.75), (1.80, 2.65, 2.60), (3.35, 2.60, 3.05), (4.80, 2.70, 4.15), (6.05, 3.00, 5.70), (7.00, 3.45, 7.45), (7.52, 3.95, 9.05)]


def chord(u, v, bulge=0.0):
    """a place on the wing: u from the body (0) to the tip (1), v from the front edge (0) to the back edge (1)"""
    m = 24
    f, a = curve(FRONT, m), curve(BACK, m)
    i = min(int(u * m), m - 1)
    t = u * m - i
    p, q = f[i] * (1 - t) + f[i + 1] * t, a[i] * (1 - t) + a[i + 1] * t
    return p * (1 - v) + q * v + np.array((0, 0, 1.0)) * (np.sin(np.pi * v ** .75) * .34 * (1 - .7 * u) + bulge)


def thick(u, v):
    """half the thickness of the skin: strong at the front edge near the body, a blade at the back and at the tip"""
    return .035 + .27 * (1 - u) ** 1.2 * np.sin(np.pi * min(1, .10 + .9 * v ** .7)) + .05 * (1 - v) * (1 - u)


def wing(b, tag, s):
    b.part("Wing" + tag, "Body", "part", "flap", (.45 * s, .1, 4.0))
    m = (lambda q: q) if s > 0 else flip
    us, vs = np.linspace(0, 1, 11), np.array((0, .10, .30, .52, .76, 1))
    sag = lambda u: .10 * np.cos(u * 10 * np.pi)                                                              # noqa: E731
    top, low = [], []
    for u in us:
        row_ = [chord(u, v * (1 + (sag(u) if v == 1 else 0) * (u > .02))) for v in vs]
        top.append([p + (0, 0, thick(u, v)) for p, v in zip(row_, vs)])
        low.append([p - (0, 0, thick(u, v)) for p, v in zip(row_, vs)])
    a, c = len(us), len(vs)
    v = np.array(top + low).reshape(-1, 3)
    f, o = [], a * c
    for i in range(a - 1):
        for j in range(c - 1):
            q = (i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j)
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3])):
                f += [t, tuple(o + x for x in reversed(t))]
    rim = [j for j in range(c)] + [i * c + c - 1 for i in range(1, a)] + [(a - 1) * c + j for j in range(c - 2, -1, -1)] + [i * c for i in range(a - 2, 0, -1)]
    for x, y in zip(rim, rim[1:] + rim[:1]):
        f.append((y, x, o + x, o + y))
    skin = F.bare([m(F.closed(v, f))])
    mids = np.array([[chord(u, w) * (s, 1, 1) for w in np.linspace(0, 1, 7)] for u in np.linspace(0, 1, 15)])

    def tone(p, n):
        d = np.linalg.norm(p[:, None, None] - mids[None], axis=3).reshape(len(p), -1).argmin(1)
        u, w = (d // 7) / 14, (d % 7) / 6
        above = ramp([(0, INDIGO), (.35, VIOLET), (.7, (168, 96, 236)), (1, ROSE)], .62 * w + .42 * u)
        under = ramp([(0, LILAC), (.6, (206, 150, 250)), (1, ROSE)], .55 * w + .45 * u)
        edge = np.clip(1 - w * 7, 0, 1)[:, None]
        got = np.where(n[:, 2:] > 0, above, under)
        return got * (1 - edge) + np.array(NIGHT, float) * edge
    b.put("Wing" + tag, skin.paint(tone), studs=False)
    # the front edge: one strong bone with thorns, hooked at the tip
    edge = [chord(u, .02) for u in np.linspace(.02, 1, 9)]
    b.put("Wing" + tag, F.bare([m(loft(edge, np.linspace(.26, .07, 9), 6, (0, 0, 1)))]).paint(lambda c_, n: mix(INDIGO, NIGHT, .5 - .5 * n[:, 2])))
    tip = np.array(FRONT[-1])
    b.solid("Wing" + tag, [m(horn([tip - (.10, .25, 0), tip + (.10, .55, .0), tip + (.02, 1.35, .25)], .15, 5, 3, up=(0, 0, 1), full=.4))], bone)
    for u, long in ((.30, .80), (.48, .70), (.66, .58)):
        p, q = chord(u, 0), chord(u + .05, 0)
        d = (q - p) / np.linalg.norm(q - p)
        o_ = np.array((d[1], -d[0], .25))
        f_ = G.fin(p, o_ + d * .7, d, long * 1.15, long * .30, SILVER, "blade")
        ring = F.bare([loft([p - d * .10, p - d * .06, p + d * .06, p + d * .10], [.21, .27, .27, .21], 6, (0, 0, 1))]).paint(bone)      # a silver cuff on the bone
        b.put("Wing" + tag, *([f_, ring] if s > 0 else [G.mirror(f_), G.mirror(ring)]), studs=False)
    # three bands of light that follow the front edge from the body to the tip; each lies in the skin and shows on both sides
    for k, (w0, w1, u0, u1, wide, glow) in enumerate(((.21, .17, .10, .94, .56, CYAN_L), (.46, .45, .08, .91, .48, VIOLET_L), (.70, .73, .08, .87, .38, PINK_L))):
        name = "Wing" + tag + "Glow" + ("", "2", "3")[k]
        b.part(name, "Wing" + tag, "glow", glow=glow)
        rows = []
        for t in np.linspace(0, 1, 9):
            u, w = u0 + (u1 - u0) * t, w0 + (w1 - w0) * t
            p, h = chord(u, w), thick(u, w) + .045
            q = wide * np.sin(np.pi * (.10 + .86 * t)) ** .6 * .5
            d = chord(u, min(1, w + .05)) - chord(u, w - .05)
            d /= np.linalg.norm(d)
            rows.append([p - d * q, p - d * q * .8 + (0, 0, h), p + d * q * .8 + (0, 0, h), p + d * q, p + d * q * .8 - (0, 0, h), p - d * q * .8 - (0, 0, h)])
        r = np.array(rows).reshape(-1, 3)
        g = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(8) for j in range(6)] + [(5, 4, 3, 2, 1, 0), (48, 49, 50, 51, 52, 53)]
        b.solid(name, [m(F.closed(r, g))], glow)


def build():
    b = F.Beast("SpectrumGlider", "Sacred", 8.0, 8.6)

    # ---- body: a keel that hangs between the wings
    b.part("Body", None, "part", "hover", (0, .2, 3.8))
    b.part("BodyGlow", "Body", "glow", glow=CYAN_L)
    body = F.skin([
        loft([(0, -2.05, 4.75), (0, -1.55, 4.35), (0, -.80, 3.95), (0, .10, 3.65), (0, 1.00, 3.30), (0, 1.80, 2.95), (0, 2.50, 2.60)],
             [(.62, .62, .64), (.92, .66, .92), (1.04, .62, 1.02), (.92, .56, .86), (.74, .48, .66), (.58, .42, .48), (.42, .34, .36)], 8, square=.88),
        *both(blob((.55, -1.20, 4.45), (.46, .74, .42), (24, 0, 0)))], 380, .055, 2, True).paint(hide)
    for y, z, q in ((-.95, 3.72, .34), (-.20, 3.42, .27), (.48, 3.18, .21), (1.08, 2.98, .16)):
        body.mark(F.at((0, y, z), star((0, 0, 0), (-1, 0, .25), 4, q, q * .34)), PALE)
    b.put("Body", body)
    belly = [(0, -2.25, 4.85), (0, -2.05, 4.20), (0, -1.45, 3.62), (0, -.70, 3.18), (0, .10, 2.98), (0, .90, 2.80), (0, 1.65, 2.58)]
    b.solid("Body", F.scutes(belly, [.50, .60, .66, .62, .52, .40, .30], [.14, .14, .10, .06, .06, .06, .06], lambda i: (0, -1, -.35) if i < 1 else (0, -.8, -.7) if i < 3 else (0, -.3, -1)), bone)
    FINS = [(0, (110, 14, 104)), (.35, HOT), (.7, ROSE), (1, (255, 214, 240))]
    b.put("Body", G.crest(body, [(0, -1.35, 5.0), (0, -.45, 4.6), (0, .95, 3.8), (0, 2.25, 2.95)], 9, 2.1, FINS, edge=SILVER), studs=False)
    flank = [[(1.0, y, z + .10), (.8, y, z - .55)] for y, z in ((1.60, 3.04), (1.22, 3.20), (.84, 3.36), (.46, 3.52), (.08, 3.66), (-.30, 3.78), (-.68, 3.90))]
    b.put("Body", G.scales(body, flank, (0, 1, -.35), .56, 3, [(0, INDIGO), (.6, VIOLET), (1, LILAC)], both=True), studs=False)
    for part, s in zip(("Body", "BodyGlow"), G.split(G.place(G.jewel(.34, CYAN_L, SILVER, light=CYAN_L), (0, -2.44, 4.50), (0, -1, -.30)), CYAN_L)):
        b.put(part, s, studs=False)

    wing(b, "L", 1)
    wing(b, "R", -1)

    # ---- neck, drawn up like a cobra's
    b.part("Neck", "Body", "part", "nod", (0, -1.75, 4.75))
    line = curve([(0, -1.55, 4.50), (0, -2.35, 5.15), (0, -2.55, 5.95), (0, -2.30, 6.70), (0, -2.55, 7.35)], 8)
    r = np.array((.74, .74, .70, .64, .58, .54, .52, .50, .48))
    neck = F.skin([loft(line, [(q * 1.05, q) for q in r], 8, (0, 1, 0))], 200, .05, sym=True).paint(hide)
    b.put("Neck", neck)
    b.solid("Neck", F.scutes(line[1:], r[1:] * .74, r[1:] * .90, lambda i: (0, -1, -.1)), bone)
    b.put("Neck", G.crest(neck, [line[1] + (0, .7, .2), line[4] + (0, .6, 0), line[7] + (0, .5, .2)], 8, 1.35, FINS, edge=SILVER), G.neck_rings(neck, [tuple(line[5]), tuple(line[6])], 2, .16, SILVER), studs=False)

    # ---- a collar of light: seven shards that float before its breast, the largest in the middle
    mid = np.array((0, -2.35, 5.10))
    b.part("Halo", "Body", "part", "float", tuple(mid))
    for k, glow in enumerate((CYAN_L, VIOLET_L, PINK_L)):
        b.part("HaloGlow" + ("", "2", "3")[k], "Halo", "glow", glow=glow)
    for i in range(7):
        w = i - 3
        g = np.radians(-90 + 27 * w)
        d, t = np.array((np.cos(g), np.sin(g), 0)), np.array((-np.sin(g), np.cos(g), 0))
        p, q = mid + d * 1.72 + (0, 0, -.62 + .10 * w * w), (1.9, 1.15, 1.5, 1.0)[abs(w)]
        b.solid("HaloGlow" + ("", "2", "3")[abs(w) % 3], [hull([p + (0, 0, .30 * q), p - (0, 0, .42 * q), p + t * .15 * q, p - t * .15 * q, p + d * .10 * q, p - d * .10 * q])], CYAN_L)
        b.solid("Halo", [hull([p + t * x * .22 * q + d * y * .13 * q + (0, 0, z * q) for x, y, z in ((-.62, -.9, .03), (.62, -.9, .03), (-.62, .9, .03), (.62, .9, .03), (-.55, -.8, -.07), (.55, -.8, -.07), (-.55, .8, -.07), (.55, .8, -.07))])], bone)

    # ---- head: a long narrow wedge, a brow like a blade
    H = E.Frame((0, -2.70, 7.50), 1.38, (10, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .22, -.05))))
    skull = hull([(.34, .48, .40), (.46, -.30, .50), (.62, .02, .16), (.60, -.46, .04), (.42, .40, -.24), (.44, -.55, -.20)], True)
    muzzle = hull([(.27, -.42, .40), (.15, -1.52, .12), (.20, -1.74, .06), (.25, -1.66, -.06), (.23, -1.62, -.16), (.14, -1.86, -.08), (.44, -.5, -.18)], True)
    ridge = hull([(.11, -.30, .62), (.05, -1.50, .24), (.17, -1.2, .14), (.24, -.30, .38)], True)
    brow = hull([(.10, -.70, .38), (.15, -1.02, .30), (.60, -.60, .54), (.86, .10, .72), (.66, -.36, .38), (.14, -.92, .20), (.36, -.06, .56)])
    cheek = hull([(.40, -.80, -.02), (.70, -.30, .10), (.80, .16, -.06), (.62, -.26, -.32), (.36, -.4, -.12)])
    head = F.skin(H(skull, muzzle, ridge, *both(brow, cheek)), 420, .04, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MOUTH, .55)
    head.mark([window(H.at((0, -.95, .30)), H.to((0, .45, -.9)), [(-.09, .80), (.09, .80), (.16, .10), (0, -.80), (-.16, .10)], size=H.k, deep=.6)], LILAC, False)
    E.eyes(b, head, H, (.42, -.74, .17), (-.52, .83, -.16), (20, 10, 52), CYAN_L, INDIGO, 1.0, deep=.55)
    b.put("Head", head)
    for s in "LR":
        e = 1 if s == "L" else -1                           # the two lobes of a manta, curled forward beside its jaws
        q = H(horn([(.56 * e, -.10, -.10), (1.02 * e, -.62, -.16), (1.06 * e, -1.28, -.10), (.80 * e, -1.74, .06)], .21, 6, 5, up=(0, 0, 1), flat=.45, full=.5))
        b.solid("Head", q, lambda c, n: ramp([(0, INDIGO), (.5, VIOLET), (1, ROSE)], (H.at((0, -.1, 0))[1] - c[:, 1]) / 2.2))
    b.solid("HeadGlow", H(gem((0, -.52, .60), (0, -.55, .8), 4, .24, .09, .10)), CYAN_L)

    # ---- the crown: seven fins with bright skins between them, spread behind the head
    b.part("Crown", "Head", "part", "ruffle", tuple(H.at((0, .30, .10))))
    b.part("CrownGlow", "Crown", "glow", glow=PINK_L)
    rays = []
    for i, g in enumerate(np.radians((-112, -74, -36, 0, 36, 74, 112))):
        d = np.array((np.sin(g), 0, np.cos(g)))
        long = (1.05, 1.40, 1.65, 1.95, 1.65, 1.40, 1.05)[i]
        root = np.array((0, .22, .08)) + d * (.40, .34, .30)[1 if abs(i - 3) > 1 else 2]
        rays.append([root, root + d * long * .55 + (0, .22, 0), root + d * long + (0, .95, .10)])
    for i in range(6):
        shape, grid, n = F.web(rays[i], rays[i + 1], sag=.30, billow=.06, rows=4, thick=.07)
        far = np.linalg.norm(grid[-1] - grid[0].mean(0), axis=1).max()
        o = grid[0].mean(0)
        s = F.bare([shape]).paint(lambda p, q: ramp([(0, INDIGO), (.45, (150, 70, 220)), (.8, ROSE), (1, (255, 190, 232))], np.linalg.norm(p - o, axis=1) / far))
        s.q = [q @ H.m.T * H.k + H.p for q in s.q]
        b.put("Crown", s, studs=False)
        b.solid("CrownGlow", H(gem(grid[3, 2] * .4 + grid[2, 2] * .6, n, 4, .17, .055, .07)), PINK_L)
    for i, q in enumerate(rays):
        t = np.array(q)
        t = np.vstack([t, t[2] + (t[2] - t[1]) * .30])
        b.solid("Crown", H(horn(t, .115, 5, 5, up=(0, 1, 0), full=.55)), lambda c, n: ramp([(0, NIGHT), (.5, INDIGO), (1, LILAC)], np.linalg.norm(c - H.at(q[0]), axis=1) / 2.4))

    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*E.row((.42, -.62, -.17), (.24, -1.52, -.14), 6, (.15, .22), .055), *both(horn([(.19, -1.62, -.12), (.21, -1.72, -.38), (.17, -1.64, -.62)], .078, 5, 3, up=(0, 1, 0), full=.45))), PALE)
    a, hinge = 24, np.array((0, -.28, -.20))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    jaw = F.skin(shut(hull([(.40, -.14, -.18), (.42, -.50, -.22), (.18, -1.56, -.20), (.10, -1.70, -.24), (.32, -.22, -.44), (.10, -1.46, -.42)], True)), 120, .035, 1, True).paint(hide)
    E.maw(jaw, H, E.floor(a), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    b.solid("Jaw", shut(*both(horn([(.24, -.70, -.38), (.34, -.55, -.62), (.36, -.25, -.84)], .10, 4, 3, up=(1, 0, 0), full=.4))), ROSE)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", shut(*E.row((.34, -.70, -.22), (.17, -1.44, -.20), 5, (.13, .17), .05, 1), *both(horn([(.10, -1.58, -.22), (.10, -1.64, -.02), (.08, -1.58, .12)], .055, 4, 3, up=(0, 1, 0), full=.45))), PALE)
    b.part("JawGlow", "Jaw", "glow", glow=CYAN_L)
    b.solid("JawGlow", shut(loft([(0, -.34, -.17), (0, -.80, -.145), (0, -1.20, -.16), (0, -1.40, -.19)], [(.18, .06), (.16, .06), (.10, .04), (.03, .02)], 6)), CYAN_L)

    # ---- two whip tails, each with bands of light and a blade at its end
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        path = curve([(.12, 2.15, 2.72), (.42, 3.05, 2.05), (1.00, 4.00, 1.25), (1.70, 5.00, .72), (2.30, 6.05, .82), (2.40, 6.95, 1.50), (2.05, 7.50, 2.35)], 14)
        r = np.linspace(.34, .07, 15)
        b.part("Tail" + tag, "Body", "part", "swish", (.2 * s, 2.2, 2.65))
        b.part("Tail" + tag + "2", "Tail" + tag, "part", "swish", tuple(path[7] * (s, 1, 1)))
        b.part("Tail" + tag + "2Glow", "Tail" + tag + "2", "glow", glow=PINK_L)
        for name, i0, i1 in (("Tail" + tag, 0, 7), ("Tail" + tag + "2", 7, 14)):
            q = [m(loft(path[i0:i1 + 1], r[i0:i1 + 1], 7))] + ([m(blob(path[7], (r[7] * 1.04,) * 3))] if i0 else [])
            b.put(name, F.bare(q).paint(hide))
        for i in range(2, 14, 2):
            p, t, side = F.along(path, i)
            b.solid("Tail" + tag + ("2Glow" if i > 7 else "2") if i > 7 else "Tail" + tag, [m(loft([p - t * .10, p, p + t * .10], [r[i] * 1.02, r[i] * 1.22, r[i] * 1.02], 7))], PALE)
        e, t, side = F.along(path, 14)
        up = np.cross(side, t)
        axe = G.tail_blade(e - t * .12, t, side, .95, [(0, HOT), (.6, ROSE), (1, (255, 214, 240))], SILVER, light=PINK_L)
        for part, q in zip(("Tail" + tag + "2", "Tail" + tag + "2Glow"), G.split(axe if s > 0 else G.mirror(axe), PINK_L)):
            b.put(part, q, studs=False)

    b.spot("Mouth", H.at((0, -1.6, -.4)), "Jaw")
    b.spot("Chest", (0, -2.5, 4.0), "Body")
    b.spot("TipL", (7.5, 4.6, 10.0), "WingL")
    b.spot("TipR", (-7.5, 4.6, 10.0), "WingR")
    b.spot("TailTipL", (2.0, 8.0, 3.2), "TailL2")
    b.spot("TailTipR", (-2.0, 8.0, 3.2), "TailR2")
    return b
