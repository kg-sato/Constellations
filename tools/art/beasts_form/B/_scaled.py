"""_scaled: what the lizards and serpents of version B have in common, laid with the kit _blocks.py. A creature's own file gives the places and sizes from its carved builder.
lay      the place on the outside of a part's blocks, and the way it looks there: whatever lies on the animal is put on with it
spine    a neck, a tail or a coil along a line: two crossed blocks for each stretch. It gives back its stretches, and on these lie
         scales (rows on the sides), shields (belly and throat), blade (thorns and fins)
sprawl   the leg of a lizard that lies low: the upper arm goes out to the side, the lower one down
scute    one plate of a back with its keel;  teeth, line: a row of teeth, a lip or a gum along places on a head"""
import math
from collections import namedtuple

import numpy as np

from _blocks import A, X

Step = namedtuple("Step", "i part mid way side up wide high long")


def lay(clay, part, p, out):
    """-> (place, direction) where a line that comes from outside against `out` through p first meets the blocks of `part` (one name or several)"""
    names = (part,) if isinstance(part, str) else part
    mine = [q for q in clay.all if q["part"] in names]
    w = X.unit(out)
    o, C, H, R = A(p, float) + w * 9, A([q["c"] for q in mine]), A([q["h"] for q in mine]), A([q["R"] for q in mine])
    s, d = np.einsum("nij,ni->nj", R, o - C), np.einsum("nij,i->nj", R, -w)
    d = np.where(abs(d) < 1e-9, 1e-9, d)
    near, far = np.sort(np.stack([(-H - s) / d, (H - s) / d]), 0)
    t = near.max(1)
    t = np.where((t <= far.min(1)) & (t > 0), t, np.inf)
    k = int(np.argmin(t))
    assert np.isfinite(t[k]), f"nothing of {names} lies under {p}"
    a = int(np.argmax(near[k]))
    return o - w * t[k], R[k][:, a] * -np.sign(d[k][a])


def spine(clay, part, path, wide, high, tones, up=(0, 0, 1), bev=(.06, .03), cut=(-.08, 1.10)):
    """part = a name or fn(i); wide, high = half sizes at the places of the path; up = where the back looks at its beginning, it is carried along the line.
    bev = the edges of the high and of the broad block: 0 where scales cover them"""
    path, got, u = A(path, float), [], X.unit(up)
    for i, (a, z) in enumerate(zip(path, path[1:])):
        d = X.unit(z - a)
        u = X.unit(u - d * (u @ d))
        n, w, h = part(i) if callable(part) else part, (wide[i] + wide[i + 1]) / 2, (high[i] + high[i + 1]) / 2
        clay.bar(n, a, z, u, w * .78, h * .98, tones[i % 2], cut=cut, bev=bev[0])
        clay.bar(n, a, z, u, w * .98, h * .70, tones[1 - i % 2], cut=(cut[0] / 2, 1 - (1 - cut[1]) / 2), bev=bev[1])
        got.append(Step(i, n, (a + z) / 2, d, np.cross(d, u), u, w, h, np.linalg.norm(z - a)))
    return got


def skin(q, g):
    """the place on a stretch at g degrees from its back, g > 0 to the side `q.side` -> (place, direction)"""
    s, c = math.sin(math.radians(g)), math.cos(math.radians(g))
    r = max(min(w * q.wide / max(abs(s), 1e-6), h * q.high / max(abs(c), 1e-6)) for w, h in ((.78, .98), (.98, .70)))
    return q.mid + (q.side * s + q.up * c) * r, X.unit(q.side * s / q.wide + q.up * c / q.high)


def scales(clay, q, angles, tones, wide=.5, long=1.2, thick=.05, lift=9, way=1, start=-.45, **k):
    """broad scales on one stretch, one at each angle (degrees from its back); they point along the line (way = 1) or against it. wide = against the half size of the stretch,
    long = against its length"""
    for j, g in enumerate(angles):
        p, o = skin(q, g)
        clay.hair(q.part, p - o * thick * .6 + q.way * way * q.long * start, o, q.way * way, wide * (q.wide + q.high), q.long * long, tones[(q.i + j) % len(tones)], lift, thick, twin=False, **k)


def shields(clay, q, tones, wide=.62, thick=.09, lean=.18, long=.66, lift=0.0):
    """a broad plate below a stretch (or before it, on a throat), its free edge towards the tail over the next one, with a lighter lip on that edge. lean > 0: the line runs from the
    tail to the head"""
    y = X.unit(q.way + q.up * lean)
    R = np.stack([np.cross(y, X.unit(-q.up + y * (q.up @ y))), y, X.unit(-q.up + y * (q.up @ y))], 1)
    c, w = q.mid - q.up * (q.high * .98 + lift), q.wide * wide
    clay.add(q.part, c, (w, q.long * long, thick), tone=tones[0], bev=.03, R=R)
    clay.add(q.part, c - q.up * thick * .55 - y * math.copysign(q.long * long * .72, lean), (w * .86, q.long * long * .24, thick * .8), tone=tones[1], bev=0, R=R)


