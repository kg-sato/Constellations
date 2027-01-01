"""Films a set film without Studio: plays the film's own code (tools/film_preview.luau) and lets Blender photograph what stands where, three pictures a
shot, in the light a section has in the game. For the look of a set, its places and its cuts, in about half a minute; nobody waits for Studio.
    python tools/film_preview.py SetsMoon 5 [s] [sec=5]         -> qa/lab/preview_SetsMoon.jpg and the triangles of every picture
SetsMoon = the module in src/client/Cine (or a boss of Cine/BossWays: BlizzardTitan 8), 5 = the wings' tier, s = its short cut, sec = in the light of which section (else the tier).
He is a figure of blocks with his wings half open; particles, beams, lamps and poses are not to be seen. A film that is not built on WingStage
plays as far as the stand-ins go; an error names the line."""
import json
import math
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
M = ROOT / "assets" / "models"
LUAU, BLENDER = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe", r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
SKIES = "BreezeValley RainbowCloudlands ThunderSpire StarlightOrbit LunarCrater ZodiacNebula MarsMagmaCore SaturnianIceRings CyberMothership EventHorizon MountOlympus AstralPantheon ChronoSanctum WorldTree StarseaLagoon FirstLight".split()
IDS = ["FeatherStarter", "PrismFeathers", "StormWings", "AeroJets", "LunarShards", "GalaxyWings", "MagmaWings", "SaturnWings", "CyberWings", "HorizonWings", "OlympianWings", "AstralWings", "ChronoWings", "CanopyWings", "TideWings", "FirstLightWings"]


OWN = {v["id"]: k[:-7] for k, v in json.loads((ROOT / "assets" / "sky_boss" / "uploads.json").read_text(encoding="utf-8")).items() if k.endswith("_Up.png")}      # Up picture -> sky


def models():
    """model -> [(part, centre, size, neon colour)] and part -> its file, of the film sets and of everything that stands in the sections"""
    kit, files = {}, {}
    for f in sorted((M / "FilmSets").glob("Set*.json")):
        for name, m in json.loads(f.read_text(encoding="utf-8"))["models"].items():
            kit[name] = [(p, q["centre"], q["size"], q["glow"]) for p, q in m["parts"].items()]
            files.update({p: f.with_suffix(".glb") for p in m["parts"]})
    for name, r in json.loads((M / "SectionWalls" / "section_walls.json").read_text(encoding="utf-8")).items():
        kit[name] = [(p, c, None, r["glow_color"] if p.endswith("Glow") else False) for p, c in r["centres"].items()]
        files.update({p: M / "SectionWalls" / (name + ".glb") for p in r["centres"]})
    for name in ("FilmClouds", "FilmProps"):                             # the block clouds
        for q in json.loads((M / "Cutscene" / (name + ".json")).read_text(encoding="utf-8"))["parts"]:
            kit[q["name"]] = [(q["name"], q["bbox_center_roblox"], q["bbox_size_roblox"], False)]
            files[q["name"]] = M / "Cutscene" / (name + ".glb")
    for f in [*(M / "CorridorProps").glob("*.glb"), *(M / "Vox" / "corridor").glob("*.glb")]:      # the later one is the one in the game
        kit[f.stem] = [(f.stem, None, None, False)]
        files[f.stem] = f
    return kit, files


