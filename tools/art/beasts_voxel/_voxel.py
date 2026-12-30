"""_voxel: layered block sculptures with painted skin. An animal is a handful of boxes, each turned in its own direction; their faces stay large and calm, only their edges run off in
small steps. What is no block (leaves of a mane, claws, teeth, lips, horns, gold) is smooth.
    Block   one box of an animal in its own frame, cut into cells of the size h. slab(...) = a run of rounded rectangles along the frame's y, box(...) = one of them,
            egg(...) = an ellipsoid; cut=True takes away, tone = the name of a colour. Equal faces of a layer are merged into large rectangles
    leaf, tube, drop, ball      the smooth things
A part is a list of pieces dict(V, F, C, U, smooth): corners, faces, colour and picture place of every face corner. Runs in the system Python (numpy); _studio.py draws in Blender.
x = the creature's left, -y = its front, z = up, as in tools/art/beasts."""
import numpy as np

A = lambda *q: np.array(q if len(q) > 1 else q[0], float)                                                      # noqa: E731
LAP = .004                                                  # units by which neighbouring faces lap over each other
TILE = 3.2                                                  # so many units of the creature does the mottled picture cover


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def turn(x=0, y=0, z=0):
    """degrees about the three axes, x first"""
    a, b, c = np.radians((x, y, z))
    X = A([(1, 0, 0), (0, np.cos(a), -np.sin(a)), (0, np.sin(a), np.cos(a))])
    Y = A([(np.cos(b), 0, np.sin(b)), (0, 1, 0), (-np.sin(b), 0, np.cos(b))])
    Z = A([(np.cos(c), -np.sin(c), 0), (np.sin(c), np.cos(c), 0), (0, 0, 1)])
    return Z @ Y @ X


def along(a, b, side=(1, 0, 0)):
    """the frame of a limb: its y runs from a to b, its x is as near to `side` as it can be"""
    y = unit(A(b) - A(a))
    x = unit(A(side) - y * (A(side) @ y))
    return np.stack([x, y, np.cross(x, y)], 1)


def side_tone(N):
    """factors (n, 3) for colours by the direction of a face: bright and a little warm on top, deeper and cooler at the sides, most below. The game's light hardly tells the sides apart"""
    w = np.asarray(N, float) ** 2                           # shares of the six sides, for turned boxes
    up = N[:, 2] > 0
    return (w[:, 2] * up)[:, None] * A(1.0, 1.0, .985) + (w[:, 2] * ~up)[:, None] * A(.68, .67, .77) + w[:, :1] * A(.845, .845, .895) + w[:, 1:2] * A(.92, .915, .945)


def step_tone(deep, walls, edges=(False,) * 4, above=(0, 0, 0, 0), up=0.0):
    """factors for the four corners of a face of a step: a soft dark run at each side that touches a higher layer (walls), a light one at each outer edge (edges, only for faces one step wide,
    else the whole face grows light), a little darker for each layer that it lies deeper. Corners and sides go round: side 0 joins corners 0 and 1, side 1 corners 1 and 2, ...;
    above = how far each side lies upwards (-1 to 1): a ledge above throws more shade than one below;
    up = how far the face itself looks upwards: the game's sun presses pale paint together there, so it needs more difference"""
    dark, light, more = np.zeros(4), np.zeros(4), 1 + .8 * max(0, up)
    for e in range(4):
        for k in (e, (e + 1) % 4):
            if walls[e]:
                dark[k] = max(dark[k], (.15 + .05 * above[e]) * more)
            elif edges[e]:
                light[k] = .07
    return (1 - .035 * more * min(3, deep)) * (1 - dark) * (1 + light * (dark == 0))


