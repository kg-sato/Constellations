"""KaleidoChameleon (Mythic): a three-horned chameleon dragon. A sail of coloured glass on a high back, eyes in turrets, a tail wound up
like a spring, and kaleidoscope signs on its flanks.
MOVE: 2.2 s. 0 to 0.5 s it leans back on its hind legs, both turrets (EyeL, EyeR) turn to the front and the Jaw opens 25 degrees; 0.5 to 0.7 s
the Tongue shoots out to 4 times its length and the Tail unwinds by 60 degrees; 0.7 to 0.9 s it snaps back; 0.9 to 2.2 s a wave of colour runs
from Head over Body to Tail (each part's tint one step round the colour wheel and back, 0.25 s apart).
EFFECT: at the tip of the tongue a ring of six flat triangles (yellow, cyan, green) that turns and closes like a kaleidoscope; during the wave
glass tiles (triangles and rhombs) float up from SailA, SailB and SailC, turn over and fade."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, ramp, star, stroke, window
from beasts import _cloudlands as E
from beasts import _gear as G
from beasts._hair import Comb

LEAF, LIME, TEAL, SKY, NIGHT = (64, 206, 76), (164, 244, 92), (14, 122, 116), (44, 176, 240), (16, 44, 92)
SUN, AMBER, IVORY = (255, 222, 74), (240, 150, 28), (255, 248, 206)
LIGHT = (255, 236, 96)
MOUTH, DARK = (176, 32, 84), (18, 104, 70)


def scale(c, n):
    """green at the head, sky blue at the tail; light above, deep teal below"""
    t = np.clip((c[:, 1] + 2.6) / 5.0, 0, 1)
    base = ramp([(0, LEAF), (.45, (38, 196, 132)), (.8, (34, 178, 214)), (1, SKY)], t)
    top = ramp([(0, LIME), (.5, (104, 236, 160)), (1, (128, 224, 255))], t)
    low = ramp([(0, (18, 116, 84)), (.6, TEAL), (1, (24, 84, 170))], t)
    return mix(mix(base, top, np.clip(n[:, 2], 0, 1)[:, None][:, 0] * .8), low, np.clip(-n[:, 2], 0, 1) * .75)


def rosette(skin, mid, look, r):
    """a kaleidoscope sign: a dark star, a yellow one turned against it, a pale middle"""
    skin.mark(F.at(mid, star((0, 0, 0), look, 6, r, r * .60)), NIGHT, False)
    skin.mark(F.at(mid, star((0, 0, 0), look, 6, r * .74, r * .36, roll=30)), SUN, False)
    return skin.inlay([window(mid, look, [(r * .27 * math.cos(a), r * .27 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])], LIGHT, .03, False)


def leg(b, tag, hip, knee, hock, foot, r):
    up, low, claws = F.limb(hip, knee, hock, foot, r, (120, 180), w=1.0, l=1.25, h=.46, toes=2, claw=1.15)
    s = 1 if hip[0] > 0 else -1
    up.paint(scale)
    low.paint(scale)
    k, w = np.array(knee, float), np.array(hock, float)
    for i in range(2):                                      # bands round the shin
        p = k * (.66 - .36 * i) + w * (.34 + .36 * i)
        low.mark([window(p, (-s, 0, 0), [(-2, .09), (2, .09), (2, -.09), (-2, -.09)], deep=.7)], SUN if i else NIGHT, **F.ROUND)
    b.leg(tag, hip, knee, up, low)
    b.solid("Shin" + tag, claws, IVORY)
    back = k + (0, r[1] * .5, 0) if tag[0] == "F" else w + (0, r[2] * .5, 0)
    b.put("Shin" + tag, G.claw([back, back + (s * .06, .34, .10), back + (s * .10, .66, .40)], .17, [(0, AMBER), (1, IVORY)]), studs=False)


def build():
    b = F.Beast("KaleidoChameleon", "Mythic", 7.8, 8.0)

    # ---- body: tall and narrow, a hunched back
    b.part("Body", None, "part", "breathe", (0, .2, 3.4))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, 2.15, 2.75), (0, 1.55, 2.95), (0, .75, 3.25), (0, -.1, 3.45), (0, -.95, 3.40), (0, -1.65, 3.45), (0, -2.05, 3.60)],
             [(.46, .46, .44), (.80, .78, .78), (.96, 1.05, 1.02), (1.04, 1.18, 1.10), (1.06, 1.00, 1.02), (.88, .78, .84), (.66, .62, .64)], 8, square=.88),
        *both(blob((.66, -1.05, 3.15), (.48, .66, .74)), blob((.56, 1.40, 2.85), (.44, .68, .64)))], 270, .055, 2, True).paint(scale)
    for s in (1, -1):
        look = (-s, 0, 0)
        glow = [rosette(body, np.array((.9 * s, y, z)), look, r) for y, z, r in ((.12, 3.50, .56), (.95, 3.22, .34))]
        b.put("BodyGlow", *glow)
        rows = [(-.92 + .30 * i, 4.22 - .05 * abs(i - 2) ** 1.6, .15 - .012 * i) for i in range(7)] + [(-.60 + .40 * i, 2.76 - .02 * i, .13) for i in range(4)] + [(-.62, 3.62, .16), (-.46, 3.30, .11)]
        b.solid("Body", E.bumps(Comb(body), [(1.1 * s, y, z, r) for y, z, r in rows], 4, .5, 1.35), lambda c, n: mix(scale(c, n), LIME, .55 + .3 * n[:, 2]))       # raised scales
    b.put("Body", body)
    belly = [(0, -1.95, 3.2), (0, -1.55, 2.68), (0, -.85, 2.48), (0, -.05, 2.46), (0, .75, 2.44), (0, 1.45, 2.42)]
    b.solid("Body", F.scutes(belly, [.42, .50, .52, .50, .44, .36], [.12, .08, .08, .08, .08, .08], lambda i: (0, -.8, -.6) if i < 1 else (0, -.1, -1)), lambda c, n: mix((222, 196, 84), IVORY, .5 - .6 * n[:, 2]))

    # ---- the sail: panes of coloured glass between six bony rays
    feet = [(0, -.88, 4.22), (0, -.40, 4.50), (0, .18, 4.48), (0, .80, 4.18), (0, 1.38, 3.72), (0, 1.90, 3.22)]
    tips = [(0, -.82, 6.10), (0, -.20, 7.05), (0, .75, 7.25), (0, 1.80, 6.55), (0, 2.45, 5.45), (0, 2.65, 4.25)]
    glass = [((20, 160, 120), (150, 246, 150)), ((16, 140, 160), (96, 236, 226)), ((26, 120, 206), (110, 214, 255)), ((40, 92, 206), (122, 190, 255)), ((52, 70, 190), (150, 176, 255))]
    for i in range(5):
        a, c = [feet[i], (np.array(feet[i]) + tips[i]) / 2 + (0, .10, 0), tips[i]], [feet[i + 1], (np.array(feet[i + 1]) + tips[i + 1]) / 2 + (0, .10, 0), tips[i + 1]]
        shape, grid, n = F.web(a, c, sag=.16, billow=0, rows=3, thick=.09)
        lo, hi = glass[i]
        o, far = np.array(feet[i]), np.linalg.norm(np.array(tips[i]) - feet[i])
        pane = F.bare([shape])
        pane.paint(lambda p, q: ramp([(0, lo), (.55, mix(lo, hi, .55)), (1, hi)], np.linalg.norm(p - o, axis=1) / far + .13 * np.sin(p[:, 1] * 23 + p[:, 2] * 17)))
        b.put("Body", pane, studs=False)
        q = grid[2, 2]               # one rhomb of light in every pane
        d = (np.array(tips[i]) + tips[i + 1] - feet[i] - feet[i + 1]) / 2
        d /= np.linalg.norm(d)
        e, k = np.array((0, d[2], -d[1])), (.20, .25, .25, .20, .14)[i]
        b.solid("BodyGlow", [hull([q + d * k * 1.7, q - d * k * 1.7, q + e * k, q - e * k, q + (.11, 0, 0), q - (.11, 0, 0)])], LIGHT)
    for f, t in zip(feet, tips):
        f, t = np.array(f, float), np.array(t, float)
        d = (t - f) / np.linalg.norm(t - f)
        b.solid("Body", [loft([f - d * .3, (f + t) / 2 + (0, .10, 0), t + d * .04, t + d * .42], [.17, .12, .08, 0], 5, (0, 1, 0))], lambda c, n: ramp([(0, NIGHT), (.35, TEAL), (.72, AMBER), (1, SUN)], np.linalg.norm(c - f, axis=1) / np.linalg.norm(t - f)))

    for name, places in (("TilesA", (((.95, .70, 6.35), .30, 0), ((-.80, 2.30, 6.05), .22, 3))), ("TilesB", (((-1.05, .10, 6.55), .24, 2), ((.85, 1.95, 5.75), .26, 1))), ("TilesC", (((1.15, -.55, 5.75), .18, 3), ((-1.10, 1.25, 5.55), .28, 0)))):
        b.part(name, "Body", "part", "float", places[0][0])
        b.part(name + "Glow", name, "glow", glow=LIGHT)
        for p, q, k in places:                              # a pane in a dark setting with a point of light
            n_ = 3 + k % 2
            p, look = np.array(p), np.array((.35 * np.sign(p[0]), -1, .12 * (k - 1)))
            look /= np.linalg.norm(look)
            r = np.cross(look, (0, 0, 1))
            r /= np.linalg.norm(r)
            u = np.cross(r, look)
            ring = lambda s_, d_, p=p, r=r, u=u, look=look, n_=n_, k=k, q=q: [p + (r * np.sin(a) + u * np.cos(a)) * q * s_ + look * d_ for a in 2 * np.pi * np.arange(n_) / n_ + .35 * k]        # noqa: E731
            b.solid(name, [hull(ring(1.0, .05) + ring(1.0, -.05))], AMBER)
            b.solid(name, [hull(ring(.80, .085) + ring(.80, -.085))], glass[k][1])
            b.solid(name + "Glow", [hull(ring(.34, .115) + ring(.34, -.115))], LIGHT)

    front, hind = ((.50, .60), .42, .33), ((.50, .66), .42, .31)
    leg(b, "FL", (.84, -1.15, 3.05), (1.42, -.78, 1.92), (1.24, -1.62, .82), (1.26, -1.92), front)
    leg(b, "FR", (-.84, -1.15, 3.05), (-1.42, -.52, 1.92), (-1.24, -1.02, .80), (-1.26, -1.24), front)
    leg(b, "HL", (.72, 1.45, 2.85), (1.36, .95, 1.80), (1.18, 1.95, .92), (1.22, 1.66), hind)
    leg(b, "HR", (-.72, 1.45, 2.85), (-1.36, .72, 1.80), (-1.18, 1.46, .88), (-1.22, 1.16), hind)

    # ---- head: a casque like a helmet, three long horns, eyes in turrets
    H = E.Frame((0, -2.15, 3.92), 1.42, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .25, -.05))))
    skull = hull([(.40, .42, .55), (.56, .30, .05), (.66, -.30, .14), (.50, -.38, .52), (.50, .30, -.34), (.56, -.45, -.24), (.40, -1.12, .10), (.38, -1.10, -.22), (.24, -1.50, .02), (.22, -1.46, -.20), (.20, -1.05, .30)], True)
    casque = hull([(.30, -.40, .58), (.44, .10, .62), (.34, .52, .40), (.06, .18, 1.06), (.07, .66, 1.16), (.10, .66, .70), (.06, -.42, .72)], True)
    rim = hull([(.36, -.55, .46), (.50, -.62, .38), (.66, -.10, .60), (.56, .50, .72), (.46, .55, .50), (.60, -.05, .36), (.40, .0, .66)])
    cheek = hull([(.46, -.60, -.08), (.72, -.15, .02), (.74, .20, -.20), (.52, -.40, -.32), (.40, .20, -.36)])
    head = F.skin(H(skull, casque, *both(rim, cheek)), 360, .045, 1, True).paint(scale)
    E.maw(head, H, (0, 0, -1), MOUTH, .55, -.3, -.12)
    for i in range(3):                                      # rays that run up the casque
        head.mark([window(H.at((.4, .02 + .22 * i, .72 + .07 * i)), H.to((-1, 0, -.25)), [(-.05, -.28), (.09, -.26), (.02, .34)], size=H.k, deep=.8)], (NIGHT, SUN, NIGHT)[i])
    head.mark(stroke(H.at((.5, -.9, 0)), H.to((-.9, .4, 0)), [(-.46, -.10), (-.05, -.05), (.42, -.14)], (.03, .10, .04), size=H.k, deep=.7), NIGHT)
    b.put("Head", head)
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    HORNS = [(0, (120, 62, 20)), (.35, AMBER), (.72, SUN), (1, IVORY)]
    w_ = lambda *p: [H.at(q) for q in p]                                                                       # noqa: E731
    b.put("Head", G.horn(w_((0, -1.16, .14), (0, -1.60, .46), (0, -2.05, .62), (0, -2.55, .92)), .27, HORNS, 4, socket=(28, 132, 80)), studs=False)
    for p, r, k in ((((.34, -.50, .54), (.44, -1.05, .96), (.56, -1.62, 1.16), (.60, -2.12, 1.56)), .28, 5), (((.50, .40, .0), (.86, .74, .10), (.98, 1.12, .34)), .19, 3)):
        h_ = G.horn(w_(*p), r, HORNS, k, socket=(28, 132, 80))
        b.put("Head", h_, G.mirror(h_), studs=False)
        if k == 5:                                          # gold cuffs with a stone of glass
            h_ = G.cuffs(w_(*p), r * 1.14, (.34, .50), .06, light=LIGHT)
        else:                                               # a drop of glass swings from the cheek horn
            h_ = G.place(G.earring(.36, G.GOLD, SKY), H.at(np.array(p[1]) * .4 + np.array(p[2]) * .6) - (0, 0, .02), (0, -1, 0))
        for side in (h_, G.mirror(h_)):
            for part, q in zip(("Head", "HeadGlow"), G.split(side, LIGHT)):
                b.put(part, q, studs=False)
    # the third eye: a set stone on the brow
    for part, s in zip(("Head", "HeadGlow"), G.split(G.place(G.jewel(.24, LIGHT, G.GOLD, light=LIGHT), H.at((0, -.58, .60)), H.to((0, -.75, .66))), LIGHT)):
        b.put(part, s, studs=False)
    for s, tag in ((1, "L"), (-1, "R")):                    # turrets: rings of scales round a small burning eye
        o, way = np.array((.54 * s, -.58, .20)), np.array((.70 * s, -.71, .02))
        way /= np.linalg.norm(way)
        b.part("Eye" + tag, "Head", "part", "swivel", tuple(H.at(o)))
        side = np.cross(way, (0, 0, 1))
        for r0, r1, a, c, tone in ((.37, .35, -.12, .15, LEAF), (.315, .29, .08, .26, TEAL), (.255, .20, .20, .36, NIGHT)):
            b.solid("Eye" + tag, H(loft([o + way * a, o + way * (a + c) * .5, o + way * c], [r0 * .94, r0, r1], 8)), lambda c_, n, tone=tone: mix(tone, (255, 255, 255), .18 * n[:, 2]))
        b.part("Eye" + tag + "Glow", "Eye" + tag, "glow", glow=LIGHT)
        out = side * s if side[0] * s > 0 else -side * s     # a heavy lid of bone, low towards the nose
        lid_ = [o + way * w + out * x * s + np.array((0, 0, z)) for w, x, z in ((-.05, -.36, .20), (.40, -.30, .05), (.40, .30, .24), (-.05, .40, .36), (.0, -.20, .44), (.34, -.12, .26), (.30, .26, .40), (.0, .24, .56))]
        b.solid("Eye" + tag, H(hull(lid_)), lambda c_, n: mix(mix(LEAF, LIME, np.clip(n[:, 2], 0, 1)), DARK, np.clip(-n[:, 2], 0, 1)))
        e = o + way * .365
        lean = 1 if side[0] * s > 0 else -1
        lens = lambda k, t: hull([e + side * x * k + np.array((0, 0, z * k)) + way * y * t for x, z in ((-.17, -.06 * lean), (.0, .05), (.17, .06 * lean), (.02, -.09)) for y in (-1, 1)])     # noqa: E731
        b.solid("Eye" + tag + "Glow", H(lens(1, .03)), LIGHT)
        lid = b.part("Lid" + tag, "Eye" + tag, "lid", "follow")
        q = [e + side * x + np.array((0, 0, z)) + way * .04 for x, z in ((-.18, -.02), (-.02, .12), (.18, .02), (.02, -.12))]
        q = [H.at(p) for p in q]
        q = q if F.normal(q) @ H.to(way) > 0 else q[::-1]
        b.put("Lid" + tag, F.Skin([np.array(q)], [np.array(LEAF, float)]))
        lid.offs = [tuple(H.to(way)) for _ in lid.verts]
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*E.row((.52, -.55, -.20), (.27, -1.36, -.17), 6, (.14, .22), .06), *both(horn([(.13, -1.45, -.16), (.14, -1.52, -.34), (.12, -1.47, -.50)], .06, 4, 3, up=(0, 1, 0), full=.45))), IVORY)

    a, hinge = 20, np.array((0, -.20, -.22))
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    shut = H.open(hinge, a)
    jaw = F.skin(shut(hull([(.50, .0, -.24), (.54, -.40, -.26), (.36, -1.10, -.26), (.20, -1.44, -.24), (.40, -.05, -.60), (.28, -.95, -.58), (.14, -1.34, -.44)], True)), 130, .04, 1, True).paint(scale)
    E.maw(jaw, H, E.floor(a), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    for i, k in enumerate((1.0, .66, .82)):                 # a beard of blades: large, small, middle
        p = shut((np.array([(.27 - .07 * i, -.40 - .36 * i, -.50), (.27 - .07 * i, -.12 - .36 * i, -1.10)]), []))[0][0]
        f_ = G.fin(p[0], p[1] - p[0], H.to((0, 1, 0)), .58 * k, .20 * k, [(0, AMBER), (.6, SUN), (1, IVORY)], bend=.10)
        b.put("Jaw", f_, G.mirror(f_), studs=False)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", shut(*E.row((.44, -.55, -.27), (.22, -1.34, -.25), 5, (.13, .22), .055, 1)), IVORY)
    b.part("Tongue", "Jaw", "part", "none", tuple(shut((np.array([(0, -.45, -.18)]), []))[0][0][0]))
    b.solid("Tongue", shut(loft([(0, -.35, -.20), (0, -.95, -.16), (0, -1.22, -.12), (0, -1.50, -.08), (0, -1.72, -.08)], [(.13, .08), (.13, .09), (.18, .14), (.20, .17), (.10, .09)], 8)), lambda c, n: mix((214, 48, 96), (255, 132, 160), .5 + .5 * n[:, 2]))

    # ---- tail: it runs back and winds up into a spring
    b.part("Tail", "Body", "part", "swish", (0, 2.05, 2.75))
    mid, turns, m = np.array((0, 3.55, 3.42)), 1.70, 26
    line = [(0, 1.85, 2.80), (0, 2.40, 2.38), (.02, 3.00, 2.04)]
    for i in range(m):
        t = i / (m - 1)
        g, r = -math.pi / 2 + t * turns * 2 * math.pi, 1.40 - 1.05 * t ** .85
        line.append(mid + (.06 + .46 * t, r * math.cos(g), r * math.sin(g)))
    line = np.array(line)
    thick = np.r_[(.42, .38, .34), np.linspace(.32, .11, m)]
    coil = loft(line, thick, 7, (1, 0, 0))
    share = lambda c: np.argmin(np.linalg.norm(c[:, None] - line[None], axis=2), axis=1)                       # noqa: E731

    def bands(c, n):
        i = share(c)
        base = mix(mix(ramp([(0, (36, 182, 196)), (.4, SKY), (1, (92, 96, 236))], i / len(line)), (170, 232, 255), np.clip(n[:, 2], 0, 1) * .5), (20, 60, 150), np.clip(-n[:, 2], 0, 1) * .6)
        return np.where((i % 4 == 0)[:, None], np.array(SUN, float), base)
    b.put("Tail", F.bare([coil]).paint(bands))
    for i in range(4, len(line) - 6, 3):                    # thorns on the outside of the spring
        o = line[i] - mid if i > 3 else np.array((0, 0, -1.0))
        o[0] = 0
        o /= np.linalg.norm(o)
        t = line[i + 1] - line[i - 1]
        t /= np.linalg.norm(t)
        p, q = line[i] + o * thick[i] * .75, thick[i]
        b.put("Tail", G.fin(p, o + t * .55, t, q * (2.5, 1.5, 2.0)[(i // 3) % 3], q * .8, [(0, (170, 84, 20)), (.5, AMBER), (1, SUN)]), studs=False)

    b.spot("Mouth", H.at((0, -1.6, -.35)), "Jaw")
    b.spot("SailA", (0, -1.0, 5.6), "Body")
    b.spot("SailB", (0, .4, 6.3), "Body")
    b.spot("SailC", (0, 1.9, 5.4), "Body")
    b.spot("TailTip", tuple(line[-1]), "Tail")
    return b
