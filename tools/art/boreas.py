"""boreas (2026-12-24): Frostfall's guest, the winged god of the north wind (docs/FROSTFALL.md), the snow of his two films and the clouds of his sky.
He is a giant out of the films' block clouds: heaps of soft-edged blocks fused into closed skins (blockkit) with the light of the rendered clouds in
their colours (blockkit.lit), a round face, a gold laurel, two feathered wings. EventArrival.luau moves his parts and has their joints.

    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/boreas.py -- [only=Boreas,FrostHeap] [views]     the pack Boreas (how: setkit.py)
    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/boreas.py -- sky      assets/sky_events/raw/CloudsFrostSky.webp for tools/section_sky.py Frost
    python tools/studio_lock.py <name> -- python tools/art/boreas.py install      Edit mode: uploads the pack, builds Assets.FilmSets and sets his
                                                                                 meshes to Precise: he stands 420 studs away, where Automatic
                                                                                 shows the coarsest level and melts his blocks

The model Boreas is written about 1:10; its 0, 0, 0 is the middle of his face, he looks toward -Z."""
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
P("skin", (138, 176, 226), (190, 219, 250), ICE)
P("rose", (232, 142, 168), (252, 184, 194), S.ROSE)
P("nose", (226, 122, 146), (250, 172, 178), S.ROSE)
P("white", (226, 238, 252), (255, 255, 255), ICE)
P("iris", (34, 92, 196), (74, 160, 246), ICE)
P("pupil", (10, 16, 48), (18, 26, 70), ICE)
P("mouth", (30, 30, 92), (22, 20, 66), ICE)
P("tongue", (226, 96, 120), (244, 130, 146), S.ROSE)
P("gold", (222, 140, 34), (255, 214, 92), S.WARM)
P("gold2", (246, 178, 58), (255, 236, 140), S.WARM)
P("quillA", (222, 238, 254), (104, 180, 250), ICE)
P("quillB", (204, 227, 252), (74, 152, 242), ICE)
P("down", (212, 232, 254), (168, 212, 252), ICE)
P("ice", (236, 250, 255), (92, 186, 250), ICE)
P("snow", (206, 224, 248), (255, 255, 255), ICE)
P("coal", (30, 32, 58), (60, 64, 98), ICE)

SNOW = ((140, 184, 238), (190, 220, 251), (204, 229, 253), (255, 255, 255))         # foot low and high in a heap, head low and high
MANE = ((156, 196, 242), (204, 228, 252), (222, 239, 254), (255, 255, 255))
BUST = ((92, 140, 216), (142, 186, 242), (152, 196, 246), (206, 230, 253))           # bluer, or the beard would not show before it


def air(pal, lo, hi, up=1.5):
    """a block's foot and head by how high it lies between lo and hi"""
    mix = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * min(max(k, 0), 1) for i in range(3))              # noqa: E731
    return lambda c, z0, z1: (mix(pal[0], pal[1], (c[2] - lo) / (hi - lo)), mix(pal[2], pal[3], (c[2] - lo) / (hi - lo) * up))


def both(h, x, y, z, size, rot=(0, 0, 0), **k):
    h.add((x, y, z), size, rot, **k)
    h.add((-x, y, z), size, (rot[0], -rot[1], -rot[2]), **k)


def near(size, r, a=.08):
    return tuple(s * r.uniform(1 - a, 1 + a) for s in size)


# ------------------------------------------------------------------------------------------------ the giant: heaps in Blender's axes (front -Y, up +Z)

