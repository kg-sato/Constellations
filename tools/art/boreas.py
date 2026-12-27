"""boreas (2026-12-25): Frostfall's guest Boreas, the snow and the scarf of his two films and the clouds of his sky (docs/FROSTFALL.md). Since
2026-12-27 he is the mighty north wind in the pets' art style: sculpted out of small cubes with their kit (sculpt.py, studlib.py) and lit as they are
(petlight.py). The snow and the scarf are soft rounded blocks (softkit) with the light of the rendered block clouds in their colours (blockkit.lit).
EventArrival.luau moves his parts and has their joints; it swaps Eyes / Happy and Smile / Laugh / Oh.

    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/boreas.py -- [only=Boreas,FrostScarf] [views]     the pack Boreas (how: setkit.py)
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/boreas.py -- sky      assets/sky_events/raw/CloudsFrostSky.webp for tools/section_sky.py Frost
    python tools/studio_lock.py <name> -- python tools/art/boreas.py install      Edit mode: uploads the pack, builds Assets.FilmSets and sets his
                                                                                 meshes to Precise: in flight he is 420 studs away, where
                                                                                 Automatic shows the coarsest level and melts his face

The model Boreas is about 24 high; its 0, 0, 0 is his middle, he looks toward -Z."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRECISE = """local n = 0
for _, p in game:GetService("ReplicatedStorage").Assets.FilmSets.Boreas:GetChildren() do
	p.RenderFidelity = Enum.RenderFidelity.Precise
	n += 1
end
return "OK precise " .. n"""

if __name__ == "__main__" and sys.argv[1:] == ["install"]:
    import subprocess
    sys.path.insert(0, os.path.dirname(HERE))
    code = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), "film_sets_swap.py"), "Boreas"], check=False).returncode
    if not code:
        import studio
        print(studio.run(PRECISE, "Edit"))
    sys.exit(code)

sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
ICE = ((.40, .52, .92), (.72, .84, 1.0))
P("white", (236, 244, 255), (255, 255, 255), ICE)
P("scarf", (206, 24, 46), (240, 52, 64), S.ROSE)
P("scarf2", (226, 38, 56), (255, 84, 88), S.ROSE)
P("ice", (236, 250, 255), (92, 186, 250), ICE)
P("snow", (206, 224, 248), (255, 255, 255), ICE)
P("coal", (30, 32, 58), (60, 64, 98), ICE)


def air(pal, lo, hi, up=1.5):
    """a block's foot and head by how high it lies between lo and hi"""
    mix = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * min(max(k, 0), 1) for i in range(3))              # noqa: E731
    return lambda c, z0, z1: (mix(pal[0], pal[1], (c[2] - lo) / (hi - lo)), mix(pal[2], pal[3], (c[2] - lo) / (hi - lo) * up))


TO = np.array(((-1, 0, 0), (0, 0, 1), (0, 1, 0)), float)                             # the game's axes <-> Blender's: the same both ways


def game(m):
    return m[0] @ TO, m[1], np.clip(np.asarray(m[2]) / 255, 0, 1), m[3] @ TO


def fine(mesh, tris):
    """the longest edge that gives a mesh about `tris` triangles, so that the light has corners to lie on"""
    most = float(np.ptp(mesh[0], axis=0).max()) / 6
    while most > .4 and len(B.split(mesh, most * .9)[1]) < tris:
        most *= .9
    return most


def lit(name, whole, groups, tris, reach):
    """{part: mesh} -> the pack's meshes with the clouds' light; groups = [(parts that shade each other, parts that only shade them)]"""
    out = {}
    for group, beside in groups:
        for part in group:
            rest = [whole[o] for o in (*group, *beside) if o != part]
            out[part] = B.lit([whole[part]], fine(whole[part], tris[part]) if part in tris else 1e9, reach, 48, others=rest)[0]
    return [[name + "_" + k, *game(m)] for k, m in out.items()]


class Made:
    def __init__(self, name, built):
        self.name, self.built = name, built


def made(fn):
    """a model that brings its own light: fn() -> the meshes"""
    T.MODELS[fn.__name__] = lambda: Made(fn.__name__, fn)
    return fn


