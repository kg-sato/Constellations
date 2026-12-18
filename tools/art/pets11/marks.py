"""marks (Day 17): the rarity marks of the top rarities, shared by the species files in tools/art/pets11/.

docs/DAY17_SECTIONS_PETS_DESIGN.md 2.1: a rarity is read from the model by one fixed mark on top of its animal.

    Sacred     halo()                          one thin gold halo over the head (section 9: style="holo", a hologram ring)
    Divine     halo() + light_wings()          the halo, and wings of light (fins or a collar: other tips, same call)
    Celestial  constellation() + orbit_star()  star dots joined by lines on the body, and one star orbiting the pet
    Eternal    eternal_loop()                  one endless ribbon round the pet that never stops turning (sand, light, water)
    Cosmic     space_window() + planets()      a dark window full of star dots in a wing, a leaf or the back; 1-2 planets orbiting
    Supreme    supreme_regalia() + rainbow_edges()   a gold crown and two halos; thin rainbow lines on the edges of a
                                               pearl-white or obsidian body

    from marks import halo, light_wings, constellation, orbit_star
    from marks import eternal_loop, space_window, planets, supreme_regalia, rainbow_edges          # Day 18, wave 3

Each helper builds whole parts under the names and motions the game already animates: PetVisualController turns a
`spin` or `orbit` part about its pivot's vertical axis (1.4 rad/s) and flutters a `flap` part; PetStyles' ROLE gives a
part named Halo the style's spin accent (h.spin) and WingL / WingR its wing accent (h.wingR). Colours are sRGB triples;
a palette key the pet lacks is added to it. Units and axes are chunk.py's: design units, front = -Y, up = +Z, +X = the
pet's left. First used by section 9 (CircuitCobra, PhotonMantis, BeamCow); waves 2 and 3 reuse them for 21 more pets.
The Eternal, Cosmic and Supreme helpers (Day 18) were first used by section 13 (MillenniumCrane, ParadoxPtero,
EpochMammoth); sections 14-16 call them unchanged, so their signatures only grow by optional keyword arguments.
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # sculpt_pets.py loads this file on its own too
from chunk import *          # noqa: F401,F403,E402
from petkit import star_pts          # noqa: E402
from round import glow, s_torus, turns          # noqa: E402
from winged import side_name          # noqa: E402

GOLD = (255, 206, 84)            # the halo's ring
GOLD_GLOW = (255, 238, 160)      # its glowing inner edge
HOLO_CORE = (36, 40, 66)         # the dark wire under a hologram ring
STAR_GEM = (255, 226, 130)       # the small solid heart of an orbiting star


def _key(p, name, rgb):
    """palette key `name` with the colour rgb, added to the pet's palette the first time"""
    if name not in p.pal:
        p.pal[name] = rich_ramp(rgb)
    return name


def halo(p, c, r=0.38, style="gold", rgb=None, parent="Head", name="Halo", motion="spin", w=0.055, h=0.05, gaps=8):
    """The Sacred mark (and half of the Divine one): one thin level ring over the head.

    c = the ring's centre (also the part's pivot), r = ring radius, w / h = half width / half height of its band.
    style "gold": a gold band with a glowing pale-gold inner edge (rgb = that glow, default GOLD_GLOW).
    style "holo" (section 9, the mothership's pets): a hologram ring, a glowing band in rgb (required) cut into `gaps`
    dashes over a thin dark wire that shows in the gaps.
    The ring is the part <name> on <parent> (Head by default, so it nods with the head; keep it clear of the head's
    other parts at every nod) with the motion `spin`. Because it turns all the way round, it is meshed at once
    (round.turns): add nothing to <name> or <name>Glow afterwards. Returns nothing."""
    H = sculpt(p, p.part(name, parent=parent, motion=motion, pivot=c))
    if style == "holo":
        assert rgb, "a hologram ring needs its glow colour"
        g = glow(p, name, rgb)
        H.add(s_torus(c, r, 0.45 * w, 0.6 * h), _key(p, "halo_wire", HOLO_CORE))
        g.add(s_torus(c, r, w, h), "A")
        for k in range(gaps):                                     # the dashes: the dark wire shows between them
            a = math.radians(360.0 * (k + 0.5) / gaps)
            g.cut(s_box((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]), (1.1 * w, 0.06 * r, 2 * h),
                        rot=(0, 0, math.degrees(a))))
    elif style == "gold":
        g = glow(p, name, rgb or GOLD_GLOW)
        H.add(s_torus(c, r, w, h), _key(p, "halo_gold", GOLD))
        g.add(s_torus(c, r - 1.6 * w, 0.6 * w, 0.8 * h), "A")      # the glowing inner edge, against the gold
    else:
        raise ValueError("halo style %r (gold or holo)" % style)
    turns(p, name)


