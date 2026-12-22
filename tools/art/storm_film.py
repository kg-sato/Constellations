"""storm_film: the big pieces of the fall film (owner, 2026-12-21: "larger areas to do the cutscenes in ... think a whole
action movie scene setup"; the shot list is in src/client/Pets/FallFilm.luau). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/storm_film.py -- [StormGiant StormHand FilmClouds] [render]

StormGiant   the storm monster for its 250-stud shots: the same v7 shapes, places, colours, part names and joints as
             storm_monster.py (so CutsceneArt poses both), but round puffs instead of 0.35-stud cubes, which would be 6-stud
             blocks at that size, and a few larger billows in each, so it reads as a storm and not as a balloon.
StormHand    its open hand on a long arm: Palm (root) > Arm, F1..F4 A > B, TA > TB. Rest = open, fingers up, the palm
             faces -Z (Roblox); a finger curls by turning its joints about X. Origin = the wrist.
FilmClouds   the canyon's clouds after REF-021 (broad soft-edged planes, white tops, pale blue bellies; near white, so
             Part.Color tints them gold or storm): Sea (a 300-stud tile whose edges fit each other), Tower1 and Tower2 (a
             canyon wall 230 wide, 270 high, front -Z), Bank, Puff1, Puff2, Thunderhead (1,400 wide), Wad1 and Wad2
             (10-stud lumps for rings, spray and debris). Each piece's origin = its own bottom centre (Sea: its middle
             at the cloud level).
Sizes are studs. Writes assets/models/Cutscene/<Name>.glb + .json (tools/cutscene_swap.py installs them) and, with
"render", qa/cutscene_art/<Name>.png.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import cutkit as K  # noqa: E402
import studlib as S  # noqa: E402
import storm_monster as SM  # noqa: E402  (v7's puffs, eyes, mouth and colours)

BODY, DEEP, TOP = (tuple(min(255, 1.4 * v) for v in SM.PAL[k]) for k in ("body", "deep", "top"))   # v7's, lifted: the film is dark
MID = tuple(.7 * a + .3 * b for a, b in zip(BODY, TOP))
INK = SM.PAL["ink"]
WHITE = (255, 255, 255)


def G(x, y, z):
    """a concept point (front -y) -> Blender studs, where StormMonster's model space has it (CutsceneArt's mv)"""
    return Vector((1.6 * x, 1.6 * y - .225, 1.6 * z + 6.75))


# ------------------------------------------------------------------------------------------------ puff balls

ICO = {}


def ico(n):
    if n not in ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1)
        bm.verts.index_update()
        ICO[n] = (np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces]))
        bm.free()
    return ICO[n]


def puffs(balls, hide=None):
    """balls = [(centre, radii, colour, subdivisions)] -> verts, faces, colours. Faces buried in another ball (or in one of
    `hide`) are left out; the creases between balls are dark and the tops light, painted into the colour."""
    solid = balls + (hide or [])
    C = np.array([b[0] for b in solid], float)
    R = np.array([b[1] for b in solid], float)
    V, F, COL, n0 = [], [], [], 0
    for i, (c, r, col, sub) in enumerate(balls):
        t, f = ico(sub)
        v = t * R[i] + C[i]
        q = np.sqrt((((v[:, None, :] - C[None]) / R[None]) ** 2).sum(2))      # <1 = inside that ball
        q[:, i] = 9
        inside = q < .985
        keep = ~np.any(inside[f[:, 0]] & inside[f[:, 1]] & inside[f[:, 2]], axis=1)
        gap = ((q - 1) * R.mean(1)[None]).min(1)
        ao = np.clip(gap / (.5 * R[i].mean()), 0, 1)
        ao = ao * ao * (3 - 2 * ao)
        n = t / R[i]
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        light = (.5 + .5 * ao) * (.8 + .34 * (n[:, 2] * .5 + .5))
        COL.append(np.clip(np.array(col, float)[None] * light[:, None], 4, 252))
        f = f[keep]
        used, inv = np.unique(f, return_inverse=True)
        V.append(v[used])
        COL[-1] = COL[-1][used]
        F.append(inv.reshape(-1, 3) + n0)
        n0 += len(used)
    return np.concatenate(V), np.concatenate(F), np.concatenate(COL)


def over(balls, per, rng, k=(.6, .8), sink=.52, skip=None):
    """a few second-size puffs in each ball, sunk so only their backs show: a cloud's billows (many small ones, a third of
    a ball wide, read as warts in the game, 2026-12-21)"""
    out = []
    for c, r, col, _ in balls:
        c, r = np.array(c, float), np.array(r, float)
        n = max(3, int(per * (r.mean() / 2.9) ** .5))
        for i in range(n):
            z = 1 - 2 * (i + .5) / n
            a = i * 2.39996 + rng.uniform(-.25, .25)
            d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z + rng.uniform(-.1, .1)])
            p = c + d * r * sink * rng.uniform(.96, 1.05)
            s = r.mean() * rng.uniform(*k)
            if skip and skip(p, s):
                continue
            tint = .92 + .16 * rng.random()
            out.append((tuple(p), (s, s, s * .92), tuple(min(255, v * tint) for v in col), 3))
    return out


# ------------------------------------------------------------------------------------------------ flat plates

def plate(polys, bev):
    """[(points (x, z) in concept studs, depth, place)] extruded along y with soft edges -> verts, faces (v7's poly())"""
    V, F = [], []
    for pts, depth, at in polys:
        n = len(pts)
        me = bpy.data.meshes.new("p")
        me.from_pydata([(x, y, z) for y in (-depth / 2, depth / 2) for x, z in pts], [],
                       [list(range(n)), [n + i for i in range(n)][::-1]]
                       + [[n + i, n + (i + 1) % n, (i + 1) % n, i] for i in range(n)])
        me.update()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.verts.index_update()
        n0 = len(V)
        V += [tuple(G(v.co.x + at[0], v.co.y + at[1], v.co.z + at[2])) for v in bm.verts]
        F += [[n0 + v.index for v in f.verts] for f in bm.faces]
        bm.free()
    return np.array(V), np.array(F)


def flat(vf, col):
    return vf[0], vf[1], np.tile(np.array(col, float), (len(vf[0]), 1))


# ------------------------------------------------------------------------------------------------ the export contract

def export(name, parts, smooth=True, **extra):
    """parts = [{name, mesh = (verts, faces, colours[, normals]), parent, kind, motion, pivot, glow, flat}] in Blender studs ->
    <name>.glb + .json as studlib.Pet.finish writes them (each part is its own node with its origin on its joint)"""
    mat = bpy.data.materials.new("vc")
    mat.use_nodes = True
    nt = mat.node_tree
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    obs, info = [], []
    for p in parts:
        v, f, col, *nor = p["mesh"]
        piv = Vector(p.get("pivot") or (0, 0, 0))
        me = bpy.data.meshes.new(p["name"])
        me.from_pydata([tuple(Vector(q) - piv) for q in v], [], [list(map(int, q)) for q in f])
        me.update()
        for poly in me.polygons:
            poly.use_smooth = not p.get("flat")
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        rgb = np.asarray(col, float) / 255.0
        for loop in me.loops:
            ca.data[loop.index].color = tuple(rgb[loop.vertex_index]) + (1.0,)
        me.materials.append(mat)
        if nor:                 # cut out of a bigger mesh: that one's normals, so no seam shows
            me.normals_split_custom_set_from_vertices([tuple(q) for q in nor[0]])
        o = bpy.data.objects.new(p["name"], me)
        o.location = piv
        bpy.context.scene.collection.objects.link(o)
        if p.get("flat"):        # soft edges on wide planes: normals weighted by area, as the loading screen's clouds
            for poly in me.polygons:
                poly.use_smooth = True
            w = o.modifiers.new("w", "WEIGHTED_NORMAL")
            w.weight, w.keep_sharp = 100, False
        obs.append(o)
        v = np.asarray(v, float)
        lo, hi = v.min(0), v.max(0)
        e = {"name": p["name"], "parent": p.get("parent"), "kind": p.get("kind", "part"), "pivot_roblox": S.to_rbx(piv),
             "bbox_center_roblox": S.to_rbx((lo + hi) / 2),
             "bbox_size_roblox": [round(hi[0] - lo[0], 4), round(hi[2] - lo[2], 4), round(hi[1] - lo[1], 4)],
             "tris": len(f), "motion": p.get("motion", "none")}
        if p.get("glow"):
            e["glow_color"] = list(p["glow"])
        assert len(f) <= 20000, (p["name"], len(f))
        info.append(e)
        print("   %-12s %-6s parent %-8s tris %6d  size %s" % (e["name"], e["kind"], e["parent"], e["tris"], e["bbox_size_roblox"]))
    data = {"id": name, "front": "-Z (Roblox LookVector)", "tris": sum(e["tris"] for e in info), "parts": info, **extra}
    os.makedirs(K.OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(K.OUT, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_texcoords=False, export_materials="EXPORT",
                              export_vertex_color="ACTIVE")
    with open(os.path.join(K.OUT, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    print("MODEL", name, data["tris"], "tris,", len(info), "parts")


# ------------------------------------------------------------------------------------------------ the giant

def giant():
    random.seed(4)
    rng = random.Random(11)

    def b(x, y, z, r, sq, col, sub):
        return (tuple(G(x, y, z)), (1.6 * r, 1.6 * r, 1.6 * r * sq), col, sub)
    body = [b(x, y, z, r, .92, BODY, 4 if r > 2 else 3) for x, y, z, r in SM.PUFFS]
    top = [b(x * .98, y + .1, z + .32, r * .86, .9, TOP, 3) for x, y, z, r in SM.PUFFS if z > .9]
    deep = [b(x * 1.02, y + .5, z - .35, r * 1.02, .92, DEEP, 3) for x, y, z, r in SM.PUFFS]
    rim = []
    for i in range(26):
        a = random.uniform(0, math.tau)
        y = random.uniform(.2, 1)
        rim.append(b(4.3 * math.cos(a), y, 3.2 * math.sin(a), random.uniform(.35, .75), .9, BODY if i % 2 else DEEP, 2))
    core = body + top + deep

    def face(p, s):        # the eyes and the mouth keep a clean front
        x, z, s = p[0] / 1.6, (p[2] - 6.75) / 1.6, .55 * s / 1.6
        return p[1] < -1.2 and abs(x) < 2.6 + s and -2.6 - s < z < 1.7 + s
    small = over(body + top, 5, rng, skip=face) + over(deep, 3, rng, skip=face)
    parts = [{"name": "Body", "mesh": puffs(core, small + rim), "motion": "bob", "pivot": G(0, 0, 0)},
             {"name": "Billows", "mesh": puffs(small + rim, core), "motion": "bob", "pivot": G(0, 0, 0)}]
    W, E = [], lambda pts, k=(1, 1): [(x * k[0], z * k[1]) for x, z in pts]
    horn = plate([([(s * x, z) for x, z in SM.HORN_PTS], .55, (s * 1.7, -.3, 3.0)) for s in (1, -1)], .06)
    ink = plate([([(s * x, z) for x, z in E(SM.EYE, (1.16, 1.2))], .3, (s * 1.35, -2.72, .75)) for s in (1, -1)], .03)
    eye = plate([([(s * x, z) for x, z in SM.EYE], .4, (s * 1.35, -2.8, .75)) for s in (1, -1)], .03)
    pup = plate([([(.3 * math.cos(k * math.tau / 20), .42 * math.sin(k * math.tau / 20)) for k in range(20)], .5,
                  (s * 1.2, -2.86, .62)) for s in (1, -1)], .03)
    mink = plate([(SM.INK, .4, (0, -2.75, -.75))], .1)
    mouth = plate([(SM.INSIDE, .3, (0, -2.84, -.75))], .08)
    up, low = [], []
    for i in range(7):
        x = -1.9 + i * 1.9 / 3
        up.append((SM.TOOTH_UP, .3, (x, -2.98, -.75 + .22 - .3 * (1 - abs(x) / 2))))
        if 0 < i < 6:
            low.append((SM.TOOTH_LOW, .3, (x, -2.98, -.75 - 1.55 + .2 * abs(x))))
    grin = []
    line = [(-1.75 + .5 * i, -.95 - .34 * (i % 2)) for i in range(8)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        nx, nz = -(z1 - z0) / L * .09, (x1 - x0) / L * .09
        ex, ez = (x1 - x0) / L * .05, (z1 - z0) / L * .05
        grin.append(([(x0 - ex + nx, z0 - ez + nz), (x0 - ex - nx, z0 - ez - nz), (x1 + ex - nx, z1 + ez - nz), (x1 + ex + nx, z1 + ez + nz)],
                     .4, (0, -2.8, 0)))
    eye_c, mtop = G(0, -2.8, .7), G(0, -2.8, SM.MOUTH_TOP)
    parts += [
        {"name": "Horns", "mesh": flat(horn, WHITE), "parent": "Body", "kind": "glow", "glow": SM.HORN, "pivot": G(0, -.3, 3.0), "flat": True},
        {"name": "EyeInk", "mesh": flat(ink, INK), "parent": "Body", "kind": "face", "pivot": eye_c, "flat": True},
        {"name": "Eyes", "mesh": flat(eye, WHITE), "parent": "Body", "kind": "glow", "glow": SM.YELLOW, "pivot": eye_c, "flat": True},
        {"name": "Pupils", "mesh": flat(pup, WHITE), "parent": "Body", "kind": "glow", "glow": SM.RED, "pivot": eye_c, "flat": True},
        {"name": "MouthInk", "mesh": flat(mink, INK), "parent": "Body", "kind": "face", "pivot": mtop, "flat": True},
        {"name": "MouthIn", "mesh": flat(mouth, WHITE), "parent": "Body", "kind": "glow", "glow": SM.MOUTH, "pivot": mtop, "flat": True},
        {"name": "TeethTop", "mesh": flat(plate(up, .04), (250, 248, 255)), "parent": "Body", "kind": "face", "motion": "teeth", "pivot": mtop, "flat": True},
        {"name": "Jaw", "mesh": flat(plate(low, .04), (250, 248, 255)), "parent": "Body", "kind": "face", "motion": "jaw", "pivot": G(0, -2.9, SM.JAW_Z), "flat": True},
        {"name": "Smile", "mesh": flat(plate(grin, .02), INK), "parent": "Body", "kind": "face", "pivot": mtop, "flat": True},
    ]
    for s, side in ((1, "L"), (-1, "R")):
        arm = [b(s * (4.0 + k * .5), -.4 - .2 * k, -.8 + .55 * k, .72, 1, DEEP, 3) for k in range(4)] + [b(s * 3.55, -.3, -1.25, .7, 1, DEEP, 3)]
        fist = [b(s * (6.1 + dx * .8), -1.3 + dy, 1.9 + dz, r, 1, MID if dz > .5 else BODY, 3)
                for dx, dy, dz, r in [(0, 0, 0, 1.0), (.75, .1, .1, .8), (-.7, .1, 0, .8), (.1, -.2, .7, .8), (0, 0, -.6, .8)]]
        parts += [{"name": "Arm" + side, "mesh": puffs(arm), "parent": "Body", "motion": "arm", "pivot": G(s * SM.SHOULDER[0], *SM.SHOULDER[1:])},
                  {"name": "Fist" + side, "mesh": puffs(fist), "parent": "Arm" + side, "motion": "fist", "pivot": G(s * SM.FIST[0], *SM.FIST[1:])}]
    at = {"Core": G(0, 0, 0), "Face": G(0, -3.0, .7), "Mouth": G(0, -3.1, -1.4), "Top": G(0, 0, 4.3),
          "FistL": G(*SM.FIST), "FistR": G(-SM.FIST[0], *SM.FIST[1:])}
    export("StormGiant", parts, hidden=["Smile"], anchors={k: S.to_rbx(v) for k, v in at.items()})


# ------------------------------------------------------------------------------------------------ the hand

def hand():
    rng = random.Random(7)

    def b(x, y, z, r, col=BODY, sq=1.0, sub=3):
        return ((x, y, z), (r, r * .9, r * sq), col, sub)
    palm = [b(0, 0, 3.3, 2.4, sub=4), b(-1.9, .1, 2.7, 1.75), b(1.9, .1, 2.7, 1.75), b(-1.35, 0, 4.6, 1.7), b(1.35, 0, 4.6, 1.7), b(0, .2, 1.1, 1.65),
            b(-1.2, .9, 3.9, 1.7, TOP), b(1.2, .9, 3.9, 1.7, TOP), b(0, .9, 2.4, 1.8, TOP), b(2.6, .1, 4.2, 1.2), b(-2.6, .1, 4.2, 1.2)]
    parts = [{"name": "Palm", "mesh": puffs(palm + over(palm, 4, rng)), "pivot": (0, 0, 0)}]
    arm = [b(.12 * math.sin(k * 2.1), .1, .3 - 1.75 * k, 1.45 + .05 * k, DEEP) for k in range(11)]
    parts.append({"name": "Arm", "mesh": puffs(arm, palm), "parent": "Palm", "pivot": (0, 0, 0)})
    for i, (x, tall, lean) in enumerate([(-2.75, .82, -.2), (-.98, 1.05, -.06), (.9, 1.0, .06), (2.7, .88, .2)], 1):
        def f(z, r, col=BODY):
            return b(x + lean * (z - 5.2), .05, 5.2 + (z - 5.2) * tall, r, col)
        A = [f(5.6, 1.02), f(6.7, .98), f(7.6, .92)]
        B = [f(8.3, .92), f(9.3, .86), f(10.2, .7, MID)]
        jA, jB = (x, .1, 5.2), (x + lean * 2.8, .1, 5.2 + 2.8 * tall)
        parts += [{"name": "F%dA" % i, "mesh": puffs(A), "parent": "Palm", "pivot": jA},
                  {"name": "F%dB" % i, "mesh": puffs(B), "parent": "F%dA" % i, "pivot": jB}]
    A = [b(3.0, -.2, 2.5, 1.15), b(3.9, -.35, 3.2, 1.05), b(4.6, -.45, 3.9, .98)]
    B = [b(5.2, -.55, 4.7, .95), b(5.6, -.6, 5.6, .82), b(5.8, -.6, 6.3, .64, MID)]
    parts += [{"name": "TA", "mesh": puffs(A), "parent": "Palm", "pivot": (2.6, -.1, 2.2)},
              {"name": "TB", "mesh": puffs(B), "parent": "TA", "pivot": (4.9, -.5, 4.3)}]
    export("StormHand", parts, anchors={"Grip": S.to_rbx(Vector((0, -2.6, 5.2))), "Tip": S.to_rbx(Vector((0, 0, 10.4)))})


# ------------------------------------------------------------------------------------------------ the clouds

def melted(lobes, voxel, planes, bevel, angle=11, flat_z=None):
    """lobes [(centre, radii)] melted together and cut into broad soft-edged planes (cloud_v5.build) -> the bpy object"""
    bpy.ops.object.select_all(action="DESELECT")
    for c, r in lobes:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=c)
        bpy.context.object.scale = r
        bpy.context.object.select_set(True)
        bpy.context.object["lobe"] = 1
    obs = [o for o in bpy.context.scene.objects if o.get("lobe")]
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    o = bpy.context.object
    del o["lobe"]
    if flat_z is not None:
        for v in o.data.vertices:
            if v.co.z < flat_z:
                v.co.z = flat_z + (v.co.z - flat_z) * .3
    for kind, kw in (("REMESH", {"mode": "VOXEL", "voxel_size": voxel}), ("SMOOTH", {"factor": .5, "iterations": 8}),
                     ("DECIMATE", {"ratio": 1.0}), ("DECIMATE", {"decimate_type": "DISSOLVE", "angle_limit": math.radians(angle)}),
                     ("BEVEL", {"width": bevel, "segments": 1, "limit_method": "ANGLE", "angle_limit": math.radians(9)}),
                     ("TRIANGULATE", {})):
        m = o.modifiers.new("m", kind)
        if kw.get("width") == 0:
            o.modifiers.remove(m)
            continue
        for k, v in kw.items():
            setattr(m, k, v)
        if "ratio" in kw:
            m.ratio = min(1, planes / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons)))
        bpy.ops.object.modifier_apply(modifier="m")
    return o


def paint(v, f, reach, tall, base=0.0):
    """the light painted into the colour: white where the sun side is open, sky blue in the creases and at the foot"""
    tree = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(map(int, q)) for q in f])
    n = np.zeros_like(v)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    sun = np.array((.35, -.45, .82))
    sun /= np.linalg.norm(sun)
    rng = np.random.default_rng(3)
    dirs = rng.normal(size=(20, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    ao = np.zeros(len(v))
    for i in range(len(v)):
        o = Vector(v[i] + n[i] * reach * .02)
        hit = 0
        for d in dirs:
            d = d if d @ n[i] > 0 else -d
            if tree.ray_cast(o, Vector(d), reach)[0] is not None:
                hit += 1
        ao[i] = 1 - hit / len(dirs)
    s = (.5 + .5 * (n @ sun)) * (.3 + .7 * ao) * (.66 + .4 * np.clip((v[:, 2] - base) / tall, 0, 1))
    xs = [0, .18, .36, .55, .72, 1]
    ramp = np.array([(120, 146, 206), (146, 182, 232), (184, 214, 246), (218, 236, 254), (243, 249, 255), (255, 255, 255)], float)
    return np.stack([np.interp(s, xs, ramp[:, k]) for k in range(3)], 1)


def mesh_of(o):
    v = np.array([o.matrix_world @ p.co for p in o.data.vertices])
    f = np.array([list(p.vertices) for p in o.data.polygons])
    bpy.data.objects.remove(o)
    return v, f


def sea(size=300.0, n=32, seed=5):
    """a tile of the cloud sea: round billows of many sizes; the pattern wraps, so tiles fit edge to edge"""
    rng = np.random.default_rng(seed)
    g = np.linspace(-size / 2, size / 2, n + 1)
    X, Y = np.meshgrid(g, g, indexing="ij")
    H = np.full(X.shape, -9.0)
    for count, r0, r1, lift in ((16, 48, 70, 1.0), (34, 26, 40, .9), (60, 13, 22, 1.15)):
        for _ in range(count):
            cx, cy, r = rng.uniform(-size / 2, size / 2), rng.uniform(-size / 2, size / 2), rng.uniform(r0, r1)
            h = r * .42 * lift
            for ox in (-size, 0, size):
                for oy in (-size, 0, size):
                    d2 = ((X - cx - ox) ** 2 + (Y - cy - oy) ** 2) / (r * r)
                    H = np.maximum(H, np.where(d2 < 1, h * np.sqrt(np.clip(1 - d2, 0, 1)) * 1.5 - h * .62 + (6 if r0 < 20 else 0), -99))
    # the light: by height and by how much higher the neighbours stand (their creases)
    pad = np.pad(H[:-1, :-1], 4, mode="wrap")
    m = np.zeros_like(H[:-1, :-1])
    for i in range(-3, 4):
        for j in range(-3, 4):
            m += np.maximum(pad[4 + i:4 + i + n, 4 + j:4 + j + n] - H[:-1, :-1], 0)
    m /= 49
    m = np.pad(m, ((0, 1), (0, 1)), mode="wrap")
    s = np.clip(.92 - m / 9 + (H - 6) / 60, .08, 1)
    v = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
    f = []
    for i in range(n):
        for j in range(n):
            a, b, c, d = i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1
            f += [[a, b, c], [a, c, d]] if abs(H[i, j] - H[i + 1, j + 1]) < abs(H[i + 1, j] - H[i, j + 1]) else [[a, b, d], [b, c, d]]
    xs = [0, .2, .42, .62, .8, 1]
    ramp = np.array([(112, 140, 204), (140, 178, 230), (182, 212, 246), (216, 235, 254), (242, 248, 255), (255, 255, 255)], float)
    col = np.stack([np.interp(s.ravel(), xs, ramp[:, k]) for k in range(3)], 1)
    return v, np.array(f), col


def tower(seed, w=80.0, h=250.0):
    """a canyon wall: billows on billows, the front bulging, the crest broken into domes of different heights"""
    rng = random.Random(seed)
    lobes = []
    crest = [rng.uniform(.74, 1.0) for _ in range(5)]
    z = -40.0
    while z < h:
        k = max(0, z / h)
        r0 = 46 - 16 * k
        n = 5
        for i in range(n):
            u = (i + .5 + rng.uniform(-.25, .25)) / n * 2 - 1
            top = crest[min(4, int((u + 1) / 2 * 5))] * h
            if z + r0 * .5 > top:
                continue
            r = r0 * rng.uniform(.8, 1.15)
            lobes.append(((u * w, rng.uniform(-14, 8) + 14 * k, z), (r * 1.08, r * .95, r * .9)))
        z += r0 * .82
    for i, c in enumerate(crest):
        r = rng.uniform(24, 32)
        lobes.append((((i + .5) / 5 * 2 * w - w, 12, c * h - r * .8), (r * 1.1, r, r * .9)))
    o = melted(lobes, 5.0, 800, 2.6, flat_z=-30)    # ten stand in the canyon at once: the set stays under 60 k triangles
    v, f = mesh_of(o)
    return v, f, paint(v, f, 60, h)


def thunderhead():
    """a 1,400-stud storm front: one mass of billows, highest in the middle, its anvil leaning out over the shoulders"""
    rng = random.Random(21)
    lobes = []
    for i in range(15):
        u = -1 + 2 * (i + .5) / 15
        crest = 150 + 430 * (1 - abs(u) ** 1.35) * rng.uniform(.86, 1.08)
        z = 20.0
        while z < crest:
            r = (118 - 46 * z / 640) * rng.uniform(.82, 1.12)
            lobes.append(((u * 600 + rng.uniform(-26, 26), rng.uniform(-55, 25) + 50 * z / 640, min(z, crest - r * .6)), (r * 1.12, r, r * .86)))
            z += r * .8
    for i in range(11):     # the anvil: thick over the towers, thin at its ends
        u = -1 + 2 * (i + .5) / 11
        k = 1 - abs(u) ** 1.6
        lobes.append(((40 + u * 560, 30, 545 + 60 * k), (105, 92, 34 + 56 * k)))
    for i in range(7):      # the neck it grows out of, so the anvil never floats over the domes
        u = -1 + 2 * (i + .5) / 7
        lobes.append(((20 + u * 330, 15, 470 + 40 * (1 - abs(u))), (110, 88, 105)))
    o = melted(lobes, 14.0, 1800, 7.0, flat_z=-30)
    v, f = mesh_of(o)
    return v, f, paint(v, f, 170, 640)


def cloud(seed, L, D, H, domes, planes):
    """one long cumulus: tapered ends, a flat belly, broad domes (cloud_v5's shapes)"""
    rng = random.Random(seed)
    lobes = []
    for i in range(15):
        u = -1 + 2 * i / 14
        r = (.2 + .8 * (1 - abs(u) ** 1.7)) * H * .36
        lobes.append(((u * L, 0, r * .55), (r * 1.4, r * D / H * 2.2, r)))
    for i in range(domes):
        u = -.8 + 1.6 * (i + rng.uniform(.25, .75)) / domes
        env = 1 - abs(u - .14 * (-1) ** seed) ** 1.5
        r = H * (.17 + .27 * env) * rng.uniform(.92, 1.1)
        lobes.append(((u * L, rng.uniform(-.25, .3) * D, max(r * .5, (H * env - r) * .92)), (r * 1.25, r * 1.15, r)))
        lobes.append(((u * L + rng.uniform(-.8, .8) * r, -D * .42, (H * env - r) * .42), (r, r * .9, r * .7)))
    o = melted(lobes, H * .045, planes, H * .03, 12, flat_z=0)
    v, f = mesh_of(o)
    return v, f, paint(v, f, H * .5, H)


def wad(seed):
    """a torn-off lump of cloud, about 10 studs: rings, spray and debris are made of these"""
    rng = random.Random(seed)
    lobes = [((0, 0, 5), (3.6, 3.4, 3.2))]
    for i in range(6):
        a = i * math.tau / 6 + rng.uniform(-.4, .4)
        r = rng.uniform(1.9, 2.7)
        lobes.append(((3.1 * math.cos(a), 2.9 * math.sin(a), 5 + rng.uniform(-1.8, 1.8)), (r, r, r * .92)))
    o = melted(lobes, .55, 150, 0, 14)
    v, f = mesh_of(o)
    return v, f, paint(v, f, 5, 10)


def clouds():
    parts = [{"name": "Sea", "mesh": sea()}, {"name": "SeaFar", "mesh": sea(n=16)}]    # SeaFar: the big tiles at the sides
    x = 700.0
    for name, m in (("Tower1", tower(3)), ("Tower2", tower(8)), ("Bank", cloud(8, 105, 32, 46, 9, 620)), ("Puff1", cloud(3, 21, 6, 13.5, 4, 260)),
                    ("Puff2", cloud(6, 15, 5, 8, 3, 200)), ("Thunderhead", thunderhead()), ("Wad1", wad(1)), ("Wad2", wad(2))):
        parts.append({"name": name, "mesh": m, "flat": True})
        x += 400
    export("FilmClouds", parts)


# ------------------------------------------------------------------------------------------------ check renders

def render(name):
    os.makedirs(K.QA, exist_ok=True)
    S.new_scene()
    S.lights()
    if name == "StormGiant":
        K.load(name, hide=["Smile"])
        S.humanoid((-15, -4, 0), 0)
        K.persp((-2.4 * 1.6, -40, 2), (-1.2, 0, 7.6), lens=36, width=1600, height=900)
    elif name == "StormHand":
        for dx, curl in ((-9, 0), (9, 55)):
            root, obs, data = K.load(name)
            K.pose_world(obs, data, {("F%d%s" % (i, s)): [-curl, 0, 0] for i in range(1, 5) for s in "AB"} | {"TA": [-curl * .4, 0, 0], "TB": [-curl * .5, 0, 0]})
            K.place(root, (dx, 0, 0), yaw=-25)
        K.persp((0, -44, 5), (0, 0, 2.5), lens=40, width=1600, height=900)
    else:
        root, obs, data = K.load(name)
        at = {"Sea": (0, 0, -40), "SeaFar": (0, 300, -40), "Tower1": (-330, 40, -40), "Tower2": (330, 40, -40), "Bank": (-90, -150, 40), "Puff1": (40, -170, 20), "Puff2": (90, -170, 30), "Wad1": (-20, -300, 60), "Wad2": (0, -300, 60),
              "Thunderhead": (0, 1500, -60)}
        for o in obs:
            n = o.name.split(".")[0]
            o.location = Vector(o.location) + Vector(at[n])
        K.persp((0, -520, 90), (0, 0, 95), lens=30, width=1920, height=900)
    S.render_to(os.path.join(K.QA, name + ".png"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    make = {"StormGiant": giant, "StormHand": hand, "FilmClouds": clouds}
    for name in [a for a in argv if a in make] or list(make):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        make[name]()
        if "render" in argv:
            render(name)


if __name__ == "__main__":
    main()
