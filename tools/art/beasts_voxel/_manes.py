"""_manes: hair that is laid by hand, lock by lock, for creatures whose mane is their mark; _step.py puts it in the place of the builder's own.
LunarWolf (owner, 30 December: "The lunar wolf model doesnt look good, its main looks weak and low quality"): its mane had the colour of its coat, lay flat on the neck and was made of
soft leaves. Now it is the lion's craft (CosmicLion.py: hard wedges that walk over a body of their own), dark as the night with tips of moonlight, so that it stands out from the silver coat."""
import importlib.util
import os

import numpy as np

from _voxel import A, blade, curve, sheet, tube, unit

NIGHT, VIOLET, MOON, WHITE = A(52, 38, 122), A(98, 78, 186), A(196, 198, 240), A(244, 246, 255)
LILAC = A(150, 144, 214)


def lunar_wolf():
    spec = importlib.util.spec_from_file_location("voxel_lion", os.path.join(os.path.dirname(os.path.abspath(__file__)), "CosmicLion.py"))     # the carved lion's file has the same name
    L = importlib.util.module_from_spec(spec)               # only here: beside some creatures another file is called _face, and then the lion's cannot be loaded
    spec.loader.exec_module(L)
    r, hair, tail = np.random.default_rng(11), [], []
    # the body of the mane: (y, height of its middle, half width, up, down); low between the ears, or it would swallow them
    L.MASS = A([(-3.30, 4.10, .74, .80, .84), (-3.05, 4.12, 1.04, 1.02, 1.12), (-2.70, 4.10, 1.34, 1.16, 1.38), (-2.25, 4.02, 1.52, 1.38, 1.54), (-1.75, 3.90, 1.56, 1.42, 1.54),
                (-1.20, 3.76, 1.46, 1.24, 1.36), (-.60, 3.62, 1.24, 1.00, 1.12), (.10, 3.52, 1.0, .86, .95)])
    a = 2 * np.pi * np.arange(16) / 16
    hair.append(sheet([[L.skin(y, g, -.17) for g in a] for y in (-3.12, -2.9, -2.5, -2.0, -1.5, -.95)], np.tile(NIGHT * .9, (6, 16, 1))))

    def lay(to, p, u, wide, tones, light=1.0, high=.20, thick=.13):
        n = u[len(u) // 2]
        light *= r.uniform(.93, 1.08) * (.88 + .12 * n[2])
        to.append(blade(p, wide, u, A(tones) * light, thick, .28 if r.random() < .7 else .72, high, r.uniform(.35, 1) * (1 if r.random() < .75 else -1), (1.0, .74, .40), (.70, 1.0, 1.06)))
    # rounds from the back to the face: from where, how many, how far round, length, half width, how far the points stand off, colours from root to tip
    dark, mid, front = (NIGHT, VIOLET * .92, MOON * .92), (NIGHT, VIOLET, MOON), (VIOLET * .8, LILAC, WHITE)
    for j, (y, n, half, long, wide, lift, tones) in enumerate(((-1.32, 13, 128, 1.22, .200, .22, dark), (-1.66, 15, 146, 1.62, .205, .28, dark), (-2.00, 16, 154, 1.86, .210, .32, mid),
                                                               (-2.32, 16, 156, 1.86, .205, .32, mid), (-2.60, 16, 156, 1.70, .195, .30, mid), (-2.84, 15, 156, 1.45, .180, .27, mid), (-3.04, 14, 150, 1.20, .165, .24, front),
                                                               (-3.22, 14, 150, .86, .135, .20, front))):
        for i in range(n):
            g = np.radians(-half + 2 * half * (i + .5 * (j % 2) + .25) / n) + r.normal() * .045
            if j >= 5 and abs(g) < (.95, .95, .80)[j - 5]:                     # there the ears stand
                continue
            big = r.choice((.78, 1.0, 1.0, 1.24))
            p, u = L.lock(y + r.normal() * .05, g, long * big * r.uniform(.90, 1.10), lift * r.uniform(.6, 1.6), np.radians(r.normal() * 5))
            roll = np.radians(r.normal() * 8)
            u = unit(u * np.cos(roll) + np.cross(unit(np.gradient(p, axis=0)), u) * np.sin(roll))
            lay(hair, p, u, wide * (.74 + .26 * big) * r.uniform(.90, 1.12), tones)
    # the crest: it stands up from between the ears and runs down the neck, the longest locks in front
    t = np.linspace(0, 1, 6)
    for k, y in enumerate(np.linspace(-2.86, -.95, 9)):
        for x0 in ((0,) if k % 2 else (-.24, .24)):
            tall, back = np.interp(y, (-2.86, -2.3, -.95), (.92, 1.02, .42)) * r.uniform(.9, 1.12), np.interp(y, (-2.86, -.95), (.95, 1.15)) * r.uniform(.92, 1.08)
            o = L.skin(y, x0 * .7) - A(0, 0, .22)
            p = o + np.stack([x0 * 1.3 * t + r.normal() * .06 * t, back * t ** 1.5, (tall + .22) * np.sin(np.pi / 2 * t ** .85)], 1)
            d = np.gradient(p, axis=0)
            u = unit(np.stack([np.full(6, x0 * .8), -d[:, 2], d[:, 1]], 1))
            lay(hair, p, u, .235 * r.uniform(.92, 1.08), (NIGHT, VIOLET, WHITE), 1.04, .16)
    # the ruff on throat and chest hangs in layers to one point, pale as in his picture of the wolf
    for y, n, half, z, long, wide in ((-1.92, 7, 1.16, 3.05, 1.40, .24), (-2.26, 7, 1.10, 3.16, 1.50, .235), (-2.58, 6, .92, 3.26, 1.36, .22), (-2.84, 5, .66, 3.36, 1.05, .19)):
        for i in range(n):
            x = half * (-1 + 2 * (i + .5) / n) + r.normal() * .04
            out, q = unit(A(x * .55, -1, 0)), np.linspace(0, 1, 5)[:, None]
            p = A(x, y, z + .40 * (x / half) ** 2) + unit(A(-x * .10, .10 + .05 * r.normal(), -1)) * q * long * r.choice((.85, 1, 1, 1.15)) * (1 - .42 * abs(x) / half)
            lay(hair, p + out * .12 * np.sin(np.pi * q * .8), np.tile(out, (5, 1)), wide * r.uniform(.9, 1.12), (VIOLET, LILAC, WHITE), 1.0)
    # the brush: rounds of wedges along its line, silver first, then into the night
    line = curve(A([(0, 2.10, 3.46), (.10, 3.00, 3.70), (.42, 3.85, 3.44), (.80, 4.60, 3.42), (1.00, 5.05, 3.62)]), 41)
    tail.append(tube([tuple(q) for q in line[::8]], [.24, .32, .34, .30, .20, .08], [VIOLET * .8] * 3 + [NIGHT] * 3, n=8, m=11))
    for at, n, long, out, tones in ((.02, 7, 1.05, .34, (LILAC, MOON, WHITE)), (.14, 8, 1.20, .44, (LILAC, MOON, WHITE)), (.27, 8, 1.30, .50, (VIOLET, LILAC, MOON)), (.41, 8, 1.30, .50, (VIOLET, VIOLET, LILAC)),
                                    (.55, 8, 1.25, .44, (NIGHT, VIOLET, VIOLET)), (.69, 7, 1.15, .34, (NIGHT, NIGHT, VIOLET)), (.82, 5, 1.05, .20, (NIGHT * .8, NIGHT, NIGHT * 1.1))):
        c = int(at * 40)
        way = unit(line[min(40, c + 6)] - line[c])
        side = unit(np.cross(way, (0, 0, 1.0)))
        top = np.cross(side, way)
        for i in range(n):
            g = 2 * np.pi * i / n + at * 9
            d, S = side * np.cos(g) + top * np.sin(g), long * r.uniform(.86, 1.14)
            f = np.linspace(0, 1, 5)
            run = [line[c] + (line[min(40, c + int(16 * v))] - line[c]) * .7 + way * S * v * .55 for v in f]
            p = A(run) + d * (.06 + out * (.62 * np.sin(np.pi * np.clip(f * .8, 0, 1)) ** .8 + .75 * f ** 1.6))[:, None]
            lay(tail, p, np.tile(d, (5, 1)), .19 * r.uniform(.9, 1.1), tones, 1.0, .20, .08)
    return dict(Mane=hair, Tail=tail)


ALL = dict(LunarWolf=lunar_wolf)