def hair():
    """swept up and back over the head, a mane down both sides of the face"""
    h, r = B.Heap(air(MANE, -14, 34), .17), np.random.default_rng(3)
    for y, rx, rz, s, n, top in ((-7, 22, 23, 11, 9, 30), (4, 25, 26, 15, 8, 20), (15, 22, 22, 16, 6, 14)):
        for i in range(n):
            a = math.radians(-6 + 192 * (i + .5) / n)
            x, z = rx * math.cos(a), 4 + rz * math.sin(a)
            q = s * r.uniform(.9, 1.12)
            h.add((x, y + r.uniform(-1, 1), z), (q * 1.08, q * 1.1, q), (r.uniform(-8, 8) - top * .5, r.uniform(-8, 8), r.uniform(-16, 16)))
            if y < 10 and i % 2 == (y > 0):                        # a curl on it that leans with the wind of his own flight
                h.add((x * 1.16, y + 3, z + s * .5), near((s * .62, s * .6, s * .6), r), (r.uniform(-14, 14), 12 * math.cos(a), r.uniform(-20, 20)))
    for x, y, z, s, t in ((-6, -10, 32, 12, -14), (6.5, -9, 33, 13, 10), (1, -3, 40, 11.5, 24), (-15, -5, 29, 12, -18), (16, -5, 29.5, 12, 16), (-9, 3, 38.5, 10, -8), (11, 4, 39, 10.5, 18)):          # the quiff
        h.add((x, y, z), (s, s * 1.05, s), (-16, t * .5, t))
    for z, x, y, s in ((8, 23.5, -4, 10), (0, 24.5, -4, 10.5), (-8, 24, -5, 10), (4, 23, 7, 12), (-7, 22, 8, 12)):
        both(h, x, y, z, near((s * .82, s * 1.1, s), r), (r.uniform(-6, 6), 6, r.uniform(-8, 8)))
    h.add((0, 12, 2), (38, 18, 34))
    return h


def beard():
    """locks that hang down from ear to ear, longer to the middle; its upper edge is his lower lip"""
    h, r = B.Heap(air(MANE, -44, -6), .17), np.random.default_rng(8)
    for z, w, n, s, y in ((-17, 21, 4, 11, -13.5), (-24, 18.5, 4, 12, -16), (-33, 13, 3, 12, -17)):
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            x = u * w + r.uniform(-.8, .8)
            h.add((x, y + 5 * u * u + r.uniform(-.7, .7), z + 3.4 * u * u), near((s * .98, s * .95, s * 1.45), r), (r.uniform(-4, 4) + 5, -9 * u, r.uniform(-9, 9)), taper=(1.3, 1.2))
    for x, z, y in ((-6.4, -20.5, -20), (6.6, -20.8, -20), (0, -21.4, -20.8), (-10, -29, -20), (10.4, -29.5, -20), (0, -31, -22)):
        h.add((x, y, z), near((8, 7.4, 12.5), r), (6, -x * .7, r.uniform(-7, 7)), taper=(1.35, 1.2))
    h.add((0, -20.6, -15.4), (13, 7, 6.4), (4, 0, 0))                # the lower lip
    h.add((0, -6, -23), (38, 16, 20))
    return h


def tail():
    h, r = B.Heap(air(MANE, -62, -28), .17), np.random.default_rng(12)
    for x, y, z, w, t in ((-7.4, -17.5, -38, 11.5, 8), (7.6, -17, -38.5, 11.5, -7), (0, -20, -41, 12, 2), (-3.8, -17.5, -48, 10.6, 9), (4.8, -17, -47.5, 10, -5), (.8, -18, -55.5, 8.8, -9)):
        h.add((x, y, z), (w, w * .92, w * 1.5), (4, t, r.uniform(-8, 8)), taper=(1.36, 1.24))
    h.add((3.2, -17, -62.5), (5.6, 5.6, 8), (0, -26, 8), taper=(1.7, 1.5))
    return h


def stache():
    h = B.Heap(air(MANE, -14, -3), .19)
    both(h, 5.6, -21, -8.8, (12, 7.6, 7.4), (0, 14, -9))
    both(h, 14.2, -18.6, -10.4, (10.4, 7, 6.4), (0, 2, -22))
    both(h, 21.2, -14.6, -8.6, (8, 5.6, 5), (0, -28, -34))
    return h


