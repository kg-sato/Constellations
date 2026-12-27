"""PlasmaRex (Celestial): the tyrant of plasma. A crimson lizard king in mid stride, a sail of burning blades from skull to tail, white-hot
light behind its ribs and in its throat, and a ball of plasma that hangs between its open jaws.
MOVE: it draws its head back and down while the blades light up from tail to skull (0 to 0.7 s), throws the head up to the sky and roars with
the jaw as wide as it goes (0.7 to 1.9 s, the small arms spread, the body shakes), then snaps the jaw shut and stamps one foot (1.9 to 2.3 s).
EFFECT: during the draw small sparks (255, 240, 120) run along Spine1 to Spine4 and are sucked into Mouth; during the roar one straight, blocky beam of
plasma from Mouth up into the sky, white-yellow core (255, 250, 200) in an orange coat (255, 150, 40), with two rings that climb it; a short shock ring of dust at FootL."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, flip, horn, hull, loft, mix, stroke, window  # noqa: E402

HIDE, TOP, DEEP = (206, 44, 40), (242, 84, 52), (104, 16, 34)
SAND, HORN, BONE = (255, 196, 104), (62, 22, 34), (255, 244, 222)
LIGHT, MOUTH = (255, 240, 120), (120, 18, 40)
IRON = [(0, (44, 40, 54)), (.5, (92, 86, 104)), (1, (170, 162, 180))]
DARK_HORN = [(0, (48, 16, 30)), (.55, (104, 44, 52)), (1, (226, 176, 140))]
BLADE = [(0, (255, 214, 84)), (.35, (255, 158, 44)), (.7, (232, 62, 36)), (1, (128, 18, 44))]


def hide(c, n):
    return mix(mix(HIDE, TOP, np.clip(n[:, 2], 0, 1) * .8), DEEP, np.clip(-n[:, 2], 0, 1) * .65)


def horny(c, n):
    return mix((126, 22, 38), (214, 70, 50), np.clip(n[:, 2] * .9, 0, 1))


def sand(c, n):
    return mix(SAND, (206, 108, 56), np.clip(.35 - n[:, 2] * .5, 0, 1))


def blade(root, up, back, long, lean=.10):
    """one plate of the sail: a notched dragon's blade of colours with a leaf of light in it -> (shell, heart)"""
    way = up + back * lean
    return (G.fin(root - up * .16, way, back, long * 1.22, long * .38, BLADE, "plate", .28, .30),
            G.fin(root - up * .10, way, back, long * .62, long * .19, LIGHT, "leaf", .80))