class Block:
    def __init__(self, o, R=None, h=.17, sym=False, k=1.0):
        """o, R = its place and frame, h = its cell, k = how large its own units are (a head is written in the units of the lion's head)"""
        self.o, self.R, self.k, self.h, self.sym, self.ops, self.ledge = A(o), np.eye(3) if R is None else R, k, h / k, sym, [], True

    def at(self, p):
        return self.o + self.R @ A(p) * self.k

    def slab(self, rows, rc=.4, tone="coat", cut=False, power=2.0):
        """rows = (y, x0, x1, z0, z1), or (y, half width, z0, z1) for one that lies in the middle; rc = how far its corners are rounded"""
        rows = A([(q[0], -q[1], q[1], q[2], q[3]) if len(q) == 4 else q for q in rows])
        self.ops.append(("slab", rows, rc, power, tone, cut))
        return self

    def box(self, x, y, z, rc=0.0, tone="coat", cut=False, both=False):
        """x, y, z = (from, to); both = also on the other side of the middle"""
        self.ops.append(("box", A([x, y, z]), rc, 2.0, tone, cut))
        if both:
            self.ops.append(("box", A([(-x[1], -x[0]), y, z]), rc, 2.0, tone, cut))
        return self

    def plate(self, x, y, z, rc=.4, tone="coat", both=False):
        """a flat plate on the side of a limb or a flank: straight in x, its outline a rectangle with round corners; two or three on top of each other read as a muscle"""
        for s in (1, -1) if both else (1,):
            self.ops.append(("plate", A([sorted((x[0] * s, x[1] * s)), y, z]), rc, 2.0, tone, False))
        return self

    def outline(self, x, corners, tone="coat", both=False):
        """a plate of any outline, for fins and wings: x = (from, to), corners = [(y, z), ...] round it"""
        for s in (1, -1) if both else (1,):
            self.ops.append(("outline", (sorted((x[0] * s, x[1] * s)), A(corners)), 0, 2.0, tone, False))
        return self

    def egg(self, c, r, tone="coat", cut=False, both=False, power=2.6):
        for s in (1, -1) if both else (1,):
            self.ops.append(("egg", (A(c) * (s, 1, 1), A(r) * np.ones(3)), 0, power, tone, cut))
        return self

    def paint(self, x, y, z, tone, both=False):
        """gives the cells of a region another colour"""
        for s in (1, -1) if both else (1,):
            self.ops.append(("paint", A([sorted((x[0] * s, x[1] * s)), y, z]), 0, 2, tone, None))
        return self

    @staticmethod
    def inside(op, X, Y, Z, snap=None):
        """snap = the cell: the outline of a slab then jumps by whole steps, so that its corners do not crumble where it tapers"""
        kind, q, rc, power = op[:4]
        if kind == "egg":
            c, r = q
            return (np.abs((X - c[0]) / r[0]) ** power + np.abs((Y - c[1]) / r[1]) ** power + np.abs((Z - c[2]) / r[2]) ** power) < 1
        if kind == "outline":
            (a, b), P = q
            on = np.zeros(np.broadcast(X, Y, Z).shape, bool)
            for (y0, z0), (y1, z1) in zip(P, np.roll(P, -1, 0)):
                if z0 != z1:
                    on ^= ((Z >= z0) != (Z >= z1)) & (Y < y0 + (Z - z0) * (y1 - y0) / (z1 - z0))
            return on & (X > a) & (X < b)
        if kind == "slab":
            f = lambda i: np.interp(Y, q[:, 0], q[:, i]) if not snap else np.round(np.interp(Y, q[:, 0], q[:, i]) / snap) * snap      # noqa: E731
            x0, x1, z0, z1 = (f(i) for i in (1, 2, 3, 4))
            ok = (Y >= q[0, 0]) & (Y <= q[-1, 0])
            d = [np.maximum(x0 - X, X - x1), np.maximum(z0 - Z, Z - z1)]
        else:
            d = [np.maximum(a - g, g - b) for g, (a, b) in zip((X, Y, Z), q)]
            ok = True
            if kind == "plate":
                ok, d = d[0] < 0, d[1:]
        if not rc:
            return ok & np.logical_and.reduce([e < 0 for e in d])
        return ok & (sum(np.maximum(e + rc, 0) ** power for e in d) < rc ** power) & np.logical_and.reduce([e < 0 for e in d])

    def holds(self, P):
        """which places lie inside of this block"""
        full, o, _ = self.cells()
        i = np.floor(((P - self.o) @ self.R / self.k - o) / self.h).astype(int)
        ok = ((i >= 0) & (i < full.shape)).all(1)
        out = np.zeros(len(P), bool)
        out[ok] = full[tuple(i[ok].T)] > 0
        return out

    def cells(self):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for kind, q, *_, cut in self.ops:
            if kind == "paint" or cut:
                continue
            if kind == "egg":
                a, b = q[0] - q[1], q[0] + q[1]
            elif kind == "outline":
                a, b = A(q[0][0], *q[1].min(0)), A(q[0][1], *q[1].max(0))
            elif kind == "slab":
                a, b = A(q[:, 1].min(), q[0, 0], q[:, 3].min()), A(q[:, 2].max(), q[-1, 0], q[:, 4].max())
            else:
                a, b = q[:, 0], q[:, 1]
            lo, hi = np.minimum(lo, a), np.maximum(hi, b)
        h = self.h
        i0, i1 = np.floor(lo / h).astype(int) - 1, np.ceil(hi / h).astype(int) + 1
        if self.sym:
            i1[0] = max(i1[0], -i0[0])
            i0[0] = -i1[0]
        g = [(np.arange(a, b) + .5) * h for a, b in zip(i0, i1)]
        X, Y, Z = np.meshgrid(*g, indexing="ij")
        names, full = ["-"], np.zeros(X.shape, np.int16)
        for op in self.ops:
            tone = op[4]
            if tone not in names:
                names.append(tone)
            m = self.inside(op, X, Y, Z, h)
            if op[0] == "paint":
                full[m & (full > 0)] = names.index(tone)
            elif op[5]:
                full[m] = 0
            else:
                full[m] = names.index(tone)
        return full, i0 * h, names

    def piece(self, paint):
        """-> the mesh; paint(tone, places in the creature, directions) -> colours. The game shades nothing in corners, so the steps are painted in: a soft dark run on both
        faces of every inner corner, a light one on the outer edge of every step, and each deeper layer of a side a little darker than the one before it"""
        full, o, names = self.cells()
        V, C, D = [], [], []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            f = np.moveaxis(full, (ax, u, v), (0, 1, 2))
            above = [self.R[2, e] * w for e, w in ((v, -1), (u, 1), (v, 1), (u, -1))]                             # the sides of a face in the order of its corners
            for sg in (1, -1):
                next_ = np.zeros_like(f)
                if sg > 0:
                    next_[:-1] = f[1:]
                else:
                    next_[1:] = f[:-1]
                seen = np.where(next_ == 0, f, 0)
                layers = np.flatnonzero(seen.any((1, 2)))
                for i in layers:
                    deep = abs(int(i) - int(layers[-1] if sg > 0 else layers[0]))
                    over = np.pad(next_[i] > 0, 1)
                    walls = [over[1:-1, :-2], over[2:, 1:-1], over[1:-1, 2:], over[:-2, 1:-1]] if self.ledge else [np.zeros_like(over[1:-1, 1:-1])] * 4
                    code = sum((w * 2 ** e for e, w in enumerate(walls)), np.zeros(seen[i].shape, int))
                    for c in np.unique(code[seen[i] > 0]):
                        near = [bool(c >> e & 1) for e in range(4)]
                        for a0, b0, a1, b1, t in rectangles(np.where(code == c, seen[i], 0)):
                            q = np.zeros((4, 3))
                            q[:, ax] = o[ax] + (i + (sg > 0)) * self.h
                            q[:, u] = o[u] + A([a0, a1, a1, a0]) * self.h + A([-1, 1, 1, -1]) * LAP / self.k     # each laps over its neighbours, or light dots shine through where corners do not meet
                            q[:, v] = o[v] + A([b0, b0, b1, b1]) * self.h + A([-1, -1, 1, 1]) * LAP / self.k
                            own = np.pad(f[i] > 0, 1)       # an outer edge of a face that is only one step wide: there the light run costs no triangle
                            thin = b1 - b0 < 2, a1 - a0 < 2, b1 - b0 < 2, a1 - a0 < 2
                            beyond = own[a0 + 1:a1 + 1, b0], own[a1 + 1, b0 + 1:b1 + 1], own[a0 + 1:a1 + 1, b1 + 1], own[a0, b0 + 1:b1 + 1]
                            lit = [self.ledge and thin[e] and not beyond[e].any() for e in range(4)]
                            w = slice(None) if sg > 0 else slice(None, None, -1)
                            n = np.zeros(3)
                            n[ax] = sg
                            V.append(q[w] @ self.R.T * self.k + self.o)
                            D.append(step_tone(deep, near, lit, above, self.R[2, ax] * sg)[w])
                            C.append((names[t], self.R @ n))
        V, D = np.vstack(V), np.concatenate(D)
        c = np.zeros((len(V), 3))
        tones, N = np.array([t for t, _ in C]), np.array([n for _, n in C])
        for t in set(tones):
            m = np.flatnonzero(tones == t)
            k = (m[:, None] * 4 + np.arange(4)).ravel()
            c[k] = paint(t, V[k], np.repeat(N[m], 4, 0))
        return dict(V=V, F=np.arange(len(V)).reshape(-1, 4), C=np.clip(c * D[:, None], 0, 255), U=np.zeros((len(V), 2)), smooth=False)


