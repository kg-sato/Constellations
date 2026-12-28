"""HoverBot in the MIX look: a machine out of blocks. Helmet, shoulders and forearms are stacked plates with broken edges and seams, two camera lenses with shutter blades look out of the
visor, the sleeves of the cannons are turned and grooved"""
import numpy as np

import _fine as X
import beast_facets as F

A = np.array
WHITE, GREY, DARK = (222, 230, 248), (166, 174, 212), (46, 42, 70)
VIOLET, LIGHT = ((62, 28, 140), (120, 66, 220), (190, 140, 255)), (60, 255, 140)
P, K = A((0, -.86, 6.66)), 1.28
ARMS = {"L": ((2.62, .30, 4.92), (-6, 0, -4)), "R": ((-2.62, .42, 4.72), (34, 0, 3))}


def block(lo, hi, cut, c=WHITE):
    """a block with broken edges, lighter on top"""
    lo, hi, c = A(lo, float), A(hi, float), A(c, float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    m, h = (lo + hi) / 2, (hi - lo) / 2
    row = lambda e, g: X.square(m + (0, 0, e), A((1.0, 0, 0)), A((0, 1.0, 0)), h[0] - g, h[1] - g, cut * 1.4)    # noqa: E731
    return X.rings([row(-h[2], cut), row(-h[2] + cut, 0), row(h[2] - cut, 0), row(h[2], cut)], [X.lighter(c, -.20), c, X.lighter(c, .35)])


def lenses(b, *a):
    """stands in for the eyes of an animal: a camera lens in each half of the visor, with a ring, six shutter blades, a deep pupil and points of light. It slides to look like every eye"""
    for s, tag in ((1, "L"), (-1, "R")):
        n = X.unit((.40 * s, -.92, .02))
        c = P + A((.345 * s, -.665, .165)) * K + n * .02
        r = X.unit(np.cross((0, 0, 1.0), n))
        u = np.cross(n, r)
        eye = "Eye" + tag
        b.part(eye, "Head", "face", None, tuple(c))
        b.part(eye + "Glow", eye, "glow", None, tuple(c), LIGHT)
        ro = lambda k, z, m=12: X.ring_of(m, c + n * z, r, u, k)                                                 # noqa: E731, B023
        d, m_, l = X.tones(((22, 20, 38), (70, 64, 104), (150, 146, 196)))
        b.put(eye, X.rings([ro(.17, -.05), ro(.265, -.05), ro(.265, .06), ro(.235, .11), ro(.19, .10), ro(.17, .04)], [d, m_, l, m_, d, d], loop=True), studs=False)
        b.put(eye, X.rings([ro(.18, -.04), ro(.18, .0)], [(10, 14, 26)]), studs=False)
        for i in range(6):                                  # the shutter
            t = np.pi / 3 * i
            v = lambda q, w: c + (r * np.cos(t + w) + u * np.sin(t + w)) * q                                     # noqa: E731, B023
            b.put(eye, X.rings([[v(.178, -.5) + n * z, v(.178, .42) + n * z, v(.105, .50) + n * z] for z in (.03, .062)], [((44, 40, 72), (60, 56, 92))[i % 2]]), studs=False)
        b.put(eye + "Glow", X.rings([ro(.115, -.01, 8), ro(.115, .035, 8), ro(.09, .05, 8)], [LIGHT]), studs=False)
        b.put(eye, X.rings([ro(.05, .03, 6), ro(.045, .062, 6)], [(8, 26, 30)]), studs=False)
        b.put(eye, X.rings([X.ring_of(6, c + r * .06 + u * .07 + n * z, r, u, .026) for z in (.04, .085)], [X.WHITE]), studs=False)
    return []


def before(b):
    X.eyes = lenses
    for part in ("Head", "ArmL", "ArmR", "ForeL", "ForeR", "Ring"):     # the cast shells: they come back as blocks, the blades of the ring as they were
        p = b.pet.parts[part]
        shell = [(A([tuple(p.verts[i]) for i in f]), c) for f, c, u in zip(p.faces, p.cols, p.uvs) if u]
        keep = [i for i, u in enumerate(p.uvs) if not u]
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [getattr(p, k)[i] for i in keep])
        p.sign = [False] * len(p.faces)
        if part == "Head":
            X.drop(b, "BodyGlow", lambda mid, col: .5 < abs(mid[0]) < 1.4 and mid[1] < -.6 and 4.7 < mid[2] < 5.5)          # bars of light that the cubes would swallow
        if part == "Ring":
            b.put(part, F.Skin([q for q, _ in shell], [c for _, c in shell]), studs=False)


