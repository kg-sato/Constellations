"""film_clouds (owner, 2026-12-22: "the model for the clouds in the intro aswell as cutscenes looks poor at certain angles, make
sure its filled and not overlapped"): the clouds of all films, heaps of soft-edged blocks fused into closed skins (blockkit).
    blender -b --factory-startup -t 4 -P tools/art/film_clouds.py -- [name ...] [render]
writes assets/models/Cutscene/FilmClouds.glb + .json; `python tools/cutscene_swap.py FilmClouds` installs it. White heads and
violet feet, and the light of the cover's clouds baked into them (blockkit.lit; owner, 2026-12-23: "I really liked that look of
the clouds"): the game's Part.Color makes them day, dusk or storm. Blender studs: front -Y, up +Z."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

from blockkit import OUT, Heap, export, lit, split  # noqa: E402

DAY = ((160, 172, 242), (216, 226, 254), (222, 229, 255), (255, 255, 255))      # foot low, foot high, head low, head high
DUSK = ((150, 120, 224), (206, 184, 246), (214, 194, 250), (255, 254, 255))     # under a golden light: rose and violet below


def mix(a, b, k):
    k = min(max(k, 0), 1)
    return tuple(a[i] * (1 - k) + b[i] * k for i in range(3))


def air(pal, H, base=0.0, up=1.7):
    """a block's foot and head by how high in the cloud it lies"""
    def f(c, z0, z1):
        k = (c[2] - base) / H
        return mix(pal[0], pal[1], k), mix(pal[2], pal[3], k * up)
    return f


DEEP = ((136, 110, 212), (186, 164, 238))          # the body behind the billows: the shade between them


class Pile:
    """puts turned blocks of uneven size into a heap"""
    def __init__(self, tone, seed, tilt=9, bevel=.18, flip=False):
        self.h, self.r, self.tilt, self.side = Heap(tone, bevel), np.random.default_rng(seed), tilt, -1 if flip else 1

    def put(self, x, y, z, s, k=(1, 1, 1), tone=None):
        r, t = self.r, self.tilt
        q = [s * k[i] * r.uniform(.91, 1.09) for i in range(3)]
        self.h.add((self.side * x, y, z), q, (r.uniform(-.4, .4) * t, r.uniform(-.5, .5) * t, r.uniform(-1, 1) * t), tone)

    def mesh(self):
        return self.h.mesh()


