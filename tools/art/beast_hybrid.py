"""The hybrid look (owner, 27 December: "try doing a hybrid between this version and the pixel / bit style"): the finished builders of
tools/art/beasts with another surface. One mode and one Id per process.
    python tools/art/turn.py tools/art/beast_hybrid.py set <Id> [fine=32]         the second complete set: assets/models/BeastsHybrid/<Id>.glb, .json
    python tools/art/turn.py tools/art/beast_hybrid.py <cubes|full|pixels> <Id>   only to look at: qa/beasts/hybrid/<Id>_<mode>.jpg
cubes  = the skins (body, limbs, head) become small cubes in steps, coloured like pixel art; horns, claws, teeth, lights, hair, wings, eyes
         and small painted signs stay carved
full   = the hard pieces that are larger than a claw become cubes too
pixels = the carved planes stay, a tile of square pixels takes the place of the studs and the colours go in steps
set    = cubes, with the box, hinges, effect places and seat of the carved twin, so that moves, auras and the installer need no change;
         pictures in qa/beasts/hybrid/set. python tools/hybrid_check.py compares both sets.
fine   = cubes over the height of the creature (46 looked no better and cost a quarter more); it is lowered until the creature keeps the
         triangles of its rarity"""
import importlib.util
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import beast_facets as F  # noqa: E402
import studlib as S  # noqa: E402

OUT = os.path.join(F.QA, "hybrid")
TILE = os.path.join(OUT, "pixel_tile.png")
STEP = 26        # of 255: how far two tones of the pixel art lie apart


def tone(c, step=STEP):
    """the colour in steps of lightness; its hue goes in finer steps, so that a brown stays brown"""
    r, g, b = np.moveaxis(np.asarray(c, float), -1, 0)
    y = .299 * r + .587 * g + .114 * b
    u, v = (np.round((q - y) / (step * .55)) * step * .55 for q in (b, r))
    y = np.round(y / step) * step
    r, b = y + v, y + u
    return np.clip(np.stack([r, (y - .299 * r - .114 * b) / .587, b], -1), 0, 255)


def winding(V, T, lo, h, dims):
    """along how many of the three axes a cell centre lies inside the closed skins; two decide"""
    votes = np.zeros(dims, int)
    for ax in range(3):
        u, v = [a for a in range(3) if a != ax]
        step = np.zeros((dims[u], dims[v], dims[ax] + 1), int)
        P = (V[T] - lo) / h - .5                            # in cells: a cell's centre is a whole number
        U, W, Z = P[..., u] - 1.3e-4, P[..., v] - 1.7e-4, P[..., ax]
        area = (U[:, 1] - U[:, 0]) * (W[:, 2] - W[:, 0]) - (U[:, 2] - U[:, 0]) * (W[:, 1] - W[:, 0])
        side = -np.sign(area) * (1 if ax != 1 else -1)
        for t in np.nonzero(abs(area) > 1e-9)[0]:
            a, b = U[t], W[t]
            i = np.arange(max(0, int(np.ceil(a.min()))), min(dims[u] - 1, int(np.floor(a.max()))) + 1)
            j = np.arange(max(0, int(np.ceil(b.min()))), min(dims[v] - 1, int(np.floor(b.max()))) + 1)
            if not len(i) or not len(j):
                continue
            x, y = i[:, None], j[None]
            r = ((a[1] - x) * (b[2] - y) - (a[2] - x) * (b[1] - y)) / area[t]
            q = ((a[2] - x) * (b[0] - y) - (a[0] - x) * (b[2] - y)) / area[t]
            on = (r >= 0) & (q >= 0) & (r + q <= 1)
            if on.any():
                k = np.clip(np.ceil(r * Z[t, 0] + q * Z[t, 1] + (1 - r - q) * Z[t, 2]).astype(int), 0, dims[ax])
                x, y = np.nonzero(on)
                np.add.at(step, (i[x], j[y], k[on]), int(side[t]))
        votes += np.moveaxis(np.cumsum(step, 2)[..., :-1] > 0, 2, ax)
    return votes


def points(V, T, gap):
    """places on the triangles, no further than about `gap` apart"""
    out = []
    for a, b, c in V[T]:
        n = int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / gap)) + 1
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
        on = i + j <= n
        out.append(a + (b - a) * (i[on] / n)[:, None] + (c - a) * (j[on] / n)[:, None])
    return np.vstack(out)


# ------------------------------------------------ small painted signs stay carved: their faces are remembered on the way into a part
_mark, _put, ROUND_ = F.Skin.mark, F.Beast.put, (0, 0, 0)


