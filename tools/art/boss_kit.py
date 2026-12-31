"""What every boss needs of its set (docs/BOSS_FILMS.md): its body and its sign as puppets for Cine/BossStage.luau, and Raw, a set that takes finished meshes. The models of its place and its
home stand in a file of its own, tools/art/boss_sets/<Id>.py, which begins like this:
    import boss_kit as B
    F, T, S = B.F, B.T, B.S
    @B.model                                    # every name begins with the Id: all packs lie in one folder in the game
    def BlizzardTitanWall(): ...
    B.body("BlizzardTitan")                     # -> <Id>Body
    B.sign("BlizzardTitan", 60)                 # -> <Id>Sign, its light one part (GlowSign); or B.folding(...) for one that moves
A puppet's parts are called <Model>_<What>__<Joint>[__<More>]:  P the painted mesh, Glow its light in its own colours, GlowEyes, GlowCrown (the film dims the three apart), and grains that the film reads
and takes out: At__Joint__Parent its hinge, Mk__Joint__Name a place on it (Mouth, Crown, HandL ..., EyeL ..., Tip1 to Tip7 the points of its crown from its right to its left), Ax__Joint__74 the axis
it folds about and by how many degrees."""
import importlib
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "beasts_boss")]
import numpy as np  # noqa: E402

import film_kit as F  # noqa: E402
import setkit as T  # noqa: E402

S, model = T.S, T.model
ROOT = T.K.ROOT
TURN = ((1, 0, 0), (0, 0, 1), (0, -1, 0))                               # a creature file's axes (x its left, -y its front, z up) as a sign stands in the film: its front to the lens, +Z


class Raw(F.Set):
    """a set with meshes that are finished already: raw = [[part, corners, triangles, colours 0..1, normals]]"""

    def __init__(self, name, **kw):
        super().__init__(name, **kw)
        self.raw = []

    def built(self):
        return (super().built() if self.grids or self.items else []) + [[self.name + (("_" + p) if p else ""), *q] for p, *q in self.raw]


def flat(pieces, turn=TURN, scale=1.0):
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


def creature(pid):
    """the script that builds the creature (tools/art/beasts_boss/<Id>.py): its rings, blades and tones for more pieces of the same body"""
    return importlib.import_module(pid)


def _joined(m, got):
    for key, rows in got.items():
        base = np.cumsum([0] + [len(r[0]) for r in rows])
        m.raw.append([key, np.concatenate([r[0] for r in rows]), np.concatenate([np.asarray(r[1]) + b for r, b in zip(rows, base)]), np.concatenate([r[2] for r in rows]), np.concatenate([r[3] for r in rows])])


def _tips(v, foot, most=7):
    """the points of a crown: the highest places that stand apart from each other, from its right to its left"""
    v, wide, out = v[v[:, 1] > foot], np.ptp(v[:, 0]), []
    while len(v) and len(out) < most:
        p = v[v[:, 1].argmax()]
        out.append(p)
        v = v[np.abs(v[:, 0] - p[0]) > .12 * wide]
        v = v[[not any(abs(q[0] - o[0]) < .15 * wide for o in out) for q in v]] if len(v) else v
    return sorted(out, key=lambda p: p[0])


