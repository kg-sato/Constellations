"""_hoofs: what the hoofed animals and the hoppers of version B have in common, all of it from few closed pieces. Places and sizes come from the carved builder of a creature, the
rest of it stands in its own file.
heads, face                the frames of head and jaw; the four head calls with the measures of a deer, a horse, a camel, an ox (FACES)
trunk, torso, muscles, ribs       hoops along the carved spine; shoulder, haunch and ribs that grow out of them
mane, flame, brush         hair that hangs down a neck, that stands on a ridge, a tail of hair
leg, horseleg              a leg whose shin turns about the knee and the stifle, one that turns about the knee and the hock; cloven, whole: their hooves
lamp, puffs                a round light in a ring, a cloud of soft blocks
arm, boxarm, jumper, webfoot       the foreleg, the arm of one that stands up, the folded hind leg and the foot of a hopper
branch, ringhorn, lance, leaf_ear    an antler or a horn along a line, one with rings of growth, a horn wound round itself, an ear in one piece
skin, Ground, lidlight     what the gear of the carved builders lies on; a line of light under the eye
band, hit, seat, place     a strap round whatever is there, where a line meets a part, hard pieces set on a head
teeth, pad                 rows of closed pegs, a soft cushion of fleece
nostrils, helmet           what the two war horses share: nose and mask
main                       K.main for creatures whose antlers or horns pull the middle of the head away from the face"""
import importlib.util
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame  # noqa: E402

# the carved ram and giraffe import a module of beasts/ that is called _blocks too, and get the kit instead: it lends them the two functions they want
_spec = importlib.util.spec_from_file_location("carved_blocks", os.path.join(K.ART, "beasts", "_blocks.py"))
_carved = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_carved)
K.block, K.tone = _carved.block, _carved.tone


def main(own):
    """own.FACE_AT = how far the pictures of the face look away from the middle of the part Head"""
    shots = K.shots
    K.shots = lambda pid, folder, looks, *a, **k: shots(pid, folder, [(*v, own.FACE_AT) if v[0] == "Head" and len(v) == 4 else v for v in looks], *a, **k)
    K.main(own)


# ------------------------------------------------------------------------------------------------ colour

def tint(c):
    """one colour -> the three tones of a block"""
    c = A(c, float).reshape(-1)[:3]
    return tuple(np.clip(c * 1.06 + 8, 0, 252)), tuple(c), tuple(c * (.76, .78, .85))


def fade(stops, t):
    """the three tones of a block out of a run of colours"""
    return tint(F.ramp(stops, float(np.clip(t, 0, 1))))


# ------------------------------------------------------------------------------------------------ the head

# sections as in K.HEADS: skull, jaw = (y, bottom, top, half width below, half width above, cut); cheek, lip = (y, (inside, outside), bottom, top, cut)
FACES = {
    "deer": dict(                                           # narrow, a straight nose, the jowl flat
        skull=[(.44, -.14, .50, .42, .32, .12), (.10, -.21, .59, .49, .37, .14), (-.34, -.21, .57, .47, .31, .12), (-.70, -.18, .43, .34, .19, .09), (-1.12, -.155, .29, .245, .135, .06),
               (-1.48, -.145, .195, .215, .120, .06), (-1.62, -.09, .15, .165, .10, .04)],
        cheek=[(-1.00, (.10, .245), -.155, .01, .05), (-.64, (.10, .43), -.23, .09, .07), (-.14, (.10, .58), -.40, .15, .11), (.18, (.10, .60), -.42, .15, .11), (.42, (.10, .47), -.30, .10, .08)],
        jaw=[(-.10, -.50, -.21, .33, .31, .08), (-.52, -.44, -.225, .28, .25, .07), (-1.05, -.375, -.20, .20, .185, .05), (-1.42, -.365, -.17, .17, .155, .05), (-1.54, -.32, -.20, .12, .11, .03)],
        lip=[(-1.585, (.02, .16), -.125, .0, .03), (-1.44, (.03, .245), -.150, .015, .05), (-1.04, (.08, .285), -.175, -.02, .05), (-.64, (.10, .385), -.225, -.07, .05), (-.42, (.10, .44), -.26, -.12, .04)]),
    "horse": dict(                                          # a long straight nose, a deep round jowl, wide nostrils
        skull=[(.44, -.18, .48, .40, .30, .12), (.10, -.26, .58, .47, .35, .14), (-.34, -.26, .57, .46, .30, .12), (-.74, -.23, .43, .35, .20, .09), (-1.16, -.20, .29, .265, .155, .07),
               (-1.50, -.215, .20, .275, .165, .08), (-1.66, -.17, .10, .22, .13, .05)],
        cheek=[(-.96, (.10, .275), -.21, .0, .05), (-.62, (.10, .44), -.32, .09, .08), (-.16, (.10, .585), -.54, .14, .14), (.16, (.10, .595), -.55, .14, .14), (.40, (.10, .47), -.38, .10, .10)],
        jaw=[(-.10, -.56, -.26, .32, .30, .08), (-.52, -.50, -.27, .27, .25, .07), (-1.05, -.43, -.245, .205, .19, .05), (-1.42, -.43, -.225, .195, .175, .05), (-1.55, -.37, -.25, .13, .12, .03)],
        lip=[(-1.70, (.02, .20), -.20, -.04, .04), (-1.48, (.03, .30), -.225, .0, .06), (-1.06, (.08, .305), -.225, -.05, .05), (-.66, (.10, .40), -.27, -.10, .05), (-.44, (.10, .45), -.32, -.15, .04)]),
    "camel": dict(                                          # a broad brow, a narrow waist before a heavy lip that hangs
        skull=[(.46, -.28, .46, .56, .46, .13), (.10, -.34, .58, .68, .52, .16), (-.34, -.32, .56, .64, .42, .14), (-.72, -.27, .40, .46, .27, .10), (-1.08, -.26, .22, .345, .21, .08),
               (-1.42, -.29, .15, .36, .24, .09), (-1.60, -.24, .06, .28, .18, .06)],
        cheek=[(-1.00, (.10, .36), -.27, -.02, .06), (-.66, (.10, .56), -.34, .10, .09), (-.20, (.10, .80), -.46, .16, .13), (.12, (.10, .84), -.47, .14, .13), (.42, (.10, .64), -.34, .08, .10)],
        jaw=[(-.10, -.64, -.26, .43, .43, .10), (-.50, -.60, -.30, .40, .39, .09), (-1.00, -.55, -.30, .31, .30, .07), (-1.34, -.58, -.29, .29, .28, .08), (-1.48, -.51, -.33, .20, .20, .04)],
        lip=[(-1.65, (.02, .27), -.34, -.04, .05), (-1.42, (.03, .40), -.35, .02, .08), (-1.04, (.10, .41), -.30, -.04, .06), (-.66, (.10, .53), -.34, -.10, .06), (-.42, (.10, .62), -.38, -.16, .05)]),
    "ox": dict(                                             # short, broad and deep, a wide flat muzzle
        skull=[(.44, -.34, .54, .58, .50, .13), (.08, -.40, .66, .67, .54, .16), (-.36, -.36, .62, .63, .46, .14), (-.72, -.30, .46, .49, .32, .10), (-1.04, -.28, .32, .43, .28, .09),
               (-1.34, -.30, .22, .47, .33, .11), (-1.54, -.24, .11, .37, .25, .08)],
        cheek=[(-.96, (.10, .45), -.29, .0, .06), (-.62, (.10, .58), -.38, .10, .09), (-.16, (.10, .77), -.50, .16, .12), (.16, (.10, .79), -.50, .14, .12), (.40, (.10, .62), -.36, .08, .10)],
        jaw=[(-.10, -.66, -.32, .46, .46, .10), (-.50, -.64, -.35, .44, .42, .09), (-1.00, -.60, -.36, .38, .38, .08), (-1.32, -.58, -.34, .36, .35, .09), (-1.47, -.51, -.38, .26, .26, .05)],
        lip=[(-1.57, (.02, .34), -.36, -.11, .06), (-1.34, (.03, .51), -.38, -.02, .10), (-1.00, (.10, .51), -.34, -.06, .07), (-.66, (.10, .59), -.38, -.13, .06), (-.42, (.10, .63), -.42, -.19, .05)]),
}