class Sign(np.ndarray):
    """a colour that belongs to a painted sign"""


def mark(self, windows, colour, sides=True, **k):
    before = list(self.c)
    _mark(self, windows, colour, sides, **k)
    way = k.get("facing")
    if way is None or tuple(way) != ROUND_:                 # what runs all round is no sign: a cape, a stocking, a belly
        old = {id(c) for c in before}
        self.c = [c if id(c) in old else np.array(c, float).view(Sign) for c in self.c]
    return self


def put(self, name, *skins, studs=True):
    p = self.pet.parts[name]
    tags = p.__dict__.setdefault("sign", [])
    for s in skins:
        for q, c in zip(s.q, s.c):
            n = len(p.faces)
            _put(self, name, F.Skin([q], [c]), studs=studs)
            tags += [isinstance(c, Sign)] * (len(p.faces) - n)
    return p


F.Skin.mark, F.Beast.put = mark, put


def groups(faces, ids):
    """the faces `ids` that hang together -> [[ids], ...]"""
    twin = {}

    def root(i):
        while twin.setdefault(i, i) != i:
            i = twin[i]
        return i
    for i in ids:
        for j in faces[i][1:]:
            twin[root(j)] = root(faces[i][0])
    out = {}
    for i in ids:
        out.setdefault(root(faces[i][0]), []).append(i)
    return list(out.values())


def plate(V, T, up, down):
    """a patch of a skin as a thin piece of its own: its top `up` over the skin, its rim `down` under it -> [corners, ...]"""
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    at, rim = {}, {}
    for t, m in zip(T, n):
        for a, b in zip(t, np.roll(t, -1)):
            at[a] = at.get(a, 0) + m
            rim[a, b] = 1
    way = {a: m / max(np.linalg.norm(m), 1e-12) for a, m in at.items()}
    out = [np.array([V[a] + way[a] * up for a in t]) for t in T]
    for a, b in rim:
        if (b, a) not in rim:
            out.append(np.array([V[a] - way[a] * down, V[b] - way[b] * down, V[b] + way[b] * up, V[a] + way[a] * up]))
    return out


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


def cover(solid, lo, h, V, T, side=.6, skin=None, deep=.48):
    """takes away the cubes that stand before the faces T (an eye, a gem, a painted sign), so that nothing drowns.
    skin = only where nothing of this skin lies over T. side, deep = how far beside and behind T it goes, in cubes.
    Behind a cube that goes at least half of the place must be full, or a thin arm would fall apart"""
    most, full = np.array(solid.shape) - 1, solid.astype(int)
    for ax in range(3):
        full = full + np.roll(full, 1, ax) + np.roll(full, -1, ax)      # full cubes among the 27 round each one
    was = solid & (full >= 14)
    for a, b, c in V[T]:
        n = np.cross(b - a, c - a)
        n = n / max(np.linalg.norm(n), 1e-12)
        q = points(np.array([a, b, c]), np.array([[0, 1, 2]]), h * .4)
        if skin is not None:
            way = Vector(n)
            near = [skin.find_nearest(Vector(x)) for x in q]              # not what is buried in the skin, either
            q = q[[g[0] is None or (Vector(x) - g[0]).dot(g[1]) > -h * .08 for x, g in zip(q, near)]]
            q = q[[skin.ray_cast(Vector(x) + way * 1e-3, way, h * 3)[0] is None for x in q]]
            if not len(q):
                continue
        cell = np.floor((q - lo) / h).astype(int)[:, None] + NEAR[None]
        d = lo + (cell + .5) * h - q[:, None]
        high = d @ n
        flat = np.linalg.norm(d - high[..., None] * n, axis=2)
        on = (high > -deep * h * abs(n).sum()) & (high < 1.7 * h) & (flat < side * h) & (cell >= 0).all(2) & (cell < solid.shape).all(2)
        cell, back = cell[on], np.where(abs(n) > .5 * abs(n).max(), np.sign(n), 0).astype(int)
        solid[tuple(cell[was[tuple(np.clip(cell - back, 0, most).T)]].T)] = False


def size(V, T):
    return np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum() / 2


def core(G, T, skin, wide):
    """is this light a body of its own under the skin, that shows only through gaps?"""
    if size(G, T) < 90 * wide * wide:
        return False
    hid = 0
    for a, b, c in G[T]:
        n = np.cross(b - a, c - a)
        n = Vector(n / max(np.linalg.norm(n), 1e-12))
        hid += skin.ray_cast(Vector((a + b + c) / 3) + n * 1e-3, n, wide * 6)[0] is not None
    return hid > .3 * len(T)


