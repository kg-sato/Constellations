"""The two skies of the Sun Scarab (src/client/Cine/BossWays/SunScarab.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py SunScarabStorm SunScarabHome"""
import numpy as np

SUN = 24                                                                # how high over -Z the black sun is painted: the film turns it to where a picture wants it
BALL = 28                                                               # and how high over -Z its burning ball stands in the last picture


def driven(d, elev, az, seed, wide, thin, slant=8, tear=.9):
    """noise in long sheets that the wind drives past: wide = how many a turn, thin = how many one over the other"""
    a = np.radians(az)
    h = elev + slant * np.sin(a + .9) + 9 * tear * (K.fbm(d * 3.1 + seed, K.lattice(seed), 3) - .5)
    return K.fbm(np.stack([np.cos(a) * wide, np.sin(a) * wide, h * thin + seed], -1), K.lattice(seed + 1), 5)


def round_the(d, g, seed, many, far=.02):
    """rays that run away from a point of the sky: noise over the angle round it, a little over the distance"""
    e1 = np.cross(g, (0, 1.0, 0))
    e1 /= np.linalg.norm(e1)
    t = np.arctan2(d @ np.cross(e1, g), d @ e1)
    return K.fbm(np.stack([np.cos(t) * many, np.sin(t) * many, K.ang(d, g) * far + seed], -1), K.lattice(seed), 4)


def storm(d, elev, az):
    """an eclipse over a storm of sand: a black sun with a crown of fire, its light caught in long torn banks of dust, ember below, plum above"""
    g = K.dirv(0, SUN)
    a = K.ang(d, g)
    big, fine, thread = driven(d, elev, az, 501, 1.3, .07, 12), driven(d, elev, az, 511, 2.8, .2, 14), driven(d, elev, az, 521, 4.6, .7, 16, .35)
    n = .46 * big + .32 * fine + .22 * thread
    near = np.exp(-(a / 34) ** 2) + .35 * np.exp(-(a / 80) ** 2)                                           # what the black sun throws on the dust
    base = K.ramp(elev, [(-90, (50, 20, 28)), (-5, (84, 30, 26)), (0, (112, 40, 26)), (6, (62, 21, 30)), (16, (36, 13, 30)), (38, (24, 10, 32)), (90, (20, 10, 36))])
    top = K.ramp(elev, [(-90, (78, 32, 30)), (-5, (146, 58, 32)), (0, (184, 78, 36)), (6, (122, 43, 32)), (18, (76, 26, 36)), (40, (54, 21, 44)), (90, (40, 18, 50))])
    body = K.smooth(.36, .64, n)
    col = base + (top - base) * body[..., None]
    col = col * (.7 + 1.0 * near)[..., None]
    col = K.over(col, (20, 8, 24), K.smooth(.46, .33, n) * K.smooth(5, 18, elev) * .7)                      # the holes between the banks
    edge = K.smooth(.5, .6, n) * K.smooth(.74, .6, n)
    col = K.over(col, (255, 150, 62), edge * near * .5)                                                    # burning edges towards the light
    line = K.smooth(.56, .64, thread) * K.smooth(.76, .64, thread)
    col = K.over(col, (255, 150, 70), line * K.smooth(0, 7, elev) * K.smooth(60, 22, elev) * .13)
    ray = round_the(d, g, 531, 2.2, .012)
    fineray = round_the(d, g, 541, 6.5, .02)
    crown = np.exp(-np.maximum(a - 6.6, 0) / (3.2 + 13 * K.smooth(.42, .72, .65 * ray + .35 * fineray)))      # its crown: long rays and short ones
    col = K.screen(col, (255, 108, 34), np.clip(1.1 * crown, 0, 1))
    col = K.screen(col, (255, 214, 140), np.clip(crown ** 2.6 * 1.15, 0, 1))
    col = np.array((26, 11, 26.0)) + col * (1 - np.array((26, 11, 26.0)) / 255)                            # nothing is black but the sun itself
    disc = K.ramp(a, [(0, (18, 7, 16)), (5.2, (24, 9, 18)), (6.3, (70, 20, 16))])
    col = K.over(col, disc, K.smooth(6.75, 6.45, a))
    return K.over(col, (255, 240, 200), np.exp(-((a - 6.75) / .28) ** 2) * (.55 + .45 * K.smooth(.4, .6, ray)))


def home(d, elev, az):
    """over its temple: a deep golden sky whose rays all run away from the place where its burning ball stands (over -Z), two rings round it as they are painted on its walls. No sun: the ball is the sun"""
    col = K.ramp(elev, [(-90, (120, 50, 34)), (-6, (214, 112, 46)), (0, (246, 164, 76)), (9, (238, 138, 52)), (22, (214, 98, 38)), (40, (166, 58, 38)), (62, (108, 34, 48)), (90, (76, 24, 52))])
    g = K.dirv(0, BALL)
    a = K.ang(d, g)
    e1 = np.cross(g, (0, 1.0, 0))
    e1 /= np.linalg.norm(e1)
    t = np.degrees(np.arctan2(d @ np.cross(e1, g), d @ e1))
    ray = K.smooth(-.75, .75, np.cos(np.radians(t * 18))) * K.smooth(9, 24, a) * K.smooth(96, 30, a)
    col = K.screen(col, (255, 170, 70), ray * .24)
    n = .6 * driven(d, elev, az, 551, 2.4, .11, 3) + .4 * driven(d, elev, az, 553, 4.4, .34, 4)
    col = K.over(col, K.ramp(elev, [(0, (255, 206, 130)), (20, (250, 160, 76)), (50, (184, 74, 54)), (90, (124, 40, 62))]), K.smooth(.53, .66, n) * K.smooth(-4, 6, elev) * .55)
    col = K.screen(col, (255, 176, 80), .62 * np.exp(-(a / 21) ** 2))
    for r, w, much in ((24, .8, .4), (31, .45, .3)):
        col = K.over(col, (255, 224, 160), much * np.exp(-((a - r) / w) ** 2))
    return col