def pieces(blocks, paint):
    """the meshes of blocks that belong to one part; a face that lies wholly inside of another block is left out"""
    out = []
    for b in blocks:
        q = b.piece(paint)
        V = q["V"].reshape(-1, 4, 3)
        mid = V.mean(1, keepdims=True)
        P = np.concatenate([mid + (V - mid) * .96, mid, mid + (V - mid) * (.5, .5, .5)], 1)
        hide = np.zeros(len(V), bool)
        for other in blocks:
            if other is not b:
                hide |= other.holds(P.reshape(-1, 3)).reshape(len(V), -1).all(1)
        keep = ~hide
        if not keep.any():                                  # a box that lies wholly inside of its neighbour
            continue
        out.append(dict(V=V[keep].reshape(-1, 3), F=np.arange(4 * keep.sum()).reshape(-1, 4), C=q["C"].reshape(-1, 4, 3)[keep].reshape(-1, 3), U=q["U"].reshape(-1, 4, 2)[keep].reshape(-1, 2), smooth=False))
    return out


def rectangles(a):
    """covers the cells of a layer with few rectangles of one colour -> (row0, col0, row1, col1, colour)"""
    a = a.copy()
    got = []
    for i, k in np.argwhere(a):
        t = a[i, k]
        if not t:
            continue
        best = None
        w = 1
        while k + w < a.shape[1] and a[i, k + w] == t:
            w += 1
        # the first run may be long and thin; of all heights the largest rectangle is taken
        run, h = w, 0
        while i + h < a.shape[0] and a[i + h, k] == t:
            r = 1
            while r < run and a[i + h, k + r] == t:
                r += 1
            run = min(run, r)
            h += 1
            if best is None or run * h > best[0] * best[1]:
                best = (run, h)
        w, h = best
        a[i:i + h, k:k + w] = 0
        got.append((i, k, i + h, k + w, t))
    return got


