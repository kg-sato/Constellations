"""CyberAlien (Sacred): the overlord of the mothership. A skull that sweeps far back with light in its ribs, four arms, two blades of light, a torn cloak.
MOVE: 2.4 s. The lower hands open (LowL, LowR, .0 to .3), both blades are drawn in and shoot out again (ForeLGlow and ForeRGlow grow from 0 to full
length, .3 to .55), it crosses them before its chest (.6 to .9), tears them apart with a roar (Jaw, .95 to 1.2) and stands with all four arms wide while
the dome closes round it; the dome sinks, the arms fall back (1.9 to 2.4). The cloak lifts from .9 to 1.9.
EFFECT: teal (60, 255, 200): a dome of large hexagons, 9 studs wide, builds up from the ground to its top from PalmL and PalmR and breaks from the top
down; two crossing sheets of light from BladeL and BladeR when it tears them apart; a pulse runs along the skull from Skull."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, hull, horn, loft, mix, ramp
from beasts import _brute as B
from beasts import _gear as G
from beasts import _insect as I
from beasts import _mech as M
from beasts import _s9_cyber as C
from beasts._face import Face, row

LIGHT = (60, 255, 200)
hide = C.tone((158, 250, 128), (78, 190, 92), (20, 82, 74))
VIOLET, NIGHT, STEEL = M.metal((116, 82, 214), (40, 24, 98)), M.metal((62, 48, 112), (18, 12, 42)), M.metal((222, 218, 250), (118, 110, 176))
TRIM = [(0, (120, 112, 180)), (.5, (196, 190, 236)), (1, (244, 242, 255))]
FIELD = [(0, (34, 20, 84)), (.5, (72, 46, 156)), (1, (128, 92, 226))]
A = np.array


def boot(c, n):
    """the lower legs grow dark towards the ground"""
    return mix((22, 74, 74), hide(c, n), np.clip((c[:, 2] - .35) / 1.3, 0, 1))


def leg(b, tag, hip, knee, hock, foot):
    up, low, claws = F.limb(hip, knee, hock, foot, ((.60, .70), .42, .30), (190, 280), w=1.12, l=1.46, h=.44, toes=3, claw=1.3)
    s = 1 if hip[0] > 0 else -1
    h, k, w = (A(p, float) for p in (hip, knee, hock))
    b.leg(tag, hip, knee, up.paint(hide), low.paint(boot))
    b.part("Leg" + tag + "Glow", "Leg" + tag, "glow", glow=LIGHT)
    b.part("Shin" + tag + "Glow", "Shin" + tag, "glow", glow=LIGHT)
    b.solid("Shin" + tag, claws, STEEL)
    d = (k - h) / np.linalg.norm(k - h)
    out = A((s * .75, -.8, .1))
    big = A([(-.46, .50), (0, .66), (.46, .50), (.40, -.24), (0, -.66), (-.40, -.24)])
    for t, q in ((.16, 1.0), (.56, .76)):
        at = h + (k - h) * t + out / np.linalg.norm(out) * (.52 - .14 * t)
        C.wear(b, "Leg" + tag, G.place(G.plaque(big * q, TRIM, FIELD, .07, .10, .12, bend=.4), at, out, -d), LIGHT)
    e = (w - k) / np.linalg.norm(w - k)
    front = A((0, -1.0, 0)) + e * e[1]
    front /= np.linalg.norm(front)
    C.wear(b, "Shin" + tag, G.place(G.greave(.74, TRIM, FIELD, gem=LIGHT, light=LIGHT), k * .52 + w * .48 + front * .27, front + (s * .2, 0, 0), -e), LIGHT)
    b.solid("Shin" + tag, [C.sword(k + (0, .10, .04), k + (s * .1, .85, .62), (1, 0, 0), .17, .07, 1)[0]], VIOLET)


def upper(b, s, tag, elbow, wrist, down, palm, way, long):
    """a sword arm: a shoulder guard, a bracer that carries the grip, a blade of light as long as the arm"""
    sh, w = A((1.44 * s, -.18, 5.76)), A(wrist, float)
    flesh, claws = B.hand(wrist, down, palm, s, .74, 3, 1.35, .9)
    B.put(b, tag, sh, elbow, *[q.paint(hide) for q in B.arm(sh, elbow, wrist, (.56, .38, .43, .27), flesh, (150, 330))])
    b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
    b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
    b.solid("Fore" + tag, claws, STEEL)
    C.wear(b, "Arm" + tag, G.place(G.pauldron(.86, TRIM, FIELD, 3, light=LIGHT, gem=LIGHT), sh + (s * .34, -.04, .30), (s, -.18, .42), (-s * .3, 0, 1)), LIGHT)
    e = A(elbow, float)
    d = (w - e) / np.linalg.norm(w - e)
    b.solid("Fore" + tag, [loft([e + (w - e) * t for t in (.30, .40, .82, .92)], [.40, .52, .41, .31], 8, (0, 1, .2)), *[M.hoop(e + (w - e) * t, d, r, .05, .07, 8, 22.5) for t, r in ((.36, .50), (.86, .39))]], VIOLET)
    b.solid("Fore" + tag + "Glow", [M.hoop(e + (w - e) * .61, d, .47, .035, .06, 8, 22.5, bevel=1)], LIGHT)
    y = A(down, float) / np.linalg.norm(down)
    c = A(palm, float) - y * (A(palm, float) @ y)
    p = w + y * .40 + c / np.linalg.norm(c) * .20
    way = A(way, float) / np.linalg.norm(way)
    face = A((0, -1, .30)) - way * (A((0, -1, .30)) @ way)      # the flat of the blade looks to the front
    face /= np.linalg.norm(face)
    b.solid("Fore" + tag, [C.rod(p - way * .62, p + way * .42, .13), M.drum(p - way * .62, way, .20, .08), loft([p + way * .34, p + way * .46, p + way * .70], [(.20, .20), (.34, .26), (.16, .12)], 6, face)], NIGHT)
    b.solid("Fore" + tag, [hull([p + way * a + np.cross(way, face) * x + face * z for a, x, z in ((.40, .1, .1), (.40, .1, -.1), (.60, .1, .1), (.60, .1, -.1), (.86, .62, 0), (.62, .50, .05), (.62, .50, -.05))]),
                              hull([p + way * a + np.cross(way, face) * x + face * z for a, x, z in ((.40, -.1, .1), (.40, -.1, -.1), (.60, -.1, .1), (.60, -.1, -.1), (.86, -.62, 0), (.62, -.50, .05), (.62, -.50, -.05))])], STEEL)
    tip = p + way * long
    bend = np.cross(way, face) * .16 * s
    b.solid("Fore" + tag + "Glow", [C.beam([p + way * .56, p + way * long * .4 + bend, p + way * long * .75 + bend * .8, tip], .36, .12, face)], LIGHT)
    b.spot("Blade" + tag, p + way * long * .6, "Fore" + tag)


def lower(b, s, tag, elbow, wrist, down, palm):
    sh = A((1.14 * s, -.16, 4.86))
    arm, fore = "Low" + tag, "LowFore" + tag                # not ArmL2: the move engine would let it follow ArmL
    flesh, claws = B.hand(wrist, down, palm, s, .80, 3, .45, 1.1)
    top, low = B.arm(sh, elbow, wrist, (.36, .25, .28, .19), flesh, (110, 280))
    b.part(arm, "Body", "part", "pound", tuple(sh))
    b.part(fore, arm, "part", "pound", tuple(elbow))
    b.part(fore + "Glow", fore, "glow", glow=LIGHT)
    b.put(arm, top.paint(hide))
    b.put(fore, low.paint(hide))
    b.solid(fore, claws, STEEL)
    e, w = A(elbow, float), A(wrist, float)
    d = (w - e) / np.linalg.norm(w - e)
    b.solid(fore, [loft([e + (w - e) * t for t in (.42, .50, .86, .94)], [.27, .35, .29, .22], 8, (0, 1, .2))], NIGHT)
    b.solid(fore + "Glow", [M.hoop(e + (w - e) * .68, d, .325, .03, .05, 8, 22.5, bevel=1)], LIGHT)
    y = A(down, float) / np.linalg.norm(down)
    b.spot("Palm" + tag, w + y * .5 + A(palm, float) * .3, fore)


def build():
    b = F.Beast("CyberAlien", "Sacred", 8.0, 8.0)
    b.part("Body", None, "part", "breathe", (0, .1, 4.2))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([
        loft([(0, .24, 3.25), (0, .18, 3.70), (0, .06, 4.25), (0, -.06, 4.85), (0, -.20, 5.45), (0, -.26, 5.95), (0, -.26, 6.18)],
             [(.62, .50), (.80, .58), (.60, .48), (.98, .68), (1.32, .84), (1.08, .68), (.56, .44)], 8, (0, 1, 0), square=.88),
        *both(blob((.46, -.66, 5.36), (.50, .34, .42), (10, 0, 0)), blob((1.18, -.18, 5.74), (.52, .52, .50)), blob((.92, -.14, 4.88), (.44, .46, .40))),
        loft([(0, -.18, 5.8), (0, -.62, 6.35), (0, -1.05, 6.70)], [.50, .40, .38], 8, (0, 1, 0))], 460, .05, 1, True).paint(hide)
    b.put("Body", body)
    # belly rings, a chest plate with a core, a belt with a tabard and side plates
    b.solid("Body", [M.plate((0, y, z), (0, -1, -.10), (0, 0, 1), [(-w, .13), (w, .13), (w * .8, -.13), (0, -.20), (-w * .8, -.13)], .13, .76, .2) for z, w, y in ((4.62, .54, -.58), (4.32, .48, -.47), (4.03, .50, -.43))], NIGHT)
    C.wear(b, "Body", G.place(G.chest(.96, TRIM, FIELD, LIGHT, LIGHT, .5), (0, -1.08, 5.38), (0, -1, .06)), LIGHT)
    b.solid("Body", [M.hoop((0, .17, 3.72), (0, .06, 1), .80, .11, .17, 10)], NIGHT)
    C.wear(b, "Body", G.place(G.plaque([(-.34, .20), (.34, .20), (.30, -1.10), (0, -1.62), (-.30, -1.10)], TRIM, FIELD, .07, .09, .06, bend=.1), (0, -.70, 3.62), (0, -1, .20)), LIGHT)
    b.solid("BodyGlow", [F.gem((0, -.92, 3.30), (0, -1, .2), 4, .26, .08, .07), M.plate((0, -.84, 2.72), (0, -1, .2), (0, 0, 1), [(-.05, .30), (.05, .30), (0, -.36)], .10, .8, .05)], LIGHT)
    for s in (1, -1):
        C.wear(b, "Body", G.place(G.plaque([(-.36, .26), (.36, .26), (.42, -.40), (.0, -.96), (-.42, -.40)], TRIM, FIELD, .07, .09, .10, bend=.3), (.88 * s, .16, 3.52), (s, -.1, .34)), LIGHT)
        b.solid("Body", [F.flip(q) if s < 0 else q for q in [C.sword((.62, .42, 5.92), tip, (.5, -1, 0), w, .08, 1)[0] for tip, w in (((1.30, 1.05, 7.35), .30), ((1.92, .95, 6.78), .26))]], VIOLET)
        b.solid("BodyGlow", [F.flip(q) if s < 0 else q for q in [C.sword((.62, .42, 5.92), tip, (.5, -1, 0), w, .08, 1)[1] for tip, w in (((1.30, 1.05, 7.35), .30), ((1.92, .95, 6.78), .26))]], LIGHT)

    leg(b, "L", (.74, .10, 3.52), (1.34, -.56, 2.26), (1.40, .38, 1.06), (1.50, -.34))
    leg(b, "R", (-.74, .10, 3.52), (-1.34, -.12, 2.18), (-1.40, 1.06, 1.12), (-1.50, .56))
    upper(b, 1, "L", (2.60, .30, 4.98), (3.06, -.94, 5.46), (.20, -.80, .42), (-.5, -.3, .8), (.72, -.42, 1.0), 3.5)
    upper(b, -1, "R", (-2.66, .42, 4.84), (-3.10, -.72, 4.44), (-.16, -1, -.10), (.4, -.2, .9), (-.86, -.60, -.06), 3.4)
    lower(b, 1, "L", (2.06, .30, 3.94), (1.92, -.96, 3.66), (.10, -1, .22), (-.2, .15, 1))
    lower(b, -1, "R", (-2.06, .36, 3.88), (-1.90, -.74, 3.44), (-.10, -1, .10), (.2, .10, 1))

    # ---- the cloak: torn, it hangs in folds from the shoulders
    b.part("Cape", "Body", "part", "sway", (0, .55, 6.0))
    rows, cols = np.linspace(0, 1, 6), np.linspace(-1, 1, 11)
    torn = A([.10, -.42, .12, -.24, .16, -.50, .10, -.30, .16, -.44, .06])
    grid = A([[(u * (1.02 + .72 * t), .52 + .16 * (1 - u * u) + 2.10 * t ** 1.15 + (.13 if j % 2 else -.07) * (.3 + t), 6.02 - .10 * u * u - 4.55 * t + torn[j] * t ** 3) for j, u in enumerate(cols)] for t in rows])
    b.put("Cape", F.bare([I.sheet(grid, .10)]).paint(lambda c, n: ramp([(0, (52, 32, 118)), (.55, (84, 50, 180)), (.86, (130, 84, 232)), (1, (90, 214, 206))], (6.0 - c[:, 2]) / 5.2) * (1 + .16 * n[:, :1])), studs=False)
    b.solid("Cape", both(*clasp((.92, .40, 6.06))), STEEL)

    # ---- the head: a long skull with ribs of light, slanted eyes, four hooks round the jaw
    f = Face(b, (0, -1.12, 6.86), 1.34, LIGHT, 9, gape=24)
    dome = loft(F.curve([(0, -.92, .12), (0, -.60, .42), (0, .10, .70), (0, 1.0, .94), (0, 1.9, 1.02), (0, 2.6, .84)], 8), [(.22, .18), (.42, .34), (.54, .44), (.57, .48), (.54, .46), (.46, .40), (.34, .31), (.18, .18), 0], 8, square=.92)
    face = hull([(.40, -.70, .34), (.56, -.30, .10), (.46, .30, -.10), (.24, -1.0, .02), (.24, -.98, -.18), (.38, -.52, -.24), (.32, .20, -.34), (.46, .1, .34)], True)
    cheek = hull([(.36, -.86, .02), (.66, -.34, .14), (.62, .02, -.08), (.44, -.56, -.24), (.30, -.62, .06)])
    head = f.skull([dome, face, *both(cheek)], 520, hide, (104, 22, 110), .045)
    f.eyes(head, (.34, -.80, .16), (-.52, .84, -.10), [(-.32, -.20), (-.26, .06), (.30, .40), (.46, .32), (.18, -.10)], [(-.22, -.13), (-.17, .02), (.26, .29), (.36, .25), (.12, -.07)], (10, 8, 30), (30, 100, 70))
    ribs = [F.stroke(f.at((0, 0, .8)), (0, .16, -1), [(.13, -y + .10), (.30, -y - .02), (.62, -y - .34)], (.05, .10, .03), up=(0, -1, 0), deep=.70) for y in (.16, .66, 1.14, 1.60, 2.04)]
    front = f.at((0, -.62, .50))
    ribs += [F.stroke(front, (0, .86, -.50), [(.17, y), (.32, y + .10), (.54, y + .42)], (.05, .11, .03), deep=.8) for y in (-.06, .28)]
    b.put("HeadGlow", *[head.inlay(r, LIGHT, .035) for r in ribs])
    b.put("Head", head)
    b.solid("Head", f.h(hull([(.10, -.94, .24), (.15, -.60, .66), (.16, .10, 1.06), (.12, 1.0, 1.36), (.03, 2.0, 1.44), (.05, -.60, .74), (.05, .10, 1.18), (.04, 1.0, 1.50), (.10, .1, .9), (.1, 1.0, 1.2)], True)), VIOLET)
    b.solid("Head", f.h(*both(hull([(.12, -.96, .20), (.16, -.90, .36), (.44, -.68, .46), (.70, -.18, .66), (.62, -.10, .46), (.42, -.62, .34), (.40, -.2, .60)]))), VIOLET)
    C.wear(b, "Head", G.place(G.join([G.plaque([(-.30, .46), (0, .74), (.30, .46), (.40, .02), (.12, -.44), (0, -.58), (-.12, -.44), (-.40, .02)], TRIM, FIELD, .07, .12, .10, bend=.45), G.place(G.jewel(.15, LIGHT, TRIM, LIGHT), (0, -.17, .10))]), f.at((0, -.90, .56)), (0, -.86, .50), (0, .5, .86)), LIGHT)
    fang = both(horn([(.17, -.98, -.10), (.18, -1.04, -.32), (.16, -.96, -.52)], .07, 5, 3, up=(0, 1, 0), full=.45))
    b.solid("HeadFace", f.h(*fang, *row((.24, -.86, -.16), (.34, -.50, -.20), 4, .05, .18), *row((.05, -.99, -.12), (.10, -.99, -.12), 1, .04, .14)), (240, 250, 240))
    f.jaw([hull([(.34, -.20, -.20), (.32, -.30, -.42), (.18, -.90, -.22), (.16, -.96, -.36), (.12, -.80, -.52), (.36, -.50, -.24)], True)], 120, hide, (104, 22, 110))
    b.solid("JawFace", f.j(*row((.15, -.88, -.24), (.28, -.48, -.24), 4, .05, -.17)), (240, 250, 240))
    ramp_ = [(0, (28, 86, 74)), (.45, (120, 210, 120)), (1, (236, 255, 214))]
    for pts, r in (([(.52, -.36, -.12), (.80, -.86, -.20), (.66, -1.34, -.44), (.36, -1.42, -.62)], .12), ([(.42, -.30, -.30), (.64, -.66, -.60), (.52, -.98, -.90), (.26, -1.02, -1.02)], .10)):
        q = G.horn([tuple(f.at(p)) for p in pts], r * 1.34, ramp_, 0, keel=.5)
        b.put("Head", q, G.mirror(q), studs=False)
    b.spot("Skull", f.at((0, 1.0, 1.6)), "Head")
    b.spot("Mouth", f.at((0, -.9, -.4)), "Jaw")
    b.spot("Core", (0, -1.3, 5.3), "Body")
    return b


def clasp(p):
    """the two clasps that hold the cloak"""
    return M.drum(p, (.2, -.3, 1), .24, .12, 8), M.bolt(A(p) + (0, 0, .12), (.2, -.3, 1), .13)