def heads(b, clay, place, k, tilt, hinge, gape):
    """tilt = how far the nose points down, hinge = the one of the jaw in the space of the head, gape = how far the jaw is open"""
    R = K.turn((tilt, 0, 0))
    J = R @ K.turn((gape, 0, 0))
    b.head = Frame(clay, "Head", place, R=R, k=k)
    b.jaw = Frame(clay, "Jaw", b.head.at(hinge) - J @ A(hinge, float) * k, R=J, k=k)


def face(f, j, kind, coat, light, gum, wide=1.0, high=1.0, long=1.0, lip=None, snout=None):
    """the four calls: skull with snout, cheeks, lips, jaw. kind = one of FACES or of K.HEADS; lip = the tone of the lips when they are not light, snout = the
    tone of the end of the snout"""
    row = FACES.get(kind) or K.HEADS[kind]
    k = dict(wide=wide, high=high, long=long)
    n = len(row["skull"]) - 1
    K.skull(f, [coat] * (n - 2) + [snout] * 2 if snout else coat, rows=row["skull"], **k)
    K.cheeks(f, coat, rows=row["cheek"], **k)
    K.lips(f, lip or light, rows=[(y, (a + .022, c), *z) for y, (a, c), *z in row["lip"]], gum=gum, **k)        # its inner side stands clear of the one of the cheek: in one plane the two colours flicker
    K.jaw(j, coat, rows=row["jaw"], **k)


def leaf_ear(f, a, z, up, wide, tones, inner, thick=.055, part="EarL", twin=True):
    """an ear in one piece that is broadest in its middle, with its dark inside; a, z = root and tip in the space of the head, up = where it opens"""
    a, z = A(a, float), A(z, float)
    n = f.R @ X.unit(up)
    at = lambda t: f.at(a + (z - a) * t)                                                                        # noqa: E731
    f.clay.tube(part, [at(t) for t in (-.08, .16, .46, .80, 1)], [(wide * f.k * q, thick * f.k * (1.2 - .5 * q)) for q in (.50, .84, 1, .60, .14)], n, list(tones), twin=twin)
    f.clay.tube(part, [at(t) + n * thick * f.k * .62 for t in (.10, .44, .80)], [(wide * f.k * q, thick * f.k * .42) for q in (.52, .66, .20)], n, inner, twin=twin)


# ------------------------------------------------------------------------------------------------ the trunk

def trunk(clay, spine, wide, ys, tones, part="Body", k=.97, lean=None):
    """hoops at the places ys on the carved spine, as wide and high as the carved body there (wide = half width, up, down); they melt into one piece. tones = from the back round
    to the belly, or fn(y); lean = fn(y), degrees that a hoop leans more than the spine. -> at(y) = (height of the middle, half width, up, down)"""
    q = sorted((p[1], p[2], *(w if len(w) == 3 else (*w, w[1]))) for p, w in zip(spine, wide))
    at = lambda y: [float(np.interp(y, [p[0] for p in q], [p[i] for p in q])) for i in range(1, 5)]             # noqa: E731
    for i, y in enumerate(ys):
        z, rx, up, down = at(y)
        long = .56 * (ys[min(i + 1, len(ys) - 1)] - ys[max(i - 1, 0)]) / (2 if 0 < i < len(ys) - 1 else 1)
        clay.ring(part, (0, y, z + (up - down) / 2 * k), rx * k, (up + down) / 2 * k, long, tones(y) if callable(tones) else tones,
                  math.degrees(math.atan2(at(y + .1)[0] - at(y - .1)[0], .2)) + (lean(y) if lean else 0))
    return at


def muscles(clay, shoulder, haunch, tones, s=1.0, part="Body"):
    """the shoulder that leans back to the withers and the haunch that falls from the hip bone to the buttock, thin at both ends. shoulder, haunch = their middles on the L side"""
    x, y, z = shoulder
    o = lambda dx, dy, dz: A((x * dx, y + dy * s, z + dz * s))                                                  # noqa: E731
    clay.tube(part, [o(.46, .60, .86), o(.84, .34, .48), o(1.04, -.10, -.10), o(1.0, -.36, -.80)], [(.16 * s, .05 * s), (.42 * s, .17 * s), (.46 * s, .19 * s), (.20 * s, .06 * s)], (1, 0, .3), tones[0], twin=True)
    x, y, z = haunch
    clay.tube(part, [o(.52, -.86, .56), o(.78, -.20, .52), o(.86, .46, .22), o(.80, .74, -.62)], [(.12 * s, .05 * s), (.32 * s, .16 * s), (.40 * s, .20 * s), (.18 * s, .07 * s)], (1, .3, .5), tones[1], twin=True)