# ------------------------------------------------------------------------------------------------ Boreas

# He is sculpted out of small cubes like the pets (sculpt.py, studlib.py) and gets their light (petlight.py). In their frame he looks toward -Y, +Z is
# up, +X is his left (the game's -x), his soles are at 0; DOWN puts his middle at 0, 0, 0
DOWN, CUBE = 11, .7
SKIN, PALE, CLOUD, FROST = (72, 160, 250), (196, 228, 255), (242, 248, 255), (142, 206, 255)
RED, RED2, GOLD, GOLD2, ROSE, INK = (226, 38, 56), (184, 20, 44), (255, 196, 40), (238, 152, 20), (255, 130, 156), (22, 26, 66)

# the joints, in the model's own studs from his middle (x to his right, y up, front -Z); EventArrival.luau has the same numbers
NECK, SHOULDER, HIP, WING, KNOT = (0, .8, .2), (5.2, -.4, -.3), (2.5, -8.4, -.4), (3, .4, 3.6), (5.2, .7, 2.2)
TAIL = 3.1                                                        # how long a piece of the scarf's end is


def pets():
    import sculpt as V
    import studlib as L
    V.BOUND, V.ZLOW = (21, 14, 30.8), 1.4                        # he is larger than a pet's lattice
    ramp = V.rich_ramp
    pal = dict(skin=ramp(SKIN), pale=ramp(PALE), cloud=ramp(CLOUD), frost=ramp(FROST), red=ramp(RED), red2=ramp(RED2), gold=ramp(GOLD), gold2=ramp(GOLD2), rose=ROSE, ink=INK,
               iris=(48, 112, 232), tooth=(252, 253, 255), mouth=(92, 20, 62), tongue=(255, 112, 132))

    def new():
        p = L.Pet("Boreas", "", 1, pal)
        p.pitch = p.pitch0 = CUBE
        p.keep_covered = True                                     # his parts turn against each other
        return p
    return V, L, new


def carved(p, V):
    """{part: (corners, triangles, colours, normals)} of a finished pet, from his middle"""
    V.emit_all(p)
    out = {}
    for name, q in p.parts.items():
        v = np.array([tuple(x) for x in q.verts], float) - (0, 0, DOWN)
        rows = []
        for f, c in zip(q.faces, q.cols):
            t = np.array([(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)])
            n = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])
            n = n / max(np.linalg.norm(n), 1e-9)
            for x in t.reshape(-1):
                rows.append((*v[x], *n, *(np.array(c[:3]) / 255)))
        both, at = np.unique(np.round(np.array(rows), 4), axis=0, return_inverse=True)
        out[name] = both[:, :3], at.reshape(-1, 3), both[:, 6:], both[:, 3:6]
    return out


def shone(meshes, most):
    """the pets' own light and shade, every form with its own value; meshes = what stands together"""
    import petlight as G
    fine = {k: B.split(m, most) for k, m in meshes.items()}
    return {k: (v, f, np.clip(G.paint(c, how), 0, 1), n) for (k, (v, f, c, n)), how in zip(fine.items(), G.forms(list(fine.values()), [], 22, 1.3))}


