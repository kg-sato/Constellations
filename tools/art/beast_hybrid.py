"""Test of 27 December (owner: "try doing a hybrid between this version and the pixel / bit style"): the finished builders of
tools/art/beasts, with another surface.
    python tools/art/turn.py tools/art/beast_hybrid.py <cubes|pixels|both> <Id ...> [pitch=0.3]
cubes  = the skins (body, limbs, head) become small cubes in steps, coloured like pixel art; horns, claws, teeth, plates of glow, hair,
         wings and eyes stay carved
pixels = the carved planes stay, a tile of square pixels takes the place of the studs and the colours go in steps
Pictures: qa/beasts/hybrid/<Id>_<mode>.jpg. Models go to qa/beasts/hybrid/models, nothing in the game changes."""
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import beast_facets as F  # noqa: E402
import pet_seats as T  # noqa: E402
import studlib as S  # noqa: E402

OUT = os.path.join(F.QA, "hybrid")
TILE = os.path.join(OUT, "pixel_tile.png")
STEP = 26        # of 255: how far two tones of the pixel art lie apart


def tone(c, step=STEP):
    return np.clip(np.round(np.asarray(c, float) / step) * step, 0, 255)


def winding(tree, n, lo, h, dims):
    """how often each cell centre lies inside the closed skins, seen along each axis; two of three axes decide"""
    votes = np.zeros(dims, int)
    for ax in range(3):
        u, v = [a for a in range(3) if a != ax]
        way = Vector([1.0 if a == ax else 0.0 for a in range(3)])
        for i in range(dims[u]):
            for j in range(dims[v]):
                p = np.zeros(3)
                p[u], p[v], p[ax] = lo[u] + (i + .5) * h + 1e-5, lo[v] + (j + .5) * h + 1e-5, lo[ax] - h
                at, hits = Vector(p), []
                for _ in range(200):
                    q, nor, k, d = tree.ray_cast(at, way)
                    if q is None:
                        break
                    hits.append((q[ax], -np.sign(n[k][ax])))
                    at = q + way * 1e-4
                if not hits:
                    continue
                s = lo[ax] + (np.arange(dims[ax]) + .5) * h
                w = sum(np.where(s > z, d, 0) for z, d in hits) > 0
                ix = [slice(None)] * 3
                ix[u], ix[v] = i, j
                votes[tuple(ix)] += w
    return votes >= 2


BIG = ("Mane", "Wing", "Tail", "Crest", "Crown", "Fin", "Ear", "Sail", "Neck")


def grains(p, high):
    """for the look `full`: the hard pieces of a part that become cubes too: all of a mane, wing or tail, elsewhere what is larger than a claw"""
    hard = [i for i, on in enumerate(p.uvs) if not on]
    if p.name.startswith(BIG):
        return [i for i in hard if np.ptp([tuple(p.verts[j]) for j in p.faces[i]], 0).max() > 0]
    twin = {}

    def root(i):
        while twin.setdefault(i, i) != i:
            i = twin[i]
        return i
    for i in hard:
        for j in p.faces[i][1:]:
            twin[root(j)] = root(p.faces[i][0])
    box = {}
    for i in hard:
        box.setdefault(root(p.faces[i][0]), []).append(i)
    out = []
    for ids in box.values():
        q = np.array([tuple(p.verts[j]) for i in ids for j in p.faces[i]])
        if np.ptp(q, 0).max() > high * .13:
            out += ids
    return out


