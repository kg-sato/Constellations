"""_raptors: what the walking birds, wyverns and drakes of version B have in common, built with the kit _blocks.py. A creature's own file gives the places (from its carved
builder), sizes and tones, and adds only what makes it that creature.
all      start: empties the carved parts, sets the frames of head and jaw and the eyelids. trunk: hoops along any line, standing or lying. rows: calm feathers or scales over it
birds    beak: a beak along a line. breast: broad feathers that hang down in front. bird_leg: thigh with trousers, scaled shank, talons. fan: the tail
drakes   spine: a neck or a tail of crossed beams with shields, scales and thorns. maw: lips, gums, teeth, tongue, lower jaw. skin_wing: arm, fingers, claws, skin with torn edges
light    bolt: a zigzag of light over a skin or a flank. sail: a plain skin between two spines"""
import math

import numpy as np

import _blocks as K
from _blocks import A, F, X, Frame, empty

SIDE = A((1.0, 0, 0))
OUT = lambda a: A((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))                                  # noqa: E731


def start(b, clay, place, size, tilt, hinge, gape, eyes, look, wide, high, lid, keep=()):
    """place, size, tilt = of the head; hinge, gape = of the jaw; eyes, look = middle of the L eye in the head and where it looks; wide, high = half sizes of its outline;
    keep = parts that stay as they were carved because they are things"""
    for n, p in b.pet.parts.items():
        if not n.startswith("Lid") and n not in keep:
            empty(p)
    clay.shins = "ShinL" in b.pet.parts
    R, J = K.turn((tilt, 0, 0)), K.turn((tilt + gape, 0, 0))
    b.head = Frame(clay, "Head", place, R=R, k=size)
    b.jaw = Frame(clay, "Jaw", b.head.at(hinge) - J @ A(hinge, float) * size, R=J, k=size)
    K.eye_place(b, b.head.at(eyes), R @ look, wide, high, lid)


def way(stations, i):
    """which way the line of the stations runs at one of them"""
    p, q = stations[max(i - 1, 0)], stations[min(i + 1, len(stations) - 1)]
    return X.unit((0, q[0] - p[0], q[1] - p[1]))


def trunk(clay, stations, tones, core, part="Body", bev=.022, thick=.17, n=10):
    """hoops across a line: stations = [(y, z, half its width, half its height), ...], core = the tone of what fills them. A bird's line runs from the tail up to the throat, then
    the first tone is the breast; a drake's line runs from the breast to the rump, then the first tone is the back"""
    for i, (y, z, rx, rz) in enumerate(stations):
        d = way(stations, i)
        tilt = math.degrees(math.atan2(d[2], d[1]))
        long = .56 * max(math.dist((y, z), s[:2]) for s in stations[max(i - 1, 0):i + 2])
        clay.ring(part, (0, y, z), rx, rz, long, tones, tilt, thick=thick, bev=bev, n=n)
        clay.add(part, (0, y, z), (rx * .74, long * 1.2, rz * .74), (tilt, 0, 0), core, bev=0)


def rows(clay, stations, which, step, only, long, tones, back=-1, part="Body", off=.02, **k):
    """calm rows of broad feathers or scales over a trunk: which = the stations that get one, the lowest row first; step = degrees from one to the next; only = (from, to) degrees
    counted from the back to both sides; back = 1: they point along the line of the stations, -1: against it; tones = (it, its tip) for one row after the other"""
    for r, i in enumerate(which):
        y, z, rx, rz = stations[i]
        turns = [a for a in np.arange(-180 + step / 2 * (r % 2), 180, step) if only[0] <= abs(a) <= only[1]]
        d = way(stations, i) * back
        clay.shingle(part, A((0, y, z)) - d * long * .4, rx + off, rz + off, turns, long, tones[r % len(tones)], tuple(d), **k)


# ------------------------------------------------------------------------------------------------ birds