@made
def Boreas():
    """the mighty north wind (2026-12-27, for the small round one): a broad chest over a whirlwind, a beard and a crest of cloud, a square face with
    a kind grin, great wings, the gold laurel, red mittens and the red scarf"""
    V, L, new = pets()
    out = {}

    # ---- head, body and scarf shade each other
    p = new()
    h = V.sculpt(p, p.part("Head", parent=None))
    h.box((0, -.35, 16.45), (4.9, 4.55, 4.55), "skin", rnd=1.2)
    h.box((0, -4.6, 15.6), (3.85, .35, 3.4), "pale")                                              # his face
    for s in p.sides():
        h.box((2.1, -5.2, 18.9), (1.4, .45, .7), "cloud")                                         # brows, lower at the nose: strong, not angry
        h.box((4.2, -5.0, 19.6), (.9, .6, .7), "cloud")
        h.box((4.9, -2.5, 13.9), (.7, 2.0, 1.75), "cloud", rnd=.2)                                # the beard comes down before his ears
        h.cap((3.1, -4.5, 10.5), (4.0, -6.0, 8.0), 1.8, .7, "cloud")
        h.cap((2.7, -1.8, 20.3), (4.4, 5.2, 23.0), 1.9, .7, "cloud")                              # the crest, blown back
        h.cap((3.0, 2.0, 18.4), (4.4, 7.6, 19.6), 2.1, .7, "cloud")
        h.cap((2.0, 2.8, 14.6), (2.6, 6.8, 13.2), 2.2, .7, "cloud")
    h.box((0, -3.6, 11.55), (4.9, 1.7, .7), "cloud")
    h.cap((0, -4.6, 10.3), (0, -6.6, 6.6), 2.1, .7, "cloud")
    h.cap((0, -2.8, 21.0), (.2, 5.4, 25.2), 2.3, .7, "cloud")
    h.cap((0, 2.0, 20.0), (0, 8.4, 22.0), 2.4, .7, "cloud")
    h.paint(V.s_fn((-9, -9.5, 0), (9, 9.5, 28), lambda X, Y, Z: Y > 5), "frost", only="cloud")
    h.box((0, -5.2, 15.05), (.7, .35, .35), "rose")                                               # his nose
    with p.at(loc=(.2, -.3, 20.4), rot=(5, 5, 0)):                                               # the laurel, a little crooked
        q = p.parts["Head"]
        for i in range(24):
            t = math.radians(15 * i)
            q.blk((1.55, .6, .6), (5.35 * math.sin(t), 5.0 * math.cos(t), 0), (0, 0, -15 * i), "gold2", bev=.1)
        for i in range(6):
            for s in (1, -1):
                t = math.radians(180 - s * (15 + 26 * i))
                for lean, key in ((38, "gold"), (-14, "gold2")):
                    with p.at(loc=(5.7 * math.sin(t), 5.35 * math.cos(t), .2), rot=(0, 0, 180 - math.degrees(t))):
                        q.prism([(0, -.3), (.62, .8), (.5, 1.7), (0, 2.7), (-.5, 1.7), (-.62, .8)], .5, (0, -.1 if lean > 0 else -.45, 0), (0, s * lean, 0), key)
    y = V.sculpt(p, p.part("Body"))
    y.box((0, .1, 8.2), (4.7, 3.9, 4.55), "skin", rnd=.9, taper=(1.55, 1.2))
    for s in p.sides():
        y.box((3.0, -4.2, 9.6), (2.6, .6, 1.5), "skin", rnd=.3)                                   # chest
        y.box((1.4, -4.0, 6.7), (1.2, .7, .7), "pale", rnd=.2)                                    # belly, two rows
        y.box((1.3, -3.7, 5.0), (1.1, .7, .7), "pale", rnd=.2)
    for z, r, x, key in ((3.5, 5.5, 0, "cloud"), (2.1, 4.4, .5, "frost"), (.7, 3.2, -.3, "cloud")):    # below the belt he is a whirlwind
        y.cyl((x, 0, z), (r, r * .84), 1.4, key)
    c = V.sculpt(p, p.part("Scarf"))
    ring = lambda ox, oy, z, t: V.s_fn((-ox, -oy, z - t), (ox, oy, z + t), lambda X, Y, Z: (abs(Z - z) <= t) & ((abs(X) / ox) ** 4 + (abs(Y) / oy) ** 4 <= 1) & ((abs(X) / 4.2) ** 4 + (abs(Y) / 3.5) ** 4 >= 1) & ((Y > -3.5) | (abs(X) > 5)))    # noqa: E731  open in front, where his beard is
    c.add(ring(7.2, 6.1, 11.9, .7), "red")
    c.add(ring(7.8, 6.5, 10.5, .7), "red2")
    c.box((-4.55, -6.0, 8.75), (1.4, .7, 2.1), "red")
    c.box((-4.55, -6.0, 6.3), (1.4, .7, .35), "cloud")
    c.box((-4.55, -6.0, 5.6), (1.4, .7, .35), "red")
    out.update(shone(carved(p, V), 2.2))

    # ---- what moves by itself
    for s, n in ((1, "R"), (-1, "L")):
        at = lambda j, x, y0, z: (-s * (j[0] + x), j[2] + y0, j[1] + DOWN + z)                    # noqa: E731  from a joint: outward, back, up
        p = new()
        a = V.sculpt(p, p.part("Arm" + n, parent=None))
        a.cap(at(SHOULDER, .6, 0, 0), at(SHOULDER, 3.4, -.5, -2.0), 2.0, 1.75, "skin")
        a.ell(at(SHOULDER, 1.9, .1, .6), (2.7, 2.8, 2.2), "cloud")                                # a cloud on each shoulder
        a.cap(at(SHOULDER, 2.6, .6, 1.6), at(SHOULDER, 5.2, 2.2, 3.4), 1.5, .7, "frost")
        a.box(at(SHOULDER, 4.0, -.8, -2.4), (2.1, 2.1, .7), "cloud", rnd=.3)
        a.box(at(SHOULDER, 4.7, -1.1, -4.8), (2.1, 2.1, 1.75), "red", rnd=.7)
        a.box(at(SHOULDER, 2.3, -2.2, -4.5), (.7, 1.4, 1.05), "red2", rnd=.2)
        for x in (-.7, .7):                                                                       # fingers
            a.cut(V.s_box(at(SHOULDER, 4.7 + x, -3.2, -6.0), (.2, .5, 1.1)))
        out.update(shone(carved(p, V), 1.8))
        p = new()
        f = V.sculpt(p, p.part("Foot" + n, parent=None))                                          # two small whirls beside the great one
        f.ell(at(HIP, 2.2, -.4, -.7), (2.3, 1.9, 1.6), "cloud")
        f.ell(at(HIP, 4.5, -.6, .5), (1.2, 1.2, 1.3), "frost")
        out.update(shone(carved(p, V), 1.8))
        p = new()
        w = p.part("Wing" + n, parent=None)

        def feather(deg, a0, a1, wide, back, key, end=None):                                      # from a0 to a1 studs out of the joint
            u, z = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            for lo, hi, k, thick, slim in ((a0, a1 if end is None else a1 - 2.6, key, .8, 1 if end else .6), (a1 - 2.75, a1, end, .64, .5)):
                if k:
                    mid = (lo + hi) / 2
                    w.blk((wide, thick, hi - lo), at(WING, u * mid, back, z * mid), (0, -s * (90 - deg), 0), k, bev=.2, top=(slim, 1))   # noqa: B023
        for i, (deg, long, wide) in enumerate(((80, 13.6, 2.7), (62, 15.0, 3.0), (44, 14.8, 3.1), (26, 13.2, 3.0), (8, 10.8, 2.9), (-10, 8.2, 2.6))):
            feather(deg, 1.5, long, wide, .95 - .13 * i, "cloud", "skin")
        for i, (deg, long) in enumerate(((70, 9.0), (50, 9.2), (30, 8.4), (10, 7.0), (-9, 5.4))):
            feather(deg, 1.2, long, 2.5, -.05 - .12 * i, "frost")
        for i, (deg, long) in enumerate(((60, 5.6), (36, 5.4), (12, 4.6))):
            feather(deg, .6, long, 2.6, -.95 - .12 * i, "cloud")
        w.blk((2.6, 2.3, 2.6), at(WING, .4, -.2, .4), (0, 45, 0), "cloud", bev=.4)
        out.update(shone(carved(p, V), 2.4))
    for i in range(3):                                                                            # the scarf's other end flies in three pieces, like a flag
        p = new()
        q, tall, thick = p.part("Tail%d" % (i + 1), parent=None), 3.3 + .35 * i, 1.35 - .12 * i
        mid = (-(KNOT[0] + TAIL * (i + .5)), KNOT[2], KNOT[1] + DOWN)
        q.blk((TAIL + 1.1, thick, tall), mid, (0, 0, 0), "red2" if i % 2 else "red", bev=.18)
        if i == 2:
            for x in (.5, -1.0):
                q.blk((.7, thick + .16, tall + .16), (mid[0] + x, mid[1], mid[2]), (0, 0, 0), "cloud", bev=.12)
            for k in range(4):
                q.blk((1.2, thick - .2, .6), (mid[0] - 2.5, mid[1], mid[2] + (k - 1.5) * .98), (0, 0, 0), "red", bev=.1)
        out.update(shone(carved(p, V), 1.4))

    # ---- his face: flat pictures that take turns, without light, which would only make them dirty
    p = new()
    p.part("Body")
    FACE = -4.55                                                                                  # a little inside his skin, which is at -4.9

    def mark(name, rows, x, z, cell, proud, key, twice=False):
        q = p.part(name, parent=None)
        for s in (1, -1) if twice else (0,):
            V.pix(p, q, rows, (s * x, FACE, z), cell, key, 4.9 + FACE + proud)
    PIC = {"#": "ink", "W": "tooth", "b": "iris", "r": "rose", "m": "mouth", "t": "tongue"}
    mark("Eyes", ["#####", "#WW##", "#WW##", "#####", "#bbb#"], 2.2, 16.55, .54, .26, PIC, True)
    mark("Happy", [".###.", "##.##", "#...#"], 2.2, 16.5, .54, .26, PIC, True)
    mark("Cheeks", ["rrr", "rrr"], 3.1, 14.25, .46, .14, PIC, True)
    mark("Smile", ["#.......#", "##.....##", ".#######."], 0, 13.65, .46, .2, PIC)
    mark("Laugh", ["#########", "#WWWWWWW#", "#mmmmmmm#", "#mmtttmm#", ".#######."], 0, 13.6, .42, .3, PIC)
    mark("Oh", [".###.", "#mmm#", "#mmm#", ".###."], 0, 13.6, .44, .3, PIC)
    f = V.sculpt(p, p.part("Puff", parent=None))
    for s in p.sides():                                                                           # his cheeks full of air; small they are inside his head
        f.ell((3.1, -4.2, 13.6), (2.3, 2.2, 1.9), "pale")
        f.stamp(["rrr", "rrr"], s * 3.3, 13.7, {"r": "rose"})
    del p.parts["Body"]
    flat = carved(p, V)
    out["Puff"] = shone({"Puff": flat.pop("Puff")}, 1.8)["Puff"]
    out.update(flat)
    return [["Boreas_" + n, *game((v, f, c * 255, m))] for n, (v, f, c, m) in out.items()]