def brow(s):
    h = B.Heap(air(MANE, 11, 20), .18)
    for x, y, z, w, d, t, rot in ((6.4, -20.4, 14.6, 7.6, 5.8, 5.4, -10), (12, -20, 16, 8.4, 6.4, 6.6, 2), (17.4, -17.6, 15.2, 6.6, 5.6, 5, 20)):
        h.add((s * x, y, z), (w, d, t), (-6, s * rot, s * (x - 6) * -1.6))
    h.add((s * 20.6, -15.6, 13), (4, 4.2, 3.8), (0, s * 40, 0))
    return h


def chest():
    h, r = B.Heap(air(BUST, -92, -26, 1.2), .17), np.random.default_rng(21)
    for x, y, z, s in ((0, 6, -44, 34), (24, 8, -40, 28), (45, 9, -47, 27), (16, 2, -62, 34), (42, 2, -68, 30), (0, 2, -80, 36), (32, 0, -86, 32)):
        for k in (1, -1) if x else (1,):
            h.add((k * x, y, z), near((s * 1.08, s * .92, s * .84), r), (r.uniform(-6, 6), r.uniform(-8, 8), r.uniform(-12, 12)))
    for x, y, z, s in ((33, -4, -31, 14), (18, -3, -30, 13), (52, -2, -37, 14), (58, 6, -50, 15), (40, -8, -48, 15), (26, -11, -44, 14), (56, -8, -62, 15), (36, -13, -62, 16)):
        for k in (1, -1):
            h.add((k * x, y, z), near((s * 1.1, s, s), r), (r.uniform(-10, 10), r.uniform(-10, 10), r.uniform(-20, 20)))
    return h


def bank(seed, rows, low, high):
    """the clouds he leans on, before him; rows = (x, y, z, size) of its heads"""
    h, r = B.Heap(air(SNOW, low, high, 1.35), .17), np.random.default_rng(seed)
    for x, y, z, s in rows:
        h.add((x, y, z), near((s * 1.12, s, s * .9), r), (r.uniform(-7, 7), r.uniform(-7, 7), r.uniform(-14, 14)))
        turn = r.uniform(0, 6)
        for i in range(4 if s > 22 else 3):
            a = turn + i * 2.4
            d = np.array((math.cos(a), -.55, .55 + .5 * math.sin(a)))
            q = np.array((x, y, z)) + d / np.abs(d).max() * s * .47
            t = s * r.uniform(.42, .6)
            h.add(tuple(q), (t * 1.1, t, t), (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-20, 20)))
    return h


# the joints, in the model's own studs (x right, y up, front -Z); EventArrival.luau has the same numbers
SHOULDER, ELBOW, PALM = (30, -34, 11), (55, -60, -14), (55, -14, -14)
ARM = [S.bezier(((.045, -.10), (-.03, .22), (.02, .56), (.20, .585), (.50, .66)), t) for t in np.linspace(.04, .96, 8)]


def feathers():
    """one wing, spread to +x from its shoulder at 0: long quills, a second row over them, tufts of cloud along the arm"""
    def more(rows, n, wide):
        out = []
        for i in range(n):
            u = i * (len(rows) - 1) / (n - 1)
            k = min(int(u), len(rows) - 2)
            q = [a + (b - a) * (u - k) for a, b in zip(rows[k], rows[k + 1])]
            q[4] *= wide
            out.append(tuple(q))
        return tuple(out)
    S.GREAT, S.MID = more(S.GREAT, 9, .8), more(S.MID, 7, .86)
    H = 104
    rows = [(s.at(rot=(0, 0, -13)), p) for s, p in S.wing(H, great=("quillA", "quillB"), mid="down", arm="down", n=(9, 7), deep=.052, tilt=11, edge=.02)]
    h, r = B.Heap(air(MANE, -8, 62), .17), np.random.default_rng(5)
    turn = S.turn(0, 0, -13)
    for i, q in enumerate(ARM):
        q = turn @ np.array((q[0] * H, q[1] * H, 0))
        s = (15, 18, 19, 18.5, 17, 15, 12.5, 9.5)[i]
        h.add((-q[0], -4.6, q[1]), near((s, s * .74, s * .92), r), (r.uniform(-8, 8), r.uniform(-14, 14), r.uniform(-9, 9)))
        if i % 2:
            h.add((-q[0] + r.uniform(-4, 4), -9.4, q[1] - s * .3), near((s * .62, s * .5, s * .56), r), (r.uniform(-8, 8), r.uniform(-20, 20), 0))
    return rows, h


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