def light_wings(p, root, tips, rgb, spar="S", r0=0.12, flat=(0.45, 1.0, 1.0), parent="Body", motion="flap"):
    """The Divine wings of light (wings, fins or a collar: only the tips differ).

    On each side the part WingL / WingR, hinged at root. root and tips are given for the +X side (the pet's left); the
    -X side is their mirror image. tips = [(point, radius)]: one glowing feather each, a capsule from root (radius r0)
    to the point, squashed by flat = (sx, sy, sz) along the design axes (the default makes a feather thin across x:
    a wing raised over the back). The first feather also gets a thin solid spar along it in palette key `spar`, with
    a ball over the hinge: the part's body, which the glow piece hangs on. Motion `flap` flutters; wings take the
    style's h.wingR. Returns {side: (wing sculpt, glow sculpt)}, side = 1 for WingL, -1 for WingR."""
    out = {}
    for s in p.sides():
        nm = side_name(s)
        v = sculpt(p, p.part(nm, parent=parent, motion=motion, pivot=root))
        g = glow(p, nm, rgb)
        for tip, r in tips:
            g.cap(root, tip, r0, r, "A", flat=flat)
        bone = s_cap(root, tips[0][0], 0.45 * r0, 0.25 * r0)
        v.add(bone, spar)
        v.ell(root, 0.75 * r0, spar)
        g.cut(bone)
        g.cut(s_ell(root, 0.75 * r0))
        out[s] = (v, g)
    return out


DOT = [".G.",
       "GGG",
       ".G."]
BIG = ["..G..",
       ".GGG.",
       "GGGGG",
       ".GGG.",
       "..G.."]