def dress(b, M):
    h = lambda lo, hi, cut=.05, c=WHITE: block(A(lo) * K + P, A(hi) * K + P, cut, c)                              # noqa: E731
    b.put("Head", h((-.60, -.52, .50), (.60, .60, .72)), h((-.44, -.36, .70), (.44, .46, .86)), h((-.13, -.82, .20), (.13, -.50, .60), .04),
          h((-.48, .42, -.42), (.48, .66, .54)), h((-.10, -.30, .80), (.10, .56, .96), .04, VIOLET[1]), studs=False)
    for s in (1, -1):
        b.put("Head", h((.44 * s, -.68, -.58), (.74 * s, .36, .10)), h((.70 * s, -.34, -.42), (.84 * s, .24, .02), .04, GREY), h((.40 * s, -.76, -.60), (.60 * s, -.52, -.24), .04), studs=False)
        o = X.unit((.36 * s, -.93, 0))                      # a heavy brow that cuts off the upper part of the lens
        e = X.unit(np.cross((.60 * s, .26, .30), o)) * -s
        b.put("Head", X.beam(A((.03 * s, -.85, .305)) * K + P, A((.72 * s, -.58, .565)) * K + P, o, e, .15, .34, WHITE), X.beam(A((.04 * s, -.88, .185)) * K + P, A((.66 * s, -.63, .43)) * K + P, o, e, .12, .07, VIOLET[1]), studs=False)
        for i in range(3):
            q = M["Body"].face((.80 * s, 0, 5.24 - .17 * i), (0, -1, 0))
            b.put("BodyGlow", X.beam(q + (-.02 * s, 0, 0), q + (s * (.40 - .07 * i), 0, 0), (0, -1, 0), (0, 0, 1), .06, .09, LIGHT), studs=False)
        b.put("Head", X.stud(A((.84 * s, -.05, -.20)) * K + P, (s, 0, 0), .20, VIOLET, 8, .4), studs=False)
        for z in (-.34, -.20, -.06):                        # seams in the cheek
            b.put("Head", X.beam(A((.75 * s, -.62, z)) * K + P, A((.75 * s, -.40, z)) * K + P, (s, 0, 0), (0, 0, 1), .03, .05, DARK), studs=False)
    for s, tag in ((1, "L"), (-1, "R")):
        g = lambda lo, hi, cut=.08, c=WHITE: block(A(lo) * (s, 1, 1), A(hi) * (s, 1, 1), cut, c)                 # noqa: E731, B023
        b.put("Arm" + tag, g((1.55, -.90, 5.62), (3.08, .82, 6.34)), g((1.70, -.70, 6.30), (2.94, .64, 6.56)), g((3.02, -.58, 5.44), (3.28, .54, 6.12), .07, GREY), g((1.90, -.98, 5.66), (2.34, -.84, 6.28), .04, GREY), studs=False)
        for x in (1.72, 2.52, 2.92):
            b.put("Arm" + tag, X.stud((x * s, -.90, 5.78), (0, -1, 0), .06, "iron"), studs=False)
        b.put("Arm" + tag, X.beam((1.62 * s, -.91, 5.94), (1.86 * s, -.91, 5.94), (0, -1, 0), (0, 0, 1), .03, .05, DARK), X.beam((2.40 * s, .83, 5.70), (2.40 * s, .83, 6.26), (0, 1, 0), (1, 0, 0), .03, .06, DARK),
              X.beam((1.66 * s, .83, 5.98), (3.0 * s, .83, 5.98), (0, 1, 0), (0, 0, 1), .035, .06, DARK), studs=False)
        e, rot = ARMS[tag]
        R = F.turn(rot)
        put = lambda *k: b.put("Fore" + tag, *[F.Skin([(np.asarray(q) * 1.24 @ R.T + A(e)).view(X.Kept) for q in w.q], w.c) for w in k], studs=False)       # noqa: E731, B023
        put(block((-.62, -.92, -.44), (.62, .44, .42), .06), block((-.44, -1.02, .38), (.44, .34, .56), .05, GREY), block((-.46, -1.04, -.60), (.46, .24, -.40), .05, GREY), block((-.52, .40, -.34), (.52, .58, .32), .05, GREY))
        d, m, l = X.tones(((132, 138, 184), WHITE, (255, 255, 255)))
        put(X.rings(*X.turned((0, -1.66, 0), (0, 1, 0), [(-.36, .42), (-.36, .54), (-.29, .64), (-.10, .64), (-.07, .57), (.07, .57), (.10, .64), (.29, .64), (.36, .54), (.36, .42)], [d, l, m, d, A(DARK, float), d, m, l, d, d], 8), loop=True))
        for sx in (1, -1):
            for y in (-.80, .30):
                put(X.stud((.62 * sx, y, -.30), (sx, 0, 0), .06, "iron"))
