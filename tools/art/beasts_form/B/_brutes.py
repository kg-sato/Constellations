"""_brutes: the anatomy that the upright brutes and the machines share, in few closed pieces (docs/FORM_LOOK.md). All take their places from the carved builder.
Brutes      APE: a head with a flat face and a heavy under jaw, for K.skull, cheeks, lips, jaw (rows=). face, eyes, nostrils, shed: for prepare() and the head. trunk: hoops up a leaning trunk. breast, belly: its muscles. vein: a line of light. arm, hand, fist: from the
            deltoid to the claws (places as in beasts/_brute.py). pillar: a short thick leg, limb: one with a knee. foot: a paw. pelt: rows of long broad locks round a limb or a back. fang, teeth
Machines    drum: an axle. band, line: a clean dark panel line round a trunk or a head. arc: a piece of a ring. plate: a shield in one piece. walker: a machine's leg down to its claws
Things      seat: sets a piece on a Frame. shackle: an iron cuff with a lock, slab: a cut block with broken edges, both finely made"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
from _blocks import A, F, X, Frame  # noqa: E402

TOOTH = ((255, 253, 244), (250, 245, 230), (212, 202, 196))
APE = dict(                                                 # a flat broad face under a low brow, the under jaw as wide as the skull; sections as in K.HEADS
    skull=[(.46, -.26, .48, .48, .38, .13), (.16, -.38, .64, .62, .48, .17), (-.22, -.38, .65, .62, .46, .16), (-.50, -.32, .47, .56, .38, .13), (-.72, -.20, .27, .42, .26, .09), (-.90, -.14, .16, .32, .19, .07)],
    cheek=[(-.78, (.10, .40), -.24, -.01, .06), (-.46, (.10, .64), -.34, .05, .10), (.0, (.10, .74), -.43, .09, .13), (.32, (.10, .62), -.34, .06, .10)],
    lip=[(-1.00, (.018, .20), -.19, -.02, .05), (-.86, (.018, .38), -.22, .01, .07), (-.62, (.04, .52), -.26, -.04, .08), (-.36, (.08, .60), -.32, -.13, .06)],
    jaw=[(.02, -.58, -.22, .52, .56, .11), (-.44, -.65, -.28, .53, .58, .13), (-.80, -.67, -.31, .46, .51, .12), (-1.00, -.63, -.33, .36, .42, .10), (-1.09, -.56, -.37, .26, .32, .05)])


def face(b, clay, P, k, tilt, hinge, gape, eye, look, lid, wide=.33, high=.20, neck="Head", under="Jaw"):
    """the Frames of head and jaw from the numbers of the carved head (beasts/_head.Face) and the places of the eyes: b.head, b.jaw, b.eye, b.look"""
    b.head = Frame(clay, neck, P, (tilt, 0, 0), k=k)
    R = b.head.R @ K.turn((gape, 0, 0))
    b.jaw = Frame(clay, under, b.head.at(hinge) - k * R @ A(hinge, float), R=R, k=k)
    b.eye, b.look = b.head.at(eye), b.head.R @ X.unit(look)
    K.eye_place(b, b.eye, b.look, wide, high, lid)


def eyes(b, clay, coat, brow, lid, dark, glow=None, fall=-17, slant=-15, s=.94):
    """the closed frame of both eyes at the places of face(); glow = its colour, a thin line of light on the lower lid as the carved eye had it"""
    e = K.eye_frame(clay, b.head.part, b.eye, b.look, coat)
    K.eye_blocks(e, coat, brow, lid, dark, fall=fall, slant=slant, s=s)
    if glow:
        e.bar(A((-.18, -.112, -.166)) * s, A((.20, -.112, -.118)) * s, (0, -1, 0), .012, .025, (glow,) * 3, part=b.head.part + "Glow")


def nostrils(f, x, z, w, h, tone, turn=0, show=.035):
    """two dark holes in a nose that is already there: x, z = the middle of the L one, w, h = half its size, turn = degrees. Its front stands `show` studs before the skin at every
    corner, on a flush one the two colours would flicker"""
    way = f.R @ A((0, -1.0, 0))
    skin = [f.clay.hit(f.part, f.at((x + a * w, 0, z + c * h)), way) @ way for a in (-1, 0, 1) for c in (-1, 0, 1)]
    p, deep = f.at((x, 0, z)), (max(skin) - min(skin) + show + .04) / 2
    f.clay.add(f.part, p + way * (max(skin) + show - deep - p @ way), (w * f.k, deep, h * f.k), tone=tone, twin=True, bev=0, R=f.R @ K.turn((0, 0, turn)))


def shed(b, whole=(), hard=()):
    """empties the carved parts: whole = beginnings of the names of those that stay as they are, hard = of those that keep what is made and not grown (plates, belts, boots)"""
    for n, p in b.pet.parts.items():
        if not n.startswith(("Lid", *whole)):
            K.empty(p, n.startswith(tuple(hard)) if hard else False)


def size(*q, k=1.0):
    return [(a * k, b * k) for a, b in q]


def tube(f, line, sizes, up, tones, part=None, **k):
    """clay.tube in the measures of a Frame"""
    f.clay.tube(part or f.part, [f.at(p) for p in line], size(*sizes, k=f.k), f.R @ A(up, float), tones, **k)


# ------------------------------------------------------------------------------------------------ brutes

def trunk(clay, stations, tones, part="Body", n=10):
    """an upright trunk in one piece from the hips to the neck: stations = [(y, z, half width, half depth, half height), ...], its lean follows the line through them,
    tones = from the breast round to the spine"""
    p = A([(0, y, z) for y, z, *_ in stations], float)
    for q, w, (_, _, rx, ry, h) in zip(p, np.gradient(p, axis=0), stations):
        clay.ring(part, q, rx, ry, h, tones, math.degrees(math.atan2(w[2], w[1])), n=n)


def breast(clay, at, lean, tone, s=1.0, part="Body", wide=1.0):
    """two full halves of a breast, thin at both ends so that they grow out of the trunk; the seam between them is the breast bone. at = the middle between them on the skin,
    lean = degrees that it looks down, s = 1 for a breast 1.8 wide"""
    f = Frame(clay, part, at, (lean, 0, 0), k=s)
    tube(f, [(x * wide, y, z) for x, y, z in ((.34, .12, .66), (.44, -.06, .38), (.47, -.17, .04), (.45, -.12, -.28), (.40, .10, -.48))],
         [(a * wide, b) for a, b in ((.28, .10), (.40, .20), (.44, .24), (.41, .21), (.30, .10))], (.22, -1, 0), tone, twin=True)


def belly(clay, a, z, wide, tone, deep=.20, part="Body"):
    """a belly in one piece from a (under the breast) to z, both on the skin"""
    a, z = A(a, float), A(z, float)
    out = np.cross(z - a, (1.0, 0, 0))
    out = X.unit(out if out[1] < 0 else -out)
    clay.tube(part, [a, a + (z - a) * .30 + out * deep * .4, a + (z - a) * .68 + out * deep * .4, z], size((wide * .62, deep * .5), (wide, deep), (wide * .86, deep), (wide * .46, deep * .5)), out, tone)


def pelt(clay, part, rows, long, tones, way, n=9, reach=180, lift=6, thick=.09, tip=.72, twin=False):
    """rows of long broad locks, the lowest first: rows = [(middle, half width, half depth), ...], way = where the hair falls (never straight along z), n = how many in a round.
    Every second row stands half a lock to the side; reach = how many degrees from the back it goes round to each side. All of a row grow the same way, each a little longer or shorter.
    What lies under them has nearly their colour and is slimmer than rx, rz"""
    way = X.unit(way)
    x = X.unit(np.cross(way, (0, 0, 1.0)))
    u, lift = np.cross(x, way), math.radians(lift)
    for i, (c, rx, rz) in enumerate(rows):
        g = np.radians((np.arange(n) + i % 2 * .5) * 360 / n if reach >= 180 else np.linspace(-reach, reach, n - i % 2))
        for m, a in enumerate(g):
            o = X.unit(x * math.sin(a) / rx + u * math.cos(a) / rz)
            wide = (g[1] - g[0]) * math.hypot(rx * math.cos(a), rz * math.sin(a)) / 2 * 1.22
            q = A(c, float) + x * math.sin(a) * rx + u * math.cos(a) * rz - o * thick
            d = way * math.cos(lift) + o * math.sin(lift)
            far = long * (1 + .15 * math.sin(m * 4.1 + i * 2.6))
            clay.lock(part, [q, q + d * far * .52, q + (d - o * .05) * far], o, wide, thick, tones[i % len(tones)], slim=(1, tip), twin=twin)


def vein(clay, part, glow, path, w, tone, way=(0, -1, 0), twin=False, m=3):
    """a line of light that lies on a part: path = places on the side that looks along `way`, m = pieces between two of them"""
    way, p = X.unit(way), [A(q, float) for q in path]
    p = [a + (z - a) * i / m for a, z in zip(p, p[1:]) for i in range(m)] + [p[-1]]
    q = A([clay.hit(part, a, way) for a in p])
    deep = q @ way                                          # over a crease it goes straight on, or it would vanish in it
    high = np.max([np.r_[deep[1:], deep[-1]], deep, np.r_[deep[0], deep[:-1]]], 0)
    q += np.outer(high - deep, way)
    for a, z in zip(q, q[1:]):
        clay.bar(glow, a, z, way, w, .05, tone, cut=(-.10, 1.10), twin=twin)


def arm(clay, tag, s, e, w, r, tones, low=None, out=(1, -.25, .45), bare=True, names=("Arm", "Fore")):
    """an arm in Arm<tag> and Fore<tag>, each in one closed piece with a muscle on it: s, e, w = shoulder, elbow, wrist, r = half widths at the shoulder, the elbow, the thick of
    the forearm, the wrist; tones = (light, coat, shade), low = those of the forearm. bare = no hair lies on it: only then it has its muscles. -> direction of the forearm"""
    s, e, w, x = *(A(q, float) for q in (s, e, w)), 1 if tag[0] == "L" else -1
    light, coat, shade = tones
    light2, coat2, shade2 = low or tones
    u, d, o = X.unit(e - s), X.unit(w - e), A(out, float) * (x, 1, 1)
    o, q = X.unit(o - u * (o @ u)), X.unit(o - d * (o @ d))
    up, fore = names[0] + tag, names[1] + tag
    clay.tube(up, [s - u * r[0] * .80, s - u * r[0] * .30, s + u * r[0] * .30, s * .45 + e * .55, e - u * .04, e + u * r[1] * .70],
              size((r[0] * .52,) * 2, (r[0] * .92, r[0] * .90), (r[0] * .94, r[0] * .92), (r[1] * 1.12, r[1] * 1.08), (r[1], r[1]), (r[1] * .60,) * 2), o, [coat, coat, coat, coat, shade])
    clay.tube(fore, [e - d * r[1] * .85, e, e + (w - e) * .30, e + (w - e) * .70, w, w + d * r[3] * .35],
              size((r[1] * .62,) * 2, (r[1] * 1.02,) * 2, (r[2] * .98, r[2] * .94), (r[2] * .5 + r[3] * .5,) * 2, (r[3] * .96, r[3] * .90), (r[3] * .80, r[3] * .74)), q, [coat2, coat2, coat2, coat2, shade2])
    if bare:
        clay.tube(up, [s - u * r[0] * .5 + o * r[0] * .62, s + u * r[0] * .2 + o * r[0] * .82, s * .35 + e * .65 + o * r[1] * .98], size((r[0] * .30, .08), (r[0] * .66, r[0] * .24), (r[1] * .36, .06)), o, light)
        clay.tube(fore, [e + d * .05 + q * r[1] * .80, e + (w - e) * .34 + q * r[2] * .82, e + (w - e) * .82 + q * r[3] * .92], size((r[2] * .26, .07), (r[2] * .60, r[2] * .24), (r[3] * .34, .05)), q, light2)
    return d


def claw(clay, part, path, up, r, tones, **k):
    """a claw in one piece, thick at its bed, its end as thin as a nail"""
    clay.tube(part, path, size(*[(r * q, r * q) for q in (1, .86, .55, .20)[:len(path) - 1] + (.20,)]), up, [tones[min(i, len(tones) - 1)] for i in range(len(path) - 1)], n=4, **k)


def hand(clay, part, wrist, down, palm, side, s, fingers, curl, long, tones, nails, thumb=True, nail=1.0):
    """a hand that points `down` and closes towards `palm`, the arguments of beasts/_brute.hand: the palm one closed piece from the wrist to the knuckles, each finger one piece
    with a thick joint, each claw one (nails=None: none). tones = (light, skin, shade), nails = tones from root to tip -> the Frame of the hand (x outside, y along it, z to the palm)"""
    light, skin, shade = tones
    d, c = X.unit(down), A(palm, float)
    c = X.unit(c - d * (c @ d))
    w = np.cross(d, c)
    w = w if w[0] * side > 0 else -w
    f = Frame(clay, part, wrist, R=np.stack([w, d, c], 1), k=s)
    tube(f, [(0, -.16, 0), (0, .10, 0), (0, .42, -.02), (0, .66, -.01), (0, .78, .02)], [(.27, .19), (.36, .20), (.46, .20), (.45, .18), (.36, .12)], (0, 0, -1), skin)
    r = .50 / fingers

    def finger(a, b, z, w):
        g = X.unit(z - b)
        tube(f, [a, a * .45 + b * .55, b, b * .3 + z * .7, z + g * .02], [(w * .86, w), (w * .92, w * 1.02), (w * 1.04, w * 1.14), (w * .92, w), (w * .66, w * .74)], (0, 0, -1), [skin, light, light, skin])
        if nails:
            claw(clay, part, [f.at(p) for p in (z - g * .12, z + g * .12 * nail, z + (g * .29 + A((0, 0, .06 * curl))) * nail, z + (g * .44 + A((0, 0, .20 * curl))) * nail)], -c, w * .74 * s, nails)
    for i in range(fingers):
        q = 2 * i / (fingers - 1) - 1
        n = long * (1 - .14 * q * q)
        finger(A((q * .32, .56, -.01)), A((q * .40, .64 + .36 * n, .05 + .10 * curl)), A((q * .43, .64 + .66 * n, .10 + .52 * curl)), r)
    if thumb:
        finger(A((-.26, .14, .05)), A((-.62, .42, .16)), A((-.66, .70, .34)), .135)
    return f


def fist(clay, part, wrist, down, palm, side, s, tones, fingers=4):
    """a closed hand: one block for the palm, each finger one piece that folds back to it, the thumb across them. The arguments are those of hand"""
    light, skin, shade = tones
    d, c = X.unit(down), A(palm, float)
    c = X.unit(c - d * (c @ d))
    w = np.cross(d, c)
    w = w if w[0] * side > 0 else -w
    f = Frame(clay, part, wrist, R=np.stack([w, d, c], 1), k=s)
    tube(f, [(0, -.16, 0), (0, .12, 0), (0, .46, .02), (0, .78, .02)], [(.30, .24), (.44, .32), (.52, .34), (.46, .26)], (0, 0, -1), shade)
    r = .50 / fingers
    for i in range(fingers):
        x = (2 * i / (fingers - 1) - 1) * .40
        tube(f, [(x, .40, -.38), (x, .84, -.36), (x, 1.02, -.02), (x, .84, .34), (x, .50, .40)], [(r * .86, .12), (r, .17), (r * 1.02, .17), (r * .96, .15), (r * .74, .10)], (0, -.2, -1), [skin, light, skin, skin])
    tube(f, [(-.40, .14, .14), (-.58, .38, .42), (-.30, .60, .58), (-.02, .66, .58)], [(.13, .13), (.155, .155), (.145, .145), (.09, .09)], (0, -.4, 1), skin)
    return f


def pillar(clay, tag, hip, knee, ankle, r, tones, bare=True):
    """a short thick leg in one closed piece, part Leg<tag>, with the muscle of the thigh on it. r = half widths at the hip and at the ankle, bare as in arm. The foot is not in it"""
    light, coat, shade = tones
    part, x = "Leg" + tag, 1 if tag[-1] == "L" else -1
    hip, knee, ankle = (A(q, float) for q in (hip, knee, ankle))
    m, down = (r[0] + r[1]) / 2, A((0, 0, 1.0))
    clay.tube(part, [hip + down * r[0] * .95, hip + down * r[0] * .30, hip * .5 + knee * .5, knee, ankle, ankle - down * .22],
              size((r[0] * .60, r[0] * .62), (r[0] * .98, r[0]), (r[0] * .96, r[0]), (m, m * 1.04), (r[1], r[1]), (r[1] * .96, r[1] * .96)), (0, -1, 0), [coat, coat, coat, shade, shade])
    if bare:
        clay.tube(part, [hip + (.16 * x, -r[0] * .55, r[0] * .55), hip * .6 + knee * .4 + (.10 * x, -r[0] * .84, 0), knee + (.02 * x, -m * .98, -.05)], size((r[0] * .30, .08), (r[0] * .62, r[0] * .22), (m * .40, .08)), (.1 * x, -1, 0), light)


def limb(clay, tag, h, k, w, r, tones, bare=True):
    """a leg in two closed pieces, Leg<tag> and Shin<tag>: h, k, w = hip, knee, ankle, r = half widths there, tones = (light, coat, shade), bare as in arm"""
    light, coat, shade = tones
    x = 1 if tag[-1] == "L" else -1
    h, k, w = (A(q, float) for q in (h, k, w))
    u, d, a, c, e = X.unit(k - h), X.unit(w - k), *r
    clay.tube("Leg" + tag, [h - u * a * .85, h - u * a * .25, h * .45 + k * .55, k, k + u * c * .55], size((a * .60, a * .62), (a, a * 1.04), (a * .5 + c * .5, a * .55 + c * .5), (c, c * 1.02), (c * .62,) * 2), (0, -1, .1), [coat, coat, coat, shade])
    clay.tube("Shin" + tag, [k - d * c * .70, k + d * c * .10, k * .4 + w * .6, w, w + d * e * .5], size((c * .66,) * 2, (c * .98,) * 2, (c * .4 + e * .62,) * 2, (e, e), (e * .92,) * 2), (0, -1, .1), [coat, coat, shade, shade])
    if bare:
        clay.tube("Leg" + tag, [h + A((x * a * .55, -a * .30, a * .45)), h * .6 + k * .4 + A((x * a * .60, -a * .30, 0)), k + A((x * c * .55, -c * .30, c * .3))], size((a * .28, .07), (a * .62, a * .24), (c * .40, .07)), (x, -.45, .1), light)


def foot(clay, part, x, y, xs, w, skin, nails, wide=.5, long=1.0, high=1.0, hook=1.0, light=None):
    """a paw on the ground: one closed piece from the heel over the instep to the balls, each toe one piece, each claw one. xs = where the toes stand, w = half the width of
    one, long, high = how far it reaches forward and up, hook = how large the claws are"""
    clay.tube(part, [(x, y + .54 * long, .15 * high), (x, y + .30 * long, .22 * high), (x, y - .05 * long, .27 * high), (x, y - .42 * long, .19 * high)],
              [(wide * .62, .14 * high), (wide * .88, .215 * high), (wide * 1.0, .26 * high), (wide * .94, .16 * high)], (0, 0, 1), skin)
    for t in xs:
        yaw = math.radians(26 * t / wide * .7)
        d, q = A((math.sin(yaw), -math.cos(yaw), 0)), A((x + t, y - .30 * long, 0))
        z = [q + (0, 0, .24 * high), q + d * .22 * long + (0, 0, .25 * high), q + d * .46 * long + (0, 0, .17 * high), q + d * .58 * long + (0, 0, .11 * high)]
        clay.tube(part, z, [(w * .92, .16 * high), (w * 1.05, .19 * high), (w, .155 * high), (w * .72, .09 * high)], (0, 0, 1), light or skin)
        h = .17 * hook
        claw(clay, part, [z[3] - d * .10 + (0, 0, .02), z[3] + d * h * .8 + (0, 0, .03), z[3] + d * h * 1.7 + (0, 0, -.03), A((*(z[3] + d * h * 2.3)[:2], .02))], (0, 0, 1), min(w * .66, .10 * high), nails)


def tuft(clay, part, roots, path, up, wide, tones, twin=False, slim=(1, .86, .50), thick=.09):
    """long broad locks side by side: roots = where they begin, path = the way from there, up = where their back looks; every second one is a little shorter"""
    for i, q in enumerate(roots):
        k = 1 - .13 * (i % 2)
        clay.lock(part, [A(q, float)] + [A(q, float) + A(p, float) * k for p in path], up, wide, thick, tones, slim=slim, twin=twin)


def fang(f, path, w, part, tone=TOOTH, twin=True, slim=(1, .80, .52, .28)):
    """a fang, a tusk: one piece along a path in the frame of a head or a jaw"""
    f.clay.lock(part, [f.at(p) for p in path], (0, -1, 0), w * f.k, w * f.k, (tone,), slim=slim, twin=twin)


def teeth(f, a, z, n, high, w, part, tone=TOOTH, turn=0, twin=True):
    """a row of n teeth from a to z, their roots there: high < 0 = they hang; w = half width, turn = how the row runs round the mouth"""
    a, z = A(a, float), A(z, float)
    for i in range(n):
        h = high * (1 - .20 * (i % 2))
        f.add(a + (z - a) * (i / max(n - 1, 1)) + (0, 0, h / 2), (w, w * .8, abs(h) / 2), (0, 0, turn), tone, twin=twin, part=part, bev=0)


# ------------------------------------------------------------------------------------------------ machines

def drum(clay, part, at, r, w, tones, axis=(1, 0, 0), cap=None, **k):
    """an axle: one eight-sided piece with broken edges, cap = the tones of the smaller hub in it that stands out on both ends. w = half its length"""
    a, at = X.unit(axis), A(at, float)
    up = (0, 0, 1.0) if abs(a[2]) < .9 else (0, 1.0, 0)
    e = min(.25 * r, .4 * w)
    clay.tube(part, [at - a * w, at - a * (w - e), at + a * (w - e), at + a * w], size((r - e, r - e), (r, r), (r, r), (r - e, r - e)), up, tones, cut=.586, **k)
    if cap:
        clay.tube(part, [at - a * w * 1.12, at + a * w * 1.12], size((r * .46,) * 2, (r * .46,) * 2), up, cap, cut=.586, **k)


def band(clay, stations, y, tone, part="Body", n=10, thick=.03, out=.022, tilt=0):
    """a clean dark line round a trunk that lies along the body: stations as for clay.ring = [(y, z, half width, half height), ...], y = where it runs"""
    s = sorted(stations)
    z, rx, rz = (np.interp(y, [q[0] for q in s], [q[i] for q in s]) + (0 if i == 1 else out) for i in (1, 2, 3))
    T, g = K.turn((tilt, 0, 0)), 2 * math.pi * (np.arange(n) - .5) / n
    clay.form(part, [[A((0, y, z)) + T @ (A((math.sin(t) * rx, 0, math.cos(t) * rz)) / math.cos(math.pi / n) + A((0, e * thick, 0))) for t in g] for e in (-1, 1)], tone)


def line(f, rows, y, tone, thick=.014, out=.012, part=None):
    """the same round a head, a snout or a jaw: rows = its sections (K.HEADS), y = where the line runs"""
    s = sorted(rows)
    z0, z1, w0, w1, c = (np.interp(y, [q[0] for q in s], [q[i] for q in s]) for i in range(1, 6))
    f.form([(y + e * thick, z0 - out, z1 + out, w0 + out, w1 + out, c) for e in (1, -1)], tone, part=part)


def arc(clay, part, o, r, a0, a1, wide, high, tone, m=4):
    """a piece of a ring that lies flat round o: r = to its middle, from a0 to a1 degrees, wide, high = half its size outward and upward, its ends a little smaller"""
    o, g = A(o, float), np.radians(np.linspace(a0, a1, m + 1))
    rows = []
    for i, a in enumerate(g):
        d, k = A((math.cos(a), math.sin(a), 0)), .72 if i in (0, m) else 1.0
        rows.append(X.square(o + d * r, d, A((0, 0, 1.0)), wide * k, high * k, .35 * min(wide, high) * k))
    clay.form(part, rows, tone)


def plate(clay, part, a, z, up, wide, thick, tones, lift=0.0, shape=((0, .62), (.16, 1.0), (.55, .86), (1, .34)), **k):
    """a shield in one piece from a to z: shape = (place on the way, width there), up = where it looks, lift = how far it stands off the line"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    u = X.unit(A(up, float) - d * (A(up, float) @ d))
    clay.tube(part, [a + (z - a) * t + u * lift for t, _ in shape], [(wide * q, thick) for _, q in shape], u, tones, cut=.6, **k)