# ------------------------------------------------------------------------------------------------ eyes, drawn like the pixels of a picture

# from the nose to the temple: K = outline, D = iris in the shade, I = iris, P = pupil, W = light
FIERCE = ("..........KKKK", "......KKKKKIIK", "..KKKKIIIIIIKK", "KKIWWPIIIIIIK.", "KIIWPPIIIIDKK.", "KIDPPPIDDDDK..", "KDDDPPDDDKKK..", "KKKKKKKKKK....")
BUG = ("..KKKKKKKK..", ".KIIIIIIIIK.", "KIIIIIIIWWIK", "KIIIIIIIWWIK", "KIIIIIIIIIIK", "KDIIIIIIIIDK", "KDDIIIIIIDDK", ".KDDDDDDDDK.", "..KKKKKKKK..")
CALM = ("..KKKKKKK..", ".KKIIIIIIK.", "KIIPPPWWIIK", "KIPPPPWWIIK", "KIPPPPPPIIK", "KIPPPPPPIIK", "KDDPPPPDDK.", ".KKKKKKKK..")
INK = (26, 18, 46)


# an owl's: large and round, the upper lid falls to the beak
OWL = ("..........KKKK", "........KKIIIK", "......KKIIIIIK", "...KKKIIIIIIIK", "KKKIIIPPPIIIIK", "KIIIIPPPPPIIIK", "KIIIIPWWPPIIIK", "KDIIIPWWPPIIDK", "KKDIIIPPPIIDKK", ".KKDDIIIIDDKK.", "..KKKDDDDKKK..", "....KKKKKK....")


def eye(at, look, side, light, lid, wide=.60, rows=FIERCE, up=(0, 0, 1)):
    """a drawn eye that can look about and shut: at = its middle on the skin, look = where its face points, light = the colour of its iris, lid = the colour of the shut lid.
    -> {"Head": the outline and the dark floor, "Eye<L|R>": pupil, light, shaded iris, "Eye<L|R>Glow": the iris that shines, "Lid<L|R>"}"""
    n = unit(look)
    x = unit(np.cross(up, n)) * side                        # from the nose to the temple
    z = np.cross(n, x) * side
    px, grid = wide / len(rows[0]), np.array([[".KDIPW".index(c) for c in r] for r in rows])
    dark = A(light) * .62 + A(INK) * .06

    def tiles(which, depth, colour, sides=0.0, size=1.0):
        """the pixels of these kinds at a height over the skin; walls that reach `sides` down stand only round their outline. size = a little larger than drawn"""
        on = np.isin(grid, [".KDIPW".index(c) for c in which])
        spot = lambda a, b, d: A(at) + n * d + (x * (b - len(rows[0]) / 2) + z * (len(rows) / 2 - a)) * px * size                # noqa: E731
        faces = [([spot(a0, b0, depth), spot(a0, b1, depth), spot(a1, b1, depth), spot(a1, b0, depth)], n) for a0, b0, a1, b1, _ in rectangles(on.astype(int))]
        full = np.pad(on, 1)
        for way, (da, db) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))) if sides else ():
            rim = full & ~np.roll(full, (-da, -db), (0, 1))
            for a0, b0, a1, b1, _ in rectangles(rim[1:-1, 1:-1].astype(int)):
                for i in range(a0, a1) if da else range(b0, b1):                                               # noqa: B007
                    e = [(i + (da > 0), b0), (i + (da > 0), b1)] if da else [(a0, i + (db > 0)), (a1, i + (db > 0))]
                    faces.append(([spot(*e[0], depth), spot(*e[1], depth), spot(*e[1], depth - sides), spot(*e[0], depth - sides)], x * db - z * da))
        V, F = [], []
        for q, out in faces:
            q = q if np.cross(q[1] - q[0], q[2] - q[1]) @ out > 0 else q[::-1]
            F.append(np.arange(4) + len(V))
            V += q
        return dict(V=A(V), F=np.array(F), C=np.tile(A(colour), (len(V), 1)), U=np.zeros((len(V), 2)), smooth=False)
    name = "Eye" + "LR"[side < 0]
    glow = tiles("I", .014, light)
    glow["glow"] = True
    got = {"Head": [tiles("KDIPW", 0, INK), tiles("K", .036, INK, .036)], name: [tiles("D", .014, dark), tiles("P", .022, (18, 12, 30)), tiles("W", .026, (255, 255, 255))], name + "Glow": [glow],
            "Lid" + name[-1]: [tiles("KDIPW", .058, lid, .058, 1.10)]}
    return {k: [q for q in v if len(q["F"])] for k, v in got.items()}                                           # not every drawing has all kinds of pixels