def ribs(clay, at, ys, tone, lean=.42, part="Body", wide=.13, high=.10):
    """ribs under the skin: slim closed pieces that follow the flank and lean back, thin at both ends; at = what trunk() gave"""
    for y in ys:
        z, _, up, down = at(y)
        ts = np.linspace(0, 1, 7)                           # places enough to follow the corners of the hoops
        line = [hit(clay, part, (0, y + lean * t, z + np.interp(t, (0, 1), (.60 * up, -.72 * down))), (1, 0, .6 - 1.2 * t)) + A((high * .45, 0, 0)) for t in ts]
        clay.tube(part, line, [(wide * q, high * q) for q in (.35, .85, 1, 1, 1, .85, .35)], (1, 0, .1), tone, twin=True)


# ------------------------------------------------------------------------------------------------ hair

def mane(clay, part, rounds, stops, thick=.07, curl=((.36, .0, .40), (.12, .10, .34), (.02, .20, .30))):
    """long hair that hangs down a neck. rounds from the lowest to the highest: (middle, half width, half depth, the way it falls, how many locks, how long, how wide);
    stops = its one colour as it runs from the highest round (0) to the tips of the lowest (1). Under it lies one closed piece of nearly the same colour"""
    n = len(rounds)
    under = [A(r[0], float) for r in rounds]
    end = under[0] + X.unit(rounds[0][3]) * rounds[0][5] * .45
    clay.tube(part, [end, *under, under[-1] - X.unit(rounds[-1][3]) * .25], [(rounds[0][1] * .62, rounds[0][2] * .62), *((r[1] * .80, r[2] * .80) for r in rounds), (rounds[-1][1] * .74, rounds[-1][2] * .74)], (0, 1, .2),
              [fade(stops, 1 - i / (n + 1)) for i in range(n + 1)])
    for i, (c, rx, ry, way, many, long, wide) in enumerate(rounds):
        t = 1 - (i + 1) / n
        locks = [[fade(stops, t + (.02, .12, .26)[j] + e) for j in range(3)] for e in (0, .05)]
        clay.strands(part, c, rx, ry, np.arange(many) * 360 / many + 180 / many * (i % 2), long, wide, locks, back=way, thick=thick, curl=curl)


def along(line, t):
    """the place at the share t of a line, and its direction there"""
    line = A(line, float)
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    at = lambda q: A([np.interp(q * way[-1], way, line[:, i]) for i in range(3)])                               # noqa: E731
    return at(t), X.unit(at(min(1, t + .03)) - at(max(0, t - .03)))


def flame(clay, part, line, ways, n, long, wide, stops, sides=(-1, 0, 1), thick=.07, spread=.30, sit=.12, bed=None):
    """hair that stands on a ridge and streams back like a flame: line = the ridge, ways = where it streams to at its start and at its end, long = its length there,
    bed = (half width, half height) of the closed piece under it"""
    if bed:
        clay.tube(part, [along(line, t)[0] for t in (0, .3, .7, 1)], [(bed[0] * q, bed[1] * q) for q in (.6, 1, 1, .6)], (0, 0, 1), fade(stops, .12))
    for i in range(n):
        t = i / (n - 1)
        p, d = along(line, t)
        w = X.unit(A(ways[0], float) * (1 - t) + A(ways[1], float) * t)
        up = X.unit(np.cross((1.0, 0, 0), d))
        up = up if up[2] > 0 else -up
        for j, s in enumerate(sides):
            q = [p + A((s * sit, 0, 0)) + d * .08 * s]
            far = (long[0] * (1 - t) + long[1] * t) * (1 + .16 * math.sin(i * 2.3 + j * 1.7)) * (1 if s == 0 else .84)
            for lift, side, share in ((.62, .8, .38), (.12, .5, .34), (-.10, -.1, .28)):
                q.append(q[-1] + X.unit(w + up * lift + A((s * spread * side, 0, 0))) * far * share)
            e = .05 * ((i + j) % 2)
            clay.lock(part, q, A((s * 1.4, 0, 0)) + up * .6 if s else (1, 0, .06 * (i * 2 % 5 - 2)), wide, thick, [fade(stops, .10 + e), fade(stops, .45 + e), fade(stops, .85)], slim=(1, .84, .50))


def brush(clay, part, line, radii, long, locks, wide=.18, n=7, rounds=3, curl=((.42, 0, .40), (.06, .03, .34), (-.10, .02, .26)), thick=.055):
    """a tail of hair: one closed piece along the line and rounds of broad locks that flow to its end; radii = half widths along the line; locks = tones as strands takes them, or a run
    of colours from the root of the tail to its end"""
    line, run = A(line, float), np.isscalar(locks[0][0]) and locks
    if run:
        locks = [[fade(run, .15)]]
    clay.tube(part, line, [(r, r * .92) for r in radii], (0, 0, 1) if abs(X.unit(line[-1] - line[0])[2]) < .8 else (0, 1, 0), locks[0][0])
    for i in range(rounds):
        k = i * (len(line) - 1.5) / max(rounds - 1, 1)
        m = min(int(k), len(line) - 2)
        r = radii[m] * (1 - k + m) + radii[m + 1] * (k - m)
        if run:
            t = .75 * i / max(rounds - 1, 1)
            locks = [[fade(run, t + e + q) for q in (0, .10, .25)] for e in (0, .06)]
        way = line[m + 1] - line[m]
        clay.strands(part, line[m] + way * (k - m), r, r, np.arange(n) * 360 / n + 26 * (i % 2), long, wide, locks, back=way, thick=thick, curl=curl)


# ------------------------------------------------------------------------------------------------ legs

def cloven(clay, part, x, y, w, l, h, tone, z=0):
    """a cloven hoof: two closed toes that lean back. x, y = its middle, w, l, h = whole width, length and height (as in _s8_hoof), z = how high it is lifted"""
    for s in (1, -1):
        clay.tube(part, [(x + s * w * .27, y, z), (x + s * w * .26, y + .02 * l, z + h * .45), (x + s * w * .22, y + .12 * l, z + h)], [(w * .235, l * .50), (w * .225, l * .45), (w * .17, l * .31)], (0, -1, 0), tone, cut=.40)


def whole(clay, part, x, y, w, l, h, tone):
    """the round hoof of a horse. w, l = half its width and length, h = its height (as in _horse)"""
    clay.tube(part, [(x, y, 0), (x, y + .03 * l, h * .45), (x, y + .16 * l, h)], [(w, l), (w * .92, l * .90), (w * .70, l * .62)], (0, -1, 0), tone, cut=.62)


