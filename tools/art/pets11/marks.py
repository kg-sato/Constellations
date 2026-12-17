"""marks (Day 17): the rarity marks of the top rarities, shared by the species files in tools/art/pets11/.

docs/DAY17_SECTIONS_PETS_DESIGN.md 2.1: a rarity is read from the model by one fixed mark on top of its animal.

    Sacred     halo()                          one thin gold halo over the head (section 9: style="holo", a hologram ring)
    Divine     halo() + light_wings()          the halo, and wings of light (fins or a collar: other tips, same call)
    Celestial  constellation() + orbit_star()  star dots joined by lines on the body, and one star orbiting the pet

    from marks import halo, light_wings, constellation, orbit_star

Each helper builds whole parts under the names and motions the game already animates: PetVisualController turns a
`spin` or `orbit` part about its pivot's vertical axis (1.4 rad/s) and flutters a `flap` part; PetStyles' ROLE gives a
part named Halo the style's spin accent (h.spin) and WingL / WingR its wing accent (h.wingR). Colours are sRGB triples;
a palette key the pet lacks is added to it. Units and axes are chunk.py's: design units, front = -Y, up = +Z, +X = the
pet's left. First used by section 9 (CircuitCobra, PhotonMantis, BeamCow); waves 2 and 3 reuse them for 21 more pets.
"""
import math
import os
import sys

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