def cubes(b, pitch, full=False):
    v = np.array([tuple(q) for n in b.pet.order if b.pet.parts[n].kind != "lid" for q in b.pet.parts[n].verts])
    wide = pitch / (b.game / np.ptp(v[:, 2]))
    zero = np.array([0, 0, v[:, 2].min()])
    for p in b.pet.parts.values():
        head = p.name.startswith(("Head", "Jaw")) or (p.parent or "").startswith(("Head", "Jaw"))
        h = wide * (.56 if head else 1)                     # a face needs finer cubes: brow, eye and lip carry its mood
        own = [i for i, on in enumerate(p.uvs) if on] if p.kind == "part" else []
        soft = len(own) < 12
        if full and p.kind == "part":
            own += grains(p, np.ptp(v[:, 2]))
            if soft and not head:
                h = wide * 1.1
        p.raw, p.rawf, p.rawu = list(p.verts), list(p.faces), list(p.uvs)
        if p.kind in ("glow", "face", "lid"):              # what lies on a skin comes out by half a cube
            up = b.pet.parts.get(p.parent)
            if p.kind == "face" or up is None:              # teeth and the inside of a mouth stay where they are
                continue
            own_ = [i for i, on in enumerate(getattr(up, "rawu", up.uvs)) if on]
            if not own_:
                continue
            skin = BVHTree.FromPolygons([tuple(q) for q in (up.raw if hasattr(up, "raw") else up.verts)], [(up.rawf if hasattr(up, "raw") else up.faces)[i] for i in own_])
            top = {}
            for i, q in enumerate(p.verts):
                got = skin.find_nearest(q)
                top[i] = got[1] * h * .2 if got[0] is not None and (q - got[0]).length < h else Vector()
            twin = list(range(len(p.verts)))                # an eye or a gem comes out as one piece, so it keeps its shape
            def root(i):
                while twin[i] != i:
                    i = twin[i]
                return i
            for f in p.faces:
                for i in f[1:]:
                    twin[root(i)] = root(f[0])
            piece = {}
            for i in range(len(p.verts)):
                piece.setdefault(root(i), []).append(i)
            for ids in piece.values():
                way = sum((top[i] for i in ids), Vector()) / len(ids)
                for i in ids:
                    p.verts[i] = p.verts[i] + way
            continue
        if len(own) < 12:
            continue
        V = np.array([tuple(q) for q in p.verts])
        tri = [p.faces[i] for i in own]
        n = np.cross(V[[t[1] for t in tri]] - V[[t[0] for t in tri]], V[[t[2] for t in tri]] - V[[t[0] for t in tri]])
        tree = BVHTree.FromPolygons([tuple(q) for q in V], tri)
        used = V[sorted({i for t in tri for i in t})]
        lo = zero + np.floor((used.min(0) - zero) / h - 1) * h
        dims = tuple(np.ceil((used.max(0) - lo) / h + 1).astype(int))
        solid = winding(tree, n, lo, h, dims)
        for c in np.argwhere(~solid):                       # thin pieces must not vanish
            q = lo + (c + .5) * h
            got = tree.find_nearest(Vector(q), h * (.6 if soft else .28))
            if got[0] is not None:
                solid[tuple(c)] = True
        for g in b.pet.parts.values():                      # no cube stands before an eye, a gem or a glowing crack
            if g.kind != "glow" or g.parent != p.name or not head:
                continue
            gv, gf = getattr(g, "raw", g.verts), getattr(g, "rawf", g.faces)
            light = BVHTree.FromPolygons([tuple(q) for q in gv], gf)
            for c in np.argwhere(solid):
                q = Vector(lo + (c + .5) * h)
                got = light.find_nearest(q, h * 1.1)
                if got[0] is not None and (q - got[0]).dot(got[1]) > -h * .45:
                    solid[tuple(c)] = False
        out = np.ones(tuple(d + 2 for d in dims), bool)      # hollows that nobody can look into are filled: fewer faces
        out[1:-1, 1:-1, 1:-1] = False
        free = ~np.pad(solid, 1)
        while True:
            more = out.copy()
            for ax in range(3):
                for s in (1, -1):
                    more |= np.roll(out, s, ax)
            more &= free
            if (more == out).all():
                break
            out = more
        solid = ~out[1:-1, 1:-1, 1:-1]
        quads = []
        pad = np.pad(solid, 1)
        for ax in range(3):
            u, w = [a for a in range(3) if a != ax]
            for sign in (1, -1):
                open_ = solid & ~np.roll(pad, -sign, ax)[1:-1, 1:-1, 1:-1]
                for k in range(dims[ax]):
                    cells = np.argwhere(np.take(open_, k, ax))
                    col = {}
                    for i, j in cells:
                        q = np.zeros(3)
                        q[u], q[w], q[ax] = lo[u] + (i + .5) * h, lo[w] + (j + .5) * h, lo[ax] + (k + .5 + .5 * sign) * h
                        f = tree.find_nearest(Vector(q))[2]
                        col[i, j] = tuple(tone(p.cols[own[f]], 40 if soft else STEP))
                    while col:                              # squares of one colour become one face
                        i, j = min(col)
                        c, a, e = col[i, j], 1, 1
                        while col.get((i, j + e)) == c:
                            e += 1
                        while all(col.get((i + a, j + x)) == c for x in range(e)):
                            a += 1
                        for x in range(a):
                            for y in range(e):
                                del col[i + x, j + y]
                        z = lo[ax] + (k + (sign > 0)) * h
                        r = []
                        for x, y in ((i, j), (i + a, j), (i + a, j + e), (i, j + e)):
                            q = np.zeros(3)
                            q[u], q[w], q[ax] = lo[u] + x * h, lo[w] + y * h, z
                            r.append(q)
                        m = np.cross(r[1] - r[0], r[2] - r[0])[ax] * sign
                        quads.append((r if m > 0 else r[::-1], c))
        rest = [i for i in range(len(p.faces)) if i not in set(own)]
        faces, cols, uvs = [p.faces[i] for i in rest], [p.cols[i] for i in rest], [p.uvs[i] for i in rest]
        verts, seen = list(p.verts), {}
        for r, c in quads:
            ids = []
            for q in r:
                key = tuple(np.round(q / 1e-4).astype(int))
                if key not in seen:
                    seen[key] = len(verts)
                    verts.append(Vector(q))
                ids.append(seen[key])
            faces += [(ids[0], ids[1], ids[2]), (ids[0], ids[2], ids[3])]
            cols += [c, c]
            uvs += [False, False]
        p.verts, p.faces, p.cols, p.uvs = verts, faces, cols, uvs