def limb(clay, part, line, out, tones, muscle=None, light=None):
    """a stretch of a leg in one closed piece with its muscle on it: line = (place, half depth, half width), out = away from the body"""
    clay.tube(part, [p for p, _, _ in line], [(d, w) for _, d, w in line], out, tones, cut=.36)
    if muscle:
        clay.tube(part, [p for p, _, _ in muscle], [(d, w) for _, d, w in muscle], out, light, cut=.36)


def leg(clay, tag, hip, knee, hock, foot, r, tones, sock, horn, size):
    """a leg whose Shin<tag> turns about the knee in front and the stifle behind; places and r = ((half width, depth at the hip), at the knee, at the hock) as F.limb has them.
    tones = (light, coat), sock = (its light, its colour) of the lower end, horn = the hoof, size = its w, l, h; size None = no hoof, the creature gets its own foot.
    In front `hock` is the fetlock, behind the fetlock is set over the hoof"""
    light, coat = tones
    (a, d), rk, rc = r
    L, S, h, k, c = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, knee, hock))
    x, (w, l, t), z0 = 1 if tag[1] == "L" else -1, size or (1.3 * rc, 1.3 * rc, .34), foot[2] if len(foot) > 2 else 0
    out, top = A((x, 0, 0)), A((foot[0], foot[1] + .12 * l, z0 + t * .86))
    o = lambda dx, dy, dz: A((dx * x, dy, dz))                                                                  # noqa: E731
    e = X.unit(c - k)
    if tag[0] == "F":
        limb(clay, L, [(h + o(-.12 * a, .26 * d, .74 * d), .26 * d, .16 * a), (h + o(0, .08 * d, .24 * d), .52 * d, .46 * a), (h * .5 + k * .5, .43 * d, .46 * a), (k + (0, 0, .16), .84 * rk, .78 * rk), (k - (0, 0, .20), .62 * rk, .56 * rk)],
             out, coat, [(h + o(.30 * a, .10 * d, .50 * d), .10 * d, .05 * a), (h + o(.44 * a, .0, .0), .32 * d, .17 * a), (h * .42 + k * .58 + o(.50 * rk, -.02, 0), .26 * d, .14 * a), (k + o(.52 * rk, 0, .20), .09 * d, .05 * a)], light)
        limb(clay, S, [(k + (0, 0, .24), .56 * rk, .52 * rk), (k + (0, .0, .08), .74 * rk, .70 * rk), (k + e * .12, .82 * rk, .78 * rk), (k + e * .36, .72 * rk, .66 * rk), (k * .40 + c * .60, .78 * rc, .72 * rc), (c, 1.0 * rc, .94 * rc),
                       (c * .5 + top * .5, .82 * rc, .82 * rc), (top, l * .34, w * .43)], out, [coat, coat, coat, coat, sock[1], sock[0], sock[1]])
    else:
        limb(clay, L, [(h + o(-.04, .22 * d, .54 * d), .30 * d, .20 * a), (h + o(.02, .06 * d, .06 * d), .62 * d, .54 * a), (h * .56 + k * .44, .50 * d, .52 * a), (k + (0, .02, .12), .88 * rk, .80 * rk), (k - e * -.16, .62 * rk, .56 * rk)],
             out, coat, [(h + o(.34 * a, .06 * d, .46 * d), .14 * d, .05 * a), (h + o(.52 * a, .06 * d, .0), .42 * d, .24 * a), (h * .42 + k * .58 + o(.56 * rk, .06, .04), .30 * d, .20 * a), (k + o(.54 * rk, .06, .16), .10 * d, .05 * a)], light)
        clay.tube(L, [h + o(.30 * a, -.36 * d, .60 * d), h + o(.50 * a, -.60 * d, .20 * d), h * .62 + k * .38 + o(.52 * a, -.58 * d, 0), k + o(.62 * rk, -.62 * rk, .10)], [(.05 * d, .03), (.09 * d, .09), (.09 * d, .09), (.05 * d, .03)], out, light)       # the line of the haunch
        fet = A((foot[0], foot[1] + .24 * l, z0 + t + .42))
        limb(clay, S, [(k - e * .20, .60 * rk, .54 * rk), (k + e * .10, .86 * rk, .76 * rk), (k * .44 + c * .56, .98 * rc, .84 * rc), (c + (0, .02, .02), 1.10 * rc, .92 * rc), (c * .5 + fet * .5, .78 * rc, .74 * rc),
                       (fet, 1.0 * rc, .94 * rc), (top, l * .34, w * .43)], out, [coat, coat, coat, sock[1], sock[1], sock[0]])
        clay.tube(S, [k * .62 + c * .38 + (0, .66 * rk, .06), k * .2 + c * .8 + (0, .80 * rc, .10), c + (0, .98 * rc, .26 * rc), c + (0, .80 * rc, -.5 * rc)], [(.10 * rk, .10 * rk), (.24 * rc, .26 * rc), (.36 * rc, .40 * rc), (.12 * rc, .16 * rc)], out, coat)
    if size:
        cloven(clay, S, foot[0], foot[1], w, l, t, horn, z0)


