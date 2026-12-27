"""NovaCaterpillar (Mythic): an armoured nova worm. It rears up on heavy plates, a heart of light burns in every segment, horns and scythe arms.

MOVE: rears a little higher and spreads its arms (0.5 s), its hearts Heart1 to Heart8 light one after another from tail to head (0.9 s), it bursts and falls back into its stance (0.5 s); 1.9 s in all.
EFFECT: each heart throws two short sparks as it lights; at the end a small nova at Nova, between its horns: a white-gold ball that opens into a flat pink and orange ring of blocks, eight rays, then embers that sink from the plates."""
import math

import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, move, ramp, stroke, window
from beasts import _gear as G

HIDE, EMBER, DARK = (246, 56, 164), (150, 20, 112), (66, 14, 58)
TOP, PLATE, SHELL, PLUM = (255, 190, 82), (255, 134, 44), (214, 66, 34), (104, 20, 70)
BONE, SAND = (255, 246, 226), (228, 176, 132)
GLOW = (255, 226, 96)
HORN = [(0, (122, 20, 84)), (.34, (226, 92, 120)), (.62, BONE), (1, (255, 255, 255))]


def hide(c, n):
    return mix(HIDE, EMBER, np.clip(.45 - .55 * n[:, 2] - .15 * n[:, 1], 0, 1))


def bone(c, n):
    return mix(SAND, BONE, np.clip(.55 + .6 * n[:, 2], 0, 1))


