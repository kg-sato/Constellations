"""The pets' pictures in the windows: every pet of PetsConfig and the Winter Egg, seen as Kit.petPicture's camera saw the model, in the light of the hub
(beasts_voxel/_game_light.py, fitted to screenshots), whole, with the dark edge of the egg icons. A still ViewportFrame is drawn small and jagged at low
graphics levels, one a frame; a picture is not.
    python -P tools/art/pet_pics.py [Id ...]               -> assets/ui/pets/pet_<Id>.png (512 x 512) and petg_<Id>.png, the same in greys, over which the game
                                                              lays a mutation's colour (PetVisualController.PetPicture); their rows in assets/ui/manifest.json;
                                                              where their feet are in src/shared/UI/PetFeet.luau
    --changed: those whose model is newer than their raw file, after a pet was rebuilt
    --finish: from the raw files of the last time, without Blender; --sheet: only lays the finished ones out on qa/pet_pics/sheet_<n>.jpg
then python tools/ui_upload.py pet_<Id> petg_<Id> ...    (it sends only what is new)"""
import io
import json
import math
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools"), str(HERE / "beasts_voxel")]
import numpy as np  # noqa: E402

RAW, UI = ROOT / "qa/pet_pics/raw", ROOT / "assets/ui"
FEET = ROOT / "src/shared/UI/PetFeet.luau"
SIZE, OUT = 1024, 512
INK = (16, 26, 92)              # UITheme's text ink, the one edge colour of the UI
EDGE, MARGIN = 11, 3            # px of the finished picture
YAW, PITCH, FOV = math.pi - .45, math.radians(12), math.radians(30)   # ScreenKit's petPicture
LAMP = (-.42, .72, .55)         # where the light comes from, seen from the camera: right, up, towards it

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = None


# ---------------------------------------------------------------- inside Blender: colour, light, shade of every pixel, unmixed
def paint(part, sized):
    """albedo, what glows and how closed in a place is go into layers of their own; the picture itself is white under one sun"""
    m = bpy.data.materials.new(part["name"])
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    new, link = nt.nodes.new, nt.links.new
    white = new("ShaderNodeBsdfDiffuse")
    white.inputs[0].default_value = (1, 1, 1, 1)
    link(white.outputs[0], new("ShaderNodeOutputMaterial").inputs[0])
    layer = {}
    for n in ("albedo", "grey", "glow", "ao"):
        layer[n] = new("ShaderNodeOutputAOV")
        layer[n].aov_name = n
    if part["kind"] == "glow":
        layer["glow"].inputs["Value"].default_value = 1
        layer["albedo"].inputs["Color"].default_value = layer["grey"].inputs["Color"].default_value = [(q / 255) ** 2.2 for q in part["glow_color"]] + [1]
    else:
        for n, name in (("albedo", "own"), ("grey", "twin")):
            vc, g = new("ShaderNodeVertexColor"), new("ShaderNodeGamma")    # the numbers lie in the mesh as sRGB
            vc.layer_name, g.inputs[1].default_value = name, 2.2
            link(vc.outputs[0], g.inputs[0])
            out = g.outputs[0]
            if part["kind"] == "part":
                t, x = new("ShaderNodeTexImage"), new("ShaderNodeMix")
                t.image = bpy.data.images.load(str(HERE / "beasts_voxel/mottle.png"), check_existing=True)
                x.data_type, x.blend_type = "RGBA", "MULTIPLY"
                x.inputs[0].default_value = 1
                link(out, x.inputs[6])
                link(t.outputs[0], x.inputs[7])
                out = x.outputs[2]
            link(out, layer[n].inputs["Color"])
    ao = new("ShaderNodeAmbientOcclusion")
    ao.samples, ao.inputs["Distance"].default_value = 2, .12 * sized
    link(ao.outputs["AO"], layer["ao"].inputs["Value"])
    return m


def model(pid):
    from creature_bones import look
    own = look([]) / (pid + ".glb")                             # the look that stands in the game
    return own if own.exists() else ROOT / "assets/models/Beasts" / (pid + ".glb")      # the egg


