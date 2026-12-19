"""sculpt (Day 6): voxel-sculpted masses for the Constellation pets, on top of studlib. Headless Blender only.

Why: the Day 3 / Day 4 pets are a few dozen large bevelled boxes with a stud grid on every face. They read as toy-brick
robots: no taper, no curve, small faces. The owner's stud-blocky references (References/D_V1_24_Pets/
stud_blocky_ref_1..3) are stepped block sculptures: round bodies, tapered snouts and limbs made of many small cubes,
with clean colour blocking and a stud only where a surface is broad and flat. This module rasterises smooth shapes
(ellipsoids, rounded boxes, tapered capsules) onto one cubic lattice per pet and meshes each part's cells per colour,
so a part is a stepped sculpture. Crisp studlib primitives (blk, prism, spike) still go on top for beaks, teeth, claws,
horns and blades, and pix() / eyes() draw faces as lattice-sized plates.

Coordinates are studlib's: design units, front = -Y, up = +Z, +X = the pet's left. Shapes are given in the pet's
current frame (p.at / p.sides) and land on the lattice of the pet's design space, so a mirrored or turned frame gives
stepped cubes that still line up with every other part.

    p = S.Pet(...)
    B = p.part("Body", motion="breathe")
    v = sculpt(p, B)                         # one Sculpt per part; pitch from p.pitch (set it once per pet)
    v.ell((0, 0, 1.0), (1.0, 0.9, 0.85), "P")             # add cells (later shapes overwrite earlier ones)
    v.box((0, 0, 0.5), (0.5, 0.4, 0.3), "S", rnd=0.15)    # rounded box, half extents
    v.cap((0.4, 0, 0.5), (0.5, 0, 0.0), 0.22, 0.16, "P")  # tapered capsule a -> b with radii ra -> rb
    v.paint(s_ell((0, -0.6, 0.8), (0.7, 0.6, 0.6)), "S")  # recolour the cells that are already there (a belly)
    v.cut(s_box((0, -1.0, 0.4), (0.3, 0.2, 0.05)))        # remove cells (a mouth slot)
    ...
    emit_all(p)                               # mesh every Sculpt of the pet (after all parts exist), then p.finish()

Shading: each exposed cell face takes its palette ramp tone by direction (studlib.tone: lit top, base sides, cool
underside), darkened in two steps where neighbouring cells of ANY part of the pet close it in (creases under a head,
between legs, where a wing meets the body). Equal-coloured coplanar faces merge into rectangles (greedy meshing).
Studs: StudUV v1 (studlib docstring). Studs are a deliberate accent: only shapes added with stud=True (a saddle, an
armour plate, a shell, a flat crown) can carry them. A stud is pet.stud x pet.stud cells (default 4) and only complete
lattice-aligned blocks of one colour get one, so a stud is never cut by a step; every other face is flat (UV 0, 0).
Sculpt(studs="t") = top faces only (default), "ts" = top and sides, "" = none.

Faces: v.stamp(rows, x, z) paints a bitmap onto the surface it meets from the front; face_on(p, "Head", rows, x, z)
stamps a pair of eyes and moves their cells to HeadFace. pix() / eyes() draw the same bitmaps as raised plates on a
flat plane instead.
"""
import colorsys
import math

import numpy as np
from mathutils import Matrix, Vector

import studlib as S

BOUND = (7.0, 7.0, 9.0)   # the lattice covers x, y in -BOUND..BOUND and z in -1..BOUND[2] (design units)
ZLOW = 1.0
AXES = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)]          # (axis, sign) of the six face directions
LETTER = {(0, 1): "s", (0, -1): "s", (1, 1): "s", (1, -1): "s", (2, 1): "t", (2, -1): "d"}
AO_MIX = (0.0, 0.16, 0.3)     # how far a face in a crease moves toward its ramp's dark tone
AO_T = (0.4, 0.58)            # occlusion fractions where the two steps start
# Day 7 kit pass (see docs/DAY7 pets notes in tools/art/petkit.py). A pet is authored at pet.pitch0 and built at
# pet.pitch (finer, petkit.PITCH_K); these keep authored features their size and readable at follow distance.
FLOOR = 0.8          # an added shape is at least FLOOR authored cubes in radius / half thickness (no 1-cube legs)
TIP_FLOOR = 0.55     # a capsule's tip radius floor in authored cubes (tips stay pointed)
EYE_GROW = 1.15      # eyes are drawn this much larger than authored (faces read at follow distance; more
                     # reads as a cartoon eye or merges close-set eyes into a mask)
SMOOTH = True        # one smoothing step per part before meshing: lone bumps off, one-cube pits filled
FINE = ("Head", "Jaw", "Ear", "Wing")   # parts that take pet.fine_pitch when the pet has one (petkit.FINE_K)
SWING = {"leg": 90, "shin": 140}     # motion of a leg part (petkit.leg1, leg2): degrees it may turn either way
# Day 21 eyelids (owner, 2026-12-19: "Yes, add eyelids"): every eye stamped onto a Face / Glow piece gets a lid part
# (_lids). These bitmap characters are the eye a lid covers: dark eye, shine, rim, glow ring, painted lid, iris; a
# brow drawn in the same bitmap ('B') stays uncovered.
LID_CHARS = "#WwGLi"
LID_SKIP = ("blush", "cheek", "mouth", "nose", "tooth", "gum")   # marks near an eye that are not its skin


def rich_ramp(c):
    """[dark, lo, base, hi] for a sculpted pet. studlib.ramp lightens the top tone toward white, which Roblox's bright
    daylight then washes out; this one keeps the top tone saturated and shifts the shadow hue instead (yellow shades
    toward orange, blue toward violet, white toward cool blue), so a pet keeps its colour in the lit hub."""
    r, g, b = [x / 255.0 for x in c[:3]]
    h, sat, v = colorsys.rgb_to_hsv(r, g, b)

    def toward(h0, target, amt):
        d = ((target - h0 + 0.5) % 1.0) - 0.5
        return (h0 + max(-amt, min(amt, d))) % 1.0

    def mk(hh, ss, vv):
        rr, gg, bb = colorsys.hsv_to_rgb(hh % 1.0, max(0.0, min(1.0, ss)), max(0.0, min(1.0, vv)))
        return S.clampc((rr * 255, gg * 255, bb * 255), lo=8, hi=252)
    if sat < 0.12:
        return [mk(0.66, sat + 0.2, v * 0.68), mk(0.62, sat + 0.11, v * 0.83), mk(h, sat, v * 0.95),
                mk(h, sat * 0.6, min(1.0, v + 0.02))]
    return [mk(toward(h, 0.72, 0.055), sat * 1.16 + 0.05, v * 0.62), mk(toward(h, 0.72, 0.03), sat * 1.1 + 0.03, v * 0.79),
            mk(h, sat * 1.04, v * 0.95), mk(toward(h, 0.15, 0.025), sat * 0.86, min(1.0, v * 1.02 + 0.03))]