def horseleg(clay, tag, hip, mid, joint, foot, r, tones, sock, horn, size, hair=None):
    """a leg whose Shin<tag> turns about the knee in front and about the hock behind, as _horse.leg has it: mid = elbow or stifle. hair = (locks, how long, how wide): the long hair
    that falls from the fetlock over the hoof"""
    light, coat = tones
    (a, d), rk, rc = r
    L, S, h, m, k = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, mid, joint))
    x, (w, l, t), (fx, fy) = 1 if tag[1] == "L" else -1, size, foot
    out, top, fet = A((x, 0, 0)), A((fx, fy + .12 * l, t * .86)), A((fx, fy + .24, t + .34))
    o = lambda dx, dy, dz: A((dx * x, dy, dz))                                                                  # noqa: E731
    if tag[0] == "F":
        limb(clay, L, [(h + o(-.12 * a, .30 * d, .74 * d), .26 * d, .18 * a), (h + o(0, .08 * d, .22 * d), .56 * d, .52 * a), (m, 1.42 * rk, 1.16 * rk), (m * .45 + k * .55, 1.06 * rk, .94 * rk), (k + (0, 0, .10), .92 * rk, .86 * rk), (k - (0, 0, .16), .66 * rk, .60 * rk)],
             out, coat, [(h + o(.34 * a, .10 * d, .46 * d), .10 * d, .05 * a), (h + o(.50 * a, .0, .0), .34 * d, .18 * a), (m + o(.92 * rk, -.04, -.06), .26 * d, .14 * a), (m * .4 + k * .6 + o(.72 * rk, -.04, 0), .08 * d, .05 * a)], light)
        line = [(k + (0, .02, .18), .58 * rk, .52 * rk), (k + (0, .0, .06), .84 * rk, .78 * rk), (k + (0, -.02, -.10), .94 * rk, .88 * rk), (k - (0, 0, .28), .80 * rk, .74 * rk)]
    else:
        e = X.unit(k - m)
        limb(clay, L, [(h + o(-.04, .22 * d, .54 * d), .30 * d, .22 * a), (h + o(.02, .06 * d, .06 * d), .66 * d, .58 * a), (m + (0, .06, .06), 1.60 * rk, 1.26 * rk), (m * .5 + k * .5, 1.12 * rk, .98 * rk), (k - e * .10, .86 * rk, .80 * rk), (k + e * .10, .62 * rk, .56 * rk)],
             out, coat, [(h + o(.36 * a, .06 * d, .46 * d), .14 * d, .05 * a), (h + o(.56 * a, .06 * d, .0), .44 * d, .24 * a), (m + o(1.0 * rk, .10, .10), .30 * d, .15 * a), (m * .6 + k * .4 + o(.84 * rk, .04, 0), .09 * d, .05 * a)], light)
        line = [(k - e * .20, .60 * rk, .54 * rk), (k + (0, .04, .02), 1.04 * rk, .88 * rk), (k + (0, -.02, -.24), .80 * rk, .74 * rk)]
        clay.tube(S, [k * .8 + m * .2 + (0, .86 * rk, .10), k + (0, .98 * rk, .16), k + (0, .80 * rk, -.22)], [(.14 * rk, .16 * rk), (.36 * rk, .36 * rk), (.12 * rk, .14 * rk)], out, coat)
    limb(clay, S, [*line, (k * .35 + fet * .65, 1.02 * rc, .94 * rc), (fet, 1.36 * rc, 1.22 * rc), (fet * .45 + top * .55, 1.12 * rc, 1.12 * rc), (top, l * .68, w * .76)], out, [coat] * len(line) + [sock[1], sock[0], sock[1]])
    if hair:
        clay.strands(S, fet + (0, .06, .04), 1.10 * rc, 1.20 * rc, range(-120, 121, 40), hair[1], hair[2], hair[0], back=(0, .16, -1), thick=.06, curl=((.50, 0, .42), (.20, .04, .34), (.10, .06, .26)), slim=(1, 1.05, .74))
    whole(clay, S, fx, fy, w, l, t, horn)


# ------------------------------------------------------------------------------------------------ hoppers

def arm(clay, tag, hip, elbow, wrist, r, tones):
    """the foreleg of a hopper: a round shoulder and an upper arm that stands out sideways, a strong forearm. The hand is not in it"""
    light, coat = tones
    (a, d), re, rw = r
    L, S, h, e, w = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, elbow, wrist))
    x = 1 if tag[-1] == "L" else -1
    up, side, v, z = A((x, 0, .9)), A((x, -.15, .25)), X.unit(e - h), X.unit(w - e)
    limb(clay, L, [(h - v * d * .80, .44 * d, .40 * a), (h - v * d * .16, .96 * d, .92 * a), (h * .5 + e * .5, .84 * d, .82 * a), (e, .96 * re, .90 * re), (e + v * re * .55, .56 * re, .52 * re)], up, coat,
         [(h - v * d * .30 + up * a * .60, .16 * d, .06 * a), (h * .8 + e * .2 + up * a * .58, .52 * d, .22 * a), (h * .35 + e * .65 + up * a * .50, .44 * d, .20 * a), (e + up * re * .52, .14 * d, .06 * a)], light)
    limb(clay, S, [(e - z * re * .70, .56 * re, .52 * re), (e + z * .02, .98 * re, .90 * re), (e * .6 + w * .4, 1.0 * re, .88 * re), (w - z * .06, 1.06 * rw, 1.0 * rw), (w + z * rw * .7, 1.0 * rw, .86 * rw)], side, coat)


def jumper(clay, tag, hip, knee, hock, foot, r, tones, bands=None):
    """the folded hind leg of a hopper: a huge thigh that points forward and up, the shin back down to the heel, the long bone of the foot. foot = (x, y, height) where its toes begin,
    bands = the tone of dark stripes across thigh and shin"""
    light, coat = tones
    (a, d), rk, rc = r
    L, S, h, k, c, t = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (hip, knee, hock, foot))
    x = 1 if tag[-1] == "L" else -1
    up, side, v, z = A((.5 * x, 0, 1)), A((x, 0, .15)), X.unit(k - h), X.unit(c - k)

    def striped(part, stops, u, share):
        """the closed piece of a limb with dark stretches at the shares `share` of its line"""
        long = np.linalg.norm(stops[-1][0] - stops[0][0])
        own = [np.linalg.norm(p - stops[0][0]) / long for p, _, _ in stops]
        at = lambda q: (A([np.interp(q, own, [p[i] for p, _, _ in stops]) for i in range(3)]), np.interp(q, own, [m for _, m, _ in stops]), np.interp(q, own, [m for _, _, m in stops]))        # noqa: E731
        ts = sorted({*own, *(s + e for s in share for e in (-.045, .045))} if bands else own)
        limb(clay, part, [at(q) for q in ts], u, [bands if bands and any(abs((p + q) / 2 - s) < .05 for s in share) else coat for p, q in zip(ts, ts[1:])])
    striped(L, [(h - v * d * .95, .40 * d, .36 * a), (h - v * d * .25, 1.06 * d, .96 * a), (h * .62 + k * .38, 1.02 * d, .96 * a), (k - v * .20, 1.02 * rk, .98 * rk), (k + v * rk * .50, .66 * rk, .62 * rk)], up, (.42, .60, .78))
    striped(S, [(k - z * rk * .70, .58 * rk, .54 * rk), (k + z * .04, 1.0 * rk, .90 * rk), (k * .5 + c * .5, .92 * rk, .78 * rk), (c, 1.16 * rc, 1.06 * rc), (c + z * rc * .7, .70 * rc, .64 * rc)], side, (.34, .54))
    limb(clay, S, [(c + (0, 1.1 * rc, .02), .70 * rc, .56 * rc), (c + (0, .4 * rc, 0), 1.06 * rc, .92 * rc), (c * .4 + t * .6, 1.06 * rc, .72 * rc), (t, 1.10 * rc, .62 * rc)], (0, .2, 1), coat)