# ------------------------------------------------------------------------------------------------ the snow of his two films, 1:1

def brick(size, bevel=.2, taper=(1, 1)):
    """a block with soft edges for 44 triangles"""
    w, h, d = size
    v, _, f = B._box((w, d, h), bevel * min(size), taper)
    return S.Solid(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, 50)


@T.model
def FrostFlake():
    """one flake, 1.5 wide, flat toward -Z"""
    m = T.Set("FrostFlake", least=300, reach=.4)
    for i in range(6):
        a = 60 * i
        m.add(brick((.15, .74, .15)).at((0, .37, 0)), "ice", rot=(0, 0, a), up=(0, 1, 0), tone=((214, 240, 255), (255, 255, 255)))
        for s in (1, -1):
            m.add(brick((.11, .3, .11)).at((0, .13, 0)).at(rot=(0, 0, 52 * s)).at((0, .42, 0)), "ice", rot=(0, 0, a), tone=((214, 240, 255), (255, 255, 255)))
    m.add(brick((.3, .3, .2), .3), "white", rot=(0, 0, 45))
    return m


def snow(seed, low, high):
    from film_clouds import Pile
    return Pile(air(((150, 190, 240), (190, 218, 250), (226, 240, 255), (255, 255, 255)), low, high, 1.3), seed, tilt=8, bevel=.19)