def box(path):
    """part -> (centre, size) of a .glb, in the game's axes"""
    import struct
    b = path.read_bytes()
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    out = {}
    for n in j["nodes"]:
        if "mesh" in n:
            t = n.get("translation", (0, 0, 0))
            a = [j["accessors"][q["attributes"]["POSITION"]] for q in j["meshes"][n["mesh"]]["primitives"]]
            lo, hi = [min(x["min"][i] for x in a) + t[i] for i in range(3)], [max(x["max"][i] for x in a) + t[i] for i in range(3)]
            out[n["name"]] = ([-(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, -(lo[2] + hi[2]) / 2], [h - q for h, q in zip(hi, lo)])
    return out


def play(module, tier, short):
    kit, files = models()
    src = lambda n: (ROOT / "src" / "client" / "Cine" / (n + ".luau")).read_text(encoding="utf-8").replace("--!nocheck", "", 1)      # noqa: E731
    boss = (ROOT / "src/client/Cine/BossWays" / (module + ".luau")).exists()
    film = src("BossWays/" + module if boss else module)
    lua = []
    for name, parts in kit.items():
        rows = []
        for p, c, s, glow in parts:
            if s is None:
                got = box(files[p])
                if c is None:                                            # a prop: all its meshes
                    rows += [(q, *v, False) for q, v in got.items()]
                    files.update({q: files[p] for q in got})
                    continue
                s = got[p][1]
            rows.append((p, c, s, glow))
        lua.append("[%s]={%s}" % (json.dumps(name), ",".join("{%s,%s,%s}" % (json.dumps(p), ",".join("%.4f" % v for v in [*c, *s]), "{%d,%d,%d}" % tuple(g) if isinstance(g, list) else str(bool(g)).lower()) for p, c, s, g in rows)))
    fs = src("Film")
    fs = re.sub(r"function Film\.fov.*?\nend\n", "", fs[fs.index("local EASE"):fs.index("local function effect")], flags=re.S).replace('type(list) ~= "table"', 'type(list) ~= "table" or getmetatable(list) == V')
    t = (ROOT / "tools" / "film_preview.luau").read_text(encoding="utf-8")
    pets = (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
    own = src("Sets")
    curve = own[own.index("function Sets.Curve("):own.index("-- a colour at full light")]
    own = "local UP = Vector3.yAxis\n" + curve + own[own.index("function Sets.Pet("):own.index("local function assets()")]
    one = lambda i, r: 'Sets.Pet("%s")' % i                              # noqa: E731,ARG005
    data = {"SetsGift": '{ Skin = "Gift", Title = "GIFT", Pets = { %s, %s, %s }, Tiles = {} }' % (one("CosmicLion", 0), one("ThunderOwl", 0), one("SkyChick", 0)),
            "SetsBundle": '{ Title = "BUNDLE", Pets = { %s }, Tiles = { { Icon = "icon_cash", Text = "x" }, { Icon = "icon_potion", Text = "x" } } }' % one("CosmicLion", 0),
            "SetsCallBack": '{ Pets = { %s, %s }, With = { %s } }' % (one("SkyChick", 0), one("GoldenRobin", 0), one("CloudPuppy", 0)),
            "SetsEgg": "{ Pets = { %s, %s, %s } }" % (one("RimeWolf", 0), one("KrampusRam", 0), one("SnowOwlKnight", 0))}.get(module, "{ Pets = { %s } }" % one(module, 0) if boss else "{ Tier = %d, Short = %s }" % (tier, str(short).lower()))
    gift = "modules.EventsConfig = (function()\n%s\nend)()\n" % (ROOT / "src/shared/Config/EventsConfig.luau").read_text(encoding="utf-8") if boss or "EventsConfig" in film else ""
    gift += "modules.BossStage = (function()\n%s\nend)()\n" % src("BossStage") if boss else ""
    gift += "modules.SetsGift = (function()\n%s\nend)()" % src("SetsGift") if module in ("SetsBundle", "SetsEgg") else ""
    for k, v in {"__PETS__": pets, "__SETPETS__": own, "__GIFT__": gift, "__DATA__": data, "__PACKS__": "{%s}" % ",\n".join(lua), "__FILM__": fs, "__STAGE__": src("WingStage"), "__SETS__": film, "__SHORT__": str(short).lower(), "__TIER__": str(tier)}.items():
        t = t.replace(k, v)
    out = ROOT / "qa" / "lab" / f"preview_{module}.luau"
    out.write_text(t, encoding="utf-8")
    r = subprocess.run([str(LUAU), str(out)], capture_output=True, text=True, encoding="utf-8")
    rows = [x[1:].split("|") for x in r.stdout.splitlines() if x.startswith("@") and not (x.startswith("@PART") and "nan" in x)]
    if r.stderr or not rows:
        print("the film stopped:", (r.stdout[-300:] if not rows else "") + r.stderr[-900:])
    return rows, {p: str(files[p]) for p in {x[1] for x in rows if x[0] == "PART"} if p in files}


def outside():
    module, tier = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 5
    sec = next((int(a[4:]) for a in sys.argv if a.startswith("sec=")), tier)
    rows, files = play(module, tier, "s" in sys.argv[3:])
    if not rows:
        raise SystemExit(1)
    job = ROOT / "qa" / "lab" / f"preview_{module}.json"
    job.write_text(json.dumps({"rows": rows, "files": files, "sec": sec, "out": str(job.with_suffix(""))}), encoding="utf-8")
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "4", "-P", str(ROOT / "tools" / "film_preview.py"), "--", str(job)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("TRIS", "NO "))) or r.stdout[-1500:], r.stderr[-1500:])
    from PIL import Image, ImageDraw
    pics = sorted(job.parent.glob(f"preview_{module}_??.png"))
    ims = [Image.open(p).convert("RGB") for p in pics]
    w, h = ims[0].size
    sheet = Image.new("RGB", (3 * w, h * math.ceil(len(ims) / 3)))
    shots = [x for x in rows if x[0] == "SHOT"]
    for i, im in enumerate(ims):
        ImageDraw.Draw(im).text((6, 4), "shot %s  %s s" % (shots[i][1], shots[i][2]), fill=(255, 255, 80))
        sheet.paste(im, (i % 3 * w, i // 3 * h))
    for p in pics:
        p.unlink()
    sheet.save(job.with_suffix(".jpg"), quality=90)
    print("SHEET", job.with_suffix(".jpg"))


def inside(job):
    """in Blender: colours and normals of every picture, then the game's light on them (section_walls.in_game)"""
    sys.path.insert(0, str(ROOT / "tools" / "art"))
    import bpy
    import numpy as np
    from mathutils import Matrix
    import section_walls as W
    job = json.loads(pathlib.Path(job).read_text(encoding="utf-8"))
    sc = W.new_scene()
    sc.view_settings.view_transform, sc.eevee.taa_render_samples, sc.render.filter_size = "Raw", 1, 0
    sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "32"
    mats = {}
    for kind in ("col", "shine", "nor"):
        m = mats[kind] = bpy.data.materials.new(kind)
        m.use_nodes = m.use_backface_culling = True
        t = m.node_tree
        t.nodes.clear()
        e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
        t.links.new(e.outputs[0], o.inputs[0])
        h = t.nodes.new("ShaderNodeVectorMath")
        t.links.new(h.outputs[0], e.inputs[0])
        if kind == "nor":
            h.operation, h.inputs[1].default_value, h.inputs[2].default_value = "MULTIPLY_ADD", (.5,) * 3, (.5,) * 3
            t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Normal"], h.inputs[0])
        else:                                                            # its own colours times the part's; 10 and more = it glows
            h.operation, h.inputs[2].default_value = "MULTIPLY_ADD", (10 if kind == "shine" else 0,) * 3
            t.links.new(t.nodes.new("ShaderNodeVertexColor").outputs[0], h.inputs[0])
            t.links.new(t.nodes.new("ShaderNodeObjectInfo").outputs["Color"], h.inputs[1])
    turn = Matrix.Rotation(math.pi, 4, "Z")
    mesh, tris = {}, {}

    def load(path, whole=None):
        for o in W._load(path):
            bpy.context.view_layer.update()
            me = o.data
            me.transform(turn @ o.matrix_world)
            me.materials.clear()
            me.materials.append(mats["col"])
            v = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            if not whole:
                me.transform(Matrix.Translation([-(a + b) / 2 for a, b in zip(v.min(0), v.max(0))]))
            name = o.name.split(".")[0]
            mesh.setdefault(whole or name, []).append(me)
            tris[whole or name] = tris.get(whole or name, 0) + sum(len(p.vertices) - 2 for p in me.polygons)
            bpy.data.objects.remove(o)
    for path in sorted(set(job["files"].values())):
        load(path)
    for t in {r[1] for r in job["rows"] if r[0] == "WINGS"}:
        f = M / "VoxelWings" / (IDS[int(t) - 1] + ".glb")
        if f.exists():
            load(str(f), "wings" + t)

    def cube(name, c):
        bpy.ops.mesh.primitive_cube_add(size=1)
        me = bpy.context.object.data
        bpy.data.objects.remove(bpy.context.object)
        me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", [*c, 1] * len(me.loops))
        me.materials.append(mats["col"])
        mesh[name], tris[name] = [me], 12
    cube("block", (1, 1, 1))
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = "VERTICAL", 24, .2, 8000
    cam = sc.camera = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    W_, H_ = 640, 360
    sc.render.resolution_x, sc.render.resolution_y = 2 * W_, 2 * H_
    here = []

    def frame(t):
        v = [float(x) for x in t.split()]
        return Matrix(((*v[3:6], v[0]), (*v[6:9], v[1]), (*v[9:12], v[2]), (0, 0, 0, 1)))

    def add(name, at, size=(1, 1, 1), color=(1, 1, 1), neon=False):
        if name not in mesh:
            print("NO MESH", name)
            mesh[name] = []
        for me in mesh[name]:
            o = bpy.data.objects.new("x", me)
            sc.collection.objects.link(o)
            o.matrix_world = W.TO_BLENDER @ at @ Matrix.Diagonal((*size, 1)) @ W.TO_BLENDER.inverted()
            o.color = (*color, 1)
            o["neon"] = neon
            here.append(o)
        return tris.get(name, 0)

    faces = {}

    def sky(shot):
        """the painted sky behind a picture, turned as the film turns it (rows from below)"""
        name, home = SKIES[int(float(shot[5])) - 1], "sky_sections"
        if shot[7] in OWN:                                               # the film hung up a sky of its own
            name, home = OWN[shot[7]], "sky_boss"
        for q in ("Ft", "Bk", "Rt", "Lf", "Up", "Dn"):
            if (name, q) not in faces:
                im = bpy.data.images.load(str(ROOT / "assets" / home / f"{name}_{q}.png"))
                a = W.pixels(im)[..., :3]
                faces[name, q] = np.rot90(a, 1) if q == "Up" else a          # (rows from below: turned the other way round)
                bpy.data.images.remove(im)
        f = frame(shot[3]).to_3x3()
        k = 12 / float(shot[4])
        x, y = np.meshgrid(np.linspace(-k * W_ / H_, k * W_ / H_, 2 * W_), np.linspace(-k, k, 2 * H_))
        a, b, c = (math.radians(-float(v)) for v in shot[6].split())
        turned = Matrix.Rotation(b, 3, "Y") @ Matrix.Rotation(a, 3, "X") @ Matrix.Rotation(c, 3, "Z") @ f
        X, Y, Z = np.moveaxis(np.stack([x, y, -np.ones_like(x)], -1) @ np.array(turned).T, -1, 0)
        m = np.maximum(np.maximum(abs(X), abs(Y)), abs(Z))
        out = np.zeros((2 * H_, 2 * W_, 3))
        for q, on, s, t in (("Ft", Z <= -m, X, Y), ("Lf", X >= m, Z, Y), ("Bk", Z >= m, -X, Y), ("Rt", X <= -m, -Z, Y), ("Up", Y >= m, X, Z), ("Dn", Y <= -m, X, -Z)):
            p = faces[name, q]
            i, j = (np.clip((v[on] / m[on] + 1) / 2 * len(p), 0, len(p) - 1).astype(int) for v in (t, s))
            out[on] = p[i, j]
        return out

    def picture(n, shot):
        got = {}
        for kind in ("col", "nor"):
            for o in here:
                s = o.material_slots[0]
                s.link = "OBJECT"
                s.material = mats["nor"] if kind == "nor" else mats["shine"] if o["neon"] else mats["col"]
            sc.render.filepath = job["out"] + ".exr"
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(sc.render.filepath)
            got[kind] = W.pixels(im)
            bpy.data.images.remove(im)
        c, nor, there = got["col"][..., :3], got["nor"][..., :3] * 2 - 1, got["col"][..., 3] > .5
        out = sky(shot) if shot[5] else np.zeros((2 * H_, 2 * W_, 3)) + np.array((.05, .05, .2))
        lit = there & (c[..., 0] + c[..., 1] + c[..., 2] >= 29)
        out[lit] = np.interp(np.clip(c[lit] - 10, 0, 1) * 255, (0, 21, 42, 63, 84, 105, 126, 147, 162), (0, 10, 15, 43, 99, 165, 215, 249, 255)) / 255      # how Studio shows Neon (Pets/BlockFx, GIVE and SHOWS)
        rock = there & ~lit
        out[rock] = W.in_game(W.LOOK[job["sec"]], np.clip(c[rock], 0, 1), nor[rock])
        W.write_png(out.reshape(H_, 2, W_, 2, 3).mean((1, 3)), "%s_%02d.png" % (job["out"], n))
    n, count = -1, []
    for r in [*job["rows"], ["SHOT"]]:
        if r[0] == "SHOT":
            if n >= 0:
                picture(n, last)
                for o in here:
                    bpy.data.objects.remove(o)
                here.clear()
            if len(r) > 1:
                n, last = n + 1, r
                cam.matrix_world = W.TO_BLENDER @ frame(r[3])
                cd.lens = float(r[4])
                count.append(0)
        elif r[0] == "HIM":
            f = frame(r[1])
            for p, s, c in (((0, 3, 0), (2, 2, 1), .05), ((0, 4.6, 0), (1.2, 1.2, 1.2), .9), ((-1.5, 3, 0), (.9, 2, .9), .05), ((1.5, 3, 0), (.9, 2, .9), .05), ((-.5, 1, 0), (.9, 2, .9), .05), ((.5, 1, 0), (.9, 2, .9), .05)):
                add("block", f @ Matrix.Translation(p), s, (c, c, c))
        elif r[0] == "WINGS" and "wings" + r[1] in mesh:
            count[-1] += add("wings" + r[1], frame(r[2]), (float(r[3]),) * 3)
        elif r[0] == "PART":
            count[-1] += add(r[1] if r[1] in job["files"] else "block", frame(r[3]), [float(x) for x in r[2].split()], [float(x) for x in r[4].split()], r[5] == "1")
    pathlib.Path(job["out"] + ".exr").unlink(missing_ok=True)
    print("TRIS standing in each picture (what the lens does not see too):", count, "most", max(count))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1])
    else:
        outside()