def beak(q, line, tones, ridge=None, edge=None, below=1, bev=.045):
    """a beak in the frame q: line = [(y, z, half its width, half its height), ...] from the root to the tip, every piece narrower and turned to the next; ridge = (tone, how many
    pieces) of the ledge along its top, edge = the same for its cutting edges; below = 1 for the upper beak, -1 for the lower one, whose edge is on top"""
    for i, (a, z) in enumerate(zip(line, line[1:])):
        p, e = A((0, *a[:2])), A((0, *z[:2]))
        d = X.unit(e - p)
        u, w, h = A((0, d[2], -d[1])), (a[2] + z[2]) / 2, (a[3] + z[3]) / 2
        q.bar(p, e, u, w, h, tones[min(i, len(tones) - 1)], cut=(-.08 if i else 0, 1.05), bev=bev if w > .10 else .022)
        if ridge and i < ridge[1]:
            q.bar(p + u * h, e + u * h, u, w * .42, .040, ridge[0], cut=(0, 1.02), lift=.006 * i)
        if edge and i < edge[1]:
            q.bar(p - u * a[3] * .84 * below + SIDE * a[2] * .96, e - u * z[3] * .84 * below + SIDE * z[2] * .96, SIDE, .050, .040, edge[0], twin=True, cut=(0, 1.03))


def breast(clay, lines, gap, tones, light=None, part="Body"):
    """a breast of broad feathers that hang straight down, the upper row on the lower one: lines = [(height, how many), ...], the lowest first, gap = from one to the next,
    tones = (feather, its tip) for one row after the other, light = the tone of the slits between them"""
    for r, (z, count) in enumerate(lines):
        spots = [(i - (count - 1) / 2) * gap for i in range(count)]
        front = [clay.hit(part, (x, -.4, z), (0, -1, 0))[1] for x in spots]
        deep = [min(clay.hit(part, (x, -.4, z - .36), (0, -1, 0))[1], y) for x, y in zip(spots, front)]
        for i, x in enumerate(spots):
            p, low = A((x, front[i] - .02 - .02 * r, z + .20)), A((x, deep[i] - .09, z - .46))
            clay.feather(part, p, low, X.unit((x * .60, -1, 0)), gap * .465, .045, tones[r % len(tones)], ((0, .78, 1), (.73, 1, .62)))
            if light and i < count - 1:
                clay.bar(part + "Glow", p + (gap * .5, .05, -.10), low + (gap * .5, .09, .06), (0, -1, 0), .050, .035, light)


def bird_leg(clay, tag, hip, knee, heel, foot, cloth, skin, claw, s=1.0, long=1.02, w=.155, high=.32, count=7, spur=True, scales=5):
    """a bird's leg in the part Leg<tag>, or also in Shin<tag> when the creature has one: cloth = tones of the feathers (dark, coat, light, tip), skin = (shade, itself, light),
    s = how thick the thigh is against the hawk's, long, w, high = of the toes"""
    L, side = "Leg" + tag, 1 if tag[-1] == "L" else -1
    S = "Shin" + tag if clay.shins else L
    hip, knee, heel, foot = (A(q, float) for q in (hip, knee, heel, (*foot[:2], 0)))
    dark, coat, light, tip = cloth
    out = A((side, 0, 0))
    clay.bar(L, hip + (-.10 * side, .06, .32), knee, out, .56 * s, .42 * s, coat, bev=.08)
    clay.bar(L, hip + (.16 * side, -.02, .10), knee + (.06 * side, 0, .10), out, .44 * s, .36 * s, light, bev=.08)
    down = X.unit(knee - hip) * A((1, .75, 1))
    for r, (k, wide, far, tones) in enumerate(((.92, .47, .52, (coat, tip)), (.56, .58, .58, (coat, light)), (.18, .62, .60, (dark, light)))):
        clay.shingle(L, hip + (knee - hip) * k + (.05 * side, 0, 0), wide * s, wide * 1.12 * s, np.arange(count) * 360 / count + 180 / count * (r % 2), far, tones, down, lift=7)
    clay.add(S, knee, (.25 * s, .27 * s, .25 * s), (20, 0, 0), dark, bev=.05)             # the knee stays closed when the leg bends
    clay.bar(S, knee * .9 + heel * .1, heel, out, .22, .20, skin[0], bev=.04)
    clay.add(S, heel, (.22, .24, .22), (20, 0, 0), skin[1], bev=.05)
    clay.bar(S, heel, foot + (0, 0, .30), out, .17, .165, skin[1], bev=.03)
    for i in range(scales):
        t = .10 + .165 * i * 5 / scales
        clay.add(S, heel * (1 - t) + foot * t + (0, -.15, 0), (.175, .07, .085 * 5 / scales), (-14, 0, 0), skin[2] if i % 2 else skin[1], bev=0)
    if spur:
        clay.lock(S, [heel + (0, .14, .02), heel + (0, .42, .06), heel + (0, .58, .28)], (0, -.5, 1), .085, .06, (claw,), slim=(1, .55))
    clay.talon(S, foot[0], foot[1], skin[1], claw, long=long, w=w, high=high)


