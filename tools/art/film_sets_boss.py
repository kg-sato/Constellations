"""The sets of the bosses' entrances (docs/BOSS_REVEALS.md, src/client/Cine/SetsBoss.luau). First the Aurora Wyrm: a frozen black sea with floes, a black rock with the crown of ice on it, as
tall as a tower (tools/art/boss_crown.py), and its home, a hall under the ice with pillars and ribs like a cathedral.
    python tools/art/turn.py tools/art/film_sets_boss.py [only=BossWyrm,...] [views]        -> assets/models/FilmSets/SetBoss.glb, .json
BossWyrm is the creature itself (assets/models/BeastsBoss/AuroraWyrm.glb, else the pet of today), its parts laid together by the hinge they turn on: BossWyrm_<Joint> the painted mesh,
_Glow<Joint> its light in its own colours (the film dims it), _GlowEyes, _GlowCrown, and _At<Joint>, a grain at each hinge, eye, the crown's tip and the mouth that the film reads and hides. BossRing is one ring of the same body,
the film threads a snake of them. The lens looks toward -Z."""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "beasts_boss")]
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S = T.S
ROOT = T.K.ROOT
TALL = 15                                                               # studs a unit of the creature's file: 120 high
F.section(8)
for name, c in dict(Rock=(27, 31, 58), RockM=(36, 42, 74), RockL=(50, 60, 98), Rime=(128, 164, 214), RimeD=(74, 104, 164), Hall=(44, 96, 158), HallM=(58, 122, 182), HallL=(104, 178, 220), HallD=(28, 62, 118),
                    HallW=(178, 232, 246)).items():
    F.tone(name, c)


class Raw(F.Set):
    """a set with meshes that are finished already: raw = [[part, corners, triangles, colours 0..1, normals]]"""

    def __init__(self, name, **kw):
        super().__init__(name, **kw)
        self.raw = []

    def built(self):
        return (super().built() if self.grids or self.items else []) + [[self.name + (("_" + p) if p else ""), *q] for p, *q in self.raw]


def flat(pieces, turn, scale=1.0):
    """pieces of beasts_voxel (V, F with four corners, C 0..255) as one mesh with flat sides: corners, triangles, colours, normals. turn = its axes into the game's"""
    v = np.concatenate([p["V"][np.asarray(p["F"])] for p in pieces]) @ np.array(turn, float).T * scale
    c = np.concatenate([p["C"][np.asarray(p["F"])] for p in pieces]) / 255
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    t = (np.array((0, 1, 2, 0, 2, 3)) + 4 * np.arange(len(v))[:, None]).reshape(-1, 3)
    return [v.reshape(-1, 3), t, np.clip(c.reshape(-1, 3), 0, 1), np.repeat(n, 4, 0)]


def grain(at, s=.05):
    """a tiny tetrahedron that marks a place"""
    v = np.array(((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)), float) * s + at
    return [v, np.array(((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2))), np.ones((4, 3)), np.tile((0, 1.0, 0), (4, 1))]


# ------------------------------------------------------------------------------------------------ the creature

