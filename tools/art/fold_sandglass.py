"""T13 Sandglass Wings (ChronoWings) on the folding skeleton: a step pyramid turned on its side. Three terraces a side, amber skin between dark copper beams, slide into each other like a
telescope; tucked, the smaller ones lie on the larger one. The capstone at the tip and the blades under each hem hang loose and swing.
VW_OUT_ROOT=qa/tmp/wings/ChronoWings python tools/art/turn.py tools/art/fold_sandglass.py ChronoWings          (how: docs/WING_RIG.md)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold_wings as fw  # noqa: E402
from fold_wings import *  # noqa: E402,F403
from fold_wings import pair, mix, mixc, smooth, v3, rad, sin, cos, pi, S0, Geo, lathe, WHITE  # noqa: E402

fw.PAIRS.clear()

fw.ww.LOOKS["GlassSand"] = dict(material="Neon", transparency=0, vertex_colors=True)          # glowing sand in its own colours, as the pair had it before (motif_wings_d.py)
DARK, COPPER, BRASS = (58, 22, 30), (172, 68, 30), (246, 170, 58)
AMBER = [(0.0, (84, 24, 20)), (0.25, (170, 62, 14)), (0.5, (240, 134, 20)), (0.75, (255, 194, 66)), (1.0, (255, 238, 176))]
SHEAR = 0.2                                     # how far the posts lean outward toward the front edge
STEP = 0.35                                     # studs from one terrace to the next toward the camera: tucked, they lie on each other
# length, front edge at its root and at its end, hem, thickness of the front beam, length of the blades under it and how they stand (spread, tucked)
TERRACE = [(2.4, 0.45, 2.05, -0.85, 0.36, 2.4, (-79, -90)), (2.1, 0.8, 1.4, -0.65, 0.3, 2.1, (-72, -88)), (1.6, 0.35, 0.75, -0.4, 0.24, 0, None)]
PRIMARIES = [(-6, -80, 3.6), (-27, -84, 3.2), (-49, -88, 2.6)]          # the three long blades at the tip: spread, tucked, length
BEVEL = [(-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6)]
RIDGE = [(-1, -0.4), (0.1, -1), (1, -0.4), (1, 0.4), (0.1, 1), (-1, 0.4)]


def amber(t):
    for (a, p), (b, q) in zip(AMBER, AMBER[1:]):
        if t <= b:
            return mixc(p, q, max(0, (t - a) / (b - a)))
    return AMBER[-1][1]


@pair("ChronoWings", tier=13, style="third", tune=dict(Step=0.6), tint=(70, 20, 28), glow=(40, 224, 200))
def sandglass(K, W):
    W.lift = 0.28                               # copper stays copper in full light, not pink
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(8, -5, 0), tuck=(18, 40, -14), gain=0.75)
    names, chs = ("Arm", "Fore", "Hand"), ("Arm", "Elbow", "Wrist")
    ang = ((18, 12, 2), (9, 7, 2), (-5, -1, 2))
    for k, (n, ch) in enumerate(zip(names, chs)):
        K.bone(n, A if k == 0 else names[k - 1], ch, ang[k], TERRACE[k][0], slide=(0, 0 if k == 0 else 0.44 - TERRACE[k - 1][0], 0))

    def frame(k):
        """places of terrace k: x along it, y up, d toward the camera"""
        H, a, d0 = K.by[names[k]]["Head"], rad(ang[k][1]), STEP * k

        def f(x, y, d=0.0):
            x = x + SHEAR * y
            return Vector((H.x + x * cos(a) - y * sin(a), H.y + x * sin(a) + y * cos(a), 0.2 + d0 + d))
        return f
    for k, (n, (L, top0, top, hem, r, ln, stand)) in enumerate(zip(names, TERRACE)):
        f, big = frame(k), r / 0.36
        if stand:
            for j in range(2):                  # (every blade's bone ends 0.55 before the blade: that is what the driver adds when it keeps the wing off the ground) two broad blades under the hem; they lie over each other like tiles
                h = f(L * (j + 0.5) / 2, hem + 0.25, -0.12 - 0.09 * j)
                sp, tk = stand
                a = (sp + 7 * j, (sp + tk) / 2 + 4 * j, tk)
                K.finger(f"B{k}{j}", n, [a], [ln - 0.3 - 0.2 * j], (2 * k + j) / 4, at_=h, d=h.z, soft=1.1)
                W.stiff(f"B{k}{j}_1")
                blade(W, h, a[1], ln + 0.25 - 0.2 * j, 0.31 * L)
        else:                                   # the tip: three long blades, one after the other
            for j, (sp, tk, ln_) in enumerate(PRIMARIES):
                h = f(L - 0.12 - 0.3 * j, 0.12 - 0.2 * j, 0.02 + 0.12 * j)
                K.finger(f"P{j}", n, [(sp, sp + (tk - sp) * 0.12, tk)], [ln_ - 0.55], j / 2, ch="Wrist", at_=h, d=h.z)
                W.stiff(f"P{j}_1")
                blade(W, h, sp + (tk - sp) * 0.12, ln_, 0.5)
        # the skin: cut like a sandglass, light sand above and below, dark at both sides; its middle gives in the wind
        q = [f(0.0, top0), f(L, top), f(L, hem), f(0.0, hem)]
        q.append(sum(q, Vector()) / 4)
        web = K.bone(f"Web{k + 1}", n, "Web", (0, 0, 0), 0.6, q[4], order=0.5)["Name"]
        vs, fs, cs, tie = [], [], [], []
        for s in (1, -1):
            for i in range(4):
                tri = [(q[i], 0.06), (q[(i + 1) % 4], 0.06), (q[4], -0.12)][::s]
                col = [(0.66, 0.7, 0.26), (0.14, 0.1, 0.0), (0.84, 0.84, 0.42), (0.08, 0.04, 0.0)][i][::s]
                for (p, z), c in zip(tri, col):
                    vs.append(p + Vector((0, 0, z - (0.09 if s < 0 else 0))))
                    cs.append(amber(c))
                    tie.append({web: 1.0} if p is q[4] else {n: 1.0})
                fs.append(tuple(range(len(vs) - 3, len(vs))))
        for i in range(4):
            j = (i + 1) % 4
            vs += [q[j] + Vector((0, 0, 0.06)), q[i] + Vector((0, 0, 0.06)), q[i] - Vector((0, 0, 0.03)), q[j] - Vector((0, 0, 0.03))]
            cs += [DARK] * 4
            tie += [{n: 1.0}] * 4
            fs.append(tuple(range(len(vs) - 4, len(vs))))
        W.put(0, vs, fs, cs, tie=tie)
        for p in q[:4]:                         # the glass's brass frame: from each corner to the neck
            W.tube(0, [p + Vector((0, 0, 0.05)), p.lerp(q[4], 0.55) + Vector((0, 0, -0.03)), q[4] + Vector((0, 0, -0.1))], lambda s: 0.1 * big * (1 - 0.35 * s), BRASS, 0.07, 4, sm=False, tie=[{n: 1.0}] * 4 + [{n: 0.45, web: 0.55}] * 4 + [{web: 1.0}] * 4 + [{n: 1.0}] * 4 + [{web: 1.0}] * 4)
        c0, c1, c2 = q[3].lerp(q[2], 0.17), q[3].lerp(q[2], 0.83), q[4].lerp((q[2] + q[3]) / 2, 0.36)       # the sand that has run through, glowing
        vs = [p + Vector((0, 0, z)) for p, z in ((c0, 0.12), (c1, 0.12), (c2, 0.02), (c0, -0.1), (c1, -0.1), (c2, -0.18))]
        W.put(0, vs, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], [amber(0.86), amber(0.86), amber(1.0)] * 2, cls="GlassSand", tie=[{n: 1.0}, {n: 1.0}, {n: 0.4, web: 0.6}] * 2)
        w, up = q[4] + Vector((0, 0, -0.12)), (q[1] - q[2]).normalized() * 0.34 * big                # light in the neck of the glass
        W.bind = lambda _, web=web: {web: 1.0}
        W.gem(0, w - up, w + up, 0.15 * big, WHITE, 4, 0.5, 0.5001, 1.0, cls=True)
        W.stiff(n)
        beam = lambda p, e, w0, w1, h, col, sec=BEVEL, cls=False: W.tube(0, [p, e], lambda t: w0 + (w1 - w0) * t, col, h, sec, sm=False, cls=cls)          # noqa: E731
        p0, p1 = f(-0.25 if k else -0.05, top0, 0.04), f(L, top, 0.04)                                # the front edge, two bands round it
        for i in range(3):                      # drawn like a telescope: three tubes, each a step thinner, with a brass rim and an inlay of light
            a, b, w = i / 3, (i + 1) / 3 + (0.04 if i < 2 else 0), r * (1.0 - 0.2 * i)
            u = (p1 - p0).normalized() * 0.07
            beam(p0.lerp(p1, a), p0.lerp(p1, b), w, w * 0.94, 0.27 - 0.035 * i, mixc(COPPER, DARK, (0.0, 0.3, 0.1)[i]), RIDGE)
            beam(p0.lerp(p1, b) - u, p0.lerp(p1, b) + u, w * 1.12, w * 1.12, 0.31 - 0.035 * i, BRASS, RIDGE)
            if i < 2:
                beam(p0.lerp(p1, a + 0.1), p0.lerp(p1, b - 0.1), 0.05 * big, 0.05 * big, 0.292 - 0.035 * i, WHITE, fw.ww.BOX, True)
        beam(f(0.0, hem, 0.0), f(L, hem, 0.0), 0.16, 0.14, 0.17, DARK)                               # the hem, over the roots of the blades
        beam(f(L, hem - 0.22, 0.04), f(L, top, 0.04), 0.17, 0.25, 0.2, DARK, RIDGE)                   # the riser of the step, a line of light in it
        beam(f(L, hem + 0.12, 0.04), f(L, top - 0.55 * big, 0.04), 0.035, 0.055, 0.235, WHITE, fw.ww.BOX, True)
        c, e = (1.3, 1.05, 0.8)[k], f(L, top, 0.04)                                                    # the claw over the step
        t, g = (f(L + 0.5, top + 1.0) - f(L, top)).normalized(), Vector((1, -0.6, 0)).normalized()
        W.tube(0, [e, e + t * 0.5 * c, e + t * 0.82 * c + g * 0.14 * c, e + t * c + g * 0.42 * c], lambda q, r=r: 0.7 * r * (1 - q) + 0.012, lambda q, a: mixc(DARK, amber(0.8), smooth(0.35, 1, q)), sec=6, sm=False)
        c = f(L, top, 0.0)                      # a jewel where two terraces meet
        lathe(W, 0, (c.x, c.y, c.z - 0.26), [(0.3 * big, 0.0), (0.46 * big, 0.1), (0.46 * big, 0.46), (0.32 * big, 0.6)], BRASS, 8, sm=False)
        W.ball(0, (c.x, c.y, c.z + 0.32), 0.27 * big, WHITE, (1, 1, 0.6), 2, 6, sm=False, cls=True)
    W.stiff("Arm")
    s, f = K.by["Arm"]["Head"], frame(0)
    W.tube(0, [f(0.0, -0.95, 0.02), s + Vector((0, 0, 0.06)), f(0.0, 0.5, 0.04)], lambda t: 0.16 + 0.2 * t, DARK, 0.23, RIDGE, sm=False)
    for y, w in ((-0.62, 0.27), (-0.24, 0.32), (0.4, 0.42)):
        W.tube(0, [f(0.0, y - 0.08, 0.03), f(0.0, y + 0.08, 0.03)], w, BRASS, 0.29, RIDGE, sm=False)
    return back(K.wings[0]["At"])


def blade(W, h, a, ln, w):
    """one blade of sand glass from h in the direction a: straight sides, a cut tip like an obelisk's, a ridge along its middle; its end is glowing sand, a thin line of light round it"""
    u = Vector((cos(rad(a)), sin(rad(a)), 0))
    v = Vector((-u.y, u.x, 0))
    cut = max(1 - 1.15 * w / ln, 0.6)           # where the point begins
    P = lambda x, y, z=0.0: h + u * x * ln + v * y * w + Vector((0, 0, z))                     # noqa: E731

    def piece(rows, cls):
        """a closed roofed piece: every row = (share of the way at its sides, half width, share of the way at the ridge, half depth of the sides, of the ridge)"""
        vs, fs, cs = [], [], []

        def face(ps):
            fs.append(tuple(range(len(vs), len(vs) + len(ps))))
            mid = sum(y for _, y, _ in ps) / len(ps)
            for x, y, z in ps:
                vs.append(P(x, y, z))
                cs.append(amber(0.02 + 0.94 * x + (0.07 if mid > 0.05 else -0.07 if mid < -0.05 else 0)))
        ring = [[(x, y, e), (r, 0, t), (x, -y, e), (x, -y, -e), (r, 0, -t), (x, y, -e)] for x, y, r, e, t in rows]
        for a, b in zip(ring, ring[1:]):
            for k in range(6):
                face([a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]])
        face(ring[0][::-1])
        face(ring[-1])
        W.put(0, vs, fs, cs, cls=cls)
    m = cut - 0.16
    piece([(0.0, 0.7, 0.0, 0.03, 0.11), (m, 0.97, m, 0.03, 0.11)], False)
    piece([(m, 0.97, m - 0.12, 0.045, 0.135), (cut, 1.0, cut, 0.045, 0.135), (1.0, 0.03, 1.0, 0.04, 0.045)], "GlassSand")
    s = 0.36 / ln                                # a brass clasp at its root, and a line of light that runs down its ridge into the sand
    W.put(0, [P(x, y, z) for z in (0.15, -0.15) for x, y in ((s * 0.5, 0.62), (s * 1.5, 0.66), (s * 2.1, 0.0), (s * 1.5, -0.66), (s * 0.5, -0.62))],
          [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [((i + 1) % 5, i, i + 5, (i + 1) % 5 + 5) for i in range(5)], BRASS)
    W.tube(0, [P(s * 2.0, 0), P(m - 0.1, 0)], lambda t: 0.05 - 0.03 * t, WHITE, 0.125, 4, sm=False, cls=True)
    W.tube(0, [P(m, -1.0), P(cut, -1.03), P(1.012, 0.0), P(cut, 1.03), P(m, 1.0)], 0.035, WHITE, 0.06, 4, sm=False, cls=True)


def back(S):
    """a small step pyramid seen from above, with a stone of light on its top"""
    g = Geo()
    W = fw.ww.Wing("Mount", lambda q: Vector((q[0], q[2], q[1])), {}, (84, 24, 44))
    for k, (w, h, d) in enumerate(((0.72, 0.95, 0.06), (0.52, 0.7, 0.24), (0.32, 0.45, 0.42))):
        W.plate(g, [(w, -0.3 + h), (-w, -0.3 + h), (-w, -0.3 - h), (w, -0.3 - h)], -0.3 + 0.1 * k, d, (DARK, COPPER, BRASS)[k], 0.06)
    for s in (1, -1):
        lathe(W, g, (s * S.x, S.y, 0), [(0.34, -0.22), (0.42, -0.1), (0.42, S0 + S.z - 0.12), (0.3, S0 + S.z + 0.02)], COPPER, 8, sm=False)
    return g


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in fw.PAIRS] or list(fw.PAIRS):
        fw.build(tid)
