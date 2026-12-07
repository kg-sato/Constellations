"""WingSpike previews (throwaway spike): Eevee renders of a wing GLB as the file really carries it (vertex colours or an
embedded texture), with and without a grey R15-sized avatar proxy, plus a see-through-hole check on the back view.

  python tools/art/wingspike/preview.py <abs path to glb>      (system Python; writes <Name>_preview.png beside the GLB)
"""
import math, os, subprocess, sys

TILE = 420
VIEWS = [("Back", 180, 8, False), ("Back 3/4", 138, 22, False), ("Side", 90, 6, False), ("Front", 0, 8, False),
         ("Close WingL", 205, 15, "L"), ("Avatar back", 180, 12, True), ("Avatar 3/4", 145, 20, True), ("holes", 0, 0, False)]
BLENDER = os.environ.get("BLENDER_EXE",
                         r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe")


def vfile(glb, label):
    return os.path.join(os.path.dirname(glb), "views", "%s_%s.png" % (os.path.splitext(os.path.basename(glb))[0],
                                                                       label.replace("/", "").replace(" ", "")))


def blender_side(glb):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    sc = bpy.context.scene
    wings = [o for o in sc.objects if o.type == "MESH"]
    for o in wings:
        me = o.data
        if any(n.type == "TEX_IMAGE" for m in me.materials if m and m.use_nodes for n in m.node_tree.nodes):
            continue  # textured: keep the importer's material
        mat = bpy.data.materials.new("pv")
        mat.use_nodes = True
        nt = mat.node_tree
        if len(me.color_attributes):
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = me.color_attributes[0].name
            nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
        me.materials.clear()
        me.materials.append(mat)
    # grey avatar proxy, R15 blocky proportions, origin = UpperTorso centre, front = -Y
    grey = bpy.data.materials.new("avatar")
    grey.use_nodes = True
    grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.09, 0.09, 0.11, 1)
    avatar = []
    for nm, size, loc in (("UT", (2, 1, 1.6), (0, 0, 0.2)), ("LT", (2, 1, 0.4), (0, 0, -0.8)),
                          ("Head", (1.2, 1.2, 1.2), (0, 0, 1.65)), ("AL", (1, 1, 2), (1.5, 0, -0.2)),
                          ("AR", (1, 1, 2), (-1.5, 0, -0.2)), ("LL", (1, 1, 2), (0.5, 0, -2.0)),
                          ("LR", (1, 1, 2), (-0.5, 0, -2.0))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.active_object
        o.scale = size
        o.data.materials.append(grey)
        avatar.append(o)

    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = TILE
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.72, 0.73, 0.77, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 60
    sc.collection.objects.link(cam)
    sc.camera = cam
    key = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    key.data.energy = 3.0
    key.data.angle = math.radians(10)
    sc.collection.objects.link(key)

    def frame(objs):
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        mn = Vector([min(p[a] for p in pts) for a in range(3)])
        mx = Vector([max(p[a] for p in pts) for a in range(3)])
        return (mn + mx) / 2, (mx - mn).length / 2

    os.makedirs(os.path.dirname(vfile(glb, "x")), exist_ok=True)
    half = math.atan(cam.data.sensor_width / 2 / cam.data.lens)
    for label, az, el, with_av in VIEWS:
        if label == "holes":
            continue
        for o in avatar:
            o.hide_render = with_av is not True
        for o in wings:
            o.hide_render = with_av == "L" and not o.name.startswith("WingL")
        c, r = frame([o for o in wings if o.name.startswith("WingL")] if with_av == "L" else
                     wings + (avatar if with_av else []))
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = c + d * (r / math.sin(half) * 1.02)
        fwd = (c - cam.location).normalized()
        cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
        right = fwd.cross(Vector((0, 0, 1))).normalized()
        # key light from upper left behind the camera
        key.rotation_euler = (-0.5 * right + 0.8 * Vector((0, 0, 1)) - 0.6 * fwd).normalized().to_track_quat("Z", "Y").to_euler()
        sc.render.filepath = vfile(glb, label)
        bpy.ops.render.render(write_still=True)
    print("RENDERED")


def holes(path):
    """transparent pixels the outside cannot reach = see-through holes inside the wing silhouette"""
    import numpy as np
    from PIL import Image
    alpha = np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 40
    free = ~alpha
    out = np.zeros_like(free)
    out[0, :], out[-1, :], out[:, 0], out[:, -1] = free[0, :], free[-1, :], free[:, 0], free[:, -1]
    while True:
        g = out.copy()
        g[1:, :] |= out[:-1, :]; g[:-1, :] |= out[1:, :]; g[:, 1:] |= out[:, :-1]; g[:, :-1] |= out[:, 1:]
        g &= free
        if (g == out).all():
            break
        out = g
    hole = free & ~out
    return hole, alpha


def main(glb):
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    glb = os.path.abspath(glb)
    res = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", glb],
                         capture_output=True, text=True)
    if "RENDERED" not in res.stdout:
        sys.exit(res.stdout[-3000:] + res.stderr[-3000:])
    hole, alpha = holes(vfile(glb, "Back"))
    rgb = np.zeros(alpha.shape + (3,), np.uint8)
    rgb[alpha] = (30, 30, 36)
    rgb[~alpha] = (250, 250, 250)
    rgb[hole] = (255, 0, 0)
    Image.fromarray(rgb).save(vfile(glb, "holes"))
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
    sheet = Image.new("RGB", (TILE * 4, TILE * 2 + 30), (34, 33, 40))
    for i, (label, _, _, _) in enumerate(VIEWS):
        im = Image.open(vfile(glb, label)).convert("RGBA")
        bg = Image.new("RGBA", im.size, (58, 56, 68, 255) if label != "holes" else (255, 255, 255, 255))
        x, y = (i % 4) * TILE, 30 + (i // 4) * TILE
        sheet.paste(Image.alpha_composite(bg, im).convert("RGB"), (x, y))
        ImageDraw.Draw(sheet).text((x + 8, y + 6), label if label != "holes" else
                                   "back silhouette, red = see-through holes: %d px" % hole.sum(),
                                   fill=(255, 255, 255) if label != "holes" else (200, 0, 0), font=f)
    name = os.path.splitext(os.path.basename(glb))[0]
    ImageDraw.Draw(sheet).text((10, 5), "%s  Eevee preview (re-imported GLB)" % name, fill=(255, 255, 255), font=f)
    out = os.path.join(os.path.dirname(glb), name + "_preview.png")
    sheet.save(out)
    print("PREVIEW", out, "holes", int(hole.sum()))


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        blender_side(sys.argv[sys.argv.index("--") + 1])
    except ImportError:
        main(sys.argv[1])
