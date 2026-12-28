"""setkit (2026-12-23): the sets of the wings' cutscenes (docs/SET_FILMS.md). softkit's round-edged toy shapes and filmkit's grids of cubes in
one pack of models, with the block clouds' soft light painted into every corner (relight.py), so nothing here needs a picture. Headless Blender
4.3 only. A pack is a script of its own:

    import setkit as T
    S, K = T.S, T.K                     # softkit: rbox plate rounded lathe hoop loft tube ball bezier blade wing prism turn; filmkit: the grids
    T.paint("ice", (150, 206, 246), (226, 246, 255))                    # its colour at the foot and at the head of a shape
    @T.model
    def IceEgg():
        m = T.Set("IceEgg")                                             # game axes and studs; its 0, 0, 0 is the model's pivot in the game
        m.add(S.lathe([(0, 0), (6, 3), (7, 8), (4, 14), (0, 16)], n=10), "ice")
        m.add(S.rbox((2, 5, 2), .5), "ice", at=(8, 2, 0), rot=(0, 20, 8))
        m.add(S.ball((3, 3, 3)), "glow", at=(0, 7, 0), part="GlowCore")
        g = m.grid(4, (-60, -20, -60), (60, 0, 60), Snow=(222, 236, 255))    # a big mass out of cubes
        g.put("Snow", g.ell((0, -30, 0), (60, 30, 60)))
        return m
    if __name__ == "__main__":
        T.run("Phoenix")

    "<blender.exe>" -b --factory-startup -t 4 -P tools/art/wing_sets_phoenix.py -- [only=IceEgg,Nest] [views]
All of the pack is written to assets/models/FilmSets/SetPhoenix.glb and .json; with only= the other models are taken as they were built last. views =
three looks at each model built now, with a player beside it: qa/lab/models/<Pack>_<Model>.jpg.
part="": the painted mesh <Model>. "Glow...": <Model>_Glow..., Neon in the game, whose colour the film sets (paint "glow" = plain white). "Tint...": near
white, the film sets its colour. Any other name: painted, a mesh of its own, so the film can move or hide it (Sets.Parts(model, name)); its pivot is the
model's. T.Set(name, loose=True): the parts come apart in the film, so what lies inside another part stays and none shades another.
A mesh may have 20,000 triangles; a set should stay under 60,000 in view."""
import msvcrt
import os
import pickle
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blockkit as B  # noqa: E402
import filmkit as K  # noqa: E402
import relight as L  # noqa: E402
import softkit as S  # noqa: E402

TMP, VIEWS = os.path.join(K.QA, "tmp"), os.path.join(K.ROOT, "qa", "lab", "models")
MODELS = {}
SHOWN = {"Glow": (120, 220, 255), "Tint": (206, 214, 236)}              # in the previews only


def paint(name, foot, head, shade=S.COOL):
    S.PAINT[name] = dict(foot=foot, head=head, shade=shade)


paint("glow", (255, 255, 255), (255, 255, 255))
paint("tint", (222, 222, 232), (255, 255, 255))


def model(fn):
    MODELS[fn.__name__] = fn
    return fn