def body(pid, tall=15, crown=("HeadGlow", "CrownGlow", "HaloGlow"), fangs=.62, name=None):
    """<Id>Body out of assets/models/BeastsBoss/<Id>.glb: what turns on one hinge is one mesh. tall = studs a unit of the file (8 units high = 120), crown = the parts whose light belongs to its
    crown, fangs = how bright fangs of light burn (pale as they are they would burn white)"""
    def build():
        path = os.path.join(ROOT, "assets", "models", "BeastsBoss", pid + ".glb")
        about = json.load(open(path[:-3] + "json", encoding="utf-8"))
        info = {p["name"]: p for p in about["parts"]}
        joints = [n for n, p in info.items() if n == "Body" or p["kind"] == "part" and p["tris"] >= 6]

        def on(n):
            while n not in joints:
                n = info[n]["parent"] or "Body"
            return n
        m, got = Raw(name or pid + "Body"), {}
        for n, (v, f, c, nor) in read(path).items():
            if n not in info or len(f) < 6 or n.startswith(("Lid", "Whisker")):
                continue
            key = "P"
            if info[n]["kind"] == "glow":
                c = np.tile(np.array(info[n]["glow_color"], float) / 255 * (fangs if "Fang" in n else 1), (len(v), 1))
                key = "GlowEyes" if n.startswith("Eye") else "GlowCrown" if n in crown else "Glow"
            got.setdefault(key + "__" + on(n), []).append((v * tall, f, c, nor))
        _joined(m, got)
        for j in joints:
            m.raw.append(["At__%s__%s" % (j, on(info[j]["parent"]) if info[j]["parent"] else "")] + grain(np.array(info[j]["pivot_roblox"], float) * tall))
        places = {n: (on(about.get("emit_on", {}).get(n) or "Head"), at) for n, at in about.get("emit", {}).items()}
        places.update({n[:-4]: (on(n), p["pivot_roblox"]) for n, p in info.items() if n.startswith("Eye") and n.endswith("Glow")})
        lit = next((n for n in crown if n in info), None)
        if lit:                                                          # the points that a stroke can hit
            j = on(lit)
            v = np.concatenate([r[0] for k, rows in got.items() if k.endswith("__" + j) for r in rows]) / tall
            low = info[lit]["bbox_center_roblox"][1] if "bbox_center_roblox" in info[lit] else np.median(v[:, 1])
            places.update({"Tip%d" % (i + 1): (j, p) for i, p in enumerate(_tips(v, low))})
        for n, (j, at) in places.items():
            m.raw.append(["Mk__%s__%s" % (j, n)] + grain(np.array(at, float) * tall))
        return m
    build.__name__ = name or pid + "Body"
    return T.model(build)


def sign(pid, high, split=None):
    """<Id>Sign out of tools/art/beasts_boss/sign_<Id>.py, crown(high): one painted mesh and its light, GlowSign. split = how its light comes apart: {name: slice of its pieces}"""
    def build():
        got = importlib.import_module("sign_" + pid).crown(high)
        m = Raw(pid + "Sign")
        m.raw.append(["", *flat([p for k, q in got.items() if k != "Light" for p in q])])
        for n, part in (split or {"GlowSign": slice(None)}).items():
            m.raw.append([n, *flat(got["Light"][part])])
        return m
    build.__name__ = pid + "Sign"
    return T.model(build)


def folding(name, shut, before, after, loose=()):
    """a sign that moves: shut = {part: (pieces, is it light, hinge, parent or None)} in the axes of the creature files, before and after = {part: its frame (3 x 3)} as it stands there and when it
    has opened. Ax grains say how each joint turns to get there (BossStage: boss.Fold(u)); a part without a frame goes with its parent. loose = lights that are
    joints of their own, so that the film can make them smaller or take them away"""
    def build():
        m, got, M = Raw(name), {}, np.array(TURN, float)
        solid = {n for n, q in shut.items() if not q[1] or n in loose}

        def on(n):
            return n if n in solid else on(shut[n][3])

        def whole(n):                                                    # how far all that hangs on n has turned at the end
            return M @ np.array(after[n]) @ np.array(before[n]).T @ M.T if n in before else whole(on(shut[n][3])) if shut[n][3] else np.eye(3)
        for n, (pieces, lit, _, _) in shut.items():
            got.setdefault(("Glow" if lit else "P") + "__" + on(n), []).append(flat(pieces))
        _joined(m, got)
        for n in solid:
            up, at = shut[n][3], M @ np.array(shut[n][2], float)
            if n in loose:                                               # it grows and shrinks about its own middle
                v = flat(shut[n][0])[0]
                at = (v.min(0) + v.max(0)) / 2
            m.raw.append(["At__%s__%s" % (n, on(up) if up else "")] + grain(at))
            r = (whole(on(up)).T if up else np.eye(3)) @ whole(n)
            deg = np.degrees(np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1)))
            if deg > 2:
                ax = np.array((r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]))
                m.raw.append(["Ax__%s__%d" % (n, round(deg))] + grain(at + ax / np.linalg.norm(ax) * 5))
        return m
    build.__name__ = name
    return T.model(build)
