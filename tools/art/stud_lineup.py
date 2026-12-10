"""Lineup and silhouette sheets for the stud pets. Called by stud_pets.py when "lineup" is on its command line:

  "C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup
      -P tools/art/stud_pets.py -- lineup

qa/pets_v4/lineup_s1..s6.png  each section's 4 pets in 3/4 view at true scale beside the 5-stud blocky proxy
qa/pets_v4/lineup_all.jpg     all 24 in six rows (one per section), one scale, the proxy at the start of each row
qa/pets_v4/silhouettes.png    all 24 as black silhouettes, front 3/4 view, each fitted to a 160 px cell on white
"""
import math
import os

import bpy

import studlib as S

YAW = -38.0  # same 3/4 turn as the views sheets (front toward the camera, pet's left side showing)
SECTIONS = ["Breeze Valley", "Rainbow Cloudlands", "Thunder Spire", "Starlight Orbit", "Lunar Crater",
            "Zodiac Nebula"]


def _verts(obs):
    bpy.context.view_layer.update()
    return [o.matrix_world @ v.co for o in obs for v in o.data.vertices]


def _row(out_dir, ids, x0, z=0.0, gap=0.9):
    """import ids side by side in 3/4 view starting at x0, feet on height z; returns entries and the end x"""
    out, x = [], x0
    for pid in ids:
        root, obs, data = S.import_pet(out_dir, pid)
        root.rotation_euler = (0, 0, math.radians(YAW))
        vs = _verts(obs)
        lo, hi = min(p.x for p in vs), max(p.x for p in vs)
        root.location = (x - lo, 0, z)
        ys = [p.y for p in vs]
        out.append({"pid": pid, "root": root, "obs": obs, "data": data, "cx": x + (hi - lo) / 2,
                    "y0": min(ys), "y1": max(ys)})
        x += (hi - lo) + gap
    return out, x - gap


def _row_dressing(row, x0, x1, z, spec):
    """ground strip, proxy at the left, name + rarity labels under each pet"""
    y0 = min(min(e["y0"] for e in row), -0.8)
    y1 = max(max(e["y1"] for e in row), 0.8)
    S.ground(x0 - 1.0, x1 + 1.0, y0 - 1.4, y1 + 1.0, z)
    labels = [S.text("%s\n%s" % (e["pid"], spec[e["pid"]][0]), (e["cx"], y0 - 1.7, z + 0.05), 0.3) for e in row]
    return labels, y0


def section_sheet(out_dir, path, sec, ids, spec):
    S.new_scene()
    S.lights()
    hum = S.humanoid((0, 0.2, 0), 0)
    row, x1 = _row(out_dir, ids, 2.4)
    labels, y0 = _row_dressing(row, -1.5, x1, 0.0, spec)
    labels.append(S.text("5-stud\navatar", (0, y0 - 1.7, 0.05), 0.3))
    top = max(max(e["data"]["height"] for e in row), 5.0)
    title = S.text("Section %d  %s   (3/4 view, true scale)" % (sec, SECTIONS[sec - 1]), (-1.5, 0, top + 0.8), 0.5,
                   align="LEFT")
    objs = [o for e in row for o in e["obs"]] + list(hum.children) + labels + [title]
    S.frame_camera(objs, width_px=2600, extra=[(-1.6, y0 - 1.8, -0.5), (x1 + 0.6, y0 - 1.8, -0.5)])
    S.render_to(path)


def all_sheet(out_dir, path, order, spec):
    S.new_scene()
    S.lights()
    rows = [[i for i in order if spec[i][2] == s] for s in range(1, 7)]
    tallest = max(spec[i][1] for i in order) + 0.4
    step = tallest + 2.6  # rows stacked in z, each on its own ground strip
    objs, extra = [], []
    for k, ids in enumerate(rows):
        if not ids:
            continue  # a partial set (sculpt_pets.py while species are still being built)
        z = -k * step
        hum = S.humanoid((0, 0.2, z), 0)
        row, x1 = _row(out_dir, ids, 2.4, z)
        labels, y0 = _row_dressing(row, -1.5, x1, z, spec)
        labels.append(S.text("S%d  %s" % (k + 1, SECTIONS[k]), (-1.5, 0, z + tallest + 0.3), 0.42, align="LEFT"))
        objs += [o for e in row for o in e["obs"]] + list(hum.children) + labels
        extra += [(-1.6, y0 - 1.8, z - 0.5), (x1 + 0.6, y0 - 1.8, z - 0.5)]
    S.frame_camera(objs, width_px=2600, extra=extra)
    S.render_to(path, fmt="JPEG")


def _black():
    m = bpy.data.materials.new("sil_black")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0, 0, 0, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def silhouettes(out_dir, path, order, cols=4, cell=1.0, fill=0.86):
    """every pet scaled to fit its own cell (shape check, not size check), unlit black on white"""
    S.new_scene()
    blk = _black()
    f, u = S.cam_axes()
    objs = []
    rows = int(math.ceil(len(order) / cols))
    ch = cell * 1.18  # room for the name under each cell
    for i, pid in enumerate(order):
        r, c = divmod(i, cols)
        root, obs, data = S.import_pet(out_dir, pid, sil=True)
        for o in obs:
            o.data.materials.clear()
            o.data.materials.append(blk)
        root.rotation_euler = (0, 0, math.radians(YAW))
        vs = _verts(obs)
        xs, vv = [p.x for p in vs], [p.dot(u) for p in vs]
        sc = fill * cell / max(max(xs) - min(xs), max(vv) - min(vv))
        cx, cv = (max(xs) + min(xs)) / 2 * sc, (max(vv) + min(vv)) / 2 * sc
        tx, tv = c * cell, -r * ch
        root.scale = (sc, sc, sc)
        root.location = (tx - cx, 0, (tv - cv) / u.z)
        objs += obs
        objs.append(S.text(pid, (tx, -0.6, (tv - cell * 0.5 - 0.07) / u.z), 0.085, col=(120, 128, 150)))
    S.frame_camera(objs, px_per_stud=160, pad=0.08,
                   extra=[(-cell / 2, 0, cell / 2 / u.z), ((cols - 0.5) * cell, 0, -((rows - 1) * ch + ch * 0.62) / u.z)])
    S.render_to(path, sky=False)


def run(out_dir, qa, order, spec):
    os.makedirs(qa, exist_ok=True)
    order = [i for i in order if os.path.exists(os.path.join(out_dir, i + ".glb"))]
    for sec in range(1, 7):
        ids = [i for i in order if spec[i][2] == sec]
        if ids:
            section_sheet(out_dir, os.path.join(qa, "lineup_s%d.png" % sec), sec, ids, spec)
            print("LINEUP s%d %s" % (sec, ids))
    all_sheet(out_dir, os.path.join(qa, "lineup_all.jpg"), order, spec)
    print("LINEUP all %d" % len(order))
    silhouettes(out_dir, os.path.join(qa, "silhouettes.png"), order)
    print("SILHOUETTES %d" % len(order))