@made
def FrostHeap():
    """the heap that covers him, 0, 0, 0 on the ground under its middle: 10 wide, 7 high; its six pieces fly apart"""
    from film_clouds import head
    whole = {}
    for i, (part, c, size, out, n) in enumerate((("Core", (0, 0, 2.7), 4.0, (0, 0, 1), 0), ("Top", (0, 0, 5.1), 2.7, (.1, -.3, 1), 5), ("Front", (.1, -2.5, 1.7), 3.3, (0, -1, .35), 6), ("Back", (-.1, 2.5, 1.7), 3.3, (0, 1, .35), 6),
                                                 ("Left", (2.8, .1, 1.7), 3.3, (1, 0, .35), 6), ("Right", (-2.8, -.1, 1.8), 3.3, (-1, 0, .35), 6))):
        p = snow(50 + i, -.5, 6)
        head(p, c, size, out, (n, 0), (.42, .6))
        whole[part] = p.mesh()
    return lit("FrostHeap", whole, [(list(whole), ())], {k: 620 for k in whole}, 3)


def lumps(size, spots, seed, foot):
    """a body of snow with round edges, a few flat lumps on it: spots = (direction, size of the lump)"""
    m, r = T.Set("Body"), np.random.default_rng(seed)
    m.add(S.rbox(size, .36 * min(size), 3), "snow")
    for d, s in spots:
        d = np.array(d, float) / np.abs(d).max()
        m.add(S.rbox((s * 1.15, s, s), .24 * s), "snow", at=d * (np.array(size) / 2 - s * .32), rot=tuple(r.uniform(-9, 9, 3)))
    _, v, f, c, n = m.meshes()[0]
    return v @ TO + (0, 0, foot), f, c * 255, n @ TO