def fan(clay, spots, tones, short, shaft=None, part="Tail"):
    """the tail feathers where K.laid has found those of the carved tail: long ones, the middle one on top, short ones over their roots"""
    mid = len([1 for q in spots if q[4] == "feather"]) // 2
    for i, (p, q, up, w, shape) in enumerate(spots):
        off = abs(i // 2 - mid)
        if shape == "feather":
            clay.feather(part, p, q, up, w * .92, .045, tones, ((0, .55, .80), (.50, .84, 1), (.80, 1, .60)), shaft, lift=.05 - .014 * off)
        else:
            clay.feather(part, p, q, up, w * .86, .045, short, ((0, .72, .9), (.66, 1, .58)), lift=.09 - .012 * off)


# ------------------------------------------------------------------------------------------------ drakes and wyverns

def spine(clay, parts, line, radii, tones, back=1, shield=None, scales=None, turns=(50, 92), thorn=None, flat=.72, skip=0):
    """a neck or a tail along a line: two crossed beams for each stretch, a shield under it, scales on its sides, a thorn on its ridge. parts = the part of each stretch; back = 1
    when the line runs away from the head (a tail), -1 when it runs to the head (a neck); tones = (one, the other) in turn; shield = (plate, a second one on it), scales = (one, the other),
    thorn = (height, half its width, tones), skip = the first stretches without one"""
    for i, (a, z) in enumerate(zip(line, line[1:])):
        a, z, part, r = A(a, float), A(z, float), parts[i], radii[i]
        d, m = X.unit(z - a), (a + z) / 2
        side = X.unit(np.cross(d, (0, 0, 1.0))) if abs(d[2]) < .95 else SIDE
        side = side if side[0] * back > 0 else -side        # the ridge stays the same one where a tail comes over the back
        up = np.cross(side, d)
        clay.bar(part, a, z, up, r * .76, r * .98, tones[i % 2], cut=(-.10, 1.12), bev=.07 if r > .45 else 0)
        clay.bar(part, a, z, up, r * .98, r * flat, tones[1 - i % 2], cut=(-.05, 1.05))
        if shield:
            clay.bar(part, a, z, up, r * .60, .10, shield[0], cut=(-.02, .98), lift=-r * .98, bev=.03 if r > .45 else 0)
            if len(shield) > 1:
                clay.bar(part, a, z, up, r * .38, .07, shield[1], cut=(.10, .84), lift=-r * .98 - .07)
        for k, g in enumerate(turns if scales else ()):
            for s in (1, -1):
                o = side * s * math.sin(math.radians(g)) + up * math.cos(math.radians(g))
                clay.hair(part, m + o * r * .97 - d * back * .22, o, d * back, r * .62, np.linalg.norm(z - a) * .92, scales[(i + k) % 2], 7, .05, twin=False)
        if thorn and i >= skip:
            q = thorn[0] * r / radii[0] if len(thorn) < 4 else thorn[0]
            clay.lock(part, [m + up * r * .80, m + up * (r + .40 * q) + d * back * .18 * q, m + up * (r + q) + d * back * .60 * q], side, thorn[1], .065, thorn[2], slim=(1, .5))


def maw(clay, f, j, lip, low, skin, gum, bone, shine, n=(6, 5), fang=.40, tooth=.09):
    """a dragon's open mouth in the frames f and j: lip, low = the edge of the upper and the lower lip on the L side from the front to the corner; skin = (light, coat, shade),
    n = how many teeth in both rows, fang = how long the four large ones are"""
    lip, low = A(lip, float), A(low, float)
    on = lambda line, t: A([np.interp(t, np.linspace(0, 1, len(line)), line[:, i]) for i in range(3)])            # noqa: E731
    for i, (a, z) in enumerate(zip(lip, lip[1:])):
        f.bar(a, z, SIDE, .072, .055, skin[0] if i == 0 else skin[1], twin=True, cut=(-.04, 1.06), bev=.03)
        f.bar(a - (.03, 0, .080), z - (.03, 0, .070), SIDE, .028, .040, gum, twin=True, cut=(0, 1.04))
    wide, long = lip[:, 0].min(), (lip[-1, 1] - lip[0, 1]) / 2
    f.add((0, lip[0, 1] + long, lip[:, 2].mean() - .09), (wide, long, .025), tone=gum, bev=0)
    p = on(lip, .10)
    clay.horn("HeadFace", [f.at(p + q) for q in ((-.015, 0, -.03), (-.01, -.04, -.55 * fang), (-.02, -.02, -fang))], f.R @ A((0, -1.0, 0)), .066 * f.k, (bone,), slim=(1, .5), twin=True)
    for i in range(n[0]):
        t = .24 + .70 * i / max(n[0] - 1, 1)
        f.add(on(lip, t) + (-.02, 0, -.07 - tooth * .8), (.030, .050, tooth * (1 - .07 * i)), (0, 0, -5), bone, twin=True, part="HeadFace", bev=0)
    # the lower jaw: floor, chin, side walls, gum, a tongue of light, teeth
    wide, y0, y1, z = low[:, 0].min(), low[0, 1], low[-1, 1], low[:, 2].mean()
    j.add((0, (y0 + y1) / 2, z - .10), (wide * .96, (y1 - y0) / 2, .085), tone=skin[2])
    j.add((0, y1 - .02, z - .10), (low[-1, 0] * .98, .28, .13), tone=skin[2])
    j.add((0, y0 + .10, z - .07), (low[0, 0] * .92, .17, .11), tone=skin[1], bev=.05)
    for a, e in zip(low, low[1:]):
        j.bar(a - (0, 0, .06), e - (0, 0, .06), SIDE, .070, .050, skin[1], twin=True, cut=(-.04, 1.06), bev=.022)
    j.add((0, (y0 + y1) / 2, z - .010), (wide * .90, (y1 - y0) / 2 - .04, .02), tone=gum, bev=0)
    j.add((0, y0 * .42 + y1 * .58, z + .045), (wide * .60, (y1 - y0) * .32, .035), (-3, 0, 0), shine, part="JawGlow", bev=0)
    j.add((0, y0 * .82 + y1 * .18, z + .050), (wide * .44, (y1 - y0) * .13, .030), (7, 0, 0), shine, part="JawGlow", bev=0)
    p = on(low, .12)
    clay.horn("JawFace", [j.at(p + q) for q in ((-.06, 0, -.02), (-.055, -.03, .50 * fang), (-.06, 0, .88 * fang))], j.R @ A((0, -1.0, 0)), .056 * j.k, (bone,), slim=(1, .5), twin=True)
    for i in range(n[1]):
        t = .30 + .62 * i / max(n[1] - 1, 1)
        j.add(on(low, t) + (-.045, 0, .01 + tooth * .7), (.028, .048, tooth * (.9 - .07 * i)), (0, 0, -6), bone, twin=True, part="JawFace", bev=0)


def on_skin(one, two, t, u, up, billow=.10):
    """a place on the skin that clay.web lays between two fingers, and the way the skin looks there: t = from the hand outwards, u = from one finger to the other"""
    along = lambda line, q: A([np.interp(q, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])       # noqa: E731
    p, q = along(one, t), along(two, t)
    n = X.unit(np.cross(q - p, p - A(one[0], float)))
    n = n if n @ A(up, float) > 0 else -n
    return p + (q - p) * u + n * billow * np.linalg.norm(q - p) * math.sin(math.pi * min(t, .8)) * (1 - abs(2 * u - 1)), n


def bolt(clay, part, pts, n, wide, thick, shine, twin=True):
    """a zigzag of light, thinner to its end"""
    clay.lock(part, pts, n, wide, thick, (shine,), slim=np.linspace(1, .42, len(pts) - 1), twin=twin)


def sail(clay, part, one, two, up, tones, thick=.028, twin=True):
    """a plain skin between two spines: one plank a band, each lighter than the last"""
    along = lambda line, t: A([np.interp(t, np.linspace(0, 1, len(line)), A(line, float)[:, i]) for i in range(3)])       # noqa: E731
    for i, (t0, t1) in enumerate(((.0, .32), (.28, .56), (.52, .80))):
        t = (t0 + t1) / 2
        a, c = along(one, t), along(two, t)
        wide = (np.linalg.norm(along(one, t1) - along(one, t0)) + np.linalg.norm(along(two, t1) - along(two, t0))) / 4
        clay.bar(part, a, c, up, wide, thick, tones[min(i, len(tones) - 1)], lift=-.012 * i, twin=twin)


def skin_wing(clay, root, elbow, wrist, tips, inner, side, skin, hide, claw, r=1.0, torn=(), part="WingL", thumb=None):
    """a wing of skin; its joints are measured by tools/creature_bones.py, so the places stay those of the carved one. tips = the lines of the fingers from the wrist, inner, side =
    the last two edges of the skin; skin = tones from the hand to the edge, hide = (light, coat, shade), claw = tones of a claw from its root, r = how thick the arm is,
    torn = for each skin the shreds beyond its edge as (place between the fingers, length), thumb = the line of the great claw on the wrist. Gives back the skins and the way they look"""
    root, elbow, wrist = (A(q, float) for q in (root, elbow, wrist))
    out = X.unit(np.cross(A(tips[1][-1]) - wrist, A(tips[3][-1]) - wrist))
    skins = [(tips[0], tips[1]), (tips[1], tips[2]), (tips[2], tips[3]), (tips[3], [wrist, *inner]), (inner, side)]
    for i, (a, c) in enumerate(skins):
        clay.web(part, a, c, out, skin if i < 4 else skin[:-1])
        for k, (u, long) in enumerate(torn[i] if i < len(torn) else ()):
            p, n = on_skin(a, c, .66, u, out)
            d = X.unit(on_skin(a, c, .80, u, out)[0] - p)
            wide = np.linalg.norm(on_skin(a, c, .75, 1, out)[0] - on_skin(a, c, .75, 0, out)[0]) * .17
            clay.feather(part, p, p + d * long, n, wide, .030, skin[-3:-1], ((0, .72, 1), (.66, 1, .5)), lift=-.05 - .014 * k, twin=True)
    arm = [root, root * .52 + elbow * .48 + (0, 0, .06), elbow, elbow * .48 + wrist * .52, wrist]
    for i, (a, z) in enumerate(zip(arm, arm[1:])):
        w = r * (.33, .28, .25, .21)[i]
        clay.bar(part, a, z, (0, 1, 0), w, w, hide[1 if i in (1, 2) else 2], twin=True, bev=.06, cut=(-.08, 1.08))
        if i in (0, 2):                                     # the muscle on the front of each bone
            clay.bar(part, a, arm[i + 2], (0, -1, 0), w * .62, w * .50, hide[0], cut=(.16, .80), lift=w * .72, twin=True, bev=.05)
    clay.add(part, elbow, (.29 * r,) * 3, (20, 40, 10), hide[2], twin=True, bev=.06)
    clay.add(part, wrist, (.27 * r,) * 3, (20, 40, 10), hide[0], twin=True, bev=.06)
    for t in tips:
        c = F.curve(t, 3)
        for i, (a, z) in enumerate(zip(c, c[1:])):
            w = r * (.135, .100, .065)[i]
            clay.bar(part, a, z, out, w, w * 1.15, hide[i % 2], twin=True, cut=(-.05, 1.05))
        clay.add(part, c[1], (.14 * r,) * 3, (30, 30, 0), hide[2], twin=True, bev=0)
        d = X.unit(c[3] - c[2])
        clay.horn(part, [c[3] - d * .08, c[3] + d * .22, c[3] + d * .48 + (0, 0, -.06)], out, .085 * r, claw, slim=(1, .5), twin=True)
    if thumb:
        clay.horn(part, thumb, SIDE, .17 * r, (claw[0], *claw), slim=(1, .66, .32), twin=True)
    return skins, out
