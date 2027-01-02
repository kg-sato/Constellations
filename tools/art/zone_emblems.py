"""The sections' emblems (owner, 2 January 2027: "remake the each sections actual icon / indicator to look better / higher quality
aswell"): the landmark that stands in each section, built of the sky paintings' soft blocks, all 16 through one lens in one light.
    python tools/art/zone_emblems.py <work dir> [section numbers...] [--draft]
        assets/ui/zone_NN.png        the landmark alone with a dark outline: where a painting lies behind it
        assets/ui/zone_disc_NN.png   the medallion: the landmark before a small sky of its section in a sculpted rim, over which its top may
                                     stand out: map, dash. Its rim is a circle of RIM of the picture's width round its middle, in all 16
then python tools/ui_upload.py zone_01 zone_disc_01 ..."""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = "C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe"
RIM = .86
# rim, sky from the top down to the foot, the light behind the landmark; stars?; its size (share of the inner circle), its middle (right, up),
# and from where on it may stand out over the rim (up; -1 = all of it)
LOOK = {
    1: ((104, 222, 44), (20, 120, 250), (110, 212, 255), (214, 246, 255), 0, 1.28, 0, .13, .2),
    2: ((255, 120, 206), (96, 132, 255), (255, 176, 232), (255, 226, 250), 0, 1.26, 0, .04, -1),
    3: ((40, 206, 255), (24, 20, 96), (60, 70, 206), (96, 130, 255), 0, 1.30, 0, .12, .2),
    4: ((52, 116, 255), (8, 8, 52), (26, 50, 160), (70, 120, 255), 1, 1.22, 0, .02, -1),
    5: ((206, 216, 244), (30, 18, 100), (88, 66, 200), (140, 130, 255), 1, 1.10, 0, .10, .3),
    6: ((240, 48, 196), (48, 6, 110), (130, 24, 176), (210, 70, 240), 1, .99, 0, 0, .2),
    7: ((244, 44, 26), (96, 6, 20), (255, 92, 20), (255, 170, 40), 0, 1.0, 0, 0, .2),
    8: ((140, 232, 255), (10, 30, 130), (24, 90, 214), (70, 170, 255), 1, 1.36, 0, 0, -1),
    9: ((80, 250, 132), (34, 8, 96), (84, 30, 180), (150, 90, 255), 1, 1.18, 0, .04, -.1),
    10: ((136, 80, 255), (12, 4, 36), (54, 16, 116), (150, 60, 220), 1, 1.38, 0, 0, -1),
    11: ((255, 198, 46), (16, 92, 236), (110, 196, 255), (190, 236, 255), 0, 1.20, 0, .09, .2),
    12: ((150, 246, 228), (4, 34, 66), (16, 116, 132), (60, 190, 196), 1, .99, 0, 0, .2),
    13: ((236, 138, 44), (70, 20, 116), (226, 70, 110), (255, 140, 90), 0, 1.28, 0, .09, .2),
    14: ((26, 190, 96), (4, 56, 60), (22, 150, 110), (120, 236, 180), 0, 1.26, 0, .10, -.24),
    15: ((255, 106, 104), (6, 104, 176), (70, 220, 222), (190, 255, 246), 0, 1.14, 0, .02, -1),
    16: ((255, 248, 232), (124, 84, 226), (255, 150, 176), (255, 222, 180), 0, 1.24, 0, 0, -1),
}