def webfoot(clay, part, x, y, w, l, h, tones, claw, web=None, toes=3, spread=27, turn=0, claws=1.0):
    """a long foot whose toes stand apart, each in one closed piece with a broad end and a claw. x, y = the middle of the foot, w, l, h = its whole width, length and height (as in
    F.paw), turn = how far it points outwards, web = the tone of the skin between them, claws = how large they are"""
    light, coat = tones
    R = K.turn((0, 0, turn))
    at = lambda p: R @ A(p, float) + (x, y, 0)                                                                  # noqa: E731
    clay.tube(part, [at((0, .52 * l, h * .40)), at((0, .34 * l, h * .52)), at((0, .06 * l, h * .60)), at((0, -.16 * l, h * .46))], [(w * .20, h * .30), (w * .29, h * .50), (w * .37, h * .54), (w * .36, h * .34)], (0, 0, 1), coat)
    ways = []
    for i in range(toes):
        t = i - (toes - 1) / 2
        g = math.radians(spread * t)
        d, q = A((math.sin(g), -math.cos(g), 0)), A((t * w * .29, -.04 * l, 0))
        p = lambda s, z: at(q + d * l * s + (0, 0, h * z))                                                      # noqa: E731, B023
        ways.append((q, d))
        clay.tube(part, [p(-.08, .70), p(.14, .66), p(.34, .42), p(.46, .40), p(.54, .34)], [(w * .11, h * .24), (w * .135, h * .36), (w * .125, h * .34), (w * .160, h * .39), (w * .110, h * .26)], (0, 0, 1), [coat, coat, coat, light])
        clay.lock(part, [p(.49, .46), p(.49 + .14 * claws, .54), p(.49 + .27 * claws, .08)], (0, 0, 1), w * .090 * claws ** .5, h * .28, (claw,), slim=(1, .70))
    for (q0, d0), (q1, d1) in zip(ways, ways[1:]) if web else ():
        a, z = (q0 + q1) / 2, (q0 + d0 * l * .36 + q1 + d1 * l * .36) / 2
        clay.bar(part, at(a + (0, 0, h * .40)), at(z + (0, 0, h * .16)), (0, 0, 1), w * .21, .04, web)


# ------------------------------------------------------------------------------------------------ horns

def branch(clay, part, line, r, tone, slim=(1, .82, .62, .40), up=(0, 1, 0), twin=True, m=None, cut=.34):
    """a horn, a beam or a tine in one closed piece along a line that is rounded to m stretches: r = half its thickness at the root, slim = against it on the way to the tip,
    tone(t) = its tones at the share t"""
    n = m or len(line) - 1
    line = F.curve([A(p, float) for p in line], n) if len(line) > 2 or m else A(line, float)
    w = [r * float(np.interp(i / n, np.linspace(0, 1, len(slim)), slim)) for i in range(n + 1)]
    clay.tube(part, list(line), [(q, q) for q in w], up, [tone((i + .5) / n) for i in range(n)], cut=cut, twin=twin)
    return line, w


def ringhorn(clay, part, path, r, n, stops, taper=.78, step=.76, twin=True):
    """a horn with rings of growth in one closed piece: each ring is broad at its foot and narrow where the next one begins"""
    way = F.curve([A(p, float) for p in path], n)
    line, size, tones = [], [], []
    for i, (p, q) in enumerate(zip(way, way[1:])):
        w = r * (1 - taper * ((i + .4) / n) ** 1.25)
        line += [p, p + (q - p) * .92]
        size += [(w, w), (w * step, w * step)]
        tones += [fade(stops, .06 + .88 * i / (n - 1))] * 2
    clay.tube(part, line, size, (0, 1, 0), tones[:-1], twin=twin)


def lance(clay, part, root, way, long, r, tone, n=18, twist=38, slim=.94, glow=None):
    """a horn wound round itself: one closed piece whose square section turns on its way to the tip. glow = a part that gets the thread of light along one of its edges"""
    root, d = A(root, float), X.unit(way)
    s = X.unit(np.cross(d, (1.0, 0, 0)))
    u = np.cross(s, d)
    ring = lambda t, k=1.0: [root + d * long * t + (s * math.cos(g) + u * math.sin(g)) * r * k * (1 - slim * t ** 1.1) for g in math.radians(twist * n * t) + np.arange(4) * math.pi / 2]      # noqa: E731
    ts = np.linspace(0, 1, n + 1)
    clay.form(part, [ring(t) for t in ts], [tone(t) for t in (ts[1:] + ts[:-1]) / 2])
    if glow:
        for a, z in zip(ts[1:-2], ts[2:-1]):
            p, q = ring(a, 1.02)[0], ring(z, 1.02)[0]
            clay.bar(glow, p, q, p - root - d * ((p - root) @ d), .040 * (1.2 - a), .040 * (1.2 - a), tone(1), cut=(-.05, 1.05))


# ------------------------------------------------------------------------------------------------ for its things

def hit(clay, part, p, way):
    """clay.hit in one go: where a line that comes from outside against `way` through p meets a part"""
    w, p = X.unit(way), A(p, float)
    pts = p + np.arange(6, -6, -.01)[:, None] * w
    got = clay.covered(pts, part)
    for m in clay.all:
        if m["part"] == part:
            got |= (np.abs((pts - m["c"]) @ m["R"]) < m["h"]).all(1)
    return pts[got.argmax()] if got.any() else p