@made
def FrostMan():
    """what sticks to him when he breaks out: a belly round his hips, a chest with three coals, a cap that leaves the face free, two mittens. Each is
    built round its own 0, 0, 0 (the hips, the chest, the middle of the head, the hand) for a player 5 studs high"""
    ring = [((math.cos(a), h, math.sin(a)), s) for a, h, s in ((.4, .3, 1.2), (1.9, -.5, 1.3), (3.0, .2, 1.1), (4.0, .6, 1.0), (5.3, -.4, 1.3))]
    whole = {"Belly": lumps((4.3, 3.3, 3.9), ring, 11, 0), "Chest": lumps((3.3, 2.6, 2.9), [(d, s * .8) for d, s in ring if d[2] > -.6], 12, 0)}
    coal = T.Set("Coal")
    for i, y in enumerate((.74, .02, -.7)):
        coal.add(S.ball((.46, .46, .34), 9, 6, 2.6), "coal", at=(0, y, -1.5))
    _, v, f, c, n = coal.meshes()[0]
    whole["Chest"] = B.join(whole["Chest"], (v @ TO, f, c * 255, n @ TO))
    cap = B.Heap(air(((168, 204, 246), (200, 224, 252), (232, 243, 255), (255, 255, 255)), 0, 1.4), .2)
    for x, z, y, s, t in ((0, .84, 0, 1.36, 4), (-.62, .68, .05, 1.0, -8), (.64, .7, .05, 1.0, 9), (0, .36, .74, 1.3, -5), (-.8, .12, .42, .8, 7), (.8, .1, .42, .8, -6), (-.16, 1.44, .04, .84, 12), (.3, 1.3, -.2, .56, -14),
                          (-.44, .94, -.5, .62, -9), (.42, .92, -.5, .64, 8)):
        cap.add((x, y, z), (s * 1.06, s, s * .86), (t * .5, t, t))
    whole["Cap"] = cap.mesh()
    for k, part in enumerate(("HandL", "HandR")):
        whole[part] = lumps((1.35, 1.3, 1.35), [((1, .3, -.5), .6), ((-.6, .5, .8), .56)], 14 + k, 0)
    return lit("FrostMan", whole, [([k], ()) for k in whole], {"Belly": 1500, "Chest": 1500, "Cap": 1400, "HandL": 400, "HandR": 400}, 1.6)


@made
def FrostBall():
    from film_clouds import head
    p = snow(16, -.8, .8)
    head(p, (0, 0, .05), 1.02, (0, -.4, 1), (6, 0), (.5, .64))
    head(p, (0, 0, -.05), 1.0, (0, .4, -1), (6, 0), (.5, .64))
    return lit("FrostBall", {"Snow": p.mesh()}, [(["Snow"], ())], {"Snow": 900}, .7)