def star_rows(stars, lines=None, big=(), gap=0):
    """the bitmap of a constellation for Sculpt.stamp: stars = [(column, row)] in cells (row 0 at the top), lines =
    [(i, j)] pairs of star indices joined by one-cell lines (default: each star to the next), big = indices drawn as
    larger stars. A line stops `gap` cells short of each star's box. 'G' = lit, '.' = untouched; the drawing is padded
    so its centre is the centre of the stars. On a pet a cell is about 0.13 stud: keep stars 5 or more cells apart
    and lines at 0, 45 or 90 degrees, or they merge into one blob"""
    lines = list(zip(range(len(stars) - 1), range(1, len(stars)))) if lines is None else lines
    pad = 2
    c0, r0 = min(x for x, _ in stars) - pad, min(y for _, y in stars) - pad
    W, H = max(x for x, _ in stars) - c0 + pad + 1, max(y for _, y in stars) - r0 + pad + 1
    grid = [["."] * W for _ in range(H)]
    for i, j in lines:                                            # one cell per step along the longer axis
        (x0, y0), (x1, y1) = stars[i], stars[j]
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        oi, oj = (len(BIG if k in big else DOT) // 2 + gap for k in (i, j))
        for t in range(oi + 1, n - oj):
            grid[round(y0 + (y1 - y0) * t / n) - r0][round(x0 + (x1 - x0) * t / n) - c0] = "G"
    for k, (x, y) in enumerate(stars):
        pat = BIG if k in big else DOT
        o = len(pat) // 2
        for dr, row in enumerate(pat):
            for dc, ch in enumerate(row):
                if ch == "G":
                    grid[y - r0 - o + dr][x - c0 - o + dc] = "G"
    return ["".join(r) for r in grid]


assert star_rows([(0, 0), (4, 0)]) == [".........", "..G...G..", ".GGGGGGG.", "..G...G..", "........."]   # self-check
assert star_rows([(0, 0), (6, 0)], gap=1)[2] == ".GGG.G.GGG."


def constellation(v, into, stars, a, b, side="left", lines=None, big=(), pal="A", gap=0):
    """The Celestial body mark: star dots joined by thin lines, stamped onto the surface of the sculpt v and moved
    into the glow sculpt `into` (round.glow(p, v.part.name, rgb)). stars / lines / big / gap as in star_rows; (a, b) = the
    drawing's centre and side = where it is seen from, as in Sculpt.stamp (left: a = y, b = z on the +X flank). side
    "sides" puts the same drawing on both flanks (mirrored, column 0 toward the front). Drawn at the authored cell
    size (no eye growth). Returns the rows."""
    rows = star_rows(stars, lines, big, gap)
    pm = {"G": pal}
    if side == "sides":
        v.stamp(rows, a, b, pm, into, side="left", grow=1.0)
        v.stamp(rows, a, b, pm, into, mirror=True, side="right", grow=1.0)
    else:
        v.stamp(rows, a, b, pm, into, side=side, grow=1.0)
    return rows


def orbit_star(p, c, R, rgb, r=0.22, ang=0.0, name="Star", parent="Body", gem=STAR_GEM, n=5, motion="orbit"):
    """The Celestial orbiting star: the part <name> (motion `orbit`) with its pivot at c, the point it circles. Put c on
    the axis it should circle (over the back, round a head or a prop) and pick R and the height so that the whole
    circle of radius R clears every other part. The star sits R from c at ang degrees (0 = +X, the pet's left; 90 =
    -Y, its front): a glowing n-point star of outer radius r in rgb, two crossed plates so it reads from every side,
    round a small solid gem (palette colour `gem`, the part's own body). At rest it adds width, not length, at ang 0.
    Returns the star's centre."""
    a = math.radians(ang)
    sc = (c[0] + R * math.cos(a), c[1] - R * math.sin(a), c[2])
    P = p.part(name, parent=parent, motion=motion, pivot=c)
    G = p.glowp(name, rgb)
    for ax in ("y", "x"):
        G.prism(star_pts(n, r, 0.46 * r), 0.5 * r, sc, pal="A", axis=ax)
    P.blk((0.5 * r, 0.8 * r, 0.5 * r), sc, rot=(0, 45, 0), pal=_key(p, "star_gem", gem))   # pokes out of both plates
    return sc


# ------------------------------------------------------------------------------------------------ Eternal, Cosmic, Supreme

RAINBOW6 = [(255, 70, 70), (255, 200, 40), (80, 230, 90), (40, 200, 255), (150, 90, 255), (255, 80, 220)]   # Supreme's card
SPACE = (14, 12, 40)             # the dark of a space window
SPACE2 = (62, 32, 118)           # its violet nebula patches
STARLIGHT = (255, 250, 224)      # its star dots
LOOP = {"sand": (0.5, 3, 24), "light": (0.0, 1, 6), "water": (0.35, 8, 8)}   # kind: (swell, swells a turn, solid bits)


def _cells(v, shape=None, only=None):
    """bool lattice of the sculpt v: its cells inside shape (None = all) that have one of the palette keys `only`
    (a key or a list; None = any)"""
    m = v.g > 0
    if shape is not None:
        sl, inside = v._raster(shape)
        k = np.zeros(v.n, bool)
        k[sl] = inside
        m &= k
    if only is not None:
        m &= np.isin(v.g, [v.keys.index(x) for x in ([only] if isinstance(only, str) else only) if x in v.keys])
    return m


def _bare(occ):
    """per axis: the cells of the bool lattice with an empty neighbour along that axis (the lattice border is empty)"""
    return [occ & ~(np.roll(occ, 1, a) & np.roll(occ, -1, a)) for a in range(3)]


def _lone(m):
    """the cells of m without a face neighbour in m. Moved to a Glow piece alone, such a cell leaves a one-cube pit
    that sculpt.smooth fills again, and the part and its glow would then draw the same face (flicker)"""
    nb = np.zeros(m.shape, bool)
    for a in range(3):
        nb |= np.roll(m, 1, a) | np.roll(m, -1, a)
    return m & ~nb


def eternal_loop(p, c, R, rgb, kind="light", bits=None, rise=None, waves=2, w=0.05, h=0.09, n=None, name="Ring",
                 parent="Body", motion="spin"):
    """The Eternal mark: one endless ribbon round the pet that never stops turning.

        eternal_loop(p, (0, 0.1, 0.62), 1.0, (255, 214, 110), kind="sand")

    c = the loop's centre (the part's pivot: it turns about the vertical axis through c), R = its radius, rgb = its
    glow colour. The ribbon is the glow piece <name>Glow: a band w half thick and h half high that rises and falls
    `rise` (default 0.16 R) `waves` times a turn, so its turning shows (rise=0: a level ring; waves=1: a tilted hoop).
    kind = what it is made of; only the texture differs, the mark is the same:
        "sand"   the band swells and thins three times a turn, n = 24 grains stand off its edges
        "light"  an even band, n = 6 beads threaded on it
        "water"  the band's height rolls in n = 8 waves, a round drop over each crest
    The grains / beads / drops are the solid part <name> in the colour `bits` (default: rgb, half way to white).
    Between the heights c[2] - rise - h - 0.1 and c[2] + rise + h + 0.15 nothing of the pet may lie R - 0.15 to
    R + 0.15 from the axis, all the way round (the loop turns); nearer the axis is fine (the crane's legs stand inside
    it). The loop is meshed at once (round.turns): add nothing to <name> or <name>Glow afterwards. The default name
    Ring takes the style's spin accent (h.spin), like Halo. A loop adds 2 R to the pet's width and length. Returns
    nothing."""
    swell, lobes, n0 = LOOP[kind]
    n = n0 if n is None else n
    rise = 0.16 * R if rise is None else rise
    q = p.pitch
    v = sculpt(p, p.part(name, parent=parent, motion=motion, pivot=c))
    g = glow(p, name, rgb)
    lobes = n if kind == "water" else lobes

    def mid(th):                                                  # the ribbon's middle height at the angle th
        return c[2] + rise * np.sin(waves * th)

    def half(th):                                                 # and its half height there
        return h * (1 - swell * (0.5 + 0.5 * np.cos(lobes * th)))

    def band(X, Y, Z):
        th = np.arctan2(Y - c[1], X - c[0])
        return (np.abs(np.hypot(X - c[0], Y - c[1]) - R) <= w) & (np.abs(Z - mid(th)) <= half(th))
    g.add(s_fn((c[0] - R - w, c[1] - R - w, c[2] - rise - h), (c[0] + R + w, c[1] + R + w, c[2] + rise + h), band), "A")
    key = _key(p, name.lower() + "_bit", bits or tuple((x + 255) // 2 for x in rgb))
    for i in range(n):
        th = 2 * math.pi * (i + 0.5) / n
        x, y, z, hh = c[0] + R * math.cos(th), c[1] + R * math.sin(th), float(mid(th)), float(half(th))
        if kind == "sand":                                        # grains off the edges, above and below in turn
            v.box((x, y, z + (1 if i % 2 else -1) * (hh + 0.8 * q)), 0.8 * q, key)
        elif kind == "water":                                     # a round drop over each crest
            v.ell((x, y, z + hh + 1.4 * w), 1.4 * w, key)
        else:                                                     # a bead threaded on the ring
            v.ell((x, y, z), (w + 1.2 * q, w + 1.2 * q, hh + 1.2 * q), key)
    turns(p, name)


def _star_field(Wn, Hn, cell, fill, rng):
    """rows for Sculpt.stamp: in every cell x cell block of a Wn x Hn bitmap, with the chance `fill`, one star at a
    random place: a 2 x 2 dot or (one in four) the 3 x 3 plus DOT. A block's last row and column stay empty, so stars
    never touch"""
    grid = [["."] * Wn for _ in range(Hn)]
    for r0 in range(0, Hn, cell):
        for c0 in range(0, Wn, cell):
            pat = DOT if rng.random() < 0.25 else ["GG", "GG"]
            dr, dc, lit = rng.randrange(cell - len(pat)), rng.randrange(cell - len(pat)), rng.random() < fill
            for i, row in enumerate(pat):
                for j, ch in enumerate(row):
                    if lit and ch == "G" and r0 + dr + i < Hn and c0 + dc + j < Wn:
                        grid[r0 + dr + i][c0 + dc + j] = "G"
    return ["".join(r) for r in grid]


def space_window(p, part, shape=None, only=None, side=("front", "back"), rim=None, cell=5, fill=0.85, seed=7):
    """The Cosmic mark, first half: a window to space set into a part that is already sculpted (a wing skin, a leaf,
    a patch of the back).

        space_window(p, "WingL", only="mem", rim=(160, 255, 110))                    # a whole wing skin
        space_window(p, "Body", s_ell((0, 0.3, 1.5), (0.4, 0.5, 0.3)), side="top", rim=(255, 246, 190))    # a back patch

    part = the part's name (or its sculpt). The window is every cell of it inside `shape` (a sculpt shape in the
    current frame: s_box, s_ell, s_fn...; None = the whole part) that has one of the palette keys `only` (a key or a
    list; None = any): give at least one of the two. Those cells turn flat dark space (no shading, no studs) with
    violet nebula patches, and star dots (2 x 2 cubes, a few larger) are moved from its surface to the glow piece
    <part>GlowSky: about one star in every `cell` x `cell` cubes (cell >= 4), `fill` of them lit.
    side = where the window is seen from, as in Sculpt.stamp: "front", "back", "left", "right", "top" or a tuple of
    them (a wing plate: ("front", "back"); an upright leaf along the body: ("left", "right"); the back: "top").
    rim = sRGB: the window's cubes that touch the rest of the part glow in that colour (<part>GlowRim), a thin frame
    that makes the patch read as a window; None = no frame. seed changes the star pattern; a window on the -X side
    gets the mirror image of the same window on the +X side. Returns the number of star cubes."""
    v = part if hasattr(part, "g") else sculpt(p, part)
    nm = v.part.name
    W = _cells(v, shape, only)
    idx = np.argwhere(W)
    if not len(idx):
        raise ValueError("space_window: no cells of %s in the window" % nm)
    occ = v.g > 0
    for k, rgb in (("space", SPACE), ("space2", SPACE2)):         # four equal tones: a flat hole, not a shaded patch
        p.pal.setdefault(k, [rgb] * 4)
    X, Y, Z = ((idx[:, a] + 0.5) * v.s + v._lo(a) for a in range(3))
    v.g[W] = v._k("space")
    v.g[tuple(idx[np.sin(4.3 * np.abs(X) + 3.1 * Z + seed) + np.sin(5.2 * Y - 2.3 * Z) > 0.9].T)] = v._k("space2")
    v.st[W] = False
    G = glow(p, nm, STARLIGHT, "Sky")
    had, g0 = G.g > 0, v.g.copy()
    lo, hi = idx.min(0), idx.max(0) + 1
    for k, sd in enumerate([side] if isinstance(side, str) else side):
        ha, va = {"front": (0, 2), "back": (0, 2), "left": (1, 2), "right": (1, 2), "top": (0, 1)}[sd]
        a, b = ((lo[x] + hi[x]) / 2 * v.s + v._lo(x) for x in (ha, va))
        rows = _star_field(int(hi[ha] - lo[ha]), int(hi[va] - lo[va]), cell, fill, random.Random(seed + k))
        v.stamp(rows, a, b, {"G": "A"}, G, mirror=(a < 0) if ha == 0 else (sd == "right"), side=sd, grow=1.0)
    new = (G.g > 0) & ~had
    bad = new & ~W                                                # a star that fell on the frame goes back
    bad |= _lone(new & ~bad)
    v.g[bad] = g0[bad]
    G.g[bad] = 0
    if rim:
        other, near = occ & ~W, np.zeros(v.n, bool)
        for a in range(3):
            near |= np.roll(other, 1, a) | np.roll(other, -1, a)
        bare = _bare(occ)
        edge = W & (v.g > 0) & near & (bare[0] | bare[1] | bare[2])
        edge &= ~_lone(edge)
        Rm = glow(p, nm, rim, "Rim")
        Rm.g[edge] = Rm._k("A")
        v.g[edge] = 0
    return int((new & ~bad).sum())


def planets(p, c, R, bodies, r=0.22, ang=0.0, name="Planet", parent="Body", motion="orbit"):
    """The Cosmic mark, second half: one or two small planets circling the pet.

        planets(p, (0, 0.1, 0.6), 1.05, [((160, 255, 110), (255, 240, 190)), ((255, 130, 170), None)], r=(0.26, 0.19))

    The part <name> (motion `orbit`) has its pivot at c, the point the planets circle (about the vertical axis). bodies
    = [(rgb, ring)]: one planet each, a ball in rgb with two darker belts; ring = sRGB of a thin tilted glowing ring
    round it (glow piece <name>Glow, <name>Glow2 for the second planet) or None. Planet k sits R from c at ang + 360 k /
    len(bodies) degrees (0 = +X, the pet's left; 90 = -Y, its front), at c's height; R and r (the ball's radius) are a
    number or one per planet. All planets are one part, so they keep their places on the circle. The whole circle,
    R + 1.9 r wide, must clear every other part; at ang 0 two planets add width, not length. Returns their centres."""
    v = sculpt(p, p.part(name, parent=parent, motion=motion, pivot=c))
    q, out = p.pitch, []
    for k, (rgb, ring) in enumerate(bodies):
        a = math.radians(ang + 360.0 * k / len(bodies))
        Rk, rk = (x[k] if isinstance(x, (list, tuple)) else x for x in (R, r))
        pc = (c[0] + Rk * math.cos(a), c[1] - Rk * math.sin(a), c[2])
        key = "%s%d" % (name.lower(), k)
        v.ell(pc, rk, _key(p, key, rgb))
        for dz, t in ((0.12, 0.2), (-0.5, 0.14)):                  # the belts
            v.paint(s_box((pc[0], pc[1], pc[2] + dz * rk), (2 * rk, 2 * rk, max(0.55 * q, t * rk))),
                    _key(p, key + "b", tuple(int(0.7 * x) for x in rgb)))
        if ring:
            g = glow(p, name, ring, "" if k == 0 else str(k + 1))
            with p.at(pc, (20, 0, 15)):
                g.add(s_torus((0, 0, 0), 1.65 * rk, max(0.25 * rk, 0.7 * q), 0.6 * q), "A")
            g.cut(s_ell(pc, 1.12 * rk))
        out.append(pc)
    return out


def supreme_regalia(p, c, r=0.3, gem=(255, 255, 255), parent="Head", points=5):
    """The Supreme mark, first half: a gold crown and two gold halos over it.

        top = supreme_regalia(p, (0, -0.7, 2.06), r=0.3)

    c = the middle of the crown's base: put it one cube (p.pitch) over the top of the head, on the head's middle. The
    crown is the part Crown (on `parent`, motion `float`: it bobs by about that cube): a gold band of radius r with
    `points` spikes, the first at the front, and glowing jewels in `gem` (CrownGlow). Over it two thin gold halos, the
    parts Halo (radius 1.3 r) and Halo2 (0.85 r, higher), both motion `spin` and made by halo(): add nothing to them
    afterwards. Keep ears, horns and crests out of the column of radius 1.4 r over c. Supreme bodies are pearl white or
    obsidian only (doc 2.1). Returns the height of the top of the regalia (about c[2] + r + 0.44)."""
    q = p.pitch
    hb, ph = max(2 * q, 0.42 * r), 0.55 * r
    gold = _key(p, "halo_gold", GOLD)
    C = sculpt(p, p.part("Crown", parent=parent, motion="float", pivot=c), studs="")
    G = glow(p, "Crown", gem)
    C.cyl((c[0], c[1], c[2] + hb / 2), r, hb, gold)
    for k in range(points):
        a = math.radians(90 + 360.0 * k / points)
        dx, dy = math.cos(a), -math.sin(a)
        C.box((c[0] + 0.76 * r * dx, c[1] + 0.76 * r * dy, c[2] + hb + ph / 2), (0.24 * r, 0.24 * r, ph / 2), gold,
              taper=(0.4, 0.4))
        G.ell((c[0] + 0.76 * r * dx, c[1] + 0.76 * r * dy, c[2] + hb + ph + 0.5 * q), 0.8 * q, "A")    # a jewel on the spike
        G.box((c[0] + r * dx, c[1] + r * dy, c[2] + hb / 2), (0.8 * q, 0.8 * q, 0.3 * hb), "A")        # and one in the band
    top = c[2] + hb + ph
    halo(p, (c[0], c[1], top + 0.18), r=1.3 * r, parent=parent, name="Halo", w=0.04, h=0.035)
    halo(p, (c[0], c[1], top + 0.4), r=0.85 * r, parent=parent, name="Halo2", w=0.04, h=0.035)
    return top + 0.44


def rainbow_edges(p, part, shape=None, only=None, edges=True, step=None, along=(1.0, 1.0, 1.0), n="R"):
    """The Supreme mark, second half: thin rainbow lines on the pet's edges, in the six colours of the Supreme card.

        rainbow_edges(p, "EarL")                                                    # the rim of a flat ear, fin or feather
        rainbow_edges(p, "Body", s_box((0, 0.4, 2.0), (0.3, 0.3, 0.5)))             # the corners of a sharp box on the back
        rainbow_edges(p, "Body", s_box((0, 0.2, 1.0), (2, 0.03, 1.2)), edges=False)   # a hoop line round the body

    part = the name of a part that is already sculpted (or its sculpt). Of its cells inside `shape` (a sculpt shape in
    the current frame; None = the whole part) with a palette key in `only` (None = any), the EDGE cubes move to six
    glow pieces <part>GlowR1 .. R6, one per colour (RAINBOW6): the cubes bare on two or more axes, which is the
    one-cube rim of a plate (ear, fin, feather, sail) and the corners of a block with rnd = 0. On a rounded block that
    rule takes the whole rounded corner, a wide band: there pass edges=False and draw the line yourself with a shape
    one cube thick (every surface cube inside it moves). The colour changes every `step` (default 3 cubes) along the
    direction `along`, measured with |x| so the two sides mirror; the default diagonal makes a line of any direction
    run through all six. The pet keeps its shape (the cubes only change piece). Each call adds up to six glow pieces to
    the part: use it on one to three parts. Returns the number of cubes moved."""
    v = part if hasattr(part, "g") else sculpt(p, part)
    bare = _bare(v.g > 0)
    sel = _cells(v, shape, only) & ((bare[0].astype(np.int8) + bare[1] + bare[2] >= 2) if edges else
                                    (bare[0] | bare[1] | bare[2]))
    sel &= ~_lone(sel)
    idx = np.argwhere(sel)
    if not len(idx):
        raise ValueError("rainbow_edges: no edge cells of %s in the shape" % v.part.name)
    X, Y, Z = ((idx[:, a] + 0.5) * v.s + v._lo(a) for a in range(3))
    band = np.floor((along[0] * np.abs(X) + along[1] * Y + along[2] * Z) / (step or 3 * v.s)).astype(int) % 6
    for k, rgb in enumerate(RAINBOW6):
        if (band == k).any():
            G = glow(p, v.part.name, rgb, "%s%d" % (n, k + 1))
            G.g[tuple(idx[band == k].T)] = G._k("A")
    v.g[sel] = 0
    return len(idx)