def band(clay, parts, o, way, wide, cols, thick=.07, rim=.05, near=2.6, lean=False):
    """a strap round what is there: the outline of the closed pieces and the blocks of `parts` where a flat cut at o across `way` meets them, hair not counted.
    cols = (body, rim, its light) -> the strap, at(direction) = (a place on it, the way out)"""
    w = X.unit(way)
    x = X.unit(np.cross(w, (1.0, 0, 0) if abs(w[0]) < .8 else (0, 1.0, 0)))
    y, o, pts = np.cross(w, x), A(o, float), []
    clay.melt()
    for m in clay.all:
        if m["part"] in parts and m["h"].min() > .062:
            g = np.linspace(-1, 1, 7)
            k = A([(a, b, c)[i:] + (a, b, c)[:i] for a in g for b in (-1, 1) for c in (-1, 1) for i in range(3)], float) * m["h"]
            pts.append(k @ m["R"].T + m["c"])
    for m in clay.forms:
        if m["part"] in parts and m["solid"] and min(np.ptp(r @ np.linalg.svd(r - r.mean(0))[2][:2].T, axis=0).min() for r in m["rings"][1:-1] or m["rings"]) > .16:
            pts += [a * (1 - t) + z * t for a, z in zip(m["rings"], m["rings"][1:]) for t in np.linspace(0, 1, 13)]
    q = np.vstack(pts) - o
    q = q[(np.abs(q @ w) < wide / 2 + .06) & (np.linalg.norm(q, axis=1) < near)] @ np.stack([x, y], 1)
    q = sorted({tuple(p) for p in np.round(q, 3)})

    def chain(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    ring = A(chain(q) + chain(q[::-1]))
    c = (ring.min(0) + ring.max(0)) / 2
    keep = [ring[0]]                                        # corners that lie close together become one
    for p in ring[1:]:
        if min(np.linalg.norm(p - keep[-1]), np.linalg.norm(p - keep[0]) + .05) > .16 * np.ptp(ring, axis=0).mean():
            keep.append(p)
    ring = A(keep)
    out = (ring - c) / np.linalg.norm(ring - c, axis=1)[:, None]
    row = lambda t, g: [o + x * p[0] + y * p[1] + w * t * wide / 2 for p in ring + out * g]                      # noqa: E731
    e = 1 - 2 * rim / wide * 1.4
    prof = ((-1, -.05), (-1, thick), (1, thick), (1, -.05)) if lean else ((-1, -.05), (-1, thick + rim), (-e, thick + rim), (-e, thick), (e, thick), (e, thick + rim), (1, thick + rim), (1, -.05))
    tone = [cols[1], cols[0], cols[1], cols[1]] if lean else [cols[1], cols[2], cols[1], cols[0], cols[1], cols[2], cols[1], cols[1]]

    def at(d):
        d = A(d, float)
        g = A((d @ x, d @ y))
        g = g / np.linalg.norm(g)
        far = min((n @ (p - c)) / (n @ g) for p, q in zip(ring, np.roll(ring, -1, 0)) for n in [A((q[1] - p[1], p[0] - q[0]))] if n @ g > 1e-6)
        return o + x * (c + g * far)[0] + y * (c + g * far)[1] + (x * g[0] + y * g[1]) * thick, x * g[0] + y * g[1]
    return X.rings([row(t, g) for t, g in prof], tone, loop=True), at


def seat(f, *shapes, lift=0.0):
    """hard shapes made in the space of a head, set on it; lift = how far they are raised off it"""
    return [((A(s[0], float) + (0, 0, lift)) @ f.R.T * f.k + f.o, s[1]) for s in shapes]


def place(s, f, lift=(0, 0, 0)):
    """a finished piece of gear made in the space of a head"""
    return F.Skin([((np.asarray(q) + lift) @ f.R.T * f.k + f.o).view(X.Kept) for q in s.q], list(s.c))


# ------------------------------------------------------------------------------------------------ what the two horses share

def nostrils(clay, f, tone, pit, y=-1.62):
    """wide nostrils of a horse: a rim that swells out of the nose, the dark hole in it"""
    clay.tube("Head", [f.at(p) for p in ((.115, y + .22, .12), (.165, y + .06, .06), (.170, y - .04, -.05))], [(.06, .04), (.12, .09), (.09, .05)], f.R @ A((.6, -.6, .3)), tone, twin=True)
    f.add((.216, y - .083, .010), (.042, .035, .055), (0, 16, 38), pit, twin=True, bev=0)


def helmet(b, f, gold, lift=.10):
    """the mask of a war horse: a plate down the nose, two wings that sweep over the brows"""
    plate = F.hull([(.10, -.02, .66), (.30, -.20, .60), (.34, -.52, .47), (.17, -.66, .46), (.14, -1.24, .33), (0, -1.46, .22), (.22, -1.05, .20), (.10, -.1, .40)], True)
    wing = F.both(F.hull([(.26, -.22, .62), (.24, -.78, .44), (.56, -.42, .52), (.84, .20, .94), (.44, .06, .60), (.50, -.38, .42), (.24, -.70, .37)]))
    b.solid("Head", seat(f, plate, *wing, lift=lift), gold)


# ------------------------------------------------------------------------------------------------ for the gear of the carved builders, which wants a skin to lie on

def lidlight(e, s, tone=((255, 255, 255),) * 3):
    """a thin line of light on the lower lid: for heads whose glow part would be empty now that the eyes have their own"""
    e.bar(A((-.18, -.088, -.170)) * s, A((.18, -.088, -.125)) * s, (0, -1, 0), .015 * s, .022 * s, tone, part="HeadGlow")


def skin(clay, *parts):
    """the closed pieces and blocks of some parts as one skin, for straps, saddles and girths of _gear"""
    clay.melt()
    q = [p for m in clay.forms if m["part"] in parts and m["solid"] for p, _, _ in clay.sides(m)[0]] + [p for m in clay.all if m["part"] in parts for p, _, _ in clay.polys(m)]
    return F.Skin(q, [A((0, 0, 0), float)] * len(q))


class Ground:
    """what _s12_zodiac.Ground is, on closed pieces that lie one in the other: a ray that starts inside meets the outermost wall, one from outside the first"""
    def __init__(self, clay, *parts):
        self.clay, self.parts = clay, parts

    def _far(self, p, w):
        pts = p + np.arange(0, 7, .008)[:, None] * w
        got = np.zeros(len(pts), bool)
        for n in self.parts:
            got |= self.clay.covered(pts, n)
        for m in self.clay.all:
            if m["part"] in self.parts:
                got |= (np.abs((pts - m["c"]) @ m["R"]) < m["h"]).all(1)
        i = np.flatnonzero(got)
        return None if not len(i) else pts[i[-1]] if got[0] else pts[i[0]]

    def hit(self, start, way):
        p, w = A(start, float), X.unit(way)
        q = self._far(p, w)
        if q is None:
            return None
        s = X.unit(np.cross(w, (.3, .5, .81)))
        u = np.cross(w, s)
        a, c = (self._far(p + v * .07, w) for v in (s, u))
        if a is None or c is None:
            return q, -w
        n = np.cross(a - q, c - q)
        n = X.unit(n) if np.linalg.norm(n) > 1e-9 else -w
        inside = self.clay.covered(p[None], self.parts[0])[0]
        return q, n if (n @ w > 0) == bool(inside) else -n


def teeth(clay, q, places, z, w, part, tone, slim=.80):
    """closed pegs in a row on both sides: q = the frame of head or jaw, places = (x, y, how long; less than 0 = they stand up), z = where they are rooted"""
    for x, y, long in places:
        clay.lock(part, [q.at((x, y, z)), q.at((x, y, z - long * .5)), q.at((x, y, z - long))], (0, -1, 0), w, w, (tone,), slim=(1, slim), twin=True)


def pad(clay, part, p, out, size, tone, along=(0, 1, 0), bev=.34, twin=True, sink=.45):
    """a soft square cushion that lies on a surface: a block of fleece, a scale. size = half its width across `along`, half its length, half its thickness"""
    o = X.unit(out)
    y = X.unit(A(along, float) - o * (A(along, float) @ o))
    clay.add(part, A(p, float) + o * size[2] * (1 - 2 * sink), size, tone=tone, twin=twin, bev=bev * min(size), R=np.stack([np.cross(y, o), y, o], 1))


FACES["ram"] = dict(                                        # the bent nose of a ram
    skull=[(.44, -.16, .48, .43, .34, .12), (.10, -.24, .60, .53, .41, .14), (-.34, -.26, .63, .51, .35, .13), (-.72, -.25, .58, .39, .25, .11), (-1.08, -.24, .46, .305, .20, .09), (-1.36, -.23, .28, .29, .19, .08), (-1.48, -.16, .15, .22, .14, .05)],
    cheek=FACES["deer"]["cheek"], jaw=[(y * .92, z0 - .05, z1 - .05, *w) for y, z0, z1, *w in FACES["deer"]["jaw"]], lip=[(y * .92, (a, c * 1.12), z0 - .05, z1 - .03, k) for y, (a, c), z0, z1, k in FACES["deer"]["lip"]])


FACES["hare"] = dict(                                       # a short wedge with full cheeks, the lip split over chisel teeth
    skull=[(.46, -.22, .52, .46, .36, .12), (.10, -.28, .62, .58, .42, .15), (-.34, -.26, .60, .54, .36, .13), (-.66, -.20, .46, .40, .23, .09), (-.96, -.17, .32, .28, .16, .07), (-1.18, -.15, .22, .23, .13, .06), (-1.28, -.08, .17, .16, .10, .04)],
    cheek=[(-.90, (.10, .28), -.18, .02, .06), (-.56, (.10, .52), -.28, .10, .09), (-.12, (.10, .70), -.40, .14, .13), (.18, (.10, .70), -.40, .12, .13), (.42, (.10, .54), -.28, .08, .09)],
    jaw=[(-.06, -.52, -.22, .38, .36, .09), (-.46, -.48, -.25, .32, .28, .08), (-.86, -.44, -.24, .22, .20, .06), (-1.06, -.42, -.22, .17, .15, .05), (-1.14, -.37, -.25, .12, .11, .03)],
    lip=[(-1.29, (.02, .18), -.17, -.01, .04), (-1.12, (.02, .30), -.20, .03, .07), (-.82, (.06, .34), -.21, -.01, .06), (-.52, (.10, .46), -.27, -.06, .06), (-.34, (.10, .54), -.30, -.12, .05)])


def boxarm(clay, up, low, shoulder, elbow, wrist, r, tones, hand=None, claw=None, side=None):
    """the arm of a hopper that stands up: up, low = its two parts, r = half widths at shoulder, elbow, wrist, tones = (light, coat, tone of the hand), hand = how large a hand with
    three claws is (None = the creature puts something else there)"""
    light, coat, end = tones
    h, e, w = (A(q, float) for q in (shoulder, elbow, wrist))
    x = 1 if h[0] > 0 else -1
    v, z, out = X.unit(e - h), X.unit(w - e), A(side or (x, -.1, .35), float)
    clay.tube(up, [h - v * r[0] * .85, h - v * r[0] * .10, h * .5 + e * .5, e - v * r[1] * .10, e + v * r[1] * .60], [(r[0] * .50, r[0] * .46), (r[0], r[0] * .96), (r[0] * .86, r[0] * .80), (r[1] * 1.06, r[1]), (r[1] * .58, r[1] * .54)], out, coat)
    clay.tube(up, [h - v * r[0] * .5 + out * r[0] * .5, h * .75 + e * .25 + out * r[0] * .62, h * .35 + e * .65 + out * r[0] * .48, e + out * r[1] * .4], [(r[0] * .2, r[0] * .08), (r[0] * .56, r[0] * .26), (r[0] * .46, r[0] * .24), (r[1] * .2, r[1] * .08)], out, light)
    clay.tube(low, [e - z * r[1] * .72, e, e * .62 + w * .38, w - z * r[2] * .2, w + z * r[2] * .5], [(r[1] * .58, r[1] * .54), (r[1] * 1.02, r[1] * .98), (r[1] * 1.16, r[1] * 1.06), (r[2] * 1.06, r[2]), (r[2] * .98, r[2] * .92)], out, [coat, coat, coat, end])
    if hand:
        s = X.unit(np.cross(z, (0, 0, 1.0)) if abs(z[2]) < .9 else A((x, 0, 0)))
        n = np.cross(s, z)
        n = n if n[2] > 0 or abs(n[2]) < .05 and n[1] < 0 else -n
        clay.tube(low, [w, w + z * hand * .9, w + z * hand * 1.7], [(r[2] * .9, r[2] * .8), (hand * 1.05, hand * .62), (hand * .95, hand * .46)], n, end)
        for q in (-1, 0, 1):
            o = w + z * hand * 1.5 + s * q * hand * .66
            clay.lock(low, [o, o + z * hand * .9 + s * q * hand * .16 + n * hand * .10, o + z * hand * 1.75 + s * q * hand * .20 - n * hand * .55], n, hand * .30, hand * .26, (claw,), slim=(1, .72))


def lamp(b, part, glow, p, out, r, light, metal=((168, 98, 26), (246, 184, 60), (255, 230, 136)), n=8):
    """a round light in a ring of metal"""
    p, out = A(p, float), X.unit(out)
    b.put(part, X.stud(p, out, r * 1.5, metal, n, .25), studs=False)
    b.put(glow, X.stud(p + out * r * .25, out, r, (light, light, light), 6, .5), studs=False)


def puffs(clay, part, c, boxes, tones, bev=.42):
    """a cloud of soft blocks: boxes = (place against c, half sizes)"""
    for i, (p, s) in enumerate(boxes):
        clay.add(part, A(c, float) + p, s, (0, 0, 9 * math.sin(2.1 * i)), tones[i % len(tones)], bev=bev * min(s))


def torso(clay, line, sizes, tone, k=.97, part="Body"):
    """the trunk of one that stands upright, in one closed piece: line from the hips up to the neck, sizes = (half width, half depth) as the carved loft has them"""
    clay.tube(part, line, [(w * k, d * k) for w, d in sizes], (0, -1, 0), tone, cut=.42)
