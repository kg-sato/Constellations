"""boreas (2026-12-25): Frostfall's guest Boreas, the snow and the scarf of his two films and the clouds of his sky (docs/FROSTFALL.md). Since
2026-12-28 he, the scarf and the snow that sticks to a player are built in film_figures.py, in the creatures' MIX look; the heap, the ball and the
flake stay soft rounded blocks (softkit) with the light of the rendered block clouds in their colours (blockkit.lit). EventArrival.luau moves his
parts and has their joints; it swaps Eyes / Happy and Smile / Laugh / Oh.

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
import film_figures as FF  # noqa: E402
import setkit as T  # noqa: E402

S, P = T.S, T.paint
ICE = ((.40, .52, .92), (.72, .84, 1.0))
P("white", (236, 244, 255), (255, 255, 255), ICE)
P("ice", (236, 250, 255), (92, 186, 250), ICE)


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


@made
def FrostBall():
    from film_clouds import head
    p = snow(16, -.8, .8)
    head(p, (0, 0, .05), 1.02, (0, -.4, 1), (6, 0), (.5, .64))
    head(p, (0, 0, -.05), 1.0, (0, .4, -1), (6, 0), (.5, .64))
    return lit("FrostBall", {"Snow": p.mesh()}, [(["Snow"], ())], {"Snow": 900}, .7)


# Boreas himself, the snow that sticks to a player and the scarf: film_figures.py. EventArrival.luau has his joints
FF.into(T.MODELS, "Boreas", "FrostMan", "FrostScarf")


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
