"""wing_bones_film (2026-12-25): looks at the feathers' motion without Studio. Takes the angles of joints and bones that the real WingMotion.luau gives in
tools/wing_motion_check.py, puts them on the real corners and draws twelve moments side by side (left to right, top to bottom).

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -t 4 -P tools/art/wing_bones_film.py -- <tier ...> [stand beat launch land]

Writes qa/wing_bones/<tier>_<what>.jpg: stand = a small act, beat = one beat of the flight, launch = the blow and the first beat, land = down from a jump."""
import pathlib, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "art")]
import wing_bones as wb  # noqa: E402
import wing_motion_check as wmc  # noqa: E402

OUT = ROOT / "qa" / "wing_bones"
BACK, UP = np.array([0, -0.819, 0.574]), np.array([0, 0.574, 0.819])        # in the air: behind him and up, in torso axes
VIEW = {"stand": (np.array([0.35, 0.3, 1.0]), np.array([0, 1.0, 0])), "land": (np.array([0.35, 0.3, 1.0]), np.array([0, 1.0, 0])),
        "beat": (BACK + 0.45 * UP + [0.3, 0, 0], UP), "launch": (BACK + 0.45 * UP + [0.3, 0, 0], UP)}


def moments(what, got):
    """[(joints' turns, bones' turns)] x 12 out of the play"""
    _, poses, bones, _ = got
    J, B = {n: np.array(p) for n, p in poses.items()}, bones
    if what == "beat":                                                               # the strongest beat of the flight, 0.8 s of it
        busy = np.convolve(np.abs(np.diff(J["fly"].reshape(len(J["fly"]), -1), axis=0)).sum(1), np.ones(48), "valid")
        k = int(busy.argmax()) + np.arange(12) * 4
        return J["fly"][k], B["fly"][k]
    if what == "launch":
        a, b = np.concatenate([J["charge"][-6:], J["launch"], J["fly"]]), np.concatenate([B["charge"][-6:], B["launch"], B["fly"]])
        k = np.arange(12) * 3
        return a[k], b[k]
    if what == "land":
        k = 38 + np.arange(12) * 4                                                   # up at 0.2 s, down at 0.72 s
        return J["jump"][k], B["jump"][k]
    t = B["stand"].reshape(len(B["stand"]), -1)                                      # the second in which the feathers do most
    busy = np.convolve(np.abs(np.diff(t, axis=0)).sum(1), np.ones(72), "valid")
    k = int(busy.argmax()) + np.arange(12) * 6
    return J["stand"][k], B["stand"][k]


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    whats = [a for a in args if a in VIEW] or list(VIEW)
    OUT.mkdir(parents=True, exist_ok=True)
    for tier in [int(a) for a in args if a.isdigit()]:
        tid = wb.IDS[tier - 1]
        W, got = wmc.wing(tid), None
        got = wmc.play(wmc.SRC, tier, 60, W, 1)
        mesh, _ = wb.read(wb.OUT / f"{tid}.glb")
        colour = [np.concatenate([mesh[o]["C"] for o in w["own"]]) for w in W]
        for what in whats:
            draw(W, colour, *moments(what, got), *VIEW[what], OUT / f"{tier}_{what}.jpg")


def draw(W, colour, J, B, back, up, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    back = back / np.linalg.norm(back)
    right = np.cross(up, back)
    right /= np.linalg.norm(right)
    up = np.cross(back, right)
    at, parts, num = [], wmc.part_of(W, B), {w["name"]: i for i, w in enumerate(W)}
    worlds = []
    for i, w in enumerate(W):
        X = np.einsum("fij,fvj->fvi", J[:, i], wmc.bent(w, parts[i], w["all"], w["allJ"], w["allW"]) - w["piv"]) + w["piv"]
        if w["parent"]:
            k = num[w["parent"]]
            X = np.einsum("fij,fvj->fvi", J[:, k], X - W[k]["piv"]) + W[k]["piv"]
        worlds.append(X)
    flat = np.concatenate([X.reshape(-1, 3) for X in worlds]) @ np.stack([right, up], 1)
    wide, high = np.ptp(flat, axis=0) + 0.6
    mid = (flat.max(0) + flat.min(0)) / 2

    def solid(name, V, F, C=None, c=(0.6, 0.6, 0.62)):
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], F.tolist())
        a = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[C if C is not None else np.tile(c, (len(V), 1)), np.ones(len(V))].astype(np.float32).ravel())
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
    cube = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    faces = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    for f in range(12):
        move = right * (f % 4 - 1.5) * wide - up * (f // 4 - 1) * high - right * mid[0] - up * mid[1]
        for w, X, c in zip(W, worlds, colour):
            solid(w["name"], X[f] + move, w["F"], c)
        for boxes in wmc.BODY.values():
            for c, h in boxes:
                solid("body", cube * h + wmc.AT + np.array(c) + move, faces)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", max(4 * wide, 3 * high * 1.5), 500
    cam.matrix_world = Matrix.Translation(Vector(back * 100)) @ Matrix(np.stack([right, up, back], 1).tolist()).to_4x4()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "VERTEX", True, False
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new("w")
    sc.world.color = (0.12, 0.16, 0.24)
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 2160, int(2160 * min(1.0, 3 * high / (4 * wide))) if 4 * wide >= 4.5 * high else 1440
    sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 85
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("wrote", path)


main()