@made
def Boreas():
    kit = T.Set("Kit", loose=True)                                               # what is not cloud, in the game's axes
    kit.add(S.rbox((45, 41, 35), 14, 3, (.93, .95)), "skin", part="Face")
    kit.add(S.rbox((30, 14, 12), 5, 2), "skin", at=(0, 13.6, -11), part="Face")  # the forehead over the eyes
    for s in (1, -1):
        kit.add(S.ball((15.5, 12.6, 12), 14, 9, 2.7), "rose", at=(s * 14.6, -5, -14.6), rot=(0, s * -16, s * 6), part="Cheeks")
        kit.add(S.ball((11, 14, 6.4), 16, 10, 2.5), "white", at=(s * 9.6, 5.6, -15.8), rot=(0, s * -9, 0), part="Eyes")
        kit.add(S.ball((7.6, 10, 3.6), 14, 9, 2.4), "iris", at=(s * 8.9, 5.2, -18), rot=(0, s * -8, 0), part="Pupils", keep=True)
        kit.add(S.ball((5, 7, 3.4), 12, 8, 2.4), "pupil", at=(s * 8.8, 5.2, -18.9), rot=(0, s * -8, 0), part="Pupils", keep=True)
        kit.add(S.ball((2.3, 2.7, 1.6), 9, 6), "white", at=(s * 8.8 + 1.5, 7.6, -20.4), part="Pupils", keep=True)
        kit.add(S.ball((12.4, 15, 11.8), 16, 10, 2.5), "skin", at=(s * 9.6, 5.6, -16), rot=(0, s * -9, 0), part="Lids")
        arc = [(s * 9.6 + 5.2 * math.sin(a), 2.4 + 3.6 * math.cos(a), -21.6 + 1.3 * abs(math.sin(a)) - .4 * math.cos(a)) for a in np.linspace(-1.35, 1.35, 9)]
        kit.add(S.tube(arc, .85, 7), "pupil", part="Arcs", keep=True)
    kit.add(S.ball((11.4, 9.8, 11), 14, 9, 2.6), "nose", at=(0, -1.4, -20.6), part="Nose")
    kit.add(S.rbox((19, 13, 5), 2.4, 2), "mouth", at=(0, -14.6, -16.4), part="Mouth")
    kit.add(S.ball((11, 6, 5), 12, 8, 2.4), "tongue", at=(0, -19, -18), part="Mouth", keep=True)
    kit.add(S.hoop([(3, -1.7), (5, -2.2), (6.2, 0), (5, 2.2), (3, 1.7), (2.6, 0)], 20, 80), "nose", at=(0, -13.4, -23.4), part="Blow")
    kit.add(S.ball((7.4, 7.4, 3), 14, 8), "mouth", at=(0, -13.4, -22.6), part="Blow", keep=True)
    # the laurel: two sprigs that meet over the forehead, leaves in pairs
    leaf = S.plate(S.blade(0, 0, 9.2, 0, 4.6, .05, .3, .3, 4), 1.5, .6, 1)
    for s in (1, -1):
        way = [(s * 26, 6, -9), (s * 25.4, 15, -13), (s * 19.6, 21.4, -17.6), (s * 11, 24, -20.6), (s * 6.4, 24.6, -21.4)]
        path = np.array([S.bezier(way, t) for t in np.linspace(0, 1, 7)])
        kit.add(S.tube(path, .9, 6), "gold", part="Laurel")
        for i in range(6):
            p, d = (path[i] + path[i + 1]) / 2, path[i + 1] - path[i]
            a = math.degrees(math.atan2(d[1], d[0]))
            y = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
            for t in (1, -1):
                kit.add(leaf, "gold2" if (i + (t > 0)) % 2 else "gold", at=p + (0, 0, -.9), rot=S.turn(0, 0, a + t * 27) @ S.turn(-14 * t, y, 0), part="Laurel", up=(0, 1, -.4))
    kit.add(S.ball((4.6, 4.6, 4)), "gold2", at=(0, 24.8, -22), part="Laurel")
    # icicles: in the beard, at the ends of the brows
    for x, y, z, h, w, part in ((-18.5, -29, -18.6, 15, 4.6, "Beard"), (18.6, -29, -18.6, 13, 4.4, "Beard"), (-11.6, -40, -20.6, 17, 5, "Beard"), (12, -40, -20.4, 15, 4.8, "Beard"),
                                (-9.4, -47, -19, 12, 4, "Tail"), (9.6, -47, -19, 13, 4, "Tail"), (-23, -11, -17, 8, 3, "Face"), (23, -11, -17, 9, 3, "Face"),
                                (-20.6, 12, -17.6, 7, 2.6, "BrowL"), (20.6, 12, -17.6, 7, 2.6, "BrowR")):          # x, its upper end, z, long, wide
        kit.add(S.lathe([(0, 0), (w * .16, h * .12), (w * .5, h * .85), (w * .3, h), (0, h)], 7), "ice", at=(x, y - h, z), part=part, up=(0, -1, 0))
    # his right hand, open, its palm looks to where he looks; drawn as he waves
    hand = np.array(PALM)
    kit.add(S.rbox((15.6, 14, 7), 3, 2, (1.1, 1)), "skin", at=hand, part="Hand")
    for i, (x, y, l, t) in enumerate(((-6.6, 11, 10.5, 11), (-2.3, 12.6, 12.4, 4), (2.2, 12.4, 12, -4), (6.4, 10.4, 10, -12))):
        kit.add(S.rbox((4.3, l, 4.8), 1.9, 2), "skin", at=hand + (x, y, -.4), rot=(6, 0, t), part="Hand")
    kit.add(S.rbox((5, 12, 5.2), 2.2, 2), "skin", at=hand + (-10.2, 1.6, -1.6), rot=(8, 0, 46), part="Hand")
    kit.add(S.rbox((12, 36, 10), 4, 2, (.9, .9)), "skin", at=hand + (0, -24, .6), part="Hand")
    cuff, r, c0 = B.Heap(air(MANE, -64, -22), .17), np.random.default_rng(31), hand @ TO
    for z, w, n in ((-14, 7.6, 7), (-24, 9, 7), (-36, 10.4, 7)):
        for i in range(n):
            a = math.tau * (i + r.uniform(-.2, .2)) / n
            cuff.add(tuple(c0 + (w * math.cos(a), w * .9 * math.sin(a), z + r.uniform(-1.4, 1.4))), near((9, 9, 10.5), r), (r.uniform(-9, 9), r.uniform(-9, 9), math.degrees(a)))
    cuff.add(tuple(c0 + (0, 0, -30)), (17, 16, 30))
    parts = {"": []}
    for name, v, f, c, n in kit.meshes():
        parts.setdefault(name, []).append((v @ TO, f, c * 255, n @ TO))
    blocks = {"Hair": hair(), "Beard": beard(), "Tail": tail(), "Face": stache(), "BrowL": brow(1), "BrowR": brow(-1), "Chest": chest(), "Hand": cuff,
              "BankM": bank(41, ((0, -34, -84, 34), (-28, -36, -78, 32), (27, -35, -80, 33), (-14, -44, -98, 32), (16, -44, -100, 32), (-44, -40, -96, 30), (43, -40, -96, 30)), -116, -58),
              "BankL": bank(42, ((-66, -32, -80, 38), (-94, -26, -88, 34), (-54, -40, -68, 25), (-80, -34, -64, 23), (-116, -22, -98, 27), (-78, -42, -102, 32), (-104, -34, -108, 26)), -122, -50),
              "BankR": bank(43, ((66, -32, -78, 37), (95, -26, -86, 36), (55, -40, -70, 24), (84, -34, -62, 24), (118, -22, -98, 26), (77, -42, -102, 33), (105, -34, -108, 27)), -122, -50)}
    for name, h in blocks.items():
        parts.setdefault(name, []).append(h.mesh())
        print("  heap", name, len(h.blocks), "blocks", len(parts[name][-1][1]), "triangles", flush=True)
    # the wings, each from its own shoulder: his right one is at +x here (he looks toward -Z), so the game's part WingR is that at +x
    rows, tufts = feathers()
    for s, name in ((1, "WingR"), (-1, "WingL")):
        w = T.Set("Wing")
        w.group(rows, at=(s * SHOULDER[0], SHOULDER[1], SHOULDER[2]), mirror=s < 0, up=(s, .22, 0))
        for _, v, f, c, n in w.meshes():
            parts.setdefault(name, []).append((v @ TO, f, c * 255, n @ TO))
        v, f, c, n = tufts.mesh()
        k = np.array((s, 1, 1))
        parts[name].append((v * k + (-s * SHOULDER[0], SHOULDER[2], SHOULDER[1]), f if s > 0 else f[:, ::-1], c, n * k))
    whole = {k: B.join(*m) for k, m in parts.items() if m}
    tris = {"Face": 3000, "Hair": 8000, "Beard": 6400, "Tail": 3000, "Chest": 5200, "WingL": 7600, "WingR": 7600, "BankM": 5200, "BankL": 5200, "BankR": 5200, "Hand": 5200,
            "Laurel": 3200, "BrowL": 900, "BrowR": 900, "Cheeks": 900}
    head = ["Face", "Cheeks", "Nose", "Hair", "Laurel", "BrowL", "BrowR", "Beard", "Tail", "Chest"]
    alone = [["WingL"], ["WingR"], ["BankM", "BankL", "BankR"], ["Hand"], ["Blow"], ["Arcs"], ["Mouth"], ["Lids"]]
    return lit("Boreas", whole, [(head, ()), (["Eyes", "Pupils"], ("Face", "BrowL", "BrowR", "Hair", "Nose"))] + [(g, ()) for g in alone], tris, 34)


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