def build():
    b = F.Beast("NovaCaterpillar", "Mythic", 7.6, 7.5)
    # the middle line: the tail on the ground behind it, then up like a cobra
    line = curve([(1.55, 4.25, .52), (1.05, 3.35, .78), (.42, 2.42, 1.02), (.08, 1.42, 1.20), (0, .50, 1.52), (0, -.10, 2.42), (0, -.10, 3.52), (0, -.46, 4.55)], 7)
    r = np.array([.52, .74, .94, 1.10, 1.22, 1.20, 1.08, .92])
    home = ["Coil3", "Coil2", "Coil", "Body", "Body", "Neck", "Neck2", "Neck3"]
    b.part("Body", None, "part", "breathe", (0, .8, 1.3))
    for name, up, i in (("Neck", "Body", 5), ("Neck2", "Neck", 6), ("Neck3", "Neck2", 7)):                        # each ring of its body bends for itself
        b.part(name, up, "part", "nod", (0, .30, 1.95) if i == 5 else tuple((line[i] + line[i - 1]) / 2))
    for name, up, i in (("Coil", "Body", 2), ("Coil2", "Coil", 1), ("Coil3", "Coil2", 0)):
        b.part(name, up, "part", "slither", tuple((line[i] + line[i + 1]) / 2))
    flesh = {n: [] for n in home}
    for i, (p, part) in enumerate(zip(line, home)):
        _, t, side = F.along(line, i)
        up = np.cross(t, side)
        up = up if up @ np.array((0, .5, 1.0)) > 0 else -up
        side = np.cross(up, t)
        side *= np.sign(side[0])
        q = r[i]
        L_ = np.linalg.norm(line[min(i + 1, 7)] - line[max(i - 1, 0)]) / (2 if 0 < i < 7 else 1) * .5
        at = lambda x, y, z, p=p, side=side, up=up, t=t: p + side * x + up * y + t * z                          # noqa: E731
        flesh[part].append(loft([p - t * L_ * 1.15, p - t * L_ * .45, p + t * L_ * .45, p + t * L_ * 1.15], [(q * .70, q * .62), (q * .96, q * .86), (q * .96, q * .86), (q * .72, q * .64)], 8, up))
        # a shield over its back that flares out over the next one, ridge and spikes
        rows = ((L_ * .95, 1.00, 100), (L_ * .25, 1.13, 104), (-L_ * .75, 1.24, 98), (-L_ * 1.05, 1.16, 90))
        shell = F.bare([hull([at(math.sin(math.radians(a * w / 100)) * q * k, math.cos(math.radians(a * w / 100)) * q * k * .94, z) for z, k, w in rows for a in (-100, -62, -24, 24, 62, 100)])]).paint(
            lambda c, n, p=p, t=t, L_=L_: ramp([(-1.1, PLUM), (-.62, SHELL), (-.2, PLATE), (1, TOP)], (c - p) @ t / L_))
        w = q * 1.05                                        # engraved: a chevron, a bar on each side, a spot
        for pts, wide in (([(-.62, .02), (-.30, .10), (0, .34), (.30, .10), (.62, .02)], (.02, .10, .15, .10, .02)), ([(-.50, -.26), (0, -.02), (.50, -.26)], (.02, .09, .02))):
            shell.mark(stroke(p, -up, [(x * w, z * L_ * 1.6) for x, z in pts], np.array(wide) * w, up=t), HIDE, False, least=.2)
        for s in (-1, 1):
            shell.mark(stroke(p, -side * s, [(-.55 * L_, -.02 * q), (.1 * L_, .10 * q), (.62 * L_, .06 * q)], np.array((.03, .13, .03)) * q, up=up), HIDE, False, least=.45)
        b.put(part, shell, studs=False)
        k = .55 + .45 * q
        k *= (1, .62, .82)[i % 3]                           # large, small, middle
        b.put(part, G.thorn(at(0, q * 1.04, -L_ * .1), up - t * .75, 1.05 * k, .23 * k, HORN, scale=SHELL if i % 3 != 1 else None, bend=tuple(-t * .5)), studs=False)
        for s in (-1, 1) if i > 1 else ():
            b.put(part, G.fin(at(s * q * .98, q * .50, -L_ * .15), side * s + up * .35 - t * .7, -t, .80 * k, .21 * k, HORN), studs=False)
        # the heart: in front where it stands up, on both flanks where it lies
        name = "Heart%d" % (i + 1)
        b.part(name, part, "glow", glow=GLOW)
        if i >= 4:
            spots = [(at(0, -q * .93, 0), -up, .40 * q) if i > 4 else (np.array((0, -.74, 1.40)), np.array((0, -1, -.25)), .34 * q)]
        else:
            spots = [(at(s * q * .97, -q * .30, L_ * .05), side * s - up * .30, .33 * q) for s in (-1, 1)]
        for c, look, w in spots:
            look = look / np.linalg.norm(look)
            b.solid(part, [loft([c - look * .22, c + look * .03, c + look * .10], [w * 1.42, w * 1.36, w * 1.06], 6, t)], lambda c_, n: mix(DARK, PLUM, np.clip(n[:, 2], 0, 1)))
            b.solid(name, [loft([c - look * .05, c + look * .13, c + look * .24], [w * .98, w * .92, w * .45], 6, t)], GLOW)
        b.spot(name, spots[0][0] if i >= 4 else at(0, q * 1.15, 0), part)
        # legs like spikes on the ground, arms like scythes above
        for s in (-1, 1):
            if i < 5:
                hip, foot = at(s * q * .72, -q * .42, 0), at(s * (q * 1.42 + .1), 0, .10)
                foot[2] = 0
                knee = (hip + foot) / 2 + side * s * .26 * q + (0, 0, .34 * q)
                shape = [loft([hip, knee, knee * .4 + foot * .6, foot], [.22 * q, .20 * q, .15 * q, 0], 5, t)]
                b.solid(part, shape, lambda c, n, z=knee[2]: np.where((c[:, 2] > z * .62)[:, None], np.array(EMBER, float), bone(c, n)))
            else:
                j = i - 5
                hip = at(s * q * .84, -q * .34, 0)
                elbow = hip + np.array((s * (.72 + .12 * j), -.18, -.10 + .26 * j))
                wrist = elbow + np.array((s * .10, -.62 - .10 * j, .20 + .12 * j))
                tip = wrist + np.array((-s * (.42 + .06 * j), -.72 - .16 * j, -.34 + .10 * j))
                b.solid(part, [loft([hip, elbow, wrist], [.20, .22, .17], 6, (0, 0, 1))], hide)
                b.solid(part, [blob(elbow, (.27,) * 3)], PLATE)
                b.put(part, G.claw([wrist - (wrist - elbow) * .1, wrist * .6 + tip * .4 + np.array((s * .16, -.16, .20)), tip], .25, HORN[1:], cuff=G.GOLD), studs=False)
    flesh["Neck"].append(blob((0, .24, 2.0), (1.0, .85, .80)))
    for i in (0, 1, 2, 5, 6):                               # a ball in every joint
        flesh[home[i]].append(blob(tuple((line[i] + line[i + 1]) / 2), (min(r[i], r[i + 1]) * .78,) * 3))
    for part, n in (("Coil", 80), ("Coil2", 80), ("Coil3", 70), ("Body", 160), ("Neck", 100), ("Neck2", 80), ("Neck3", 80)):
        b.put(part, F.skin(flesh[part], n, .06, 1).paint(hide))
    p, t = line[0], (line[0] - line[1]) / np.linalg.norm(line[0] - line[1])                                     # a fork at its end
    b.put("Coil3", *[G.horn([p + t * .15 + (s * .16, 0, .05), p + t * .75 + (s * .38, 0, .28), p + t * 1.15 + (s * .30, 0, .90)], .22, HORN, 3, socket=SHELL) for s in (-1, 1)], studs=False)

    # ---- head: a horned helmet with four eyes, pincers, a fire behind the teeth
    P, K = np.array((0, -.72, 5.20)), 1.34

    def h(*shapes):
        return [(move(s, rot=(9, 0, 0))[0] * K + P, s[1]) for s in shapes]

    b.part("Head", "Neck3", "part", "nod", tuple(P + (0, .2, -.15)))
    skull = hull([(.40, .55, .50), (.66, .30, .10), (.44, .45, -.40), (.44, -.45, .68), (.74, -.30, .20), (.64, -.42, -.24), (.28, -.98, .44), (.46, -.92, .10), (.42, -.90, -.18), (.16, -1.12, .12)], True)
    brow = hull([(.10, -.92, .56), (.16, -1.18, .46), (.66, -.66, .62), (.90, -.14, .74), (.78, -.52, .40), (.18, -1.08, .32), (.40, -.10, .80)])
    cheek = hull([(.56, -.62, .0), (.82, -.22, .12), (.86, .20, -.14), (.66, -.35, -.46), (.46, -.55, -.32)])
    head = F.skin(h(skull, *both(brow, cheek)), 330, .045, 1, True).paint(lambda c, n: ramp([(-1, PLUM), (-.2, SHELL), (.35, PLATE), (1, TOP)], n[:, 2] * .8 - n[:, 1] * .25))
    head.c = [np.array(DARK, float) if F.normal(q)[2] < -.55 and q.mean(0)[1] < P[1] - .35 * K else c for q, c in zip(head.q, head.c)]
    look = np.array((-.50, .84, -.14))
    eye = h((np.array([(.46, -.86, .24)]), []))[0][0][0]
    head.mark([window(eye, look, [(-.42, -.14), (-.26, .16), (.36, .30), (.46, .02), (.30, -.30), (-.05, -.32)], deep=.8)], (36, 8, 40))
    b.part("HeadFace", "Head", "face")
    b.part("HeadGlow", "Head", "glow", glow=GLOW)
    light = head.inlay([window(eye, look, [(-.27, -.06), (-.16, .08), (.25, .20), (.30, .05), (.02, -.09)], deep=.8)], GLOW, .035)
    small = head.inlay([window(eye, look, [(.02, -.25), (.04, -.15), (.22, -.10), (.24, -.21)], deep=.8)], GLOW, .035)
    b.put("HeadGlow", light, small)
    b.put("Head", head)
    for s in "LR":
        b.lid(s, light, SHELL)
    at = lambda q: h((np.array(q, float).reshape(-1, 3), []))[0][0]                                             # noqa: E731
    jaws = at([(.56, -.62, -.22), (.90, -1.10, -.34), (.78, -1.62, -.36), (.22, -1.88, -.28)])
    pair = [G.horn(at([(.38, -.06, .46), (.92, .14, 1.02), (1.28, -.10, 1.78), (1.02, -.74, 2.46)]), .40, HORN, 5, keel=.4, socket=SHELL), G.horn(at([(.64, .22, .30), (1.14, .48, .46), (1.48, .52, .94)]), .22, HORN, 3, socket=SHELL),
            G.tusk(jaws, .30, [(0, SAND), (.5, BONE), (1, (255, 255, 255))], at=(.16, .30), socket=PLUM)]
    b.put("Head", *pair, *[G.mirror(q) for q in pair], studs=False)
    b.put("Head", G.place(G.brow(.52, G.GOLD, HIDE, light=None, gem=(120, 240, 255)), at((0, -1.02, .50))[0], (0, -1, .75)), studs=False)       # a brow plate with one cold stone
    b.solid("HeadFace", h(*both(*[horn([(x, y, -.12), (x, y - .03, -.12 - q)], .075, 4, 1, up=(0, 1, 0), full=0) for x, y, q in ((.07, -1.08, .30), (.21, -1.04, .38), (.34, -.95, .30), (.43, -.80, .24))])), BONE)
    hinge = np.array((0, -.28, -.26))
    b.part("Jaw", "Head", "part", "snap", tuple(h((hinge[None], []))[0][0][0]))
    open_ = lambda *q: h(*[move(s, rot=(24, 0, 0), about=hinge) for s in q])                                    # noqa: E731
    jaw = F.skin(open_(hull([(.46, -.10, -.20), (.44, -.15, -.52), (.38, -.85, -.24), (.30, -.86, -.48), (.14, -1.02, -.26), (.12, -1.0, -.42)], True)), 110, .04, 1, True).paint(lambda c, n: mix(SHELL, PLUM, np.clip(-n[:, 2], 0, 1)))
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", open_(*both(*[horn([(x, y, -.28), (x, y, -.28 + q)], .07, 4, 1, up=(0, 1, 0), full=0) for x, y, q in ((.07, -.95, .26), (.22, -.88, .32), (.33, -.74, .24))])), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", open_(loft([(0, -.20, -.20), (0, -.55, -.19), (0, -.84, -.23)], [(.30, .06), (.24, .06), (.10, .03)], 6)), GLOW)
    for s, tag in ((1, "L"), (-1, "R")):                    # feelers with a spark at the tip
        m = (lambda q: q) if s > 0 else flip
        c = curve([(.22, .10, .72), (.42, .60, 1.35), (.80, 1.22, 1.52), (1.10, 1.70, 1.22)], 6)
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(m(h((c[:1], []))[0])[0][0]))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=GLOW)
        b.solid("Ear" + tag, [m(q) for q in h(loft(c, np.linspace(.085, .05, 7), 5))], PLATE)
        b.solid("Ear" + tag + "Glow", [m(q) for q in h(gem(c[-1], (0, -1, .3), 4, .24, .10, .12))], GLOW)

    # a small nova that hangs between its horns, shards circle it
    sun = at((0, -.62, 1.92))[0]
    b.part("Sun", "Head", "glow", "float", tuple(sun), GLOW)
    b.solid("Sun", [blob(sun, (.34,) * 3), gem(sun, (0, -1, 0), 4, .74, .24, .24, 45)], GLOW)
    b.part("Shards", "Sun", "part", "orbit", tuple(sun))
    for i in range(4):
        a = math.radians(90 * i + 20)
        o = sun + np.array((math.cos(a) * .82, math.sin(a) * .82, .10 * (-1) ** i))
        b.solid("Shards", [hull([o + np.array(k, float) * .19 for k in ((0, 0, 1.5), (0, 0, -1.5), (.7, 0, .3), (-.7, 0, .3), (0, .7, -.2), (0, -.7, -.2))])], HIDE)

    # a lantern on its left horn that carries a spark of the nova through the dark
    hook = at((1.46, .50, .86))[0]
    b.part("Lantern", "Head", "part", "sway", tuple(hook))
    b.part("LanternGlow", "Lantern", "glow", glow=GLOW)
    lamp, spark = G.split(G.place(G.lantern(.95, G.GOLD, light=GLOW), hook, (0, -1, 0)), GLOW)
    b.put("Lantern", lamp, studs=False)
    b.put("LanternGlow", spark, studs=False)

    b.spot("Nova", tuple(sun), "Head")
    b.spot("Mouth", h((np.array([(0, -1.3, -.3)]), []))[0][0][0], "Head")
    b.spot("Back", (0, .9, 3.6), "Neck2")
    b.spot("TailTip", line[0] + (0, .5, .5), "Coil3")
    return b
