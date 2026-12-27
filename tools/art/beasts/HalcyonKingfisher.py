"""HalcyonKingfisher (Divine): the bird that calms the sea, in the moment before it strikes. It falls out of the sky behind a beak like a spear of silver; its wings stand up
like two breaking waves, foam at every tip, and rings of light open before the point.
MOVE: 2.0 s. It climbs by a third of its height with wide wings (0 to .5), folds them back flat (WingL, WingR 60 degrees, .5 to .7) and shoots down along its beak to the
ground (.7 to .95), Rings run back over the beak; it stands still for a breath, throws the wings up again (1.2) and floats back to its place (2.0).
EFFECT: at .95 a crown of twelve wave blocks, deep blue below and white on top, springs up round Point and falls; out of it four flat rings of pale blue light (150, 240, 255)
spread slowly over the ground until everything is calm, small stars mirror in them; foam blocks fly from WingL and WingR while it falls."""
import numpy as np

import beast_facets as F
from beast_facets import blob, both, curve, flip, hull, loft, mix, ramp, window
from beasts import _gear as G, _hair as H, _mech as M, _s11_greek as O
from beasts._head import Face

TEAL, AQUA, DEEP, NAVY = (24, 168, 222), (110, 226, 244), (16, 84, 176), (18, 38, 104)
FOAM, MIST = (250, 254, 255), (176, 214, 244)
FIRE, PEACH, RUST = (255, 138, 50), (255, 190, 110), (186, 70, 34)
LIGHT = (150, 242, 255)
FLIGHT = [(0, NAVY), (.34, DEEP), (.62, TEAL), (.78, AQUA), (.80, FOAM), (1, FOAM)]
COVERT = [(0, NAVY), (.55, DEEP), (1, TEAL)]
BREAST = [(0, RUST), (.5, FIRE), (1, PEACH)]
CREST = [(0, NAVY), (.45, DEEP), (.72, TEAL), (.80, FOAM), (1, FOAM)]
STEEL = [(0, (120, 140, 190)), (.5, (206, 220, 244)), (1, (255, 255, 255))]


def back(c, n):
    return mix(mix(DEEP, TEAL, np.clip(n[:, 2] + .5, 0, 1)), NAVY, np.clip(-n[:, 2], 0, 1) * .7)


def wave(root, way, over, size, wide):
    """one breaker: rises along `way`, its crest curls over towards `over` and ends in a hook -> (water, foam) as shapes"""
    root, w, o = np.asarray(root, float), O.unit(way), np.asarray(over, float)
    o = O.unit(o - w * (o @ w))
    c = curve([root - w * size * .12, root + w * size * .45 - o * size * .10, root + w * size * .92 + o * size * .08, root + w * size * 1.05 + o * size * .46, root + w * size * .80 + o * size * .68, root + w * size * .62 + o * size * .52], 9)
    r = np.array((1.25, 1.22, 1.12, 1.0, .86, .70, .54, .38, .22, 0)) * wide
    k = np.array((.46, .40, .34, .30, .28, .28, .30, .34, .40, 0))
    body = loft(c, [(a, a * b) if a else 0 for a, b in zip(r, k)], 6, o, 0)
    lip = loft(c[4:] + (c[4:] - (root + w * size * .72 + o * size * .36)) * .16, [(a * 1.12, a * b * .8) if a else 0 for a, b in zip(r[4:], k[4:])], 6, o, 0)
    return body, lip


