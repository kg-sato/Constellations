"""DaybreakSunfish of plates (docs/VOXEL_LOOK.md, 8h): one tall round disc. Its front third is the face of the sun, gold, in a ring of broad rays; behind it three great plates, coral, violet, blue, with light in the
grooves between them; two tall fins and a rudder of the blue of the night.    python tools/art/beasts_plates/DaybreakSunfish.py"""
import numpy as np
from _plates import A, AHEAD, Pet, frame, inner

VIEW, HEAD = 66, ((0, -1.9, 4.0), 2.1)
POSES = {"swim": {"Body": (0, 0, 8), "Tail": (0, 0, -20), "FinT": (0, 14, 0), "FinB": (0, 14, 0), "FinL": (0, -20, 0), "FinR": (0, 20, 0), "Head": (0, 0, -8)},
         "attack": {"Body": (-5, 0, -7), "Head": (-8, 0, -4), "Jaw": (22, 0, 0), "FinT": (0, 12, 0), "FinB": (0, -12, 0), "Tail": (0, 0, 24)}}
TONES = dict(sun=(255, 186, 38), gold=(244, 146, 26), face=(255, 150, 32), ember=(238, 92, 34), brow=(208, 66, 24), deep=(40, 22, 74), coral=(240, 78, 62), violet=(142, 84, 214), blue=(44, 92, 226), night=(38, 54, 190),
             sky=(66, 150, 250), beak=(255, 236, 200), cloud=(246, 248, 255))
LIGHT = (255, 238, 160)
MIDDLE, LONG, HIGH = -.42, 2.38, 2.25                       # the disc: its middle, half its length, half its height


def build():
    p = Pet("DaybreakSunfish", TONES, .11)
    m = p.mid
    p.fade["face"] = "ember", (0, 0, 4.3), (0, 0, 2.4)
    rim = lambda y: HIGH * (1 - (abs(y - MIDDLE) / LONG) ** 2.2) ** .5                                          # noqa: E731    half its height at a place
    thick = lambda y: .46 + .54 * (1 - (abs(y - MIDDLE) / LONG) ** 2) ** .5                                     # noqa: E731
    cut = (1.72, .86, -.14, -1.09)                          # where its plates end
    for i, (a, z, tone) in enumerate(zip(cut, cut[1:], ("blue", "violet", "coral"))):
        st = lambda y: (A(m, y, 4.0), AHEAD, thick(y), rim(y))                                                  # noqa: E731
        p.ring("Body", st(a), st(z), tone, h=.20, rc=.70, edge=None, core=("BodyGlow", LIGHT) if i else "deep", gap=1 if i else 0, dull=.80, shine=.10,
               by=[(u, thick(a + (z - a) * u), rim(a + (z - a) * u)) for u in (.33, .67)])
    # two tall fins with two broad stripes, the rudder with one that runs like the plates; small plain fins at its sides
    for t, s in (("T", 1), ("B", -1)):
        line = A([(-.3, 1.0), (.9, .85), (1.75, .25), (2.3, -.5), (2.62, -1.3), (2.0, -1.3), (.9, -1.05), (-.3, -1.0)])
        p.fin("Fin" + t, p.hinge["Fin" + t], frame((0, -1, 0), (0, 0, s)), line, inner(line, .90, (.4, -.1)), [((.3, .42), (2.05, -.72), .19, .19, ("Fin%sGlow" % t, LIGHT)), ((.3, -.50), (1.60, -1.0), .17, .12, "sky")],
              rim="gold", tone="night", h=.125)
    line = A([(-.3, 1.75), (.55, 1.75), (1.15, 1.25), (1.45, .55), (1.45, -.55), (1.15, -1.25), (.55, -1.75), (-.3, -1.75)])
    p.fin("Tail", p.hinge["Tail"], frame((0, 0, 1), (0, 1, 0)), line, inner(line, .88, (-.3, 0)), [((.95, -.85), (.95, .85), .15, .15, ("TailGlow", LIGHT))], rim="gold", tone="night", h=.115)
    for s, t in ((1, "L"), (-1, "R")):
        line = A([(0, .42), (.9, .62), (1.40, .45), (1.25, -.25), (.75, -.55), (0, -.42)])
        p.fin("Fin" + t, p.hinge["Fin" + t] + (s * .30, .1, -.25), frame((0, -.3, 1), (s * .72, .70, 0)), line, inner(line, .82, (.2, 0)), rim="gold", tone="sky", h=.105)
    # the sun: nine broad rays round the face, all alike, laid back over the disc
    for s, f in [(0, 90)] + [(s, f) for s in (1, -1) for f in (50, 10, -30, -70)]:
        c, u = np.cos(np.radians(f)), np.sin(np.radians(f))
        y = -1.36
        o = A(m + s * thick(y) * (1 - .30 * abs(u)), y, 4.0 + u * rim(y) * .90)
        p.blade("Rays", ((4, 2), (3, 2), (2, 2), (1, 2)), o, frame((s * .42, c + .12, u), (s, -.4 * bool(s), 0) if s else (1, 0, 0)), .135, ("sun", "sun*1.08"))
    # the face: the front third of the disc, in three steps
    b = p.block("Head", (m, -1.2, 4.0), None, .1)
    for y0, y1, x, low, high in ((-.6, .1, .90, -1.3, 1.4), (-.6, .1, .70, -1.7, 1.8), (-.5, .1, .50, -2.0, 2.1), (-1.0, -.4, .80, -1.0, 1.0), (-1.0, -.4, .60, -1.4, 1.5), (-1.3, -.8, .60, -.5, 1.1),
                                (-1.6, -1.1, .50, -.5, .7), (-1.9, -1.4, .40, -.5, .4), (-2.1, -1.8, .30, -.5, .2)):
        b.box((-x, x), (y0, y1), (low, high), 0, "face")
    b.box((.2, .5), (-1.75, -1.6), (.1, .3), 0, cut=True, both=True).box((-.5, .5), (-1.5, -.4), (-.8, -.5), 0, "deep").paint((-9, 9), (-9, -1.5), (-.5, -.4), "beak")
    p.block("HeadFace", (m, -3.235, 3.54), None, .08).box((-.24, .24), (-.08, .3), (-.24, .0), 0, "beak*.93")
    p.eye(b, (m + .84, -1.90, 4.42), (1, -.62, .05), .92, (239, 192, 47))
    j = p.block("Jaw", p.hinge["Jaw"], None, .1)
    j.box((-.62, .62), (-.35, .3), (-1.1, -.3), .16, "face").box((-.46, .46), (-.72, 0), (-.9, -.3), .1, "face").box((-.34, .34), (-1.1, -.5), (-.7, -.3), .1, "face").paint((-9, 9), (-9, -.7), (-.4, -.25), "beak")
    p.speck("HeadGlow")
    for x, y, z, k in ((2.35, .5, 5.2, 1.0), (-2.2, -.7, 2.7, .85), (-1.9, 1.3, 5.6, .7)):                         # three clouds of the morning
        p.block("Clouds", (x, y, z), None, .12).box((-.48 * k, .48 * k), (-.36 * k, .36 * k), (-.24, .12), 0, "cloud").box((-.24 * k, .24 * k), (-.24 * k, .24 * k), (.1, .36), 0, "cloud").box((-.72 * k, .24), (-.24 * k, .24 * k), (-.24, 0), 0, "cloud")
    return p


if __name__ == "__main__":
    build().save()
