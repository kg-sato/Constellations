"""motif_wings_c (2026-12-23, the owner of tiers 8 to 11: "They dont look the best, either change the theme or remake it"): four new wings, each one
full surface with its own outline, light against dark. Learned from the best-selling wings of the catalogue (scratch sheets) and from
References/B_Hub_Wings_Props/REF-038, 041, 046, 049.

blender.exe -b --factory-startup -P tools/art/motif_wings_c.py -- [Id ...] [norender] [quick] [draft]

T8 Frost Phoenix: long plumes that curl up at the end, violet at the root and mint at the tip, a drop of light in each. T9 Cyber Mecha: a dark steel arm,
a reactor at the wrist, broad panes of green energy each behind a steel spine. T10 Void Raven: jagged black feathers that glow at the root,
amethyst along the arm, splinters coming off. T11 Olympian: three rows of white feathers under gold armour, a cyan stone at the wrist.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motif_wings_b import *  # noqa: E402,F403
from motif_wings_b import ww, along, blade, slab_, crystal, bent, lifted, knob, cups, back, line, BOTH, BAR, HEX6, OCT  # noqa: E402

NEW = dict(Top=((0.4, 0.12), (2.3, 2.2)), Bottom=((0.45, -0.75), (1.6, -1.4)))


def fan(rows):
    """rows = [(root, tip, half width)], from the leading edge down"""
    return list(enumerate(rows))


# T8 ------------------------------------------------------------------------------------------------------------------------------------
PIVOT["SaturnWings"] = dict(NEW)
TEAL = [(0.0, ((58, 26, 146), (118, 78, 236))), (0.3, ((26, 86, 190), (66, 158, 255))), (0.62, ((0, 164, 200), (60, 232, 242))), (1.0, ((132, 240, 228), (226, 255, 250)))]
LILAC = [(0.0, ((78, 28, 156), (150, 84, 244))), (0.5, ((142, 66, 218), (216, 142, 255))), (1.0, ((226, 146, 244), (255, 230, 255)))]
FROST = ((124, 146, 226), (246, 252, 255))
RIME = [(0.0, FROST), (0.5, ((104, 160, 250), (238, 252, 255))), (1.0, ((70, 214, 240), (220, 255, 252)))]
FLAME = [(0.0, 0.34, 0.34, 0.8, 0.08), (0.24, 0.62, 0.68, 1.0, 0.1), (0.6, 1.0, 1.0, 0.95, 0.1), (0.8, 0.76, 0.8, 0.76, 0.09), (0.91, 0.42, 0.46, 0.5, 0.07), (1.0, 0.03, 0.02, 0.12, 0.03)]
DROP = [(0, 1.55), (0.84, 0.1), (0.56, -0.8), (-0.56, -0.8), (-0.84, 0.1)]


def swoop(a, b, sag=0.2, late=0.82):
    """from a to b, hanging to the right of the way and coming up at the end"""
    a, b = v3(a), v3(b)
    u = b - a
    n = Vector((u.y, -u.x, 0)) * sag
    return bez(a, a + u * 0.36 + n * 0.75, a + u * late + n * 1.35, b, 16)


@ww.tier("SaturnWings", tint=(44, 30, 130), one=True, glow={k: (96, 214, 232) for k in BOTH}, extras=back(FROST, OCT, ((70, 30, 150), (160, 100, 255))))
def phoenix(W):
    (S, J), top = PIVOT["SaturnWings"][W.layer], W.layer == "Top"

    def plume(seg, a, b, w, d, hue=TEAL, sag=0.2, late=0.82, h=0.26, eye=0.0, d1=None):
        path = [v3(p) for p in lifted(swoop(a, b, sag, late), d, d1)]
        blade(W, seg, path, [(t, w * l, w * r, h * z, e) for t, l, r, z, e in FLAME], lambda t, s: along(hue, t + 0.05 * s), 0.78)
        if eye:                                     # a drop of light in a dark bezel, right through the plume
            t = 0.6
            c, u = at(path, t), (at(path, t + 0.04) - at(path, t - 0.04)).normalized()
            n = Vector((-u.y, u.x, 0))
            ring = lambda k, z: [c + (n * x + u * y) * eye * k + Vector((0, 0, z)) for x, y in DROP]             # noqa: E731
            loft(W, seg, [ring(1.5, -h - 0.02), ring(1.5, h + 0.02)], ((44, 22, 130), (100, 64, 220)), ramp=True)
            loft(W, seg, [ring(0.96, -h - 0.07), ring(0.96, h + 0.07)], WHITE, cls=True)
    if top:
        for k, (a, b, w) in fan([((3.3, 3.6), (6.6, 8.9), 0.68), ((3.1, 3.2), (8.6, 7.4), 0.78), ((3.0, 2.9), (9.6, 5.2), 0.84), ((2.8, 2.5), (9.2, 2.9), 0.84), ((2.6, 2.1), (7.9, 0.9), 0.78)]):
            plume("Outer", a, b, w, 0.1 - 0.05 * k, eye=0.29)
        for k, (a, b, w) in fan([((1.85, 1.75), (6.1, -0.5), 0.74), ((1.28, 1.2), (4.3, -1.6), 0.68), ((0.8, 0.66), (3.0, -1.9), 0.54)]):
            plume("Inner", a, b, w, 0.0 - 0.05 * k, h=0.24)
        for k, (a, b, w) in fan([((2.9, 3.0), (6.2, 5.9), 0.5), ((2.7, 2.7), (6.5, 4.4), 0.52), ((2.5, 2.3), (6.0, 2.9), 0.5), ((2.4, 2.1), (4.9, 1.5), 0.44)]):
            plume("Outer", a, b, w, 0.4 - 0.03 * k, LILAC, h=0.18)
        W.tube("Inner", bez((*S, 0.2), (0.7, 1.1, 0.22), (1.4, 1.8, 0.24), (*J, 0.2), 6), lambda t: 0.32 + 0.08 * t, FROST, 0.3, BAR, sm=False, ramp=True)
        plume("Outer", (2.0, 1.9), (5.3, 7.5), 0.46, 0.5, RIME, sag=0.1, h=0.3, d1=0.3)                          # the leading edge
        knob(W, "Inner", S, 0.38, FROST, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.1), (0.6, 0.06), (0.6, 0.72), (0.46, 0.86)], FROST, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.84), 0.38, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    else:
        for k, (a, b, w) in fan([((2.1, -1.2), (6.3, -1.7), 0.6), ((1.9, -1.5), (5.5, -3.8), 0.64), ((1.7, -1.7), (3.6, -4.8), 0.58)]):
            plume("Outer", a, b, w, 0.12 - 0.05 * k, h=0.22, eye=0.22)
        for k, (a, b, w) in fan([((1.8, -1.3), (4.2, -1.8), 0.36), ((1.7, -1.5), (3.6, -2.9), 0.36)]):
            plume("Outer", a, b, w, 0.36 - 0.03 * k, LILAC, h=0.16)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.26, FROST, 0.24, BAR, sm=False, ramp=True)
        knob(W, "Inner", S, 0.33, FROST, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.06), (0.46, 0.06), (0.46, 0.56), (0.34, 0.68)], FROST, 8, sm=False, ramp=True)


# T9 ------------------------------------------------------------------------------------------------------------------------------------
PIVOT["CyberWings"] = dict(NEW)
STEEL = ((28, 20, 66), (112, 96, 196))
PLATE = ((78, 58, 150), (190, 172, 255))
ENERGY = [(0.0, (12, 70, 122)), (0.26, (4, 110, 122)), (0.56, (6, 148, 100)), (1.0, (24, 182, 90))]
ww.LOOKS["GlassDeep"] = dict(ww.LOOKS["Glass"], transparency=0.1)            # these panes stand before the hub's light sky: at Astral's 0.3 they were gone


@ww.tier("CyberWings", tint=(34, 20, 84), one=True, glow={k: (64, 220, 104) for k in BOTH} | {"GlassDeep": WHITE}, extras=back(STEEL, HEX6, PLATE, 6))
def mecha(W):
    (S, J), top = PIVOT["CyberWings"][W.layer], W.layer == "Top"

    def energy(seg, a, b, w, d, th=0.1, lit=True, w0=0.3):
        """a pane of energy under a steel blade, both cut off at one slant"""
        a, b = v3(a), v3(b)
        L = (b - a).length
        u = (b - a) / L
        n = Vector((u.y, -u.x, 0))
        P = lambda s, q: tuple((a + u * s * L + n * q)[:2])                                                        # noqa: E731
        tone = lambda x, z: along(ENERGY, (Vector((x - a.x, z - a.y, 0)).dot(u)) / L)                              # noqa: E731
        W.plate(seg, [P(s, q) for s, q in ((0.08, 0.1), (0.34, 0.1), (0.62, 0.1), (0.97, 0.1), (0.76, w), (0.5, w), (0.28, w * 0.86), (0.1, w * 0.42))], d - th, d + th, tone, 0.0, cls="GlassDeep")
        if lit:
            W.tube(seg, [(*P(0.965, 0.13), d), (*P(0.76, w), d), (*P(0.28, w * 0.86), d)], 0.034, WHITE, th + 0.03, BOX, sm=False, cls=True)
            W.tube(seg, [(*P(0.4, w * 0.46), d), (*P(0.8, w * 0.46), d)], 0.026, WHITE, th + 0.03, BOX, sm=False, cls=True)
        W.plate(seg, [P(s, q) for s, q in ((-0.03, -w0 * 0.7), (0.24, -w0), (0.8, -w0 * 0.62), (1.05, -0.04), (0.98, 0.16), (0.0, 0.2))], d - 0.2, d + 0.2,
                lambda x, z: mixc(*STEEL, 0.35 + 0.55 * ((x - a.x) * u.x + (z - a.y) * u.y) / L), 0.12)

    def shell(seg, pts, d0, d1, c=0.5):
        """one plate of the armour on the arm, bevelled"""
        W.plate(seg, pts, d0, d1, lambda x, z: mixc(*PLATE, c), 0.12)
    if top:
        for k, (a, b, w) in fan([((2.8, 3.0), (7.2, 9.0), 2.0), ((2.9, 2.6), (9.5, 6.3), 2.1), ((2.8, 2.1), (9.7, 3.1), 2.0), ((2.5, 1.7), (8.3, 0.3), 1.8)]):
            energy("Outer", a, b, w, 0.12 - 0.09 * k)
        for k, (a, b, w) in fan([((1.55, 1.45), (5.0, -1.7), 1.5), ((0.95, 0.85), (3.3, -2.5), 0.95)]):
            energy("Inner", a, b, w, -0.08 - 0.09 * k, lit=False, w0=0.26)
        W.tube("Inner", [(*S, 0.2), (0.95, 1.15, 0.22), (1.5, 1.7, 0.24), (*J, 0.2)], lambda t: 0.36 + 0.08 * t, STEEL, 0.32, SOFT, sm=False, ramp=True)
        shell("Inner", [(0.55, 0.95), (0.95, 0.6), (1.75, 1.35), (1.65, 2.05), (1.15, 1.85)], 0.3, 0.68, 0.8)
        shell("Outer", [(1.9, 2.9), (2.7, 2.2), (4.3, 3.5), (5.3, 5.6), (3.5, 4.6)], 0.3, 0.66, 0.75)                    # the hand: a shield over the roots
        shell("Outer", [(2.5, 1.9), (3.2, 2.5), (5.0, 2.6), (4.1, 1.4)], 0.26, 0.56, 0.45)
        knob(W, "Inner", S, 0.42, STEEL, 8)
        lathe(W, "Outer", (*J, 0), [(0.5, -0.2), (0.84, 0.0), (0.84, 0.78), (0.7, 0.96), (0.5, 0.96), (0.46, 0.84)], STEEL, 8, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.45, 0.74), (0.45, 0.9), (0.26, 1.02)], WHITE, 8, sm=False, cls=True)
    else:
        for k, (a, b, w) in fan([((2.1, -1.1), (6.7, -1.0), 1.5), ((1.9, -1.6), (5.3, -4.0), 1.4)]):
            energy("Outer", a, b, w, 0.12 - 0.09 * k, 0.09, w0=0.26)
        W.tube("Inner", [(*S, 0.2), (0.9, -0.95, 0.2), (*J, 0.2)], 0.29, STEEL, 0.26, SOFT, sm=False, ramp=True)
        shell("Outer", [(1.6, -0.95), (2.0, -1.9), (3.1, -2.1), (3.9, -1.35), (2.7, -0.75)], 0.28, 0.54, 0.7)
        knob(W, "Inner", S, 0.34, STEEL, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.12), (0.56, 0.02), (0.56, 0.62), (0.46, 0.76), (0.34, 0.76), (0.31, 0.68)], STEEL, 8, sm=False, ramp=True)
        lathe(W, "Outer", (*J, 0), [(0.3, 0.58), (0.3, 0.72), (0.18, 0.8)], WHITE, 8, sm=False, cls=True)


# T10 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["HorizonWings"] = dict(NEW)
VOID = [(0.0, ((160, 22, 176), (255, 104, 246))), (0.2, ((92, 18, 138), (186, 66, 240))), (0.46, ((28, 14, 64), (80, 50, 156))), (0.8, ((14, 9, 34), (48, 34, 102))), (1.0, ((52, 24, 116), (142, 98, 246)))]
DUSK_ = [(0.0, ((150, 22, 172), (255, 120, 250))), (0.4, ((62, 26, 126), (142, 82, 232))), (1.0, ((86, 44, 166), (190, 138, 255)))]
NIGHT = ((16, 11, 38), (78, 60, 144))
AMETHYST = [(0.0, ((78, 22, 140), (160, 76, 238))), (1.0, ((220, 96, 244), (255, 204, 255)))]


@ww.tier("HorizonWings", tint=(26, 12, 64), one=True, floats=True, glow={k: (226, 84, 232) for k in BOTH}, extras=back(NIGHT, OCT, ((120, 30, 160), (240, 110, 255))))
def raven(W):
    (S, J), top = PIVOT["HorizonWings"][W.layer], W.layer == "Top"

    def quillk(seg, a, b, w, d, notch=(), h=0.26, sag=0.07, hue=VOID):
        """a black feather with a barb where its lower edge breaks: notch = shares of the way"""
        prof, cut_ = [(0.0, 0.5, 0.5), (0.22, 0.86, 0.86)], 1.0
        for t in notch:
            prof += [(t, 1.0 - 0.3 * max(0, t - 0.5), 1.04 * cut_), (t + 0.035, 0.99 - 0.3 * max(0, t - 0.5), 0.66 * cut_)]
            cut_ *= 0.94
        prof += [(0.86, 0.68, 0.56), (1.0, 0.04, 0.0)]
        blade(W, seg, lifted(bent(a, b, sag), d), [(t, w * l, w * r, h * min(1, 1.9 * (1.02 - t)), 0.1 if t < 0.8 else 0.07 if t < 1 else 0.03) for t, l, r in prof], lambda t, s: along(hue, t), 0.64)

    def spike(seg, a, b, w, d, h=0.2):
        crystal(W, seg, lifted([v3(a), v3(a).lerp(v3(b), 0.5), v3(b)], d), [(0.0, w * 0.7, h * 0.8), (0.55, w, h), (1.0, 0.02, 0.02)], lambda t: along(AMETHYST, t))

    def splinter(seg, c, r, turn, d):
        u = Vector((cos(rad(turn)), sin(rad(turn)), 0))
        c = Vector((*c, d))
        crystal(W, seg, [c - u * r, c, c + u * r * 1.2], [(0.0, 0.02, 0.02), (0.45, r * 0.42, r * 0.3), (1.0, 0.02, 0.02)], lambda t: along(AMETHYST, 0.3 + 0.7 * t))
    if top:
        for k, (a, b, w, n) in enumerate((((3.6, 3.8), (7.2, 8.8), 0.76, (0.62,)), ((3.4, 3.4), (8.9, 7.2), 0.86, (0.5, 0.72)), ((3.2, 3.0), (9.7, 5.2), 0.92, (0.66,)), ((3.0, 2.6), (9.5, 3.2), 0.92, (0.46, 0.7)),
                                          ((2.7, 2.3), (8.5, 1.3), 0.88, (0.6,)), ((2.5, 2.0), (7.1, -0.2), 0.82, (0.54,)))):
            quillk("Outer", a, b, w, 0.12 - 0.05 * k, n)
        for k, (a, b, w, n) in enumerate((((1.85, 1.8), (5.6, -1.2), 0.8, (0.62,)), ((1.38, 1.3), (4.2, -2.0), 0.74, (0.52,)), ((0.95, 0.78), (3.25, -2.15), 0.58, (0.6,)))):
            quillk("Inner", a, b, w, -0.08 - 0.05 * k, n, 0.22)
        for k, (a, b, w) in fan([((3.0, 3.2), (6.0, 6.5), 0.5), ((2.9, 2.9), (6.7, 5.0), 0.56), ((2.7, 2.5), (6.5, 3.4), 0.56), ((2.5, 2.2), (5.7, 1.9), 0.52)]):
            quillk("Outer", a, b, w, 0.42 - 0.03 * k, (0.56 + 0.05 * (k % 2),), 0.18, hue=DUSK_)
        W.tube("Inner", bez((*S, 0.2), (0.7, 1.1, 0.22), (1.4, 1.8, 0.24), (*J, 0.2), 6), lambda t: 0.32 + 0.08 * t, NIGHT, 0.3, BAR, sm=False, ramp=True)
        W.tube("Outer", bez((*J, 0.4), (2.8, 3.1, 0.5), (3.6, 4.1, 0.5), (4.9, 5.9, 0.34), 7), lambda t: 0.46 - 0.42 * t, NIGHT, lambda t: 0.38 - 0.3 * t, BAR, sm=False, ramp=True)
        for a, b, w in (((2.2, 2.4), (1.85, 4.4), 0.26), ((2.5, 2.7), (2.6, 5.4), 0.32), ((3.0, 3.4), (3.8, 6.3), 0.28), ((3.6, 4.1), (5.0, 6.9), 0.22)):
            spike("Outer", a, b, w, 0.46)
        spike("Inner", (1.0, 1.3), (1.12, 2.7), 0.22, 0.22)
        for c, r, t in (((9.6, 6.35), 0.62, 34), ((9.9, 4.2), 0.5, 8), ((9.1, 2.1), 0.58, -18)):
            splinter("Outer", c, r, t, 0.0)
        knob(W, "Inner", S, 0.38, NIGHT, 8)
        lathe(W, "Outer", (*J, 0), [(0.36, -0.1), (0.64, 0.06), (0.64, 0.7), (0.5, 0.86)], NIGHT, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.84), 0.44, WHITE, (1, 1, 0.7), 2, 4, sm=False, cls=True)
    else:
        for k, (a, b, w, n) in enumerate((((2.1, -1.2), (6.4, -1.2), 0.64, (0.6,)), ((2.0, -1.5), (5.9, -3.0), 0.68, (0.5, 0.72)), ((1.7, -1.8), (4.4, -4.5), 0.64, (0.62,)))):
            quillk("Outer", a, b, w, 0.12 - 0.05 * k, n, 0.22)
        for k, (a, b, w) in fan([((1.9, -1.2), (4.3, -1.5), 0.4), ((1.8, -1.5), (3.9, -2.8), 0.42)]):
            quillk("Outer", a, b, w, 0.38 - 0.03 * k, (0.6,), 0.16, hue=DUSK_)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.26, NIGHT, 0.24, BAR, sm=False, ramp=True)
        spike("Outer", (1.8, -1.2), (2.5, 0.0), 0.2, 0.36)
        knob(W, "Inner", S, 0.33, NIGHT, 8)
        lathe(W, "Outer", (*J, 0), [(0.28, -0.06), (0.46, 0.06), (0.46, 0.56), (0.36, 0.68)], NIGHT, 8, sm=False, ramp=True)
        W.ball("Outer", (*J, 0.64), 0.28, WHITE, (1, 1, 0.7), 2, 4, sm=False, cls=True)


# T11 -----------------------------------------------------------------------------------------------------------------------------------
PIVOT["OlympianWings"] = dict(NEW)
SNOW = [(0.0, ((206, 176, 200), (255, 238, 214))), (0.4, ((196, 194, 236), (251, 250, 255))), (0.78, ((206, 206, 242), (255, 255, 255))), (1.0, ((246, 206, 124), (255, 246, 196)))]
GILD = ((190, 102, 18), (255, 224, 98))
DOWN = [(0.0, 0.5, 0.5, 0.85, 0.09), (0.2, 0.84, 0.84, 1.0, 0.1), (0.5, 1.0, 1.0, 1.0, 0.1), (0.72, 1.0, 0.98, 0.9, 0.1), (0.88, 0.84, 0.62, 0.6, 0.08), (1.0, 0.3, -0.2, 0.12, 0.03)]
LEAF = [(0.0, 0.62, 0.62, 1.0, 0.08), (0.36, 1.0, 1.0, 1.0, 0.09), (0.72, 0.82, 0.78, 0.8, 0.08), (1.0, 0.06, 0.0, 0.2, 0.03)]


@ww.tier("OlympianWings", tint=(120, 96, 150), one=True, glow={k: (96, 220, 255) for k in BOTH},
         extras=back(GILD, [(-0.62, 1), (0.62, 1), (1, 0.5), (0.72, -0.4), (0, -1.1), (-0.72, -0.4), (-1, 0.5)], ((60, 130, 210), (170, 240, 255)), 10))
def seraph(W):
    (S, J), top = PIVOT["OlympianWings"][W.layer], W.layer == "Top"

    def down(seg, a, b, w, d, h=0.24, sag=0.09):
        blade(W, seg, lifted(bent(a, b, sag), d), [(t, w * l, w * r, h * z, e) for t, l, r, z, e in DOWN], lambda t, s: along(SNOW, t), 0.9)

    def gilt(seg, a, b, w, d, sag=0.09, h=0.2, d1=None):
        blade(W, seg, lifted(bent(a, b, sag), d, d1), [(t, w * l, w * r, h * z, e) for t, l, r, z, e in LEAF],
              lambda t, s: (mixc(GILD[0], GILD[1], 0.3 * t), mixc(GILD[1], (255, 248, 196), t * 0.7)), 0.78)
    if top:
        for k, (a, b, w) in fan([((3.6, 4.0), (6.8, 9.3), 0.84), ((3.5, 3.6), (8.7, 7.9), 0.92), ((3.3, 3.2), (9.6, 5.9), 0.96), ((3.1, 2.8), (9.5, 3.7), 0.96), ((2.8, 2.4), (8.6, 1.7), 0.92), ((2.5, 2.1), (7.2, 0.1), 0.86)]):
            down("Outer", a, b, w, 0.12 - 0.05 * k)
        for k, (a, b, w) in fan([((1.9, 1.85), (5.8, -1.1), 0.84), ((1.42, 1.35), (4.4, -1.9), 0.78), ((0.92, 0.8), (3.0, -2.3), 0.66)]):
            down("Inner", a, b, w, -0.08 - 0.05 * k, 0.22)
        for k, (a, b, w) in fan([((3.2, 3.7), (6.0, 7.2), 0.6), ((3.1, 3.3), (6.9, 5.9), 0.66), ((2.9, 2.9), (7.1, 4.3), 0.66), ((2.7, 2.5), (6.6, 2.7), 0.64), ((2.5, 2.2), (5.6, 1.3), 0.58)]):
            down("Outer", a, b, w, 0.4 - 0.03 * k, 0.18)
        W.tube("Inner", bez((*S, 0.2), (0.7, 1.1, 0.22), (1.4, 1.8, 0.24), (*J, 0.2), 6), lambda t: 0.34 + 0.08 * t, GILD, 0.32, BAR, sm=False, ramp=True)
        for k, (b, w) in enumerate((((4.7, 5.9), 0.42), ((5.1, 4.6), 0.42), ((4.9, 3.4), 0.4), ((4.3, 2.4), 0.36))):              # the armour: a short row of gold over the roots
            gilt("Outer", (2.5 - 0.05 * k, 2.6 - 0.14 * k), b, w, 0.66 - 0.03 * k)
        gilt("Outer", (2.1, 2.1), (4.9, 7.5), 0.46, 0.72, 0.03, 0.26, 0.4)                                                       # and the leading edge
        gilt("Outer", (2.2, 2.2), (2.5, 5.0), 0.34, 0.56, -0.16, d1=0.4)
        gilt("Inner", (0.95, 1.2), (1.25, 2.9), 0.32, 0.16, -0.16)
        knob(W, "Inner", S, 0.4, GILD, 10)
        lathe(W, "Outer", (*J, 0), [(0.4, -0.12), (0.7, 0.04), (0.7, 0.86), (0.56, 1.02)], GILD, 10, sm=False, ramp=True)
        W.ball("Outer", (*J, 1.0), 0.48, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    else:
        for k, (a, b, w) in fan([((2.1, -1.2), (6.4, -1.1), 0.64), ((2.0, -1.5), (6.0, -2.9), 0.68), ((1.7, -1.8), (4.5, -4.4), 0.64)]):
            down("Outer", a, b, w, 0.12 - 0.05 * k, 0.2)
        for k, (a, b, w) in fan([((2.0, -1.2), (4.7, -1.4), 0.46), ((1.9, -1.5), (4.2, -2.8), 0.46)]):
            down("Outer", a, b, w, 0.36 - 0.03 * k, 0.16)
        W.tube("Inner", bez((*S, 0.2), (0.8, -0.85, 0.2), (1.2, -1.05, 0.2), (*J, 0.2), 4), 0.27, GILD, 0.25, BAR, sm=False, ramp=True)
        gilt("Outer", (1.7, -1.35), (3.5, -0.9), 0.32, 0.5)
        gilt("Outer", (1.7, -1.5), (3.3, -2.0), 0.3, 0.46)
        knob(W, "Inner", S, 0.33, GILD, 10)
        lathe(W, "Outer", (*J, 0), [(0.3, -0.08), (0.5, 0.04), (0.5, 0.6), (0.4, 0.72)], GILD, 10, sm=False, ramp=True)


# the same numbers stand in WingMotion's STYLE; the glow colours above are darker than they look: the hub's bloom turns a light one white
# drawn 17.8 to 19.4 studs wide, built smaller, both pairs alike: no wings are wider than Astral's (16.4), the last ones
ww.SIZE.update(SaturnWings=0.849, CyberWings=0.82, HorizonWings=0.8, OlympianWings=0.896)
ww.LOW.update({k: (4, 0.95 * ww.SIZE[k], 12) for k in ("SaturnWings", "CyberWings", "HorizonWings", "OlympianWings")})
ww.BEAT.update(SaturnWings=("feather", 34, 25), HorizonWings=("feather", 33, 25))
ww.STOP.update(SaturnWings=(34, 21), CyberWings=(34, 29), HorizonWings=(38, 34), OlympianWings=(43, 34))
ww.FOLD.update(SaturnWings=32, CyberWings=32, HorizonWings=32, OlympianWings=32)
ww.RISE.update(SaturnWings=16, HorizonWings=8, OlympianWings=4)              # higher, and the two sides meet over the head in a climb

if __name__ == "__main__":
    ww.main()