class Socket:
    """a hollow in the skin for a drawn eye (the owner, 28 December: "they have eye socket / divots that the eyes are actually palced in while ours is just placed flately"). Its outline is the
    drawing's own, a little wider; the walls lean, the lower one most, so that it catches the light as the rim of a lower lid does; the floor is dark."""
    def __init__(self, at, look, side, wide, rows, up, deep, tag, room=.010, open_=(1.12, 1.30), sink=.030):
        self.n, self.side, self.up, self.tag = unit(look), side, up, tag
        self.x = unit(np.cross(up, self.n)) * side
        self.z = np.cross(self.n, self.x) * side
        self.at, self.floor = A(at), A(at) - self.n * deep
        px, g = wide / len(rows[0]), np.array([[c != "." for c in r] for r in rows])
        p = [((c + i - len(rows[0]) / 2) * px + room * np.cos(t), (len(rows) / 2 - r - j) * px + room * np.sin(t)) for r, c in np.argwhere(g) for i in (0, 1) for j in (0, 1) for t in np.arange(8) * np.pi / 4]
        self.low = self.hull(p)
        self.open, self.sink = A(open_), A((0, -sink))
        self.rim = self.low * self.open + self.sink

    @staticmethod
    def hull(p):
        p, half = sorted(set(map(tuple, np.round(p, 6)))), []
        for q in (p, p[::-1]):
            h = []
            for c in q:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 1e-9:
                    h.pop()
                h.append(c)
            half += h[:-1]
        return A(half)

    def flat(self, q):
        d = A(q) - self.at
        return np.stack([d @ self.x, d @ self.z, d @ self.n], 1)

    def near(self, q, n):
        """does this plane of the skin reach over the hollow?"""
        f = self.flat(q)
        return n @ self.n > .2 and abs(f[:, 2]).max() < 1.2 and (f[:, :2].min(0) < self.rim.max(0)).all() and (f[:, :2].max(0) > self.rim.min(0)).all()

    def carve(self, g):
        """cuts the hollow into the faces of a block; the plate that it lies in gets the walls and the floor, what lies behind the plate only gives way"""
        deep, V, C, U, F = (self.at - self.floor) @ self.n, [], [], [], []

        def put(p, c, u):
            F.append(tuple(range(len(V), len(V) + len(p))))
            V.extend(p), C.extend(c), U.extend(u)
        for face in g["F"]:
            q, c, u = (A(g[w])[list(face)] for w in "VCU")
            f = self.flat(q)
            if f[:, 2].max() < -deep - .01 or f[:, 2].min() > .02 or (f[:, :2].min(0) >= self.rim.max(0)).any() or (f[:, :2].max(0) <= self.rim.min(0)).any():
                put(q, c, u)
                continue
            for p, _, light in self.cut(q, unit(np.cross(q[1] - q[0], q[2] - q[0])), True):
                if light == 1.0 or np.abs(f[:, 2]).max() < .02:
                    put(p, [np.clip(c.mean(0) * light, 0, 255)] * len(p), [(0, 0)] * len(p))
        return dict(g, V=A(V), F=F, C=A(C), U=A(U))

    def cut(self, q, n, all_=False):
        """-> [(corners, the way they look, how light)]: what is left of this plane around the hollow, and the walls that go down from its edge"""
        if not all_ and not self.near(q, n):
            return []
        out, left, k = [], [A(p) for p in q], len(self.rim)

        def part(poly, a, b, keep):
            """the corners on one side of the line a-b: keep = 1 inside, -1 outside"""
            f = self.flat(poly)
            d = ((b[0] - a[0]) * (f[:, 1] - a[1]) - (b[1] - a[1]) * (f[:, 0] - a[0])) * keep
            got = []
            for i in range(len(poly)):
                j = (i + 1) % len(poly)
                if d[i] >= 0:
                    got.append(poly[i])
                if d[i] * d[j] < 0:
                    got.append(poly[i] + (poly[j] - poly[i]) * d[i] / (d[i] - d[j]))
            return got if len(got) > 2 else []
        for i in range(k):
            a, b = self.rim[i], self.rim[(i + 1) % k]
            o = part(left, a, b, -1)
            if o:
                out.append((o, n, 1.0))
            left = part(left, a, b, 1)
            if not left:
                return out
        f = self.flat(left)                                 # what lies over the hollow: its edge on the rim is where a wall begins
        for i in range(len(left)):
            j = (i + 1) % len(left)
            for m in range(k):
                a, b = self.rim[m], self.rim[(m + 1) % k]
                off = [abs((b[0] - a[0]) * (g[1] - a[1]) - (b[1] - a[1]) * (g[0] - a[0])) / np.hypot(*(b - a)) for g in (f[i], f[j])]
                if max(off) < 1e-5 and np.hypot(*(f[j] - f[i])[:2]) > 1e-5:
                    c, d = (self.floor + self.x * u + self.z * v for u, v in ((g[:2] - self.sink) / self.open for g in (f[i], f[j])))
                    w = [left[i], left[j], d, c]
                    m = unit(np.cross(w[1] - w[0], w[3] - w[0]))
                    mid = self.floor - np.mean(w, 0)
                    w, m = (w, m) if m @ mid > 0 else (w[::-1], -m)
                    out.append((w, m, 1.04 if m @ self.z > .35 else .55 if m @ self.z < -.35 else .74))
                    break
        out.append(([self.floor + self.x * u + self.z * v for u, v in ((g[:2] - self.sink) / self.open for g in f)], self.n, .42))
        return out