class Set(S.Model):
    def __init__(self, name, loose=False, grow=2.2, least=1800, reach=36):
        """grow = up to how many times its triangles the light may cost; reach = how far, in studs, a corner looks for what shades it"""
        super().__init__(name, loose)
        self.grids, self.grow, self.least, self.reach = [], grow, least, reach

    def grid(self, cell, lo, hi, **paints):
        """a filmkit Grid of cubes `cell` studs wide; paints: Key=(r, g, b); keys that start with Glow or Tint become meshes of their own"""
        g = K.Grid(cell, lo, hi)
        self.grids.append((g, {k: K.S.ramp(c) for k, c in paints.items()}))
        return g

    def meshes(self):
        """[[part, corners, triangles, colours 0..1, normals]], one colour a corner, without the light"""
        got = {}

        def put(part, v, t, c, n):
            got.setdefault(part, []).append((v[t.reshape(-1)], c, n))
        for v, t, n, it in self.tris():
            if len(t):
                u = v @ it["up"] / np.linalg.norm(it["up"])
                u = ((u - u.min()) / max(np.ptp(u), 1e-6))[:, None]
                foot, head = it["tone"] or (S.PAINT[it["paint"]]["foot"], S.PAINT[it["paint"]]["head"])
                c = (np.array(foot, float) + (np.array(head, float) - np.array(foot, float)) * u) / 255
                put(it["part"], v, np.asarray(t), c[np.asarray(t).reshape(-1)], n.reshape(-1, 3))
        for g, pal in self.grids:
            for key, faces in g.quads(pal, False).items():
                q = np.array([f[0] for f in faces], float)
                nor = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
                nor /= np.linalg.norm(nor, axis=1)[:, None]
                col = np.array([f[1] for f in faces], float) / 255
                t = (np.array((0, 1, 2, 0, 2, 3)) + 4 * np.arange(len(q))[:, None]).reshape(-1, 3)
                put(key, q.reshape(-1, 3), t, np.repeat(col, 6, 0), np.repeat(nor, 6, 0))
        out = []
        for part, rows in got.items():
            v, c, n = (np.concatenate([r[i] for r in rows]) for i in range(3))
            both, at = np.unique(np.round(np.hstack([v, n, c]), 4), axis=0, return_inverse=True)
            f = at.reshape(-1, 3)
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
            out.append([part, both[:, :3], f, both[:, 6:], both[:, 3:6]])
        return out

    def built(self):
        """the same with the soft light in the colours: [(mesh name, corners, triangles, colours, normals)]"""
        out, plain = [], self.meshes()
        lit = [m for m in plain if not m[0].startswith("Glow")]
        for group in [[m] for m in lit] if self.loose else [lit]:
            if not group:
                continue
            size, old = np.ptp(np.vstack([m[1] for m in group]), axis=0).max(), sum(len(m[2]) for m in group)
            most = size / 40
            while True:
                fine = [B.split(m[1:], most) for m in group]
                if sum(len(m[1]) for m in fine) <= max(old * self.grow, self.least) and max(len(m[1]) for m in fine) < 19900 or most > size:
                    break
                most *= 1.12
            for m, (v, f, c, n), how in zip(group, fine, L.light(fine, min(max(size * .16, 2), self.reach))):
                out.append([m[0], v, f, np.clip(c * how, 0, 1), n])
        out += [m for m in plain if m[0].startswith("Glow")]
        for m in out:
            assert len(m[2]) < 20000, f"{self.name} {m[0]}: {len(m[2])} triangles, 20,000 is the most a mesh may have"
            m[0] = self.name + (("_" + m[0]) if m[0] else "")
        return out


def glb(path, meshes):
    """the pack's file. The game's import turns a model half round, so x and z are written with the other sign"""
    turned = np.array((-1, 1, -1.0))
    j = {"asset": {"version": "2.0", "generator": "setkit"}, "scene": 0, "scenes": [{"nodes": list(range(len(meshes)))}], "nodes": [], "meshes": [],
         "materials": [{"name": "Col", "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": .6}}], "accessors": [], "bufferViews": []}
    blob = bytearray()
    for i, (name, v, f, c, n, *uv) in enumerate(meshes):
        at = {"POSITION": L.put(j, blob, v * turned, 5126, "VEC3", 34962), "NORMAL": L.put(j, blob, n * turned, 5126, "VEC3", 34962), "COLOR_0": L.put(j, blob, c, 5126, "VEC3", 34962)}
        if uv:                                                           # film_kit's studs
            at["TEXCOORD_0"] = L.put(j, blob, uv[0], 5126, "VEC2", 34962)
        j["nodes"].append({"name": name, "mesh": i})
        j["meshes"].append({"name": name, "primitives": [{"attributes": at, "indices": L.put(j, blob, f.reshape(-1, 1), 5125, "SCALAR", 34963), "material": 0}]})
    j["buffers"] = [{"byteLength": len(blob)}]
    L.write(path, j, blob)


def about(meshes):
    parts = {}
    for name, v, f, _, _, *uv in meshes:
        v = v[np.unique(f)]
        lo, hi = v.min(0), v.max(0)
        parts[name] = {"tris": len(f), "centre": [round(float(x), 4) for x in (lo + hi) / 2], "size": [round(float(x), 4) for x in hi - lo], "glow": "_Glow" in name, **({"stud": "painted"} if uv else {})}
    return {"parts": parts, "tris": sum(p["tris"] for p in parts.values())}