def render(ids):
    import OpenImageIO as oiio
    RAW.mkdir(parents=True, exist_ok=True)
    for pid in ids:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        src = model(pid)
        info = {p["name"]: p for p in json.loads(src.with_suffix(".json").read_text())["parts"]}
        bpy.ops.import_scene.gltf(filepath=str(src))
        for o in [o for o in sc.objects if o.name in info and o.type == "MESH"]:           # the colours of its grey twin, for the rare colours, come onto the part itself
            for name, a in (("own", o), ("twin", sc.objects.get("Grey_" + o.name) or o)):
                was = a.data.color_attributes[0]
                assert a is o or len(was.data) == len(o.data.color_attributes[0].data), pid + " " + o.name
                q = np.empty(4 * len(was.data), np.float32)
                was.data.foreach_get("color", q)
                o.data.color_attributes.new(name, "FLOAT_COLOR", was.domain).data.foreach_set("color", q)
        for o in list(sc.objects):
            if o.type != "MESH" or o.name not in info or info[o.name]["kind"] == "lid":
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        P = {o.name: np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in sc.objects}
        allp = np.concatenate(list(P.values()))
        lo, hi = allp.min(0), allp.max(0)
        for o in sc.objects:
            o.data.materials.clear()
            o.data.materials.append(paint(info[o.name], (hi - lo).max()))
        # the camera, as far away as shows all of the model's ball at 30 degrees; its lens is then closed round what is seen
        mid = (lo + hi) / 2
        way = np.array((-math.sin(YAW) * math.cos(PITCH), math.cos(YAW) * math.cos(PITCH), math.sin(PITCH)))
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.matrix_world = Matrix.Translation(mid + way * np.linalg.norm(allp - mid, axis=1).max() / math.sin(FOV / 2)) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        eye = np.array(cam.matrix_world)
        flat = lambda p: (lambda q: q[:, :2] / -q[:, 2:])((p - eye[:3, 3]) @ eye[:3, :3])
        seen = flat(allp)
        a, b = seen.min(0), seen.max(0)
        half = (b - a).max() / 2 * 1.02
        cam.data.angle, cam.data.clip_end = 2 * math.atan(half), 10000
        cam.data.shift_x, cam.data.shift_y = (a + b) / 2 / (2 * half)
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy, sun.data.angle = math.pi, .12
        sun.rotation_euler = Vector(eye[:3, :3] @ np.array(LAMP)).to_track_quat("Z", "Y").to_euler()
        for o in (cam, sun):
            sc.collection.objects.link(o)
        sc.camera, sc.world = cam, bpy.data.worlds.new("dark")
        r, vl = sc.render, sc.view_layers[0]
        r.engine, r.resolution_x, r.resolution_y, r.film_transparent = "CYCLES", SIZE, SIZE, True
        r.image_settings.file_format, r.image_settings.color_depth = "OPEN_EXR_MULTILAYER", "16"
        sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling, sc.cycles.max_bounces = "CPU", 64, False, False, 0
        vl.use_pass_normal = vl.use_pass_diffuse_direct = True
        for n, kind in (("albedo", "COLOR"), ("grey", "COLOR"), ("glow", "VALUE"), ("ao", "VALUE")):
            v = vl.aovs.add()
            v.name, v.type = n, kind
        r.filepath = str(RAW / (pid + ".exr"))
        bpy.ops.render.render(write_still=True)
        f = oiio.ImageInput.open(r.filepath)
        px, names = f.read_image("float"), list(f.spec().channelnames)
        f.close()
        os.remove(r.filepath)
        pick = lambda key, chans: np.stack([px[..., next(i for i, n in enumerate(names) if n.endswith(f"{key}.{c}"))] for c in chans], -1)
        # where it stands: what lies in its lowest twelfth, in shares of this picture
        low = flat(allp[allp[:, 2] < lo[2] + (hi - lo)[2] / 12]) - (a + b) / 2
        low = low / (2 * half) * (1, -1) + .5
        np.savez_compressed(RAW / (pid + ".npz"), alpha=pick("Combined", "A")[..., 0], albedo=pick("albedo", "RGB"), grey=pick("grey", "RGB"), glow=pick("glow", "X")[..., 0], ao=pick("ao", "X")[..., 0],
                            normal=pick("Normal", "XYZ"), sun=pick("DiffDir", "RGB")[..., 0], feet=[low[:, 0].min(), low[:, 0].max(), low[:, 1].mean()])
        print("rendered", pid, flush=True)


