"""The two skies of the Blizzard Titan (src/client/Cine/BossWays/BlizzardTitan.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py BlizzardTitanStorm BlizzardTitanHome"""
import numpy as np


def driven(d, elev, az, seed, wide, thin, slant=11, tear=.9):
    """noise in long sheets that the wind drives past, slanted: wide = how many a turn, thin = how many one over the other"""
    a = np.radians(az)
    h = elev + slant * np.sin(a + .6) + 9 * tear * (K.fbm(d * 3.1 + seed, K.lattice(seed), 3) - .5)
    return K.fbm(np.stack([np.cos(a) * wide, np.sin(a) * wide, h * thin + seed], -1), K.lattice(seed + 1), 5)


def storm(d, elev, az):
    """a white storm over a glacier: blue-black sheets of cloud torn sideways, white where the snow drives over the ground, and one torn hole of light low over -Z that the film turns behind
    what it wants to be seen against"""
    big, fine, thread = driven(d, elev, az, 401, 1.2, .075, 16), driven(d, elev, az, 411, 2.6, .2, 20), driven(d, elev, az, 421, 4.5, .75, 22, .35)
    n = .44 * big + .3 * fine + .26 * thread
    base = K.ramp(elev, [(-90, (60, 68, 120)), (-4, (140, 152, 200)), (0, (160, 172, 214)), (4, (92, 104, 160)), (9, (44, 50, 104)), (20, (22, 25, 66)), (45, (14, 16, 50)), (90, (12, 13, 44))])
    top = K.ramp(elev, [(-90, (90, 98, 150)), (-4, (206, 214, 242)), (0, (228, 232, 252)), (5, (164, 174, 220)), (12, (88, 96, 156)), (26, (52, 58, 118)), (50, (36, 40, 96)), (90, (28, 31, 80))])
    body = K.smooth(.38, .62, n)
    col = base + (top - base) * body[..., None]
    col = K.over(col, (8, 9, 36), K.smooth(.45, .34, n) * K.smooth(4, 14, elev) * .8)                      # the holes between the sheets
    line = K.smooth(.56, .64, thread) * K.smooth(.74, .64, thread)                                        # snow that the wind draws out in lines
    col = K.over(col, (214, 222, 255), line * K.smooth(0, 8, elev) * K.smooth(75, 30, elev) * .24)
    hue = driven(d, elev, az, 431, 1.1, .05, 16)
    col = K.screen(col, (140, 56, 255), K.smooth(.48, .68, hue) * K.smooth(.38, .62, fine) * K.smooth(5, 16, elev) * K.smooth(80, 40, elev) * .4)
    x, y = (az + 180) % 360 - 180, elev - 20 - .16 * ((az + 180) % 360 - 180)                             # the hole of light, torn along the wind
    r = np.hypot(x / 2.6, y) + 15 * (fine - .5) + 15 * (thread - .5)
    col = K.screen(col, (150, 150, 255), .6 * np.exp(-(np.maximum(r, 0) / 15) ** 2))
    col = K.over(col, (240, 242, 255), .95 * K.smooth(7.5, 1.5, r))
    return np.array((20, 22, 62.0)) + col * (1 - np.array((20, 22, 62.0)) / 255)


def home(d, elev, az):
    """over the storm: a violet night without wind, a great pale moon of ice behind the throne with a ring round it, the white backs of the clouds below"""
    col = K.ramp(elev, [(-90, (96, 84, 176)), (-6, (188, 170, 246)), (0, (222, 206, 255)), (6, (178, 156, 250)), (18, (120, 100, 226)), (38, (74, 62, 180)), (64, (46, 40, 134)), (90, (34, 30, 108))])
    up = K.smooth(10, 34, elev)
    for seed, wide, much in ((441, .2, .55), (443, .34, .34)):                                             # two curtains of violet light far up
        n = driven(d, elev, az, seed, 4.5, .02, 20, 1.6)
        col = K.screen(col, (196, 120, 255) if seed == 441 else (110, 190, 255), much * up * K.smooth(.5, .5 + wide, n))
    col = K.screen(col, (255, 250, 255), np.clip(K.round_stars(d, 445, .3) + K.round_stars(d, 446, .3, 110, (.03, .09)), 0, 1) * K.smooth(16, 40, elev))
    m = K.dirv(0, 26)
    a = K.ang(d, m)
    spots = K.fbm(d * 7 + 3, K.lattice(447), 4)
    col = K.screen(col, (214, 196, 255), .55 * np.exp(-np.maximum(a - 17, 0) / 11))
    disc = K.ramp(spots, [(.3, (196, 196, 244)), (.5, (226, 226, 255)), (.7, (250, 248, 255))])
    col = K.over(col, disc, K.smooth(17.6, 16.8, a))
    col = K.screen(col, (230, 214, 255), .5 * np.exp(-((a - 22) / .7) ** 2))                               # the ring in the cold air
    n = driven(d, elev, az, 449, 2.6, .1, 3)
    return K.over(col, K.ramp(n, [(.3, (170, 156, 236)), (.52, (226, 218, 255)), (.7, (252, 250, 255))]), K.smooth(7, -2, elev + 9 * (n - .5)) * .9)