def show(pack, name, meshes, zoom=1.0):
    """three looks at a model in a light like the game's, one picture"""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    K._mats.clear()
    for part, v, f, c, n, *_ in meshes:
        me = bpy.data.meshes.new(part)
        me.from_pydata([(-x, z, y) for x, y, z in v], [], f.tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        tail = part[len(name) + 1:]
        if tail[:4] in SHOWN:
            c = c * (np.array(SHOWN[tail[:4]]) / 255)
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        a.data.foreach_set("color", np.hstack([np.clip(c[f.reshape(-1)], 0, 1), np.ones((f.size, 1))]).ravel())
        me.normals_split_custom_set([(-n[i][0], n[i][2], n[i][1]) for i in f.reshape(-1)])
        ob = bpy.data.objects.new(part, me)
        m = K.material("Col" if tail[:4] != "Glow" else "Plain" + tail)
        if tail[:4] == "Glow":
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*((np.array(SHOWN["Glow"]) / 255) ** 2.2), 1), 1.0
        me.materials.append(m)
        bpy.context.scene.collection.objects.link(ob)
    v = np.vstack([m[1] for m in meshes])
    lo, hi = v.min(0), v.max(0)
    c, big = (lo + hi) / 2, float(np.linalg.norm(hi - lo))
    man = Set("Man").add(S.rbox((2, 4, 1), .2), "navy", at=(0, 2, 0)).add(S.rbox((1.2, 1.2, 1.2), .3), "ivory", at=(0, 4.7, 0))
    for part, v, f, col, n in man.built():
        me = bpy.data.meshes.new("man")
        me.from_pydata([(-(x + hi[0] + 3), z + c[2], y + lo[1]) for x, y, z in v], [], f.tolist())
        me.materials.append(K.material("Col"))
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        a.data.foreach_set("color", np.hstack([col[f.reshape(-1)], np.ones((f.size, 1))]).ravel())
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("man", me))
    K.stage()
    files = []
    for i, d in enumerate(((-.5, .3, -1), (.95, .45, -.55), (.35, .6, 1))):
        d = np.array(d) / np.linalg.norm(d)
        files.append(os.path.join(TMP, f"{pack}_{name}_{i}.jpg"))
        K.shoot(files[-1], c + d * big * 1.75 / zoom, c, 45, (720, 640))
    os.makedirs(VIEWS, exist_ok=True)
    out = os.path.join(VIEWS, f"{pack}_{name}.jpg")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", *[a for f in files for a in ("-i", f)], "-filter_complex", "hstack=inputs=3", "-q:v", "3", out], check=False)
    print("VIEW", out, flush=True)


FFMPEG = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe")


def turn():
    """two builds at a time are what this PC has room for beside Studio; Windows gives the slot back when the process ends"""
    slots = [open(os.path.join(TMP, f"slot{i}.lock"), "w") for i in range(2)]
    while True:
        for f in slots:
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                return f
            except OSError:
                pass
        time.sleep(1)


def run(pack):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = [n for a in args if a.startswith("only=") for n in a[5:].split(",")]
    assert set(only) <= set(MODELS), f"no such model: {set(only) - set(MODELS)}"
    os.makedirs(TMP, exist_ok=True)
    slot = turn()  # noqa: F841  held until the process ends
    keep = os.path.join(TMP, f"{pack}.pkl")
    had = pickle.load(open(keep, "rb")) if os.path.exists(keep) else {}
    done = {}
    for name, fn in MODELS.items():
        if only and name not in only and name in had:
            done[name] = had[name]
            continue
        m = fn()
        assert m.name == name, f"{name} builds a model called {m.name}"
        done[name] = m.built()
        info = about(done[name])
        lo = [min(p["centre"][i] - p["size"][i] / 2 for p in info["parts"].values()) for i in range(3)]
        hi = [max(p["centre"][i] + p["size"][i] / 2 for p in info["parts"].values()) for i in range(3)]
        print("MODEL %-16s %6d tris  %s .. %s  %s" % (name, info["tris"], np.round(lo, 1).tolist(), np.round(hi, 1).tolist(), {k[len(name) + 1:] or "painted": p["tris"] for k, p in info["parts"].items()}), flush=True)
        if "views" in args:
            show(pack, name, done[name])
    pickle.dump(done, open(keep, "wb"))
    path = os.path.join(K.OUT, "Set" + pack)
    glb(path + ".glb", [m for ms in done.values() for m in ms])
    with open(path + ".json", "w", encoding="utf-8", newline="\n") as fh:
        K.json.dump({"pack": pack, "models": {n: about(ms) for n, ms in done.items()}}, fh, indent=1)
    print("PACK", pack, os.path.getsize(path + ".glb") // 1024, "KB,", len(done), "models,", sum(about(ms)["tris"] for ms in done.values()), "triangles", flush=True)
