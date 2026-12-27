"""SirenManatee (Ascended): the siren queen of the Starsea. She rises out of the deep like a tower: the weight of a leviathan, tusks in rings of gold, hair like
falling water, a scallop as large as a gate behind her head, a crown of spiral shells. Two pairs of wings are breaking waves, and between her hands she holds
the pearl in which the light of all drowned stars burns.
MOVE: she closes her eyes and draws the pearl to her breast (0 to 0.6 s), rises slowly, wings and hands open, the head goes back (0.6 to 1.2 s), and she sings
with an open mouth while hair, wings and tail sway in one wave from top to bottom (1.2 to 2.1 s); then she bows her head to you (to 2.5 s).
EFFECT: while she sings, rings of gold light (255, 228, 130) leave Pearl every 0.25 s, upright, growing to 2.5 times her width and fading into rose; on each ring sit
four-pointed stars; a low wave of ice blue blocks with white crests runs out from below Tail in a circle; stars rise from WingL and WingR."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402
import _hair as Hr  # noqa: E402
import _mech as M  # noqa: E402
import _s10_abyss as X  # noqa: E402
import _s15_sea as Y  # noqa: E402
import _s7_face as E  # noqa: E402
import beast_facets as F  # noqa: E402
from beast_facets import blob, both, curve, gem, hull, loft, stroke, window  # noqa: E402


ICE, MIST, AQUA, SEA, DEEP, NIGHT = (206, 244, 255), (150, 220, 250), (76, 184, 236), (40, 116, 206), (36, 62, 156), (26, 28, 88)
ROSE, BLUSH, PINK, WINE = (255, 150, 190), (255, 204, 222), (238, 84, 146), (138, 28, 92)
WHITE, GILT, MAW = (255, 255, 255), (255, 208, 92), (116, 24, 84)
GLOW = (255, 226, 116)
WATER = [(0, DEEP), (.20, SEA), (.46, AQUA), (.68, MIST), (.84, ICE), (1, WHITE)]
WATER2 = [(0, WINE), (.18, PINK), (.46, ROSE), (.74, BLUSH), (.90, WHITE), (1, WHITE)]
HAIR = [(0, DEEP), (.30, SEA), (.60, AQUA), (.85, MIST), (1, WHITE)]
HAIR2 = [(0, WINE), (.35, PINK), (.75, ROSE), (1, WHITE)]
SHELL = [(0, WINE), (.20, PINK), (.50, ROSE), (.78, BLUSH), (1, WHITE)]
FOAM = [(0, MIST), (.5, WHITE), (1, WHITE)]
IVORY = [(0, (224, 190, 160)), (.4, (255, 244, 224)), (1, WHITE)]
hide = X.shade(ICE, MIST, (86, 146, 220))
pearly = X.shade(WHITE, (255, 226, 236), (236, 150, 190))
gold = X.shade((255, 244, 170), GILT, (190, 112, 40))


def build():
    b = F.Beast("SirenManatee", "Ascended", 8.6, 14.0)
    b.part("Body", None, "part", "hover", (0, 0, 4.6))
    b.part("BodyGlow", "Body", "glow", glow=GLOW)

    # ---- the body: a tower that leans back and sweeps out into the tail
    line = [(0, -1.42, 7.35), (0, -1.12, 6.70), (0, -.72, 5.90), (0, -.30, 4.90), (0, .12, 3.90), (0, .72, 2.95), (0, 1.60, 2.18)]
    r = [(.74, .70, .70), (.86, .80, .82), (1.34, 1.06, 1.10), (1.58, 1.22, 1.40), (1.56, 1.22, 1.44), (1.28, 1.08, 1.16), (.98, .90, .90)]
    body = F.skin([loft(line, r, 10, (0, 1, 0), square=.95), *both(blob((1.02, -.62, 5.75), (.62, .62, .72)), blob((.62, -1.15, 5.15), (.72, .62, .62)))], 280, .065, 2, True).paint(hide)
    for i, z in enumerate((6.3, 5.5, 4.7, 3.9, 3.1)):       # waves of deeper blue over her back and flanks
        q = 1 - .06 * i
        body.mark(stroke((0, .55 - .10 * i, z), (-1, 0, 0), [(-1.0, -.42), (-.45, -.05), (.15, .08), (.9, .45)], [.04, .26 * q, .30 * q, .10]), AQUA, **F.ROUND)
    b.put("Body", body)
    front = curve([(0, -1.05, 6.75), (0, -.72, 5.95), (0, -.34, 5.0), (0, .06, 4.05), (0, .56, 3.20), (0, 1.25, 2.50)], 10)
    w = np.interp(np.linspace(0, 1, 11), (0, .25, .5, .75, 1), (.70, 1.02, 1.20, 1.10, .84))
    dp = np.interp(np.linspace(0, 1, 11), (0, .25, .5, .75, 1), (.76, 1.16, 1.38, 1.36, 1.02))
    way = lambda i: np.cross(front[min(i + 1, 10)] - front[max(i - 1, 0)], (-1, 0, 0)) if np.cross(front[min(i + 1, 10)] - front[max(i - 1, 0)], (-1, 0, 0))[1] < 0 else np.cross(front[min(i + 1, 10)] - front[max(i - 1, 0)], (1, 0, 0))       # noqa: E731
    b.solid("Body", F.scutes(front, w, dp, way, .10), pearly)
    for s in (1, -1):                                       # a river of stars down each flank
        for a, k, q in ((66, .08, .26), (82, .22, .17), (70, .36, .30), (90, .50, .19), (76, .62, .24), (92, .76, .16), (74, .90, .20)):
            m = curve(line, 20)[int(k * 13) + 4]
            d = Y.unit(curve(line, 20)[int(k * 13) + 5] - m)
            p, o = G.spot(body, m, d, (180 - a) * s, .2)
            b.solid("BodyGlow", [gem(p + o * .03, o, 4, q, q * .28, .06)], GLOW)
    crest = G.crest(body, [(0, -.2, 6.9), (0, .55, 5.6), (0, 1.25, 4.4), (0, 1.75, 3.3), (0, 2.1, 2.7)], 8, 1.35, SHELL, "blade", lean=.75, rise=(.7, 1, .8), wide=.40, edge=G.GOLD)
    b.put("Body", crest, studs=False)

    # ---- the tail in two parts, and a fluke like a flower of water
    tail = curve([(0, 1.35, 2.35), (.10, 2.45, 1.55), (.42, 3.70, 1.20), (.95, 4.90, 1.55), (1.35, 5.70, 2.60), (1.35, 5.95, 3.80)], 12)
    tw = np.interp(np.arange(13), (0, 4, 8, 12), (1.02, .78, .52, .34))
    for name, up, i0, i1 in (("Tail", "Body", 0, 6), ("Tail2", "Tail", 6, 12)):
        b.part(name, up, "part", "swish", tuple(tail[i0]))
        s = F.skin([blob(tail[i0], (tw[i0] * .96,) * 3), loft(tail[i0:i1 + 1], [(q, q * .92) for q in tw[i0:i1 + 1]], 8, (1, 0, 0) if i0 else (0, 0, 1))], 110, .055).paint(hide)
        for i in range(i0 + 1, i1, 2):
            o, d, _ = F.along(tail, i)
            s.mark([[(o + d * .13, d), (o - d * .13, -d)]], AQUA, **F.ROUND)
        b.put(name, s)
        for i in range(i0 + 1, i1):                         # pearly plates below
            t = Y.unit(tail[i + 1] - tail[i - 1])
            below = Y.unit(np.array((-.35 if i > 6 else 0, .0 if i < 6 else .75, -1)) - t * (t @ np.array((-.35 if i > 6 else 0, .0 if i < 6 else .75, -1))))
            sd, q = np.cross(t, below), tw[i]
            h = np.linalg.norm(tail[i + 1] - tail[i])
            b.solid(name, [hull([tail[i] + sd * x * q + below * q * y + t * f * h for f, k in ((-.45, .92), (.42, 1.0)) for x, y in ((-.70 * k, .50), (.70 * k, .50), (-.45 * k, 1.0 * k), (.45 * k, 1.0 * k))] + [tail[i] + below * q * 1.06 + t * h * .62])], pearly)
    e, d, _ = F.along(tail, 12)
    d = Y.unit((.05, .10, 1))
    b.solid("Tail2", [M.hoop(tail[11], tail[12] - tail[10], tw[11] * 1.12, .09, .13, 10, bevel=.6)], gold)
    b.part("Fluke", "Tail2", "part", "sway", tuple(e))
    look = Y.unit((.25, -1, .10))
    for hook, a0, a1, longs in ((1, 16, 98, (3.1, 3.5, 3.0, 2.3)), (-1, -16, -98, (2.9, 3.3, 2.8, 2.2))):
        b.put("Fluke", Y.wave_fan(e - d * .15, look, a0, a1, longs, .165, WATER2, d, hook, None, high=.26), studs=False)
        b.put("Fluke", Y.wave_fan(e - d * .10 - look * .10, look, a0 * .8, a1 * .72, [q * .66 for q in longs[:2]], .22, WATER, d, hook, None, high=.26), studs=False)
    b.put("Fluke", Y.shell(e + look * .16 - d * .2, look, d, .95, SHELL, 5, 150, .26, 0, .07, rows=2), Y.pearl(e + look * .42 + d * .05, .20), studs=False)

    # ---- wings of water: a great pair and a lower pair
    for s, tag in ((1, "L"), (-1, "R")):
        m = (lambda q: q) if s > 0 else G.mirror
        for name, root, look_, a0, a1, longs, wide, cols in (("Wing", (1.05, .10, 6.05), (.05, -1, .12), 36, 104, (5.9, 6.2, 5.5, 4.6, 3.5), .150, WATER), ("Fin", (1.25, .55, 4.35), (.10, -1, -.05), 96, 146, (3.7, 3.5, 2.8), .165, WATER2)):
            root = np.array(root, float)
            b.part(name + tag, "Body", "part", "flap", (root[0] * s, *root[1:]))
            fan = Y.wave_fan(root, look_, a0, a1, longs, wide, cols, (0, 0, 1), 1, FOAM, high=.26, spread=.13)
            low = Y.wave_fan(root + np.array(look_) * .16, look_, a0 + 8, a1 - 4, [q * .58 for q in longs[1:3]], wide * 1.25, WATER2 if cols is WATER else WATER, (0, 0, 1), 1, None, high=.26, spread=.13)
            b.put(name + tag, m(fan), *([m(low)] if name == "Fin" else []), studs=False)
            b.spot(name + tag, (root + np.array((2.4, 0, 3.6 if name == "Wing" else -1.4))) * (s, 1, 1), name + tag)
        # a shell on the shoulder where the wing begins
        b.put("Wing" + tag, m(Y.shell((1.02, -.62, 6.18), (.42, -1, .40), (.95, 0, -.55), 1.15, SHELL, 5, 150, .30, -.10, .08, rows=2)), m(Y.pearl((1.10, -.86, 6.12), .17)), studs=False)

    # ---- hands: flippers with nails of gold, and the pearl between them
    PEARL_AT = np.array((0, -3.60, 4.20))
    for s, tag in ((1, "L"), (-1, "R")):
        v = lambda *p: np.array(p, float) * (s, 1, 1)                                                          # noqa: E731
        sh, el, wr = v(1.22, -.95, 5.35), v(1.98, -1.90, 4.25), v(1.42, -3.05, 3.65)
        b.part("Arm" + tag, "Body", "part", "sway", tuple(sh))
        arm = F.skin([loft([sh - v(.2, -.2, -.1), sh, sh * .5 + el * .5, el, el * .5 + wr * .5, wr], [(.44, .50), (.52, .56), (.50, .52), (.46, .48), (.46, .36), (.46, .26)], 8, (0, 0, 1)),
                      loft([wr - v(-.1, -.15, 0), wr, wr + v(-.42, -.42, .16), wr + v(-.80, -.62, .46)], [(.44, .26), (.62, .24), (.58, .20), (.30, .12)], 8, (0, 0, 1))], 130, .055, 1).paint(hide)
        b.put("Arm" + tag, arm)
        for i, f in enumerate((-.42, -.14, .14, .42)):      # nails
            q = wr + v(-.80, -.62, .46) + np.cross(Y.unit(v(-.6, -.5, .4)), (0, 0, 1)) * f * .85 - v(-.12, -.10, .06)
            b.put("Arm" + tag, G.claw([q, q + v(-.16, -.16, .16), q + v(-.22, -.18, .40)], .11, [(0, (206, 130, 40)), (.5, GILT), (1, (255, 246, 190))]), studs=False)
        for k in (.42, .58):
            b.solid("Arm" + tag, [M.hoop(el * (1 - k) + wr * k, wr - el, .50, .06, .09, 10, bevel=1)], gold)
        fin = [G.fin(sh * (1 - t) + el * t + v(.42, .20, -.05), v(1, .55, -.25), v(.3, -.6, -1), q, q * .30, WATER2, "blade") for t, q in ((.45, .85), (.95, 1.15))]
        b.put("Arm" + tag, *fin, studs=False)
    b.part("Pearl", "Body", "part", "spin", tuple(PEARL_AT))
    b.part("PearlGlow", "Pearl", "glow", glow=GLOW)
    b.solid("PearlGlow", [loft([PEARL_AT + (0, 0, z * .50) for z in (-.97, -.72, -.25, .25, .72, .97)], [.50 * q for q in (.24, .70, .97, .97, .70, .24)], 10, (0, 1, 0))], GLOW)
    b.solid("PearlGlow", [gem(PEARL_AT, (math.sin(a), -math.cos(a), 0), 4, 1.02, .16, .10) for a in (0, math.pi / 2)], GLOW)
    b.solid("Pearl", [M.hoop(PEARL_AT, (math.sin(a) * .5, math.cos(a) * .5, .85), .80, .045, .06, 16, bevel=1) for a in (.4, .4 + math.pi)], gold)

    # ---- collar: a gate of scallop behind her head, light in its furrows
    b.part("Collar", "Body", "part", "follow", (0, -.9, 6.6))
    b.part("CollarGlow", "Collar", "glow", glow=GLOW)
    at_, look_, rad = np.array((0, -.45, 6.75)), Y.unit((0, -1, .10)), 4.15
    b.put("Collar", Y.shell(at_, look_, (0, 0, 1), rad, SHELL, 9, 205, .10, .06, .035, .78, rows=3, knob=False), studs=False)
    x, y, z = Y.axes(look_)
    for j in range(1, 9):
        a = math.radians(-102.5 + 205 * (2 * j) / 18)
        dd = x * math.sin(a) + y * math.cos(a)
        far = rad * (.78 + .22 * math.cos(a * 180 / 205)) * .915
        b.solid("CollarGlow", [loft([at_ + dd * far * f + z * (rad * .10 * math.sin(math.pi * min(f * .8 + .04, 1)) + .05 + rad * .06 * f ** 3) for f in (.42, .62, .84, .97)], [0, (.050, .035), (.060, .035), 0], 4, z, 0)], GLOW)
        if j in (1, 3, 6, 8):
            b.put("Collar", Y.pearl(at_ + dd * far * 1.03 + z * .34, .20), studs=False)

    # ---- neck pieces: three strings of pearls and a sea star
    for k, (dz, wide_, n) in enumerate(((0, .92, 7), (-.42, 1.12, 8))):
        arc = [(wide_ * math.sin(a), -1.12 + .10 * k - (.62 + .22 * k) * math.cos(a) - .10, 6.42 + dz - .34 * math.cos(a)) for a in np.radians(np.linspace(-98, 98, 9))]
        b.put("Body", Y.pearls(arc, .15 + .02 * k, n, big=.45), studs=False)
    b.put("Body", G.place(Y.seastar((0, 0, 0), (0, -1, 0), .46, G.GOLD), (0, -2.10, 5.62), (0, -1, .15)), studs=False)
    b.solid("BodyGlow", [gem((0, -2.26, 5.62), (0, -1, .15), 4, .17, .08, .08)], GLOW)

    # ---- the head: the broad muzzle of a manatee on the skull of a dragon
    H = E.Frame((0, -1.62, 7.66), 1.50, (6, 0, 0))
    b.part("Head", "Body", "part", "nod", tuple(H.at((0, .3, -.2))))
    skull = hull([(.44, .62, .70), (.62, .55, .05), (.50, .50, -.50), (.42, -.45, .66), (.70, -.12, .26), (.62, -.66, .14), (.58, -.60, -.20), (.60, .0, -.42)], True)
    muzzle = hull([(.26, -.45, .54), (.42, -.75, .30), (.34, -1.22, .28), (.60, -1.16, .02), (.62, -1.12, -.24), (.50, -.62, -.24), (.24, -1.52, .12), (.34, -1.54, -.14), (.30, -1.46, -.34), (.56, -1.10, -.36)], True)
    brow = hull([(.10, -.80, .44), (.14, -.98, .38), (.60, -.76, .48), (.94, -.08, .78), (.78, -.40, .32), (.12, -.90, .26), (.36, -.25, .72)])
    cheek = hull([(.56, -.66, -.02), (.84, -.22, .06), (.88, .22, -.12), (.72, .10, -.50), (.56, -.50, -.30)])
    head = F.skin(H(skull, muzzle, *both(brow, cheek)), 310, .045, 1, True).paint(hide)
    E.maw(head, H, (0, 0, -1), MAW, .55, -.2, -.05)
    head.mark([window(H.at((0, -1.2, .2)), H.to((0, .75, -.66)), [(-.13, 1.1), (.13, 1.1), (.22, .0), (.10, -.42), (-.10, -.42), (-.22, .0)], deep=1.0, size=1.36)], ROSE, False, least=.1)
    head.mark(stroke(H.at((.62, -.50, .16)), H.to((-.88, .47, 0)), [(-.50, -.14), (-.02, -.24), (.52, .10), (.86, .52)], (.04, .20, .17, .03), deep=.9), PINK)
    E.eyes(b, head, H, (.50, -.70, .22), (-.54, .83, -.10), NIGHT, GLOW, ROSE, 1.06)
    b.put("Head", head)
    b.part("HeadFace", "Head", "face")
    b.solid("HeadFace", H(*both(hull([(.08, -1.48, .13), (.20, -1.44, .15), (.10, -1.53, .02), (.21, -1.50, .03), (.14, -1.36, .16)]))), NIGHT)
    lip = [(0, -1.54, -.30), (.30, -1.50, -.31), (.56, -1.20, -.33), (.58, -.72, -.32), (.60, -.32, -.32)]
    g = curve(lip, 5)
    fat = [.03] + [.075] * 9 + [.03]
    b.solid("HeadFace", H(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), fat, 5)), PINK)
    b.solid("HeadFace", H(*X.teeth(lip, 7, (.20, .17), (.06, .055), .0, .06, -1)), WHITE)
    tusk = [H.at(q) for q in ((.42, -1.22, -.26), (.60, -1.46, -.66), (.64, -1.54, -1.12), (.56, -1.80, -1.52))]
    t = G.tusk(tusk, .20, IVORY, G.GOLD, (.22, .36), up=(.3, .6, 0))
    b.put("Head", t, G.mirror(t), studs=False)
    for q, a in ((.95, .35), (.70, .02), (.66, -.30)):      # ears like fins
        f = G.fin(H.at((.78, .12, a * .6)), H.to((1, .55, .30 + a)), H.to((0, .3, -1)), 1.15 * q + .1, .30 * q, WATER2, "blade", edge=G.GOLD)
        b.put("Head", f, G.mirror(f), studs=False)
    hinge = (0, -.15, -.36)
    b.part("Jaw", "Head", "part", "snap", tuple(H.at(hinge)))
    J = H.open(hinge, 24)
    jaw = F.skin(J(hull([(.56, -.12, -.38), (.52, -.15, -.72), (.54, -.72, -.38), (.44, -1.20, -.37), (.22, -1.40, -.36), (.20, -1.38, -.54), (.40, -1.0, -.68), (.30, -.4, -.86)], True)), 150, .045, 1, True).paint(hide)
    jaw.c = [np.array((255, 226, 236) if F.normal(q) @ H.to((0, -.4, -.9)) > .5 else c, float) for q, c in zip(jaw.q, jaw.c)]
    E.maw(jaw, H, E.tongue_way(24), MAW, .75, 9, 9)
    b.put("Jaw", jaw)
    b.part("JawFace", "Jaw", "face")
    rim = [(0, -1.42, -.37), (.24, -1.36, -.37), (.44, -1.14, -.37), (.52, -.70, -.37), (.54, -.3, -.37)]
    g = curve(rim, 5)
    b.solid("JawFace", J(loft(np.vstack([g[::-1] * (-1, 1, 1), g[1:]]), fat, 5)), PINK)
    b.solid("JawFace", J(*X.teeth(rim, 7, (.20, .14), (.058, .05), .0, .06, 1)), WHITE)
    b.solid("JawFace", J(loft([(0, -.2, -.36), (0, -.7, -.29), (0, -1.05, -.30), (0, -1.2, -.35)], [(.32, .07), (.32, .09), (.24, .08), (.10, .03)], 7)), ROSE)
    b.part("JawGlow", "Jaw", "glow", glow=GLOW)
    b.solid("JawGlow", J(gem((0, -.30, -.06), (0, -1, .3), 6, .26, .13, .10)), GLOW)

    # ---- hair: long waves that fall from under the crown, over the shoulders and out
    b.part("Hair", "Head", "part", "sway", tuple(H.at((0, .1, .5))))
    base = np.array(((.34, .10, .82), (.92, .06, .55), (1.12, -.02, -.30), (1.02, -.22, -1.15), (1.30, -.40, -2.00), (1.28, -.46, -2.75), (1.72, -.50, -3.20)))
    for j, (cut, cols) in enumerate(((.94, HAIR), (1.0, HAIR2), (.92, HAIR), (.80, HAIR2), (.66, HAIR))):
        p = base + np.linspace(0, 1, 7)[:, None] ** .7 * np.array((.30 * j, .15 * j, .10 * j)) + np.array((.02 * j, .07 * j, .0))       # they run side by side, the outer ones behind
        c = curve(p, 24)[:int(24 * cut) + 1]
        c = curve(np.vstack([c[::4], c[-1:] + [[.30 * H.k, 0, .12 + .06 * j]]]), 16)                              # every end flicks out
        c = np.array([H.at(q) for q in c])
        o = np.array([Y.unit((.25 + .5 * t, -1, .30)) for t in np.linspace(0, 1, 17)])
        s = Hr.sweep(c, o, .34, .17, ((0, .60, .7), (.14, .90, 1), (.32, .80, .9), (.50, 1, 1), (.68, .82, .9), (.86, .52, .6), (1, 0, 0)), cols, (1.0, 1.06, .95)[j % 3], .25 if j % 2 else -.25)
        b.put("Hair", s, Hr.mirror(s), studs=False)
    for q, k in ((base[2] + (.10, -.14, 0), .15), (base[3] + (.40, -.12, .1), .13), (base[4] + (.05, -.14, .1), .14)):       # pearls woven into it
        for s in (1, -1):
            b.put("Hair", Y.pearl(H.at(q * (s, 1, 1)), k, n=5), studs=False)

    # ---- the crown: spiral shells in a ring of gold, a scallop and a star in front
    b.part("Crown", "Head", "part", "follow", tuple(H.at((0, .1, .8))))
    b.part("CrownGlow", "Crown", "glow", glow=GLOW)
    c = H.at((0, .08, .80))
    up = Y.unit(H.to((0, .10, 1)))
    b.solid("Crown", [M.hoop(c, up, .66, .10, .13, 14, bevel=.6)], gold)
    for i, (a, long, q, lean) in enumerate(((0, 1.55, .27, .10), (52, 1.20, .24, .34), (-52, 1.20, .24, .34), (108, .86, .21, .60), (-108, .86, .21, .60), (180, 1.05, .22, .25))):
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        o = c + d * .60 + up * .05 + (np.array((0, .18, 0)) if a == 0 else 0)
        b.put("Crown", Y.spire(o, up + d * lean * (1 if a else -.3), long * 1.25, q * 1.2, [(0, PINK), (.35, ROSE), (.7, (255, 236, 226)), (1, WHITE)], 3, 6 if a == 0 else 5), studs=False)
        b.solid("CrownGlow", [gem(o + (up + d * lean * (1 if a else -.3)) / np.linalg.norm(up + d * lean * (1 if a else -.3)) * long * 1.32, (d[0], d[1] - .4, .1), 4, .17, .05, .05)], GLOW)
    b.put("Crown", Y.shell(c + (0, -.70, .02), H.to((0, -1, .35)), (0, 0, 1), .72, SHELL, 5, 160, .24, .10, .08, rows=2), studs=False)
    b.solid("CrownGlow", [gem(c + (0, -.98, .26), (0, -1, .2), 5, .24, .11, .10)], GLOW)

    # ---- two rings of light and pearls that circle her, one round the waist, one above the tail
    b.part("Rings", "Body", "part", "spin", (0, 1.0, 2.55))
    b.part("RingsGlow", "Rings", "glow", glow=GLOW)
    for zc, rad_, n in ((2.55, 2.45, 8),):
        cen = np.array((0, 1.0, zc))
        b.solid("RingsGlow", [M.hoop(cen, (0, 0, 1), rad_, .045, .06, 18, bevel=1)], GLOW)
        for i in range(n):
            a = 2 * math.pi * i / n
            d = np.array((math.sin(a), -math.cos(a), 0))
            if i % 2:
                b.put("Rings", Y.pearl(cen + d * rad_, .19), studs=False)
            else:
                b.solid("RingsGlow", [gem(cen + d * rad_, d, 4, .36, .10, .10)], GLOW)
    b.spot("Pearl", PEARL_AT, "Pearl")
    b.spot("Mouth", H.at((0, -1.4, -.5)), "Head")
    b.spot("Tail", (0, 1.5, .4), "Tail")
    b.spot("Crown", c + (0, 0, 1.8), "Crown")
    return b
