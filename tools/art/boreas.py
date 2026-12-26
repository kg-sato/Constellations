"""boreas (2026-12-25): Frostfall's guest Boreas, a chubby young snow spirit with a red scarf, small wings and a crooked wreath (docs/FROSTFALL.md),
the snow and the scarf of his two films and the clouds of his sky. Soft rounded blocks (softkit) with the light of the rendered block clouds in their
colours (blockkit.lit). EventArrival.luau moves his parts and has their joints; it swaps Eyes / Happy and Smile / Laugh / Oh.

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
P("skin", (84, 164, 248), (146, 212, 255), ICE)
P("skin2", (64, 140, 236), (112, 188, 255), ICE)
P("pale", (214, 234, 255), (255, 255, 255), ICE)
P("white", (236, 244, 255), (255, 255, 255), ICE)
P("cloud", (206, 226, 255), (255, 255, 255), ICE)
P("shine", (255, 255, 255), (255, 255, 255), ICE)
P("ink", (18, 26, 84), (14, 18, 58), ICE)
P("iris", (92, 190, 255), (40, 96, 220), ICE)
P("rose", (255, 128, 156), (255, 160, 180), S.ROSE)
P("puff", (246, 214, 232), (255, 246, 250), ICE)
P("nose", (246, 104, 134), (255, 146, 164), S.ROSE)
P("mouth", (120, 24, 66), (84, 14, 54), S.ROSE)
P("tongue", (255, 112, 132), (255, 146, 160), S.ROSE)
P("scarf", (206, 24, 46), (240, 52, 64), S.ROSE)
P("scarf2", (226, 38, 56), (255, 84, 88), S.ROSE)
P("gold", (238, 150, 18), (255, 204, 56), S.WARM)
P("gold2", (255, 188, 40), (255, 232, 116), S.WARM)
P("quill", (150, 204, 255), (255, 255, 255), ICE)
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


# ------------------------------------------------------------------------------------------------ the snow spirit

# everything of him in the game's axes, his soles at 0; DOWN puts his middle at 0, 0, 0
DOWN = 11
HEAD, FACE = (12.8, 10.6, 10.8), 14.3                             # his head and the height of its middle


def fluff(k, part, rows):
    """cloud: soft blocks that lie into one another, rows = (x, y, z, size[, turn about z])"""
    for x, y, z, q, *t in rows:
        k.add(S.rbox((q * 1.06, q * .98, q), q * .36, 2), "cloud", at=(x, y, z), rot=(0, 0, t[0] if t else 0), part=part)


def drawn(face, outline, at, lift, dome=.0, deep=.5):
    """a picture on his face: an outline (x, y) laid round `at`, that lies `lift` above the skin, `dome` more in its middle, and goes `deep` into it"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    if not hasattr(face, "tree"):
        face.tree = BVHTree.FromPolygons([tuple(q) for q in face.v], face.f)
    o, n, v, f = np.array(outline, float), len(outline), [], []
    if S._area(outline) < 0:
        o = o[::-1]
    c = o.mean(0)
    skin = lambda x, y: face.tree.ray_cast(Vector((x, y, -50)), Vector((0, 0, 1)))[0].z                                             # noqa: E731
    for k, back in ((1, deep), (1, 0), (.93, 0), (.8, 0), (.6, 0), (.3, 0)):
        for x, y in c + (o - c) * k + np.array(at):
            v.append((x, y, skin(x, y) - lift * (k < 1) - dome * (1 - k * k) + back))
    x, y = c + at
    v += [(x, y, skin(x, y) - lift - dome)]
    for a in range(5):
        for i in range(n):
            j = (i + 1) % n
            f.append([a * n + i, (a + 1) * n + i, (a + 1) * n + j, a * n + j])
    f += [[5 * n + i, len(v) - 1, 5 * n + (i + 1) % n] for i in range(n)] + [list(range(n))]
    q = S.Solid(v, f, 75)
    return q if S._volume(q) > 0 else S.Solid(q.v, [r[::-1] for r in q.f], 75)


def egg(w, h, n=20, power=2.2, tilt=0):
    out = []
    for i in range(n):
        a = math.tau * i / n
        x, y = math.cos(a), math.sin(a)
        r = (abs(x) ** power + abs(y) ** power) ** (-1 / power)
        x, y, t = x * r * w / 2, y * r * h / 2, math.radians(tilt)
        out.append((x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)))
    return out


def line(face, pts, r, lift):
    """a stroke along his skin"""
    from mathutils import Vector
    return S.tube([(x, y, face.tree.ray_cast(Vector((x, y, -50)), Vector((0, 0, 1)))[0].z - lift) for x, y in pts], r, 7)


# the joints, in the model's own studs from his middle (x to his right, y up, front -Z); EventArrival.luau has the same numbers
NECK, SHOULDER, HIP, WING, KNOT = (0, -2.2, .4), (3.9, -3.4, -.3), (2.5, -8.4, -.4), (2.4, -3.2, 3.4), (4.4, -2.1, 1.9)
TAIL = 3.1                                                        # how long a piece of the scarf's end is


