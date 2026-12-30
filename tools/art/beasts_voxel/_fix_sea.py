"""_fix_sea: what the audit of 30 December repaired on the creatures of the sea (qa/detail/audit/found_sea.md).
Their heads are smooth (docs/VOXEL_LOOK.md, 8d), but the frame of the eye was still cut into steps: a pile of small boxes round every eye. mount() stands in for it: the eye comes to the skin,
a clean cut rim lies round it like the lids round a real one and runs out into the head, one slim brow bar over it."""
import re
import sys

import numpy as np

import _armoured as R
import _blocks as K
import _fit
import _scaled as S
import _swimmers as W
import beast_facets as F
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import _voxel as V_
from _voxel import pit, unit

A, M = np.array, sys.modules["__main__"]                    # M = _step.py, which runs as the main file
PID = next((a for a in sys.argv[sys.argv.index("--") + 1:] if re.fullmatch(r"[A-Z]\w+", a)), "") if "--" in sys.argv else ""
# rim = how far the rim reaches round the eye, in pixels of its drawing; high = how far it stands out; deep = how far it runs back into the head; brow = (length, height, thickness) against the usual one, 0 = none;
# aim = how much the eye turns to the way the skin looks under it (0 = as its recipe has it); coat = 1: the rim has the plain tone of the coat; lip = how thick the dark line of the mouth is
EYE = {n: {} for n in ("CometTadpole MeteorManta GalaxyShark CrystalWhale LureAngler VortexOctopus SpiralNautilus OracleDolphin StarclawCrab BubblePuffer LanceSwordfish SunrayLionfish SirenManatee "
                       "DaybreakSunfish AlienJelly TwinkleSeahorse WishingStarfish HarlequinShrimp").split()}
EYE["LanceSwordfish"].update(coat=1)
EYE["LanceSwordfish"].update(aim=.3)
EYE["BubblePuffer"].update(aim=.15)
EYE["SpiralNautilus"].update(aim=.2, out=.05)
EYE["VortexOctopus"].update(out=.07)
EYE["WishingStarfish"].update(aim=0, coat=1, rim=.8, high=.6, brow=(.96, .62, .5))
EYE["HarlequinShrimp"].update(aim=0, coat=1, rim=.8)
EYE["DaybreakSunfish"].update(rim=.8)
EYE["AlienJelly"].update(aim=.2)
for n_ in ("OracleDolphin", "SirenManatee"):
    EYE[n_].update(lip=.42, high=.55)


def eye_blocks(e, coat, brow, lid, dark, fall=5, slant=0, s=1.0, almond=True):
    """in place of the one of _step.py: it only notes where the eye is"""
    s *= M.HOW.get("eye", 1)
    if M.HOW.get("fierce"):
        slant, fall = min(slant, -14), min(fall, -16)
    if M.HOW.get("gentle"):
        slant, fall = 0, 9
    M.EYES.append(dict(e=e, coat=coat, brow=brow, lid=lid, dark=dark, fall=fall, slant=slant, s=s))


def aimed(b):
    """an eye that looks to another side than the skin under it stood out of the head like a box: it turns half way to that skin and lies on it"""
    for q in M.EYES:
        e, a = q["e"], EYE[PID].get("aim", .5)
        p = b.pet.parts[e.part]
        if not a or not p.faces:
            continue
        T, k, look = BVHTree.FromPolygons([tuple(v) for v in p.verts], [tuple(f) for f in p.faces]), e.k * q["s"], -A(e.R)[:, 1]
        hits = []
        for x in np.linspace(-.30, .40, 6):
            for z in np.linspace(-.22, .24, 5):
                o = A(e.o) + A(e.R) @ A((x, 0, z)) * k
                h = T.ray_cast(Vector(o + look * k), Vector(-look), 2.2 * k)
                if h[0] is not None:
                    hits.append(tuple(h[0]))
        if len(hits) < 12:
            continue
        H = A(hits)
        c = np.median(H, 0)
        n = np.linalg.svd(H - H.mean(0), full_matrices=False)[2][2]
        n = n if n @ look > 0 else -n
        if n @ look < .5:
            continue
        look = unit(look * (1 - a) + n * a)
        x = unit(np.cross((0, 0, 1.0), look))
        x = x if x @ A(e.R)[:, 0] > 0 else -x
        z = np.cross(look, x)
        z = z if z[2] > 0 else -z
        e.R = np.stack([x, -look, z], 1)
        o = A(e.o)
        e.o = o + look * (float(np.quantile((H - o) @ look, .6)) + M.EYE_Y * k)


