"""Blender side of tools/gait_film.py: <Id> <frames.txt> <out folder> <name> <views> [still] [secs=a,b] [frames=n] [from=<folder>]. The first line of the file names the
parts, each other one is a frame: where the creature stands, and for every part its turn and place against the rest pose (game studs)."""
import os
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beast_facets as F  # noqa: E402
import studlib as S  # noqa: E402

FFMPEG = "ffmpeg"
W, H = 480, 400


def joints(pid, mine):
    """part -> its corners in the world, which bones hold each and how far, the bones' names"""
    f = os.path.join(F.OUT, "boned", pid + ".glb")
    if not os.path.exists(f):
        return {}
    import relight as R
    j, blob = R.read(f)
    out = {}
    for n in j["nodes"]:
        if "skin" in n and n["name"] in mine:
            o, a = mine[n["name"]], j["meshes"][n["mesh"]]["primitives"][0]["attributes"]
            on, much = R.get(j, blob, a["JOINTS_0"]).astype(int), R.get(j, blob, a["WEIGHTS_0"])
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            assert len(o.data.vertices) == len(on), (pid, n["name"])
            M = np.array(o.matrix_world)
            v = np.c_[v.reshape(-1, 3), np.ones(len(on))] @ M.T
            out[n["name"]] = (v, on, much, [j["nodes"][q]["name"] for q in j["skins"][n["skin"]]["joints"]])
    return out


def main():
    pid, data, out, name, views, *flags = sys.argv[sys.argv.index("--") + 1:]
    opt = dict(a.split("=", 1) for a in flags if "=" in a)
    F.OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), opt.get("from", F.OUT))
    lines = open(data, encoding="utf-8").read().splitlines()
    names = lines[0].split()
    rows = [x.split(" ")[2:] for x in lines[1:] if x.startswith("F ")]
    S.new_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity, sh.shadow_intensity = "STUDIO", "VERTEX", True, True, .35
    sc.display.render_aa = "5"
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = False
    sc.world.color = (.55, .78, 1)
    root, obs, d = F.load(pid)
    k = d["game_height"] / d["height"]
    B = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4()
    mine = {o.name.split(".")[0]: o for o in obs}
    inner = joints(pid, mine)
    rest = {}
    for n, o in mine.items():
        rest[n] = o.matrix_world.copy()
    for n, o in mine.items():
        o.parent = None
        a = o.data.color_attributes
        if a:
            a.active_color = a[0]
        if d["parts"][names.index(n)]["kind"] == "glow":
            c = d["parts"][names.index(n)]["glow_color"]
            v = o.data.color_attributes.new("lamp", "BYTE_COLOR", "CORNER") if "lamp" not in a else a["lamp"]
            v.data.foreach_set("color_srgb", np.tile(np.array([*c, 255], np.float32) / 255, len(v.data)))
            a.active_color = v
    # the lawn, in stripes two studs wide
    for i in range(-60, 61):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, i * 2 / k, -.002))
        o = bpy.context.object
        o.scale = (400 / k, 2 / k, 1)
        v = o.data.color_attributes.new("c", "BYTE_COLOR", "CORNER")
        v.data.foreach_set("color_srgb", np.tile(np.array((.45, .74, .33, 1) if i % 2 else (.52, .80, .38, 1), np.float32), len(v.data)))
    h, wide = d["height"], max(d["height"] * 1.45, d["width"] * .85, d["length"])
    cd = bpy.data.cameras.new("c")
    cam = bpy.data.objects.new("c", cd)
    sc.collection.objects.link(cam)
    sc.camera, cd.lens, cd.clip_end = cam, 60, 4000
    sc.render.resolution_x, sc.render.resolution_y = W, H
    rate = 15
    a, z = (float(x) for x in opt["secs"].split(",")) if "secs" in opt else (0, len(rows) / rate)
    pick = [i for i in range(len(rows)) if a <= i / rate < z]
    count = int(opt.get("frames", 12))
    if "still" in flags:
        pick = [pick[int((i + .5) * len(pick) / count)] for i in range(count)]
    strips = []
    tmp = os.path.join(out, "_%s_%s" % (name, pid))
    os.makedirs(tmp, exist_ok=True)
    for view in views.split(","):
        eye = None
        files = []
        for n, i in enumerate(pick):
            row = rows[i]
            at = B @ Vector([float(x) / k for x in row[:3]])
            for q, text in zip(names, row[3:]):
                o = mine.get(q)
                if not o:
                    continue
                m = [float(x) for x in text.split(",")]
                D = Matrix(((m[3], m[4], m[5], m[0] / k), (m[6], m[7], m[8], m[1] / k), (m[9], m[10], m[11], m[2] / k), (0, 0, 0, 1)))
                o.matrix_world = B @ D @ B.inverted() @ rest[q]
            moved = {}
            for text in row[3 + len(names):]:                   # the joints inside its wings and tail
                *m, q = text.split(",")
                m = [float(x) for x in m]
                D = Matrix(((m[3], m[4], m[5], m[0] / k), (m[6], m[7], m[8], m[1] / k), (m[9], m[10], m[11], m[2] / k), (0, 0, 0, 1)))
                moved[q.split("/")[1]] = np.array(B @ D @ B.inverted())
            for q, (v, on, much, order) in inner.items():
                if order[1] in moved:
                    own = np.array(mine[q].matrix_world @ rest[q].inverted())
                    all_ = np.stack([own, *(moved[b] for b in order[1:])])
                    p = np.einsum("nj,njab,nb->na", much, all_[on], v)[:, :3]
                    mine[q].matrix_world = Matrix()
                    mine[q].data.vertices.foreach_set("co", p.astype(np.float32).ravel())
                    mine[q].data.update()
            eye = at if eye is None or "still" in flags else eye.lerp(at, .35)
            far = wide * 60 / 36 * 1.12
            d_ = Vector((-1, 0, .16)) if view == "side" else Vector((-.62, -1, .3))
            d_.normalize()
            mid = eye + Vector((0, 0, h * .46))
            cam.location = mid + d_ * far
            cam.rotation_euler = (-d_).to_track_quat("-Z", "Y").to_euler()
            f = os.path.join(tmp, "%s_%04d.png" % (view, n))
            sc.render.filepath = f
            bpy.ops.render.render(write_still=True)
            files.append(f)
        if "still" not in flags:
            subprocess.run([FFMPEG, "-y", "-v", "error", "-framerate", str(rate), "-i", os.path.join(tmp, view + "_%04d.png"), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", os.path.join(out, "%s_%s_%s.mp4" % (name, pid, view))])
            files = [files[int((i + .5) * len(files) / count)] for i in range(count)]
        strips.append(files)
    half = -(-count // 2)
    with open(os.path.join(tmp, "list.txt"), "w") as t:
        t.writelines("file '%s'\n" % f.replace("\\", "/") for s in strips for f in s)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-vf", "scale=320:-2,tile=%dx%d" % (half, 2 * len(strips)), "-frames:v", "1", os.path.join(out, "%s_%s.jpg" % (name, pid))])
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print("STRIP", os.path.join(out, "%s_%s.jpg" % (name, pid)), flush=True)


main()
