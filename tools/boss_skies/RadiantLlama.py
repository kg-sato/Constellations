"""The two skies of the Radiant Llama (src/client/Cine/BossWays/RadiantLlama.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py RadiantLlamaStorm RadiantLlamaHome"""
import numpy as np


def veils(d, elev, az, seed, wide, thin, slant=6, tear=.8):
    """long thin veils of high cloud: wide = how many a turn, thin = how many one over the other"""
    a = np.radians(az)
    h = elev + slant * np.sin(a * 1.0 + seed) + 10 * tear * (K.fbm(d * 2.6 + seed, K.lattice(seed), 3) - .5)
    return K.fbm(np.stack([np.cos(a) * wide, np.sin(a) * wide, h * thin + seed], -1), K.lattice(seed + 1), 5)


def storm(d, elev, az):
    """the last night before dawn, above the clouds: deep violet full of stars, a band of the milky way, high veils that catch rose from below; one line of morning over -Z"""
    x = (az + 180) % 360 - 180
    dawn = np.exp(-(x / 62) ** 2)
    col = K.ramp(elev, [(-90, (54, 34, 104)), (-8, (66, 40, 116)), (0, (98, 50, 130)), (7, (70, 40, 122)), (18, (46, 31, 106)), (36, (31, 24, 88)), (60, (24, 19, 76)), (90, (22, 18, 72))])
    low = K.ramp(elev, [(-90, (110, 52, 112)), (-6, (150, 66, 122)), (-1, (226, 124, 126)), (1.5, (255, 164, 132)), (4.5, (214, 96, 134)), (10, (132, 58, 142)), (20, (72, 42, 126)), (40, (36, 27, 98)), (90, (22, 18, 72))])
    col = K.over(col, low, dawn)
    way = K.ang(d, K.dirv(128, 32)) - 90                                                                    # the milky way: a great circle that climbs from the left to the right
    dust = K.fbm(d * 3.4 + 4, K.lattice(603), 5)
    band = np.exp(-((way + 16 * (dust - .5)) / 13) ** 2) * K.smooth(8, 26, elev)
    col = K.screen(col, (150, 104, 226), band * (.2 + .75 * K.smooth(.36, .66, dust)) * .62)
    col = K.over(col, (30, 20, 84), band * K.smooth(.5, .36, K.fbm(d * 6 + 9, K.lattice(605), 4)) * .5)
    many = K.smooth(4, 24, elev)
    dots = K.round_stars(d, 607, .34) + K.round_stars(d, 608, .4, 110, (.03, .09)) + band * K.round_stars(d, 609, .8, 150, (.03, .08))
    col = K.screen(col, (255, 238, 246), np.clip(dots, 0, 1) * many)
    for seed, wide, thin, much, hi in ((617, 2.0, .12, .62, 50), (619, 3.8, .3, .6, 34)):                   # high veils, dark violet on top, rose where the morning finds them
        n = veils(d, elev, az, seed, wide, thin, 9)
        on = K.smooth(.5, .68, n) * K.smooth(2, 9, elev) * K.smooth(hi + 22, hi - 14, elev)
        lit = K.smooth(.5, .66, n) * np.clip(.25 + .9 * dawn, 0, 1) * K.smooth(56, 6, elev)
        tone = K.ramp(lit, [(0, (56, 38, 118)), (.35, (100, 52, 138)), (.7, (178, 78, 136)), (1, (238, 136, 134))])
        col = K.over(col, tone, on * much)
    return col


def home(d, elev, az):
    """the sunrise: a great sun that has just come up behind the terrace, its rays through rose and gold banks of cloud, clear lilac above"""
    x = (az + 180) % 360 - 180
    col = K.ramp(elev, [(-90, (196, 116, 170)), (-8, (240, 150, 164)), (-1, (255, 206, 160)), (5, (255, 190, 142)), (16, (255, 156, 134)), (33, (234, 118, 152)), (50, (168, 92, 190)), (66, (112, 80, 200)), (90, (84, 70, 190))])
    g = K.dirv(0, 31)                                                    # (where its mane is seen: the rays of the one go on in the other)
    a = K.ang(d, g)
    e1 = np.cross(g, (0, 1.0, 0))
    e1 /= np.linalg.norm(e1)
    q = np.arctan2(d @ np.cross(e1, g), d @ e1)
    ray = .5 + .3 * np.cos(9 * q + 1.2 * np.sin(2 * q + 1)) + .2 * np.cos(23 * q + 2)
    col = K.screen(col, (255, 206, 130), K.smooth(.3, .95, ray) * K.smooth(15, 26, a) * K.smooth(84, 26, a) * .42)
    for seed, wide, thin, hi, much in ((633, 1.9, .12, 40, .8), (635, 3.6, .3, 26, .75)):
        n = veils(d, elev, az, seed, wide, thin, 5)
        on = K.smooth(.52, .66, n) * K.smooth(hi + 14, hi - 14, elev)
        tone = K.ramp(np.clip(1.15 - a / 70, 0, 1), [(0, (190, 104, 186)), (.4, (244, 132, 160)), (.75, (255, 190, 140)), (1, (255, 236, 180))])
        col = K.over(col, tone, on * much)
    col = K.screen(col, (255, 214, 140), .8 * np.exp(-np.maximum(a - 13, 0) / 12))
    col = K.over(col, K.ramp(a, [(0, (255, 253, 232)), (9, (255, 246, 208)), (13.4, (255, 226, 150))]), K.smooth(13.6, 13.1, a))
    n = veils(d, elev, az, 637, 2.8, .1, 3)                                                                # the backs of the clouds below
    return K.over(col, K.ramp(n, [(.3, (222, 128, 170)), (.52, (255, 186, 178)), (.7, (255, 232, 206))]), K.smooth(5, -4, elev + 9 * (n - .5)) * .92)
