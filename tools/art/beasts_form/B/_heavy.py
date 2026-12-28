"""_heavy: what the heavy beasts and saurians of version B share, laid from blocks with the kit _blocks.py. All places and sizes come from the creature's carved builder.
horn     a horn, a tooth or a thorn in the frame of a head            tube     a neck, a trunk or a tail along a line
barrel   the trunk of a body along the line of its back               pelt     long hair in calm rows that hang down        fringe   single locks at given places
pillar   the leg of an elephant with its nails                        strider  the leg of a two-legged saurian              arm      its small arm
elephant skull, brow, cheeks, sockets of the tusks, ears, jaw         tyrant   skull, snout, lips, snarl, brow, open jaw
wing     arm, fingers and skin                                        crystal  a piece of ice                               blade    a plate of a sail with light in it"""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame


def three(c, up=.18, down=-.30):
    """a colour as the three tones top, side, below"""
    return tuple(tuple(np.clip(X.lighter(A(c, float), t), 0, 255)) for t in (up, 0, down))


def tools(q, coat):
    """the three short hands for a frame: one block in the middle, one on both sides, one along a line"""
    one = lambda c, h, rot=(0, 0, 0), tone=coat, **k: q.add(c, h, rot, tone, twin=False, **k)                    # noqa: E731
    two = lambda c, h, rot=(0, 0, 0), tone=coat, **k: q.add(c, h, rot, tone, twin=True, **k)                     # noqa: E731
    bar = lambda a, z, up, w, t, tone=coat, **k: q.bar(a, z, up, w, t, tone, **dict(dict(twin=True, bev=.022), **k))       # noqa: E731
    return one, two, bar


def horn(q, pts, up, r, tones, part=None, twin=True, slim=(1, .84, .66, .46, .24), **k):
    q.clay.horn(part or q.part, [q.at(p) for p in pts], q.R @ A(up, float), r * q.k, tones, slim=slim, twin=twin, **k)


def tube(clay, part, line, r, tones, ridge=1, wide=1.0, lap=.09, bev=.06):
    """a neck, a trunk or a tail: two crossed blocks for each stretch of a line, with a block over the place where the part changes. part = a name, or one for each stretch;
    ridge = 1 when the line runs backwards, -1 when it runs forwards. -> [(part, middle, along, to the ridge, to the side, radius), ...] for what lies on it"""
    names, got = [part] * (len(line) - 1) if isinstance(part, str) else part, []
    for i, (a, z) in enumerate(zip(line, line[1:])):
        a, z = A(a, float), A(z, float)
        d = X.unit(z - a)
        x = X.unit(A((1.0, 0, 0)) - d * d[0])
        u, q, n = np.cross(x, d) * ridge, (r[i] + r[i + 1]) / 2, names[i]
        clay.bar(n, a, z, u, q * .80 * wide, q * .98, tones[i % 2], cut=(-lap, 1 + lap), bev=bev)
        clay.bar(n, a, z, u, q * .98 * wide, q * .72, tones[(i + 1) % 2], cut=(-lap * .5, 1 + lap * .5))
        if i and names[i - 1] != n:
            clay.add(n, a, (r[i] * .90 * wide, r[i] * .90, r[i] * .90), (24, 0, 0), tones[1], bev=.06)
        got.append((n, (a + z) / 2, d, u, x, q))
    return got


def barrel(clay, line, radii, tones, half, under=(), thick=.16, part="Body"):
    """hoops along the line of a back that runs from the hips to the neck. radii = (to the side, up, down). -> [(middle of the hoop, along, up, wide, high), ...]"""
    got = []
    for i, (p, (w, up, down)) in enumerate(zip(line, radii)):
        d = X.unit(A(line[min(i + 1, len(line) - 1)], float) - A(line[max(i - 1, 0)], float))
        u = np.cross(d, (1.0, 0, 0))
        u = u if u[2] > 0 else -u
        c = A(p, float) + u * (up - down) / 2
        clay.ring(part, c, w, (up + down) / 2, half, tones, -math.degrees(math.atan2(d[2], -d[1])), thick=thick, under=under)
        got.append((c, d, u, w, (up + down) / 2))
    return got