def tile():
    """32 x 32 squares, 4 to a stud, each a little lighter or darker"""
    import bpy
    rng = np.random.default_rng(4)
    g = np.repeat(np.repeat(rng.choice([.80, .88, .94, 1.0, 1.0], (32, 32)), 16, 0), 16, 1)
    im = bpy.data.images.new("t", 512, 512)
    a = np.ones((512, 512, 4), np.float32)
    a[..., :3] = g[..., None]
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw, im.file_format = TILE, "PNG"
    im.save()


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    pitch = next((float(a[6:]) for a in args if a.startswith("pitch=")), 0.0)
    modes = ("cubes", "pixels") if args[0] == "both" else (args[0],)        # full = cubes for all but the small details
    F.OUT = T.OUT = os.path.join(OUT, "models")
    os.makedirs(F.OUT, exist_ok=True)
    stud = S.STUD_TEX
    for pid in (a for a in args[1:] if "=" not in a):
        for mode in modes:
            S.new_scene()
            S._mats.clear()
            spec = importlib.util.spec_from_file_location(pid, os.path.join(F.HERE, "beasts", pid + ".py"))
            mod = importlib.util.module_from_spec(spec)
            sys.modules["beast_facets"] = F
            spec.loader.exec_module(mod)
            b = mod.build()
            most = {"Common": 10000, "Uncommon": 10000, "Rare": 11000, "Epic": 14000, "Legendary": 15000, "Mythic": 16000}.get(b.pet.rarity, 20000)
            fine = 46
            while mode in ("cubes", "full"):                # as fine as its share of triangles allows
                cubes(b, pitch or b.game / fine, mode == "full")
                n = sum(len(p.faces) for p in b.pet.parts.values())
                if pitch or n <= most / 1.2 or fine < 20:
                    print("CUBES", pid, fine, n)
                    break
                fine *= max(.8, (most / 1.2 / n) ** .5 * .98)
                S.new_scene()
                b = mod.build()
            if mode in ("cubes", "full"):
                S.STUD_TEX = stud
            else:
                tile()
                S.STUD_TEX = TILE
                F.STUD = 4
                for p in b.pet.parts.values():
                    if p.kind == "part":
                        p.cols = [tuple(tone(c)) for c in p.cols]
            b.finish()
            F.STUD = .5
            F.views(pid, os.path.join(OUT, f"{pid}_{mode}.jpg"))


main()