def read(path):
    """name -> [corners, triangles, colours, normals] of a creature's .glb in the game's axes, each part where it stands"""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, blob = json.loads(b[20:20 + n]), b[28 + n:]

    def get(i):
        a = j["accessors"][i]
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        v = j["bufferViews"][a["bufferView"]]
        q = np.frombuffer(blob, {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
        return q / {5121: 255, 5123: 65535}[a["componentType"]] if a.get("normalized") else q
    out = {}
    for nd in j["nodes"]:
        if "mesh" in nd and not nd["name"].startswith("Grey_"):
            p = j["meshes"][nd["mesh"]]["primitives"][0]
            v, c, nor = (get(p["attributes"][k]).astype(float)[:, :3] for k in ("POSITION", "COLOR_0", "NORMAL"))
            out[nd["name"]] = [(v + nd.get("translation", (0, 0, 0))) * (-1, 1, -1), get(p["indices"]).astype(int).reshape(-1, 3), c, nor * (-1, 1, -1)]
    return out


JOINTS = ("Body", "Tail", "Tail2", "Chest", "Neck", "Head", "Jaw", "WingL", "WingR", "FinL", "FinR")


@T.model
def BossWyrm():
    path = next(p for d in ("BeastsBoss", "BeastsVoxel") if os.path.exists(p := os.path.join(ROOT, "assets", "models", d, "AuroraWyrm.glb")))
    about = json.load(open(path[:-3] + "json", encoding="utf-8"))
    info = {p["name"]: p for p in about["parts"]}
    m, got = Raw("BossWyrm"), {}
    for name, (v, f, c, n) in read(path).items():
        if name not in info or len(f) < 6 or name.startswith(("Lid", "Whisker")):
            continue
        joint = name
        while joint not in JOINTS:
            joint = info[joint]["parent"] or "Body"
        key = joint
        if info[name]["kind"] == "glow":
            c = np.tile(np.array(info[name]["glow_color"], float) / 255 * (.62 if "Fang" in name else 1), (len(v), 1))      # (pale as they are its fangs would burn white)
            key = "GlowEyes" if name.startswith("Eye") else "GlowCrown" if name == "HeadGlow" else "Glow" + joint
        got.setdefault(key, []).append((v * TALL, f, c, n))
    for key, rows in got.items():
        base = np.cumsum([0] + [len(r[0]) for r in rows])
        m.raw.append([key, np.concatenate([r[0] for r in rows]), np.concatenate([r[1] + b for r, b in zip(rows, base)]), np.concatenate([r[2] for r in rows]), np.concatenate([r[3] for r in rows])])
    for j in JOINTS:
        m.raw.append(["At" + j, *grain(np.array(info[j]["pivot_roblox"], float) * TALL)])
    for name, at in (("EyeL", info["EyeL"]["pivot_roblox"]), ("EyeR", info["EyeR"]["pivot_roblox"]), *((k, about.get("emit", {}).get(k, info["Head"]["pivot_roblox"])) for k in ("Crown", "Mouth"))):
        m.raw.append(["At" + name, *grain(np.array(at, float) * TALL)])
    return m


@T.model
def BossRing():
    """one ring of its body, 0 = its middle, its belly down, its front edge at -Z; 7.5 long, 10 to each side, a blade of ice on its back"""
    import AuroraWyrm as W
    W.LINE = np.array([(0, -20.0 + 3 * i, 40, 3.2) for i in range(22)])
    w = W.Wyrm()
    s = 20 + .8
    W.ring(w, "Body", s - 1.2, s + 1.2, np.random.default_rng(3), ("BodyGlow", (255, 255, 255)))
    m = Raw("BossRing")
    turn = ((1, 0, 0), (0, 0, 1), (0, -1, 0))
    for key, part in (("Body", ""), ("BodyGlow", "GlowBelly")):
        q = flat(W.pieces(w.cells[key], W.plain), turn, TALL * .2096)
        q[0] -= np.array((0, 40, -.8)) * TALL * .2096
        m.raw.append([part, *q])
    g = m.cubes(1, (-3, 8, -5), (3, 20, 6))
    for i, (z0, z1) in enumerate(((-3, 4), (-2, 4), (-1, 5), (0, 5), (1, 5), (2, 5), (3, 5))):
        g.put("RimeD" if i < 4 else "Rime", g.box((-1, 9 + 1.4 * i, z0), (1, 10.6 + 1.4 * i, z1)))
    return m


# ------------------------------------------------------------------------------------------------ the sea

@T.model
def BossCrown():
    """60 high, its foot at 0, its front to the lens (+Z)"""
    import boss_crown
    got = boss_crown.crown(60)
    turn = ((1, 0, 0), (0, 0, 1), (0, -1, 0))
    m = Raw("BossCrown")
    m.raw = [["", *flat(got["Ice"], turn)], ["GlowVein", *flat(got["Light"][:-1], turn)], ["GlowFire", *flat(got["Light"][-1:], turn)]]
    return m


@T.model
def BossRock():
    """the black rock: flat blocks in steps, rime on their edges. Its top lies at 10, the step before it, where he stands, at 6"""
    r = np.random.default_rng(5)
    m = F.Set("BossRock", studs=4, grow=1.4, reach=22)
    g = m.cubes(2, (-50, -10, -36), (50, 14, 42))
    slabs = [((-26, 26), (-18, 14), 10, "RockM"), ((-36, 30), (-24, 20), 6, "Rock"), ((-20, 22), (12, 28), 6, "RockM"), ((-44, 38), (-28, 26), 2, "Rock"), ((-30, 34), (20, 36), 2, "RockM"), ((-48, -30), (-10, 14), 4, "RockL"),
             ((26, 46), (-16, 8), 4, "RockM"), ((8, 40), (26, 40), 0, "Rock"), ((-24, -8), (-14, -4), 12, "RockL"), ((14, 26), (-16, -8), 12, "RockM")]
    for (x0, x1), (z0, z1), y, k in slabs:
        g.put(k, g.box((x0, -10, z0), (x1, y, z1)) & (g.a == 0))
    F.blocks(g, g.has("Rock"), ("Rock", "RockM", "Rock", "RockL"), 12, 3)
    top = g.top()
    edge = top & ~(np.roll(top, 1, 0) & np.roll(top, -1, 0) & np.roll(top, 1, 2) & np.roll(top, -1, 2))
    g.put("RimeD", edge & (g.Y > 1) & (r.random(g.n) < .8))
    g.put("Rime", top & (g.Y > 1) & (T.K.noise(g.X / 9, g.Y / 9, g.Z / 9, 4) > .62))
    return m


def floe(g, pts, top, r):
    on = g.poly(pts, -4, top, axis=1)
    g.put("RimeD", on)
    g.put("Hall", on & (g.Y < 0))
    g.put("Rime", on & (g.Y > top - 2))
    g.put("HallW", on & (g.Y > top - 2) & (T.K.noise(g.X / 7, 0 * g.Y, g.Z / 7, r) > .5))


SHEET = [(-22, -8), (-14, -16), (2, -14), (12, -18), (24, -8), (20, 6), (22, 12), (6, 16), (-6, 12), (-18, 14), (-26, 4)]


@T.model
def BossFloe():
    m = F.Set("BossFloe", studs=4, grow=1.1, reach=8)
    floe(m.cubes(2, (-28, -4, -20), (28, 6, 20)), SHEET, 2, 1)
    return m


@T.model
def BossFloeSmall():
    m = F.Set("BossFloeSmall", studs=4, grow=1.1, reach=8)
    g = m.cubes(2, (-14, -4, -12), (14, 6, 12))
    floe(g, [(-10, -4), (-2, -10), (8, -8), (12, 2), (4, 10), (-8, 8)], 2, 6)
    g.put("Rime", g.box((-4, 2, -4), (2, 4, 2)))
    return m


def half(name, side):
    def build():
        m = F.Set(name, studs=4, grow=1.1, reach=8)
        g = m.cubes(2, (-28, -4, -20), (28, 6, 20))
        floe(g, SHEET, 4, 2)
        g.cut((g.X + 4 * np.sin(g.Z / 4) + 2 > 0) == (side < 0))
        return m
    build.__name__ = name
    return T.model(build)


half("BossFloeA", -1)
half("BossFloeB", 1)


@T.model
def BossBerg():
    """a mountain of ice far off, no more than its outline"""
    m = F.Set("BossBerg", grow=1.1, reach=30)
    g = m.cubes(6, (-90, -12, -36), (90, 90, 36))
    for x, w, h, z in ((-50, 52, 34, 0), (-14, 44, 66, 4), (16, 36, 84, -6), (48, 50, 44, 2), (72, 34, 22, -8)):
        n = max(h // 12, 1)
        for i in range(n):
            u = i / n
            g.put(("RockL", "RimeD", "RockL")[i % 3], g.box((x - w / 2 * (1 - .8 * u) + 6 * u, -12, z - 24 * (1 - .7 * u)), (x + w / 2 * (1 - .8 * u) + 6 * u, h * (i + 1) / n, z + 24 * (1 - .7 * u))) & (g.a == 0))
    g.put("Rime", g.top() & (g.Y > 6))
    return m


# ------------------------------------------------------------------------------------------------ its home

@T.model
def BossFloor():
    """the ground of the hall: long plates of ice, light in the joints"""
    m = F.Set("BossFloor", studs=4, grow=1.15, reach=16)
    g = m.cubes(2, (-150, -6, -170), (150, 6, 140))
    x, z = np.arange(g.n[0]) * 2 - 149.0, np.arange(g.n[2]) * 2 - 169.0
    x, z = np.meshgrid(x, z, indexing="ij")
    dice, edge = F.slabs(x, z, (14, 30), (14, 26), 7)
    high = np.where(dice[..., 0] > .86, 2.0, 0.0)
    high[(np.abs(x) < 44) & (z > -110)] = 0
    key = np.array(("Hall", "HallM", "HallD", "HallM"), object)[(dice[..., 1] * 4).astype(int)]
    seam = edge & (T.K.noise(x / 26, 0 * x, z / 26, 5) > .5)
    high[seam] = -2
    F.land(g, high, key)
    q = m.cubes(2, (-150, -2, -170), (150, 0, 140), at=(0, -.9, 0))
    q.put("GlowSeam", seam[:, None, :] & np.ones(q.n, bool))
    return m


@T.model
def BossPillar():
    """a bundle of shafts of ice, 138 high, that opens to its ribs; a vein of light up its front (+Z) and the side toward the middle (+X)"""
    m = F.Set("BossPillar", grow=1.3, reach=30)
    g = m.cubes(3, (-21, -3, -21), (21, 141, 21))
    x, y, z = np.abs(g.X), g.Y, np.abs(g.Z)
    core = (np.maximum(x, z) < 8) & (y < 138)
    F.blocks(g, core, ("Hall", "HallM"), 15, 2)
    g.put("HallL", (np.hypot(x - 8, z - 8) < 4.4) & (y < 138))
    for lo, hi, r in ((-3, 6, 18), (6, 12, 15), (12, 15, 12), (66, 72, 13), (120, 126, 14), (126, 132, 17), (132, 138, 20)):
        on = (y >= lo) & (y < hi) & (np.maximum(x, z) < r) & (x + z < 1.6 * r)
        g.put("HallM" if hi - lo > 5 else "HallL", on)
        g.put("HallW", on & (y > hi - 3))
    g.cut(core & (g.Z > 5) & (x < 2) & (y > 18) & (y < 114) & ((y < 63) | (y > 75)))
    g.cut(core & (g.X > 5) & (z < 2) & (y > 18) & (y < 114) & ((y < 63) | (y > 75)))
    v = m.cubes(3, (-21, 0, -21), (21, 141, 21), at=(-1.4, 0, -1.4))
    on = (v.Y > 18) & (v.Y < 114) & ((v.Y < 63) | (v.Y > 75))
    v.put("GlowVein", on & (((v.Z > 5) & (v.Z < 9) & (np.abs(v.X) < 2)) | ((v.X > 5) & (v.X < 9) & (np.abs(v.Z) < 2))))
    return m


@T.model
def BossRib():
    """a pointed arch from pillar to pillar, 0 = the middle between them, its springing at 0, 164 wide"""
    m = F.Set("BossRib", grow=1.3, reach=24)
    g = m.cubes(4, (-96, -8, -8), (96, 112, 8))
    x, y = np.abs(g.X), g.Y
    d = np.hypot(x + 38, y + 4)                                         # each half is a piece of a ring whose middle lies beyond the other side
    on = (d > 114) & (d < 126) & (y > -8)
    F.blocks(g, on & (np.abs(g.Z) < 8), ("HallM", "Hall", "HallL"), 14, 4)
    g.cut(on & (d < 118) & (np.abs(g.Z) > 4))
    g.put("HallW", on & (d > 122) & (np.abs(g.Z) < 8))
    g.put("HallL", (x < 7) & (y > 98) & (y < 112) & (np.abs(g.Z) < 8))
    return m


if __name__ == "__main__":
    T.run("Boss")