NEAR = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)])
KEEP = ("verts", "faces", "cols", "uvs")


def cubes(b, pitch, full=False):
    parts = b.pet.parts
    for p in parts.values():                                # it may run again with larger cubes
        if not hasattr(p, "raw"):
            p.raw = {k: list(getattr(p, k)) for k in KEEP}
        for k in KEEP:
            setattr(p, k, list(p.raw[k]))
    arr = {n: np.array([tuple(q) for q in p.raw["verts"]]).reshape(-1, 3) for n, p in parts.items()}
    v = np.vstack([arr[n] for n in b.pet.order if parts[n].kind != "lid"])
    low, top_ = v.min(0), v.max(0)
    wide = pitch / (b.game / np.ptp(v[:, 2]))
    zero = np.array([0, 0, low[2]])
    for n, p in parts.items():                              # a hinge that comes from the middle of a part stays where it is
        if p.kind == "part" and p.pivot is None and len(arr[n]):
            p.pivot = Vector((arr[n].min(0) + arr[n].max(0)) / 2)
    fine, made = {}, {}
    for n, p in parts.items():
        head = n.startswith(("Head", "Jaw")) or (p.parent or "").startswith(("Head", "Jaw"))
        fine[n] = wide * (.56 if head else .7 if n.startswith(("Fore", "Hand", "Fist", "Arm")) else 1)      # a face needs finer cubes: brow, eye and lip carry its mood; so do fingers
    for n, p in parts.items():
        h, V = fine[n], arr[n]
        faces, on = p.raw["faces"], [i for i, u in enumerate(p.raw["uvs"]) if u]
        if p.kind in ("glow", "lid"):                       # what lies on a skin comes out by a fifth of a cube; one piece keeps its shape
            up = parts.get(p.parent)
            own = [i for i, u in enumerate(up.raw["uvs"]) if u] if up else []
            if len(own) < 12:
                continue
            tree = BVHTree.FromPolygons([tuple(q) for q in arr[p.parent]], [up.raw["faces"][i] for i in own])
            for ids in groups(faces, range(len(faces))):
                ids = sorted({j for i in ids for j in faces[i]})
                got = [tree.find_nearest(Vector(V[i])) for i in ids]
                way = sum((g[1] for i, g in zip(ids, got) if g[0] is not None and (Vector(V[i]) - g[0]).length < fine[p.parent]), Vector()) / len(ids)
                for i in ids:
                    p.verts[i] = p.verts[i] + way * fine[p.parent] * .2
            continue
        own = list(on) if p.kind == "part" else []
        soft = len(own) < 12
        if full and p.kind == "part":
            own += grains(p, np.ptp(v[:, 2]))
            if soft and not n.startswith(("Head", "Jaw")):
                h = wide * 1.1
        if len(own) < 12:
            continue
        T = np.array([faces[i] for i in own])
        tag, sign = getattr(p, "sign", [False] * len(faces)), []
        for c in {tuple(p.raw["cols"][i]) for i in own if tag[i]}:                  # small painted signs stay carved
            for ids in groups(faces, [i for i in own if tag[i] and tuple(p.raw["cols"][i]) == c]):
                t = np.array([faces[i] for i in ids])
                if size(V, t) < 40 * wide * wide:
                    sign.append((t, c, ids))
        used = V[np.unique(T)]
        over = BVHTree.FromPolygons([tuple(q) for q in V], [tuple(t) for t in T])
        lights = []                                         # (corners, faces) of each light that lies on this part
        for m, g in parts.items():
            if g.kind == "glow" and g.parent == n:
                lights += [(arr[m], np.array([g.raw["faces"][i] for i in ids])) for ids in groups(g.raw["faces"], range(len(g.raw["faces"])))]
        # plates with light between them stay carved: in cubes the seams become lines with right angles, and those can form a sign that has no
        # place in a children's game (docs/CREATURE_BRIEF.md, signs)
        if any(core(G, t, over, wide) for G, t in lights):
            print("CARVED", n)
            continue
        for again in (True, False):
            lo = zero + np.floor((used.min(0) - zero) / h - 2) * h
            dims = tuple(np.ceil((used.max(0) - lo) / h + 2).astype(int))
            votes = winding(V, T, lo, h, dims)
            solid = votes >= 2
            area = size(V, T)
            thick = 4 * solid.sum() * h ** 3 / area         # of a tube: its width. An arm or a tail needs three cubes across, or it falls apart
            if not again or thick > h * 2.8:
                break
            h = max(thick / 2.8, h * .55)
        for c in np.argwhere(votes == 2):                   # plates without a back confuse one axis: what hangs outside goes
            q = Vector(lo + (c + .5) * h)
            g = over.find_nearest(q)
            if g[3] > h * .5 and (q - g[0]).dot(g[1]) > 0:
                solid[tuple(c)] = False
        q = points(V, T, h * .3)                            # thin pieces must not vanish
        cell = np.floor((q - lo) / h).astype(int)
        thin = np.linalg.norm(lo + (cell + .5) * h - q, axis=1) < h * (.6 if soft else .30)
        solid[tuple(cell[thin].T)] = True
        for k in range(0, len(q), 20000):                   # and every place of the skin has a cube next to it, so that a thin tail stays one piece
            c, x = cell[k:k + 20000], q[k:k + 20000]
            by = np.clip(c[:, None] + NEAR[None], 0, np.array(dims) - 1)
            held = (solid[tuple(np.moveaxis(by, 2, 0))] & (np.linalg.norm(lo + (by + .5) * h - x[:, None], axis=2) < h * .9)).any(1)
            solid[tuple(c[~held].T)] = True
        for t, _, _ in sign:
            cover(solid, lo, h, V, t)
        for G, t in lights:
            cover(solid, lo, h, G, t, skin=over)
        lie, mine = [], set(own)                            # bands, plates and hair that lie flat on the skin; not the sides of a horn
        for i, f in enumerate(faces):
            if i not in mine:
                a, c, e = V[list(f)]
                m = np.cross(c - a, e - a)
                g = over.find_nearest(Vector((a + c + e) / 3), h * 1.6)
                if g[0] is not None and np.linalg.norm(m) > 1e-12 and np.array(g[1]) @ m > .55 * np.linalg.norm(m):
                    lie.append(f)
        if lie:
            for ids in groups(lie, range(len(lie))):        # a small piece (a star, a rivet) needs all the place it covers, a band only its own
                t = np.array([lie[i] for i in ids])
                small = size(V, t) < 40 * wide * wide
                cover(solid, lo, h, V, t, .60 if small else .30, over, .36)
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
        drop = {i for _, _, ids in sign for i in ids}
        plain = [i for i in own if i not in drop] or own
        tree = BVHTree.FromPolygons([tuple(q) for q in V], [faces[i] for i in plain])
        tones = [tuple(tone(p.raw["cols"][i], 40 if soft else STEP)) for i in plain]
        quads = [(q, c) for t, c, _ in sign for q in plate(V, t, h * .12, h * 1.05)]
        pad = np.pad(solid, 1)
        for ax in range(3):
            u, w = [a for a in range(3) if a != ax]
            for way in (1, -1):
                open_ = solid & ~np.roll(pad, -way, ax)[1:-1, 1:-1, 1:-1]
                for k in range(dims[ax]):
                    col = {}
                    for i, j in np.argwhere(np.take(open_, k, ax)):
                        q = np.zeros(3)
                        q[u], q[w], q[ax] = lo[u] + (i + .5) * h, lo[w] + (j + .5) * h, lo[ax] + (k + .5 + .5 * way) * h
                        col[int(i), int(j)] = tones[tree.find_nearest(Vector(q))[2]]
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
                        r = []
                        for x, y in ((i, j), (i + a, j), (i + a, j + e), (i, j + e)):
                            q = np.zeros(3)
                            q[u], q[w], q[ax] = lo[u] + x * h, lo[w] + y * h, lo[ax] + (k + (way > 0)) * h
                            r.append(q)
                        m = np.cross(r[1] - r[0], r[2] - r[0])[ax] * way
                        quads.append((r if m > 0 else r[::-1], c))
        rest = sorted(set(range(len(faces))) - set(own))
        p.faces, p.cols, p.uvs, seen = [faces[i] for i in rest], [p.raw["cols"][i] for i in rest], [p.raw["uvs"][i] for i in rest], {}
        made[n] = len(p.faces)
        for r, c in quads:
            ids = []
            for q in r:
                key = tuple(np.round(q / 1e-4).astype(int))
                if key not in seen:
                    seen[key] = len(p.verts)
                    p.verts.append(Vector(q))
                ids.append(seen[key])
            for i in range(1, len(ids) - 1):
                p.faces.append((ids[0], ids[i], ids[i + 1]))
                p.cols.append(c)
                p.uvs.append(False)
    for p in parts.values():                                # no studs between pixels
        p.cube = [False] * len(p.faces)
        if p.name in made:
            p.cube[made[p.name]:] = [True] * (len(p.faces) - made[p.name])
        p.uvs = [False] * len(p.faces)
    # the box of the creature stays the box of its carved twin: scale, hinges and effect places are measured from it
    body = [p for p in parts.values() if p.kind != "lid"]
    for p in parts.values():                                # corners that no face uses any more would count
        used = sorted({i for f in p.faces for i in f})
        new = {i: k for k, i in enumerate(used)}
        if len(used) < len(p.verts):
            p.verts, p.faces = [p.verts[i].copy() for i in used], [tuple(new[i] for i in f) for f in p.faces]
            if getattr(p, "offs", None):
                p.offs = [p.offs[i] for i in used]
        else:
            p.verts = [q.copy() for q in p.verts]
    for ax in range(3):
        for e, sg in ((low[ax], -1), (top_[ax], 1)):
            for p in body:
                for q in p.verts:
                    if (q[ax] - e) * sg > 0:
                        q[ax] = e
            now = max(q[ax] * sg for p in body for q in p.verts)
            if e * sg - now > 1e-7:
                for p in body:
                    for q in p.verts:
                        if q[ax] * sg > now - 1e-6:
                            q[ax] = e
    for p in body:                                          # what was pressed flat against the box is gone
        ok = [i for i, f in enumerate(p.faces) if (p.verts[f[1]] - p.verts[f[0]]).cross(p.verts[f[2]] - p.verts[f[0]]).length > 1e-9]
        p.faces, p.cols, p.uvs, p.cube = ([x[i] for i in ok] for x in (p.faces, p.cols, p.uvs, p.cube))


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


