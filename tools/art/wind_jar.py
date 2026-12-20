"""wind_jar: Aeolus' clay wind jar of the after-fall cutscene (plan 2026-12-19, storyboard v2-05). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/wind_jar.py -- [norender]

A Greek clay amphora in the stepped small-cube style of the pets: foot ring, egg body shaded light to dark, a dark band
with a running Greek key at the widest row, cream wind curls on the shoulder, two loop handles, a narrow neck and a
flared lip plugged by a cork. Built twice from the same body so the pieces line up:
  WindJar.glb        Body (root, pivot = bottom centre, for the rattle), Cork (pivot = the lip, pops off), Crack1-3
                     (glow pieces flush in the clay: the cracks spread in three stages; the game colours them).
  WindJarShards.glb  Shard01-12: the body as a hollow shell broken into 12 pieces with fired-clay insides, each with
                     its Joint at its own centre (spin it there). Installed as the model "Shards" inside WindJar.
Writes assets/models/Cutscene/WindJar.* + WindJarShards.* and the check render qa/cutscene_art/wind_jar.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import cutkit as K  # noqa: E402
import studlib as S  # noqa: E402
from sculpt import emit_all, s_box, s_cyl, s_ell, s_fn, sculpt  # noqa: E402

NAME, SHARDS = "WindJar", "WindJarShards"
KS = 0.5            # studs per design unit: the jar stands 2.7 studs with its cork, about half a player
PITCH = 0.14        # 0.07-stud cubes
H = 5.0 / 0.76      # the storyboard's jar unit (JAR_ROWS, CRACKS): the body is 0.76 H tall

PAL = {
    "clayL": (246, 174, 120), "clay": (215, 121, 63), "clayM": (186, 98, 50), "clayD": (150, 72, 36),
    "clayIn": (96, 48, 28), "band": (43, 28, 24), "key": (232, 146, 90), "handle": (192, 102, 58),
    "cream": (255, 236, 200), "cork": (220, 184, 126), "corkD": (168, 128, 74),
}
WHITE = [(236, 236, 236), (244, 244, 244), (250, 250, 250), (252, 252, 252)]
RARITY = {"Common": (190, 196, 204), "Uncommon": (92, 222, 92), "Rare": (64, 156, 255), "Epic": (176, 84, 255),
          "Legendary": (255, 196, 40), "Mythic": (255, 64, 140)}
UNLIT = (58, 33, 22)

# the lathe profile (z, radius): foot ring, egg body widest at the key band, shoulder, neck, flared lip
PROFILE = ((0.0, 0.98), (0.28, 0.98), (0.42, 0.8), (0.62, 0.9), (1.0, 1.42), (1.6, 1.98), (2.2, 2.24), (2.8, 2.15),
           (3.25, 1.9), (3.6, 1.45), (3.85, 0.9), (4.0, 0.72), (4.55, 0.68), (4.62, 0.98), (4.9, 1.06), (5.0, 1.0))
ZS, RS = np.array([q[0] for q in PROFILE]), np.array([q[1] for q in PROFILE])
BAND = (1.68, 2.80)          # the Greek key band: 8 lattice layers (a dark row, 6 rows of key, a dark row)
KEY = ["kkkkk.", "k...k.", "k.k.k.", "k.kkk.", "k.....", "kkkkkk"]      # a running key: hooks on a base line
CURL = [".kkk.....", "k...k....", "k.k..k...", "k..kk.kkk", ".k......."]  # a wind curl with its tail
# the cracks (storyboard units of H, y up negative), in three stages that spread down the front
MAIN = [(0, -.56), (.05, -.5), (.01, -.45), (.06, -.38), (.02, -.31), (.07, -.24), (.03, -.17)]
LEFT = [(.01, -.45), (-.06, -.42), (-.1, -.36), (-.17, -.33)]
RIGHT = [(.06, -.38), (.13, -.35), (.18, -.3), (.24, -.29)]
NECK = [(-.04, -.7), (-.02, -.66), (-.06, -.62), (-.03, -.58), (0, -.56)]
STAGES = {"Crack1": [(MAIN[:4], 0.24)], "Crack2": [(MAIN[3:], 0.24), (LEFT, 0.19)],
          "Crack3": [(RIGHT, 0.19), (NECK, 0.17)]}


def radius(z):
    return np.interp(z, ZS, RS)


def wrap(sc, rows, z_top, key, periods=None, theta0=0.0, r_ref=2.0, depth=3):
    """paint a bitmap round the jar's surface: rows go down one lattice layer each from z_top; columns follow the
    angle round the axis (0 = the front, -Y, growing toward +X). periods: repeat it that many times all round;
    otherwise one copy centred on theta0, a column = one cube of arc at radius r_ref"""
    Hn, Wn = len(rows), max(len(r) for r in rows)
    bm = np.array([[ch == "k" for ch in r.ljust(Wn, ".")] for r in rows])

    def fn(X, Y, Z):
        th = np.arctan2(X, -Y)
        row = np.floor((z_top - Z) / PITCH + 1e-6).astype(int)
        if periods:
            col = np.floor((th / (2 * math.pi) % 1.0) * periods * Wn).astype(int) % Wn
        else:
            d = (th - theta0 + math.pi) % (2 * math.pi) - math.pi
            col = np.floor(d * r_ref / PITCH + Wn / 2).astype(int)
        ok = (row >= 0) & (row < Hn) & (col >= 0) & (col < Wn)
        out = np.zeros(X.shape, bool)
        out[ok] = bm[row[ok], col[ok]]
        return out & (np.sqrt(X * X + Y * Y) > radius(Z) - depth * PITCH)
    sc.paint(s_fn((-3, -3, z_top - Hn * PITCH - 0.01), (3, 3, z_top + 0.01), fn), key)


def body(sc):
    """the clay jar, solid, coloured: shared by the jar and its shards"""
    sc.add(s_fn((-2.4, -2.4, 0.0), (2.4, 2.4, 5.0), lambda X, Y, Z: X * X + Y * Y <= radius(Z) ** 2), "clay")
    for s in (-1, 1):                                                                  # loop handles
        pts = [(s * 1.85, 0, 3.05), (s * 2.42, 0, 3.55), (s * 2.4, 0, 4.1), (s * 1.95, 0, 4.42), (s * 0.85, 0, 4.42)]
        for a, b in zip(pts, pts[1:]):
            sc.cap(a, b, 0.2, 0.2, "handle")
    sc.cut(s_cyl((0, 0, 4.85), 0.5, 0.42))                                              # the mouth (cork hole)
    sc.paint(s_box((0, 0, 0.5), (3, 3, 0.5)), "clayD", only="clay")                    # shaded light to dark
    sc.paint(s_box((0, 0, 1.3), (3, 3, 0.3)), "clayM", only="clay")
    sc.paint(s_box((0, 0, 4.1), (3, 3, 0.95)), "clayL", only="clay")
    sc.paint(s_box((0, 0, sum(BAND) / 2), (3, 3, (BAND[1] - BAND[0]) / 2)), "band")     # the key band
    wrap(sc, KEY, BAND[1] - PITCH, "key", periods=16)
    sc.paint(s_box((0, 0, 0.49), (3, 3, 0.07)), "band", only=["clayD", "clay"])         # rings: foot and neck
    sc.paint(s_box((0, 0, 3.85), (3, 3, 0.07)), "band", only=["clayL", "clay"])
    for th in (-55.0, 55.0, 180.0):                                                     # wind curls, shoulder
        wrap(sc, CURL, 3.64, "cream", theta0=math.radians(th), r_ref=1.95)
    sc.paint(s_fn((-3, -3, 4.55), (3, 3, 5.1), lambda X, Y, Z: X * X + Y * Y < 0.62 ** 2), "clayIn")  # inside


def crack_rows(sc, lines):
    """a full-lattice front bitmap of the crack polylines (storyboard units), for Sculpt.stamp"""
    nx, nz = sc.n[0], sc.n[2]
    xs = sc._lo(0) + (np.arange(nx) + 0.5) * sc.s
    zs = sc._lo(2) + (np.arange(nz) + 0.5) * sc.s
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    m = np.zeros(X.shape, bool)
    for pts, w in lines:
        P = [(x * H, -y * H) for x, y in pts]
        for (ax, az), (bx, bz) in zip(P, P[1:]):
            dx, dz = bx - ax, bz - az
            t = np.clip(((X - ax) * dx + (Z - az) * dz) / (dx * dx + dz * dz), 0, 1)
            m |= (X - ax - t * dx) ** 2 + (Z - az - t * dz) ** 2 <= (w / 2) ** 2
    rows = ["".join("c" if m[i, k] else "." for i in range(nx)) for k in range(nz - 1, -1, -1)]
    return rows, sc._lo(0) + nx * sc.s / 2, sc._lo(2) + nz * sc.s / 2


def build_jar():
    p = K.Rig(NAME, KS, PITCH, dict(PAL, white=WHITE))
    b = sculpt(p, p.part("Body", motion="rattle", pivot=(0, 0, 0)))
    body(b)
    ck = sculpt(p, p.part("Cork", parent="Body", motion="cork", pivot=(0, 0, 5.0)))
    ck.cyl((0, 0, 4.85), 0.46, 0.42, "cork")                                            # the plug in the mouth
    ck.cyl((0, 0, 5.2), 0.72, 0.4, "cork", r2=0.64)                                     # the cap on the lip
    ck.ell((0, 0, 5.4), (0.64, 0.64, 0.16), "cork")
    for x, y, z, r in ((0.32, -0.5, 5.25, 0.13), (-0.42, -0.4, 5.15, 0.1), (0.05, -0.2, 5.52, 0.12),
                       (-0.5, 0.3, 5.3, 0.12), (0.5, 0.35, 5.2, 0.1)):
        ck.paint(s_ell((x, y, z), r), "corkD")
    for nm, lines in STAGES.items():
        cs = sculpt(p, p.part(nm, parent="Body", kind="glow", glow=(255, 236, 200)), ao=0.0)
        rows, a, bz = crack_rows(b, lines)
        b.stamp(rows, a, bz, {"c": "white"}, into=cs, depth=2)
    return p


def _shift(m, a, d):
    out = np.zeros_like(m)
    src = [slice(None)] * 3
    dst = [slice(None)] * 3
    src[a], dst[a] = (slice(0, -1), slice(1, None)) if d > 0 else (slice(1, None), slice(0, -1))
    out[tuple(dst)] = m[tuple(src)]
    return out


def erode(m, n):
    for _ in range(n):
        e = m.copy()
        for a in range(3):
            e &= _shift(m, a, 1) & _shift(m, a, -1)
        m = e
    return m


def dilate(m, n):
    for _ in range(n):
        e = m.copy()
        for a in range(3):
            e |= _shift(m, a, 1) | _shift(m, a, -1)
        m = e
    return m


def build_shards():
    """the body as a hollow shell (2 cubes thick, fired-clay inside) broken into 12 jagged pieces"""
    p = K.Rig(SHARDS, KS, PITCH, dict(PAL, white=WHITE))
    tmp = sculpt(p, p.part("Tmp", parent=None))
    body(tmp)
    g, keys = tmp.g.copy(), list(tmp.keys)
    del p.parts["Tmp"], p.__dict__["_sculpts"]["Tmp"]
    p.order.remove("Tmp")
    solid = g > 0
    core = erode(solid, 2)
    shell = solid & ~core
    keys.append("clayIn")
    g[shell & dilate(core, 1)] = len(keys) - 1                                          # the inside face colour
    lo = [tmp._lo(a) for a in range(3)]
    X, Y, Z = np.meshgrid(*[lo[a] + (np.arange(tmp.n[a]) + 0.5) * PITCH for a in range(3)], indexing="ij")
    th = np.arctan2(X, -Y)
    band = ((Z > 0.6 + 0.1 * np.sin(3 * th)).astype(int) + (Z > 1.7 + 0.2 * np.sin(4 * th + 1))
            + (Z > 2.95 + 0.2 * np.sin(3 * th + 2)) + (Z > 3.95 + 0.12 * np.sin(2 * th + 0.5)))
    count, off = np.array([1, 3, 3, 3, 2]), np.array([0, 0, math.pi / 3, 0, math.pi / 2])
    tw = th + 0.25 * np.sin(5 * Z + band) - off[band]
    sector = np.floor((tw % (2 * math.pi)) / (2 * math.pi / count[band])).astype(int) % count[band]
    label = np.concatenate([[0], np.cumsum(count)])[band] + sector
    n = 0
    for i in range(int(count.sum())):
        m = shell & (label == i)
        if m.sum() < 20:
            continue
        n += 1
        c = (float(X[m].mean()), float(Y[m].mean()), float(Z[m].mean()))
        sc = sculpt(p, p.part("Shard%02d" % n, parent=None, motion="shard", pivot=c))
        sc.keys = list(keys)
        sc.g = np.where(m, g, 0).astype(np.int16)
    return p


def render():
    os.makedirs(K.QA, exist_ok=True)
    S.new_scene()
    S.lights()
    cracks = list(STAGES)
    states = [("rest, cracks unlit", {c: UNLIT for c in cracks}, ()),
              ("stage 1, Rare", dict({c: UNLIT for c in cracks}, Crack1=RARITY["Rare"]), ()),
              ("stage 2, Epic", dict({c: RARITY["Epic"] for c in cracks}, Crack3=UNLIT), ()),
              ("stage 3, Legendary", {c: RARITY["Legendary"] for c in cracks}, ()),
              ("uncorked, Mythic", {c: RARITY["Mythic"] for c in cracks}, ("Cork",))]
    x = 0.0
    for label, glows, hide in states:
        root, obs, data = K.load(NAME, hide=hide, glows=glows)
        K.place(root, (x, 0, 0), yaw=-20)
        S.text(label, (x, -2, -0.7), 0.32)
        x += 4.2
    root, obs, data = K.load(SHARDS)
    c0 = Vector((0, 0, 1.3))
    for i, o in enumerate(obs):
        d = o.location - c0
        d = d / max(d.length, 1e-6)
        o.location += d * 0.9 + Vector((0, 0, 0.25))
        o.rotation_euler = (0.4 * math.sin(i * 1.7), 0.4 * math.cos(i * 2.3), 0.3 * math.sin(i))
    K.place(root, (x + 0.6, 0, 0), yaw=-20)
    S.text("shards (exploded)", (x + 0.6, -2, -0.7), 0.32)
    S.humanoid((-4.0, 0, 0), 0)
    K.ortho((9.5, 0, 1.6), 31, 3000, 780, elev=12)
    S.render_to(os.path.join(K.QA, "wind_jar.png"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    p = build_jar()
    emit_all(p)
    p.finish()
    data = K.annotate(NAME, rarity_colors=RARITY, unlit_crack=list(UNLIT), crack_stages=list(STAGES),
                      anchors={"Mouth": p.rbx((0, 0, 5.04)), "CorkTop": p.rbx((0, 0, 5.56)),
                               "Centre": p.rbx((0, 0, 2.3))},
                      note="Crack1-3 are glow pieces flush in the clay: never hide them (they would leave holes); "
                           "colour them unlit_crack (SmoothPlastic) until they glow, then Neon in the rarity colour, "
                           "stage by stage. Cork: Joint on the lip, pops up. Shards: the model WindJarShards, hidden "
                           "until the burst, each Joint at its centre.")
    K.report(data)
    S.new_scene()
    q = build_shards()
    emit_all(q)
    q.finish()
    sd = K.annotate(SHARDS, note="The WindJar body broken into hollow pieces, aligned with WindJar's Body at the same "
                                 "pivot. Show them and hide Body, Cork and the cracks at the burst.")
    K.report(sd)
    if "norender" not in argv:
        render()


if __name__ == "__main__":
    main()