# ---------------------------------------------------------------- outside: the light of the game, the edge, the fit
def finish(pid, twin=False):
    """-> the picture, and its feet: x, y, how wide they stand"""
    from PIL import Image
    from scipy import ndimage
    from _game_light import CURVE, LIGHT
    z = {k: v.astype(np.float32) for k, v in np.load(RAW / (pid + ".npz")).items()}
    alpha = np.clip(z["alpha"], 0, 1)
    k = 1 / np.maximum(alpha, 1e-3)                             # what a pixel at the border shows of the pet, without the empty part
    up = np.clip(z["normal"][..., 2:] * k[..., None], -1, 1)
    ao, sun, glow = (np.clip(z[n] * k, 0, 1)[..., None] for n in ("ao", "sun", "glow"))
    c = np.clip(z["grey" if twin else "albedo"] * k[..., None], 0, 1)
    if twin:                                                    # its eyes and what glows, too, take the mutation's colour, the glowing parts the brightest
        c = np.repeat(c @ np.array((.2126, .7152, .0722), np.float32)[:, None], 3, 2)
        c = c + (np.maximum(c, .8) - c) * glow
    around, above, below, lamp = LIGHT["hub"]
    x = c * ((around + np.clip(up, 0, 1) * above + np.clip(-up, 0, 1) * below) * (.45 + .55 * ao) + sun * lamp)
    a, b, p, q, r, contrast, saturation = CURVE
    x = np.clip(x * (a * x + b) / (x * (p * x + q) + r), 0, 1)
    srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055)
    x = .5 + (srgb(x) - .5) * (1 + contrast)
    grey = (x @ np.array((.299, .587, .114)))[..., None]
    x = np.clip(grey + (x - grey) * (1 + saturation), 0, 1)
    if twin:                                                    # one colour is all light and shade: from a deep tone to the full one, or it looks like a toy of plastic
        lo, hi = np.percentile(x[alpha > .5], (3, 96))
        x = np.clip(.46 + .54 * np.clip((x - lo) / (hi - lo), -.8, 1), .05, 1) ** np.array((.80, 1, 1.05))   # its shade a little warmer: dark gold is brown, not olive
    x = x + (srgb(c) - x) * glow                                # Neon shows its colour as it is

    ys, xs = np.nonzero(alpha > .3)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    s = (OUT - 2 * (EDGE + MARGIN)) / max(x1 - x0, y1 - y0)     # raw px -> px of the picture
    pad = round(EDGE / s) + 4
    rgb, alpha = np.pad(x, ((pad, pad), (pad, pad), (0, 0))), np.pad(alpha, pad)
    ink = np.array(INK) / 255
    edge = np.clip(EDGE / s - ndimage.distance_transform_edt(alpha < .5) + .5, 0, 1)
    full = np.maximum(alpha, edge)
    rgb = rgb * alpha[..., None] + ink * (1 - alpha[..., None])
    # one resampling from there to its place in the picture
    cx, cy = (x0 + x1) / 2 + pad, (y0 + y1) / 2 + pad
    h = OUT / 2 / s
    box = (cx - h, cy - h, cx + h, cy + h)
    big = max(0, math.ceil(max(-box[0], -box[1], box[2] - alpha.shape[1], box[3] - alpha.shape[0])))
    pre = np.pad(np.dstack([rgb * full[..., None], full]), ((big, big), (big, big), (0, 0)))
    ch = [np.asarray(Image.fromarray(pre[..., i].astype(np.float32)).resize((OUT, OUT), Image.LANCZOS, [v + big for v in box])) for i in range(4)]
    al = np.where(ch[3] < .012, 0, ch[3].clip(0, 1))            # (the resampling rings a little)
    rgb = np.dstack(ch[:3]) / np.maximum(al, 1 / 255)[..., None]
    rgb = np.where(al[..., None] < 1 / 255, ink, rgb)           # what cannot be seen has the edge's colour too: no pale seam when it is drawn smaller
    out = (np.dstack([rgb, al]).clip(0, 1) * 255 + .5).astype(np.uint8)
    assert max(out[0, :, 3].max(), out[-1, :, 3].max(), out[:, 0, 3].max(), out[:, -1, 3].max()) == 0, pid + " touches the border"
    to = lambda v, m: ((v * SIZE + pad) - m) * s / OUT + .5
    l, r_, y = z["feet"]
    return Image.fromarray(out, "RGBA"), (to((l + r_) / 2, cx), to(y, cy), (r_ - l) * SIZE * s / OUT)