GROW = 1.1
MOST = {"Common": 10000, "Uncommon": 10000, "Rare": 11000, "Epic": 14000, "Legendary": 15000, "Mythic": 16000}         # triangles; all others 20000


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    mode, pid = args[0], args[1]
    fine = next((float(a[5:]) for a in args if a.startswith("fine=")), 32)
    carved = os.path.join(F.OUT, pid + ".json")
    F.OUT = os.path.join(F.ROOT, "assets", "models", "BeastsHybrid") if mode == "set" else os.path.join(OUT, "models")
    os.makedirs(F.OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "set"), exist_ok=True)
    S.new_scene()
    spec = importlib.util.spec_from_file_location(pid, os.path.join(F.HERE, "beasts", pid + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["beast_facets"] = F
    spec.loader.exec_module(mod)
    b = mod.build()
    if mode == "pixels":
        tile()
        S.STUD_TEX, F.STUD = TILE, 4
        for p in b.pet.parts.values():
            if p.kind == "part":
                p.cols = [tuple(tone(c)) for c in p.cols]
    else:
        most = MOST.get(b.pet.rarity, 20000) / GROW         # the light cuts some faces again
        while True:                                         # as fine as its share of triangles allows
            cubes(b, b.game / fine, mode == "full")
            n = sum(len(p.faces) for p in b.pet.parts.values())
            if n <= most or fine < 16:
                break
            fine *= max(.8, (most / n) ** .5 * .98)
        area = lambda p, on: sum((p.verts[f[1]] - p.verts[f[0]]).cross(p.verts[f[2]] - p.verts[f[0]]).length for f, o in zip(p.faces, on) if o)      # noqa: E731
        all_, soft = ([area(p, q) for p in b.pet.parts.values() if p.kind == "part" for q in [[True] * len(p.faces) if w else p.cube]] for w in (1, 0))
        print("CUBES", pid, "fine %.1f faces %d cubes %.2f of the surface" % (fine, n, sum(soft) / sum(all_)))
    b.finish(grow=GROW)
    if mode == "set":                                       # the rider stands where he stands on the carved twin
        path = os.path.join(F.OUT, pid + ".json")
        d, twin = json.load(open(path)), json.load(open(carved))
        d.update({k: twin[k] for k in ("seat_y", "seat_ahead") if k in twin})
        d["fine"] = round(fine, 1)
        json.dump(d, open(path, "w"), indent=1)
    F.STUD = .5
    F.views(pid, os.path.join(OUT, "set", pid + ".jpg") if mode == "set" else os.path.join(OUT, f"{pid}_{mode}.jpg"))


if __name__ == "__main__":
    main()
