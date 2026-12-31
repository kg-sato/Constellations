"""The two skies of the Angel Capybara (src/client/Cine/BossWays/AngelCapybara.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py AngelCapybaraStorm AngelCapybaraGrey AngelCapybaraHome"""
import numpy as np


def banks(d, elev, az, seed, wide, thin, bow=7):
    """long banks of cloud that lie over each other, slowly bowed"""
    a = np.radians(az)
    h = elev + bow * np.sin(a * 2 + seed) + 13 * (K.fbm(d * 2.3 + seed, K.lattice(seed), 3) - .5)
    return K.fbm(np.stack([np.cos(a) * wide, np.sin(a) * wide, h * thin + seed], -1), K.lattice(seed + 1), 5)


def storm(d, elev, az):
    """night over a sea of cloud: heavy blue banks, and one place, 24 degrees over -Z, where the moon breaks through them and warms their edges"""
    big, fine = banks(d, elev, az, 501, 1.3, .05), banks(d, elev, az, 511, 3.1, .12)
    n = .62 * big + .38 * fine
    base = K.ramp(elev, [(-90, (24, 28, 66)), (-6, (52, 58, 112)), (0, (66, 74, 134)), (8, (44, 50, 106)), (24, (26, 31, 80)), (55, (17, 21, 60)), (90, (14, 17, 52))])
    top = K.ramp(elev, [(-90, (60, 66, 120)), (-6, (120, 126, 184)), (0, (142, 148, 204)), (10, (104, 112, 176)), (28, (70, 78, 144)), (58, (46, 54, 114)), (90, (36, 42, 98))])
    body = K.smooth(.36, .66, n)
    col = base + (top - base) * body[..., None]
    x, y = (az + 180) % 360 - 180, elev - 24
    r = np.hypot(x / 1.5, y) + 16 * (fine - .5) + 14 * (big - .5)
    warm = np.exp(-(np.maximum(r, 0) / 30) ** 2)
    col = K.screen(col, (255, 206, 140), .34 * warm * (.35 + .65 * body))
    edge = K.smooth(.44, .52, n) * K.smooth(.62, .52, n)                                                  # the banks' lit rims
    col = K.over(col, (255, 232, 190), edge * warm * .7)
    col = K.over(col, (255, 248, 226), .96 * K.smooth(11, 4, r))
    dark = .74 + .26 * warm[..., None]
    return np.array((16, 18, 50.0)) + col * dark * (1 - np.array((16, 18, 50.0)) / 255)


def home(d, elev, az):
    """above everything: gold light that comes up behind the hall, blue over it, and banks of cloud that are gold below and rose above; long soft rays from where the light is (18 degrees over -Z)"""
    col = K.ramp(elev, [(-90, (214, 160, 120)), (-8, (255, 214, 150)), (0, (255, 226, 158)), (10, (250, 190, 136)), (22, (206, 146, 160)), (38, (126, 118, 190)), (60, (70, 92, 184)), (90, (48, 70, 160))])
    big, fine = banks(d, elev, az, 541, 1.2, .045), banks(d, elev, az, 551, 2.9, .11)
    n = .6 * big + .4 * fine
    lit = K.ramp(elev, [(-90, (255, 214, 160)), (0, (255, 240, 200)), (14, (255, 224, 176)), (32, (246, 190, 190)), (60, (176, 168, 228)), (90, (130, 140, 216))])
    col = K.over(col, lit, K.smooth(.46, .66, n) * K.smooth(80, 40, elev) * .85)
    sun = K.dirv(0, 18)
    a = K.ang(d, sun)
    right, up = np.array((1.0, 0, 0)), np.cross(sun, (1.0, 0, 0)) * -1
    turn = np.degrees(np.arctan2(d @ up, d @ right)) / 360
    rays = .5 + sum(k * np.sin(2 * np.pi * (turn * f + p)) for f, p, k in ((7, .1, .2), (12, .4, .2), (19, .7, .16)))
    col = K.screen(col, (255, 226, 160), .34 * K.smooth(.5, .95, rays) * K.smooth(6, 22, a) * K.smooth(80, 34, a))
    return K.screen(col, (255, 238, 190), np.clip(1.05 * np.exp(-(a / 20) ** 1.4), 0, 1))