def walker(clay, tag, h, k, w, at, r, tones, light=None, wide=1.14, long=1.4, high=.48, toes=3):
    """a machine's leg in Leg<tag> and Shin<tag>: h, k, w = hip, knee, hock or wrist, at = (x, y) on the ground, r = how thick, tones = (plates, coloured plates, frame,
    rods). Upper and lower leg one closed shell each, a dark axle in every joint, a shield over the hip with a light on it (part Seam<tag>), a shin plate, a spur, toes with claws"""
    white, blue, dark, steel = tones
    L, S, h, k, w = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (h, k, w))
    x = 1.0 if tag[-1] == "L" else -1.0
    out, u, d = A((x, 0, 0)), X.unit(k - h), X.unit(w - k)
    ahead = X.unit(A((0, -1.0, 0)) - d * (A((0, -1.0, 0)) @ d))
    clay.tube(L, [h - u * r * 1.05, h - u * r * .45, h + u * r * .60, h * .30 + k * .70, k - u * r * .30], size((r * .72, r * .52), (r * 1.18, r * .84), (r * 1.10, r * .84), (r * .74, r * .66), (r * .50, r * .50)), out, white)
    plate(clay, L, h - u * r * 1.05, h + u * r * 1.75, out, r * 1.22, r * .17, blue, r * .90)
    if light:
        plate(clay, "Seam" + tag, h - u * r * .62, h + u * r * 1.10, out, r * .62, r * .07, light, r * 1.09)
    drum(clay, L, k, r * .74, r * .92, dark, cap=blue)
    drum(clay, S, k, r * .64, r * .96, dark)
    clay.tube(S, [k + d * r * .20, k * .72 + w * .28, k * .42 + w * .58, w - d * r * .10], size((r * .46, r * .46), (r * .78, r * .62), (r * .70, r * .57), (r * .46, r * .42)), out, white)
    plate(clay, S, k * .92 + w * .08, k * .20 + w * .80, ahead, r * .50, r * .13, blue, r * .80)
    clay.lock(S, [k * .72 + w * .28 - ahead * r * .50, k * .90 + w * .10 - ahead * r * 1.25, k * 1.12 - w * .12 - ahead * r * 1.90], out, r * .30, r * .24, (blue,), slim=(1, .60))
    drum(clay, S, w, r * .58, r * .78, dark, cap=steel)
    fx, fy = at
    e = A((fx, fy + long * .20, high * .62))
    clay.tube(S, [w + (0, 0, .04), w * .4 + e * .6, e + (0, 0, -high * .10), (fx, fy + long * .24, .02)], size((r * .52, r * .50), (r * .72, r * .62), (wide * .34, long * .20), (wide * .32, long * .18)), (0, -1, 0), white)
    clay.tube(S, [(fx, fy + long * .30, high * .42), (fx, fy, high * .52), (fx, fy - long * .24, high * .36)], [(wide * .34, high * .40), (wide * .42, high * .50), (wide * .42, high * .34)], (0, 0, 1), white)
    for i in range(toes):
        q = 2 * i / (toes - 1) - 1
        yaw, wd, reach = math.radians(11 * q), wide * .40 / toes, long * (.40 - .07 * q * q)
        t, o = A((math.sin(yaw), -math.cos(yaw), 0)), A((fx + q * wide * .31, fy - long * .16, 0))
        z = [o + (0, 0, high * .48), o + t * reach * .45 + (0, 0, high * .46), o + t * reach + (0, 0, high * .28)]
        clay.tube(S, z, [(wd * .9, high * .36), (wd, high * .40), (wd * .84, high * .24)], (0, 0, 1), white)
        claw(clay, S, [z[2] - t * .10, z[2] + t * .14 + (0, 0, .04), z[2] + t * .30 + (0, 0, -.05), A((*(z[2] + t * .38)[:2], .02))], (0, 0, 1), wd * .66, (blue,))