def skin_of(parts, name, coat):
    """-> fn(place, the way it looks) = the colour that the skin has there, on a face that looks nearly the same way. coat = its colour: lips, spots and bands are none of it"""
    p, hue = parts[name], unit(M.flat(coat) if len(coat) == 5 else A(coat[1], float))
    V = A([tuple(q) for q in p.verts])
    P, N, C = [], [], []
    for f, c in zip(p.faces, p.cols):
        q = V[list(f)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if np.linalg.norm(n) > .02:                         # not the slivers of a mark
            P.append(q.mean(0)), N.append(unit(n)), C.append(np.reshape(c, (-1, 3)).mean(0))
    P, N, C = A(P), A(N), A(C)
    far = np.linalg.norm(C / (np.linalg.norm(C, axis=1, keepdims=True) + 1) - hue, axis=1)
    lit = C.sum(1)
    keep = (far < max(.16, np.quantile(far, .15))) & (lit > .45 * np.median(lit[far < max(.16, np.quantile(far, .15))]))         # nostrils and pits have the hue of the coat, only dark
    P, N, C = P[keep], N[keep], C[keep]

    def tone(p, n, k):
        d = np.linalg.norm(P - p, axis=1) / k + 1.1 * (1 - N @ n)
        return np.median(C[np.argsort(d)[:5]], 0)
    return tone


def mount(b, e, own):
    parts = b.pet.parts
    rows, px, z0 = M.drawing(e)
    look, o, k, R, n = -e["R"][:, 1], e["o"], e["k"], e["R"], len(rows[0])
    at = lambda x, z, d: o + R @ A(((x - n / 2) * px + .05, M.EYE_Y - d, z0 - z * px)) * k                    # noqa: E731
    low, rim = pit(rows)
    c = (rim.min(0) + rim.max(0)) / 2
    m = np.roll(rim, -1, 0) - rim
    m = np.stack([m[:, 1], -m[:, 0]], 1) / np.hypot(*m.T)[:, None]
    m = m + np.roll(m, 1, 0)
    m = m / (m ** 2).sum(1, keepdims=True) * 2
    m = m if ((rim - c) * m).sum() > 0 else -m
    out = lambda w: rim + m * w                                                                                # noqa: E731
    up = np.clip((c[1] - rim[:, 1]) / np.ptp(rim[:, 1]) * 2, -1, 1)                                             # 1 = over the eye, -1 = under it
    H, W = own.get("high", 1) * (.115 + .035 * up), own.get("rim", 1.0)
    skin = skin_of(parts, e["part"], e["coat"])
    if own.get("coat"):
        plain = M.flat(e["coat"]) if len(e["coat"]) == 5 else A(e["coat"][1], float)
        skin = lambda p, n, k: plain * (.92 + .14 * n[2])                                                       # noqa: E731
    walls = [(low, 0 * H - .02, rim, H, True), (rim, H, out(1.2 * W), H - .012, False), (out(1.2 * W), H - .012, out(3.1 * W), H - .16, False), (out(3.1 * W), H - .16, out(5.2 * W), H - .62 * own.get("deep", 1), False)]
    polys = []
    for p, h, q, g, inner in walls:
        for j in range(len(rim)):
            i = (j + 1) % len(rim)
            f = A([at(*p[j], h[j]), at(*p[i], h[i]), at(*q[i], g[i]), at(*q[j], g[j])])
            v = np.cross(f[1] - f[0], f[2] - f[0]) + np.cross(f[2] - f[0], f[3] - f[0])
            f, v = (f, unit(v)) if v @ look > 0 else (f[::-1], -unit(v))
            t = skin(f.mean(0), v if not inner else look, k)
            if inner:                                       # the wall under the brow lies in the dark, the lower lid catches the light
                w = v @ R[:, 2]
                t = t * (1.06 if w > .30 else .50 if w < -.30 else .72)
            polys.append((f, t, 0))
    f = A([at(*p, -.012) for p in low])                     # its dark floor: nothing of the skin or of what lies behind it looks through beside the drawing
    polys.append((f if np.cross(f[1] - f[0], f[3] - f[0]) @ look > 0 else f[::-1], skin(f.mean(0), look, k) * .40, 0))
    M.write(b, e["part"], polys)
    if own.get("brow", 1) and e["brow"]:
        long, wide, thick = own.get("brow", (1, 1, 1)) if own.get("brow", 1) != 1 else (1, 1, 1)
        tone = M.flat(e["brow"]) if len(e["brow"]) == 5 else A(e["brow"][1], float)
        for a, z in [(A((-1.6, 1.9)), A((n + 1.6, -2.5)))] if rows is M.FIERCE else [(A((n / 2 - .4 * e_, 1.2)), A((n / 2 + e_ * 8.6, -3.4))) for e_ in (1, -1)] if rows is M.GREAT else [(A((-.6, -2.3)), A((n + 1.2, -1.1)))]:
            bar(b, e, at, a, z, tone, H.max(), long, wide, thick)


def bar(b, e, at, a, z, tone, top, long, wide, thick):
    mid = (a + z) / 2
    a, z = mid + (a - mid) * long, mid + (z - mid) * long
    w = unit(z - a)
    s = A((w[1], -w[0])) if w[0] > 0 else A((-w[1], w[0]))                                                  # up in the picture
    rings, look, R = [], -e["R"][:, 1], e["R"]
    gentle = M.HOW.get("gentle")
    for t, r in ((0, .62), (.10, 1.0), (.55, .86), (.88, .50), (1, .14)) if not gentle else ((0, .35), (.18, .8), (.5, 1.0), (.82, .8), (1, .35)):
        p = a + (z - a) * t + s * (0 if not gentle else 4 * t * (1 - t) * .55)
        r *= wide * (1.25 if not gentle else .75)
        d = top + .10 * thick * (1 - .35 * t)
        rings.append([at(*(p + s * u * r), g) for u, g in ((-1, top - .10), (-1, d - .045), (-.35, d), (.55, d - .02), (1, d - .075), (1, top - .16))])
    rings, brow = A(rings), []
    o_ = rings.mean((0, 1))
    for i in range(len(rings) - 1):
        for j in range(6):
            f = A([rings[i][j], rings[i][(j + 1) % 6], rings[i + 1][(j + 1) % 6], rings[i + 1][j]])
            v = unit(np.cross(f[1] - f[0], f[2] - f[0]) + np.cross(f[2] - f[0], f[3] - f[0]))
            f, v = (f, v) if v @ (f.mean(0) - rings[i:i + 2].mean((0, 1))) > 0 else (f[::-1], -v)
            brow.append((f, tone * (.80 + .16 * max(v @ look, 0) + .18 * v[2]), 0))
    for f in (rings[0], rings[-1]):
        v = np.cross(f[1] - f[0], f[2] - f[0])
        brow.append((f if v @ (f.mean(0) - o_) > 0 else f[::-1], tone * .85, 0))
    M.write(b, e["part"], brow)


def draw_eyes(b, was=getattr(M, "draw_eyes", None)):
    aimed(b)
    mine, outs, buried = M.eyes_of(), [], M.buried

    def noted(*a):
        outs.append(buried(*a) + EYE[PID].get("out", .02))
        return outs[-1]
    M.buried = noted
    was(b)
    for e, out in zip(mine, outs):
        mount(b, dict(e, o=e["o"] - e["R"][:, 1] * out), EYE[PID])


def teeth(f, part, line, count, wide, long, tone, down=(0, 0, -1), out=(1, -.6, 0), flat=.60, lean=0.0, grow=(.62, 1), hook=.10):
    """the kit's own, but the roots stay behind the lip: they looked out of it as a row of small tabs"""
    c = F.curve(line, 40)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    for i in range(count):
        at = lambda e: A([np.interp((i + .5 + e) / count * far[-1], far, c[:, j]) for j in range(3)])           # noqa: E731, B023
        p, o = at(0), unit(np.cross(at(.4) - at(-.4), (0, 0, 1.0)))
        o = o if o @ A(out, float) > 0 else -o
        k = grow[0] + (grow[1] - grow[0]) * i / max(1, count - 1)
        d, l, w = unit(A(down, float) + o * lean), long * k, wide * k
        p = p - o * (w * flat + .035)
        W.tube(f, [p - d * (.14 if d[2] < 0 else .08), p + d * l * .42 + o * hook * .3 * l, p + d * l * 1.04 - o * hook * l], [(w, w * flat), (w * .74, w * flat * .84), (w * .07, w * flat * .12)], o, tone, part=part, n=4)


def tube(self, part, line, sizes, *a, was=getattr(M, "tube", None), **k):
    if self.__dict__.get("maker") == "lipline" and self.__dict__.get("deep"):
        sizes = [(p * EYE[PID].get("lip", .8), q * EYE[PID].get("lip", .8)) for p, q in sizes]
    return was(self, part, line, sizes, *a, **k)


def scaled_teeth(q, part, rows, tone, way=-1, other=None, was=S.teeth):
    was(q, part, [(max(x - .045, .02), y + .035, z, long, r) for x, y, z, long, r in rows], tone, way, other)


def knee(clay, part, h, k, f, r, tone, twin=False):
    """the joint of a crab's leg was a block with round edges; without its edges it was a cube that stood on a corner. Now it is a cut ball"""
    d, u = unit(unit(k - h) + unit(f - k)), unit(unit(k - h) - unit(f - k))
    clay.tube(part, [k + d * r * t for t in (-1.0, -.66, 0, .66, 1.0)], [(r * q, r * q * 1.03) for q in (.50, .90, 1.06, .90, .50)], u, tone, twin=twin)
    return u


if PID in EYE and hasattr(M, "eye_blocks"):
    M.eye_blocks, M.draw_eyes, M.tube, W.teeth, S.teeth = eye_blocks, draw_eyes, tube, teeth, scaled_teeth
if PID in ("StarclawCrab", "HarlequinShrimp"):
    R.knee = knee
_fit.KEEP["StarclawCrab"] = _fit.KEEP["SirenManatee"] = ("ArmL", "ArmR")                # its bracelets were round and tight already


# ------------------------------------------------------------------------------------------------ tools for the things

def drop_if(a, part, which):
    """which(number of faces, middle) = does this hard piece go"""
    ids = [j for q in a.pieces(part) for j in q[0] if which(len(q[0]), q[1])]
    assert ids, "nothing to drop in " + part
    a.out(part, ids)


def loft(a, part, rings, tones, caps=True, soft=False):
    """a closed piece from rings of places; tones = one for every ring, or for every ring one for each corner. Its light comes from the way each face looks; soft = the colour runs along it"""
    P, C = A(rings, float), A(tones, float)
    n, m = P.shape[:2]
    C = np.broadcast_to(C[:, None] if C.ndim == 2 else C, P.shape)
    polys = []
    for i in range(n - 1):
        o = P[i:i + 2].mean((0, 1))
        for j in range(m):
            k = (j + 1) % m
            q, c = A([P[i, j], P[i, k], P[i + 1, k], P[i + 1, j]]), A([C[i, j], C[i, k], C[i + 1, k], C[i + 1, j]])
            polys.append((q, c if soft else np.tile(c.mean(0), (4, 1)), o))
    if caps:
        polys += [(P[0], C[0], P[:2].mean((0, 1))), (P[-1], C[-1], P[-2:].mean((0, 1)))]
    out = []
    for q, c, o in polys:
        v = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
        if np.linalg.norm(v) < 1e-7:
            v = np.cross(q[2] - q[1], q[3] - q[1]) if len(q) > 3 else v
        if np.linalg.norm(v) < 1e-7:
            continue
        v = unit(v)
        q, c, v = (q, c, v) if v @ (q.mean(0) - o) >= 0 else (q[::-1], c[::-1], -v)
        out.append((q, np.clip(c * (.90 + .13 * v[2] - .05 * v[1]), 0, 255), 0))
    M.write(a.b, part, out)


def lock(a, part, path, ups, wide, tones, high=.14, lean=.3, n=11):
    """a long lock that winds: a wedge with a sharp ridge, on both sides, made at n places (V_.blade has four, a wave gets lost in them)"""
    x = np.linspace(0, 1, n)
    p = V_.curve([A(q, float) for q in path], n)
    up = np.stack([np.interp(x, np.linspace(0, 1, len(ups)), c) for c in A(ups, float).T], 1)
    t = unit(np.gradient(p, axis=0))
    k = unit(up - t * (up * t).sum(1, keepdims=True))
    s = np.cross(t, k)
    w = wide * np.interp(x, (0, .14, .55, .82, 1), (.45, 1, .92, .60, .03))[:, None]
    h = high * np.interp(x, (0, .14, .8, 1), (.6, 1, .8, .05))[:, None]
    C = np.stack([np.interp(x, np.linspace(0, 1, len(tones)), c) for c in A(tones, float).T], 1)
    rings = np.stack([p - s * w, p + s * w * lean + k * h, p + s * w, p + s * w * lean - k * h * .8], 1)
    for sg, m in ((1, A((1, 1, 1))), (-1, A((-1, 1, 1)))):
        loft(a, part, rings * m, C, soft=True)


def ribbon(a, part, path, wide, tones, up=(0, 0, 1), curl=40, n=12, thick=.16):
    """a band of cloth that turns as it flies, whole and with a cut end; the one of the carved kit crossed itself and looked torn"""
    c = F.curve([A(p, float) for p in path], n)
    d = unit(np.gradient(c, axis=0))
    u = unit(A(up, float) - d * (d @ A(up, float))[:, None])
    s, rings, cols = np.cross(d, u), [], []
    for i in range(n + 1):
        t = i / n
        g = np.radians(curl) * np.sin(2 * np.pi * t)
        x, y = s[i] * np.cos(g) + u[i] * np.sin(g), u[i] * np.cos(g) - s[i] * np.sin(g)
        w = wide * (.45 + .55 * min(1, 2.4 * t))
        cut = d[i] * wide * 1.0 * (t == 1)
        rings.append([c[i] + x * w, c[i] - cut + y * wide * thick, c[i] - x * w, c[i] - cut - y * wide * thick])
        cols.append([np.interp(t, np.linspace(0, 1, len(tones)), q) for q in A(tones, float).T])
    loft(a, part, rings, cols, soft=True)


# ------------------------------------------------------------------------------------------------ the creatures

def CometTadpole(a):
    """the ring of a hook stood out of its chin like a crumb"""
    a.drop("Jaw", (-.9, -3.2, .7), (-.3, -2.5, 1.5))


def TwinkleSeahorse(a):
    """the golden straps of the wing pods had sunk into the breast, nails stood off the skin like crumbs; the ribbons were torn"""
    drop_if(a, "Body", lambda n, m: n in (72, 56, 44, 20))
    drop_if(a, "Neck", lambda n, m: n == 44)
    a.out("Ribbon", range(len(a.parts["Ribbon"].faces)))
    tones = [(84, 34, 178), (134, 70, 226), (206, 128, 250)]
    ribbon(a, "Ribbon", [(.02, -2.10, 7.92), (.34, -1.72, 8.50), (.80, -1.10, 8.74), (1.22, -.45, 8.72), (1.72, .10, 9.20)], .25, tones)
    ribbon(a, "Ribbon", [(-.02, -2.08, 7.90), (-.40, -1.74, 8.30), (-.86, -1.16, 8.34), (-1.24, -.50, 8.20), (-1.70, .02, 8.56)], .25, tones)


FIGURE = ((-.35, 3.95), (.15, 3.55), (.70, 3.72), (1.05, 3.30), (.55, 2.98), (.15, 3.55)), ((1.05, 3.30), (1.60, 3.42))


def GalaxyShark(a):
    """the star sign on its flanks stood off the body on one side and lay inside it on the other: it runs a little above the skin now, along it, bars and stars with a back of their own, so that it is whole
    from every side; the ring goes through the edge of the fin"""
    drop_if(a, "BodyGlow", lambda n, m: n in (264, 16))
    drop_if(a, "Body", lambda n, m: n == 46 and m[0] > .6 and m[1] > .9)       # barnacles that sat in the middle of the sign
    T = _fit.tree(a, ["Body"])
    light = a.parts["BodyGlow"].glow
    for s in (1, -1):
        def hit(p, s=s):
            h = T.ray_cast(Vector((4 * s, *p)), Vector((-s, 0, 0)))
            return A(tuple(h[0])), A(tuple(h[1])) * (1 if h[1][0] * s > 0 else -1)

        def at(p, lift):                                    # over the skin, along the way it looks round about there: the edges of its facets do not break a line
            near = [hit(A(p) + d) for d in A([(0, 0), (.14, 0), (-.14, 0), (0, .14), (0, -.14)])]
            n = unit(np.sum([k for _, k in near], 0))
            return near[0][0] + n * lift, n
        place = lambda p: A(p) * (1.02, .98) + (.38, -.02)                                                        # noqa: E731    clear of the fin behind the jaw
        for line in FIGURE:
            for p, q in zip(line, line[1:]):
                p, q, rings = place(p), place(q), []
                for t in np.linspace(0, 1, 9):
                    c, n = at(p + (q - p) * t, .085)
                    d = unit(at(p + (q - p) * min(1, t + .1), .085)[0] - at(p + (q - p) * max(0, t - .1), .085)[0])
                    x = np.cross(d, n)
                    rings.append([c + n * .022, c + x * .022, c - n * .022, c - x * .022])
                loft(a, "BodyGlow", rings, [light] * 9)
        for p, r in zip(dict.fromkeys(FIGURE[0] + FIGURE[1]), (.30, .15, .19, .23, .14, .18)):
            c, n = at(place(p), .10)
            u = unit(A((0, 0, 1.0)) - n * n[2])
            x = np.cross(u, n)
            tips = [c + (x * np.sin(g) + u * np.cos(g)) * (r if k % 2 == 0 else r * .27) for k, g in enumerate(np.arange(8) * np.pi / 4)]
            for h in (.09, -.05):
                M.write(a.b, "BodyGlow", [(q if np.cross(q[1] - q[0], q[2] - q[0]) @ n * h > 0 else q[::-1], light, 0) for q in (A([c + n * h, tips[k], tips[(k + 1) % 8]]) for k in range(8))])
    a.move("Body", (-.2, 1.1, 4.8), (.2, 1.6, 5.5), by=(0, -.13, 0))


def LureAngler(a):
    """rivets without a plate round its eyes"""
    drop_if(a, "Head", lambda n, m: n == 44 and m[2] < 4.4)


def nudge(a, part, by):
    """by(middle) = how far each hard piece of a part goes"""
    p = a.parts[part]
    for ids, mid, *_ in a.pieces(part):
        for i in {i for j in ids for i in p.faces[j]}:
            p.verts[i] = Vector(A(tuple(p.verts[i])) + by(mid))


def VortexOctopus(a):
    """the golden brow lay on the old frames of the eyes and had sunk into the forehead; both raised arms and the planet stood before the eyes: they rise beside the hood now (B/VortexOctopus.py)"""
    a.move("Head", (-.3, -1.8, 4.3), (.3, -1, 5.3), by=(0, -.24, -.06), size=.90, about=(0, -1.5, 5.0))
    a.move("HeadGlow", (-.3, -1.8, 4.7), (.3, -1.4, 5.3), by=(0, -.24, -.06), size=.90, about=(0, -1.5, 5.0))
    a.lift("Planet", (.04, 2.33, .02), size=.92)
    a.new["Planet"]["spots"].update(Tip1=A(tuple(a.b.emit["Tip1"])) + (.17, 2.30, 0), Tip8=A(tuple(a.b.emit["Tip8"])) + (-1.50, .65, .75))      # the effects at the tips go with the arms


def SpiralNautilus(a):
    """the light in its beak bulged out on both sides like a coin; the claws of the two long arms stood before the beak"""
    for n in ("Tentacle1", "Tentacle5"):                    # its cups and claws go down with the arm (B/SpiralNautilus.py)
        a.move(n, by=(0, 0, -.42))
    low = lambda y, drop: A((0, 0, -drop * float(np.interp(-y, (2.75, 3.75, 4.85, 5.55, 6.05), (0, .25, .70, .95, 1)))))       # noqa: E731
    for n, drop, e in (("Tentacle6", 1.35, "Blade6"), ("Tentacle7", 1.95, "Blade7")):
        nudge(a, n, lambda m, drop=drop: low(m[1], drop))
        next(iter(a.new.values())).setdefault("spots", {})[e] = A(tuple(a.b.emit[e])) + low(-9, drop)
    a.move("HeadGlow2", (-.4, -2.95, 2.4), (.4, -2.2, 3.0), size=(.32, .7, .42), by=(0, -.14, -.02))


def BubblePuffer(a):
    """the foremost bosses lay so deep in the skin that only their edges looked out, like cracks"""
    drop_if(a, "Body", lambda n, m: n == 44 and m[1] < -.4)


def StarclawCrab(a):
    """a boss on each elbow, half sunk"""
    drop_if(a, "ArmL", lambda n, m: n == 44 and m[2] < 2)
    drop_if(a, "ArmR", lambda n, m: n == 44)


def LanceSwordfish(a):
    """its lance looked like crumpled paper: a clean twisted horn now, white ridges with gold between them, the band of water and the band of light run round it; the ribbons are whole;
    the cage of small plates under its belly is gone"""
    drop_if(a, "Body", lambda n, m: n in (86, 44, 14) and abs(m[0]) < .7 and m[2] < 2.8)
    p = a.parts["Lance"]
    long = next(q for q in a.pieces("Lance") if len(q[0]) == 274)
    V = np.unique(_fit.verts(a, "Lance", long[0]).round(4), axis=0)
    drop_if(a, "Lance", lambda n, m: n in (274, 64))
    d = np.linalg.svd(V - V.mean(0), full_matrices=False)[2][0]
    d = d if d[1] < 0 else -d
    t = (V - V.mean(0)) @ d
    o = V.mean(0) + d * t.min()
    o[0], d = 0, unit(d * (0, 1, 1))
    far = float(np.ptp(t))
    x, z = A((1.0, 0, 0)), np.cross(d, (1.0, 0, 0))
    wide = lambda u: .45 * (1 - u) ** .85 + .02                                                                 # noqa: E731
    rings, cols = [], []
    for u in np.linspace(0, 1, 36):                         # three ridges that wind round it: the corners go along with them, so every edge is clean
        g = np.arange(12) * np.pi / 6 + u ** .85 * 2 * np.pi * 1.5
        r = wide(u) * np.tile((1.24, 1.02, .82, .86), 3)
        rings.append(o + d * far * u + (np.cos(g) * r)[:, None] * x + (np.sin(g) * r)[:, None] * z)
        cols.append(np.tile([(255, 255, 255), (232, 238, 252), (240, 176, 56), (240, 176, 56)], (3, 1)))
    loft(a, "Lance", rings, cols)
    for n, g0, turns, w, tones in (("Wake", 0.0, 1.6, .15, [(30, 90, 230), (90, 170, 255), (196, 232, 255)]), ("WakeGlow", np.pi, 1.6, .075, [a.parts["WakeGlow"].glow] * 2)):
        a.out(n, a.pick(n, (-9, -9, -9), (9, 9, 9)) if n == "Wake" else [j for q in a.pieces(n) if len(q[0]) == 172 for j in q[0]])
        rings, cols = [], []
        for u in np.linspace(0, 1, 26):
            h, g = .10 + .62 * u, g0 + turns * 2 * np.pi * u
            c, out = o + d * far * h, x * np.cos(g) + z * np.sin(g)
            r, q = wide(h) * 1.2 + .20, w * np.sin(np.pi * min(1, .08 + .92 * u)) ** .6
            rings.append([c + out * r - d * q, c + out * (r + .05), c + out * r + d * q, c + out * (r - .05)])
            cols.append([np.interp(u, np.linspace(0, 1, len(tones)), k) for k in A(tones, float).T])
        loft(a, n, rings, cols)
    royal, silver = [(20, 34, 130), (40, 90, 226), (110, 176, 255)], [(150, 172, 226), (206, 222, 250), (255, 255, 255)]
    for n in ("Sail", "Pennon"):
        drop_if(a, n, lambda n, m: n == 92)
    ribbon(a, "Sail", [(0, 1.98, 8.36), (.14, 2.66, 8.34), (-.14, 3.40, 7.86), (.06, 4.16, 7.70)], .22, royal, (1, 0, .2))
    ribbon(a, "Sail", [(0, 4.52, 7.24), (.12, 5.06, 7.16), (-.12, 5.66, 6.74), (.05, 6.30, 6.60)], .22, silver, (1, 0, .2))
    for s, c in ((1, royal), (-1, silver)):
        ribbon(a, "Pennon", [(.34 * s, -.30, 5.06), (1.00 * s, .80, 5.00), (.95 * s, 1.95, 4.40), (1.45 * s, 3.00, 4.22), (1.40 * s, 4.10, 3.50)], .28, c)


def plates(a, part, count, gap=.02, bend=1.0):
    """every small plate of so many faces (with its light) is bent over the skin under it"""
    for q in a.pieces(part):
        if len(q[0]) == count:
            _fit.wrap(a, part, q[1] - .12, q[1] + .12, on=[part], gap=gap, bend=bend)


def OracleDolphin(a):
    """the third eye had sunk into the forehead, the windows into the flanks, the ring round its neck into the neck"""
    out = K.turn((10, 0, 0)) @ unit((0, -.80, .60))
    for n in ("Head", "HeadGlow"):
        a.move(n, (-.3, -4, 4.8), (.3, -3.3, 6), size=.84, about=(0, -3.70, 5.42), by=(0, .10, .04))
    _fit.wrap(a, "Head", (-.3, -4, 4.8), (.3, -3.2, 6), out=out, on=["Head"], gap=.02, down=(0, -.6, -.8))
    plates(a, "Body", 72, gap=-.09)
    a.move("Neck", size=1.09)


def SirenManatee(a):
    """its hair hung down in flat strips side by side like a curtain: wavy locks now, each a hard wedge with a ridge and a point, dark at the crown, light at the tips, some of them rose;
    the bracelets lay inside the arms, only bows of them looked out"""
    a.out("Hair", range(len(a.parts["Hair"].faces)))
    blue, rose = [(26, 54, 178), (28, 104, 226), (56, 176, 244), (150, 226, 255), (232, 250, 255)], [(168, 26, 106), (234, 60, 138), (250, 118, 178), (255, 178, 210), (255, 232, 242)]
    r = np.random.default_rng(7)
    for lay, n, wide, high in ((0, 7, .37, .16), (1, 6, .25, .15)):
        for i in range(n):
            u = (i + .5 * lay) / 6                          # 0 = beside the face, 1 = the outermost
            e, wy, wz = -.17 * lay, .20 * np.sin(2.1 * i + 1.3 * lay), .20 * np.cos(1.7 * i + lay)
            end = 3.35 + 1.75 * u + .9 * lay + r.uniform(-.25, .25)
            m = 7.4 - end
            p = [(.30 + .25 * u, -1.70 + .50 * u + e, 8.95 + .10 * lay), (1.12 + .32 * u + .10 * lay, -1.80 + .52 * u + e, 8.62 + .10 * u + .10 * lay), (1.50 + .62 * u, -1.80 + .50 * u + e + wy, 7.50), (1.55 + .95 * u + .10 * wz, -1.86 + .48 * u + e - wz, 7.4 - m * .32),
                 (1.62 + 1.15 * u, -1.92 + .44 * u + e - wy, 7.4 - m * .62), (1.74 + 1.32 * u, -1.98 + .40 * u + e + wz, end + .42), (2.10 + 1.45 * u, -2.14 + .36 * u + e, end - .10)]
            lock(a, "Hair", p, [(.3, -.4, 1), (.6, -.4, .8), *[(.80, -.62, .12)] * 5], wide * r.uniform(.92, 1.08), rose if (2 * i + lay) % 5 in (1, 3) else blue, high, .35 if i % 2 else -.35)
    for part in ("ArmL", "ArmR"):
        for q in a.pieces(part):
            if len(q[0]) == 96:
                a.move(part, q[1] - .05, q[1] + .05, size=1.13)
        a.move(part, (-2, -2.7, 4.2), (2, -2.2, 4.5), by=(0, 0, .05))


def DaybreakSunfish(a):
    """the enamel on its cheeks and the windows of its flanks were half sunk"""
    for s in (1, -1):
        a.move("Head", (.7 if s > 0 else -1.4, -3.4, 4.2), (1.4 if s > 0 else -.7, -2.9, 5.2), by=A((.45 * s, -.75, .05)) * .20)


def SunrayLionfish(a):
    """one of the small suns that circle it stood right before its eye: it hovers over its brow now, a crown of its own, and moves with the head"""
    a.take("Sunlet", "Motes", (1.2, -2.9, 4.6), (2.0, -2.3, 5.4), parent="Head", motion="reign")
    a.lift("Sunlet", (-1.58, 1.25, 1.20), (0, 0, -27), 1.0)


def SaucerSquid(a):
    """its one great eye was a black tile that stood off before the lens: it is as large as the lens now and lies in it, under the heavy lid"""
    by = A((0, .40, .02))
    for n in ("EyeL", "EyeLGlow", "LidL"):
        for v in a.parts[n].verts:
            v[:] = A(tuple(v)) + by
    look, at = a.parts["LidL"].way
    a.parts["LidL"].way = look, A(at) + by
    a.move("BodyFace", (-1.2, -3, 4.4), (1.2, -2, 6.6), by=by)


def AlienJelly(a):
    """two loose panes stood in the empty dome"""
    drop_if(a, "Body", lambda n, m: n == 32 and np.hypot(*m[:2]) > .5)
    for s, n in ((1, "Tentacle1"), (-1, "Tentacle2")):      # the scythes of the two front arms stood before the eyes
        a.move(n, (1.5 if s > 0 else -3, -3.2, 1.6), (3 if s > 0 else -1.5, -1.8, 4.2), size=.66, about=(1.80 * s, -2.05, 1.85), by=(.05 * s, -.02, 0))


ALL = {f.__name__: f for f in (CometTadpole, TwinkleSeahorse, GalaxyShark, LureAngler, VortexOctopus, SpiralNautilus, StarclawCrab, LanceSwordfish, BubblePuffer, OracleDolphin, SirenManatee, DaybreakSunfish, SunrayLionfish,
                               SaucerSquid, AlienJelly)}
HAIR, OWN = {}, dict(SaucerSquid=dict(great=1, eye=1.12), AlienJelly=dict(eye=1.6))