@T.model
def FrostBeard():
    """a beard, a moustache and two brows of snow for a head 1.2 wide, 0, 0, 0 the middle of the head: the giant's own, small"""
    m = T.Set("FrostBeard", grow=2.2, least=900, reach=.5)
    lock = lambda x, y, z, w, h, t: m.add(brick((w, h, w * .9), .24, (1, 1)), "snow", at=(x, y, z), rot=(4, 0, t))                  # noqa: E731
    for x, y, z, w, h, t in ((-.58, -.24, -.3, .3, .5, 4), (.58, -.24, -.3, .3, .5, -4), (-.44, -.52, -.52, .36, .56, 8), (.44, -.52, -.52, .36, .56, -8), (0, -.62, -.66, .42, .6, 0),
                             (-.24, -.68, -.6, .36, .7, 5), (.24, -.68, -.6, .36, .7, -5), (-.12, -1.0, -.6, .34, .62, 4), (.15, -1.04, -.58, .32, .6, -5), (.03, -1.36, -.56, .24, .5, -10)):
        lock(x, y, z, w, h, t)
    for s in (1, -1):
        m.add(brick((.4, .2, .24), .26), "white", at=(s * .19, -.2, -.7), rot=(0, s * 6, s * -14))
        m.add(brick((.3, .16, .2), .26), "white", at=(s * .46, -.21, -.62), rot=(0, s * 14, s * 16))
        m.add(brick((.4, .17, .2), .26), "white", at=(s * .28, .38, -.64), rot=(0, s * 8, s * 10))
    return m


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