def build():
    b = F.Beast("HalcyonKingfisher", "Divine", 8.0, 8.5)

    # ---- body: a falling line from the tail down to the beak
    b.part("Body", None, "part", "hover", (0, .2, 3.9))
    b.part("BodyGlow", "Body", "glow", glow=LIGHT)
    body = F.skin([loft([(0, 2.05, 4.75), (0, 1.35, 4.55), (0, .45, 4.15), (0, -.40, 3.62), (0, -1.10, 3.12), (0, -1.55, 2.85)],
                        [(.36, .34, .32), (.78, .66, .64), (1.12, .90, .96), (1.14, .92, 1.06), (.86, .78, .86), (.62, .60, .62)], 8, square=.92),
                   *both(blob((.56, -.35, 3.55), (.52, .80, .60), (32, 0, 0)))], 280, .06, 2, True).paint(back)
    body.c = [np.array(FIRE if F.normal(q)[2] < -.10 else c, float) for q, c in zip(body.q, body.c)]
    b.put("Body", body)
    # breast feathers like copper mail, from the throat to the legs
    rows = [[(-w, y, z + .42), (-w * .6, y, z + .08), (0, y, z), (w * .6, y, z + .08), (w, y, z + .42)] for y, z, w in ((.95, 3.68, .74), (.45, 3.32, .92), (-.05, 2.98, .98), (-.55, 2.66, .92), (-1.02, 2.42, .74))]
    b.put("Body", G.scales(body, rows, (0, 1, .45), .74, [5, 6, 6, 6, 5], BREAST, .54, 14), studs=False)
    # the white collar of a kingfisher
    ring = [(0, -.95, 4.10), (.62, -1.05, 3.72), (.84, -1.22, 3.15), (.52, -1.40, 2.55), (0, -1.48, 2.30)]
    b.put("Body", H.fur(body, [[tuple(np.array(p) + (0, .28, .16)) for p in ring], ring], lambda p, n: np.array((n[0] * .4, 1, .55)), .92, 6, [(0, MIST), (.5, FOAM), (1, FOAM)], "covert", 3, True, full=1.7, lift=1.4), studs=False)
    # a wave runs down its back
    for y, z, q in ((-.55, 4.42, .80), (.20, 4.86, 1.0), (.95, 5.10, .78)):
        body_, lip = wave((0, y, z - .1), (0, .55, 1), (0, -1, .1), q, .42 * q)
        b.solid("Body", [body_], lambda c, n: ramp([(0, DEEP), (.6, TEAL), (1, AQUA)], (c[:, 2] - z) / q))      # noqa: B023
        b.solid("Body", [lip], FOAM)

    # ---- the wings: two breaking waves
    W = dict(fold=.12, lift=54, pitch=50, sweep_=26, size=2, chord=1.10, seed=4, under=COVERT, lead=[(0, DEEP), (1, AQUA)])
    at = (.88, .10, 4.35)
    w = H.wing(at, 5.8, FLIGHT, COVERT, **W)
    elbow, knot, tip = (np.array(w[k], float) for k in ("elbow", "wrist", "tip"))
    for s, tag in ((1, "L"), (-1, "R")):
        m, fl = ((lambda q: q), (lambda q: q)) if s > 0 else (H.mirror, flip)
        b.part("Wing" + tag, "Body", "part", "flap", (at[0] * s, at[1], at[2]))
        b.put("Wing" + tag, m(w["arm"]), m(w["hand"]), studs=False)
        for t, q in ((.10, .55), (.32, .74), (.56, .94), (.79, 1.12), (1.0, 1.22)):               # breakers on the front edge, larger towards the bend
            p = np.array(at) + (elbow - at) * min(t * 2, 1) + (knot - elbow) * max(0, t * 2 - 1)
            along = O.unit((elbow - at) if t < .5 else (knot - elbow))
            way = O.unit(np.array((.10, -.10, 1.0)) + along * .35)
            water, lip = wave(p + (0, -.10, -.05), way, (.15, -1, .05), q, .24 + .20 * q)
            b.solid("Wing" + tag, [fl(water)], lambda c, n: ramp([(0, DEEP), (.55, TEAL), (1, AQUA)], (c[:, 2] - p[2]) / q))      # noqa: B023
            b.solid("Wing" + tag, [fl(lip)], FOAM)
        b.spot("Wing" + tag, tip * (s, 1, 1), "Wing" + tag)

    # ---- head: large and flat behind its spear
    f = Face(b, (0, -1.72, 2.92), 1.52, LIGHT, tilt=22, gape=7, hinge=(0, -.36, -.14))
    skull = hull([(.34, .50, .46), (.42, -.36, .50), (.60, .05, .14), (.58, -.46, .02), (.42, .44, -.36), (.38, -.55, -.30), (.22, .66, .12)], True)
    brow = hull([(.06, -.62, .46), (.10, -.92, .40), (.56, -.52, .66), (.88, .16, .92), (.66, -.30, .48), (.10, -.84, .30), (.30, -.06, .64)])
    head = F.skin(f.h(skull, *both(brow)), 320, .045, 1, True).paint(back)
    side = f.at((.6, -.1, 0))
    a = F.turn((f.tilt, 0, 0))
    head.mark([window(side, a @ np.array((-1, 0, 0)), [(-1.2, -.10), (1.6, -.22), (1.6, -1.2), (-1.2, -1.2)], a @ np.array((0, 0, 1.0)), deep=1.2)], FOAM)      # white cheeks
    head.mark([window(f.at((.6, .10, -.02)), a @ np.array((-1, 0, 0)), [(-.62, .10), (.18, .16), (.30, -.12), (-.55, -.18)], a @ np.array((0, 0, 1.0)), deep=1.2)], FIRE)           # an orange flash behind the eye
    f.eyes(head, (.47, -.46, .25), (-.66, .72, -.20), [(-.40, -.18), (-.28, .14), (.42, .34), (.66, .12), (.10, -.30)], [(-.23, -.09), (-.15, .06), (.24, .21), (.27, .03), (.03, -.14)], (12, 22, 60), DEEP, deep=.6)
    b.put("Head", head)
    long = 3.05                                             # the spear: a broad socket of gold, a blade with a ridge
    up_ = hull([(.30, -.44, .24), (.13, -.60, .40), (.35, -.46, -.10), (.34, -1.55, .02), (.12, -1.50, .30), (.0, -1.4, .36), (.28, -2.2, .0), (.0, -2.1, .24), (.0, -.50 - long, -.02), (.05, -.42 - long, -.08), (.31, -1.5, -.10)], True)
    y0 = f.at((0, -.5, 0))
    steel = lambda c, n: mix(ramp(STEEL, .15 + .85 * np.linalg.norm(c - y0, axis=1) / (long * f.K)), (92, 116, 178), np.clip(.30 - n @ (a @ np.array((.30, 0, 1.0))), 0, 1) * .55)      # noqa: E731
    b.solid("Head", f.h(up_), steel)
    b.solid("Head", f.h(hull([(.34, -.40, .28), (.14, -.44, .48), (.40, -.42, -.12), (.36, -.72, .22), (.14, -.80, .44), (.40, -.70, -.10), (.0, -1.12, .40), (.37, -.95, .0)], True)), O.GOLD)
    b.solid("Head", f.h(*both(hull([(.36, -.86, .10), (.38, -.74, .02), (.355, -1.75, .03), (.34, -1.70, -.03), (.34, -1.2, .06)]))), O.GOLD)
    b.part("Jaw", "Head", "part", "snap", tuple(f.at(f.hinge)))
    b.solid("Jaw", f.j(hull([(.33, -.36, -.12), (.26, -.42, -.40), (.29, -1.5, -.12), (.12, -1.5, -.34), (.20, -2.2, -.10), (.0, -2.1, -.24), (.03, -.36 - long * .92, -.10)], True)), steel)
    b.spot("Point", f.at((0, -.5 - long, 0)), "Head")
    # the crest: a shaggy crown that the wind presses back
    for x, z, ln, lift in ((0, .46, 2.10, .62), (.20, .44, 1.85, .46), (-.20, .44, 1.85, .46), (.38, .34, 1.55, .26), (-.38, .34, 1.55, .26), (.10, .50, 1.35, 1.05), (-.10, .50, 1.35, 1.05), (.50, .20, 1.15, .04), (-.50, .20, 1.15, .04)):
        b.put("Head", H.feather(f.at((x, .12 + abs(x) * .3, z)), a @ np.array((x * .8, 1, lift)), ln, .27, CREST, up=a @ np.array((x * 1.6, -.4, 1)), bend=.14), studs=False)
    for y, ln, lift in ((-.02, 1.25, 1.5), (.20, 1.75, 1.05), (.40, 1.70, .60)):          # three stand on edge, so that the crest is full from the side too
        b.put("Head", H.feather(f.at((0, y, .48)), a @ np.array((0, 1, lift)), ln, .32, CREST, up=(1, 0, 0), thick=.32), studs=False)
    clasp, gem = G.split(G.place(G.jewel(.20, None, G.GOLD, LIGHT), f.at((0, -.78, .46)), a @ np.array((0, -.55, .83))), LIGHT)
    b.put("Head", clasp, studs=False)
    b.put("HeadGlow", gem, studs=False)

    # ---- rings of light that open before the point
    b.part("Rings", "Head", "glow", "float", tuple(f.at((0, -2.6, 0))), LIGHT)
    axis = a @ np.array((0, -1.0, 0))
    for y, r, t in ((-3.25, .34, .035), (-2.70, .62, .045), (-2.05, .94, .05)):
        b.solid("Rings", [M.hoop(f.at((0, y, 0)), axis, r * f.K, t * f.K, t * f.K * .8, 16, bevel=1)], LIGHT)

    # ---- the feet are drawn up under the tail
    for s, tag in ((1, "L"), (-1, "R")):
        hip = np.array((.46 * s, .95, 3.75))
        knee, foot = hip + (.10 * s, -.10, -.55), hip + (.12 * s, .62, -.95)
        b.part("Leg" + tag, "Body", "part", "leg", tuple(hip))
        b.put("Leg" + tag, F.skin([loft([hip + (-.05 * s, .1, .3), hip, knee], [(.34, .40), (.40, .48), (.24, .26)], 7, (0, -1, 0))], 70, .05, 1).paint(lambda c, n: mix(FIRE, RUST, np.clip(.2 - n[:, 2], 0, 1))))
        toes, claws = F.talons(0, 0, l=1.35, r=.17)
        put = lambda q, foot=foot: F.move(q, tuple(foot), (58, 0, 0))                       # noqa: E731
        b.put("Leg" + tag, F.skin([loft([knee + (0, 0, .1), knee, foot + (0, 0, .05)], [.20, .20, .18], 7, (0, -1, 0)), *map(put, toes)], 190, .04, 1).paint(lambda c, n: mix(FIRE, RUST, np.clip(.2 - n[:, 2], 0, 1))), studs=False)
        b.solid("Leg" + tag, [put(q) for q in claws], NAVY)

    # ---- tail: a short fan and two long streamers with foam at their ends
    b.part("Tail", "Body", "part", "swish", (0, 1.95, 4.78))
    b.put("Tail", H.fan((0, 1.75, 4.72), (0, 1, .42), 2.3, 7, FLIGHT, 88, up=(0, -.4, 1), cover=COVERT, point=.30), studs=False)
    for s in (1, -1):
        b.put("Tail", H.streamer([(.16 * s, 1.9, 4.78), (.70 * s, 3.2, 5.35), (1.20 * s, 4.5, 5.35), (1.25 * s, 5.7, 5.95)], .30, FLIGHT, (0, -.3, 1)), studs=False)
    # a white sash, tied under the throat, shows how fast it falls
    b.part("Sash", "Body", "part", "stream", (0, -.95, 2.55))
    for s in (1, -1):
        b.put("Sash", G.ribbon([(.30 * s, -1.05, 2.38), (.95 * s, -.10, 2.30), (1.05 * s, 1.05, 2.75), (1.55 * s, 2.15, 2.75), (1.50 * s, 3.25, 3.25)], .24, [(0, MIST), (.4, FOAM), (.78, FOAM), (.80, FIRE), (1, FIRE)], (0, 0, 1)), studs=False)
    b.put("Body", G.place(G.jewel(.24, FIRE, G.GOLD), (0, -1.38, 2.18), (0, -.5, -.87)), studs=False)
    return b