def blade(clay, part, p, up, back, high, wide, thick, tones, glow=None, twin=False, lean=.62):
    """a thorn of a crest: three broad bars, each narrower and leaning further back; glow = the part that gets its tip"""
    p, u = A(p, float), X.unit(up)
    b = X.unit(A(back, float) - u * (A(back, float) @ u))
    q = [p + (u * z + b * lean * y) * high for z, y in ((-.12, -.10), (.42, .16), (.76, .54), (1.0, 1.0))]
    x = np.cross(u, b)
    for i in range(3):
        n = glow if glow and i == 2 else part
        clay.bar(n, q[i], q[i + 1], x, wide * (1, .76, .44)[i], thick * (1, .84, .66)[i], tones[min(i, len(tones) - 1)], cut=(-.14 if i else 0, 1), twin=twin)


def scute(clay, part, p, out, back, wide, long, tones, keel=.09, thick=.07, twin=True, lift=10):
    """a plate of bone in the hide with a keel along its middle; tones = (plate, keel)"""
    o = X.unit(out)
    d = X.unit(A(back, float) - o * (A(back, float) @ o))
    a = math.radians(lift)
    d, o = d * math.cos(a) + o * math.sin(a), o * math.cos(a) - d * math.sin(a)
    R = np.stack([np.cross(d, o), d, o], 1)
    clay.add(part, p, (wide, long, thick), tone=tones[0], twin=twin, bev=0, R=R)
    clay.add(part, A(p, float) + o * (thick + keel * .5) + d * long * .10, (wide * .24, long * .88, keel), tone=tones[1], twin=twin, bev=0, R=R)


def sprawl(clay, tag, h, k, w, foot, tones, s=1.0):
    """the parts Leg<tag> and Shin<tag> of a lizard without the paw: h, k, w = hip, elbow or knee, wrist. tones = (light, coat, shade, joint)"""
    light, coat, shade, joint = tones
    L, S, h, k, w = "Leg" + tag, "Shin" + tag, *(A(q, float) for q in (h, k, w))
    x = 1 if tag[1] == "L" else -1
    out, d, e = A((x, 0, 0)), X.unit(k - h), X.unit(w - k)
    clay.bar(L, h - d * .30, k, (0, 0, 1), .50 * s, .36 * s, coat, bev=.07)                      # upper arm, the muscle on it, the shade below it
    clay.bar(L, h + d * .05 + (0, -.05, .24 * s), k + (-.16 * x, 0, .16 * s), (0, 0, 1), .38 * s, .20 * s, light, bev=.06)
    clay.bar(L, h + (0, .06, -.24 * s), k + (0, .04, -.16 * s), (0, 0, 1), .34 * s, .20 * s, joint)
    clay.add(L, k, A((.30, .34, .32)) * s, (0, 0, 18 * x), shade, bev=.07)
    scute(clay, L, k + A((.31 * x, -.06, .05)) * s, (x, -.25, .15), (0, .15, -1), .24 * s, .26 * s, (coat, light), keel=.06, twin=False, lift=8)
    clay.coat(L, h + (k - h) * .50 + A((0, -.46, .06)) * s, (0, -1, .1), d - (0, 0, .35), 2, 2, .30 * s, .46 * s, (coat, shade), lift=9, thick=.05, twin=False)
    clay.coat(L, h + (k - h) * .42 + (0, 0, .42 * s), (0, 0, 1), d, 3, 2, .30 * s, .52 * s, (coat, light), lift=9, thick=.05, twin=False)
    clay.bar(S, k - e * .16, w, out, .27 * s, .25 * s, shade)                           # lower arm: a thin shaft, muscles at its upper end, the wrist
    clay.bar(S, k - e * .20, k + (w - k) * .50, out, .38 * s, .33 * s, coat, bev=.06)
    clay.bar(S, k + (0, -.06, .02), k + (w - k) * .42 + (.02 * x, -.04, 0), out, .24 * s, .16 * s, light, bev=.05, lift=.24 * s)
    clay.add(S, w, A((.32, .32, .19)) * s, (0, 0, 0), shade, bev=.05)
    clay.bar(S, w, (foot[0], foot[1] + .18, .30), out, .30 * s, .28 * s, coat)


def line(q, places, up, wide, thick, tones, part=None, bev=.03, shift=(0, 0, 0), **k):
    """a lip, a gum or a ridge along places on a head q (a Frame), a bar for each stretch, on both sides"""
    for i, (a, z) in enumerate(zip(places, places[1:])):
        q.bar(A(a, float) + shift, A(z, float) + shift, up, wide, thick, tones[i % len(tones)], twin=True, part=part, bev=bev, cut=(-.05, 1.05), **k)


def teeth(q, part, rows, tone, way=-1, other=None):
    """rows = (x, y, z, length, half width) of each tooth on the L side; way = -1: they hang, 1: they stand. A long one has three pieces, a short one two. other = {number: tone of its twin on the R side}"""
    for i, (x, y, z, long, r) in enumerate(rows):
        for s in (1, -1):
            t, p, tip = (other or {}).get(i, tone) if s < 0 else tone, A((x * s, y, z), float), A((.10 * s * long, -.08 * long, way * long))
            cuts = ((0, .46, 1), (.42, .78, .70), (.74, 1, .38)) if long > .36 else ((0, .60, .92), (.55, 1, .48))
            for u, v, k in cuts:
                q.bar(p + tip * u, p + tip * v, (0, -1, 0), r * k, r * k, t, twin=False, part=part)
