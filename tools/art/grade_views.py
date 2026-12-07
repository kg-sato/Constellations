"""grade_views (S4): grading contact sheets for Constellation GLBs.

  python tools/art/grade_views.py StarRing Pedestal ...   (or: all; or paths to .glb files)

System Python orchestrates: for each GLB it runs Blender headless (this same file, Blender mode) to render 6 views
(Front, 3/4, Left, Right, Back 180, Top) on a transparent film, then PIL composites them on the neutral mid-slate
(58, 56, 68) background, adds a 160x160 black-on-white silhouette (front view), the first REF image and the audit
metrics, and writes assets/models/renders/<Name>_sheet.png (single views stay in renders/views/).
The renders re-import the exported GLB, so the sheet shows what the file really carries (vertex colours included).
"""
import glob, json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MODELS = os.path.join(ROOT, "assets", "models")
RENDERS = os.path.join(MODELS, "renders")
VIEWS = [("Front", 0, 10), ("3/4", 40, 20), ("Left", 90, 8), ("Right", -90, 8), ("Back", 180, 10), ("Top", 30, 66)]
SLATE = (58, 56, 68)
TILE = 360
BLENDER = os.environ.get("BLENDER_EXE",
                         r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe")


def view_file(name, label):
    return os.path.join(RENDERS, "views", "%s_%s.png" % (name, label.replace("/", "")))


# ------------------------------------------------------------------------------------------------ Blender side

def blender_render(glb, name):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    for o in meshes:  # rebuild the material from the colour attribute so the render never depends on importer wiring
        me = o.data
        mat = bpy.data.materials.new("grade")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        if len(me.color_attributes):
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = me.color_attributes[0].name
            out = vc.outputs["Color"]
            if os.sep + "Vox" + os.sep in os.path.abspath(glb):
                # voxlib pre-encodes COLOR_0 for Roblox (read as sRGB); undo it so the sheet shows the in-game colour
                gm = nt.nodes.new("ShaderNodeGamma")
                gm.inputs[1].default_value = 2.2
                nt.links.new(out, gm.inputs[0])
                out = gm.outputs[0]
            nt.links.new(out, bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.5
        me.materials.clear()
        me.materials.append(mat)
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (mn + mx) / 2
    r = max((p - c).length for p in pts)

    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.78, 0.79, 0.84, 1.0)
    bg.inputs[1].default_value = 0.6
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = TILE
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"

    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 70.0
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    lights = []
    for nm, energy in (("key", 3.2), ("fill", 1.0), ("rim", 1.6)):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = energy
        ld.angle = math.radians(8)
        lo = bpy.data.objects.new(nm, ld)
        scene.collection.objects.link(lo)
        lights.append(lo)
    half_fov = math.atan(cam_data.sensor_width / 2 / cam_data.lens)
    dist = r / math.sin(half_fov) * 1.06
    up = Vector((0, 0, 1))
    os.makedirs(os.path.join(RENDERS, "views"), exist_ok=True)
    for label, az, el in VIEWS:
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = c + d * dist
        fwd = (c - cam.location).normalized()
        cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
        right = fwd.cross(up).normalized()
        vup = right.cross(fwd).normalized()
        # lights follow the camera: key upper-left-front, fill right, rim behind-top
        for lo, v in zip(lights, ((-0.55 * right + 0.7 * vup - 0.55 * fwd), (0.8 * right + 0.1 * vup - 0.45 * fwd),
                                  (0.25 * right + 0.6 * vup + 0.8 * fwd))):
            lo.rotation_euler = v.normalized().to_track_quat("Z", "Y").to_euler()
        scene.render.filepath = view_file(name, label)
        bpy.ops.render.render(write_still=True)
    print("RENDERED", name, "r=%.2f" % r)


# ------------------------------------------------------------------------------------------------ PIL side

def font(size):
    from PIL import ImageFont
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def find_ref(ref):
    hits = glob.glob(os.path.join(ROOT, "References", "*", ref + ".png"))
    return hits[0] if hits else None


def compose(name, info, audit):
    from PIL import Image, ImageDraw
    W, H, top = TILE * 4, TILE * 2, 46
    sheet = Image.new("RGB", (W, H + top), (34, 33, 40))
    dr = ImageDraw.Draw(sheet)
    f1, f2 = font(22), font(15)
    tiles = {}
    for label, _, _ in VIEWS:
        im = Image.open(view_file(name, label)).convert("RGBA")
        bg = Image.new("RGBA", im.size, SLATE + (255,))
        tiles[label] = Image.alpha_composite(bg, im).convert("RGB")
    # silhouette from the front alpha, fitted into 160 x 160
    alpha = Image.open(view_file(name, "Front")).convert("RGBA").split()[3]
    box = alpha.getbbox() or (0, 0, TILE, TILE)
    a = alpha.crop(box)
    s = 150.0 / max(a.size)
    a = a.resize((max(1, int(a.size[0] * s)), max(1, int(a.size[1] * s))))
    sil = Image.new("L", (160, 160), 255)
    sil.paste(0, ((160 - a.size[0]) // 2, (160 - a.size[1]) // 2), a.point(lambda v: 255 if v > 110 else 0))
    refs = (info or {}).get("refs") or []
    ref_path = find_ref(refs[0]) if refs else None
    ref_tile = Image.new("RGB", (TILE, TILE), (205, 208, 216))
    if ref_path:
        r = Image.open(ref_path).convert("RGB")
        r.thumbnail((TILE, TILE))
        ref_tile.paste(r, ((TILE - r.size[0]) // 2, (TILE - r.size[1]) // 2))
    info_tile = Image.new("RGB", (TILE, TILE), (240, 240, 244))
    info_tile.paste(sil.convert("RGB"), (TILE - 172, 12))
    di = ImageDraw.Draw(info_tile)
    di.text((12, 14), "silhouette", fill=(60, 60, 70), font=f2)
    di.text((12, 34), "160 x 160", fill=(60, 60, 70), font=f2)
    lines = []
    if audit:
        lines += ["tris %d / %s  %s" % (audit["tris"], audit["budget"], audit["status"]),
                  "size (studs) x %.2f  y %.2f  z %.2f" % tuple(audit["sizeStuds"]),
                  "colour COLOR_0: %s   images: %d" % (audit["color"], audit["images"])]
        lines += ["! " + w for w in audit.get("why", [])]
    elif info and "tris" in info:  # Vox builds: their own build_info (the audit file covers the smooth meshes)
        lines += ["tris %d%s" % (info["tris"], "  " + str(info["parts"]) if info.get("parts") else ""),
                  "size (studs) x %.2f  y %.2f  z %.2f" % tuple(info["sizeStuds"])]
    if info:
        lines.append("pivot: %s" % ("bottom-centre" if info.get("grounded") else "geometric centre"))
        if info.get("attachCFrame"):
            lines.append("attachCFrame %s" % info["attachCFrame"])
        lines.append("ref: %s" % ", ".join(refs))
    for i, ln in enumerate(lines):
        di.text((12, 186 + i * 20), ln, fill=(30, 30, 40), font=f2)
    order = [("REF " + (refs[0] if refs else "-"), ref_tile), ("Front", tiles["Front"]), ("3/4", tiles["3/4"]),
             ("Left", tiles["Left"]), ("metrics", info_tile), ("Right", tiles["Right"]),
             ("Back 180", tiles["Back"]), ("Top", tiles["Top"])]
    for i, (label, im) in enumerate(order):
        x, y = (i % 4) * TILE, top + (i // 4) * TILE
        sheet.paste(im, (x, y))
        dr.text((x + 8, y + 6), label, fill=(255, 255, 255) if label not in ("metrics",) else (30, 30, 40), font=f2)
    dr.text((12, 10), "%s   (%s)   self-grade sheet, neutral slate %s" % (name, (info or {}).get("kind", "?"),
                                                                         SLATE), fill=(255, 255, 255), font=f1)
    for i in range(1, 4):
        dr.line([(i * TILE, top), (i * TILE, top + H)], fill=(20, 20, 24), width=2)
    dr.line([(0, top + TILE), (W, top + TILE)], fill=(20, 20, 24), width=2)
    out = os.path.join(RENDERS, "%s_sheet.png" % name)
    sheet.save(out)
    return out


def main(args):
    info_all, audit_all = {}, {}
    p = os.path.join(MODELS, "build_info.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            info_all = json.load(f)
    p = os.path.join(MODELS, "audit_tris.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            audit_all = {r["name"]: r for r in json.load(f).get("models", [])}
    if not args or args == ["all"]:
        glbs = sorted(glob.glob(os.path.join(MODELS, "*", "*.glb")))
    else:
        glbs = []
        for a in args:
            if a.endswith(".glb"):
                glbs.append(os.path.abspath(a))
            else:
                hit = glob.glob(os.path.join(MODELS, "*", a + ".glb"))
                if not hit:
                    sys.exit("no GLB for %s" % a)
                glbs.append(hit[0])
    vox = {}
    p = os.path.join(MODELS, "Vox", "build_info.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            vox = json.load(f)
    for glb in glbs:
        name = os.path.splitext(os.path.basename(glb))[0]
        if os.sep + "Vox" + os.sep in glb and name in vox:
            info_all[name] = vox[name]
            audit_all.pop(name, None)
        res = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.abspath(__file__), "--", glb, name],
                             capture_output=True, text=True)
        if "RENDERED" not in res.stdout:
            print(res.stdout[-2000:], res.stderr[-2000:])
            sys.exit("render failed for %s" % name)
        print("SHEET", os.path.relpath(compose(name, info_all.get(name), audit_all.get(name)), ROOT))


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        IN_BLENDER = True
    except ImportError:
        IN_BLENDER = False
    if IN_BLENDER:
        a = sys.argv[sys.argv.index("--") + 1:]
        blender_render(a[0], a[1])
    else:
        main(sys.argv[1:])
