"""_hoofs: what the hoofed animals and the hoppers of version B have in common. Places and sizes come from the carved builder of a creature, the rest of it stands in its own file.
heads      the frames of head and jaw
trunk      the barrel: hoops along the carved spine. quarters: shoulder blades, croup and buttocks on it
neck       hoops along the carved line of a neck. mane: rounds of long locks over a dark core. brush: a tail of hair
longface   the head of a deer, cow or horse before it gets its own nose, brows and ears
leg, hoof  a leg that ends in a cloven hoof
arm, jumper, webfoot       the foreleg, the folded hind leg and the foot of a hopper
main       K.main for creatures whose antlers or horns pull the middle of the head away from the face"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, X, Frame  # noqa: E402


def main(own):
    """own.FACE_AT = how far the pictures of the face look away from the middle of the part Head"""
    shots = K.shots
    K.shots = lambda pid, folder, looks, *a, **k: shots(pid, folder, [(*v, own.FACE_AT) if v[0] == "Head" and len(v) == 4 else v for v in looks], *a, **k)
    K.main(own)


def heads(b, clay, place, k, tilt, hinge, gape):
    """tilt = how far the nose points down, hinge = the one of the jaw in the space of the head, gape = how far the jaw is open"""
    R = K.turn((tilt, 0, 0))
    J = R @ K.turn((gape, 0, 0))
    b.head = Frame(clay, "Head", place, R=R, k=k)
    b.jaw = Frame(clay, "Jaw", b.head.at(hinge) - J @ A(hinge, float) * k, R=J, k=k)


def trunk(clay, spine, wide, ys, tones, core, part="Body", k=.95, thick=.15, under=(), bev=.022):
    """a hoop at each of the places ys on the carved spine, as wide and high as the carved body there (wide = half width, up, down), over a dark core.
    -> at(y) = (height of the middle, half width, up, down)"""
    q = sorted((p[1], p[2], *(w if len(w) == 3 else (*w, w[1]))) for p, w in zip(spine, wide))
    at = lambda y: [float(np.interp(y, [p[0] for p in q], [p[i] for p in q])) for i in range(1, 5)]             # noqa: E731
    for i, y in enumerate(ys):
        z, rx, up, down = at(y)
        long = .56 * (ys[min(i + 1, len(ys) - 1)] - ys[max(i - 1, 0)]) / (2 if 0 < i < len(ys) - 1 else 1)
        tilt = math.degrees(math.atan2(at(y + .1)[0] - at(y - .1)[0], .2))
        c, rx, rz = (0, y, z + (up - down) / 2 * k), rx * k, (up + down) / 2 * k
        clay.ring(part, c, rx, rz, long, tones, tilt, thick, under=under, bev=bev)
        for a, h in ((.80, .62), (.55, .86)):
            clay.add(part, c, (rx * a, long * 1.02, rz * h), (tilt, 0, 0), core, bev=0)
    return at


def quarters(clay, shoulder, haunch, tones, s=1.0, part="Body"):
    """the muscles on the barrel: a shoulder blade that leans back to the withers with its front edge and the muscle behind it, hip bone, croup, buttock and the fold before the
    thigh. shoulder, haunch = their middles on the L side"""
    light, coat, shade = tones
    bar = lambda p, q, up, w, t, tone, bev=.06: clay.bar(part, p, q, up, w * s, t * s, tone, twin=True, bev=bev)       # noqa: E731
    x, y, z = shoulder
    bar((x * .52, y + .55 * s, z + 1.02 * s), (x * 1.04, y - .30 * s, z - .50 * s), (1, 0, .35), .44, .17, coat, .07)
    bar((x * .60, y + .05 * s, z + .92 * s), (x * 1.02, y - .74 * s, z - .30 * s), (1, -.45, .3), .22, .15, light)
    bar((x * .84, y + .98 * s, z + .42 * s), (x * 1.06, y + .26 * s, z - .74 * s), (1, .1, .1), .30, .15, coat)
    x, y, z = haunch
    clay.add(part, (0, y - .10 * s, z + .70 * s), A((.60, .60, .15)) * s, (-4, 0, 0), light, bev=.08)
    clay.add(part, (0, y + .66 * s, z + .52 * s), A((.50, .34, .20)) * s, (-34, 0, 0), light, bev=.08)
    bar((x * .74, y - .66 * s, z + .66 * s), (x * .80, y + .78 * s, z + .34 * s), (.7, .1, 1), .24, .15, light)
    bar((x * .62, y + .88 * s, z + .40 * s), (x * .82, y + .62 * s, z - .66 * s), (.5, 1, 0), .32, .18, coat, .07)
    bar((x * 1.16, y - 1.10 * s, z + .10 * s), (x * 1.10, y - .52 * s, z - .74 * s), (1, 0, -.3), .15, .12, shade, .04)


def neck(clay, part, line, thick, n, tones, core, span=(0, 1), wall=.14):
    """n hoops along a line in the middle plane from the chest up to the head, tones from the nape round to the throat; thick = (half width, half depth) at both ends"""
    line = A(line, float)
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    at = lambda t: A([np.interp(t * way[-1], way, line[:, i]) for i in range(3)])                               # noqa: E731
    for i in range(n):
        t = span[0] + (span[1] - span[0]) * (i + .5) / n
        d = at(t - .04) - at(t + .04)
        rx, rz = (thick[0][i] * (1 - t) + thick[1][i] * t for i in (0, 1))
        long, tilt = (span[1] - span[0]) * way[-1] / n * .56, math.degrees(math.atan2(d[2], d[1]))
        clay.ring(part, at(t), rx, rz, long, tones, tilt, wall)
        clay.add(part, at(t), (rx * .78, long * 1.02, rz * .78), (tilt, 0, 0), core, bev=0)


def mane(clay, part, rounds, locks, core, thick=.06):
    """long hair that hangs down a neck. rounds from the lowest to the highest: (middle, half width, half depth, the way it falls, how many locks, how long, how wide);
    locks = tones of a lock from root to tip, one lock after the other"""
    for i, (c, rx, ry, way, n, long, wide) in enumerate(rounds):
        tilt = math.degrees(math.atan2(way[2], way[1]))
        for a, h in ((.84, .56), (.56, .84))[:2 if i < len(rounds) - 1 else 0]:       # the highest lies on the hoops of the neck
            clay.add(part, c, (rx * a, .38, ry * h), (tilt, 0, 0), core, bev=0)
        clay.strands(part, c, rx, ry, np.arange(n) * 360 / n + 180 / n * (i % 2), long, wide, locks, back=way, thick=thick, curl=((.34, .0, .42), (.10, .08, .34), (.02, .16, .26)), slim=(1, .84, .62))


def brush(clay, part, line, r, long, locks, wide=.14, n=7, rounds=3):
    """a tail of hair: a core of bars and rounds of locks that flow to its end"""
    line = A(line, float)
    for a, z in zip(line, line[1:]):
        clay.bar(part, a, z, (0, 0, 1), r * .72, r * .62, locks[0][0], cut=(-.10, 1.05))
    for i in range(rounds):
        k = i * (len(line) - 1.4) / max(rounds - 1, 1)
        m = min(int(k), len(line) - 2)
        way = line[m + 1] - line[m]
        clay.strands(part, line[m] + way * (k - m), r, r, np.arange(n) * 360 / n + 25 * (i % 2), long, wide, locks, back=way, thick=.045, curl=((.45, 0, .40), (.05, .04, .34), (-.10, .04, .26)))


def longface(f, j, tones, gum, wide=1.0, tip=1.0):
    """skull, jowl, a snout in three steps with its bridge, cheek bones, lips and lower jaw; wide = the snout, tip = its end (a cow has a broad one). The hinge of the jaw lies
    at (0, -.30, -.20), the end of the snout at -1.68, the eye belongs to about (.40, -.56, .24)"""
    light, coat, mid, shade = tones
    one = lambda c, h, rot=(0, 0, 0), tone=coat, **k: f.add(c, h, rot, tone, twin=False, **k)                   # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=coat, **k: f.add(c, h, rot, tone, twin=True, **k)                    # noqa: E731
    bar = lambda a, z, up, w, t, tone=coat, **k: f.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))      # noqa: E731
    w, e = wide, tip * wide
    # masses: skull, nape, the snout in three steps, the roof of the mouth
    one((0, .0, .16), (.42, .42, .33))
    one((0, .36, .04), (.34, .16, .34), (-14, 0, 0), mid)
    one((0, -.66, .10), (.27 * w, .36, .25), (4, 0, 0))
    one((0, -1.08, .04), (.205 * w, .34, .185), (5, 0, 0))
    one((0, -1.44, -.01), (.200 * e, .20, .155), (3, 0, 0), bev=.05)
    one((0, -1.00, -.165), (.18 * w, .60, .02), (0, 0, 0), gum, bev=0)
    # the line of the face: forehead, bridge in two steps, its slanting sides
    one((0, -.26, .475), (.26, .34, .075), (7, 0, 0), light)
    one((0, -.74, .365), (.155 * w, .28, .05), (13, 0, 0), light)
    one((0, -1.17, .235), (.110 * w, .27, .045), (11, 0, 0), light)
    two((.180 * w, -.86, .265), (.055, .32, .07), (11, 34, -5))
    # the bone that runs from the snout to under the eye, the muscle below it, the round jowl
    bar((.205 * w, -1.18, .03), (.52, -.30, .09), (.9, -.4, .2), .070, .075, light)
    bar((.225 * w, -1.02, -.10), (.46, -.26, -.10), (1, -.3, 0), .095, .070)
    two((.36, -.02, -.15), (.14, .34, .25), (16, 0, 4), bev=.06)
    two((.33, .02, -.36), (.12, .26, .11), (22, 0, 0), mid, bev=.04)
    two((.41, .02, .25), (.10, .32, .18), (0, 0, -4))
    # the lips: two soft halves in front, a line along the side
    two((.100 * e, -1.56, -.115), (.105 * e, .11, .070), (0, 0, 6), light, bev=.035)
    bar((.195 * e, -1.56, -.10), (.250 * w, -.66, -.17), (1, 0, 0), .050, .035, light)
    # the lower jaw
    j.add((0, -.92, -.270), (.165 * w, .54, .085), tone=mid)
    j.add((0, -.42, -.33), (.25, .26, .13), tone=mid)
    j.add((0, -1.45, -.245), (.145 * e, .14, .085), tone=coat, bev=.04)
    j.add((.155 * w, -.94, -.215), (.042, .48, .050), (0, 0, -5), coat, twin=True)
    j.add((0, -.94, -.180), (.14 * w, .48, .02), tone=gum, bev=0)


def hoof(clay, part, x, y, w, l, h, tones, z=0):
    """a cloven hoof: each toe in two steps with a lighter front edge that slants back. x, y = its middle, w, l, h = whole width, length and height (as in _s8_hoof), z = how high it is lifted"""
    horn, pale = tones
    for s in (1, -1):
        clay.add(part, (x + s * w * .27, y + .02 * l, z + h * .27), (w * .225, l * .49, h * .27), (0, 0, -5 * s), horn, bev=.045)
        clay.add(part, (x + s * w * .25, y + .09 * l, z + h * .74), (w * .185, l * .35, h * .27), (0, 0, -4 * s), horn, bev=.035)
        clay.bar(part, (x + s * w * .29, y - l * .49, z + .05), (x + s * w * .25, y - l * .24, z + h * .98), (0, -1, .4), w * .14, .06, pale)


def leg(clay, tag, hip, knee, hock, foot, r, tones, sock, horn, size):
    """a leg in the parts Leg<tag> and Shin<tag>, all places and r = ((half width, depth at the hip), at the knee, at the hock) as in the carved builder. tones = (light, coat, shade),
    sock = (light, its colour) of the lower end, which climbs up the leg in points, horn = the tones of the hoof, size = its w, l, h. In front `hock` is the
    fetlock, behind it is the hock, and the fetlock is set over the hoof"""
    light, coat, shade = tones
    (a, d), rk, rc = r
    L, S, h, k, c = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, knee, hock))
    x, (w, l, t), z0 = 1 if tag[1] == "L" else -1, size, foot[2] if len(foot) > 2 else 0
    out, top = A((x, 0, 0)), A((foot[0], foot[1] + .10 * l, z0 + t))
    o = lambda dx, dy, dz: A((dx * x, dy, dz))                                                                  # noqa: E731
    bar = lambda part, p, q, wide, thick, tone, bev=.022, **q_: clay.bar(part, p, q, out, wide, thick, tone, bev=bev, **q_)        # noqa: E731
    if tag[0] == "F":                                       # shoulder, forearm with its muscle, elbow; knee with its cap
        bar(L, h + o(-.14 * a, .20 * d, .62 * d), h + o(.04, -.10 * d, -.30 * d), .50 * d, .34 * a, coat, .08)
        bar(L, h, k, .47 * d, .48 * a, coat, .07, cut=(0, .62))
        bar(L, h, k, .72 * rk, .64 * rk, coat, .05, cut=(.40, 1))
        bar(L, h + o(.42 * a, -.14 * d, .06), h * .36 + k * .64 + o(.62 * rk, -.12 * rk, 0), .25 * d, .16 * a, light, .05)
        clay.add(L, h * .56 + k * .44 + (0, .44 * d, .04), (.32 * a, .20 * d, .25 * d), (30, 0, 0), shade, bev=.05)
        clay.add(S, k, (.66 * rk, .74 * rk, .50 * rk), (0, 0, 0), coat, bev=.08)
        clay.add(S, k + (0, -.70 * rk, -.03), (.48 * rk, .20 * rk, .46 * rk), (0, 0, 0), light, bev=.04)
        shank, fet = (k, c), c
    else:                                                   # haunch, thigh, the muscle on it, the hind edge, stifle; the way down to the hock, its sinew, its point
        clay.add(L, h + o(.02, -.02 * d, -.06), (.56 * a, .64 * d, .58 * d), (-12, 0, 3 * x), coat, bev=.10)
        bar(L, h, k, .52 * d, .46 * a, coat, .07)
        bar(L, h + o(.46 * a, .10 * d, .18 * d), k + o(.52 * rk, .10, .16), .34 * d, .14 * a, light, .05)
        bar(L, h + o(.04, .50 * d, .06), h * .42 + k * .58 + o(0, .62 * d, -.18), .24 * d, .36 * a, shade, .05)
        clay.add(L, k, (.80 * rk, .82 * rk, .72 * rk), (28, 0, 0), coat, bev=.06)
        bar(S, k, c, .84 * rk, .74 * rk, coat, .06, cut=(-.08, .60))
        bar(S, k, c, 1.02 * rc, .84 * rc, coat, .04, cut=(.38, 1))
        bar(S, k * .5 + c * .5 + (0, .62 * rk, .10), c + (0, .86 * rc, .32), .24 * rc, .36 * rc, shade)
        clay.add(S, c, (.88 * rc, 1.02 * rc, .92 * rc), (-10, 0, 0), light, bev=.06)
        clay.add(S, c + (0, .86 * rc, .52 * rc), (.50 * rc, .34 * rc, .52 * rc), (20, 0, 0), shade, bev=.04)
        fet = A((foot[0], foot[1] + .22 * l, z0 + t + .52))
        shank = c, fet
    # the thin bone with the sinew behind it, fetlock, the slanting pastern, the hair over the hoof
    p, q = shank
    bar(S, p, q, .74 * rc, .70 * rc, coat, .03, cut=(0, .62))
    bar(S, p, q, .78 * rc, .74 * rc, sock[1], .03, cut=(.50, 1))
    bar(S, p + (0, .74 * rc, 0), q + (0, .78 * rc, 0), .20 * rc, .40 * rc, coat)
    for way, wide, high in ((out, .26, .14), ((0, -1, 0), .30, .22)):
        clay.bar(S, p, q, way, wide * rc, .06, sock[1], lift=.74 * rc, cut=(high, .80))
    clay.add(S, fet, (.92 * rc, .98 * rc, .62 * rc), (0, 0, 0), sock[0], bev=.06)
    clay.add(S, fet + (0, .96 * rc, -.12), (.44 * rc, .20 * rc, .50 * rc), (14, 0, 0), sock[1])
    bar(S, fet, top, .80 * rc, .84 * rc, sock[1], .03)
    clay.add(S, top + (0, 0, .02), (w * .45, l * .36, .09), (0, 0, 0), sock[0], bev=.03)
    hoof(clay, S, foot[0], foot[1], w, l, t, horn, z0)


# ------------------------------------------------------------------------------------------------ hoppers

def arm(clay, tag, hip, elbow, wrist, r, tones):
    """the foreleg of a hopper: a round shoulder, an upper arm that stands out sideways, a strong forearm. The hand is not in it"""
    light, coat, shade = tones
    (a, d), re, rw = r
    L, S, h, e, w = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, elbow, wrist))
    x = 1 if tag[1] == "L" else -1
    up, side = (x, 0, .9), (x, -.15, .25)
    clay.add(L, h, (a * .96, d * .94, d * .84), (0, 24 * x, 0), coat, bev=.12)
    clay.bar(L, h, e, up, d * .72, a * .74, coat, bev=.08)
    clay.bar(L, h, e, up, d * .44, a * .22, light, bev=.05, cut=(.10, .86), lift=a * .72)
    clay.add(L, e, (re * .88, re * .92, re * .86), (30, 0, 20 * x), shade, bev=.07)
    clay.bar(S, e, w, side, re * .92, re * .84, coat, bev=.07, cut=(-.14, .60))
    clay.bar(S, e, w, side, rw * 1.06, rw * 1.0, coat, bev=.05, cut=(.42, 1.10))
    clay.bar(S, e, w, side, re * .46, re * .20, light, bev=.04, cut=(.0, .56), lift=re * .82)
    clay.bar(S, e + (0, re * .80, 0), w + (0, rw * .9, .06), side, re * .22, re * .46, shade, bev=.03, cut=(.0, .9))


def jumper(clay, tag, hip, knee, hock, foot, r, tones):
    """the folded hind leg of a hopper: a huge thigh that points forward and up, the shin back down to the heel, the long bone of the foot. foot = (x, y, height) where its toes begin"""
    light, coat, shade = tones
    (a, d), rk, rc = r
    L, S, h, k, c, t = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, knee, hock, foot))
    x = 1 if tag[1] == "L" else -1
    up, side = (.5 * x, 0, 1), (x, 0, .15)
    clay.add(L, h, (a * .96, d * 1.04, d * .90), (-14, 0, 0), coat, bev=.12)
    clay.bar(L, h, k, up, d * .84, a * .84, coat, bev=.10, cut=(-.05, .70))
    clay.bar(L, h, k, up, rk * .98, rk * .92, coat, bev=.07, cut=(.45, 1.06))
    clay.bar(L, h, k, up, d * .50, a * .22, light, bev=.06, cut=(.06, .84), lift=a * .82)
    clay.bar(L, h, k, (x, 0, -.35), a * .52, d * .20, coat, bev=.06, cut=(.02, .72), lift=d * .80)
    clay.bar(L, h + (0, .10, -.10), k, up, d * .62, a * .20, shade, bev=.05, cut=(.05, .74), lift=-a * .80)
    clay.add(L, k + (0, -.02, .03), (rk * .84, rk * .72, rk * .84), (24, 0, 14 * x), light, bev=.07)
    clay.bar(S, k, c, side, rk * .92, rk * .82, coat, bev=.07, cut=(-.06, .56))
    clay.bar(S, k, c, side, rc * 1.12, rc * 1.02, coat, bev=.05, cut=(.40, 1.06))
    clay.bar(S, k, c, side, rk * .46, rk * .18, light, bev=.04, cut=(.08, .62), lift=rk * .80)
    clay.add(S, c, (rc * 1.02, rc * 1.06, rc * 1.0), (20, 0, 0), shade, bev=.07)
    clay.add(S, c + (0, rc * .92, -.04), (rc * .62, rc * .34, rc * .66), (-10, 0, 0), shade, bev=.04)
    clay.bar(S, c, t, (0, 0, 1), rc * 1.02, rc * .70, coat, bev=.05)


def webfoot(clay, part, x, y, w, l, h, tones, claw, web, toes=3, spread=27, turn=0):
    """a long foot whose toes stand apart: two members, a light pad at the end, a claw of two pieces, skin between them. x, y = the middle of the foot, w, l, h = its whole width,
    length and height (as in F.paw), turn = how far it points outwards"""
    light, coat, shade = tones
    R = K.turn((0, 0, turn))
    at = lambda p: R @ A(p, float) + (x, y, 0)                                                                  # noqa: E731
    add = lambda c, s, rot, tone, **k: clay.add(part, at(c), s, (rot[0], rot[1], rot[2] + turn), tone, **k)     # noqa: E731
    add((0, .16 * l, h * .60), (w * .33, l * .29, h * .42), (9, 0, 0), coat, bev=.06)
    add((0, -.05 * l, h * .80), (w * .37, l * .11, h * .26), (14, 0, 0), light, bev=.04)
    add((0, .43 * l, h * .42), (w * .25, l * .11, h * .40), (0, 0, 0), shade, bev=.05)
    ways = []
    for i in range(toes):
        t = i - (toes - 1) / 2
        g = math.radians(spread * t)
        d, q = A((math.sin(g), -math.cos(g), 0)), A((t * w * .29, -.04 * l, 0))
        p = lambda s, z: at(q + d * l * s + (0, 0, h * z))                                                      # noqa: E731, B023
        ways.append((q, d))
        clay.bar(part, p(-.04, .62), p(.27, .56), (0, 0, 1), w * .135, h * .36, coat, bev=.04)
        clay.bar(part, p(.22, .40), p(.46, .34), (0, 0, 1), w * .120, h * .32, coat, bev=.04)
        clay.bar(part, p(.16, .92), p(.31, .78), (0, 0, 1), w * .095, h * .12, light)
        clay.bar(part, p(.40, .40), p(.53, .38), (0, 0, 1), w * .150, h * .40, light, bev=.05)
        clay.lock(part, [p(.50, .46), p(.63, .56), p(.76, .10)], (0, 0, 1), w * .085, h * .24, (claw,), slim=(1, .62))
    for (q0, d0), (q1, d1) in zip(ways, ways[1:]):
        a, z = (q0 + q1) / 2, (q0 + d0 * l * .36 + q1 + d1 * l * .36) / 2
        clay.bar(part, at(a + (0, 0, h * .40)), at(z + (0, 0, h * .16)), (0, 0, 1), w * .21, .035, web)
