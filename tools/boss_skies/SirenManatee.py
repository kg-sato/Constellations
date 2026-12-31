"""The skies of the Siren Manatee (src/client/Cine/BossWays/SirenManatee.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py SirenManateeStorm SirenManateeGrey SirenManateeHome SirenManateeStillGrey
The moon stands high over -Z in Storm and Grey, behind her crown; in SirenManateeStill.py it is low, for the pictures in which the sea is a mirror"""
import numpy as np

MOON, MIRROR = 36, False


def bars(d, seed, wide, thin):
    """noise in long level sheets: a night without wind"""
    a = np.arctan2(d[..., 0], -d[..., 2])
    h = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    return K.fbm(np.stack([np.cos(a) * wide, np.sin(a) * wide, h * thin + seed], -1), K.lattice(seed), 5)


def storm(d, elev, az):
    """a night sea without wind: a low pearl moon with rings of cold light round it, long still bars of cloud, coral red low over the water. MIRROR = under
    the horizon the same sky stands on its head, a tone deeper: seen through the film's flat clear water it is the mirror of the sea"""
    under = (d[..., 1] < 0) & MIRROR
    d = d * np.where(under[..., None], (1, -1, 1), (1, 1, 1))
    elev = np.abs(elev) if MIRROR else np.maximum(elev, .2 * np.abs(elev))
    m = K.ang(d, K.dirv(0, MOON))
    col = K.ramp(elev, [(0, (22, 92, 98)), (4, (14, 72, 84)), (12, (9, 52, 68)), (26, (6, 36, 54)), (48, (4, 24, 42)), (90, (3, 15, 32))])
    side = np.exp(-((((az + 180) % 360 - 180) / 58) ** 2))
    col = K.over(col, (176, 46, 62), np.exp(-(elev / 6.5) ** 2) * (.2 + .5 * side))                         # the last red of the day low over the water
    col = K.screen(col, (255, 158, 128), .5 * np.exp(-(m / 11) ** 2) + .16 * np.exp(-(m / 26) ** 2))
    col = K.screen(col, (70, 214, 196), .14 * np.exp(-(m / 48) ** 2))
    st = np.clip(K.round_stars(d, 501, .3) + K.round_stars(d, 502, .3, 110, (.03, .09)), 0, 1)
    col = K.screen(col, (222, 250, 246), st * K.smooth(14, 40, elev) * .9)
    big, fine = bars(d, 503, 1.5, .11), bars(d, 507, 3.4, .34)
    n = .62 * big + .38 * fine
    cloud = K.smooth(.5, .64, n) * K.smooth(1.5, 7, elev) * K.smooth(78, 36, elev)
    near = np.exp(-(m / 30) ** 2)
    tone = K.ramp(elev, [(0, (92, 34, 52)), (9, (44, 40, 62)), (24, (12, 48, 64)), (60, (8, 34, 52))]) * (1 - near[..., None]) + np.array((206, 116, 100.0)) * near[..., None]
    col = K.over(col, tone, cloud * .72)
    edge = K.smooth(.5, .55, n) * K.smooth(.62, .55, n) * K.smooth(1.5, 7, elev) * K.smooth(70, 30, elev)     # a lit hem along the bars
    col = K.over(col, (255, 214, 190), edge * (.08 + .7 * np.exp(-(m / 24) ** 2)))
    for r, wide, much in ((15.5, .9, .34), (24, 1.3, .2)):                                                    # two rings of cold light round the moon, like the lines of a shell
        col = K.screen(col, (255, 226, 204), much * np.exp(-(np.abs(m - r) / wide) ** 1.6) * (1 - .6 * cloud))
    spots = K.fbm(d * 11 + 7, K.lattice(509), 4)
    col = K.over(col, K.ramp(spots, [(.3, (244, 208, 192)), (.5, (255, 234, 214)), (.7, (255, 250, 240))]), K.smooth(7.6, 7.1, m) * (1 - .55 * K.smooth(.55, .66, fine)))
    col = np.array((4, 13, 28.0)) + col * (1 - np.array((4, 13, 28.0)) / 255)
    return np.where(under[..., None], col * (.78, .84, .88), col)


def home(d, elev, az):
    """the drowned cathedral: deep green water, light of pearl that falls through it from the surface far above, coral red haze where the nave goes on"""
    y = np.maximum(d[..., 1], .03)
    p = np.stack([d[..., 0], d[..., 2]], -1) / y[..., None]
    col = K.ramp(elev, [(-90, (2, 30, 44)), (-8, (6, 72, 88)), (0, (14, 122, 130)), (8, (8, 104, 118)), (24, (4, 76, 98)), (46, (3, 58, 84)), (70, (20, 118, 132)), (90, (120, 220, 208))])
    side = np.exp(-((((az + 180) % 360 - 180) / 60) ** 2))
    col = K.over(col, (232, 92, 96), np.exp(-((elev - 1) / 9) ** 2) * (.06 + .4 * side))
    net = np.zeros(y.shape)
    for k, (s, seed) in enumerate(((1.5, 511), (2.9, 513))):                                                  # the surface seen from below: nets of light
        q = p * s + k * 9
        n = K.fbm(np.stack([q[..., 0], q[..., 1], 0 * y + k], -1), K.lattice(seed), 3)
        net = np.maximum(net, np.exp(-(np.abs(n - .5) / .022) ** 1.3) * (1 - .35 * k))
    col = K.screen(col, (214, 255, 240), net * K.smooth(40, 74, elev) * .5)
    top = K.dirv(0, 64)
    a = K.ang(d, top)
    col = K.screen(col, (255, 232, 206), .5 * np.exp(-(a / 24) ** 2))
    e = np.cross(top, (1.0, 0, 0))                                                                            # shafts that spread out of the brightest place
    turn = np.arctan2(d[..., 0], d @ (e / np.linalg.norm(e)))
    ray = K.fbm(np.stack([np.cos(turn) * 6, np.sin(turn) * 6, 0 * y + 3], -1), K.lattice(517), 3)
    return K.screen(col, (150, 255, 226), K.smooth(.44, .74, ray) * K.smooth(6, 24, a) * K.smooth(84, 34, a) * K.smooth(-6, 14, elev) * .3)