def pets():
    return re.findall(r'Id = "(\w+)", Name = "[^"]*", Rarity = "\w+"', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")) + ["WinterEgg"]


def sheets(ids):
    """on a light and on a dark ground, as the tiles are, and small, as on a phone"""
    from PIL import Image, ImageDraw
    for n in range(0, len(ids), 48):
        sheet = Image.new("RGB", (8 * 240, 6 * 256), (92, 104, 150))
        d = ImageDraw.Draw(sheet)
        for i, pid in enumerate(ids[n:n + 48]):
            x, y = i % 8 * 240, i // 8 * 256
            if (i + i // 8) % 2:
                d.rectangle((x, y, x + 239, y + 255), fill=(196, 216, 244))
            im = Image.open(UI / "pets" / f"pet_{pid}.png")
            for w, at in ((200, (x + 2, y + 30)), (56, (x + 182, y + 2))):
                sheet.paste(im.resize((w, w), Image.LANCZOS), at, im.resize((w, w), Image.LANCZOS))
            d.text((x + 4, y + 2), pid, "black")
        sheet.save(ROOT / f"qa/pet_pics/sheet_{n // 48 + 1}.jpg", quality=92)


def main():
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or pets()
    if "--changed" in sys.argv:
        raw = lambda pid: RAW / (pid + ".npz")
        ids = [pid for pid in ids if not raw(pid).exists() or raw(pid).stat().st_mtime < model(pid).stat().st_mtime]
    if "--sheet" in sys.argv:
        return sheets(ids)
    if "--finish" not in sys.argv:
        lanes = min(5, len(ids))
        RAW.mkdir(parents=True, exist_ok=True)
        logs = [RAW / f"lane{i}.log" for i in range(lanes)]     # (files: a full pipe that nobody reads stops Blender)
        runs = [subprocess.Popen([sys.executable, str(HERE / "turn.py"), str(HERE / "pet_pics.py"), *ids[i::lanes]], stdout=log.open("w"), stderr=subprocess.STDOUT) for i, log in enumerate(logs)]
        for run, log in zip(runs, logs):
            code, text = run.wait(), log.read_text(errors="replace")
            if code or "Error" in text:
                sys.exit(text[-3000:])
    (UI / "pets").mkdir(exist_ok=True)
    feet = {m[0]: m[1] for m in re.findall(r"\t(\w+) = (\{.*?\}),", FEET.read_text(encoding="utf-8"))} if FEET.exists() else {}
    for pid in ids:
        for kind in ("pet_", "petg_")[:1 if pid == "WinterEgg" else 2]:
            im, at = finish(pid, kind == "petg_")
            out, to = io.BytesIO(), UI / "pets" / f"{kind}{pid}.png"
            im.save(out, "PNG", optimize=True)
            if not to.exists() or to.read_bytes() != out.getvalue():    # one that is the same keeps its file, or ui_upload.py would send it again
                to.write_bytes(out.getvalue())
        feet[pid] = "{ %.3f, %.3f, %.3f }" % at
    FEET.write_text("--!strict\n-- PetFeet (generated by tools/art/pet_pics.py): where each pet stands in its picture pet_<Id>: x, y and how wide, as shares of the picture.\n"
                    "return {\n" + "".join(f"\t{k} = {feet[k]},\n" for k in sorted(feet)) + "} :: { [string]: { number } }\n", encoding="utf-8", newline="\n")
    man = json.loads((UI / "manifest.json").read_text(encoding="utf-8"))
    known = {e["name"] for e in man}
    man += [{"file": f"pets/{kind}{pid}.png", "name": kind + pid, "use": use} for kind, use in (
        ("pet_", "The pet in the windows (Kit.petPicture; tools/art/pet_pics.py)."), ("petg_", "The same in greys, for a mutation's colour."))
        for pid in ids if kind + pid not in known and (UI / "pets" / f"{kind}{pid}.png").exists()]
    (UI / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(len(ids), "pictures:", *ids)


if __name__ == "__main__":
    if bpy:
        render(sys.argv[sys.argv.index("--") + 1:])
    else:
        main()