# ------------------------------------------------------------------------------------------------ things, finely made

def seat(f, skin):
    """a finely made piece, built in the measures of a Frame, set into the world"""
    return F.Skin([(np.asarray(q) * f.k @ f.R.T + f.o).view(X.Kept) for q in skin.q], list(skin.c))


def slab(lo, hi, cut, colours):
    """a block with cut corners and broken edges above and below; lo, hi = its corners, colours = (below, sides, above)"""
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
    m, h = (lo + hi) / 2, (hi - lo) / 2
    ro = lambda z, k: X.square(A((m[0], m[1], z)), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] - k, h[1] - k, cut)      # noqa: E731
    return X.rings([ro(lo[2], .06), ro(lo[2] + .05, 0), ro(hi[2] - .06, 0), ro(hi[2], .06)], colours)


def shackle(a, z, look, wide, deep, metal="iron"):
    """an iron cuff round the end of a limb, from a to z: two raised rims, a lock with a keyhole on the side that looks along `look`; wide = its half size across,
    deep = towards the lock"""
    d, m, l = X.tones(metal)
    a, z = A(a, float), A(z, float)
    w = X.unit(z - a)
    f = X.unit(A(look, float) - w * (A(look, float) @ w))
    x = np.cross(w, f)
    high = np.linalg.norm(z - a)
    c = (a + z) / 2 + f * deep
    ro = lambda o, sx, sy, dz=0.0: X.square(c + f * o + w * dz, x, w, sx, sy, .30 * min(sx, sy))                 # noqa: E731
    return X.join(K.sleeve(a, z, f, wide, deep, [m, l, d, l, m, d], ((0, -.10), (0, .15), (.26, .10), (.74, .10), (1, .15), (1, -.10))),
                  X.rings([ro(0, .27, high * .62), ro(.24, .27, high * .62), ro(.30, .22, high * .54)], [m, l]),
                  X.rings([ro(.28, .070, .070, -.05), ro(.325, .070, .070, -.05)], [d * .5]), X.rings([ro(.28, .034, .10, .07), ro(.325, .034, .10, .07)], [d * .5]))
