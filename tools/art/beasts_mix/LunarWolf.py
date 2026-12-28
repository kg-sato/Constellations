"""LunarWolf in the MIX look: greaves of a king round the square forelegs, a broken iron shackle with round links on two legs"""
import _fine as X

PUPIL, FIERCE, EYE = "slit", 1.0, 1.25


def before(b):
    for tag in ("ShinFL", "ShinFR", "ShinHR"):
        X.drop(b, tag, lambda mid, col: mid[2] > .62)
    for tag in ("LegFL", "LegFR", "LegHL", "LegHR"):        # the signs in the fur come back as one raised moon each
        X.drop(b, tag, lambda mid, col: True)


def dress(b, M):
    from beasts import _moon
    for tag, y, z in (("LegFL", -1.24, 2.30), ("LegFR", -1.0, 2.30), ("LegHL", 1.45, 2.75), ("LegHR", 1.32, 2.75)):
        s = 1 if tag[-1] == "L" else -1
        p = M[tag].face((.9 * s, y, z), (s, 0, 0))
        for r, w, t, col in ((.34, .125, .05, (255, 214, 110)), (.33, .085, .09, (150, 96, 255))):
            b.solid(tag, [_moon.crescent(p + (.02 * s, 0, 0), (s, 0, 0), r, w, t, 250, 0, 10)], col)
    for tag in ("ShinFL", "ShinFR"):
        lo, hi = M[tag].box(1.10, 1.56)
        b.put(tag, X.cuff((lo[0], lo[1], 1.06), (hi[0], hi[1], 1.58), "night", "gold", .08, .05, buckle=False), studs=False)
        set_, stone = X.jewel(((lo[0] + hi[0]) / 2, lo[1] - .10, 1.32), (0, -1, 0), .15, (150, 120, 255), "gold", 8, long=1.25)
        b.put(tag, set_, stone, studs=False)
    for tag, z, s in (("ShinFL", .86, 1), ("ShinHR", 1.14, -1)):
        lo, hi = M[tag].box(z - .08, z + .08)
        b.put(tag, X.cuff((lo[0], lo[1], z - .13), (hi[0], hi[1], z + .13), "iron", "iron", .09, .035, stitches=False, buckle=False), studs=False)
        x, y = hi[0] + .12 if s > 0 else lo[0] - .12, (lo[1] + hi[1]) / 2
        b.put(tag, X.chain([(x, y, z), (x + .16 * s, y, z - .22), (x + .20 * s, y - .05, z - .52), (x + .16 * s, y + .06, z - .80)], .30, .20, .042, "iron", (1, 0, 0)), studs=False)