@made
def Boreas():
    k = T.Set("Kit", loose=True)
    face = S.rbox(HEAD, 3.9, 3, (.97, .97)).at((0, FACE, 0))
    k.add(face, "skin", part="Head")
    heart = [(4.75 * math.sin(a) * (1 - .07 * math.cos(2 * a)), 3.55 * math.cos(a) + 1.5 * math.exp(-((abs(math.sin(a)) - .62) / .3) ** 2) * max(math.cos(a), 0)) for a in np.linspace(0, math.tau, 45)[:-1]]
    k.add(drawn(face, heart, (0, 13.35), .24), "pale", part="Heart", keep=True)
    k.add(S.ball((1.5, 1.15, 1.2), 12, 8), "nose", at=(0, 12.95, -5.7), part="Heart", keep=True)
    for s in (1, -1):
        x, y = s * 3.05, 14.35
        k.add(drawn(face, egg(3.0, 4.1), (x, y), .42, .22), "ink", part="Eyes", keep=True)
        k.add(drawn(face, egg(2.4, 2.1, 20, 2), (x, y - .85), .5, .22), "iris", part="Eyes", keep=True)
        k.add(drawn(face, egg(1.25, 1.45, 14, 2, -12), (x + .42, y + .92), .72, .12), "shine", part="Eyes", keep=True)
        k.add(drawn(face, egg(.62, .62, 10, 2), (x - .55, y - .72), .78, .08), "shine", part="Eyes", keep=True)
        k.add(line(face, [(x + 1.45 * math.sin(a), y - .9 + 1.5 * math.cos(a)) for a in np.linspace(-1.3, 1.3, 11)], .27, .3), "ink", part="Happy", keep=True)
        k.add(drawn(face, egg(2.5, 1.5, 16, 2.2), (s * 4.35, 11.85), .3, .16), "rose", part="Cheeks", keep=True)
        k.add(S.ball((5.4, 4.4, 4.8), 14, 9), "puff", at=(s * 3.6, 11.55, -4.1), part="Puff", keep=True)      # his cheeks full of air; small they are inside his head
        k.add(S.ball((2.7, 1.8, 1.4), 12, 7), "rose", at=(s * 4.3, 11.8, -5.95), rot=(0, s * -20, 0), part="Puff", keep=True)
    k.add(line(face, [(1.25 * u, 12.0 - .85 * (1 - u * u)) for u in np.linspace(-1, 1, 11)], .22, .28), "ink", part="Smile", keep=True)
    half = [(1.75 * math.cos(a), 1.95 * math.sin(a)) for a in np.linspace(math.pi, math.tau, 13)]
    k.add(drawn(face, S.rounded(half + [(0, .22)], .25, 2), (0, 11.85), .42), "mouth", part="Laugh", keep=True)
    k.add(drawn(face, egg(1.8, .9, 14), (0, 11.2), .52, .1), "tongue", part="Laugh", keep=True)
    k.add(drawn(face, egg(1.6, 1.8, 16, 2), (0, 11.35), .34, .1), "nose", part="Oh", keep=True)
    k.add(drawn(face, egg(1.0, 1.2, 14, 2), (0, 11.35), .5), "mouth", part="Oh", keep=True)
    # the laurel, a little too big and a little crooked, round his quiff
    tilt, top = S.turn(6, 0, -11), np.array((.3, FACE + 4.9, -.3))
    ring = lambda a: np.array((5.0 * math.sin(a), 0, 4.4 * math.cos(a)))                                                             # noqa: E731
    k.add(S.tube([ring(a) for a in np.linspace(0, math.tau, 29)[:-1]], .34, 6, up=(0, 1, 0), closed=True), "gold", at=top, rot=tilt, part="Head")
    leaf = S.plate(S.blade(0, 0, 2.7, 0, 1.35, .05, .3, .3, 3), .62, .26, 1)
    for i in range(7):
        for s in (1, -1):
            a = math.pi + s * (i + .4) * math.pi / 7.2
            t = np.array((5.0 * math.cos(a), 0, -4.4 * math.sin(a))) * s
            for side in (1, -1):
                k.add(leaf, "gold2" if side > 0 else "gold", at=top + tilt @ (ring(a) * 1.04), rot=tilt @ S.turn(0, math.degrees(math.atan2(-t[2], t[0])), 0) @ S.turn(0, 0, side * 33 + 6), part="Head", keep=True)
    # his body, arms, feet
    tummy = S.rbox((10.6, 9.4, 9.2), 4.1, 3, (.8, .8)).at((0, 5.2, 0))
    k.add(tummy, "skin", part="Body")
    k.add(drawn(tummy, egg(7.0, 6.2, 20, 2.4), (0, 4.4), .22, .1), "pale", part="Body", keep=True)
    for s, n in ((1, "R"), (-1, "L")):
        j = np.array(SHOULDER) * (s, 1, 1) + (0, DOWN, 0)
        k.add(S.tube([j + (0, .2, 0), j + (s * 1.5, -.9, -.3), j + (s * 3, -1.9, -.7)], (1.5, 1.42, 1.3), 10), "skin", part="Arm" + n)
        e = S.turn(0, 0, s * 56)
        k.add(S.rbox((3.4, 1.5, 3.3), .7, 2), "cloud", at=j + (s * 2.75, -1.75, -.65), rot=e, part="Arm" + n)
        k.add(S.rbox((3.4, 3.9, 3.0), 1.4, 2), "scarf2", at=j + (s * 4.45, -2.9, -1), rot=e, part="Arm" + n)
        k.add(S.rbox((1.5, 2.3, 1.6), .7, 2), "scarf2", at=j + (s * 4.5, -1.35, -1.9), rot=(30, 0, s * 12), part="Arm" + n)
        f = np.array(HIP) * (s, 1, 1) + (0, DOWN, 0)
        k.add(S.rbox((3.5, 2.7, 4.6), 1.25, 2), "skin2", at=f + (s * .1, -1.1, -1.0), rot=(-20, s * -12, 0), part="Foot" + n)
    # the scarf: twice round his neck, one end on his chest, the other one flies in three pieces
    loop = lambda w, h: [(w * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), h * math.copysign(abs(math.sin(a)) ** .62, math.sin(a))) for a in np.arange(12) * math.tau / 12]     # noqa: E731
    for r, z, y, w, h, rot, paint in ((4.75, .93, 8.4, .95, 1.05, (3, 0, 5), "scarf"), (4.55, .93, 9.45, .85, .8, (-4, 0, -5), "scarf2")):
        k.add(S.hoop([(r + a, b) for a, b in loop(w, h)], 26, 80).at(rot=(90, 0, 0), k=1).at(k=(1, 1, z)), paint, at=(0, y, 0), rot=rot, part="Scarf")
    k.add(S.rbox((2.5, 2.7, 1.7), .75, 2), "scarf2", at=(2.7, 8.15, -4.45), rot=(0, -26, 12), part="Scarf")
    k.add(S.rbox((2.5, 3.7, 1.15), .5, 2, (.86, 1)), "scarf", at=(3.0, 6.05, -4.7), rot=(8, -22, 9), part="Scarf")
    k.add(S.rbox((2.65, .95, 1.3), .42, 2), "white", at=(3.25, 4.65, -4.95), rot=(8, -22, 9), part="Scarf")
    knot = np.array(KNOT) + (0, DOWN, 0)
    for i in range(3):
        w = 2.7 + .25 * i
        k.add(S.rbox((TAIL + 1.1, w, 1.05 - .1 * i), .45, 2), "scarf" if i % 2 else "scarf2", at=knot + (TAIL * (i + .5), 0, 0), part="Tail%d" % (i + 1))
        if i == 2:
            for x in (-.9, 1.0):
                k.add(S.rbox((.8, w + .14, 1.0), .36, 2), "white", at=knot + (TAIL * (i + .5) + x, 0, 0), part="Tail3")
    y = FACE + 5.2
    fluff(k, "Head", ((0, y - .2, 0, 5.0), (-2.2, y, .3, 3.9, 10), (2.0, y - .1, .5, 3.8, -8), (-.7, y + 2.3, -.3, 3.9, 14), (1.1, y + 3.9, -.3, 2.9, -20), (2.9, y + 3.9, -.2, 1.9, -46)))
    for s, n in ((1, "R"), (-1, "L")):
        at = (np.array(WING) + (0, DOWN, 0)) * (s, 1, 1)
        k.group(S.wing(10, great=("quill",), arm=None, n=(4, 0), deep=.15, wide=1.7, tilt=9, edge=.06, lean=2, fine=4), at=at, mirror=s < 0, part="Wing" + n)
        fluff(k, "Wing" + n, [(at[0] + s * a, at[1] + b, at[2], q, s * t) for a, b, q, t in ((.4, .2, 3.0, 0), (.9, 2.4, 3.2, 8), (2.4, 4.4, 3.0, 20), (4.4, 5.6, 2.4, 34), (2.9, 1.6, 2.3, 16))])
    whole = {name: (v @ TO - (0, 0, DOWN), f, c * 255, n @ TO) for name, v, f, c, n in k.meshes()}
    solid = ["Head", "Body", "Scarf"]
    alone = ["ArmL", "ArmR", "FootL", "FootR", "WingL", "WingR", "Tail1", "Tail2", "Tail3"]
    flat = ["Eyes", "Happy", "Cheeks", "Puff", "Smile", "Laugh", "Oh"]     # light drawn on them would only make them dirty
    tris = {"Head": 4200, "Body": 1500, "Scarf": 2100, "ArmL": 900, "ArmR": 900, "WingL": 1300, "WingR": 1300, "FootL": 500, "FootR": 500}
    out = lit("Boreas", whole, [(solid, ())] + [([n], ()) for n in alone], tris, 9) + [["Boreas_" + n, *game(whole[n])] for n in flat]
    out[0][1:] = B.join(out[0][1:], game(whole["Heart"]))
    return out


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