def _v3(r):
    return (float(r),) * 3 if isinstance(r, (int, float)) else tuple(float(x) for x in r)


def _clip(m, X, Y, Z, clip):
    """clip = {x: (lo, hi), y: ..., z: ...} in the pet frame; None = open on that side. Written either as keyword
    arguments (z=(0, None)) or as one clip={...} dictionary."""
    if isinstance(clip.get("clip"), dict):
        clip = dict(clip, **clip["clip"])
    for ax, A in (("x", X), ("y", Y), ("z", Z)):
        if ax in clip:
            lo, hi = clip[ax]
            if lo is not None:
                m = m & (A >= lo)
            if hi is not None:
                m = m & (A <= hi)
    return m


def _rot(rot):
    return S.R(rot).to_3x3().inverted() if any(rot) else None


def _apply(Ri, x, y, z):
    if Ri is None:
        return x, y, z
    return (Ri[0][0] * x + Ri[0][1] * y + Ri[0][2] * z, Ri[1][0] * x + Ri[1][1] * y + Ri[1][2] * z,
            Ri[2][0] * x + Ri[2][1] * y + Ri[2][2] * z)


# ------------------------------------------------------------------------------------------------ shapes
# A shape is (lo, hi, fn): a box in the pet frame that holds it and fn(X, Y, Z) -> bool array for frame coordinates.