def places(line, ts):
    p = A(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = lambda t: A([np.interp(np.clip(t, 0, 1) * s[-1], s, p[:, k]) for k in range(3)])                        # noqa: E731
    return s[-1], [(at(t), X.unit(at(t + .04) - at(t - .04))) for t in ts]


def fringe(clay, part, p, out, long, wide, tones, thick=.06, flow=(0, 0, -1), lift=.10, pieces=3, twin=True, slim=(1, .78, .46), ghost=False):
    """one lock that hangs from p along `flow` and lies on what is below it"""
    o, d = X.unit(out), X.unit(flow)
    share = {3: (0, .42, .76, 1), 2: (0, .62, 1)}[pieces]
    path = [A(p, float) - o * thick + d * long * t + o * lift * math.sin(math.pi * min(.5, t * .8)) for t in share]
    clay.lock(part, path, o, wide, thick, tones[-pieces:], slim=slim if pieces == 3 else (slim[0], slim[1] * .84), twin=twin, ghost=ghost)


def pelt(clay, part, lines, counts, tones, drop, over=.42, thick=.06, lift=.10, pieces=(3, 2), bare=None, back=.10, twin=True):
    """a coat of long hair. lines = places on the L side where the rows begin, the lowest row first, each from the middle in front to the middle behind; every row falls to the line below
    and `over` past it, the lowest one hangs `drop` (a number, or a number for each place) down. The edges of neighbours touch and all point one way. counts = locks a row,
    pieces = for the lowest row and for the others, bare(place) = here something lies on the hair and it is not built, back = how much the hair is combed to the tail"""
    for r, (line, n) in enumerate(zip(lines, counts)):
        closed = abs(line[0][0]) < .03 and abs(line[-1][0]) < .03
        ts = [(i + .5) / n for i in range(n)] if r % 2 == 0 or not closed else [i / n for i in range(n + 1)]
        whole, spots = places(line, ts)
        below = places(lines[r - 1], ts)[1] if r else None
        for i, (p, t) in enumerate(spots):
            f = (below[i][0] - p) if r else A((0, 0, -1.0)) * (drop(p) if callable(drop) else drop)
            side = X.unit((t[1], -t[0], 0))
            o = X.unit(np.cross(np.cross(f, side), f)) if np.linalg.norm(np.cross(f, side)) > .05 else side
            o = o if o @ side >= 0 else -o
            long = np.linalg.norm(f) + (over if r else 0)
            f = X.unit(f) + A((0, back, 0)) * abs(o[0]) + (A((0, 0, -.22)) if r else 0)
            lone = p[0] < .02
            fringe(clay, part, p + o * .012 * ((i + r) % 2), o, long * (1 + .11 * math.sin(i * 2.4 + r)), whole / n / 2 * (1.03 if r % 2 == 0 or not closed else 1.0), tones[(i + r) % len(tones)],
                   thick, f, lift, pieces[min(r, 1)], twin=twin and not lone, ghost=bool(bare and bare(p)))


def pillar(clay, tag, hip, knee, foot, r, tones, nail, angles=(-56, -28, 0, 28, 56), nails=1.0, hairy=None):
    """the leg of an elephant, a rhino or a hippo in the parts Leg<tag> and Shin<tag>: shoulder or haunch, a column with a plate of muscle, the knee with its cap, a foot that gets broader
    to the ground, a round of nails. foot = (x, y), tones = (light, coat, shade, sole), hairy = the tone of long hair that hides the upper leg: slimmer and plain there"""
    light, coat, shade, sole = tones
    L, S, s, front = "Leg" + tag, "Shin" + tag, 1 if tag[1] == "L" else -1, tag[0] == "F"
    h, k, f, out = A(hip, float), A(knee, float), A((*foot, 0), float), A((s, 0, 0))
    if hairy:
        clay.add(L, h + (-.10 * s, 0, .0), (r * .80, r * .96, r * .90), (9 if front else -9, 0, 5 * s), hairy, bev=0)
        clay.bar(L, h, k, out, r * .86, r * .78, hairy, bev=0)
    else:
        clay.add(L, h + (-.08 * s, 0, .10), (r * .92, r * 1.34, r * 1.10), (-8 if front else 8, 0, 0), coat, bev=.10)
        clay.bar(L, h, k, out, r * 1.10, r * .94, coat, bev=.08)
        clay.bar(L, h + (r * .52 * s, -.04, .10), k + (r * .42 * s, 0, r * .55), out, r * .78, r * .50, light, bev=.06)
        clay.bar(L, h + (0, -r * .82, -r * .2), k + (0, -r * .66, r * .4), (0, -1, 0), r * .70, r * .30, light, bev=.05)
    clay.add(L, k + (0, .03, 0), (r * .88, r * .92, r * .52), (14, 0, 0), shade, bev=0 if hairy else .07)
    clay.bar(S, k, f + (0, 0, .30), out, r * .86, r * .84, coat, bev=.07)
    clay.add(S, k + (0, -r * .80, -r * .10), (r * .56, r * .16, r * .42), (-6, 0, 0), light, bev=.05)
    clay.add(S, k + (0, -r * .84, -r * .74), (r * .46, r * .10, r * .20), (6, 0, 0), coat)
    for i, z in enumerate((.50, .30)):
        clay.add(S, f + (0, -.02 * i, z), (r * (.96 + .08 * i), r * (.98 + .08 * i), .13), tone=coat if i == 0 else shade, bev=.05)
    for a in (0, 45):
        clay.add(S, f + (0, -.05, .13), (r * 1.06, r * 1.08, .125) if a == 0 else (r * .86, r * .86, .115), (0, 0, a), sole, bev=.04)
    for a in angles:
        d = A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        c = f + (0, -.05, 0) + d * r * (1.17 if abs(a) > 20 else 1.21)
        clay.add(S, c + (0, 0, .15), (r * .225 * nails, r * .15, .15 * nails), (-10, 0, a), nail, bev=.035)


def strider(clay, tag, hip, knee, hock, foot, r, tones, claw, long=1.5, toe=.21, shield=None):
    """the leg of a saurian that walks on two feet: a thigh like a ham, a strong calf, a spur at the heel, a slanting middle foot and three toes with hooked claws.
    r = half sizes of the thigh (to the side, to the front), tones = (light, coat, shade, foot)"""
    light, coat, shade, sole = tones
    L, S, s = "Leg" + tag, "Shin" + tag, 1 if tag[-1] == "L" else -1
    h, k, w, out = A(hip, float), A(knee, float), A(hock, float), A((s, 0, 0))
    rx, ry = r
    d = X.unit(k - h)
    n = X.unit(np.cross(out, d))
    n = n if n[1] < 0 else -n                               # to the front of the thigh
    clay.add(L, h + (0, .06, .12), (rx * .70, ry * .82, ry * .62), (-16, 0, 0), coat, bev=.12)
    clay.bar(L, h + (0, 0, .10), k + d * .12, out, ry * .66, rx * .60, shade, bev=.06)
    for q, tone, thick in ((-.60, coat, .40), (.56, coat, .42), (-.02, light, .50)):                 # three muscles that run together at the knee
        clay.bar(L, h + (rx * .46 * s, q * ry, .44 - .34 * abs(q)), k * .92 + h * .08 + (rx * .36 * s, q * ry * .34, 0), out, ry * .31, rx * thick, tone, bev=.08)
    clay.bar(L, h * .75 + k * .25 + n * ry * .70, k + n * ry * .34, n, rx * .60, rx * .34, light, bev=.07)
    clay.bar(L, h * .80 + k * .20 - n * ry * .66, k - n * ry * .30, -n, rx * .56, rx * .36, shade, bev=.07)
    clay.add(L, k, (rx * .72, rx * .72, rx * .62), (24, 0, 0), shade, bev=.07)
    clay.add(L, k + n * rx * .62 + d * rx * .06, (rx * .54, rx * .22, rx * .46), (18, 0, 0), coat, bev=.06)      # the knee cap in two steps
    clay.add(L, k + n * rx * .78 + d * rx * .04, (rx * .34, rx * .16, rx * .28), (18, 0, 0), light, bev=.04)
    e = X.unit(w - k)
    m = X.unit(np.cross(out, e))
    m = m if m[1] > 0 else -m                               # to the calf
    clay.bar(S, k - e * .10, w, out, rx * .58, rx * .54, coat, bev=.06)
    clay.bar(S, k - e * .06 + m * rx * .16, k + (w - k) * .62 + m * rx * .20, out, rx * .66, rx * .60, coat, bev=.08)
    clay.bar(S, k + (w - k) * .10 + (rx * .42 * s, 0, 0) + m * .10, k + (w - k) * .55 + (rx * .36 * s, 0, 0) + m * .12, out, rx * .42, rx * .24, light, bev=.05)
    clay.add(S, w, (rx * .52, rx * .56, rx * .48), (20, 0, 0), shade, bev=.06)
    f = A((*foot, 0), float)
    clay.bar(S, w, f + (0, .10, .40), out, rx * .46, rx * .46, sole, bev=.05)
    clay.talon(S, foot[0], foot[1], sole, claw, long=long, w=toe, high=toe * 1.9, toes=((-27, .90), (0, 1), (27, .90)))
    clay.add(S, f + (0, .30, .20), (toe * 1.3, .30, .18), tone=sole, bev=.05)
    if shield:                                              # plates down the front of the shin, the upper one over the next
        for i in range(2):
            c = k * (.60 - .25 * i) + w * (.40 + .25 * i) - m * rx * (.66 - .04 * i)
            clay.bar(S, c - e * .24, c + e * .22, -m + e * .22, rx * (.44 - .06 * i), .07, shield, bev=.03)


def arm(clay, part, shoulder, elbow, hand, r, tones, claw, spread=.21, long=.60):
    """the small arm of a tyrant with three long claws, on the L side, with its twin"""
    light, coat, shade = tones
    s, e, w = A(shoulder, float), A(elbow, float), A(hand, float)
    g = lambda *a, **k: clay.bar(part, *a, twin=True, **k)                                                       # noqa: E731
    clay.add(part, s, (r * .95, r * 1.10, r * 1.15), (-20, 0, 0), coat, twin=True, bev=.07)
    g(s, e, (1, 0, 0), r * .92, r * .80, coat, bev=.06)
    g(s + (r * .50, 0, 0), s * .3 + e * .7 + (r * .45, 0, 0), (1, 0, 0), r * .62, r * .36, light, bev=.05)
    clay.add(part, e, (r * .74, r * .78, r * .72), (30, 0, 0), shade, twin=True, bev=.05)
    d = X.unit(w - e)
    g(e, w, (1, 0, 0), r * .66, r * .62, coat, bev=.05)
    g(e + (0, 0, r * .3), w + (0, 0, r * .3) - d * .06, (0, 0, 1), r * .50, r * .34, light)
    clay.add(part, w + d * .06, (r * .80, r * .52, r * .46), (0, 0, 0), shade, twin=True, bev=.04)
    for i in (-1, 0, 1):
        q = w + d * .14 + (spread * i, 0, 0)
        g(q, q + d * .26 + (.05 * i, 0, 0), (0, 0, 1), r * .23, r * .30, coat, bev=.022)
        clay.lock(part, [q + d * .22 + (.04 * i, 0, 0), q + d * (.22 + long * .42) + (.10 * i, 0, .03), q + d * (.22 + long * .78) + (.12 * i, 0, -.10), q + d * (.22 + long * .90) + (.08 * i, 0, -.30)], (1, 0, 0), r * .24, r * .20, (claw,), slim=(1, .74, .40), twin=True)


def elephant(clay, f, eyes, sight, tones, dark, s=1.15, fall=-15, slant=-11):
    """the head of a mammoth in its own frame: a high dome, a sloping forehead, heavy brows, the root of the trunk in steps, cheeks and the sockets of the tusks; the jaw under it, and two
    ears with a rim and a hollow. eyes, sight = place of the L eye and the way it looks, tones = (light, coat, low, night, inside of the ear)"""
    light, coat, low, night, inner = tones
    one, two, bar = tools(f, coat)
    # skull, dome with its shoulders, the back of it, forehead
    one((0, -.02, .24), (.47, .42, .52))
    one((0, -.02, .96), (.29, .32, .15), (-4, 0, 0), light, bev=.07)
    two((.35, -.02, .79), (.17, .32, .15), (0, 44, 0), light, bev=.05)
    one((0, .32, .56), (.37, .18, .32), (-26, 0, 0), low, bev=.06)
    one((0, -.40, .60), (.30, .13, .28), (-16, 0, 0), bev=.05)
    two((.31, -.33, .60), (.15, .15, .25), (-14, 0, 28), low)
    two((.50, -.02, .28), (.14, .32, .30), (0, 0, 0), low)
    two((.60, .04, .06), (.08, .24, .26), (10, 0, 0))
    # the root of the trunk comes out of the forehead in steps
    one((0, -.56, .22), (.29, .24, .30), (24, 0, 0), bev=.06)
    one((0, -.70, .0), (.34, .24, .32), (30, 0, 0), low, bev=.06)
    one((0, -.60, .50), (.20, .13, .07), (38, 0, 0), light)
    one((0, -.74, .37), (.23, .12, .07), (42, 0, 0), light)
    one((0, -.88, .22), (.25, .11, .07), (46, 0, 0), light)
    # cheeks, the bone from the eye to the ear, the sockets of the tusks
    two((.40, -.26, -.22), (.20, .36, .28), (0, 0, 4), low, bev=.05)
    two((.54, -.18, -.22), (.11, .28, .21), (10, 0, 4))
    bar((.60, -.52, -.12), (.70, .12, .0), (1, -.2, 0), .075, .08, light)
    bar((.36, -.30, .04), (.50, -.70, -.40), (1, -.5, .3), .19, .17, bev=.05)
    bar((.44, -.46, -.06), (.56, -.76, -.38), (.8, -.6, .3), .12, .13, light, bev=.04)
    bar((.47, -.64, -.34), (.55, -.80, -.56), (1, -.4, .2), .17, .17, low, bev=.04)
    # the eye deep under two brows
    K.eye_blocks(K.eye_frame(clay, f.part, f.at(eyes), f.R @ sight, coat), coat, light, low, dark, fall=fall, slant=slant, s=s)
    bar((.14, -.79, .275), (.77, -.41, .44), (.1, -.5, 1), .10, .085, light, bev=.03)
    bar((.20, -.54, .46), (.76, -.10, .60), (.1, -.4, 1), .13, .08, coat)
    # the jaw: a pointed lip that hangs under the trunk
    j = Frame(clay, "Jaw", f.o, R=f.R, k=f.k)
    j.add((0, -.36, -.56), (.27, .36, .14), (5, 0, 0), low, bev=.05)
    j.add((0, -.78, -.63), (.18, .22, .11), (-4, 0, 0), coat, bev=.05)
    j.add((0, -1.02, -.62), (.11, .13, .075), (-16, 0, 0), light, bev=.04)
    j.add((0, -.88, -.525), (.115, .20, .02), (-4, 0, 0), dark, bev=0)
    # ears: a flap of three planks, a rim of six bars, a hollow of its own colour
    o = X.unit((.52, -.86, .05))
    x = X.unit(np.cross((0, 0, 1.0), o))
    g = Frame(clay, "EarL", f.at((.58, .16, .10)), R=f.R @ np.stack([x, -o, np.cross(x, -o)], 1), twin=True, k=f.k)
    g.add((.32, 0, .08), (.36, .050, .50), tone=coat)
    g.add((.66, .015, .02), (.23, .045, .42), (0, 10, 0), low)
    g.add((.42, .015, -.42), (.30, .045, .27), (0, 22, 0), low)
    rim = [(-.02, 0, .46), (.50, 0, .60), (.86, 0, .36), (.92, 0, -.08), (.74, 0, -.46), (.42, 0, -.68), (.08, 0, -.46)]
    for i, (a, z) in enumerate(zip(rim, rim[1:])):
        g.bar(a, z, (0, -1, 0), .062, .080, light if i % 2 == 0 else coat, cut=(-.06, 1.06), bev=0)
    g.add((.36, -.04, .10), (.28, .03, .34), tone=inner, bev=0)
    g.add((.68, -.03, .0), (.14, .03, .26), (0, 12, 0), inner, bev=0)
    g.add((.42, -.03, -.42), (.16, .03, .20), (0, 26, 0), inner, bev=0)
    g.bar((.10, -.06, .36), (.62, -.06, .20), (0, -1, 0), .045, .035, low, bev=0)
    g.bar((.10, -.06, .06), (.62, -.06, -.14), (0, -1, 0), .045, .035, low, bev=0)
    return j, g


def tyrant(clay, f, j, eyes, sight, tones, gum, pit, light, s=1.15, fall=-18, slant=-14):
    """the head of a tyrant in two frames, skull and open jaw: a deep blunt snout with a ridge of plates, snarling lips, cheek bones, the great muscle that shuts the jaw, two brows a side,
    a jaw as heavy as the skull with a tongue of light. tones = (light, coat, low, night)"""
    top, coat, low, night = tones
    one, two, bar = tools(f, coat)
    one((0, .02, .18), (.50, .46, .40))
    one((0, .0, .61), (.34, .40, .07), (6, 0, 0), top)
    one((0, .44, .12), (.42, .14, .36), (-8, 0, 0), low, bev=.05)
    one((0, -.90, .17), (.29, .60, .27))
    one((0, -1.02, -.05), (.33, .70, .11), (0, 0, 0), low)
    one((0, -1.56, .12), (.285, .22, .21), (0, 0, 0), coat, bev=.06)
    one((0, -.98, -.165), (.26, .70, .02), (0, 0, 0), gum, bev=0)
    for i, (y, z, w) in enumerate(((-1.44, .36, .17), (-1.18, .42, .175), (-.90, .48, .18), (-.62, .54, .19), (-.34, .62, .20))):
        one((0, y, z), (w, .20, .055), (15, 0, 0), top if i % 2 else coat)
    two((.215, -1.02, .37), (.075, .46, .10), (7, 34, -3), low)
    # the nose: a rim over each nostril, the hole looks forward and outward
    two((.165, -1.62, .30), (.115, .17, .065), (12, 14, 12), top, bev=.04)
    two((.200, -1.765, .19), (.060, .05, .062), (0, 0, 10), pit, bev=0)
    one((0, -1.77, .13), (.09, .035, .12), (-4, 0, 0), coat, bev=.03)
    two((.20, -1.76, .055), (.125, .05, .055), (0, 0, 18), top, bev=.03)
    # lips, gums, the folds of the snarl
    bar((.24, -1.76, -.06), (.345, -1.38, -.03), (1, -.2, 0), .085, .060, top, bev=.035)
    bar((.345, -1.44, -.06), (.44, -.52, -.17), (1, 0, 0), .085, .060)
    bar((.30, -1.62, -.145), (.40, -.46, -.25), (1, 0, 0), .030, .050, gum, bev=0)
    for i in range(4):
        bar((.320 + .015 * i, -1.36 + .19 * i, .04), (.215, -1.22 + .19 * i, .34 + .02 * i), (1, 0, .3), .055, .042, top if i % 2 == 0 else coat, bev=0)
    # cheek bone, cheek, the muscle of the jaw, temple
    bar((.38, -.98, .02), (.78, -.14, .10), (.8, -.5, .2), .095, .12, top, bev=.03)
    bar((.42, -.76, -.14), (.74, .06, -.14), (1, -.3, 0), .14, .13)
    two((.60, .06, -.26), (.14, .32, .22), (20, 0, 0), low, bev=.05)
    two((.57, .0, .32), (.13, .36, .23), (0, 0, -6), low)
    f.coat((.71, .10, -.02), (1, 0, 0), (0, 1, -.15), 3, 2, .19, .36, (coat, low))
    f.coat((.80, -.24, -.12), (1, -.34, 0), (0, 1, -.10), 2, 2, .15, .34, (top, coat), lift=8)       # and on the cheek
    f.coat((0, .55, .40), (0, 1, .15), (0, .2, -1), 4, 3, .235, .36, (top, coat, low), twin=False)      # scales down the nape
    # the eye under two heavy brows
    K.eye_blocks(K.eye_frame(clay, f.part, f.at(eyes), f.R @ sight, coat), coat, low, night, pit, fall=fall, slant=slant, s=s)
    bar((.12, -1.04, .43), (.74, -.40, .66), (.1, -.5, 1), .105, .095, top, bev=.035)
    bar((.18, -.78, .58), (.82, -.08, .80), (.1, -.4, 1), .125, .080, coat)
    two((.42, -.16, .60), (.22, .34, .10), (6, 16, 0), low)
    # the jaw
    j.add((0, -.92, -.44), (.27, .64, .12), tone=low, bev=.04)
    j.add((0, -.30, -.42), (.44, .28, .17), tone=low, bev=.05)
    j.add((0, -1.50, -.42), (.235, .17, .155), tone=coat, bev=.06)
    j.add((.290, -.92, -.36), (.065, .60, .100), (0, 0, -7), coat, twin=True, bev=.03)
    j.add((.42, -.42, -.44), (.10, .30, .13), (8, 0, -8), top, twin=True, bev=.04)
    j.add((0, -.92, -.305), (.25, .62, .02), tone=gum, bev=0)
    j.add((.40, -.22, -.20), (.06, .16, .12), (20, 0, 0), gum, twin=True, bev=0)      # the skin of the cheek behind the last tooth
    j.add((0, -.66, -.235), (.185, .40, .040), (-3, 0, 0), light, part="JawGlow", bev=0)
    j.add((0, -1.18, -.235), (.135, .18, .035), (7, 0, 0), light, part="JawGlow", bev=0)


def wing(clay, root, elbow, wrist, tips, inner, side, skin, bone, arm=.32, finger=.15, part="WingL", billow=.10):
    """a wing with a skin: four beams for the arm with blocks over its joints, a finger of tapering bars for each line of `tips` (from the wrist outwards), planks between them.
    inner, side = the last two edges, from the elbow and from the shoulder; skin = colours from the hand to the edge, bone = (light, coat, shade). -> the way its upper side looks, the fingers"""
    light, coat, shade = bone
    root, elbow, wrist = (A(q, float) for q in (root, elbow, wrist))
    out = X.unit(np.cross(A(tips[0][-1], float) - wrist, A(tips[-1][-1], float) - wrist))
    webs = [*zip(tips, tips[1:]), (tips[-1], [wrist, *inner]), (inner, side)]
    for i, (a, c) in enumerate(webs):
        clay.web(part, a, c, out, skin, billow=billow)
    m, n = root * .55 + elbow * .45, elbow * .52 + wrist * .48
    for i, (a, z) in enumerate(((root, m), (m, elbow), (elbow, n), (n, wrist))):
        r = arm * (1, .88, .78, .66)[i]
        clay.bar(part, a, z, (0, 1, 0), r, r, shade if i in (0, 3) else coat, twin=True, bev=.05 if i in (0, 2) else 0, cut=(-.08, 1.08))
    clay.bar(part, root * .8 + elbow * .2, elbow * .9 + root * .1, (0, -1, 0), arm * .62, arm * .42, light, twin=True, bev=.05, lift=arm * .74)
    clay.bar(part, elbow * .85 + wrist * .15, wrist * .85 + elbow * .15, (0, -1, 0), arm * .48, arm * .36, light, twin=True, bev=.04, lift=arm * .56)
    for p, r in ((root, 1.10), (elbow, .92), (wrist, .84)):
        clay.add(part, p, (arm * r,) * 3, (20, 40, 10), light if p is wrist else shade, twin=True, bev=.022)
    fingers = [F.curve(t, 4) for t in tips]
    for c in fingers:
        for i, (a, z) in enumerate(zip(c, c[1:])):
            r = finger * (1, .82, .64, .46)[i]
            clay.bar(part, a, z, out, r, r * 1.15, light if i % 2 else coat, twin=True, cut=(-.05, 1.05))
    return out, fingers


def crystal(clay, part, a, z, r, tones, twin=True):
    """a piece of ice that grows from a to z: a thick foot, a shaft, a small tip that stands on its corner"""
    a, z = A(a, float), A(z, float)
    d = X.unit(z - a)
    u = X.unit(np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (0, 1.0, 0)))
    for (t0, t1), w, c in zip(((0, .46), (.38, .82), (.76, 1)), (1, .76, .42), (tones[0], tones[len(tones) // 2], tones[-1])):
        clay.bar(part, a, z, u, r * w, r * w * .82, c, twin=twin, cut=(t0, t1), bev=.022 if w == 1 and r > .16 else 0)


def blade(clay, part, glow, p, up, back, long, tones, light, wide=.21, thick=.085, step=True):
    """one plate of a sail: four steps that bend to the back and get narrower, a lower step behind it, a heart of light in it. p = its place on the ridge, step = with the lower step"""
    p, u, t = A(p, float), X.unit(up), X.unit(back)
    s = np.cross(u, t)
    q = [p - u * .14, p + u * long * .34 + t * long * .02, p + u * long * .62 + t * long * .10, p + u * long * .84 + t * long * .24, p + u * long + t * long * .44]
    clay.lock(part, q, s, long * wide, thick, tones, slim=(1, .80, .55, .28))
    e = p + t * long * wide * .86
    if step:
        clay.lock(part, [e - u * .14, e + u * long * .28 + t * long * .04, e + u * long * .44 + t * long * .14], s, long * wide * .52, thick * .86, tones[1:], slim=(1, .55))
    if glow:
        clay.lock(glow, [p - u * .06 - t * long * .03, p + u * long * .34, p + u * long * .56 + t * long * .07], s, long * wide * .46, thick * 1.45, (light,), slim=(1, .50))


def surface(clay, part, y0, y1, low, apart=.42):
    """(x, z) of the outer places of a part between two places along the body, hair too: for a cloth that lies on the hair. Only the outline, its corners at least `apart` from each other"""
    got = []
    for m in clay.all:
        if m["part"] == part:
            q = A([(x, y, z) for x in (-1, 1) for y in np.linspace(-1, 1, 7) for z in (-1, 1)], float) * m["h"] @ m["R"].T + m["c"]
            got += [(w[0], w[2]) for w in q if y0 < w[1] < y1 and w[2] > low]
    side, line = max(x for x, _ in got), []
    for x, z in sorted((abs(x), z) for x, z in got):        # from the ridge to the flank: what is on the outline of one half
        while len(line) > 1 and (line[-1][0] - line[-2][0]) * (z - line[-2][1]) - (line[-1][1] - line[-2][1]) * (x - line[-2][0]) >= 0:
            line.pop()
        while line and x - line[0][0] < .2 and z > line[0][1]:
            line = []
        line.append((x, z))
    keep = [line[0]]
    for q in line[1:]:
        if math.dist(q, keep[-1]) > apart and q[0] < side - .1:
            keep.append(q)
    keep.append((side, max(z for x, z in got if x > side - .16)))
    return [(x * s, z) for x, z in keep for s in (1, -1)]