def cumulus(L, D, H, seed, pal=DAY, flip=False, n=None):
    """a cloud of its own: tall blocks off the middle, lower and smaller to the ends, a row in front and one behind, a belly"""
    p = Pile(air(pal, H), seed, flip=flip)
    r = p.r
    n = n or max(5, int(round(L / H * 2.2)))
    for i in range(n):
        u = -1 + 2 * (i + .5) / n
        env = 1 - .74 * abs(u - .16) ** 1.15 if L < 4 * H else .62 + .3 * np.sin(i * 2.4 + seed) - .3 * abs(u) ** 6
        s = H * env * .74
        x = u * (L - s) / 2
        p.put(x, r.uniform(-.08, .1) * D, H * .1 + s * .5, s, (1.05 if L < 4 * H else 1.3, .95, 1.05))
        if env > .7:
            t = s * r.uniform(.56, .66)
            p.put(x + r.uniform(-.2, .2) * s, r.uniform(-.08, .08) * D, H * .1 + s + t * .12, t)
    for sy in (-1, 1):
        m = n + 1
        for i in range(m):
            u = -1 + 2 * (i + .5 + r.uniform(-.2, .2)) / m
            env = 1 - .7 * abs(u - .16) ** 1.2 if L < 4 * H else .9 - .4 * abs(u) ** 4
            s = H * env * r.uniform(.34, .48)
            p.put(u * (L - s) / 2 * .96, sy * (D / 2 - s * .45) * (.55 + .45 * env), H * r.uniform(.2, .34) * (.6 + .4 * env), s, (1.12, 1, .95))
    for i in range(max(3, n // 2)):
        u = -.75 + 1.5 * (i + .5) / max(3, n // 2)
        s = H * (1 - .5 * abs(u)) * .42
        p.put(u * L / 2, r.uniform(-.1, .1) * D, H * .06, s, (1.7 if L < 4 * H else 2.6, 1.5, .5))
    return p.mesh()


def wad(seed):
    """a loose lump, about 10 x 9 x 7"""
    p = Pile(air(DAY, 6, 0), seed, tilt=16, bevel=.14)
    for x, y, z, s in ((0, 0, 3.2, 5.4), (-2.7, -.6, 2.4, 3.8), (2.8, .5, 2.6, 4.2), (.5, -2.3, 3.6, 3.3), (-.4, 2.2, 2.2, 3.7)):
        p.put(x, y, z, s)
    return p.mesh()


def head(p, c, s, out, n=(6, 2), k=(.42, .62), sq=(1, 1, 1), small=(1, 1, 1)):
    """one billow: a big block with smaller ones growing out of the side that looks along `out`, smaller ones again out of those"""
    r = p.r
    out = np.array(out, float) / np.linalg.norm(out)
    c, sq = np.array(c, float), np.array(sq, float)
    p.put(*c, s, sq)
    turn = r.uniform(0, 7)
    for i in range(n[0]):
        z = 1 - (i + .5) / n[0] * 1.05                            # an even spread over the half that faces out
        a = turn + i * 2.39996
        e1 = np.cross(out, (0, 0, 1) if abs(out[2]) < .9 else (1, 0, 0))
        e1 /= np.linalg.norm(e1)
        d = z * out + max(0, 1 - z * z) ** .5 * (np.cos(a) * e1 + np.sin(a) * np.cross(out, e1))
        t = s * r.uniform(*k)
        q = c + d / np.abs(d).max() * s * sq * .5 * r.uniform(.86, 1.0)
        if n[1]:
            head(p, q, t, d + .5 * out, (n[1], 0), k)
        else:
            p.put(*q, t, small)


def tower(seed, W=232.0, D=108.0, H=272.0):
    """a wall of the canyon: billows on billows, wide at the foot, heads on top; its near side is the rich one"""
    p = Pile(air(DUSK, H, 0, 1.2), seed, tilt=9)
    r = p.r
    lean = r.uniform(-.08, .08)
    for z, w, n in ((.02, .92, 3), (.27, .86, 3), (.52, .66, 2), (.76, .42, 1)):      # the body behind the billows
        p.put(lean * z * W, .2 * D, z * H, 1, (W * w * .74, D * .44, H * .32), DEEP)
        for i in range(n):
            u = (-1 + 2 * (i + .5) / n) * (1 if n > 1 else 0) + r.uniform(-.08, .08)
            s = min(W * w / n, H * .3) * r.uniform(1, 1.12)
            head(p, (u * W * w / 2 * .86 + lean * z * W, -D * (.14 - .1 * z), (z + r.uniform(-.02, .05)) * H), s, (u * .8, -1, .45), (5, 1) if (i + int(z * 9)) % 2 else (6, 0), (.4, .56))
    head(p, (lean * W, 0, H * .92), W * .2, (0, -.4, 1), (5, 0))
    for s in (-1, 1):                                           # the sides and the back: plainer
        head(p, (s * W * .38, D * .12, H * .14), H * .24, (s, .4, .3), (3, 0))
        head(p, (s * W * .26 + lean * W * .5, D * .16, H * .48), H * .22, (s, .6, .4), (2, 0))
        head(p, (s * W * .2, D * .3, H * .24), H * .28, (s * .3, 1, .4), (3, 0))
    return p.mesh()


def thunderhead():
    """the storm at the canyon's end, 1385 wide: a broad foot, a neck, a wide anvil"""
    W, D, H = 1385.0, 312.0, 738.0
    p = Pile(air(DUSK, H, 0, 1.05), 11, tilt=8, bevel=.16)
    r = p.r
    for z, w, n, tall in ((.06, .74, 4, .3), (.3, .5, 3, .34), (.55, .44, 2, .34), (.8, .84, 5, .2)):
        p.put(0, .1 * D, z * H, 1, (W * w * .84, D * .5, H * tall), DEEP)
        for i in range(n):
            u = -1 + 2 * (i + .5) / n + r.uniform(-.06, .06)
            s = min(W * w / n, H * .3) * r.uniform(.86, 1)
            head(p, (u * W * w / 2 * .92, -D * .14, (z + r.uniform(-.02, .03)) * H), s, (u * .7, -1, .4), (5, 0) if i % 2 else (5, 1), sq=(1.2, 1, .95))
    for i in range(6):
        u = -1 + 2 * (i + .5) / 6
        head(p, (u * W * .4, 0, H * r.uniform(.89, .93)), H * .13, (u * .3, -.4, 1), (5, 0), sq=(1.3, 1, .8))
    for i in range(5):
        u = -1 + 2 * (i + .5) / 5
        p.put(u * W * .3, D * .36, H * (.1 + .7 * ((i * .618) % 1)), H * .24)
    return p.mesh()


def sea(A=300.0, seed=5, mounds=7, small=5, low=3, n=(5, 0)):
    """a tile of the cloud sea: mounds of blocks standing out of a floor, more hanging below it. What crosses the edge comes in
    again on the other side, then the tile is cut square, so tiles fit side by side"""
    p = Pile(air(DUSK, 40, -12, 1.15), seed, tilt=10)
    r = p.r
    q = Pile(None, seed)                                        # laid out here first, copied over the edges below
    q.r, q.tilt = r, p.tilt
    spots = []
    while len(spots) < mounds + low:                            # apart from each other, over the edges too
        c = r.uniform(-A / 2, A / 2, 2)
        near = spots[:mounds] if len(spots) < mounds else spots[mounds:]
        if all(np.hypot(*((c - o + A / 2) % A - A / 2)) > A / (mounds if len(spots) < mounds else low) ** .5 * .8 for o in near):
            spots.append(c)
    for i, (x, y) in enumerate(spots):
        up = i < mounds
        s = A / (mounds if up else low) ** .5 * r.uniform(.56, .74)
        t = s * (.5 if up else .34)
        head(q, (x, y, -4 + t * .22 if up else -12), s, (0, 0, 1 if up else -1), (n if i % 2 or n[1] else (n[0] - 1, 1) if n[0] > 4 else n) if up else (3, 0), k=(.4, .56), sq=(1, 1, t / s))
    for _ in range(small):
        s = A * r.uniform(.05, .085)
        q.put(*(r.uniform(-A / 2, A / 2, 2)), s * .2, s)
    p.h.add((0, 0, -9), (A * 1.4, A * 1.4, 10), bevel=0, tone=DEEP)
    for c, size, R, bev, _, _ in q.h.blocks:
        reach = max(size) * .75
        for ox in (-A, 0, A):
            for oy in (-A, 0, A):
                if abs(c.x + ox) - reach < A / 2 and abs(c.y + oy) - reach < A / 2:
                    p.h.blocks.append((c + type(c)((ox, oy, 0)), size, R, bev, None, (1, 1)))
    for a in (0, 1):
        for s in (-1, 1):
            c, k = [0, 0, 0], [A * 4, A * 4, 400]
            c[a], k[a] = s * A, A
            p.h.cut(c, k, bevel=0, tone=((120, 104, 196), (190, 178, 236)))
    v, *rest = p.mesh()
    return (v - np.array((0, 0, 24.0 * A / 300)), *rest)         # its highest heads 24 over its own height, which the films fly over


def wall(D=26.0, seed=4):
    """the wall of cloud he breaks through (Cine/CloudWall), about 340 x 270 studs: 44 lumps that reach into one another, small ones in the middle, those
    at the far side (-Y). Each is a cloud of its own with soft cubes of mixed size on every side, so that a torn rim is cubes too and no cut (29 December;
    before, the lumps were cut to fit, and their cuts were all one saw near the lens). -> [(name, mesh)], each closed all round; 0 = the wall's middle"""
    r = np.random.default_rng(seed)
    ring_of = np.repeat(range(5), (4, 8, 9, 10, 13))             # he and the lens come close to the second and third ring: no big cubes there
    lumps = []                                                  # (x, y, z, size, cubes round it, small ones among those)
    for ring, (rx, rz, n, s, y, m, few) in enumerate(((8, 7, 4, 17, -8, 8, 26), (27, 22, 8, 21, -4, 9, 42), (54, 43, 9, 33, 0, 14, 42), (92, 74, 10, 48, 2, 12, 9), (142, 110, 13, 60, 4, 7, 4))):
        for i in range(n):
            a = (i + .5 * (ring % 2)) / n * 2 * np.pi + .6 + r.uniform(-.07, .07)
            k = r.uniform(.96, 1.04)
            lumps.append((rx * np.cos(a) * k, y + r.uniform(-2, 2), rz * np.sin(a) * k, s, m, few))
    tone = air(DAY, 200, -130, 1.3)
    out = []
    for k, (x, y, z, s, m, few) in enumerate(lumps):
        p = Pile(tone, 100 + k, tilt=14, bevel=.2)
        half = np.array((s * .58, min(D, s * .85) * r.uniform(.38, .46), s * .53))
        p.put(x, y, z, 1, tuple(2 * half * .9))                 # the body, which nobody sees but between two cubes
        turn = r.uniform(0, 7)
        for i in range(m + few):                                # an even spread all round, the small ones in a spread of their own
            crumb = i >= m
            j, n = (i - m, few) if crumb else (i, m)
            u = 1 - (2 * j + 1) / n
            a = turn + (2.1 if crumb else 0) + j * 2.39996
            d = np.array(((1 - u * u) ** .5 * np.cos(a), u, (1 - u * u) ** .5 * np.sin(a)))
            q = d / np.abs(d).max() * half * (r.uniform(.98, 1.24) if crumb else r.uniform(.8, 1.0))
            p.put(x + q[0], y + q[1], z + q[2], s * (r.choice((.13, .19, .26)) * r.uniform(.9, 1.12) if crumb else r.uniform(.42, .58) if ring_of[k] in (0, 1, 4) else r.uniform(.32, .47)))
            if crumb:                                           # a small one has its soft edges from its shading alone: 12 triangles and not 44
                p.h.blocks[-1] = (*p.h.blocks[-1][:3], 0, *p.h.blocks[-1][4:])
        out.append(p.h.mesh())
    return [("T%02d" % (k + 1), m) for k, m in enumerate(out)]


def step():
    """W14, all that is left of the wall before 29 December: the step of cloud a pet stands on in the call back's last picture. Cine/SetsCallBack counts on
    its box, and on a top that is level over 35 of its 43 studs and 21 of its 41"""
    p = Pile(air(DAY, 40, 0), 6, tilt=8, bevel=.16)
    r = p.r
    p.h.add((0, 0, 20), (41, 38, 38), bevel=2.4)
    for i in range(22):                                         # blocks out of its four sides and its foot, none above its top
        a, z = i * 2.39996, r.uniform(2, 30)
        d = np.array((np.cos(a), np.sin(a)))
        q = d / np.abs(d).max() * (17.6, 16.2)
        s = r.uniform(7, 11)
        p.put(q[0], q[1], min(z, 36 - s * .62), s)
    v, *rest = p.mesh()
    lo, hi = v.min(0), v.max(0)
    return ((v - (lo + hi) / 2) / (hi - lo) * (43.4609, 41.0703, 38.67), *rest)


def walled(w, most=26):
    """the wall's light: half as the lumps stand together, half as each floats alone, or what a tear lays bare would be black"""
    both = lit([m for _, m in w], most=most)
    for i, (_, m) in enumerate(w):
        own = lit([m], most=most)[0]
        both[i] = (*both[i][:2], (both[i][2] + own[2]) / 2, both[i][3])
    return both


TILE = 18                                                       # studs that vfx_cloudtile covers (tools/art/vfx_film_tiles.py)


def tiled(path, mine):
    """gives the pieces of the pack for which mine(name) holds a place on the tile of small soft cubes: laid on from the three sides, a corner for each.
    Without the picture they look as before; a film lays it on (MeshPart.TextureID)"""
    import relight as L
    j, blob = L.read(path)
    for i, node in enumerate(j["nodes"]):
        if "mesh" not in node or not mine(node["name"]):
            continue
        for q in j["meshes"][node["mesh"]]["primitives"]:
            a = q["attributes"]
            keys = [k for k in a if not k.startswith("TEXCOORD")]
            data, kinds = {k: L.get(j, blob, a[k]) for k in keys}, {k: j["accessors"][a[k]]["type"] for k in keys}
            f = L.get(j, blob, q["indices"]).astype(int).reshape(-1, 3)
            v = data["POSITION"]
            n = np.abs(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))
            side = np.repeat(n.argmax(1), 3)                    # which way the triangle looks: x, y (up) or z
            both, at = np.unique(np.c_[f.reshape(-1), side], axis=0, return_inverse=True)
            p, s = v[both[:, 0]], both[:, 1]
            uv = np.c_[np.where(s == 0, p[:, 2], p[:, 0]), np.where(s == 1, p[:, 2], -p[:, 1])] / TILE + (.37 * i, .61 * i)
            q["attributes"] = {k: L.put(j, blob, data[k][both[:, 0]], 5126, kinds[k], 34962) for k in keys}
            q["attributes"]["TEXCOORD_0"] = L.put(j, blob, uv, 5126, "VEC2", 34962)
            q["indices"] = L.put(j, blob, at.reshape(-1, 1), 5125, "SCALAR", 34963)
    L.write(path, j, L.pack(j, blob))


MAKE = {"Sea": lambda: sea(), "SeaFar": lambda: sea(seed=9, mounds=5, small=0, low=1, n=(4, 0)), "Tower1": lambda: tower(3), "Tower2": lambda: tower(8),
        "Bank": lambda: cumulus(215, 56, 46, 8), "Puff1": lambda: cumulus(43, 15, 13.2, 3), "Puff2": lambda: cumulus(30.5, 9.5, 7.6, 6, flip=True),
        "Thunderhead": thunderhead, "Wad1": lambda: wad(1), "Wad2": lambda: wad(2), "W14": step}


def light(m):
    """a piece with its light baked in, split as finely as twice its triangles allow: the films show many copies of one"""
    most = np.ptp(m[0], axis=0).max() / 16
    while len(split(m, most)[1]) > 2 * len(m[1]) + 200:
        most *= 1.2
    return lit([m], most=most)[0]


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if a in MAKE] or list(MAKE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts = [{"name": n, "mesh": light(MAKE[n]())} for n in names]
    if len(names) == len(MAKE):
        w = wall()
        export("FilmClouds", parts + [{"name": n, "mesh": m} for (n, _), m in zip(w, walled(w))])
        tiled(os.path.join(os.path.dirname(OUT), "Cutscene", "FilmClouds.glb"), lambda n: n[1:].isdigit() or n[:3] == "Sea")


if __name__ == "__main__":
    main()
