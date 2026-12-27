"""Pictures of the folding wings without Studio.
python tools/art/turn.py tools/art/fold_film.py <Id> <out.png> fold          the pair at five shares folded, from five sides
... <Id> <out.png> beats [style ...]          one beat of every style (Flight/WingStyles.luau) in eight pictures, as the player's camera sees it
... <Id> <out.png> whole                      the pair folding in five steps from three sides, then a beat of its own style
... <Id> <out.png> play <scene[@from-to[/view]] ...>          scenes of tools/fold_check.py played by the real driver, ten pictures each
As a module (sheet): rows of pictures of any poses."""
import os, pathlib, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "art")]
import fold_check as fc  # noqa: E402
import voxel_wings as vw  # noqa: E402

VIEW = {"back": ((0, 0.12, 1), (0, 1, 0)), "front": ((0, 0.05, -1), (0, 1, 0)), "side": ((1, 0.08, 0.15), (0, 1, 0)), "back34": ((0.75, 0.4, 0.85), (0, 1, 0)), "top": ((0, 1, 0.3), (0, 0, -1)),
        "chase": ((0, -0.6, 0.82), (0, 0.574, 0.819)), "chaseside": ((1, -0.3, 0.35), (0, 0.574, 0.819))}     # the last two: in the air he lies 55 degrees forward


def rows_to_blender(V):
    return np.stack([-V[..., 0], V[..., 2], V[..., 1]], -1)                                    # torso -> Blender


class Stage:
    def __init__(self, P, size=420):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mat, self.obs, parts = vw.vc_material(), {}, []
        glow = {p["name"]: None if p.get("vertex_colors") else p.get("glow_color") for p in P["info"]["parts"]}      # (glass is shown solid)
        for n, m in P["mesh"].items():
            me = bpy.data.meshes.new(n)
            F = m["F"][:, ::-1]                                                                # the way to Blender turns the faces over
            me.from_pydata(rows_to_blender(m["V"]).tolist(), [], F.tolist())
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            me.color_attributes.active_color = ca
            C = m["C"] / (65535 if m["C"].max() > 1.01 else 1)
            ca.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel())
            me.uv_layers.new(name="UVMap")
            me.materials.append(mat)
            ob = bpy.data.objects.new(n, me)
            bpy.context.scene.collection.objects.link(ob)
            self.obs[n] = ob
            parts.append(dict(ob=ob, name=n, kind="glow" if glow.get(n) else "segment", glow_color=glow.get(n)))
        self.body = vw.render_setup(parts, {})
        sc = self.sc = bpy.context.scene
        sc.eevee.taa_render_samples = 8
        sc.render.resolution_x = sc.render.resolution_y = size
        cam = self.cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.data.type, cam.data.clip_end = "ORTHO", 300
        sc.collection.objects.link(cam)
        sc.camera = cam
        self.n, self.tmp = 0, str(ROOT / "qa" / "tmp" / "fold_tmp")
        os.makedirs(self.tmp, exist_ok=True)

    def put(self, posed, i=0):
        for n, ob in self.obs.items():
            V = posed[n]
            ob.data.vertices.foreach_set("co", rows_to_blender(V[min(i, len(V) - 1)]).ravel())
            ob.data.update()

    def shot(self, view, width=17, at=(0, 0.6, 0.4), ground=False):
        d, up = (Vector((-v[0], v[2], v[1])) for v in (VIEW[view] if isinstance(view, str) else view))
        d.normalize()
        z, x = d, up.cross(d).normalized()
        M = Matrix((x, z.cross(x), z)).transposed().to_4x4()
        self.cam.matrix_world = Matrix.Translation(Vector((-at[0], at[2], at[1])) + d * 80) @ M
        self.cam.data.ortho_scale = width
        self.n += 1
        self.sc.render.filepath = os.path.join(self.tmp, f"{os.getpid()}_{self.n}.png")
        bpy.ops.render.render(write_still=True)
        return self.sc.render.filepath


def sheet(rows, out):
    out = os.path.abspath(out)                                                                 # Blender drops a picture with a relative path without a word
    os.makedirs(os.path.dirname(out), exist_ok=True)
    vw.grid_sheet(rows, out, "JPEG" if out.endswith("jpg") else "PNG")
    print("PICTURE", out)
    for r in rows:
        for p in r:
            os.remove(p)