def s_ell(c, r, rot=(0, 0, 0), **clip):
    """ellipsoid, centre c, radii r (a number = sphere), turned by rot (degrees, XYZ)"""
    c, r, Ri = Vector(c), _v3(r), _rot(rot)
    R_ = max(r) if Ri is not None else None
    ext = (R_, R_, R_) if Ri is not None else r

    def fn(X, Y, Z):
        x, y, z = _apply(Ri, X - c.x, Y - c.y, Z - c.z)
        return _clip((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2 <= 1.0, X, Y, Z, clip)
    return (tuple(c[i] - ext[i] for i in range(3)), tuple(c[i] + ext[i] for i in range(3)), fn)


def s_box(c, half, rnd=0.0, rot=(0, 0, 0), taper=(1.0, 1.0), **clip):
    """rounded box, centre c, half extents, corner radius rnd. taper = (tx, ty): the +z end's x / y scale against
    the -z end (a wedge-like snout or a narrow crown)"""
    c, h, Ri = Vector(c), _v3(half), _rot(rot)
    rnd = min(rnd, min(h) - 1e-6)
    R_ = math.sqrt(h[0] ** 2 + h[1] ** 2 + h[2] ** 2)
    ext = (R_, R_, R_) if Ri is not None else h

    def fn(X, Y, Z):
        x, y, z = _apply(Ri, X - c.x, Y - c.y, Z - c.z)
        if taper != (1.0, 1.0):
            t = np.clip((z + h[2]) / (2 * h[2]), 0.0, 1.0)
            x = x / (1.0 + (taper[0] - 1.0) * t)
            y = y / (1.0 + (taper[1] - 1.0) * t)
        qx, qy, qz = np.abs(x) - (h[0] - rnd), np.abs(y) - (h[1] - rnd), np.abs(z) - (h[2] - rnd)
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        ins = np.minimum(np.maximum(np.maximum(qx, qy), qz), 0)
        return _clip(out + ins - rnd <= 0.0, X, Y, Z, clip)
    return (tuple(c[i] - ext[i] for i in range(3)), tuple(c[i] + ext[i] for i in range(3)), fn)


def s_cap(a, b, ra, rb=None, flat=(1.0, 1.0, 1.0), **clip):
    """tapered capsule from a (radius ra) to b (radius rb). flat = (sx, sy, sz) squashes the cross-section along the
    frame axes (a thin fin or wing: flat=(0.3, 1, 1))"""
    a, b = Vector(a), Vector(b)
    rb = ra if rb is None else rb
    d = b - a
    L2 = max(d.length_squared, 1e-9)
    m = max(ra, rb) * max(flat)
    lo = tuple(min(a[i], b[i]) - m for i in range(3))
    hi = tuple(max(a[i], b[i]) + m for i in range(3))

    def fn(X, Y, Z):
        px, py, pz = X - a.x, Y - a.y, Z - a.z
        t = np.clip((px * d.x + py * d.y + pz * d.z) / L2, 0.0, 1.0)
        dx, dy, dz = (px - t * d.x) / flat[0], (py - t * d.y) / flat[1], (pz - t * d.z) / flat[2]
        return _clip(dx * dx + dy * dy + dz * dz <= (ra + (rb - ra) * t) ** 2, X, Y, Z, clip)
    return (lo, hi, fn)


def s_cyl(c, r, h, rot=(0, 0, 0), r2=None, **clip):
    """cylinder (or cone frustum with r2 at the +z end), centre c, radius r (a number or (rx, ry)), height h along
    its own z, turned by rot"""
    c, Ri = Vector(c), _rot(rot)
    rx, ry = (r, r) if isinstance(r, (int, float)) else r
    k = 1.0 if r2 is None else r2 / max(rx, 1e-9)
    R_ = math.sqrt(max(rx, ry, rx * k, ry * k) ** 2 + (h / 2) ** 2)
    ext = (R_, R_, R_) if Ri is not None else (max(rx, rx * k), max(ry, ry * k), h / 2)

    def fn(X, Y, Z):
        x, y, z = _apply(Ri, X - c.x, Y - c.y, Z - c.z)
        t = np.clip(z / h + 0.5, 0.0, 1.0)
        f = 1.0 + (k - 1.0) * t
        return _clip(((x / (rx * f)) ** 2 + (y / (ry * f)) ** 2 <= 1.0) & (np.abs(z) <= h / 2), X, Y, Z, clip)
    return (tuple(c[i] - ext[i] for i in range(3)), tuple(c[i] + ext[i] for i in range(3)), fn)


def s_fn(lo, hi, fn):
    """any test: fn(X, Y, Z) -> bool array for frame coordinates inside the box lo..hi"""
    return (tuple(lo), tuple(hi), fn)


def s_all(*shapes):
    """cells inside every shape"""
    lo = tuple(max(s[0][i] for s in shapes) for i in range(3))
    hi = tuple(min(s[1][i] for s in shapes) for i in range(3))

    def fn(X, Y, Z):
        m = shapes[0][2](X, Y, Z)
        for s in shapes[1:]:
            m = m & s[2](X, Y, Z)
        return m
    return (lo, hi, fn)


# ------------------------------------------------------------------------------------------------ the lattice

def _resample(rows, k):
    """nearest-neighbour rescale of a bitmap by k (1 = unchanged); a drawing keeps its size on a finer lattice"""
    if abs(k - 1.0) < 1e-6:
        return list(rows)
    Hn, Wn = len(rows), max(len(r) for r in rows)
    rows = [r.ljust(Wn, ".") for r in rows]
    H2, W2 = max(1, int(round(Hn * k))), max(1, int(round(Wn * k)))
    ri = [min(Hn - 1, int((i + 0.5) * Hn / H2)) for i in range(H2)]
    cj = [min(Wn - 1, int((j + 0.5) * Wn / W2)) for j in range(W2)]
    out = []
    for i in range(H2):
        row = ""
        for j in range(W2):
            ch = rows[ri[i]][cj[j]]
            # an eye's shine stays one cell (a bigger highlight reads as a cartoon eye): the rest of its block takes
            # the eye's dark colour
            if ch == "W" and ((i and ri[i - 1] == ri[i]) or (j and cj[j - 1] == cj[j])):
                ch = "#"
            row += ch
        out.append(row)
    return out


def _nb6(o):
    """face-neighbour count of every cell of the bool lattice o"""
    n = np.zeros(o.shape, np.int8)
    for ax in range(3):
        a = np.moveaxis(o, ax, 0)
        m = np.moveaxis(n, ax, 0)
        m[1:] += a[:-1]
        m[:-1] += a[1:]
    return n


def smooth(v):
    """one smoothing step on a part's lattice: a cube that touches its part on one face only, at a broad surface, is
    a bump (rasterising noise on a stepped edge) and goes; an empty cell closed in on five or six faces is a pit and
    takes the colour of a neighbour. Returns (bumps, pits)."""
    g = v.g
    occ = g > 0
    if not occ.any():
        return 0, 0
    nb = _nb6(occ)
    broad = _nb6(occ & (nb >= 4))
    bump = occ & (nb == 1) & (broad == 1)
    pit = ~occ & (nb >= 5)
    if pit.any():
        fill = np.zeros_like(g)
        for ax in range(3):
            for d in (1, -1):
                sh = np.roll(g, d, axis=ax)
                fill = np.where((fill == 0) & (sh > 0), sh, fill)
        g[pit] = fill[pit]
    g[bump] = 0
    return int(bump.sum()), int(pit.sum())


class Sculpt:
    def __init__(self, pet, part, pitch, studs="t", ao=1.0, flat=False, stud=None):
        self.pet, self.part, self.s = pet, part, float(pitch)
        self.s0 = float(getattr(pet, "pitch0", None) or self.s)   # the authored pitch (petkit.new_pet)
        # a stud covers stud x stud cells; keep its authored size when the build pitch is finer
        self.stud = int(stud or max(2, int(round(getattr(pet, "stud", 4) * self.s0 / self.s))))
        self.N = tuple(int(math.ceil(BOUND[i] / self.s)) for i in range(2))       # half cell counts in x, y
        self.Z0 = int(math.ceil(ZLOW / self.s))                                   # cells below z = 0
        self.n = (2 * self.N[0], 2 * self.N[1], self.Z0 + int(math.ceil(BOUND[2] / self.s)))
        self.g = np.zeros(self.n, np.int16)
        self.st = np.zeros(self.n, bool)     # cells that may carry a stud (shapes added with stud=True)
        self.keys = [None]
        self.studs, self.ao, self.flat = studs, ao, flat

    # cell index i along axis a <-> design coordinate of its low face
    def _lo(self, a):
        return -(self.N[a] if a < 2 else self.Z0) * self.s

    def _k(self, pal):
        if pal not in self.keys:
            self.keys.append(pal)
        return self.keys.index(pal)

    def _raster(self, shape):
        lo, hi, fn = shape
        M = self.pet.M
        cs = [M @ Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        idx = []
        for a in range(3):
            w0, w1 = min(c[a] for c in cs), max(c[a] for c in cs)
            i0 = int(math.floor((w0 - self._lo(a)) / self.s))
            i1 = int(math.ceil((w1 - self._lo(a)) / self.s)) + 1
            if i0 < 0 or i1 > self.n[a]:
                raise ValueError("sculpt: a shape of part %s leaves the lattice on axis %d (%.2f..%.2f); keep the pet "
                                 "inside x, y +-%.1f and z -%.1f..%.1f design units" % (self.part.name, a, w0, w1,
                                                                                        BOUND[0], ZLOW, BOUND[2]))
            idx.append((i0, i1))
        ax = [(np.arange(i0, i1) + 0.5) * self.s + self._lo(a) for a, (i0, i1) in enumerate(idx)]
        WX, WY, WZ = np.meshgrid(ax[0], ax[1], ax[2], indexing="ij")
        Mi = M.inverted()
        X = Mi[0][0] * WX + Mi[0][1] * WY + Mi[0][2] * WZ + Mi[0][3]
        Y = Mi[1][0] * WX + Mi[1][1] * WY + Mi[1][2] * WZ + Mi[1][3]
        Z = Mi[2][0] * WX + Mi[2][1] * WY + Mi[2][2] * WZ + Mi[2][3]
        return tuple(slice(i0, i1) for i0, i1 in idx), fn(X, Y, Z)

    # ---------------------------------------------------------------- edits
    def add(self, shape, pal="P", keep=False, stud=False):
        """fill the shape with palette key pal; keep=True leaves cells that are already there as they are.
        stud=True lets the flat faces of these cells carry studs (a saddle, an armour plate, a shell)"""
        sl, m = self._raster(shape)
        sub = self.g[sl]
        if keep:
            m = m & (sub == 0)
        sub[m] = self._k(pal)
        self.st[sl][m] = stud
        return self

    def paint(self, shape, pal, only=None):
        """recolour existing cells inside the shape; only = a palette key or a list: just the cells of those keys"""
        sl, m = self._raster(shape)
        sub = self.g[sl]
        m = m & (sub > 0)
        if only is not None:
            ks = [self.keys.index(k) for k in ([only] if isinstance(only, (str, tuple)) else only) if k in self.keys]
            m = m & np.isin(sub, ks)
        sub[m] = self._k(pal)
        return self

    def cut(self, shape):
        sl, m = self._raster(shape)
        self.g[sl][m] = 0
        return self

    def _fl(self, x, k=FLOOR):
        return max(float(x), k * self.s0)

    def ell(self, c, r, pal="P", rot=(0, 0, 0), keep=False, stud=False, **clip):
        r = tuple(self._fl(x) for x in _v3(r))
        return self.add(s_ell(c, r, rot, **clip), pal, keep, stud)

    def box(self, c, half, pal="P", rnd=0.0, rot=(0, 0, 0), taper=(1.0, 1.0), keep=False, stud=False, **clip):
        half = tuple(self._fl(x) for x in _v3(half))
        return self.add(s_box(c, half, rnd, rot, taper, **clip), pal, keep, stud)

    def cap(self, a, b, ra, rb=None, pal="P", flat=(1.0, 1.0, 1.0), keep=False, stud=False, **clip):
        rb = ra if rb is None else rb
        ra, rb = self._fl(ra), self._fl(rb, TIP_FLOOR)
        fk = min(1.0, FLOOR * self.s0 / max(ra, rb))          # a flat fin / wing / feather keeps two cubes of thickness
        flat = tuple(max(float(f), fk) for f in flat)
        return self.add(s_cap(a, b, ra, rb, flat, **clip), pal, keep, stud)

    def cyl(self, c, r, h, pal="P", rot=(0, 0, 0), r2=None, keep=False, stud=False, **clip):
        r = self._fl(r) if isinstance(r, (int, float)) else tuple(self._fl(x) for x in r)
        h = max(float(h), 2 * FLOOR * self.s0)
        return self.add(s_cyl(c, r, h, rot, r2, **clip), pal, keep, stud)

    def count(self):
        return int((self.g > 0).sum())

    def stamp(self, rows, a, b, pal=None, into=None, mirror=False, skip=None, depth=1, side="front", grow=None):
        """paint a bitmap onto the surface: for every character the first cell met coming from outside takes the
        character's colour, so the drawing follows a round or stepped surface. rows: strings, top row first, one
        character = one cell, '.' or ' ' = leave alone. pal maps characters to palette keys (default PIX).
        side = where you look from, and (a, b) = the bitmap's centre in the pet's DESIGN space (not the current frame):
            "front" (from -Y)  a = x, b = z   column 0 at -X (the viewer's left)
            "back"  (from +Y)  a = x, b = z   column 0 at +X
            "left"  (from +X)  a = y, b = z   column 0 at -Y (the pet's front)
            "right" (from -X)  a = y, b = z   column 0 at +Y; pass mirror=True to repeat a "left" drawing
            "top"   (from +Z)  a = x, b = y   column 0 at -X, top row at +Y (the back)
        mirror flips the columns (the copy on the other side of the pet). into = another Sculpt: the cells MOVE there
        (eyes onto a Face piece, a glowing mark onto a Glow piece). skip = design coordinate along the view axis: cells
        nearer to the viewer than this are passed over (stamp behind a beak). depth = cells deep."""
        pm = dict(PIX)
        pm.update(pal or {})
        rows = [r[::-1] for r in rows] if mirror else list(rows)
        if grow is None:      # eyes (cells moved to a Face piece, or to a head's Glow piece) are drawn EYE_GROW larger
            grow = getattr(self.pet, "eye_grow", EYE_GROW) if into is not None and (into.part.kind == "face" or (
                into.part.kind == "glow" and self.part.name == "Head")) else 1.0
        rows = _resample(rows, grow * self.s0 / self.s)       # authored cells -> build cells (and eye growth)
        Hn, Wn = len(rows), max(len(r) for r in rows)
        ha, va, da, hs, ds = {"front": (0, 2, 1, 1, 1), "back": (0, 2, 1, -1, -1), "left": (1, 2, 0, 1, -1),
                              "right": (1, 2, 0, -1, 1), "top": (0, 1, 2, 1, -1)}[side]
        # column c -> cell along the horizontal axis ha; row r -> cell along va (top row = highest)
        h0 = int(round((a - hs * Wn * self.s / 2 - self._lo(ha)) / self.s)) - (0 if hs > 0 else 1)
        vt = int(round((b + Hn * self.s / 2 - self._lo(va)) / self.s)) - 1
        ks = None if skip is None else int(math.floor((skip - self._lo(da)) / self.s))
        rec = None      # an eye moved onto a Face / Glow piece: its cells, for the eyelids (_lids); one key per eye
        if into is not None and into.part.kind in ("face", "glow") and any(
                ch in "#W" or pm.get(ch) == "eye" for row in rows for ch in row):
            rec = self.pet.__dict__.setdefault("_eyes", {}).setdefault(
                (self.part.name, side, round(a, 4), round(b, 4)), [])
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch in ". ":
                    continue
                idx = [0, 0, 0]
                idx[ha], idx[va] = h0 + hs * c, vt - r
                sel = [idx[0], idx[1], idx[2]]
                sel[da] = slice(None)
                col = self.g[tuple(sel)]
                hit = np.nonzero(col > 0)[0]
                if ds < 0:
                    hit = hit[::-1]
                if ks is not None:
                    hit = hit[hit >= ks] if ds > 0 else hit[hit <= ks]
                for i in hit[:depth]:
                    if into is None:
                        col[i] = self._k(pm.get(ch, ch))
                    else:
                        was = self.keys[col[i]]
                        col[i] = 0
                        idx[da] = int(i)
                        into.g[tuple(idx)] = into._k(pm.get(ch, ch))
                        if rec is not None and ch in LID_CHARS:
                            rec.append((into, tuple(idx), was))
        return self

    def stamp_sides(self, rows, y, z, pal=None, into=None, depth=1):
        """the same drawing on the pet's left and right flanks (column 0 toward the front on both)"""
        self.stamp(rows, y, z, pal, into, False, None, depth, "left")
        return self.stamp(rows, y, z, pal, into, True, None, depth, "right")

    # ---------------------------------------------------------------- meshing
    def _mesh(self, others, mates=None, under=None, hide=None, gone=None):
        """others: occupancy (bool array, same lattice) of the pet's other sculpted parts, for creases. hide: those of
        them that may drop faces buried two cells deep (not a limb: it swings away and would leave a hole). mates:
        occupancy of the parts that never move against this one (a head and its Face piece): faces between them are
        dropped. under: occupancy of a parent that draws the faces it shares with this part. gone: cells in front of
        which no face is ever seen (_never_seen)."""
        occ_all = self.g > 0
        if not occ_all.any():
            return 0
        # stud blocks: a block line on the centre line x = 0 (studs in mirrored pairs); y and z from cell 0
        ph = (self.N[0] % self.stud, 0, 0)
        nz = np.argwhere(occ_all)
        pad = 4
        lo = np.maximum(nz.min(0) - pad, 0)
        hi = np.minimum(nz.max(0) + pad + 1, self.n)
        sl = tuple(slice(int(lo[i]), int(hi[i])) for i in range(3))
        g = self.g[sl]
        stg = self.st[sl]
        occ = g > 0
        oth = others[sl] if others is not None else np.zeros_like(occ)
        mate = mates[sl] if mates is not None else np.zeros_like(occ)
        solid = occ | oth | mate
        hid = hide[sl] if hide is not None else np.zeros_like(occ)
        und = under[sl] if under is not None else None

        def sh(a, d):
            out = np.zeros_like(a)
            src, dst = [slice(None)] * 3, [slice(None)] * 3
            for ax in range(3):
                k = d[ax]
                if k > 0:
                    src[ax], dst[ax] = slice(k, None), slice(0, -k)
                elif k < 0:
                    src[ax], dst[ax] = slice(0, k), slice(-k, None)
            out[tuple(dst)] = a[tuple(src)]
            return out

        part, pet = self.part, self.pet
        glow = part.kind == "glow"
        nostud = glow or part.kind == "face"
        ramps = [None] + [pet.ramp(k) for k in self.keys[1:]]
        vid = {}
        faces0 = len(part.faces)
        self.nstud = 0

        def vert(ix, iy, iz):
            key = (ix, iy, iz)
            i = vid.get(key)
            if i is None:
                i = len(part.verts)
                vid[key] = i
                part.verts.append(Vector((ix * self.s + self._lo(0), iy * self.s + self._lo(1),
                                          iz * self.s + self._lo(2))))
            return i

        for axis, sign in AXES:
            n = [0, 0, 0]
            n[axis] = sign
            exposed = occ & ~sh(occ | mate, n)
            # faces two cells deep inside another part never show, even when a joint turns
            n2 = [2 * x for x in n]
            exposed &= ~(sh(hid, n) & sh(hid, n2))
            if und is not None:                      # the parent draws this face in the same place
                exposed &= ~(und & ~sh(und, n))
            if gone is not None:
                exposed &= ~sh(gone[sl], n)
            if not exposed.any():
                continue
            u, v = (axis + 1) % 3, (axis + 2) % 3
            # occlusion: how much of a 5 x 5 x 3 block in front of the face is solid (near cells weigh more)
            lvl = np.zeros(g.shape, np.int8)
            if self.ao > 0 and not glow and not self.flat:
                acc = np.zeros(g.shape, np.float32)
                tot = 0.0
                for L, wl in ((1, 1.0), (2, 0.6), (3, 0.35)):
                    for du in range(-2, 3):
                        for dv in range(-2, 3):
                            if L == 1 and du == 0 and dv == 0:
                                continue
                            w = wl * (1.0 if max(abs(du), abs(dv)) <= 1 else 0.45)
                            d = [0, 0, 0]
                            d[axis], d[u], d[v] = sign * L, du, dv
                            acc += w * sh(solid, d)
                            tot += w
                acc /= tot
                lvl[acc >= AO_T[0]] = 1
                lvl[acc >= AO_T[1]] = 2
                if gone is not None:                 # under a leg at rest: no crease there once the leg swings away
                    lvl[sh(oth, n)] = 0
            # colour id of every exposed face
            nv = Vector(n)
            cmap, crgb = {}, [None]
            fid = np.zeros(g.shape, np.int32)
            for ki in range(1, len(self.keys)):
                mk = exposed & (g == ki)
                if not mk.any():
                    continue
                r = ramps[ki]
                base = (255, 255, 255) if glow else (r[2] if self.flat else S.tone(r, nv))
                for a in range(3):
                    ma = mk & (lvl == a)
                    if not ma.any():
                        continue
                    c = base if (a == 0 or glow) else S.clampc(S.mix(base, r[0], AO_MIX[a] * self.ao))
                    if c not in cmap:
                        cmap[c] = len(crgb)
                        crgb.append(c)
                    fid[ma] = cmap[c]
            studs = (not nostud) and (LETTER[(axis, sign)] in self.studs)
            # slices along the face direction
            perm = (axis, u, v)
            F = np.transpose(fid, perm)
            ST = np.transpose(stg, perm)
            for si in range(F.shape[0]):
                A = F[si]
                if not A.any():
                    continue
                E = np.zeros(A.shape, bool)
                if studs and ST[si].any():
                    k = self.stud
                    pu, pv = (ph[u] - int(lo[u])) % k, (ph[v] - int(lo[v])) % k   # first block line in this crop
                    H2, W2 = (A.shape[0] - pu) // k, (A.shape[1] - pv) // k
                    if H2 > 0 and W2 > 0:
                        B = A[pu:pu + k * H2, pv:pv + k * W2].reshape(H2, k, W2, k)
                        Bs = ST[si][pu:pu + k * H2, pv:pv + k * W2].reshape(H2, k, W2, k)
                        ok = (B.min(axis=(1, 3)) > 0) & (B.min(axis=(1, 3)) == B.max(axis=(1, 3))) & Bs.all(axis=(1, 3))
                        E[pu:pu + k * H2, pv:pv + k * W2] = np.repeat(np.repeat(ok, k, 0), k, 1)
                rows = (A * 2 + E).tolist()
                Hn, Wn = len(rows), len(rows[0])
                plane = si + int(lo[axis]) + (1 if sign > 0 else 0)
                for i in range(Hn):
                    row = rows[i]
                    j = 0
                    while j < Wn:
                        c = row[j]
                        if c <= 1:
                            j += 1
                            continue
                        w = 1
                        while j + w < Wn and row[j + w] == c:
                            w += 1
                        h = 1
                        while i + h < Hn and all(rows[i + h][j + q] == c for q in range(w)):
                            h += 1
                        for q in range(i, i + h):
                            rq = rows[q]
                            for t in range(j, j + w):
                                rq[t] = 0
                        u0, u1 = i + int(lo[u]), i + h + int(lo[u])
                        v0, v1 = j + int(lo[v]), j + w + int(lo[v])
                        quad = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                        if sign < 0:
                            quad.reverse()
                        ids, uvs = [], []
                        for (cu, cv) in quad:
                            p3 = [0, 0, 0]
                            p3[axis], p3[u], p3[v] = plane, cu, cv
                            ids.append(vert(*p3))
                            uvs.append(((cu - ph[u]) / (2.0 * self.stud), (cv - ph[v]) / (2.0 * self.stud)) if (c & 1)
                                       else S.ZERO)
                        if c & 1:
                            self.nstud += (h // self.stud) * (w // self.stud)
                        part.faces.append(ids)
                        part.uvs.append(uvs)
                        part.cols.append(crgb[c >> 1])
                        j += w
        return len(part.faces) - faces0


def sculpt(pet, part, pitch=None, studs="t", ao=1.0, flat=False, stud=None):
    """the Sculpt of a part (made on first use). pitch defaults to pet.pitch (0.1 when the pet has none); stud = how
    many cells a stud spans (pet.stud, default 4)"""
    reg = pet.__dict__.setdefault("_sculpts", {})
    if isinstance(part, str):
        part = pet.parts[part]
    if part.name not in reg:
        if part.name.startswith(FINE):
            pitch = pitch or getattr(pet, "fine_pitch", None)
        reg[part.name] = Sculpt(pet, part, pitch or getattr(pet, "pitch", 0.1), studs, ao, flat, stud)
    return reg[part.name]


def face_on(pet, parent, rows, x, z, pal=None, same=False, glow=None, skip=None, depth=1):
    """a pair of bitmap eyes stamped into the surface of the sculpted part `parent`. The cells move to <parent>Face
    (mutations do not tint it), so the eyes follow the head's curve and sit flush. rows draw the eye at -X (the
    viewer's left); the other eye is its mirror image unless same=True. x = each eye centre's distance from the middle,
    z = the eyes' centre height (design space). glow = sRGB: 'G' cells go to a <parent>Glow piece (a glowing eye)."""
    head = sculpt(pet, parent)
    F = sculpt(pet, pet.face(parent), ao=0.0, studs="")
    G = sculpt(pet, pet.glowp(parent, glow), ao=0.0, studs="") if glow else None

    def one(cx, mir):
        if G is not None:
            head.stamp([r.replace("G", ".") for r in rows], cx, z, pal, F, mir, skip, depth)
            head.stamp(["".join(ch if ch == "G" else "." for ch in r) for r in rows], cx, z, {"G": "eye"}, G, mir,
                       skip, depth)
        else:
            head.stamp(rows, cx, z, pal, F, mir, skip, depth)
    one(-x, False)
    one(x, not same)


def _rigid(a, b):
    """True when parts a and b never move against each other: a Face / Glow piece without a motion of its own and its
    parent, or two such pieces of one parent"""
    def fixed(p):
        return p.kind in ("face", "glow") and p.motion is None
    if fixed(a) and a.parent == b.name:
        return True
    if fixed(b) and b.parent == a.name:
        return True
    return fixed(a) and fixed(b) and a.parent == b.parent


def _never_seen(v, w):
    """v and w are a limb and its parent, either way round: the empty cells of v that stay well inside w at every angle
    the limb can turn. A face of v in front of such a cell is never seen; any other face of v is kept, also where w
    covers it at rest"""
    limb, sign = (v.part, 1) if v.part.parent == w.part.name else (w.part, -1)
    o = w.g > 0
    deep = o.copy()                                           # a cell and its 8 neighbours in the plane of the turn
    for ax in (1, 2):
        deep &= np.roll(deep, 1, ax) & np.roll(deep, -1, ax)
    c = np.argwhere(deep & (v.g == 0))                        # covered at rest; now at the other angles
    y, z = ((c[:, i] + 0.5) * v.s + v._lo(i) - limb.pivot[i] for i in (1, 2))
    ok = np.ones(len(c), bool)
    for d in range(-SWING[limb.motion], SWING[limb.motion] + 1, 10):
        a = math.radians(d * sign)
        j = ((y * math.cos(a) - z * math.sin(a) + limb.pivot[1] - v._lo(1)) // v.s).astype(int)
        k = ((y * math.sin(a) + z * math.cos(a) + limb.pivot[2] - v._lo(2)) // v.s).astype(int)
        ok &= deep[c[:, 0], np.clip(j, 0, v.n[1] - 1), np.clip(k, 0, v.n[2] - 1)]
    out = np.zeros(v.n, bool)
    out[tuple(c[ok].T)] = True
    return out


def _trim_ball(v):
    """cut the half of a limb's hinge ball that looks away from the limb. The parent has the same ball (petkit.leg1,
    leg2) and covers that half at every angle; drawing it twice costs a third of a short leg's triangles"""
    piv, r = Vector(v.part.pivot), v.part.ball
    c = np.argwhere(v.g > 0)
    d = [float(c[:, i].mean() + 0.5) * v.s + v._lo(i) - piv[i] for i in range(3)]
    v.cut(s_fn(piv - Vector((r, r, r)), piv + Vector((r, r, r)), lambda X, Y, Z: (
        (X - piv.x) * d[0] + (Y - piv.y) * d[1] + (Z - piv.z) * d[2] < 0)
        & ((X - piv.x) ** 2 + (Y - piv.y) ** 2 + (Z - piv.z) ** 2 <= r * r)))


def _limb_tint(v, par):
    """limb cells with a face in the same place as one of `par` take that part's colour. Both parts keep the face (the
    limb swings away from it); at rest two coincident faces in two colours would flicker"""
    a, b = v.g > 0, par.g > 0
    both = a & b
    same = np.zeros(v.n, bool)
    for axis, sign in AXES:                                   # the lattice border is empty, so np.roll is safe
        same |= both & ~np.roll(a, -sign, axis) & ~np.roll(b, -sign, axis)
    if same.any():
        v.g[same] = np.array([0] + [v._k(k) for k in par.keys[1:]], np.int16)[par.g[same]]


def _vote(keys):
    """the most common of `keys` that can be an eyelid's skin (not an eye, brow, blush, mouth ... key), or None"""
    ks = [k for k in keys if k not in LID_SKIP + ("eye", "shine", "w", "iris", "white", "lid", "brow")]
    return sorted(set(ks), key=lambda k: (-ks.count(k), str(k)))[0] if ks else None


def _seen(par, cells, solid, group, reach):
    """the keys of the outer cubes within `reach` cubes of the eye cells `cells`, on the part `par` or its face piece
    (`group`: every Sculpt on par's lattice, `solid` all their cubes): the skin you see round the eye"""
    E = np.zeros(par.n, bool)
    E[tuple(np.array(cells).T)] = True
    inner = solid.copy()                                     # cubes covered on all six sides: never seen
    for ax in range(3):
        inner &= np.roll(solid, 1, ax) & np.roll(solid, -1, ax)
    near = E.copy()
    for _ in range(reach):
        for ax in range(3):
            near = near | np.roll(near, 1, ax) | np.roll(near, -1, ax)
    seen = near & ~E & solid & ~inner
    return [w.keys[k] for w in group if w.part.kind in ("part", "face") for k in w.g[seen & (w.g > 0)].tolist()]


def _lid(pet, name, par, cells, solid, skin):
    """one eyelid: the exposed cube faces of the eye cells `cells` (lattice of the Sculpt `par`), each vertex flagged to
    move out along the faces it touches (studlib.Pet.finish pushes it LID_PROUD studs, once the pet's scale is known),
    and a strip from its rim back to the skin where the skin goes on flat beside the eye, so a closed lid has no gap.
    Coloured with the palette key `skin` (_lids picks it per pair), its ramp toned by face direction as _mesh does."""
    v = par
    E = np.zeros(v.n, bool)
    E[tuple(np.array(cells).T)] = True
    r = pet.ramp(skin)
    saved, pet.M = pet.M, Matrix.Identity(4)
    try:
        part = pet.part(name, parent=par.part.name, kind="lid")
    finally:
        pet.M = saved
    part.offs = []

    def solid_at(c):
        return all(0 <= c[i] < v.n[i] for i in range(3)) and bool(solid[c])

    acc, quads = {}, []
    for axis, sign in AXES:
        u, w = (axis + 1) % 3, (axis + 2) % 3
        for c in np.argwhere(E & ~np.roll(solid, -sign, axis)).tolist():
            plane = c[axis] + (1 if sign > 0 else 0)
            q = [(c[u], c[w]), (c[u] + 1, c[w]), (c[u] + 1, c[w] + 1), (c[u], c[w] + 1)]
            if sign < 0:
                q.reverse()
            vs = []
            for cu, cw in q:
                p3 = [0, 0, 0]
                p3[axis], p3[u], p3[w] = plane, cu, cw
                p3 = tuple(p3)
                acc.setdefault(p3, [0, 0, 0])[axis] += sign
                vs.append(p3)
            quads.append((vs, axis, sign, tuple(c)))
    vid = {}

    def vert(p3, base=False):
        k = (p3, base)
        if k not in vid:
            vid[k] = len(part.verts)
            part.verts.append(Vector(tuple(p3[i] * v.s + v._lo(i) for i in range(3))))
            part.offs.append((0, 0, 0) if base else tuple(int(np.sign(x)) for x in acc[p3]))
        return vid[k]

    def col(nv):
        return r[2] if v.flat else S.tone(r, Vector(nv))

    for vs, axis, sign, c in quads:
        nv = [0, 0, 0]
        nv[axis] = sign
        part.faces.append([vert(p) for p in vs])
        part.uvs.append([S.ZERO] * 4)
        part.cols.append(col(nv))
        mid = [sum(p[i] for p in vs) / 4.0 for i in range(3)]
        for k in range(4):
            a, b = vs[k], vs[(k + 1) % 4]
            o = [0, 0, 0]                                     # the edge's outward direction in the face's plane
            for i in range(3):
                if i != axis and a[i] == b[i]:
                    o[i] = 1 if a[i] > mid[i] else -1
            side = tuple(c[i] + o[i] for i in range(3))
            front = tuple(side[i] + nv[i] for i in range(3))
            if solid_at(front) or not solid_at(side) or E[side]:
                continue                                      # a fold, another lid face or the lid's own side
            part.faces.append([vert(a), vert(a, True), vert(b, True), vert(b)])
            part.uvs.append([S.ZERO] * 4)
            part.cols.append(col(o))
    return part, skin


def _lids(pet, reg):
    """Day 21: the eyelids. One lid part per eye that Sculpt.stamp moved onto a Face / Glow piece (_lid builds it).
    Eyes pair up left and right on one part, else across two parts (eyes on two stalks); the pair on the head, else on
    the body, else the biggest, is LidL (the pet's left, +X) and LidR, any other pair LidL2 / LidR2 and so on, and an eye
    left without a partner is skipped (printed). Kind "lid", parent = the part the eye sits on: the game hides them
    (open eyes) and shows them to blink."""
    log = pet.__dict__.pop("_eyes", {})
    eyes = []                                 # (parent sculpt, cells, cube count, centre x, keys the eye covered)
    for key in sorted(log, key=str):
        par = reg.get(key[0])
        if par is None:
            continue
        rows = [(c, was) for w, c, was in log[key] if w.g[c] > 0 and w.n == par.n and abs(w.s - par.s) < 1e-9]
        cells = sorted({c for c, _ in rows})
        if cells:
            cx = sum((c[0] + 0.5) * par.s + par._lo(0) for c in cells) / len(cells)
            eyes.append((par, cells, len(cells), cx, [was for _, was in rows]))
    pairs, single = [], []

    def take(es, out, mid):
        """pair the biggest eye with the biggest one on the other side of x = mid"""
        es = sorted(es, key=lambda e: -e[2])
        while len(es) >= 2:
            a = es.pop(0)
            j = next((k for k, e in enumerate(es) if (e[3] > mid) != (a[3] > mid)), None)
            if j is None:
                out.append(a)
                continue
            pairs.append((a, es.pop(j)))
        out.extend(es)
    for name in sorted({e[0].part.name for e in eyes}):      # a head off the middle (Cerberus) pairs about itself
        es = [e for e in eyes if e[0].part.name == name]
        take(es, single, sum(e[3] for e in es) / len(es))
    rest = []
    take(single, rest, 0.0)

    def rank(pr):
        names = {pr[0][0].part.name, pr[1][0].part.name}
        return (0 if "Head" in names else 1 if "Body" in names else 2, -(pr[0][2] + pr[1][2]), str(sorted(names)))
    pairs.sort(key=rank)

    def lattice(par):                                         # every Sculpt of the pet on this part's lattice
        return [w for w in reg.values() if w.n == par.n and abs(w.s - par.s) < 1e-9]

    def solid(ws):                                            # and every cube of them
        out = np.zeros(ws[0].n, bool)
        for w in ws:
            out |= w.g > 0
        return out
    made = []
    for i, (a, b) in enumerate(pairs):
        if a[3] < b[3]:
            a, b = b, a
        # the skin the eyes were drawn over (a mask or patch painted under them) where it also shows round them, else
        # the skin that shows round them; one key for both lids of the pair
        seen = {r: [k for e in (a, b) for k in _seen(e[0], e[1], solid(lattice(e[0])), lattice(e[0]), r)] for r in (1, 2)}
        skin = (_vote([k for k in a[4] + b[4] if k in seen[1]]) or _vote(seen[1]) or _vote(seen[2])
                or _vote([e[0].keys[k] for e in (a, b) for k in e[0].g[e[0].g > 0].tolist()]) or a[0].keys[1])
        for side, e in (("L", a), ("R", b)):
            part, skin = _lid(pet, "Lid%s%s" % (side, "" if i == 0 else i + 1), e[0], e[1], solid(lattice(e[0])), skin)
            made.append("%s on %s (%d cubes, skin %s)" % (part.name, e[0].part.name, e[2], skin))
    for e in rest:
        made.append("SKIPPED an unpaired eye on %s (%d cubes)" % (e[0].part.name, e[2]))
    pet.__dict__["lids"] = made
    return made


def emit_all(pet):
    """mesh every Sculpt of the pet into its part. Call once, after all parts are built and before pet.finish()."""
    reg = pet.__dict__.get("_sculpts", {})
    out = {}
    # A Face or Glow piece that never moves against its parent replaces the parent's cubes where the two share a cell.
    # Without this both would draw the same faces in the same place, which flickers in game.
    for v in reg.values():
        par = reg.get(v.part.parent) if v.part.parent else None
        if par is not None and _rigid(v.part, par.part) and v.part.kind in ("face", "glow") and v.n == par.n                 and abs(v.s - par.s) < 1e-9:
            par.g[v.g > 0] = 0
    if SMOOTH:
        sm = [0, 0]
        for v in reg.values():
            if v.part.kind == "part":
                b_, p_ = smooth(v)
                sm[0] += b_
                sm[1] += p_
        pet.__dict__["smoothed"] = tuple(sm)
    for v in [v for v in reg.values() if v.part.motion in SWING]:
        _trim_ball(v)
        par = reg.get(v.part.parent)
        while par is not None:                                # a shin: its upper leg, then the body
            _limb_tint(v, par)
            par = reg.get(par.part.parent)
    for name, v in reg.items():
        others, mates, hide = None, None, None
        # the parent part (moves against this one): where both fill a cell and both would draw the same face, the
        # parent draws it and this part does not (two coincident faces z-fight: a wing root on a flank, a head on
        # its neck)
        par = reg.get(v.part.parent) if v.part.parent else None
        under = None
        if par is not None and not _rigid(v.part, par.part) and par.n == v.n and abs(par.s - v.s) < 1e-9:
            under = par.g > 0
        limb = v.part.motion in SWING
        if limb:                                              # it swings off its parent: both draw a shared face
            under = None
        gone = None
        for w in reg.values():
            if w is v or abs(w.s - v.s) > 1e-9 or w.n != v.n:
                continue
            o = w.g > 0
            if _rigid(v.part, w.part):
                mates = o if mates is None else (mates | o)
            else:
                others = o if others is None else (others | o)
                if not limb and w.part.motion not in SWING:
                    hide = o if hide is None else (hide | o)
                elif (limb and v.part.parent == w.part.name) or (w.part.motion in SWING and w.part.parent == name):
                    q = _never_seen(v, w)
                    gone = q if gone is None else (gone | q)
        if pet.__dict__.get("keep_covered"):                  # Day 11 (chunk.py): flat broad blocks; a wing, a head or a jaw
            hide = None                                       # that moves would uncover the faces left out here
        out[name] = v._mesh(others, mates, under, hide, gone)
    _lids(pet, reg)
    pet.__dict__["_sculpts"] = {}
    pet.__dict__["studs"] = sum(getattr(v, "nstud", 0) for v in reg.values())
    return out


# ------------------------------------------------------------------------------------------------ pixel plates

PIX = {"#": "eye", "i": "iris", "W": "shine", "w": "white", "c": "cheek", "m": "mouth", "n": "navy", "t": "tooth",
       "p": "pink", "g": "gold", "P": "P", "S": "S", "A": "A"}


def _rects(rows):
    """greedy rectangles (r0, c0, h, w, ch) over a list of strings; '.' and ' ' are empty"""
    grid = [list(r) for r in rows]
    Hn, Wn = len(grid), max(len(r) for r in grid)
    for r in grid:
        r.extend("." * (Wn - len(r)))
    out = []
    for i in range(Hn):
        j = 0
        while j < Wn:
            c = grid[i][j]
            if c in ". ":
                j += 1
                continue
            w = 1
            while j + w < Wn and grid[i][j + w] == c:
                w += 1
            h = 1
            while i + h < Hn and all(grid[i + h][j + q] == c for q in range(w)):
                h += 1
            for q in range(i, i + h):
                for t in range(j, j + w):
                    grid[q][t] = "."
            out.append((i, j, h, w, c))
            j += w
    return out, Hn, Wn


def pix(pet, part, rows, at, cell=None, pal=None, depth=None, mirror=False, glow=None):
    """draw a small bitmap as flat plates on the front plane (facing -Y) of the current frame. rows: strings, top row
    first, one character per cell; column 0 is at -X (the viewer's left when looking at the pet's face). `at` is the
    bitmap's centre (x, y, z): y is the surface the plates sit on, they stand `depth` proud of it. pal maps characters
    to palette keys (default PIX). Characters in `glow` (a dict char -> part) go to that glow part instead.
    Turn the frame with pet.at(rot=...) to draw on another side."""
    cell = cell or getattr(pet, "pitch0", None) or getattr(pet, "pitch", 0.1)
    depth = depth or cell * 0.5
    pm = dict(PIX)
    pm.update(pal or {})
    if mirror:
        rows = [r[::-1] for r in rows]
    rects, Hn, Wn = _rects(rows)
    x0 = at[0] - Wn * cell / 2
    z1 = at[2] + Hn * cell / 2
    for (i, j, h, w, ch) in rects:
        tgt = glow[ch] if (glow and ch in glow) else part
        cx = x0 + (j + w / 2) * cell
        cz = z1 - (i + h / 2) * cell
        tgt.blk((w * cell, depth, h * cell), (cx, at[1] - depth / 2, cz), pal=pm.get(ch, ch), flat=True, uvflat=True)


def eyes(pet, parent, rows, x, y, z, cell=None, pal=None, same=False, depth=None, glow=None):
    """a pair of bitmap eyes on <parent>Face (not tinted by mutations). rows draw the eye at -X (the viewer's left);
    the other eye is its mirror image unless same=True. x = distance of each eye's centre from the middle,
    y = the face surface, z = the eyes' centre height. glow = sRGB: 'G' cells become a <parent>Glow piece."""
    F = pet.face(parent)
    cell = cell or (getattr(pet, "pitch0", None) or getattr(pet, "pitch", 0.1)) * EYE_GROW
    gl = {"G": pet.glowp(parent, glow)} if glow else None
    pm = {"G": "eye"}
    pm.update(pal or {})
    pix(pet, F, rows, (-x, y, z), cell, pm, depth, False, gl)
    pix(pet, F, rows, (x, y, z), cell, pm, depth, not same, gl)
