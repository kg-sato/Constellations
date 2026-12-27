"""PhotonMantis (Celestial): a mantis taller than a house door, in lime armour with silver rims. Its arms are scythes of light, its collar is a ring of blades.
MOVE: 2.2 s. It leans back and lifts both scythes over its head (ArmL, ArmR 40 degrees, ForeL, ForeR open 30 degrees, .0 to .5), the wings stand up and
hum (.3 to 1.6), it lunges half a stud: left scythe cuts down to the right (.7), right one down to the left (.85), both stay crossed until 1.4, then it
draws them back slowly and turns its head (1.6 to 2.2).
EFFECT: cyan (90, 230, 255): each cut leaves a curved sheet of light in the air from TipL and TipR, the two make a cross that stays 1 s, then breaks into
thin square splinters that fall; light runs along the veins from WingL and WingR while they hum; a flash in Eyes at each cut."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, gem, horn, hull, loft, mix, ramp
from beasts import _gear as G
from beasts import _insect as I
from beasts import _mech as M
from beasts import _s9_cyber as C

LIGHT = (90, 230, 255)
LIME, LEAF, MOSS = (164, 246, 66), (84, 186, 44), (18, 74, 48)
hide = C.tone(LIME, LEAF, MOSS)
SILVER, STEEL, DARK = M.metal((244, 248, 255), (142, 152, 190)), M.metal((196, 206, 230), (92, 100, 140)), M.metal((40, 96, 66), (12, 36, 36))
GREEN = M.metal((178, 252, 76), (52, 142, 46))
RIM = [(0, (110, 120, 160)), (.5, (206, 214, 236)), (1, (250, 252, 255))]


def shin(c, n):
    """the legs grow dark towards the ground"""
    return mix(mix(MOSS, (14, 48, 44), .5), hide(c, n), np.clip((c[:, 2] - .8) / 2.6, 0, 1))


def arm(b, s, tag, elbow, sweep):
    """a coxa and a toothed upper arm in armour, then a scythe: a steel back and a broad blade of light"""
    sh, e = np.array((.62 * s, -1.22, 6.20)), np.array(elbow, float)
    d = e - sh
    ln = np.linalg.norm(d)
    d /= ln
    b.part("Arm" + tag, "Body", "part", "snap", tuple(sh))
    b.part("Fore" + tag, "Arm" + tag, "part", "snap", tuple(e))
    b.part("Arm" + tag + "Glow", "Arm" + tag, "glow", glow=LIGHT)
    b.part("Fore" + tag + "Glow", "Fore" + tag, "glow", glow=LIGHT)
    up = np.cross(d, (0, -1, 0)) * s
    up /= np.linalg.norm(up)
    up = up if up[2] > 0 else -up
    n = np.cross(d, up)
    b.solid("Arm" + tag, [I.ball(sh, .46), loft([sh, sh + d * ln * .18, sh + d * ln * .55, sh + d * ln * .92, e], [.30, (.36, .44), (.40, .56), (.27, .30), .22], 8, up)], hide)
    b.solid("Arm" + tag, [M.plate(sh + d * ln * t + up * q * .44, up, d, np.array([(-.34, -.62), (.34, -.62), (.40, .10), (0, .78), (-.40, .10)]) * q, .16, .72, .2) for t, q in ((.22, .92), (.58, .80))], SILVER)
    b.solid("Arm" + tag, [I.thorn(sh + d * ln * t - up * .32, sh + d * ln * (t + .10) - up * (.40 + .56 * q), d, .20 * q, .5) for t, q in ((.28, .7), (.44, 1.0), (.60, .8), (.76, .55))], SILVER)
    b.solid("Arm" + tag + "Glow", [M.plate(sh + d * ln * .42 + n * w * .39, n * w, d, [(-.07, .52), (.07, .52), (.10, -.48), (-.10, -.48)], .07, .8) for w in (1, -1)], LIGHT)
    b.solid("Fore" + tag, [M.drum(e, n, .34, .30), M.bolt(e + n * .32, n, .15), M.bolt(e - n * .32, -n, .15)], SILVER)
    path = [e] + [np.array(p, float) for p in sweep]
    cut, fire = M.blade(path, [.30, .62, .60, .42, 0], .15, n, 9, 1, .34)
    far = lambda q: np.linalg.norm(q[0] - (sh - (0, 0, 2.2)), axis=1).mean()                                      # noqa: E731
    cut2, fire2 = M.blade(path, [.30, .62, .60, .42, 0], .15, n, 9, -1, .34)
    if far(fire2) > far(fire):                              # a silver back outside, the whole blade is light
        cut, fire = cut2, fire2
    b.solid("Fore" + tag, [fire], SILVER)
    b.solid("Fore" + tag + "Glow", [cut], LIGHT)
    t = curve(path, 9)
    b.solid("Fore" + tag, [I.band(t[i], t[i + 1] - t[i - 1], (.17, .36 if i < 3 else .40), .16, .05, 6) for i in (1, 3)], GREEN)
    b.spot("Tip" + tag, path[-1], "Fore" + tag)


def wings(b, s, tag):
    m = C.side(s)
    b.part("Wing" + tag, "Body", "part", "flap", (.42 * s, .35, 4.75))
    b.part("Wing" + tag + "Glow", "Wing" + tag, "glow", glow=LIGHT)
    for root, tip, wide, up, tint in (((.40, .20, 5.05), (3.05, 2.30, 9.60), 1.22, (.15, -1, .30), 1.0), ((.42, .45, 4.75), (4.85, 2.60, 6.65), 1.10, (.10, -1, .35), .86)):
        grid, n = I.pane(root, tip, wide, up, .07, 5, (.22, .62, .95, 1.0, .80, .22))
        ln = np.linalg.norm(np.array(tip) - root)
        o = np.array(root) * (s, 1, 1)
        b.put("Wing" + tag, F.bare([m(I.sheet(grid, .05))]).paint(lambda c, k: ramp([(0, (70, 176, 70)), (.30, (150, 236, 120)), (.62, (176, 244, 236)), (1, (232, 252, 255))], np.linalg.norm(c - o, axis=1) / ln) * tint), studs=False)
        lead = grid[:, 0]
        b.solid("Wing" + tag, [m(loft(lead, [.13, .15, .12, .10, .07, .03], 5, up)), m(loft(grid[:, 4], [.05, .05, .05, .05, .05, .03], 4, up))], SILVER)
        veins = [grid[:, 2], [grid[1, 0], grid[2, 1], grid[3, 1]], [grid[1, 2], grid[2, 3], grid[3, 4]], [grid[2, 2], grid[3, 3], grid[4, 4]], [grid[2, 0], grid[3, 1], grid[4, 2]]]
        b.solid("Wing" + tag + "Glow", [m(loft(v, [.055] * (len(v) - 1) + [.03], 4, up)) for v in veins], LIGHT)
        # an eye of light near the tip
        e = grid[3, 1] * .3 + grid[3, 2] * .7
        b.solid("Wing" + tag, [m(M.drum(e, n, .44, .07, 8))], MOSS)
        b.solid("Wing" + tag + "Glow", [m(M.hoop(e, n, .33, .05, .10, 8, 22.5, bevel=1)), m(gem(e, n, 2, .26, .09, .11))], LIGHT)
    b.spot("Wing" + tag, (2.6 * s, 1.6, 7.8), "Wing" + tag)


def build():
    b = F.Beast("PhotonMantis", "Celestial", 8.0, 9.5)
    b.part("Body", None, "part", "breathe", (0, .4, 3.5))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    # ---- the long chest stands upright; shields lie on its front and its back, light between them
    chest = curve([(0, 1.05, 3.30), (0, .35, 3.42), (0, -.28, 4.10), (0, -.78, 5.05), (0, -1.12, 6.10), (0, -1.32, 6.72)], 10)
    r = np.interp(np.linspace(0, 1, 11), [0, .2, .42, .62, .82, 1], [.62, .74, .52, .44, .62, .40])
    b.put("Body", F.skin([loft(chest, [(q, q * 1.02) for q in r], 8, (0, 1, 0)), *both(blob((.42, .35, 3.40), (.44, .66, .42)))], 330, .05, 1, True).paint(hide))
    for i, k in ((3, .72), (5, .82), (7, 1.0)):
        p, t, _ = F.along(chest, i)
        front = np.cross(t, (1, 0, 0))
        front = front if front[1] < 0 else -front
        b.solid("Body", [M.plate(p + front * r[i] * .78, front, t, np.array([(-.52, .44), (0, .60), (.52, .44), (.40, -.30), (0, -.62), (-.40, -.30)]) * k, .20, .66, .25)], SILVER)
        b.solid("BodyGlow", [gem(p + front * (r[i] * .78 + .20), front, 4, .26 * k, .09 * k, .06)] if i != 5 else [M.plate(p + front * (r[i] * .78 + .18), front, t, [(-.05, .24), (.05, .24), (.03, -.24), (-.03, -.24)], .05, .8)], LIGHT)
        b.solid("Body", [M.plate(p - front * r[i] * .82, -front, t, np.array([(-.50, .52), (.50, .52), (.58, 0), (0, -.80), (-.58, 0)]) * k, .20, .66, .25)], GREEN)
        b.solid("Body", [I.thorn(p - front * (r[i] + .10), p - front * (r[i] + .62 * k) - t * .34 * k, t, .22 * k, .5)], SILVER)
    # ---- a collar of blades: large, small, large
    c = np.array((0, -1.27, 6.56))
    ax = np.array((0, -.30, .95))
    ax /= np.linalg.norm(ax)
    b.solid("Body", [M.hoop(c, ax, .56, .13, .14, 12)], SILVER)
    b.solid("BodyGlow", [M.hoop(c + ax * .03, ax, .69, .035, .05, 12, bevel=1)], LIGHT)
    g = np.cross(ax, (1, 0, 0))
    for i in range(12):
        a = np.radians(30 * i + 15)
        d = np.array((1.0, 0, 0)) * np.cos(a) + g * np.sin(a)
        q = 1.0 if i % 2 else .58
        b.solid("Body", [I.thorn(c + d * .60, c + d * (.70 + 1.05 * q) + ax * .42 * q, np.cross(ax, d), .25 * (.7 + .3 * q), .55, .10)], SILVER if i % 2 else GREEN)

    # ---- the abdomen: rings that slide into each other, light in the gaps, two blades at its end
    b.part("Tail", "Body", "part", "swish", (0, .95, 3.32))
    b.part("TailGlow", "Tail", "glow", glow=LIGHT)
    line = curve([(0, .85, 3.30), (0, 1.8, 3.30), (0, 2.9, 3.16), (0, 4.0, 3.32), (0, 4.95, 3.92), (0, 5.45, 4.72)], 7)
    w = np.interp(np.linspace(0, 1, 8), [0, .3, .55, .8, 1], [.62, .98, .96, .66, .26])
    b.solid("TailGlow", [loft(line, [(q * .80, q * .72) for q in w], 8)], LIGHT)
    for i in range(7):
        p, z = line[i], line[i + 1]
        d = z - p
        q, e = w[i], w[i + 1]
        b.put("Tail", F.bare([loft([p - d * .04, p + d * .14, p + d * .62, p + d * .84], [(q * .84, q * .78), (q * 1.02, q * .96), ((q + e) * .53, (q + e) * .50), (e * .90, e * .84)], 8)]).paint(hide))
        up = np.cross((1, 0, 0), d / np.linalg.norm(d))
        b.solid("Tail", [M.plate(p + d * .40 + up * (q + e) * .47, up, d, np.array([(-.52, -.40), (.52, -.40), (.44, .34), (0, .62), (-.44, .34)]) * (q + e) * .5, .13, .7, .2)], SILVER if i % 2 == 0 else DARK)
        b.solid("Tail", both(M.plate(p + d * .42 + np.array(((q + e) * .48, 0, .02)), (1, 0, .1), d, np.array([(-.22, -.30), (.24, -.36), (.18, .30), (-.18, .26)]) * (q + e) * .6, .09, .7, .15)), DARK)
    for s in (1, -1):
        cut, fire = C.sword(line[-1] + (.08 * s, -.05, -.05), line[-1] + (.72 * s, .75, 1.35), (0, 1, -.5), .20, .07, s)
        b.solid("Tail", [cut], SILVER)
        b.solid("TailGlow", [fire], LIGHT)

    # ---- four walking legs with knees above the back
    I.leg(b, "FL", (.62, -.05, 3.44), (2.30, -.92, 4.72), (3.05, -2.05, 0), .34, shin, SILVER, SILVER)
    I.leg(b, "FR", (-.62, -.05, 3.44), (-2.30, -.62, 4.66), (-3.05, -1.45, 0), .34, shin, SILVER, SILVER)
    I.leg(b, "HL", (.62, .72, 3.34), (2.20, 1.85, 4.62), (3.00, 2.75, 0), .34, shin, SILVER, SILVER)
    I.leg(b, "HR", (-.62, .72, 3.34), (-2.20, 2.15, 4.62), (-3.00, 3.35, 0), .34, shin, SILVER, SILVER)
    arm(b, 1, "L", (2.35, -1.55, 7.42), [(2.95, -2.75, 8.10), (2.90, -4.15, 7.30), (2.15, -4.95, 5.55)])
    arm(b, -1, "R", (-2.35, -2.05, 6.05), [(-3.10, -3.15, 6.62), (-3.10, -4.45, 5.70), (-2.30, -5.10, 3.95)])
    wings(b, 1, "L")
    wings(b, -1, "R")

    # ---- head: a broad triangle, great eyes cut by a silver brow, hooked jaws with light behind them
    P, K = np.array((0, -1.66, 7.28)), 1.42
    h = lambda *q: [(F.move(p, rot=(6, 0, 0))[0] * K + P, p[1]) for p in q]                                      # noqa: E731
    at = lambda p: h((np.array([p], float), []))[0][0][0]                                                        # noqa: E731
    b.part("Head", "Body", "part", "nod", tuple(at((0, .15, -.15))))
    b.part("HeadGlow", "Head", "glow", glow=LIGHT)
    b.part("HeadFace", "Head", "face")
    face = F.skin(h(hull([(.62, .10, .34), (.70, -.16, .16), (.26, -.40, .44), (.24, -.46, .10), (.20, -.52, -.42), (.12, -.44, -.62), (.40, .30, .0), (.20, .30, -.36), (.18, .36, .40), (.12, .1, .56)], True)), 150, .045, 1, True).paint(hide)
    b.put("Head", face)
    eyes = h(*both(hull([(.42, -.44, .34), (.36, -.50, .10), (.44, -.42, -.10), (.70, -.30, -.12), (.98, -.04, .26), (1.00, .06, .48), (.74, -.26, .52), (.62, -.46, .22), (.80, .16, .10), (.70, .10, .50)])))
    b.solid("HeadFace", eyes, (8, 34, 44))
    slit = h(*both(M.plate((.68, -.37, .17), (.62, -1, .05), (0, 0, 1), [(-.28, -.13), (-.20, .02), (.24, .26), (.34, .16), (.04, -.12)], .10, .82, .16)))
    b.solid("HeadGlow", slit, LIGHT)
    b.solid("Head", h(*both(hull([(.05, -.60, .24), (.09, -.50, .46), (.30, -.62, .30), (.66, -.46, .50), (1.14, .06, .80), (1.02, .20, .58), (.56, -.30, .62), (.20, -.10, .66), (.62, .16, .58)]),          # the brow
                              hull([(.20, -.56, -.10), (.46, -.44, -.16), (.80, .10, .02), (.50, -.30, -.34), (.24, -.50, -.40), (.44, .1, -.2)]))), SILVER)
    b.solid("Head", h(hull([(.07, -.62, .30), (.09, -.30, .74), (.03, .30, .92), (.10, -.58, .02), (.05, -.70, .16)], True)), GREEN)
    b.solid("HeadGlow", h(gem((0, -.62, .50), (0, -.8, .5), 4, .17, .06, .07)), LIGHT)
    b.solid("HeadGlow", h(loft([(0, -.42, -.38), (0, -.52, -.52), (0, -.46, -.68)], [.13, .14, .06], 6, (0, 1, 0))), LIGHT)
    b.part("Jaw", "Head", "part", "snap", tuple(at((0, -.32, -.40))))
    b.solid("Jaw", h(*both(horn([(.20, -.40, -.42), (.36, -.66, -.62), (.26, -.84, -.94), (.04, -.80, -1.10)], .13, 5, 4, up=(0, 1, 0), full=.5),
                             horn([(.30, -.26, -.36), (.50, -.38, -.62), (.44, -.50, -.90)], .09, 4, 3, up=(0, 1, 0), full=.45))), SILVER)
    for s, tag in ((1, "L"), (-1, "R")):
        m = C.side(s)
        b.part("Ear" + tag, "Head", "part", "twitch", tuple(at((.22 * s, -.20, .62))))
        b.part("Ear" + tag + "Glow", "Ear" + tag, "glow", glow=LIGHT)
        feel = curve([(.20, -.24, .60), (.40, -.42, 1.10), (.72, .10, 1.55), (1.02, 1.10, 1.62), (1.22, 1.95, 1.30)], 8)
        b.solid("Ear" + tag, h(m(loft(feel, [(.075, .075), (.07, .07), (.07, .09), (.06, .11), (.055, .12), (.05, .11), (.04, .09), (.03, .05), 0], 5, (0, 0, 1)))), GREEN)
        b.solid("Ear" + tag + "Glow", h(*[m(gem(feel[i] + (0, 0, .10), (0, -.2, 1), 4, .13, .05, .05)) for i in (4, 6)], m(blob(feel[8], (.08, .12, .08)))), LIGHT)
        p = b.part("Lid" + tag, "Head", "lid", "follow")
        e = [q for q in F.bare(slit).q if (q.mean(0)[0] > 0) == (s > 0) and F.normal(q)[1] < .1]
        b.put("Lid" + tag, F.Skin(e, [np.array(MOSS, float)] * len(e)))
        v = np.array((.4 * s, -.9, .1))
        p.offs = [tuple(v / np.linalg.norm(v)) for _ in p.verts]
    # a ring of rays floats behind its head
    b.part("Halo", "Body", "part", "float", (0, -.60, 7.55))
    b.part("HaloGlow", "Halo", "glow", glow=LIGHT)
    C.wear(b, "Halo", G.place(G.halo(1.72, RIM, 10, LIGHT, .11), (0, -.60, 7.55), (0, -1, .16)), LIGHT)
    b.spot("Eyes", at((0, -.7, .2)), "Head")
    b.spot("Heart", (0, -1.7, 5.9), "Body")
    return b
