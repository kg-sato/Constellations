"""SaucerSquid (Cosmic): the mothership is alive. A kraken that wears its saucer as a crown of blades, one great eye under an iron brow, a beak, eight arms
that end in burning blades. Lanterns with caught light hang from the rim.
MOVE: 2.5 s. All arms draw in under the body (Tentacle1 to Tentacle8, .0 to .5), the eye closes to a slit; then they open one after the other like the
leaves of a flower, wide and flat (.6 to 1.2), the crown spins up, the eye tears open and the beak (Jaw) screams (1.2); it hangs like a star until 1.9
and turns by 45 degrees, then the arms sink back (1.9 to 2.5).
EFFECT: green (60, 255, 160): from the tips (TipA raised, TipB, TipC in front, TipD behind, each L and R) a straight beam to the ground (1.2 to 1.9), the eight feet of the beams draw a ring while it turns; a broad
soft cone from Under; rings of light run up the arms to Eye before it opens; square sparks rise inside the ring."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, hull, loft, mix
from beasts import _gear as G
from beasts import _mech as M
from beasts import _s9_cyber as C

LIGHT = (60, 255, 160)
A = np.array
hide = C.tone((142, 112, 246), (96, 70, 198), (36, 24, 92))
WHITE, STEEL, DARK, VIOLET = M.metal((252, 253, 255), (156, 160, 208)), M.metal((206, 208, 240), (104, 104, 164)), M.metal((66, 56, 118), (18, 14, 44)), M.metal((132, 100, 240), (46, 30, 118))
RIM = [(0, (104, 100, 160)), (.5, (190, 190, 230)), (1, (248, 248, 255))]
FIELD = [(0, (32, 22, 84)), (.5, (70, 50, 160)), (1, (124, 96, 230))]


def tentacle(b, i, angle, pts, r, long, up):
    """one arm: pts = [(how far out, height, how far to the side), ...]; armour outside, lamps inside, a curved blade at its end"""
    a = np.radians(angle)
    d, t = A((np.sin(a), -np.cos(a), 0)), A((np.cos(a), np.sin(a), 0))
    p = [A((0, 0, 0)) + d * o + t * q + (0, 0, z) for o, z, q in pts]
    line = curve(p, 11)
    rad = np.interp(np.linspace(0, 1, 12), [0, .12, .6, 1], [r, r * .98, r * .56, r * .30])
    name = "Tentacle%d" % i
    b.part(name, "Body", "part", "wave", tuple(p[0]))
    b.part(name + "Glow", name, "glow", glow=LIGHT)
    b.put(name, F.bare([loft(line, [(q, q * .92) for q in rad], 7, t)]).paint(lambda c, n: mix(hide(c, n), (28, 18, 78), np.clip((np.linalg.norm(c - p[0], axis=1) - 2.2) / 3.2, 0, .85))))
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    out = np.cross(way, t)
    out *= np.sign((out * A((0, 0, 1.0)) + out * d * .4).sum(1))[0] or 1
    for k, q in ((2, 1.0), (4, .84), (6, .66), (8, .50)):    # plates that get smaller towards the tip, one lamp between two
        w = rad[k] * 1.05
        b.solid(name, [M.plate(line[k] + out[k] * rad[k] * .72, out[k], way[k], A([(-.92, -.62), (.92, -.62), (1.04, .22), (0, 1.12), (-1.04, .22)]) * w, .16 * q + .04, .68, .16)], WHITE if k % 4 == 2 else VIOLET)
    for k in range(1, 10):
        b.solid(name + "Glow", [C.lamp(line[k] - out[k] * rad[k] * .86, -out[k], rad[k] * .56, .07)], LIGHT)
    e, w = line[-1], way[-1]
    b.solid(name, [loft([e - w * .30, e - w * .10, e + w * .16, e + w * .26], [r * .34, r * .58, r * .56, r * .36], 8, t), M.hoop(e - w * .42, w, r * .36, .05, .06, 7)], STEEL)
    u = A(up[0] * d + up[2] * t + A((0, 0, up[1])), float)
    cut, fire = M.blade([e + w * .10, e + w * long * .42 + u * .10, e + w * long * .70 + u * .42, e + w * long * .72 + u * 1.05], [r * .52, r * .92, r * .70, 0], .11, t, 6, 1, .34)
    cut2, fire2 = M.blade([e + w * .10, e + w * long * .42 + u * .10, e + w * long * .70 + u * .42, e + w * long * .72 + u * 1.05], [r * .52, r * .92, r * .70, 0], .11, t, 6, -1, .34)
    if (fire2[0].mean(0) - fire[0].mean(0)) @ u < 0:         # the outside of the bow burns
        cut, fire = cut2, fire2
    b.solid(name, [cut], WHITE)
    b.solid(name + "Glow", [fire], LIGHT)
    b.spot("Tip" + "ABCD"[(i - 1) // 2] + "RL"[i % 2], e + w * long * .7 + u * .9, name)


def build():
    b = F.Beast("SaucerSquid", "Cosmic", 8.0, 11.0)
    b.part("Body", None, "part", "squish", (0, 0, 5.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    b.part("BodyFace", "Body", "face")
    up = (0, 1, 0)
    # ---- the head: a heavy bell that narrows to the ring of arms
    head = F.skin([
        loft([(0, .16, 7.15), (0, .14, 6.60), (0, .06, 5.80), (0, .0, 5.0), (0, -.02, 4.35), (0, 0, 3.80), (0, 0, 3.45)],
             [(1.66, 1.58), (2.02, 1.88), (1.94, 1.78), (1.52, 1.42), (1.26, 1.16), (1.22, 1.16), (.80, .78)], 10, up, square=.95),
        *both(hull([(.10, -1.70, 6.10), (.30, -1.98, 6.44), (1.30, -1.62, 6.90), (1.95, -.70, 6.80), (1.40, -1.20, 6.10), (.20, -1.40, 6.70)]),
              hull([(.62, -1.52, 4.78), (1.20, -1.40, 5.10), (1.72, -.72, 5.00), (1.30, -.90, 4.42), (.70, -1.30, 4.42)]),
              blob((1.42, .62, 5.95), (.62, .90, .85)))], 270, .065, 2, True).paint(hide)
    b.put("Body", head)
    # ---- the eye: a steel socket, an iris with a burning rim, a slit; a brow of iron over it, a lower lid
    look = A((0, -1.0, -.06))
    e = A((0, -1.62, 5.52))
    ring = lambda out, r, w, h, n=12: M.hoop(e + look * out, look, r, w, h, n)                                  # noqa: E731
    b.solid("Body", [M.drum(e + (0, .10, 0), look, 1.14, .34, 14)], DARK)
    b.solid("Body", [ring(.30, 1.00, .13, .14)], WHITE)
    b.solid("BodyGlow", [loft([e + look * .20, e + look * .42, e + look * .58, e + look * .66], [.86, .80, .56, .24], 14, (0, 0, 1))], LIGHT)
    b.solid("BodyFace", [ring(.50, .64, .05, .06), hull([e + look * .52 + (x, 0, z) for x, z in ((-.17, 0), (.17, 0), (0, .60), (0, -.60))] + [e + look * .76 + (x, 0, z) for x, z in ((-.12, 0), (.12, 0), (0, .38), (0, -.38))])]
            + [hull([e + look * q + A((np.cos(a) * r + np.sin(a) * w, 0, np.sin(a) * r - np.cos(a) * w)) for r, w, q in ((.60, .045, .40), (.60, -.045, .40), (.60, .045, .56), (.60, -.045, .56), (.34, .0, .56), (.34, 0, .66))]) for a in np.radians(np.arange(8) * 45 + 22.5)], (14, 10, 40))
    b.solid("Body", [hull([(0, -2.28, 5.88), (0, -2.12, 6.30), (.62, -2.16, 6.30), (1.30, -1.70, 6.74), (1.72, -1.12, 7.0), (1.44, -1.30, 6.34), (.70, -1.96, 6.02), (0, -1.6, 5.98), (1.2, -1.2, 6.5), (0, -1.6, 6.5)], True)], WHITE)
    C.wear(b, "Body", G.place(G.join([G.plaque([(-.34, .30), (.34, .30), (.24, -.30), (0, -.62), (-.24, -.30)], RIM, FIELD, .07, .12, .10), G.place(G.jewel(.16, LIGHT, RIM, LIGHT), (0, -.17, .04))]), (0, -2.26, 6.34), (0, -1, .28)), LIGHT)
    b.solid("Body", both(hull([(.0, -1.98, 4.42), (.0, -2.10, 4.66), (.66, -1.92, 4.72), (1.20, -1.52, 5.06), (1.12, -1.36, 4.72), (.60, -1.70, 4.40), (.0, -1.5, 4.5)])), VIOLET)
    lid = F.bare([ring(.40, .46, .46, .30, 14)])
    for s in "LR":                                          # one eye: each lid is half of its shutter
        p = b.part("Lid" + s, "Body", "lid", "follow")
        half = [q for q in lid.q if (q.mean(0)[0] > 0) == (s == "L")]
        b.put("Lid" + s, F.Skin(half, [A((66, 46, 150), float)] * len(half)))
        p.offs = [tuple(look / np.linalg.norm(look)) for _ in p.verts]
    # lamps in two bows from the brow to the back, plates down the back of the head
    for s in (1, -1):
        for a, z, q in ((52, 6.34, .15), (68, 6.02, .19), (86, 5.80, .22), (104, 5.70, .19), (122, 5.72, .15), (78, 5.24, .13)):
            o = A((np.sin(np.radians(a)) * s, -np.cos(np.radians(a)), .06))
            hit = [(abs(F.normal(k) @ o), k.mean(0)) for k in head.q if F.normal(k) @ o > .3 and np.linalg.norm(np.cross(k.mean(0) - A((0, .05, z)), o)) < .34]
            if hit:
                at = max(hit, key=lambda h: h[0])[1]
                b.solid("BodyGlow", [C.lamp(at + o * .05, o, q, .08, 7)], LIGHT)
                b.solid("Body", [C.lamp(at, o, q + .13, .07, 7)], DARK)
    for z, y, k in ((6.35, 1.98, 1.0), (5.62, 1.86, .84), (4.98, 1.52, .66)):
        C.wear(b, "Body", G.place(G.plaque(A([(-.70, .36), (0, .56), (.70, .36), (.52, -.26), (0, -.62), (-.52, -.26)]) * k, RIM, FIELD, .08, .14, .12, bend=.35), (0, y, z), (0, 1, .08)), LIGHT)

    # ---- the beak, half open, a glow in the throat
    b.solid("BodyFace", [hull([(.62, -1.06, 4.42), (.46, -1.52, 4.36), (.10, -2.02, 4.24), (.0, -2.16, 3.98), (.0, -1.98, 3.52), (.12, -1.74, 3.90), (.50, -1.06, 4.02), (.10, -1.2, 4.5)], True)], WHITE)
    b.solid("BodyGlow", [hull([(.40, -1.12, 4.06), (.34, -1.12, 3.62), (.10, -1.56, 3.96), (.10, -1.40, 3.62)], True)], LIGHT)
    b.part("Jaw", "Body", "part", "snap", (0, -.98, 3.70))
    b.solid("Jaw", [hull([(.50, -.94, 3.72), (.44, -1.0, 3.36), (.10, -1.60, 3.22), (.0, -1.80, 3.40), (.0, -1.70, 3.56), (.30, -1.30, 3.56), (.1, -.9, 3.2)], True)], STEEL)

    # ---- fins at its sides
    for s, tag in ((1, "L"), (-1, "R")):
        b.part("Fin" + tag, "Body", "part", "flap", (1.55 * s, .75, 5.6))
        sail = G.sail([(1.50, .80, 6.45), (1.70, .80, 5.95), (1.62, .80, 5.40), (1.26, .72, 4.85), (1.02, .62, 4.40)], [(2.30, 1.40, 6.62), (2.84, 1.62, 5.80), (2.80, 1.64, 4.85), (2.24, 1.42, 4.00), (1.60, 1.10, 3.60)], .09,
                      [(0, (60, 40, 150)), (.6, (120, 86, 232)), (1, (110, 255, 190))], RIM, .26)
        b.put("Fin" + tag, sail if s > 0 else G.mirror(sail), studs=False)

    # ---- the crown: the saucer turns on its head
    c, z = A((0, .14, 0)), A((0, 0, 1.0))
    b.part("Crown", "Body", "part", "spin", (0, .14, 7.3))
    b.part("CrownGlow", "Crown", "glow", glow=LIGHT)
    turn = lambda rows: loft([c + (0, 0, h) for h, _ in rows], [r for _, r in rows], 16, up)                    # noqa: E731
    b.solid("Crown", [turn([(6.82, 1.95), (6.92, 2.50), (7.12, 3.02), (7.30, 3.22)])], VIOLET)
    b.put("Crown", F.bare([turn([(7.28, 3.24), (7.46, 3.02), (7.76, 2.12), (7.92, 1.66)])]).paint(WHITE))
    b.solid("Crown", [M.hoop(c + z * 7.29, z, 3.22, .15, .14, 16, 11.25, bevel=1), M.hoop(c + z * 7.94, z, 1.52, .14, .12, 16, bevel=1)], STEEL)
    b.solid("CrownGlow", [M.hoop(c + z * 7.29, z, 3.36, .06, .055, 16, 11.25, bevel=1), M.hoop(c + z * 6.90, z, 2.24, .10, .06, 16, bevel=1)], LIGHT)
    b.solid("CrownGlow", [turn([(7.90, 1.40), (8.26, 1.30), (8.58, .94), (8.74, .40)])], LIGHT)
    for i in range(8):
        a = np.radians(45 * i + 22.5)
        d, t = A((np.cos(a), np.sin(a), 0)), A((-np.sin(a), np.cos(a), 0))
        b.solid("Crown", [loft([c + d * r + z * h for r, h in ((1.46, 7.90), (1.36, 8.30), (.98, 8.64), (.20, 8.84))], [.09, .10, .09, .06], 5, t)], DARK)
        b.solid("Crown", [M.plate(c + d * 2.46 + z * 7.64, d * .36 + z, d, [(-.62, .28), (.62, .28), (.36, -.36), (-.36, -.36)], .07, .84)], VIOLET)
        b.solid("CrownGlow", [C.lamp(c + d * 3.40 + z * 7.29, d, .13), C.lamp(c + d * 2.78 + z * 6.99, d * .5 - z, .19, .08)], LIGHT)
    for i in range(8):                                      # blades: large, small
        a = np.radians(45 * i)
        d, t = A((np.cos(a), np.sin(a), 0)), A((-np.sin(a), np.cos(a), 0))
        k = 1.0 if i % 2 == 0 else .58
        cut, fire = C.sword(c + d * 2.78 + z * 7.36, c + d * (3.02 + .86 * k) + z * (7.36 + 2.30 * k), t, .36 * (.6 + .4 * k), .10, 1)
        if fire[0].mean(0) @ d < cut[0].mean(0) @ d:
            cut, fire = C.sword(c + d * 2.78 + z * 7.36, c + d * (3.02 + .86 * k) + z * (7.36 + 2.30 * k), t, .36 * (.6 + .4 * k), .10, -1)
        b.solid("Crown", [cut], WHITE if k == 1 else VIOLET)
        b.solid("CrownGlow", [fire], LIGHT)
    b.solid("Crown", [M.drum(c + z * 8.86, z, .26, .12, 8), C.rod(c + z * 8.9, c + z * 9.75, .06, 6)], STEEL)
    b.solid("CrownGlow", [F.gem(c + z * 9.86, (0, -1, 0), 4, .34, .11, .11)], LIGHT)
    # lanterns with caught light on a rail under the saucer: it stands still, so they never pass before the eye
    b.solid("Body", [M.hoop(c + z * 7.00, z, 2.98, .07, .06, 16, 11.25, bevel=1)], STEEL)
    b.part("Lanterns", "Body", "part", "sway", (0, .14, 7.0))
    for i, a in enumerate(np.radians((8, 90, 172))):
        d = A((np.cos(a), np.sin(a), 0))
        p = c + d * 2.98 + z * 6.98
        drop = (.62, .96, .78)[i]
        b.put("Lanterns", G.chain([tuple(p + z * .05), tuple(p - z * drop * .5), tuple(p - z * drop)], .34, RIM), studs=False)
        C.wear(b, "Lanterns", G.place(G.lantern(.74, RIM, LIGHT), p - z * (drop - .04), d), LIGHT)

    # ---- eight arms: two raised to strike, the others hang and curl, no two at one height
    for i, (a, pts, r, long, u) in enumerate((
            (80, [(.80, 3.92, 0), (1.90, 2.90, .10), (3.15, 2.70, .20), (3.95, 3.70, .10), (3.90, 4.95, -.20)], .50, 1.7, (-.55, .75, -.2)),
            (-76, [(.80, 3.92, 0), (1.85, 2.70, -.10), (3.05, 2.05, -.25), (3.95, 2.60, -.15), (4.15, 3.75, .15)], .50, 1.7, (-.45, .85, .2)),
            (48, [(.86, 3.90, 0), (2.05, 3.05, .15), (2.95, 1.70, .10), (3.55, .75, -.20), (4.35, .80, -.45)], .46, 1.4, (.15, 1.0, -.2)),
            (-46, [(.86, 3.90, 0), (2.10, 3.20, -.15), (3.15, 2.10, -.10), (3.70, 1.05, .20), (4.45, .95, .45)], .46, 1.4, (.15, 1.0, .2)),
            (14, [(.66, 3.66, .10), (1.25, 2.60, .30), (1.60, 1.50, .38), (1.95, .72, .42), (2.60, .46, .56)], .38, 1.1, (.45, .80, .2)),
            (-14, [(.66, 3.66, -.10), (1.15, 2.50, -.25), (1.40, 1.35, -.34), (1.75, .56, -.38), (2.40, .36, -.60)], .38, 1.1, (.45, .80, -.2)),
            (138, [(.86, 3.90, 0), (1.80, 2.80, .20), (2.50, 1.50, .30), (3.20, .75, .10), (3.95, 1.05, -.25)], .44, 1.4, (.10, 1.0, -.1)),
            (-138, [(.86, 3.90, 0), (1.80, 2.95, -.20), (2.65, 1.85, -.30), (3.45, 1.25, -.10), (4.15, 1.65, .25)], .44, 1.4, (.05, 1.0, .1)))):
        tentacle(b, i + 1, a, pts, r, long, u)
    b.spot("Eye", e + look * .8, "Body")
    b.spot("Under", (0, 0, 3.3), "Body")
    b.spot("Beak", (0, -1.9, 3.5), "Body")
    b.spot("Dome", (0, .14, 8.8), "Crown")
    return b
