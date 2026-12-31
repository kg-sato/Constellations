"""The two skies of the Aurora Wyrm (src/client/Cine/BossWays/AuroraWyrm.luau). K = tools/section_sky.py, which paints every face with these; d = the directions, elev, az in degrees
    python tools/section_sky.py AuroraWyrmStorm AuroraWyrmHome       then: python tools/studio_lock.py <you> -- python tools/section_sky_upload.py AuroraWyrmStorm AuroraWyrmHome"""
import numpy as np


def storm(d, elev, az):
    """the storm over the frozen sea (Cine/SetsBoss): a funnel of cloud, its eye at the ZENITH. The film tilts the sky until the eye stands where a shot wants it and
    turns it slowly round the eye. Slate and violet cloud in long torn streaks, northern light caught in some of the arms, the eye white with a breath of mint"""
    a = 90 - elev
    big, fine, thread = K.swirl(d, 301, 3.3, 1.5, 1.5), K.swirl(d, 311, 3.0, 3.6, 1.9), K.swirl(d, 321, 3.1, 11, 2.6)
    n = 0.6 * big + 0.27 * fine + 0.13 * thread
    lit = np.exp(-(a / 17) ** 2) + 0.4 * np.exp(-(a / 40) ** 2)                                           # what the eye throws into the funnel
    body = K.smooth(0.35, 0.67, n)                                                                          # deep between the arms .. the arm's back
    base = K.ramp(a, [(0, (150, 176, 214)), (12, (84, 98, 156)), (26, (46, 52, 104)), (50, (26, 31, 74)), (84, (18, 23, 60)), (120, (13, 17, 48)), (180, (10, 13, 40))])
    top = K.ramp(a, [(0, (246, 255, 252)), (8, (206, 224, 246)), (18, (148, 164, 218)), (34, (96, 108, 170)), (58, (66, 76, 134)), (90, (46, 54, 106)), (120, (30, 36, 80)), (180, (18, 22, 56))])
    col = base * 0.8 + (top - base * 0.8) * body[..., None]
    rim = K.smooth(0.5, 0.6, n) * K.smooth(0.72, 0.6, n) * K.smooth(4, 14, a)                                   # a pale edge along every arm
    col = K.over(col, (206, 220, 255), rim * (0.07 + 0.4 * lit))
    col = K.over(col, (12, 14, 46), K.smooth(0.45, 0.33, n) * K.smooth(9, 26, a) * 0.6)
    col = col * (1 - 0.3 * K.smooth(7, 26, a))[..., None]
    hue = K.swirl(d, 331, 3.3, 0.9, 0.8)                                                                    # northern light in the arms: mint in some, violet in others
    veil = K.smooth(0.38, 0.66, fine) * (0.6 + 0.8 * K.smooth(0.4, 0.65, thread))
    col = K.screen(col, (40, 240, 160), np.clip(K.smooth(0.48, 0.8, hue) * veil * K.smooth(8, 22, a) * K.smooth(116, 62, a), 0, 1) * 0.55)
    col = K.screen(col, (140, 70, 255), np.clip(K.smooth(0.52, 0.28, hue) * veil * K.smooth(10, 26, a) * K.smooth(120, 64, a), 0, 1) * 0.42)
    col = K.screen(col, (190, 255, 232), np.exp(-(a / 10) ** 2) * 0.6 + np.exp(-(a / 26) ** 2) * 0.2)
    col = np.array((22, 27, 70.0)) + col * (1 - np.array((22, 27, 70.0)) / 255)                            # nothing in it is black: its darkest places are deep blue
    return K.over(col, (250, 255, 253), np.exp(-(np.maximum(a - 1.8, 0) / 3.4) ** 2))


def home(d, elev, az):
    """under the ice (the wyrm's home, Cine/SetsBoss): a ceiling of floes seen from below, each a pane of its own tone with light in the joints, and the northern lights
    burn through it; brightest overhead and up the way one looks (-Z), deep blue where the hall goes on"""
    y = np.maximum(d[..., 1], 0.02)
    p = np.stack([d[..., 0], d[..., 2]], -1) / y[..., None] * 1.5
    p = p + 0.35 * (np.stack([K.fbm(np.stack([p[..., 0], p[..., 1], 0 * y + k], -1) * 0.8, K.lattice(341 + k), 3) for k in (0, 1)], -1) - 0.5)
    i = np.floor(p).astype(np.int64)
    near, next_, tone = np.full(y.shape, 9.0), np.full(y.shape, 9.0), np.zeros(y.shape)
    table = K.lattice(345)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            a, b = (i[..., 0] + dx) % 64, (i[..., 1] + dz) % 64
            at = np.stack([i[..., 0] + dx + table[a, b, 0], i[..., 1] + dz + table[a, b, 1]], -1)
            r = np.hypot(*np.moveaxis(p - at, -1, 0))
            first = r < near
            next_ = np.where(first, near, np.minimum(next_, r))
            tone = np.where(first, table[a, b, 2], tone)
            near = np.minimum(near, r)
    joint = np.exp(-((next_ - near) / 0.05) ** 2) + 0.35 * np.exp(-((next_ - near) / 0.2) ** 2)
    far = K.smooth(9, 30, elev)                                                                             # the panes far off run into the haze
    hue = K.fbm(d * 1.7 + 5, K.lattice(347), 4)
    streak = K.fbm(np.stack([p[..., 0] * 1.4 + 0.5 * p[..., 1], p[..., 1] * 0.22, 0 * y], -1), K.lattice(348), 4)
    col = K.ramp(elev, [(-90, (6, 26, 58)), (-8, (10, 48, 92)), (0, (24, 96, 138)), (10, (26, 110, 156)), (26, (28, 112, 160)), (48, (48, 146, 182)), (90, (92, 190, 208))])
    light = np.stack([np.interp(hue, (0.36, 0.45, 0.54, 0.64), v) for v in ((168, 96, 70, 60), (92, 150, 240, 250), (255, 250, 206, 160))], -1)
    col = K.over(col, light, far * (0.22 + 0.5 * K.smooth(0.36, 0.66, streak)))
    col = col * (1 + far * 0.34 * (tone - 0.55))[..., None]
    col = K.screen(col, (214, 255, 246), np.clip(joint, 0, 1) * far * 0.62)
    glow = K.ang(d, K.dirv(0, 38))
    col = K.screen(col, (190, 255, 230), 0.5 * np.exp(-(glow / 26) ** 2))
    turn = np.degrees(np.arctan2(d[..., 0], d[..., 1] - 0.62))                                             # shafts that come down out of the brightest place
    ray = K.fbm(np.stack([np.cos(np.radians(turn)) * 7, np.sin(np.radians(turn)) * 7, 0 * y], -1), K.lattice(349), 3)
    return K.screen(col, (170, 250, 236), K.smooth(0.5, 0.75, ray) * K.smooth(60, 18, glow) * K.smooth(-6, 10, elev) * (d[..., 2] < 0) * 0.3)