@made
def FrostScarf():
    """a scarf like his for a player 5 studs high, 0, 0, 0 the top of the chest"""
    k = T.Set("Kit", loose=True)
    for r, y, w, rot, paint in ((.8, -.02, .2, (4, 0, 5), "scarf"), (.74, .24, .17, (-5, 0, -5), "scarf2")):
        k.add(S.hoop([(r + w * math.cos(a), 1.1 * w * math.sin(a)) for a in np.arange(8) * math.tau / 8], 18, 80).at(rot=(90, 0, 0), k=1).at(k=(1, 1, .9)), paint, at=(0, y, 0), rot=rot, part="Scarf")
    k.add(S.rbox((.46, .5, .34), .14, 2), "scarf2", at=(.36, -.04, -.72), rot=(0, -22, 12), part="Scarf")
    for x, y, t, paint in ((.42, -.56, 8, "scarf"), (.2, -.48, -14, "scarf2")):
        k.add(S.rbox((.42, .8, .2), .09, 2), paint, at=(x, y, -.74), rot=(6, 0, t), part="Scarf")
        k.add(S.rbox((.45, .17, .23), .07, 2), "white", at=(x + .28 * math.sin(math.radians(t)), y - .3, -.77), rot=(6, 0, t), part="Scarf")
    return lit("FrostScarf", {n: (v @ TO, f, c * 255, m @ TO) for n, v, f, c, m in k.meshes()}, [(["Scarf"], ())], {"Scarf": 1300}, .9)


# ------------------------------------------------------------------------------------------------ his sky

def sky():
    """a bright icy day: white and pale blue heaps all round, low where he stands (azimuth 0), thin clouds drawn out high up, a sea of white. The northern
    lights are painted under it (section_sky.py, frost)"""
    sys.argv = sys.argv[:sys.argv.index("--") + 1]                 # sky_clouds renders what is named after the -- as soon as it is loaded
    import sky_clouds as C
    from film_clouds import Pile

    def FrostSky():
        p = Pile(C.air(((104, 150, 220), (156, 196, 245), (184, 216, 250), (255, 255, 255)), 760, -60, 1.45), 221, tilt=9, bevel=.17)
        C.banks(p, ((-46, -4, 26, C.DOME), (-70, -4, 34, C.STACK), (-63, 14, 20, C.BANK), (-96, -4, 34, C.DOME), (-128, -4, 38, C.STACK), (-154, -4, 28, C.DOME), (-112, 16, 24, C.WISP),
                    (47, -4, 27, C.DOME), (72, -4, 36, C.STACK), (66, 15, 20, C.BANK), (98, -4, 34, C.DOME), (130, -4, 38, C.STACK), (156, -4, 28, C.DOME), (113, 17, 24, C.WISP), (180, -4, 28, C.STACK)))
        f = Pile(C.air(((146, 190, 240), (196, 224, 252), (218, 238, 254), (255, 255, 255)), 700, -100, 1.6), 222, tilt=9, bevel=.17)
        C.banks(f, ((-26, -2, 17, C.BANK), (27, -2, 18, C.BANK), (-9, -3, 14, C.WISP), (11, -3, 15, C.WISP), (166, 7, 12, C.WISP), (-164, 6, 13, C.WISP)), 2500)
        m = Pile(((206, 228, 253), (255, 255, 255)), 223, bevel=.17)
        for az, el, long, way in ((-58, 40, 24, -10), (61, 42, 26, 11), (-104, 44, 30, -8), (108, 45, 30, 8), (150, 38, 28, 6), (-150, 40, 30, -7)):
            C.streak(m, az, el, long, way)
        s = C.pile(((92, 144, 218), (142, 190, 244), (164, 206, 249), (236, 247, 255)), 160, -190, 1.15, 224)
        C.sea(s, under=C.NADIR)
        p.glow, f.glow, m.glow, s.glow = .08, .12, .24, .06
        at = C.at
        return [p, f, m, s], [("SUN", at(40, 50, 100), 2.0, (1, .96, .88), .06), ("SUN", at(200, 40, 100), .45, (.7, .84, 1), .1), ("POINT", at(0, 20, 1500), 3e7, (.6, .95, 1), 80)], (.58, .77, 1), .47
    C.FrostSky = FrostSky
    C.FULL.add("FrostSky")
    C.show("FrostSky")


if __name__ == "__main__":
    if "sky" in sys.argv[sys.argv.index("--") + 1:]:
        sky()
    else:
        T.run("Boreas")