def pit(rows):
    """the hollow of an eye in the pixels of its drawing (across, down): its floor, and its edge in the skin: wider, most of all below, where it catches the light as a lower lid does"""
    p = [(c + a + .35 * np.cos(t), r + b + .35 * np.sin(t)) for r, row in enumerate(rows) for c, w in enumerate(row) if w != "." for a in (0, 1) for b in (0, 1) for t in np.arange(8) * np.pi / 4]
    low = Socket.hull(p)
    c = (low.min(0) + low.max(0)) / 2
    return low, (low - c) * (1.12, 1.24) + c + (0, .10 * np.ptp(low[:, 1]))


def funnel(rows, at, look, deep, wide, back, top, skin):
    """lines the hollow of an eye: its walls, a ring of skin round it and what closes it behind the ring -> [(corners, colour, 0)]. at(across, down, before) = a place in the pixels of the drawing;
    wide = of the ring, in pixels; back, top = how far before the skin the ring begins and ends; skin(place) = the colour of the coat there"""
    low, rim = pit(rows)
    n = np.roll(rim, -1, 0) - rim
    n = np.stack([n[:, 1], -n[:, 0]], 1) / np.hypot(*n.T)[:, None]
    n = n + np.roll(n, 1, 0)
    ring = rim + n / (n ** 2).sum(1, keepdims=True) * 2 * wide
    out = []
    for j in range(len(rim)):
        i = (j + 1) % len(rim)
        c = skin(at(*(1.4 * (ring[j] + ring[i]) / 2 - .4 * rim.mean(0)), top))
        way = (low[j] + low[i]) / 2 - (rim[j] + rim[i]) / 2                                                     # into the hollow; down is plus
        up = -way[1] / np.hypot(*way)
        out += [([at(*rim[j], top), at(*rim[i], top), at(*low[i], -deep), at(*low[j], -deep)], c * (1.04 if up > .35 else .55 if up < -.35 else .74), 0),
                ([at(*ring[j], top), at(*ring[i], top), at(*rim[i], top), at(*rim[j], top)], c, 0),
                ([at(*ring[j], back), at(*ring[i], back), at(*ring[i], top), at(*ring[j], top)], c * .8, 0)]
    out.append(([at(*p, -deep - .004) for p in low], skin(at(*low.mean(0), 0)) * .5, 0))
    q = A(out[-1][0])
    return [(p[::-1], *k) for p, *k in out] if np.cross(q[1] - q[0], q[2] - q[1]) @ look < 0 else out


# ------------------------------------------------------------------------------------------------ the smooth things

def curve(pts, n):
    """n places on a smooth line through the given ones (Catmull-Rom), evenly spread; more columns than three go along"""
    p = np.asarray(pts, float)
    if len(p) > 2:
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        t = np.linspace(0, 1, 12, endpoint=False)[:, None]
        p = np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, c) for c in p.T], 1)


