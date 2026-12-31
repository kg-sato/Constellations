"""The set of the Angel Capybara (src/client/Cine/BossWays/AngelCapybara.luau): its sign, a halo as wide as a square that stands on its edge in a sea of clouds (the clouds are the films' own block
clouds, Sets w.Cloud), a feather as long as a boat, and its home over the clouds: a round floor of marble and gold, pillars with golden heads; the same halo stands behind it as a window."""
import math

import numpy as np

import boss_kit as B

F, T, S = B.F, B.T, B.S
F.section(16)
for name, c in dict(Marble=(206, 204, 222), MarbleM=(182, 180, 206), MarbleL=(236, 232, 240), Vein=(158, 154, 190), Gold=(226, 164, 48), GoldD=(168, 104, 28), GoldL=(255, 220, 124),
                    Down=(238, 236, 248), DownS=(196, 196, 226), DownD=(158, 160, 206)).items():
    F.tone(name, c)

B.body("AngelCapybara", 15, crown=("HaloGlow",))
B.sign("AngelCapybara", 96, {"GlowS%02d" % (i + 1): slice(i, i + 1) for i in range(12)})                 # twelve lights: they wake one after the other


@T.model
def AngelCapybaraFeather():
    """46 long along z, its quill at +Z, bowed; its broad side up"""
    m = F.Set("AngelCapybaraFeather", grow=1.05, reach=6)
    g = m.cubes(.8, (-8, -5, -25), (8, 6, 25))
    z = g.Z
    bow = .8 * np.round((4.4 * (z / 23) ** 2 - 2) / .8)
    along = np.clip((23 - z) / 46, 0, 1)                                    # 0 at the quill, 1 at the tip
    wide = 7.2 * np.clip(along / .22, 0, 1) ** .6 * np.clip((1.02 - along) / .34, 0, 1) ** .55
    slant = z + .75 * np.abs(g.X)                                           # the barbs run back at an angle
    cut = (np.floor(slant / 3.2).astype(int) % 5 == 2) & (np.abs(g.X) > .62 * wide)       # and part here and there
    flat = np.abs(g.Y - bow - .12 * np.abs(g.X)) < .85
    on = flat & (np.abs(g.X) < wide) & ~cut & (along > .10)
    g.put("Down", on)
    g.put("DownS", on & (np.floor(slant / 1.6).astype(int) % 3 == 0))
    g.put("DownD", on & (np.abs(g.X) < 1.7))
    g.put("GoldL", on & (np.abs(g.X) > wide - 1.3) & (along > .3))
    g.put("Gold", (np.abs(g.X) < .9) & (np.abs(g.Y - bow) < 1.3) & (along < .93))
    return m


@T.model
def AngelCapybaraFloor():
    """a round floor, 0 = its top: rings of marble with gold between them, light in the inner ring; its edge breaks off in steps"""
    m = F.Set("AngelCapybaraFloor", studs=5, grow=1.1, reach=14)
    g = m.cubes(2.5, (-150, -25, -120), (150, 5, 175))
    x, y, z = g.X, g.Y, g.Z
    d = np.hypot(x, z - 26)
    ang = np.degrees(np.arctan2(z - 26, x))
    edge = 138 + 7 * np.round((T.K.noise(ang / 24, 0 * x, 0 * x, 3) - .5) * 4)
    on = (d < edge + np.minimum(y, 0) * 1.4) & (y < 0)
    ring = np.floor(d / 23).astype(int)
    seg = np.floor((ang + ring * 9) / np.where(ring > 2, 15, 30)).astype(int)
    dice = T.K.hash3(ring, seg, 0, 4)
    for key, lo, hi in (("Marble", 0, .5), ("MarbleM", .5, .8), ("MarbleL", .8, 1.1)):
        g.put(key, on & (dice >= lo) & (dice < hi))
    g.put("Vein", on & (T.K.noise(x / 9, 0 * x, z / 9, 8) > .72))
    band = np.abs(d - 23 * np.round(d / 23)) < 1.9
    g.put("Gold", on & band & (y > -2.5) & (np.round(d / 23) > 0))
    g.put("GoldD", on & (y < -7))
    g.put("GlowRing", on & (y > -2.5) & (np.abs(d - 81) < 1.3))
    return m


@T.model
def AngelCapybaraPillar():
    """a pillar of marble, 150 high, gold at its foot, its waist and its head"""
    m = F.Set("AngelCapybaraPillar", grow=1.2, reach=24)
    g = m.cubes(2.5, (-20, -2.5, -20), (20, 152.5, 20))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    r = np.maximum(np.maximum(x, z), .74 * (x + z))                         # eight sides
    shaft = (r < 11.5) & (y < 132)
    F.blocks(g, shaft, ("Marble", "MarbleL", "MarbleM"), 20, 6)
    g.put("Vein", shaft & (np.abs(np.minimum(x, z) - 4) < 1.2) & (y > 14) & (y < 126) & (r > 9))       # flutes
    for y0, y1, w, key in ((-2.5, 5, 18, "GoldD"), (5, 10, 15, "Gold"), (62, 67, 13.5, "Gold"), (124, 130, 13.5, "Gold"), (130, 137, 16, "GoldL"), (137, 145, 19, "Gold"), (145, 152, 16, "MarbleL")):
        g.put(key, (r < w) & (y > y0) & (y < y1))
    g.put("GlowBand", (r < 14.2) & (r > 11) & (y > 67.5) & (y < 70))
    return m


@T.model
def AngelCapybaraStep():
    """a small step of cloud and marble for him, its top at 0"""
    m = F.Set("AngelCapybaraStep", grow=1.2, reach=10)
    g = m.cubes(2, (-12, -12, -10), (12, 0, 10))
    r = np.hypot(g.X / 11, g.Z / 9)
    g.put("Marble", r < 1 + g.Y / 26)
    g.put("Gold", (r < 1.02) & (g.Y > -4) & (g.Y < -2))
    g.put("MarbleL", (r < 1) & (g.Y > -2))
    return m