def row(st, P, T, idx, view, width, at):
    V = fc.skin(P, {side: t[idx] for side, t in T.items()})
    out = []
    for i in range(len(idx)):
        st.put(V, i)
        out.append(st.shot(view, width, at))
    return out


FLIGHT = ("chase", 19, (0, 0.6, 0.4))
WIDE = {"stand": ("back34", 11, (0, -0.5, 0.4)), "walk": ("back34", 11, (0, -0.5, 0.4)), "run": ("back34", 12, (0, -0.2, 0.4))}

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    P = fc.load(a[0])
    st = Stage(P, 420 if a[2] == "fold" else 300)
    rows = []
    if a[2] == "fold":
        rows = [[] for _ in range(5)]
        for p in (0, 0.25, 0.5, 0.75, 1):
            st.put(fc.skin(P, fc.still(P, p)))
            for r, v in zip(rows, ("back", "side", "back34", "front", "top")):
                r.append(st.shot(v, 17 if p < 0.7 else 10, (0, 0.6 if p < 0.7 else -0.8, 0.4)))
    if a[2] == "picture":                           # as the shops show it (Kit.wingPicture)
        k = P["skel"]["Picture"]
        for w in P["skel"]["Wings"]:
            w["Spread"][0] += k["Flap"] * w["Gain"]
        for ob in st.body if isinstance(st.body, (list, tuple)) else [st.body]:
            if ob:
                ob.hide_render = True
        st.put(fc.skin(P, fc.still(P, 0)))
        rows = [[st.shot(((0.34, -0.1, 0.94), (0, 1, 0)), 1.2 * max(k["Wide"], k["High"] - k["Low"]), (0, (k["Low"] + k["High"]) / 2, 0.4))]]
    if a[2] == "tucked":                            # standing and half way through a step, as the game's camera sees him
        got = fc.play(P, 'play(nil, 60, 3, some("stand", "walk"))')
        rows = [[]]
        for name, i in (("stand", 20), ("walk", 30)):
            st.put(fc.skin(P, got[name][1]), i)
            rows[0].append(st.shot(((0, 0.27, 1), (0, 1, 0)), 11, (0, 0, 0.4)))
    if a[2] == "whole":
        rows = [[], [], []]
        for p in np.linspace(0, 1, 8):
            st.put(fc.skin(P, fc.still(P, p)))
            for r, v in zip(rows, ("back", "side", "back34")):
                r.append(st.shot(v, 16, (0, 0.6, 0.4)))
    if a[2] in ("beats", "whole"):
        for name in [P["skel"]["Style"]] if a[2] == "whole" else a[3:] or ("dragon", "falcon", "hummingbird", "glider", "moth", "owl", "jet", "phoenix", "thrust", "third", "manta", "seraph"):
            got = fc.play(P, """local S = modules.WingStyles local st = S.Vary(S.Styles["%s"], %s and SKELETON.Tune or {}) -- its own style with its own changes, any other as it stands
st.Glide = if st.Glide then { Beats = { 99, 99 }, Secs = { 1, 1 }, Pose = st.Glide.Pose } else nil S.Styles.film = st
local at0 = nil
play("film", 240, 1, { { "warm", 2.2 + 2 / st.Hz, function() return { Mode = "fly", Fast = 0.3 } end }, { "beat", 1 / (st.Hz * (1 - 0.09 * st.Work)), function() return { Mode = "fly", Fast = 0.3 } end } })""" % (name, "true" if name == P["skel"]["Style"] else "false"))
            t, T = got["beat"]
            rows.append(row(st, P, T, np.linspace(0, len(t) * 7 / 8, 8).astype(int), *FLIGHT))
    elif a[2] == "play":
        want = [w.split("/") for w in a[3:]]
        order = ", ".join('"%s"' % n for n in dict.fromkeys(w[0].split("@")[0] for w in want))
        got = fc.play(P, "play(nil, 60, 1, some(%s))" % order)
        for w in want:
            name, _, span = w[0].partition("@")
            t, T = got[name]
            lo, hi = (float(x) for x in span.split("-")) if span else (0, t[-1])
            view = WIDE.get(name, ("back34", 15, (0, 0.4, 0.4)))
            if len(w) > 1:
                view = (w[1], 19 if w[1].startswith("chase") else view[1], view[2])
            rows.append(row(st, P, T, np.searchsorted(t, np.linspace(lo, hi, 10)).clip(0, len(t) - 1), *view))
    sheet(rows, a[1])