# ------------------------------------------------------------------------------------------------ in Blender
def blender_side(work, draft, nums):
    import bpy
    import bmesh
    import numpy as np
    from mathutils import Euler, Matrix, Vector

    def lin(rgb):
        c = np.asarray(rgb, float) / 255
        return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

    bm = bmesh.new()                                     # a cube with round edges, which keep their width on a block of any size
    bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], offset=.5, segments=3, profile=.5, affect="EDGES")
    TV = np.array([v.co[:] for v in bm.verts])
    TF = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    TS = np.sign(TV)
    TD = np.clip(np.abs(TV) - .5, 0, 1) * 2

    class Pile:
        """blocks: middle, size, turn, colour (sRGB), how much it shines by itself"""
        def __init__(self, seed):
            self.b, self.cut, self.r, self.m = [], [], random.Random(seed), Matrix.Identity(4)

        def box(self, at, size, col, rot=(0, 0, 0), glow=0.0, soft=.13, vary=.05):
            m = self.m @ Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
            k = 1 + self.r.uniform(-vary, vary)
            self.b.append((m, size, [min(255, c * k) for c in col], glow, soft))

        def grid(self, f, lo, hi, s, at=(0, 0, 0), rot=(0, 0, 0), glow=(), soft=.15, vary=.06, big=.5):
            """what f(x, y, z) names a colour for, in blocks of s: some of them two or three long, as masons lay them"""
            n = [max(1, round((hi[i] - lo[i]) / s)) for i in range(3)]
            c = {}
            for i in range(n[0]):
                for j in range(n[1]):
                    for k in range(n[2]):
                        v = f(lo[0] + (i + .5) * s, lo[1] + (j + .5) * s, lo[2] + (k + .5) * s)
                        if v:
                            c[i, j, k] = v
            was, self.m = self.m, self.m @ Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
            seen = [p for p in c if any((p[0] + a, p[1] + b, p[2] + d) not in c for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))]
            out = set(seen)
            for q in c:                                          # what lies right behind them closes the gaps at their round corners
                if q not in out and any((q[0] + a, q[1] + b, q[2] + d) in out for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)):
                    self.box([lo[i] + (q[i] + .5) * s for i in range(3)], (s, s, s), [v * .8 for v in c[q]], (0, 0, 0), glow.get(c[q], 0) * .6 if glow else 0, .001, 0)
            self.r.shuffle(seen)
            left = set(seen)
            for p in seen:
                if p not in left:
                    continue
                w = (1, 1, 1)
                for t in self.r.sample(((2, 1, 1), (1, 2, 1), (2, 2, 1), (1, 1, 2), (2, 1, 2)), 3) if self.r.random() < big else ():
                    of = [(p[0] + a, p[1] + b, p[2] + d) for a in range(t[0]) for b in range(t[1]) for d in range(t[2])]
                    if all(q in left and c[q] == c[p] for q in of):
                        w = t
                        break
                for q in [(p[0] + a, p[1] + b, p[2] + d) for a in range(w[0]) for b in range(w[1]) for d in range(w[2])]:
                    left.discard(q)
                g = glow.get(c[p], 0) if glow else 0
                self.box([lo[i] + (p[i] + w[i] / 2) * s for i in range(3)], [w[i] * s * .99 for i in range(3)], c[p], (0, 0, 0), g, soft * s, vary)
            self.m = was

        def ring(self, R, wide, deep, n, col, at=(0, 0, 0), rot=(0, 0, 0), span=(0, 360), glow=0.0, gap=.985, soft=.12, vary=.05):
            """blocks side by side round a circle that stands upright, its axis to the front; col = a colour or a function of the block's number"""
            was, self.m = self.m, self.m @ Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
            step = (span[1] - span[0]) / n
            for i in range(n):
                a = math.radians(span[0] + (i + .5) * step)
                long = 2 * (R + wide / 2) * math.tan(math.radians(step) / 2) * gap
                self.box((R * math.cos(a), 0, R * math.sin(a)), (wide, deep, long), col(i) if callable(col) else col, (0, -math.degrees(a), 0), glow, soft, vary)
            self.m = was

        def cut_(self, at, rot, V, F, tones, glow, bevel=0.0):
            """a cut body with flat sides, a tone for each: gems, stars and bolts are no blocks anywhere in the game"""
            self.cut.append((self.m @ Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4(), V, F, tones, glow, bevel))

        def crystal(self, at, h, r, rot, tones, glow=.35):
            a = [math.radians(60 * i) for i in range(6)]
            V = [(r * .72 * math.cos(q), r * .72 * math.sin(q), 0) for q in a] + [(r * math.cos(q), r * math.sin(q), h * .68) for q in a] + [(0, 0, h)]
            F = [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6 + i, 6 + (i + 1) % 6, 12] for i in range(6)]
            self.cut_(at, rot, V, F, [tones[(k * 2 + k // 6) % 3] for k in range(12)], glow)

        def star(self, at, r, deep, light, dark, glow, pts=4, rot=0, inner=.3):
            V = [(0, -deep, 0), (0, deep, 0)] + [((r if i % 2 == 0 else r * inner) * math.sin(math.radians(rot) + i * math.pi / pts), 0, (r if i % 2 == 0 else r * inner) * math.cos(math.radians(rot) + i * math.pi / pts)) for i in range(2 * pts)]
            n = 2 * pts
            F = [[0, 2 + i, 2 + (i + 1) % n] for i in range(n)] + [[1, 2 + (i + 1) % n, 2 + i] for i in range(n)]
            self.cut_(at, (0, 0, 0), V, F, [light if i % 2 else dark for i in range(n)] * 2, glow)

        def mesh(self):
            V, N, F, C, E, n = [], [], [], [], [], 0
            for m, size, col, glow, soft in self.b:
                half = np.asarray(size, float) / 2
                b = np.minimum(soft, half * .8)
                p = TS * (half - b) + TS * TD * b
                nr = TS * TD
                R = np.array(m.to_3x3().normalized())
                V.append(p @ R.T + np.array(m.translation))
                N.append(nr / np.linalg.norm(nr, axis=1)[:, None] @ R.T)
                F += [[n + i for i in f] for f in TF]
                C.append(np.tile([*lin(col), 1], (len(p), 1)))
                E.append(np.full(len(p), glow))
                n += len(p)
            me = bpy.data.meshes.new("e")
            V, N = np.concatenate(V), np.concatenate(N)
            me.from_pydata(V.tolist(), [], F)
            me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate(C).ravel())
            me.attributes.new("Glow", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(E))
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.normals_split_custom_set_from_vertices([tuple(q) for q in N])
            return me

    # ---------------------------------------------------------------------------------------------- the landmarks (front = -Y)
    WHITE, CREAM, GOLD, BARK = (250, 250, 255), (255, 240, 212), (255, 190, 30), (150, 86, 44)

    def isle(p):
        """Breeze Valley: the windmill on its floating isle"""
        def land(x, y, z):
            r = math.hypot(x, y * 1.15)
            if z > 0:
                return (112, 226, 54) if r < 3.7 else None
            if z > -.8:
                return (62, 180, 48) if r < 3.95 else None
            return ((176, 108, 58) if z > -2.0 else (136, 78, 50)) if r < 3.1 + (z + .8) * .86 + .35 * math.sin(3 * math.atan2(y, x)) else None
        p.grid(land, (-4.0, -4.0, -4.0), (4.0, 4.0, .8), .8)
        for i, w in enumerate((3.0, 2.6, 2.25)):
            p.box((.2, .3, 1.35 + i * 1.2), (w, w, 1.19), CREAM, vary=.02)
        for i, w in enumerate((3.3, 2.45, 1.5, .7)):
            p.box((.2, .3, 4.65 + i * .62), (w, w, .64), (238, 44, 42))
        p.box((.2, -1.05, 1.2), (1.0, .5, 1.3), (126, 70, 36))
        for a in (24, 114, 204, 294):
            was = p.m
            p.m = p.m @ Matrix.Translation((.2, -1.75, 3.9)) @ Matrix.Rotation(-math.radians(a), 4, "Y")
            p.box((2.2, 0, 0), (4.3, .42, .42), BARK)
            for k in range(2):
                p.box((1.9 + k * 1.66, -.1, .88), (1.63, .36, 1.6), (255, 255, 255) if k % 2 == 0 else (232, 240, 255), vary=.0)
            p.m = was
        p.box((.2, -2.05, 3.9), (1.15, .8, 1.15), GOLD, (0, 24, 0))
        p.box((-2.5, -1.2, 1.25), (1.2, 1.1, 1.0), (40, 150, 58))
        p.box((2.7, -1.0, 1.15), (.9, .9, .8), (40, 150, 58))

    def rainbow(p):
        """Rainbow Cloudlands: the stepped rainbow between two block clouds"""
        for i, c in enumerate(((255, 66, 84), (255, 146, 32), (255, 222, 46), (70, 214, 92), (52, 160, 255), (160, 92, 255))):
            p.ring(4.5 - i * .52, .56, 1.9 - .12 * i, 18 - 2 * i, c, span=(0, 180), vary=.04)
        for s, tones in ((-1, ((255, 255, 255), (255, 232, 248), (246, 240, 255))), (1, ((255, 255, 255), (232, 240, 255), (255, 240, 252)))):
            for x, y, z, w in ((0, -.2, 0, 2.1), (-1.25, -.3, -.15, 1.5), (1.25, -.35, -.2, 1.5), (-.45, -.95, .55, 1.25), (.6, -.9, .45, 1.2), (.05, -1.3, -.35, 1.5), (-.95, -1.1, -.55, 1.1), (1.1, -1.05, -.6, 1.05), (.05, .7, .2, 1.5)):
                p.box((s * 3.15 + x, y, -.35 + z), (w, w, w * .85), tones[p.r.randrange(3)], (p.r.uniform(-8, 8), p.r.uniform(-8, 8), p.r.uniform(-14, 14)), .05, .24, .02)

    def spire(p):
        """Thunder Spire: the stepped tower of storm stone, its seams alight, and the bolt"""
        stone, pale, z = (88, 78, 186), (122, 112, 226), -4.2
        for i, (w, h) in enumerate(((5.2, 1.4), (4.2, 1.5), (3.3, 1.6), (2.5, 1.6), (1.7, 1.5))):
            for a in range(2):
                for b in range(2):
                    p.box(((a - .5) * w / 2, (b - .5) * w / 2, z + h / 2), (w / 2 * .985, w / 2 * .985, h * .86), stone if (a + b + i) % 2 else pale, vary=.03)
            z += h
            p.box((0, 0, z - h * .07), (w * .86, w * .86, .26), (70, 236, 255), glow=1.0, soft=.05)
        p.crystal((0, 0, z - .2), 2.6, .75, (0, 0, 15), ((60, 200, 255), (130, 240, 255), (226, 255, 255)), .5)
        for x, y, h in ((3.1, -.2, 3.2), (-2.9, 1.2, 4.0)):
            p.box((x, y, -4.2 + h / 2), (1.7, 1.7, h), stone)
            p.crystal((x, y, -4.3 + h), 1.7, .5, (0, 0, 15), ((60, 200, 255), (130, 240, 255), (226, 255, 255)), .5)
        bolt = [(.25, 1.9), (1.2, 1.9), (.55, .5), (1.3, .5), (-.75, -2.0), (-.15, -.35), (-.95, -.35)]
        n = len(bolt)
        V = [(2.15 * x, y, 2.15 * v) for y in (-.6, .6) for x, v in bolt]
        F = [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
        p.cut_((-.55, -3.5, .1), (0, 0, 8), V, F, [(255, 224, 28)] * 2 + [(255, 160, 10)] * n, .45, .12)

    def station(p):
        """Starlight Orbit: the station with its sun sails"""
        p.m = Matrix.Rotation(math.radians(24), 4, "Y")
        hull = (244, 246, 255)
        for s in (-1, 1):
            p.box((s * 1.9, 0, 0), (1.3, .7, .7), (255, 170, 30))
            p.box((s * 3.7, .1, 0), (3.1, .34, 4.3), (232, 240, 255), soft=.1)
            for i in range(2):
                for k in range(2):
                    p.box((s * (3.0 + i * 1.4), -.12, (k - .5) * 2.0), (1.26, .4, 1.86), (26, 112, 255) if (i + k) % 2 else (62, 158, 255), glow=.15, vary=.0, soft=.1)
        p.ring(.95, 1.1, 3.5, 8, lambda i: hull if i % 2 else (222, 228, 246), rot=(90, 0, 0), vary=.01, gap=.97)
        p.box((0, 0, 0), (1.5, 1.5, 3.4), hull)
        p.ring(1.42, .5, .95, 8, (255, 132, 24), at=(0, 0, -.95), rot=(90, 0, 0), vary=.02, gap=1)
        p.ring(1.4, .44, .7, 8, (40, 64, 160), at=(0, 0, .8), rot=(90, 0, 0), vary=.02, gap=1)
        for i, w in enumerate((1.5, 2.5, 3.5)):
            p.ring(w / 2, .62, .5, 10, hull if i < 2 else (255, 182, 30), at=(0, 0, 2.05 + i * .46), rot=(90, 0, 0), vary=.02, gap=1)
        p.box((0, 0, 3.4), (.5, .5, 1.3), hull)
        p.box((0, 0, 4.2), (.95, .95, .95), (255, 70, 56), glow=.4)
        p.box((0, 0, -2.15), (1.8, 1.8, .8), (40, 64, 160))
        p.box((0, 0, -2.85), (1.15, 1.15, .8), (255, 170, 30), glow=.3)

    def crater(p):
        """Lunar Crater: the crystal in its crater, tipped a little to the lens so that one sees into it"""
        tip = p.m = Matrix.Rotation(math.radians(24), 4, Vector((math.cos(math.radians(24)), math.sin(math.radians(24)), 0)))
        light, mid, dark = (250, 250, 255), (206, 208, 236), (164, 166, 212)
        for R, w, h, z, n, a, b in ((3.35, 1.3, 1.5, .55, 14, light, (236, 237, 250)), (4.3, 1.5, 1.3, -.45, 16, mid, (222, 224, 244)), (3.6, 1.7, 1.2, -1.6, 13, dark, (184, 186, 224)), (2.3, 1.9, 1.1, -2.7, 9, (140, 140, 196), dark)):
            p.ring(R, w, h, n, lambda i, a=a, b=b: a if i % 2 else b, at=(0, 0, z), rot=(90, 0, 0), vary=.02, soft=.2)
        p.ring(1.5, 3.0, .6, 10, lambda i: (112, 108, 184) if i % 2 else (98, 94, 170), at=(0, 0, .2), rot=(90, 0, 0), vary=.02)
        p.ring(.8, 1.6, 1.0, 6, (120, 120, 180), at=(0, 0, -3.5), rot=(90, 0, 0))
        ice = ((30, 180, 255), (112, 232, 255), (220, 255, 255))
        p.m = tip @ Matrix.Rotation(math.radians(-18), 4, Vector((math.cos(math.radians(24)), math.sin(math.radians(24)), 0)))
        for at, h, r, rot in (((.1, .3, 0), 6.6, 1.3, (0, 5, 10)), ((-.9, 0, 0), 4.6, .95, (4, -26, 0)), ((1.2, .2, 0), 4.9, 1.0, (2, 29, 20)), ((.1, -.9, .2), 3.2, .75, (20, -4, 0))):
            p.crystal(at, h, r, rot, ice)

    def zodiac(p):
        """Zodiac Nebula: the golden rings with the star in them"""
        p.ring(4.3, 1.0, 1.1, 24, lambda i: (255, 190, 30) if i % 2 else (255, 168, 16), vary=.02)
        for i in range(4):
            a = math.radians(45 + 90 * i)
            p.box((4.35 * math.cos(a), -.2, 4.35 * math.sin(a)), (1.6, 1.6, 1.6), (255, 220, 96), (0, 45, 0), .1)
        p.ring(3.15, .7, .9, 20, lambda i: (255, 206, 70) if i % 2 else (255, 188, 44), rot=(0, 0, 62), vary=.02)
        p.star((0, -.2, 0), 2.1, 1.0, (255, 150, 240), (224, 60, 200), .45, 4, 45, .42)
        p.star((0, -.3, 0), 3.5, 1.5, (255, 214, 252), (255, 110, 228), .5, 4, 0, .3)

    def magma(p):
        """Mars Magma Core: the burst ball of basalt round its molten heart"""
        rnd, seeds = random.Random(4), []
        while len(seeds) < 10:
            v = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized()
            if all((v - s).length > .84 for s in seeds):
                seeds.append(v)
        out = [rnd.uniform(.1, .6) for _ in seeds]
        fire, rock = ((255, 104, 8), (255, 190, 30)), ((92, 52, 88), (58, 32, 62))
        for q, s in enumerate(seeds):
            def plate(x, y, z, q=q):
                v = Vector((x, y, z))
                r = v.length
                if not 2.7 < r < 3.9:
                    return None
                d = sorted(((v.normalized() - t).length, i) for i, t in enumerate(seeds))
                return rock[r < 3.2] if d[0][1] == q and d[1][0] - d[0][0] > .17 else None
            p.grid(plate, (-4.2,) * 3, (4.2,) * 3, .7, at=s * out[q], vary=.08)
        p.grid(lambda x, y, z: (fire[1] if z - .6 * x > -.2 else fire[0]) if math.hypot(x, y, z) < 3.45 else None, (-3.5,) * 3, (3.5,) * 3, .7, glow={fire[1]: 1, fire[0]: 1}, vary=.05)

    def saturn(p):
        """Saturnian Ice Rings: the ice giant in its rings"""
        bands = ((226, 248, 255), (64, 172, 255), (140, 216, 255), (24, 126, 236), (176, 234, 255), (48, 150, 246), (22, 100, 208))
        p.grid(lambda x, y, z: bands[min(6, int((3.5 - z) / 1.0))] if math.hypot(x, y, z) < 3.5 else None, (-3.6,) * 3, (3.6,) * 3, .8, rot=(12, -16, 0), vary=.03, big=.7)
        for R, w, n, a, b in ((4.55, .8, 30, (240, 252, 255), (212, 240, 255)), (5.3, .6, 34, (255, 196, 40), (255, 178, 24)), (6.0, .7, 38, (160, 230, 255), (196, 242, 255))):
            p.ring(R, w, .5, n, lambda i, a=a, b=b: a if i % 2 else b, rot=(106, -16, 0), vary=.02)

    def saucer(p):
        """Cyber Mothership: the saucer and its beam"""
        hull = ((140, 78, 246), (102, 50, 206))
        for z, R, w, h, c in ((.75, 2.5, 1.5, .7, hull[0]), (.1, 3.7, 2.2, .75, hull[0]), (-.7, 4.1, 2.4, .8, hull[1]), (-1.4, 2.6, 2.0, .65, (70, 32, 150))):
            p.ring(R, w, h, 20, lambda i, c=c: c if i % 2 else tuple(v * .92 for v in c), at=(0, 0, z), rot=(90, 0, 0), vary=.02)
        for i in range(10):
            a = math.radians(i * 36 + 12)
            p.box((5.15 * math.cos(a), 5.15 * math.sin(a), -.7), (.6, 1.3, .84), (130, 255, 180), (0, 0, math.degrees(a)), .85, vary=0)
        dome = ((150, 255, 190), (52, 230, 130))
        p.grid(lambda x, y, z: (dome[0] if z - x * .5 > 1.5 else dome[1]) if math.hypot(x, y, z) < 2.5 and z > 0 else None, (-2.45, -2.45, 0), (2.45, 2.45, 2.8), .7, at=(0, 0, 1.0), glow={dome[0]: .35, dome[1]: .3}, vary=.04)
        for i in range(6):
            w, k = 1.7 + i * .44, i / 5
            p.box((0, 0, -1.95 - i * .66), (w, w, .68), [a + (b - a) * k for a, b in zip((244, 255, 248), (120, 255, 178))], glow=.95, vary=.0, soft=.02)

    def hole(p):
        """Event Horizon: the black ball, the ring of light round it and the tilted disc"""
        p.grid(lambda x, y, z: (18, 12, 34) if math.hypot(x, y, z) < 2.65 else None, (-2.8,) * 3, (2.8,) * 3, .7, vary=.0)
        p.ring(3.1, .9, .9, 22, lambda i: (255, 226, 120) if i % 2 else (255, 206, 84), rot=(0, 0, 26), glow=.9, vary=.0)
        for R, w, n, a, b in ((3.95, .85, 24, (255, 206, 70), (255, 186, 50)), (4.75, .8, 28, (255, 126, 30), (255, 106, 30)), (5.5, .76, 32, (246, 50, 150), (222, 36, 150)), (6.2, .7, 36, (156, 60, 255), (132, 46, 232))):
            p.ring(R, w, .55, n, lambda i, a=a, b=b: a if i % 2 else b, rot=(104, -18, 0), glow=.75, vary=.03)

    def temple(p):
        """Mount Olympus: the temple on its steps"""
        marble, shade = (248, 244, 238), (224, 216, 212)
        for i, w in enumerate((7.6, 6.7, 5.8)):
            n = 4 - (i % 2)
            for k in range(n):
                p.box(((k - (n - 1) / 2) * w / n, 0, -3.5 + i * .72), (w / n * .985, w * .72, .71), marble if (i + k) % 2 else shade, vary=.01)
        for x in (-2.2, -.73, .73, 2.2):
            p.box((x, -1.5, -1.5), (1.06, 1.06, .42), GOLD)
            for k in range(3):
                p.box((x, -1.5, -.85 + k * .92), (.84, .84, .91), marble if k % 2 == 0 else (236, 230, 226), vary=.01)
            p.box((x, -1.5, 1.84), (1.16, 1.16, .5), GOLD)
        p.box((0, .6, .2), (4.9, 2.4, 3.7), (150, 70, 60), vary=0)
        p.box((2.5, .7, .2), (.5, 2.6, 3.7), shade, vary=0)
        for k in range(4):
            p.box(((k - 1.5) * 1.55, -.1, 2.42), (1.53, 4.1, .72), marble if k % 2 else shade, vary=.01)
        for i, w in enumerate((6.9, 5.2, 3.5, 1.8)):
            p.box((0, -.1, 3.12 + i * .7), (w, 4.2 - .1 * i, .7), (255, 180, 20) if i % 2 else (255, 200, 50), vary=.02)
        p.star((0, -2.35, 3.75), 1.15, .35, (255, 255, 255), (255, 236, 190), .3, 4, 0, .42)

    def wheel(p):
        """Astral Pantheon: the wheel of stars"""
        coral, pale = (255, 122, 84), (255, 156, 116)
        p.ring(4.4, 1.15, 1.2, 24, lambda i: coral if i % 2 else pale, vary=.02)
        p.ring(2.9, 2.2, .3, 24, lambda i: (12, 92, 122) if i % 2 else (16, 108, 136), at=(0, .25, 0), vary=.0, gap=1)
        for i in range(8):
            a, b = math.radians(i * 45 + 22.5), math.radians(i * 45)
            p.box((3.1 * math.cos(a), -.05, 3.1 * math.sin(a)), (2.0, .9, .6), coral, (0, -math.degrees(a), 0))
            p.box((4.45 * math.cos(b), -.3, 4.45 * math.sin(b)), (1.35, 1.1, 1.3), (255, 236, 206), (0, -math.degrees(b), 0), .05)
        p.ring(1.85, .7, 1.1, 14, lambda i: coral if i % 2 else pale, vary=.02)
        p.box((0, .1, 0), (2.6, .5, 2.6), (12, 92, 122), (0, 45, 0))
        p.star((0, -.5, 0), 3.0, .9, (255, 255, 255), (170, 246, 240), .55, 4, 0, .3)

    def glass(p):
        """Chrono Sanctum: the sand clock"""
        p.m = Matrix.Rotation(math.radians(-10), 4, "Y")
        brass, jade, air, sand = ((150, 70, 40), (184, 92, 46)), (40, 236, 206), (126, 232, 255), (255, 206, 30)
        for s in (-1, 1):
            p.ring(2.45, 1.7, 1.15, 14, lambda i: brass[i % 2], at=(0, 0, s * 4.15), rot=(90, 0, 0), vary=.02)
            p.box((0, 0, s * 4.15), (3.2, 3.2, 1.12), brass[1])
            p.box((1.24, -2.85, s * 4.15), (1.25, .5, 1.25), jade, (0, 45, 24), .4)
        for a in (24, 114, 204):                                 # one at either side as the lens sees it, one behind
            x, y = 2.95 * math.cos(math.radians(a)), 2.95 * math.sin(math.radians(a))
            p.box((x, y, 0), (.6, .6, 7.4), brass[1], (0, 0, 24))
            p.box((x, y, 0), (1.0, 1.0, .9), (255, 180, 50), (0, 0, 24))

        def bulb(x, y, z):
            r, q = math.hypot(x, y), abs(z)
            if r > max(.62, math.sqrt(max(0, 2.15 ** 2 - (q - 2.1) ** 2)) if q < 2.1 else 2.15):
                return None
            return sand if 0 < z < 2.0 or z < -2.0 or r < .7 and z < 0 else air
        p.grid(bulb, (-2.4, -2.4, -3.6), (2.4, 2.4, 3.6), .6, glow={sand: .3, air: .3}, rot=(0, 0, 24), vary=.02)

    def tree(p):
        """World Tree: the crown with its lanterns"""
        for i, (w, x) in enumerate(((2.8, 0), (2.3, .05), (2.1, -.05), (2.3, 0))):
            p.box((x, 0, -4.1 + i * 1.05), (w, w, 1.06), BARK if i % 2 else (172, 102, 54), (0, 0, 8 * i))
        for a, l in ((200, 1.7), (340, 1.7), (265, 1.7), (90, 1.3)):
            x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.box((x * 1.7, y * 1.7, -4.25), (l, 1.1, .95), (140, 80, 40), (0, 14, a))
        for s in (-1, 1):
            p.box((s * 1.6, 0, -.9), (2.6, 1.0, 1.0), BARK, (0, -s * 42, 0))
        heads = (((0, 0, 2.5), 2.8), ((-2.6, -.1, 1.0), 2.2), ((2.6, 0, 1.0), 2.2), ((-1.1, -1.4, 1.1), 2.0), ((1.3, -1.4, 1.2), 2.0), ((0, 1.4, 1.2), 2.2))
        tones = ((158, 240, 70), (80, 206, 66), (34, 158, 72), (18, 116, 72))

        def crown(x, y, z):
            best = min(math.dist((x, y, z * 1.12), (c[0], c[1], c[2] * 1.12)) / r for c, r in heads)
            if best > 1 or z < -.5:
                return None
            k = z + 1.1 * math.sin(x * 1.3 + .6) * math.cos(y * 1.1)
            return tones[0] if k > 3.2 else tones[1] if k > 1.7 else tones[2] if k > .3 else tones[3]
        p.grid(crown, (-4.95, -4.5, -.9), (4.95, 4.5, 5.4), .9, vary=.06)
        for x, y, z in ((-3.4, -2.3, .4), (-1.3, -3.6, 1.8), (.9, -3.65, .4), (3.0, -2.5, 1.7), (1.5, -2.5, 3.5), (-2.0, -2.2, 3.5)):
            p.box((x, y, z), (1.05, 1.05, 1.05), (255, 204, 40), (0, 0, 20), .8, vary=.0)

    def shell(p):
        """Starsea Lagoon: the open shell with its pearl"""
        pink, pale, gold, n = (255, 66, 108), (255, 138, 158), (255, 198, 56), 7
        for i in range(n):
            a = (i - 3) * 27
            q = math.radians(a)
            long = 6.1 - .012 * abs(a) ** 1.12
            p.box((.52 * long * math.sin(q), 1.5, -2.5 + .52 * long * math.cos(q)), (2.5, .5, long * .9), (196, 40, 86), (0, a, 0), vary=0)
            for k in range(4):
                r = 1.5 + (k + .5) * (long - 1.5) / 4
                w = 2 * r * math.tan(math.radians(13.5)) * 1.0
                p.box((r * math.sin(q), 1.0 - .22 * k + (.2 if i % 2 else 0), -2.5 + r * math.cos(q)), (w, 1.0, (long - 1.5) / 4 * .99), pale if i % 2 else pink, (0, a, 0), vary=.03, soft=.2)
            p.box((long * 1.07 * math.sin(q), .0, -2.5 + long * 1.07 * math.cos(q)), (2 * long * math.tan(math.radians(13.5)) * .96, 1.2, 1.0), gold, (0, a, 0), soft=.26)
        for i in range(7):
            a = math.radians(180 + i * 30)
            p.box((3.0 * math.cos(a), -.9 + 1.9 * math.sin(a), -3.0), (1.8, 1.7, 1.3), pale if i % 2 else pink, (0, 0, math.degrees(a)), soft=.24)
            p.box((3.5 * math.cos(a), -.9 + 2.5 * math.sin(a), -2.35), (1.9, 1.0, .85), gold, (0, 0, math.degrees(a) + 90), soft=.22)
        p.box((0, -.7, -3.1), (4.6, 2.8, 1.1), (196, 40, 86))
        lit, dim = (255, 252, 255), (224, 222, 255)
        p.grid(lambda x, y, z: (lit if z - x * .6 > -.6 else dim) if math.hypot(x, y, z) < 1.9 else None, (-1.95,) * 3, (1.95,) * 3, .65, at=(0, -1.6, -.75), glow={lit: .2, dim: .1}, vary=.02)

    def sun(p):
        """First Light: the newborn sun"""
        gold = ((255, 224, 60), (255, 190, 24), (255, 156, 14))
        p.grid(lambda x, y, z: (gold[0] if x * -.5 + z > 1.0 else gold[1] if x * -.5 + z > -1.2 else gold[2]) if math.hypot(x, y, z) < 3.15 else None, (-3.2,) * 3, (3.2,) * 3, .64, glow={gold[0]: .5, gold[1]: .4, gold[2]: .35}, vary=.05)
        for i in range(12):
            a, big = i * 30, i % 2 == 0
            q, tones = math.radians(a), ((255, 176, 30), (255, 112, 60), (250, 70, 130), (196, 66, 226)) if big else ((255, 160, 30), (255, 96, 90), (236, 70, 170))
            for k, c in enumerate(tones):
                r, w = 3.5 + k * .84, (1.9 if big else 1.4) * (1 - k / (len(tones) + .6))
                p.box((r * math.sin(q), .2, r * math.cos(q)), (w, w, .86), c, (0, a, 0), .35, soft=.1, vary=.0)

    BUILD = dict(enumerate((isle, rainbow, spire, station, crater, zodiac, magma, saturn, saucer, hole, temple, wheel, glass, tree, shell, sun), 1))

    # ---------------------------------------------------------------------------------------------- the picture
    def stage(size, samples):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S = bpy.context.scene
        S.render.engine = "CYCLES"
        p = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                p.compute_device_type = kind
                p.get_devices()
                for d in p.devices:
                    d.use = d.type == kind
                S.cycles.device = "GPU"
                break
            except TypeError:
                continue
        S.cycles.samples, S.cycles.use_denoising, S.cycles.max_bounces = samples, True, 3
        S.render.resolution_x = S.render.resolution_y = size
        S.render.film_transparent = True
        S.view_settings.view_transform = "Standard"
        S.render.image_settings.color_mode = "RGBA"
        S.world = bpy.data.worlds.new("w")
        S.world.use_nodes = True
        return S

    def material(rough=.42):
        m = bpy.data.materials.new("block")
        m.use_nodes = True
        t = m.node_tree
        b, c, g = t.nodes["Principled BSDF"], t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeAttribute")
        c.layer_name, g.attribute_name = "Col", "Glow"
        own = t.nodes.new("ShaderNodeHueSaturation")               # what shines by itself takes less of the lamps' light, or it burns out to white
        less = t.nodes.new("ShaderNodeMath")
        less.operation, less.inputs[1].default_value, less.inputs[2].default_value, less.use_clamp = "MULTIPLY_ADD", -.8, 1, True
        t.links.new(g.outputs["Fac"], less.inputs[0])
        t.links.new(less.outputs[0], own.inputs["Value"])
        t.links.new(c.outputs[0], own.inputs["Color"])
        t.links.new(own.outputs[0], b.inputs["Base Color"])
        t.links.new(c.outputs[0], b.inputs["Emission Color"])
        add = t.nodes.new("ShaderNodeMath")
        add.inputs[1].default_value = .07                        # the clouds' own share of light: no black corner
        t.links.new(g.outputs["Fac"], add.inputs[0])
        t.links.new(add.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, .3
        return m

    def lamp(S, way, power, col, soft):
        d = bpy.data.lights.new("l", "SUN")
        d.energy, d.color, d.angle = power, lin(col)[:3], math.radians(soft)
        o = bpy.data.objects.new("l", d)
        o.rotation_euler = (-Vector(way)).to_track_quat("-Z", "Y").to_euler()
        S.collection.objects.link(o)

    def shoot(S, path):
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)

    SIZE, SAMPLES = (640, 24) if draft else (1280, 160)
    for n in nums:
        rim, top, low, glow = LOOK[n][:4]
        S = stage(SIZE, SAMPLES)
        air = S.world.node_tree.nodes["Background"].inputs
        air[0].default_value, air[1].default_value = (*lin([(v + 255 * 2) / 3 for v in low]), 1), .48
        p = Pile(n)
        BUILD[n](p)
        me = p.mesh()
        me.materials.append(material())
        o = bpy.data.objects.new("landmark", me)
        S.collection.objects.link(o)
        for m, V, F, tones, g, bevel in p.cut:
            cm = bpy.data.meshes.new("cut")
            cm.from_pydata(V, [], F)
            c, e = cm.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"), cm.attributes.new("Glow", "FLOAT", "POINT")
            for f in cm.polygons:
                for li in f.loop_indices:
                    c.data[li].color = (*lin(tones[f.index]), 1)
            e.data.foreach_set("value", [g] * len(V))
            cm.materials.append(material(.2))
            co = bpy.data.objects.new("cut", cm)
            co.matrix_world = m
            if bevel:
                b = co.modifiers.new("b", "BEVEL")
                b.width, b.segments = bevel, 3
            S.collection.objects.link(co)
        lamp(S, (-.75, -.8, 1.0), 2.75, (255, 250, 238), 26)       # from the upper left
        lamp(S, (.9, .75, .5), 1.9, glow, 14)                    # the sky's light on its far edge
        cam = bpy.data.cameras.new("c")
        cam.lens, cam.clip_end = 90, 500
        S.camera = bpy.data.objects.new("c", cam)
        S.collection.objects.link(S.camera)
        az, el = math.radians(24), math.radians(17)
        S.camera.rotation_euler = (math.pi / 2 - el, 0, az)
        bpy.context.view_layer.update()
        pts = [v for ob in S.objects if ob.type == "MESH" for v in (np.array([q.co[:] for q in ob.data.vertices]) @ np.array(ob.matrix_world.to_3x3()).T + np.array(ob.matrix_world.translation)).ravel()]
        at, _ = S.camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), pts)
        S.camera.location = at + S.camera.matrix_world.to_3x3() @ Vector((0, 0, 1.2))
        shoot(S, f"{work}/mark_{n:02d}.png")

        # the rim: one body turned round the eye's line, a rounded band in the section's colour and a light inner edge
        S = stage(SIZE, SAMPLES // 2)
        air = S.world.node_tree.nodes["Background"].inputs
        air[0].default_value, air[1].default_value = (*lin((226, 232, 255)), 1), .55
        deep = [v * .62 for v in rim]
        light = [v + (255 - v) * .72 for v in rim]
        prof = ((.800, .0, light), (.806, .075, light), (.826, .088, light), (.838, .072, light), (.840, .06, rim), (.850, .10, rim), (.880, .132, rim), (.915, .135, rim), (.950, .115, rim), (.975, .07, deep), (.990, .0, deep), (1.0, -.06, deep))
        N = 192
        V = [(r * math.cos(2 * math.pi * i / N), -y, r * math.sin(2 * math.pi * i / N)) for r, y, _ in prof for i in range(N)]
        F = [[k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i] for k in range(len(prof) - 1) for i in range(N)]
        rm = bpy.data.meshes.new("rim")
        rm.from_pydata(V, [], F)
        rm.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([np.tile([*lin(c), 1], (N, 1)) for _, _, c in prof]).ravel())
        rm.attributes.new("Glow", "FLOAT", "POINT").data.foreach_set("value", [.2] * len(V))
        rm.polygons.foreach_set("use_smooth", [True] * len(rm.polygons))
        rm.materials.append(material(.3))
        S.collection.objects.link(bpy.data.objects.new("rim", rm))
        lamp(S, (-.8, -.75, 1.0), 3.0, (255, 250, 238), 12)
        cam = bpy.data.cameras.new("c")
        cam.type, cam.ortho_scale = "ORTHO", 2 / RIM
        S.camera = bpy.data.objects.new("c", cam)
        S.camera.location, S.camera.rotation_euler = (0, -10, 0), (math.pi / 2, 0, 0)
        S.collection.objects.link(S.camera)
        shoot(S, f"{work}/rim_{n:02d}.png")
        print("DONE", n, len(p.b), "blocks", flush=True)


# ------------------------------------------------------------------------------------------------ outside Blender
INK = (.045, .03, .12)


def finish(work, n):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    rim, top, low, glow, stars, size, right, up, free_ = LOOK[n]
    W = 1024                                                     # cut at twice the size, then halved

    def load(name):
        im = np.asarray(Image.open(f"{work}/{name}_{n:02d}.png").convert("RGBA"), np.float32) / 255
        return im

    def fit(im, span, cx, cy):
        """the picture's drawn part, `span` px at its longest, its middle at cx, cy"""
        a = im[..., 3] > .02
        ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
        im = im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].copy()
        im[..., :3] *= im[..., 3:]
        k = span / max(im.shape[:2])
        w, h = round(im.shape[1] * k), round(im.shape[0] * k)
        small = np.dstack([np.asarray(Image.fromarray(im[..., c]).resize((w, h), Image.LANCZOS)) for c in range(4)])
        out = np.zeros((W, W, 4), np.float32)
        x, y = round(cx - w / 2), round(cy - h / 2)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, W)
        out[y0:y1, x0:x1] = small[y0 - y:y1 - y, x0 - x:x1 - x]
        return np.clip(out, 0, 1)                                # premultiplied

    def over(a, b):
        return a + b * (1 - a[..., 3:])

    def flat(alpha, col):
        return np.dstack([alpha * c for c in col] + [alpha])

    def grown(alpha, r):
        return np.clip(r + .5 - ndimage.distance_transform_edt(alpha < .5), 0, 1)

    def save(pic, name):
        s = np.dstack([np.asarray(Image.fromarray(pic[..., c].astype(np.float32)).resize((W // 2, W // 2), Image.LANCZOS)) for c in range(4)]).clip(0, 1)
        rgb = np.where(s[..., 3:] > .002, s[..., :3] / np.maximum(s[..., 3:], .002), INK)
        Image.fromarray((np.dstack([rgb.clip(0, 1), s[..., 3]]) * 255 + .5).astype(np.uint8), "RGBA").save(f"{ROOT}/assets/ui/{name}_{n:02d}.png")

    def punch(im):
        """a little more colour and depth: it is seen at 40 px"""
        a = np.maximum(im[..., 3:], 1e-4)
        c = im[..., :3] / a
        g = c.mean(-1, keepdims=True)
        c = np.clip(g + (c - g) * 1.16, 0, 1)
        c = c + .16 * (c - .5) * (1 - np.abs(2 * c - 1))
        return np.dstack([np.clip(c, 0, 1) * im[..., 3:], im[..., 3]])
    mark = punch(load("mark") * np.array([1, 1, 1, 1], np.float32))

    # alone: the landmark and its outline
    LINE = 30                                                    # two pixels of it are left at 40
    alone = fit(mark, W - 2 * LINE - 6, W / 2, W / 2)
    save(over(alone, flat(grown(alone[..., 3], LINE), INK)), "zone")

    # the medallion
    y, x = np.mgrid[0:W, 0:W].astype(np.float32)
    R, mid = W * RIM / 2, W / 2
    d = np.hypot(x - mid, y - mid)
    t = np.clip((y - mid + R * .8) / (R * 1.6), 0, 1)[..., None]
    c = lambda v: np.array(v, np.float32) / 255  # noqa: E731
    sky = c(top) * (1 - t) + c(low) * t
    if stars:
        rnd = np.random.default_rng(n)
        for i in range(16):
            a, r, s = rnd.uniform(0, 2 * math.pi), R * .74 * math.sqrt(rnd.uniform(.25, 1)), rnd.choice((7, 9, 14))
            q = np.maximum(np.abs(x - mid - r * math.cos(a)), np.abs(y - mid - r * math.sin(a)))    # square, as all in this world
            sky += (np.clip(s / 2 + .5 - q, 0, 1) * .8)[..., None] * (1 - sky)
    hot = np.exp(-(np.hypot(x - mid, y - mid + R * .05) / (R * .62)) ** 2)[..., None]
    sky += (c(glow) - sky) * hot * .8
    sky *= 1 - .3 * np.clip((d / R - .55) / .3, 0, 1)[..., None] ** 2                        # the rim's shade on it
    disc = np.dstack([sky.clip(0, 1), np.ones((W, W), np.float32)]) * np.clip(R * .83 - d + .5, 0, 1)[..., None]
    band = load("rim")
    band[..., :3] *= band[..., 3:]
    band = np.dstack([np.asarray(Image.fromarray(band[..., k]).resize((W, W), Image.LANCZOS)) for k in range(4)]).clip(0, 1)
    thing = fit(mark, size * R * 1.6, mid + right * R, mid - up * R)
    inner = np.clip(R * .815 - d + .5, 0, 1)
    free = np.maximum(inner, np.clip((mid - R * free_ - y) / 2 + .5, 0, 1))                   # only its top comes over the rim
    thing = thing * free[..., None]
    line = grown(thing[..., 3], 17) * free
    shade = ndimage.gaussian_filter(np.roll(thing[..., 3], (16, 10), (0, 1)), 12) * .5 * np.clip(R - d, 0, 1)
    pic = over(band, disc)
    pic = over(flat(shade, INK), pic)
    pic = over(thing, over(flat(line, INK), pic))
    bright = np.clip(thing[..., :3].max(-1) - .9, 0, 1)[..., None] * thing[..., :3] * 4          # what shines bleeds a little light
    pic[..., :3] = 1 - (1 - pic[..., :3]) * (1 - np.clip(ndimage.gaussian_filter(bright, (14, 14, 0)), 0, 1) * .45 * pic[..., 3:])
    save(over(pic, flat(grown(pic[..., 3], 22), INK)), "zone_disc")


def sheet(path, nums=range(1, 17), sizes=(32, 48, 96)):
    """all of them side by side at the sizes of the game, on dark and on light"""
    from PIL import Image
    rows, big = [], 250
    for name in ("zone_disc", "zone"):
        ims = [Image.open(f"{ROOT}/assets/ui/{name}_{n:02d}.png") for n in nums]
        for s in (big, *sizes[::-1]):
            for back in ((30, 30, 58), (196, 226, 250)) if s != big else ((30, 30, 58),):
                per = 8 if s == big else 16
                for k in range(0, len(ims), per):
                    row = Image.new("RGB", (8 * big, s + 10), back)
                    for i, im in enumerate(ims[k:k + per]):
                        q = im.resize((s - 6, s - 6), Image.LANCZOS)
                        row.paste(q, (i * (big if s == big else s + 8) + 3, 5), q)
                    rows.append(row)
    out = Image.new("RGB", (8 * big, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(path)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        blender_side(a[0], a[1] == "1", [int(v) for v in a[2:]])
    else:
        import subprocess
        work = os.path.abspath(sys.argv[1])
        os.makedirs(work, exist_ok=True)
        nums = [int(v) for v in sys.argv[2:] if v.isdigit()] or list(LOOK)
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", work, str(int("--draft" in sys.argv)), *map(str, nums)], capture_output=True, text=True)
        print("\n".join(v for v in (r.stdout + r.stderr).splitlines() if v.startswith("DONE") or "Error" in v or "line" in v))
        for k in nums:
            finish(work, k)
        sheet(f"{work}/sheet.jpg")