def build():
    b = F.Beast("PlasmaRex", "Celestial", 8.0, 10.2)

    # ---- body: leans forward over the hips
    b.part("Body", None, "part", "breathe", (0, .4, 4.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    back = F.curve([(0, 2.0, 4.15), (0, 1.1, 4.25), (0, .3, 4.32), (0, -.6, 4.55), (0, -1.4, 4.95), (0, -1.9, 5.45)], 7)
    r_b = r = [(.66, .70, .62), (.88, .84, .80), (.98, .86, .98), (1.04, .84, 1.12), (1.06, .80, 1.14), (1.0, .78, 1.02), (.88, .76, .86), (.76, .72, .74)]
    body = F.skin([loft(back, r, 8, square=.86), *both(blob((.62, .55, 4.1), (.52, .95, .80)), blob((.62, -1.15, 4.75), (.46, .62, .62)))], 420, .055, 2, True).paint(hide)
    look = (-1, 0, 0)
    for i, y in enumerate((-1.35, -.72, -.10, .55, 1.2)):   # dark tiger stripes that run down from the back
        body.mark([window((0, y, 5.0 - .10 * i), look, [(-.24, .7), (.20, .7), (.10, -.15), (-.16 - .1 * (i % 2), -.72 - .22 * (i % 2)), (-.16, -.1)])], DEEP, **F.ROUND)
    ribs = []
    for i, y in enumerate((-1.10, -.66, -.24)):             # light between the ribs
        ribs += stroke((0, y, 4.15), look, [(-.10, .44), (.06, .10), (.0, -.26), (-.20, -.52)], (.03, .16, .14, .03))
    b.put("BodyGlow", body.inlay(ribs, LIGHT, .03, least=.05))
    b.put("Body", body)
    ridge = lambda x, z: [(x, y, np.interp(y, (-1.9, -.6, 1.0, 2.0), (6.2, 5.35, 5.05, 4.85)) - z) for y in np.linspace(-1.7, 1.8, 6)]       # noqa: E731
    b.solid("Body", E.scales(body, [ridge(.30, .02), ridge(.62, .18), ridge(.92, .48)], (0, 1, -.1), (.52, .42, .30), 8), horny)
    belly = [(0, -1.95, 5.35), (0, -1.70, 4.75), (0, -1.15, 4.35), (0, -.45, 4.15), (0, .3, 4.05), (0, 1.0, 4.0)]
    b.solid("Body", F.scutes(belly, [.58, .66, .68, .62, .54, .46], [.52, .68, .86, .86, .74, .6], lambda i: (0, -1, -.5) if i < 1 else (0, -.6, -1) if i < 3 else (0, 0, -1), .12), sand)

    # ---- legs, one far in front of the other
    for tag, hip, knee, hock, foot in (("L", (.86, .45, 4.0), (1.22, -.75, 2.75), (1.20, .30, 1.45), (1.24, -.45)), ("R", (-.86, .45, 4.0), (-1.22, -.05, 2.60), (-1.20, 1.45, 1.55), (-1.24, .95))):
        up, low, claws = F.limb(hip, knee, hock, foot, ((.74, 1.10), .56, .40), (190, 280), top=(.2, .5), w=1.42, l=1.75, h=.50, toes=3, claw=1.5)
        s = 1 if tag == "L" else -1
        h, k, w = (np.array(p, float) for p in (hip, knee, hock))
        up.paint(hide)
        low.paint(hide)
        for i in range(3):
            up.mark([window(h * .55 + k * .45 + (0, .35 - .42 * i, .42 - .10 * i), (-s, 0, 0), [(-.16, .5), (.16, .5), (.02, -.42 - .1 * (i % 2))])], DEEP, False)
        low.mark(F.below(.86), DEEP, **F.ROUND)
        b.leg(tag, hip, knee, up, low)
        front = [[h * (1 - t) + k * t + (s * x, y, 0) for t in (.05, .45, .85)] for x, y in ((.55, -.75), (.75, -.45))]
        b.solid("Leg" + tag, E.scales(up, front, k - h, (.44, .32), 4, False), horny)
        b.solid("Shin" + tag, claws, BONE)
        d = (w - k) / np.linalg.norm(w - k)
        b.put("Shin" + tag, G.claw([w + (0, .16, .10), w + (0, .60, .22), w + (0, .92, .66)], .20, DARK_HORN), G.strap(low, w + (0, 0, -.28), (0, 0, 1), .26, IRON, G.GOLD, .10, 10), studs=False)
        q = w + (s * .46, 0, -.28)
        b.put("Shin" + tag, G.chain([q, q + (s * .26, .10, -.26), q + (s * .30, .30, -.62), q + (s * .34, .72, -.80)][:4 if s > 0 else 3], .36, IRON), studs=False)
        f = np.array((0, -1, 0)) + d * d[1]
        f /= np.linalg.norm(f)
        for i in range(3):                                  # plates down the front of the shin
            c, a = k * (.84 - .30 * i) + w * (.16 + .30 * i) + f * (.36 - .05 * i), .46 - .06 * i
            b.solid("Shin" + tag, [hull([c + (x * a, 0, 0) + d * y * a + f * z for x, y, z in ((-.9, -.7, -.1), (.9, -.7, -.1), (-.6, -.6, .14), (.6, -.6, .14), (0, .95, .10), (-.7, .4, -.1), (.7, .4, -.1))])], sand)
        b.spot("Foot" + tag, (foot[0], foot[1] - .4, .1), "Shin" + tag)

    # ---- small arms with long claws
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else flip
        b.part("Arm" + tag, "Body", "part", "pound", (.86 * s, -1.45, 4.55))
        arm = F.skin([m(loft([(.70, -1.35, 4.70), (.98, -1.50, 4.45), (1.12, -1.35, 3.92)], [.32, .36, .26], 7, (0, 1, 0))), m(loft([(1.12, -1.30, 3.98), (1.06, -1.72, 3.80), (.98, -2.10, 3.86)], [.26, .22, .24], 7))], 130, .045, 1).paint(hide)
        b.put("Arm" + tag, arm)
        b.solid("Arm" + tag, [m(horn([(x, -2.12, 3.90), (x + .03 * i, -2.48, 3.92), (x + .02 * i, -2.72, 3.62)], .13, 4, 3, up=(1, 0, 0), full=.45)) for i, x in ((-1, .82), (0, .98), (1, 1.14))], BONE)

    # ---- neck
    b.part("Neck", "Body", "part", "nod", (0, -1.55, 5.2))
    b.part("NeckGlow", "Neck", "glow", glow=LIGHT)
    line_n = line = F.curve([(0, -1.35, 5.05), (0, -1.95, 5.65), (0, -2.25, 6.30), (0, -2.65, 6.90)], 5)
    t_n = t = [.92, .88, .82, .77, .74, .72]
    neck = F.skin([loft(line, [(q * .92, q) for q in t], 8, (0, 1, 0))], 180, .055).paint(hide)
    for i, z in enumerate((5.75, 6.15, 6.55)):              # gills of light, three on each side
        b.put("NeckGlow", neck.inlay(stroke((0, -1.95 - .28 * i, z), look, [(-.34, .22), (.0, .06), (.30, -.22)], (.03, .15, .03)), LIGHT, .03, least=.05))
    b.put("Neck", neck)
    b.solid("Neck", E.scales(neck, [[p + (x, .55, .25) for p in line] for x in (.25, .55)], (0, 1, -.9), (.44, .32), 5), horny)
    b.solid("Neck", F.scutes(line, [q * .66 for q in t], [q * .90 for q in t], lambda i: (0, -1, -.5), .12), sand)

    # ---- head: a skull as long as its back, jaws that could take a car
    H = E.Frame((0, -2.75, 7.05), 1.72, (6, 0, 0))
    b.part("Head", "Neck", "part", "nod", tuple(H.at((0, .1, -.05))))
    skull = hull([(.40, .50, .50), (.46, -.34, .62), (.66, .06, .24), (.64, -.48, .08), (.46, .46, -.28), (.44, -.55, -.20)], True)
    snout = hull([(.32, -.40, .54), (.25, -1.30, .40), (.30, -1.62, .22), (.36, -1.56, -.02), (.34, -1.52, -.18), (.22, -1.72, -.04), (.20, -1.70, .22), (.46, -.55, -.20)], True)
    ridge = hull([(.17, -.34, .74), (.12, -1.36, .50), (.22, -1.30, .34), (.28, -.34, .50)], True)
    brow = hull([(.14, -.62, .56), (.20, -.96, .54), (.62, -.64, .66), (.78, -.14, .84), (.68, -.42, .48), (.18, -.88, .40), (.42, -.10, .72)])
    cheek = hull([(.46, -.74, .04), (.76, -.28, .16), (.82, .12, -.12), (.66, -.30, -.36), (.40, -.4, -.10)])
    head = F.skin(H(skull, snout, ridge, *both(brow, cheek)), 460, .05, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MOUTH, .55)
    head.mark(stroke(H.at((.6, -.2, .2)), H.to((-.95, .3, 0)), [(-.62, .34), (-.30, .02), (-.36, -.42)], (.05, .26, .04), deep=1.0), DEEP)
    head.mark(stroke(H.at((.3, -1.2, .4)), H.to((-.9, .1, -.4)), [(-.10, .40), (.0, .05), (.10, -.26)], (.24, .16, .02), deep=.7), DEEP)
    E.eyes(b, head, H, (.41, -.80, .30), (-.48, .86, -.18), (40, 6, 22), LIGHT, DEEP, .95)
    b.part("HeadFace", "Head", "face")
    b.put("Head", head)
    b.solid("Head", H(*both(hull([(.16, -1.70, .22), (.24, -1.64, .22), (.18, -1.72, .12), (.25, -1.66, .12), (.20, -1.56, .16)]))), HORN)
    for path_, w, n in (([(.50, .06, .60), (.80, .34, .98), (.86, .92, 1.26), (.70, 1.35, 1.62)], .21, 5), ([(.66, .14, .14), (1.02, .46, .16), (1.16, .98, .42)], .16, 3), ([(.17, -1.40, .42), (.20, -1.36, .66), (.18, -1.12, .84)], .10, 0), ([(.40, -.52, .72), (.48, -.42, .92), (.48, -.18, 1.06)], .09, 0)):
        path_, w = [H.at(q) for q in path_], w * H.k
        g = G.horn(path_, w, DARK_HORN, n, keel=.36, socket=HIDE)
        if n == 5:
            band, gem = G.split(G.cuffs(path_, w, (.24, .36), .07, G.GOLD, keel=.36, light=LIGHT), LIGHT)
            g = Hr.join([g, band])
            b.put("HeadGlow", gem, Hr.mirror(gem), studs=False)
        b.put("Head", g, Hr.mirror(g), studs=False)
    b.solid("HeadFace", H(*both(horn([(.29, -1.50, -.10), (.31, -1.56, -.32), (.29, -1.48, -.54)], .085, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.36, -1.30, -.12), (.46, -.62, -.12), 6, (.30, .20), .07), *E.row((.07, -1.68, -.06), (.20, -1.63, -.08), 2, (.20, .24), .055)), BONE)
    hinge = (0, -.24, -.20)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 34)
    jaw = F.skin(J(hull([(.46, -.12, -.16), (.44, -.24, -.56), (.28, -1.42, -.22), (.26, -1.50, -.36), (.18, -1.36, -.58), (.50, -.55, -.24)], True), *both(hull([(.40, -.7, -.32), (.52, -.4, -.30), (.56, -.16, -.54), (.38, -.6, -.60), (.28, -.3, -.55)]))), 190, .045, 1, True).paint(hide)
    E.maw(jaw, H, E.tongue_way(34), MOUTH, .8, 9, 9)
    b.put("Jaw", jaw)
    a = F.turn((34, 0, 0))
    for path_, w in (([(.30, -.62, -.46), (.42, -.52, -.76), (.44, -.24, -1.00)], .12), ([(.24, -1.05, -.46), (.32, -1.00, -.72), (.32, -.78, -.94)], .10), ([(.12, -1.36, -.46), (.15, -1.38, -.68), (.14, -1.22, -.88)], .08)):
        g = G.claw([H.at(a @ (np.array(q) - hinge) + hinge) for q in path_], w * H.k, DARK_HORN)
        b.put("Jaw", g, Hr.mirror(g), studs=False)
    b.part("JawFace", "Jaw", "face")
    b.solid("JawFace", J(*both(horn([(.20, -1.42, -.26), (.21, -1.48, -.04), (.19, -1.40, .14)], .08, 5, 3, up=(0, 1, 0), full=.45)), *E.row((.27, -1.22, -.24), (.42, -.58, -.20), 5, (.26, .18), .065, 1)), BONE)
    b.part("JawGlow", "Jaw", "glow", glow=LIGHT)
    b.solid("JawGlow", J(loft([(0, -.20, -.14), (0, -.70, -.13), (0, -1.16, -.19)], [(.27, .08), (.24, .07), (.10, .03)], 6)), LIGHT)
    ball = H.at((0, -1.16, -.44))                           # the plasma it is about to spit
    b.part("Plasma", "Head", "glow", "spin", tuple(ball), LIGHT)
    b.solid("Plasma", [blob(ball, (.34, .34, .34))], LIGHT)
    for i in range(3):                                      # sparks that whirl round it
        q = i * 2 * math.pi / 3
        b.solid("Plasma", [F.gem(ball + np.array((math.sin(q) * .60, math.cos(q) * .60, .16 * (i - 1))), (math.cos(q), -math.sin(q), .4), 2, .24, .07, .07, 60)], LIGHT)

    # ---- tail in two parts
    b.part("Tail", "Body", "part", "swish", (0, 1.75, 4.2))
    b.part("Tail2", "Tail", "part", "swish", (.55, 4.2, 3.95))
    line = F.curve([(0, 1.6, 4.18), (.12, 2.9, 4.02), (.50, 4.1, 3.92), (1.10, 5.1, 4.20), (1.55, 5.75, 4.90)], 10)
    r = np.linspace(.70, .15, 11)
    b.put("Tail", F.skin([loft(line[:7], [(q, q * 1.05) for q in r[:7]], 8)], 150, .055).paint(hide))
    b.put("Tail2", F.skin([blob(line[6], (r[6] * .98,) * 3), loft(line[6:], [(q, q * 1.05) for q in r[6:]], 8)], 110, .045).paint(hide))
    for i in range(6):
        p, t_, side = F.along(line, i)
        b.solid("Tail", F.scutes([p, line[i + 1]], [r[i] * .66] * 2, [r[i] * .92] * 2, lambda j: (0, 0, -1), .08), sand)

    # ---- the sail: from the skull to the tip of the tail, large, middle, small, highest over the shoulders, with a low row on each side
    def sail(part, line, thick, blades, flip_=1, small=()):
        b.part(part + "Sail", part, "face")
        b.part(part + "SailGlow", part, "glow", glow=LIGHT)
        n = len(line) - 1
        at = lambda u, k: np.interp(u * n, range(n + 1), [q[k] for q in line])                                  # noqa: E731
        deep = [q if np.isscalar(q) else q[1] for q in thick]
        for u, long, side in [(*q, 0) for q in blades] + [(*q, e) for q in small for e in (-1, 1)]:
            p, v = (np.array([at(np.clip(q, 0, 1), k) for k in range(3)]) for q in (u, u + .04 * flip_))
            t = (v - p) / max(np.linalg.norm(v - p), 1e-9) if u + .04 * flip_ <= 1 else (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2])
            s = np.cross(t, (0, 0, 1))
            s /= np.linalg.norm(s)
            up = np.cross(s, t)
            up = up if up[2] > 0 else -up
            up = up * math.cos(side * .62) + s * math.sin(side * .62)
            shell, heart = blade(p + up * np.interp(u * n, range(n + 1), deep) * .92, up, t, long)
            b.put(part + "Sail", shell, studs=False)
            if not side:
                b.put(part + "SailGlow", heart, studs=False)
    sail("Neck", line_n, t_n, [(.86, .85), (.60, 1.25), (.28, 2.05)], -1, [(.72, .5), (.45, .62)])
    sail("Body", back, r_b, [(.86, 1.25), (.68, 2.85), (.52, 1.40), (.36, 2.25), (.20, 1.10), (.05, 1.65)], -1, [(.76, .80), (.60, .72), (.44, .72), (.28, .62)])
    sail("Tail", line[:7], r[:7], [(.16, .90), (.34, 1.30), (.52, .75), (.70, 1.10), (.88, .62)], 1, [(.25, .5), (.45, .45)])
    sail("Tail2", line[6:], r[6:], [(.12, .95), (.38, .55), (.62, .80)])
    e = line[-1]
    way = (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2])
    up = np.cross((1, 0, 0), way)
    for v, long in ((way, 1.45), (way * .5 + up * .8, .85), (way * .5 - up * .8, .75)):       # a fan of three at the end
        shell, heart = blade(e - way * .15, v / np.linalg.norm(v), up if v is way else way, long, 0)
        b.put("Tail2Sail", shell, studs=False)
        b.put("Tail2SailGlow", heart, studs=False)

    # ---- the irons it broke: a collar with a light in its lock, shackles with a torn chain
    over = neck + F.bare(F.scutes(line_n, [q * .66 for q in t_n], [q * .90 for q in t_n], lambda i: (0, -1, -.5), .12))
    iron, lock = G.split(G.collar(over, (line_n[1] + line_n[2]) / 2, line_n[2] - line_n[1], .40, IRON, G.GOLD, hang="tag", size=.80, light=LIGHT), LIGHT)
    b.put("Neck", iron, studs=False)
    b.put("NeckGlow", lock, studs=False)

    b.spot("Mouth", ball, "Head")
    for i, (part, p) in enumerate((("Tail2", line[8]), ("Tail", line[3]), ("Body", back[3]), ("Neck", line_n[3]))):
        b.spot("Spine%d" % (i + 1), p + (0, 0, 1.4), part)
    return b
