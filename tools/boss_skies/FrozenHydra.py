"""The two skies of the Frozen Hydra (src/client/Cine/BossWays/FrozenHydra.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py FrozenHydraStorm FrozenHydraHome"""
import numpy as np


def hung(d, seed, many, long, sway=.5):
    """noise in long strands that hang down from the zenith: many = how many a turn, long = how soon one changes on its way down"""
    a = np.arctan2(d[..., 0], -d[..., 2])
    h = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    a = a + sway * .1 * (K.fbm(d * 2.4 + seed, K.lattice(seed), 3) - .5)
    return K.fbm(np.stack([np.cos(a) * many, np.sin(a) * many, h * long + seed], -1), K.lattice(seed + 1), 5)


def storm(d, elev, az):
    """the strip of night over a gorge: blue-black cloud that pours over its edges like the water once did, and high over the frozen fall (-Z) one cold place where the light comes in"""
    x = (az + 180) % 360 - 180
    m = K.ang(d, K.dirv(0, 40))
    big = K.fbm(np.stack([d[..., 0] * 2.0, d[..., 1] * 3.2 + .8 * d[..., 0] ** 2, d[..., 2] * 2.0], -1) + 5, K.lattice(601), 5)
    fine = K.fbm(np.stack([d[..., 0] * 5.4, d[..., 1] * 9 + 2.4 * np.sin(d[..., 0] * 3), d[..., 2] * 5.4], -1) + 9, K.lattice(603), 5)
    n = .62 * big + .38 * fine
    base = K.ramp(elev, [(-90, (16, 30, 62)), (-6, (44, 76, 116)), (0, (52, 88, 130)), (8, (30, 54, 96)), (22, (15, 29, 64)), (46, (8, 17, 44)), (90, (6, 12, 34))])
    top = K.ramp(elev, [(-90, (28, 48, 88)), (-6, (84, 124, 166)), (0, (98, 142, 184)), (8, (66, 102, 148)), (22, (42, 68, 114)), (46, (27, 46, 88)), (90, (19, 32, 70))])
    body = K.smooth(.4, .62, n)
    lit = np.exp(-(m / 26) ** 2)
    col = base + (top - base) * body[..., None]
    col = K.over(col, (7, 12, 36), K.smooth(.46, .34, n) * K.smooth(6, 20, elev) * .75 * (1 - .7 * lit))
    col = K.screen(col, (150, 226, 255), .5 * lit * (.3 + .8 * body) + .1 * np.exp(-(m / 58) ** 2))
    hole = np.hypot(x / 1.5, elev - 40) + 20 * (fine - .5) + 16 * (big - .5)
    col = K.over(col, (232, 250, 255), K.smooth(13, 3, hole) * .92)
    fall = hung(d, 607, 9, .012)
    col = K.screen(col, (140, 214, 246), K.smooth(.52, .7, fall) * K.smooth(4, 14, elev) * K.smooth(64, 26, elev) * (.05 + .24 * np.exp(-(x / 40) ** 2)))      # what still blows down from the edge
    return np.array((6, 11, 30.0)) + col * (1 - np.array((6, 11, 30.0)) / 255)


def home(d, elev, az):
    """the hall behind the waterfall: one looks out through the falling water (-Z), day behind it, broad strands that shine; round it and over it the blue-black of the cave"""
    x = (az + 180) % 360 - 180
    slow, fine, thread = hung(d, 611, 3.4, .006, .3), hung(d, 613, 9.5, .012, .3), hung(d, 617, 26, .02, .2)
    n = .42 * slow + .33 * fine + .25 * thread
    col = K.ramp(n, [(.34, (10, 40, 92)), (.45, (24, 86, 150)), (.54, (62, 152, 208)), (.62, (140, 216, 244)), (.7, (226, 250, 255))])
    col = K.over(col, (8, 30, 78), K.smooth(.48, .4, thread) * .5)
    col = K.screen(col, (190, 240, 255), .42 * np.exp(-(np.hypot(x / 1.3, elev - 20) / 17) ** 2))
    col = K.over(col, (120, 184, 222), K.smooth(9, -4, elev + 12 * (K.fbm(d * 3 + 2, K.lattice(619), 4) - .5)) * .8)                                          # mist where it strikes the pool
    rock = K.fbm(np.floor(np.stack([d[..., 0], d[..., 1], d[..., 2]], -1) * 11) / 11 * 2.2 + 4, K.lattice(621), 3)
    cave = K.ramp(rock, [(.3, (6, 14, 42)), (.5, (10, 23, 60)), (.7, (17, 37, 82))])
    open_ = np.hypot(x / 62, np.maximum(elev, 0) / 47) + .22 * (K.fbm(np.floor(d * 13) / 13 * 3 + 1, K.lattice(623), 3) - .5)                                  # the mouth of the cave, its edge in steps
    shut = K.smooth(.96, 1.02, open_)
    glow = K.smooth(1.5, 1.0, open_)
    cave = K.screen(cave, (90, 180, 230), .4 * glow)
    return col + (cave - col) * shut[..., None]
