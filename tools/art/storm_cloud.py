"""storm_cloud: the little storm cloud that holds a stolen pet in the after-fall film (the owner's board v4-01: round lumps of
cloud all the way round a lit hollow). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/storm_cloud.py -- [norender]

Big round lumps like the big storm's own (storm_monster.py's colours), melted together, tall in the middle and flat below, with
a room cut into them; three lumps lie over its lower edge. The mouth's edge is soft and follows the lumps: a clean oval in
small cubes read as an eye (2026-12-21), a ring of small lumps as a necklace.
  StormCloud.glb  Body (the top, root) and Puff2..Puff14, each its own piece with its Joint at its lump's middle: the clear
                  blows them apart.
                  Core (glow, white): the bowl at the back of the hollow; the game gives it its colour.
Anchors (model space, origin = bottom centre): Socket (where the pet stands in the hollow), Core (the hollow's middle),
Mouth (the front of the hollow), Top. JSON "window": the hollow's opening in studs (width, height).
Writes assets/models/Cutscene/StormCloud.* and the check render qa/cutscene_art/storm_cloud.png.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import cutkit as K  # noqa: E402
import storm_film as F  # noqa: E402
import studlib as S  # noqa: E402

NAME = "StormCloud"
RARITY = {"Common": (190, 196, 204), "Uncommon": (92, 222, 92), "Rare": (64, 156, 255), "Epic": (176, 84, 255),
          "Legendary": (255, 196, 40), "Mythic": (255, 64, 140)}
SIZE = .8                       # the numbers below are drawn a little large; the cloud comes out 3.75 studs wide
Z0 = 1.46                       # the hollow's middle
ROOM = ((0, -.35, Z0), (1.2, .95, 1.06))        # the room cut into the lumps
# the lumps: (middle, radius), the root first; a cloud's outline, tall in the middle, wide and flat below (even lumps all
# round read as a flower), two behind
BIG = [((x, 0, z), r) for x, z, r in [(.12, 2.44, .94), (-1.0, 2.02, .76), (1.16, 1.92, .78), (-1.64, 1.04, .64), (1.7, .98, .6),
                                      (-1.14, .52, .6), (1.22, .5, .6), (-.4, .42, .56), (.44, .42, .56)]]
BIG += [((-.66, .9, 1.5), .9), ((.7, .88, 1.42), .86)]
FOOT = .82                      # where the pet stands: its feet behind the lips
LIPS = [((-.62, -.42, .5), .44), ((.05, -.5, .42), .46), ((.7, -.42, .48), .43)]
# small ones on the big ones' backs: (which, direction, radius over the big one's)
BILLOWS = [(0, (-.75, -.35, .7), .46), (0, (.72, -.45, .6), .42), (0, (.12, .2, 1), .44), (1, (-.6, -.4, .75), .46), (1, (-.98, -.1, 0), .44),
           (2, (.8, -.35, .55), .46), (2, (.2, -.3, 1), .4), (3, (-.8, -.3, .6), .46), (3, (-.2, -.75, .55), .4), (4, (.8, -.35, .6), .46), (4, (.1, -.75, .6), .42)]
# and behind the gaps between them: with deep notches round a hollow the lumps read as petals
FILL = [((-.52, .5, 2.72), .66), ((.82, .5, 2.6), .62), ((.2, .7, 2.95), .6), ((-1.6, .45, 1.66), .62), ((1.72, .45, 1.56), .58), ((-1.62, .4, .66), .5), ((1.68, .4, .62), .48)]
TRIS = 4200
TOP = (118, 88, 216)            # the film's lighter one burns to pink in the pick's sun


def ball(c, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=c)
    o = bpy.context.object
    o.scale = r if isinstance(r, tuple) else (r, r * .95, r * .94)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def join(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    return bpy.context.object


def apply(o, kind, **kw):
    m = o.modifiers.new("m", kind)
    for k, v in kw.items():
        setattr(m, k, v)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="m")


def body():
    """-> verts, faces, normals of the whole cloud"""
    small = []
    for i, d, k in BILLOWS:
        (c, r), d = BIG[i], Vector(d).normalized()
        small.append((tuple(Vector(c) + .74 * r * d), k * r))
    o = join([ball(c, r) for c, r in BIG + small + FILL])
    apply(o, "REMESH", mode="VOXEL", voxel_size=.05)
    room = ball(*ROOM)
    apply(o, "BOOLEAN", operation="DIFFERENCE", object=room)
    bpy.data.objects.remove(room)
    o = join([o] + [ball(c, r) for c, r in LIPS])
    apply(o, "REMESH", mode="VOXEL", voxel_size=.05)
    apply(o, "SMOOTH", factor=.5, iterations=6)
    for v in o.data.vertices:
        if v.co.z < .16:                # the flat foot
            v.co.z = .16 + .3 * (v.co.z - .16)
    apply(o, "TRIANGULATE")
    apply(o, "DECIMATE", ratio=TRIS / len(o.data.polygons))
    apply(o, "TRIANGULATE")
    for p in o.data.polygons:
        p.use_smooth = True
    me = o.data
    out = (np.array([v.co for v in me.vertices]), np.array([list(p.vertices) for p in me.polygons]), np.array([v.normal for v in me.vertices]))
    bpy.data.objects.remove(o)
    return out


def colour(v, f, n):
    """light on top, the storm's purple in the middle, deep below; dark in the creases and in the room"""
    tree = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(map(int, q)) for q in f])
    dirs = np.random.default_rng(3).normal(size=(40, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    k = np.clip((v[:, 2] + .3 * n[:, 2] - .1) / 2.9, 0, 1)[:, None]
    deep, mid, top = (np.array(c, float) for c in (F.DEEP, F.BODY, TOP))
    col = np.where(k < .45, deep + (mid - deep) * (k / .45), mid + (top - mid) * ((k - .45) / .55))
    for i, (p, q) in enumerate(zip(v, n)):
        open_ = np.mean([tree.ray_cast(Vector(p + .02 * q), Vector(d if d @ q > 0 else -d), .9)[0] is None for d in dirs])
        col[i] *= (.35 + .65 * open_ ** 1.2) * (.86 + .28 * (q[2] * .5 + .5))
    return np.clip(col, 4, 252)


def bowl(n=20, m=6):
    """the back of the hollow, seen from inside: lit in its middle, a little darker toward the rim (a dark rim made it an eye)"""
    (_, y0, _), (rx, ry, rz) = ROOM
    V, C, T = [(0, y0 + .96 * ry, Z0)], [255], []
    for j in range(1, m + 1):
        t = j / m * math.radians(80)
        for i in range(n):
            a = i * math.tau / n
            V.append((.96 * rx * math.sin(t) * math.cos(a), y0 + .96 * ry * math.cos(t), Z0 + .96 * rz * math.sin(t) * math.sin(a)))
            C.append(255 - 70 * min(1, (j / m) ** 1.5))
    at = lambda j, i: 1 + (j - 1) * n + i % n
    for i in range(n):
        T.append((0, at(1, i), at(1, i + 1)))
        for j in range(1, m):
            T += [(at(j, i), at(j + 1, i), at(j + 1, i + 1)), (at(j, i), at(j + 1, i + 1), at(j, i + 1))]
    V, T = np.array(V), np.array(T)
    p = V[T]
    away = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * (p.mean(1) - np.array([0, y0, Z0]))).sum(1) > 0
    T[away] = T[away][:, ::-1]          # every face looks into the hollow
    return V * SIZE, T, np.repeat(np.array(C, float)[:, None], 3, 1)


def build():
    v, f, n = body()
    col = colour(v, f, n)
    lumps = BIG + LIPS
    mid = v[f].mean(1)
    near = np.argmin(np.stack([np.linalg.norm(mid - np.array(c), axis=1) / r for c, r in lumps]), axis=0)     # every face to its lump
    parts = []
    for k, (c, r) in enumerate(lumps):
        used, inv = np.unique(f[near == k], return_inverse=True)
        parts.append({"name": "Body" if k == 0 else "Puff%d" % (k + 1), "mesh": (v[used] * SIZE, inv.reshape(-1, 3), col[used], n[used]),
                      "parent": None if k == 0 else "Body", "motion": "puff", "pivot": tuple(SIZE * q for q in c)})
    at = {"Socket": (0, -.2, FOOT), "Core": (0, .05, Z0), "Mouth": (0, -.8, Z0), "Top": (0, 0, 3.3)}
    at = {k: Vector(p) * SIZE for k, p in at.items()}
    parts.append({"name": "Core", "mesh": bowl(), "parent": "Body", "kind": "glow", "glow": F.WHITE, "pivot": tuple(at["Core"])})
    F.export(NAME, parts, palette={"body": F.BODY, "deep": F.DEEP, "top": TOP}, rarity_colors=RARITY,
             window=[round(2 * .92 * ROOM[1][0] * SIZE, 3), round(1.6 * ROOM[1][2] * SIZE, 3)], anchors={k: S.to_rbx(p) for k, p in at.items()},
             note="Body and Puff2..Puff14 (12-14 lie over the mouth's lower edge) each carry a Joint at their lump's middle: the clear "
                  "moves them out from the cloud's middle and fades them. Core: the bowl at the back of the hollow, coloured by the "
                  "game. Socket: the pet's feet in the hollow; window: its opening in studs (width, height).")


def render():
    os.makedirs(K.QA, exist_ok=True)
    S.new_scene()
    S.lights()
    x = 0.0
    for tier in ("Common", "Rare", "Legendary"):
        col = tuple(int(.75 * a + .25 * b) for a, b in zip((46, 40, 74), RARITY[tier]))
        root, obs, data = K.load(NAME, glows={"Core": col})
        K.place(root, (x, 0, 0), yaw=(-12, 0, 12)[int(x / 4.6)])
        pet, obs, data = S.import_pet(os.path.join(K.ROOT, "assets", "models", "SculptPets"), "SkyChick")      # its black shape
        for o in obs:
            o.data.materials.clear()
            o.data.materials.append(S.flat_mat((8, 6, 14), 1, "shape"))
        K.place(pet, (x, 0, SIZE * FOOT), yaw=60)
        pet.scale = (.36,) * 3
        x += 4.6
    root, obs, data = K.load(NAME, glows={"Core": (90, 80, 120)})
    for o in obs:
        dv = o.location - Vector((0, 0, Z0 * SIZE))
        o.location += dv / max(dv.length, 1e-6) * .8
    K.place(root, (x + .6, 0, 0))
    root, obs, data = K.load(NAME)
    K.place(root, (x + 6, 0, 0), yaw=70)
    S.humanoid((-4.4, 0, 0), 0)
    K.ortho((7.2, 0, 1.7), 29, 2600, 800, elev=6)
    S.render_to(os.path.join(K.QA, "storm_cloud.png"))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    if "norender" not in sys.argv:
        render()


if __name__ == "__main__":
    main()