def sheet(rings, colours, smooth=True, loop=True, caps=(True, True), uv=None):
    """a skin over rings with the same number of places; colours = one for every place"""
    R = np.asarray(rings, float)
    n, m = R.shape[:2]
    V, c = R.reshape(-1, 3), np.asarray(colours, float).reshape(-1, 3)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m if loop else m - 1)]
    F += [tuple(range(m))[::-1]] * caps[0] + [tuple((n - 1) * m + k for k in range(m))] * caps[1]
    mid = V.mean(0)
    vol = sum(np.dot(V[f[0]] - mid, np.cross(V[f[i]] - mid, V[f[i + 1]] - mid)) for f in F for i in range(1, len(f) - 1))
    if vol < 0:
        F = [f[::-1] for f in F]
    if uv is None:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R.mean(1), axis=0), axis=1))]
        uv = np.stack([np.repeat(s[:, None], m, 1), np.tile(np.arange(m) / m * np.linalg.norm(R[n // 2] - R[n // 2].mean(0), axis=1).mean() * 6, (n, 1))], -1) / TILE
    return dict(V=V, F=F, C=c, U=np.asarray(uv, float).reshape(-1, 2), smooth=smooth, shared=True)


def frames(p, up):
    t = unit(np.gradient(p, axis=0))
    up = np.asarray(up, float)
    n = unit(up - t * (t @ up)[:, None])
    return t, n, np.cross(t, n)


def tube(pts, r, colour, up=(0, 0, 1), n=8, m=None, smooth=True, power=2.0):
    """a round (or, with power > 2, squarish) tube; r = half widths (one, or across and thick) a place, colour = one, or one a place of `pts`"""
    r = np.asarray(r, float)
    r = np.repeat(r[:, None], 2, 1) if r.ndim == 1 else r
    c = np.asarray(colour, float)
    c = np.tile(c, (len(pts), 1)) if c.ndim == 1 else c
    q = curve(np.c_[np.asarray(pts, float), r, c], m or 3 * len(pts) - 2)
    t, nn, s = frames(q[:, :3], up)
    a = 2 * np.pi * (np.arange(n) + .5) / n
    ca, sa = (np.sign(f) * np.abs(f) ** (2 / power) for f in (np.cos(a), np.sin(a)))
    w = np.maximum(q[:, 3:5], .004)
    R = q[:, None, :3] + s[:, None] * (ca * w[:, :1])[..., None] + nn[:, None] * (sa * w[:, 1:])[..., None]
    shade = 1 + .10 * sa[None, :, None] * np.sign(nn[:, None, 2:] + .3)
    return sheet(R, np.clip(q[:, None, 5:8] * shade, 0, 255), smooth)


def leaf(pts, wide, up, colours, thick=.05, arch=.30, m=6, full=.42, root=.20):
    """one large leaf, pointed at both ends and broad below its middle: a soft rib along it, its edges drawn down, a thin rim. colours = from root to tip; it is a little lighter on
    the rib and darker towards its edges. root = how wide it begins"""
    x = {6: np.r_[0, .13, .34, .60, .84, 1], 5: np.r_[0, .18, .46, .78, 1], 4: np.r_[0, .24, .66, 1]}.get(m, np.linspace(0, 1, m))
    q = curve(pts, 41)
    p = np.stack([np.interp(x, np.linspace(0, 1, 41), c) for c in q.T], 1)
    t, n, s = frames(p, up)
    w = wide * np.where(x < full, root + (1 - root) * np.sin(np.pi / 2 * np.minimum(1, x / full)) ** .8, 1 - np.clip((x - full) / (1 - full), 0, 1) ** 1.5)
    c = np.stack([np.interp(x, np.linspace(0, 1, len(colours)), q) for q in np.asarray(colours, float).T], 1)
    long = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    rows, cols, uv = [], [], []
    across = A(-1, -.52, 0, .52, 1)
    for i in range(len(x)):
        high, rim = arch * w[i], thick * min(1, 3 * w[i] / wide)
        rows.append([p[i] + s[i] * a * w[i] + n[i] * (high * (1 - abs(a) ** 1.5)) for a in across] + [p[i] + s[i] * a * w[i] * .94 - n[i] * rim for a in (1, -1)])
        cols.append([c[i] * k for k in (.84, .97, 1.08, .97, .84)] + [c[i] * .60] * 2)
        uv.append([(x[i] * long / TILE, a * wide / TILE) for a in (*across, 1, -1)])
    return sheet(rows, np.clip(cols, 0, 255), True, True, (False, False), uv)


BLADE = A([(0, .72), (.34, 1.0), (.72, .74), (1, 0)])  # how wide a blade is along its length


def blade(pts, wide, ups, colour, thick=.13, ridge=.34, high=.16, tip=1.0, shade=(1.0, .74, .46), run=(.72, 1.0, .90)):
    """one lock of a mane as a wedge: a broad plane and a narrow one with a sharp ridge between them, thick dark side walls, nearly even width and a one-sided point like a knife's.
    pts, ups = places along it and the way in which it looks there; wide = half its width; ridge = where across it the ridge runs (0 to 1), high = how high; tip = to which side the point
    leans (-1 to 1); shade = light of the broad plane, the narrow one, the walls; run = light at root, middle and tip; several colours run from root to tip"""
    x, w = BLADE.T
    long = np.linspace(0, 1, 41)
    p, up = (np.stack([np.interp(x, long, c) for c in curve(q, 41).T], 1) for q in (pts, ups))
    t = unit(np.gradient(p, axis=0))
    n = unit(up - t * (up * t).sum(1, keepdims=True))
    s = np.cross(t, n)
    w = w * wide
    lean = tip * wide * np.clip((x - .5) / .5, 0, 1) ** 1.6 * .85
    lift = np.minimum(1, w / wide * 1.4)
    at = lambda a, h: p + s * (lean + a * w)[:, None] + n * h[:, None]                                          # noqa: E731
    r = 2 * ridge - 1
    rows = np.stack([at(-1, -thick * lift), at(-1, 0 * w), at(r, high * wide * 2 * lift), at(1, 0 * w), at(1, -thick * lift)], 1)
    V, F, C = [], [], []
    c, k = np.atleast_2d(np.asarray(colour, float)), np.interp(x, (0, .45, 1), run)
    c = np.stack([np.interp(x, np.linspace(0, 1, len(c)), q) for q in c.T], 1)
    broad, narrow, wall = shade
    if ridge > .5:                                          # the plane on the side of the ridge is the narrow one
        faces = ((1, 2, broad), (2, 3, narrow), (3, 4, wall), (4, 0, wall * .8), (0, 1, wall))
    else:
        faces = ((1, 2, narrow), (2, 3, broad), (3, 4, wall), (4, 0, wall * .8), (0, 1, wall))
    for a, b, tone in faces:
        o = len(V)
        for i in range(len(x)):
            V += [rows[i, a], rows[i, b]]
            C += [c[i] * tone * k[i]] * 2
        for i in range(len(x) - 1):
            q = (o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2)
            F.append(q if i < len(x) - 2 else q[:3])
    mid = rows.mean(1)
    if sum(np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), (V[f[0]] + V[f[2]]) / 2 - mid[i % (len(x) - 1)]) for i, f in enumerate(F)) < 0:       # which way out is, asked of all its faces: one alone may be twisted
        F = [q[::-1] for q in F]
    return dict(V=A(V), F=F, C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=False, shared=True)         # hard flat facets, as the locks of the reference have them


def drop(root, tip, wide, thick, up, colour, bend=.25, m=6, n=8, light=1.25):
    """a claw like a dark drop: full at its root, bent down to a blunt point"""
    root, tip, up = A(root), A(tip), unit(up)
    mid = (root + tip) / 2 + up * np.linalg.norm(tip - root) * bend
    x = np.linspace(0, 1, m)
    p = curve([root, mid, tip], m)
    w = np.sqrt(np.clip(1 - (x * .985) ** 2.6, 0, 1)) * (.80 + .20 * np.sin(np.pi * np.minimum(1, x * 1.6)))
    t, nn, s = frames(p, up)
    a = 2 * np.pi * (np.arange(n) + .5) / n
    R = p[:, None] + s[:, None] * (np.cos(a) * w[:, None] * wide)[..., None] + nn[:, None] * (np.sin(a) * w[:, None] * thick)[..., None]
    c = A(colour) * (1 + (light - 1) * np.clip(np.sin(a), 0, 1))[None, :, None] * np.ones((m, 1, 1))
    return sheet(R, np.clip(c, 0, 255), True)


def ball(c, r, colour, n=10, m=7, R=None):
    R = np.eye(3) if R is None else R
    b = np.linspace(-np.pi / 2 + .12, np.pi / 2 - .12, m)
    a = 2 * np.pi * np.arange(n) / n
    q = np.stack([np.cos(b)[:, None] * np.cos(a), np.cos(b)[:, None] * np.sin(a), np.repeat(np.sin(b)[:, None], n, 1)], -1)
    return sheet((q * r) @ R.T + A(c), np.clip(A(colour) * (1 + .15 * q[..., 2:]), 0, 255), True)


def mirror(q):
    return {**q, "V": q["V"] * (-1, 1, 1), "F": [tuple(f)[::-1] for f in q["F"]] if q.get("shared") else np.asarray(q["F"])[:, ::-1]}


def count(q):
    return sum(len(f) - 2 for f in q["F"])


def save(path, parts):
    """parts = {name: [piece, ...]} -> one .npz that Blender reads; every corner of a face gets its own colour"""
    out, names = {}, []
    for name, pieces in parts.items():
        for i, q in enumerate(pieces):
            F = [tuple(f) for f in q["F"]]
            k = "%s|%d" % (name, i)
            names.append(k)
            out[k + "|V"], out[k + "|C"], out[k + "|U"] = q["V"].astype("f4"), np.asarray(q["C"], "f4"), np.asarray(q["U"], "f4")
            out[k + "|L"], out[k + "|N"] = np.concatenate([np.array(f) for f in F]).astype("i4"), np.array([len(f) for f in F], "i4")
            out[k + "|S"] = np.array([bool(q["smooth"]), bool(q.get("glow"))])
    np.savez(path, names=np.array(names), **out)


def mottle(path, size=512):
    """the painted skin, one picture for all creatures (measured in Roblox, qa/tmp/c6/sculpt_tech.md): soft patches of light and dark as of dried watercolour, without a seam"""
    from PIL import Image
    r = np.random.default_rng(28)
    f = np.fft.fftfreq(size)[:, None] ** 2 + np.fft.fftfreq(size)[None] ** 2

    def cloud(s):
        x = np.fft.ifft2(np.fft.fft2(r.standard_normal((size, size))) * np.exp(-2 * np.pi ** 2 * s * s * f)).real
        return x / x.std()
    patch = lambda s, hard: np.tanh(hard * cloud(s)) / np.tanh(hard)                                            # noqa: E731
    x = .50 * patch(44, 1.2) + .34 * patch(20, 1.4) + .22 * patch(9, 1.3) + .08 * cloud(4)
    a = np.clip(229 * (1 + x / np.percentile(abs(x), 98) * .1015), 0, 255)
    Image.fromarray(np.round(a).astype("u1")).convert("RGB").save(path)
