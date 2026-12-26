"""hub_portal (owner, 2026-12-23: "The models for the training still arent the best, try and rework them"): where the training begins, in front of every
pet pen, in its five looks, and the windmill on its base that sells the pen's income. A gate of wind after References/M_Training_Models/concept_start.png: a ring of fat
marble stones on two steps, a pair of wings on its shoulders, clouds at its foot, and in it a whirl of wind he walks into. The gate of two wings and a
string of the day before (hub_workshop.py) is in git (28519a4f).
    blender -b --factory-startup -t 4 -P tools/art/hub_portal.py -- [Workshop|WorkshopQuarter|WorkshopHalfway|WorkshopThreeQuarter|WorkshopMaxed|WorkshopMill]
        [views] | -- swirl | -- row
writes assets/models/HubSoft/<Look>.glb, <Look>Film.glb (.json, one picture <Look>.png for both) and WorkshopSwirl.png (swirl);
`python tools/soft_swap.py Props [Model ...]` installs them, `python tools/build_world.py Plots` puts them into the pens. "views" and "row" render to
qa/train-art.

In the game's axes, in studs: the origin is the middle of the ring's foot on the lawn, its front (-Z) looks at the plaza. The windmill
(owner, 2026-12-25: it takes the place of the round pad) stands on an arm of the lowest step, at the same place in every look: WorkshopMill = the mill with
its coin box, Sails (their middle is the axle: PenStations turns them) and Coin (stands half in its slot). The looks follow the pen owner's
levels (WorldConfig.Train.Stages): Workshop = marble, blue feathers; WorkshopQuarter = three golden clasps, deeper blue; WorkshopHalfway = golden clasps all
round, greater wings; WorkshopThreeQuarter = a golden rim, four wings; WorkshopMaxed = a golden ring with a gem, violet feathers, blocks that float. <Look> = the main mesh, Glow (a thin light round the opening) and Swirl (the wind, which
TrainingClient turns). <Look>Film = the same in the pieces of the upgrade films (Cine/WorkshopFilm): what stands still (the steps), Stone1.. (the ring, by
number from its top clockwise, with the clasps on them), and on each side (L = -x) Plinth (clouds), Cap (the wing's arm and short feathers), Quill1.. (its
great feathers, which open and close; RootX, RootY = where they turn, from the wing's joint, Turn = degrees up as built) and Low (the second wing). The
model's attributes: Ring = the height of its middle and the radius it is open, Outer = the ring's own, Hinge and LowHinge = the right wings' joints."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import softkit as K  # noqa: E402
from softkit import GREAT, Model, ball, hoop, lathe, loft, plate, rbox, rounded, turn, wing  # noqa: E402
from wind_set import heap  # noqa: E402

OUT = os.path.join(K.ROOT, "assets", "models", "HubSoft")
QA = os.path.join(K.ROOT, "qa", "train-art")

# the hub's sun bleaches what is near white: marble and feathers a shade darker than in the valley, so that their edges show from both sides
K.PAINT["stone"] = {**K.PAINT["marble"], "foot": (180, 184, 209), "head": (208, 209, 222), "veins": .2}
K.PAINT["down"] = {**K.PAINT["cloud"], "foot": (188, 197, 232), "head": (220, 225, 238)}

K.PAINT["azure"] = {**K.PAINT["blue"], "foot": (34, 118, 238), "head": (92, 172, 255)}
K.PAINT["iris"] = {**K.PAINT["violet"], "foot": (82, 96, 238), "head": (142, 158, 255)}

# c = the height of the ring's middle, inner and outer = its radii, deep = its depth; wing = (where on the ring, degrees from its top; height; lean);
# glow = the light round the opening and of the string in the films (Neon comes out far brighter than its colour: sky blue, gold, pink); steps = (half as
# wide, top, front, back); heap = (x, y, z, size) of the clouds on the right, the left ones mirror them
MILL = (-6.8, -1.8)                                                 # where the windmill stands, x and z (WorldConfig.Train.Mill)
LOOKS = {
    "Workshop": dict(c=4.7, inner=2.9, outer=3.95, deep=1.7, wing=(60, 4.8, -24), great="sky", glow=(80, 126, 142),
                     steps=((2.75, .44, -3.15, 1.3), (2.2, .86, -2.2, 1.1)),
                     heap=((2.95, .85, -1.15, 1.85), (3.95, .8, .5, 1.95), (3.4, 2.15, .0, 1.7), (4.6, .5, 1.3, 1.2), (2.7, .75, 1.4, 1.7), (3.8, 1.95, 1.0, 1.2))),
    "WorkshopQuarter": dict(c=5.05, inner=3.12, outer=4.2, deep=1.8, wing=(58.5, 5.15, -24), great="azure", glow=(92, 128, 142),
                            steps=((2.88, .48, -3.25, 1.38), (2.3, .96, -2.28, 1.18)),
                            heap=((3.05, .92, -1.2, 1.95), (4.18, .88, .55, 2.05), (3.58, 2.38, .0, 1.8), (4.9, .55, 1.4, 1.25), (2.85, .82, 1.5, 1.8), (4.05, 2.18, 1.0, 1.3))),
    "WorkshopHalfway": dict(c=5.4, inner=3.35, outer=4.45, deep=1.9, wing=(57, 5.4, -24), great="sky", glow=(142, 126, 84),
                            steps=((3.0, .52, -3.35, 1.45), (2.4, 1.06, -2.35, 1.25)),
                            heap=((3.15, 1.0, -1.25, 2.05), (4.4, .95, .6, 2.2), (3.75, 2.6, .0, 1.9), (5.2, .6, 1.5, 1.3), (3.0, .9, 1.6, 1.9), (4.3, 2.4, 1.0, 1.4), (4.95, 2.1, .1, 1.15))),
    "WorkshopThreeQuarter": dict(c=5.85, inner=3.58, outer=4.72, deep=2.0, wing=(55.5, 5.75, -23), great="iris", glow=(142, 112, 100), low=(106, 2.8, 14),
                                 steps=((3.28, .5, -3.32, 1.52), (2.65, 1.0, -2.45, 1.35)),
                                 heap=((3.48, 1.05, -1.3, 2.15), (4.7, 1.0, .6, 2.3), (4.0, 2.8, .0, 2.0), (5.6, .65, 1.55, 1.4), (3.15, .95, 1.65, 2.0), (4.62, 2.55, 1.05, 1.5), (5.32, 2.3, .2, 1.2))),
    "WorkshopMaxed": dict(c=6.3, inner=3.8, outer=5.05, deep=2.1, wing=(54, 6.0, -22), great="violet", glow=(142, 96, 134), low=(107, 3.0, 14),
                          steps=((3.55, .48, -3.3, 1.6), (2.95, .94, -2.65, 1.45), (2.4, 1.4, -1.9, 1.3)),
                          heap=((3.8, 1.1, -1.4, 2.3), (5.0, 1.05, .6, 2.4), (4.25, 3.0, .0, 2.1), (6.0, .7, 1.6, 1.5), (3.3, 1.0, 1.7, 2.1), (4.95, 2.7, 1.1, 1.6), (5.7, 2.5, .3, 1.3),
                                (6.95, 2.9, .95, .9), (1.95, 14.0, .2, .8), (3.0, 15.3, -.2, .5))),
}


def spot(L, a, r):
    """the point of the ring at `a` degrees from its top, clockwise, r from its middle"""
    a = math.radians(a)
    return np.array((r * math.sin(a), L["c"] + r * math.cos(a), 0))


def stone(R, w, d, a0, a1, r=.2, n=6):
    """a block of a ring from a0 to a1 degrees, R = the radius of its middle, w wide along it, d deep, all of its edges round"""
    rings = []
    end = [(r * (1 - math.cos(t)), r * (1 - math.sin(t))) for t in (0, math.pi / 4, math.pi / 2)]        # how far from its end, how much smaller there
    stops = [(a0 + math.degrees(s / R), e) for s, e in end]
    a, b = stops[-1][0], a1 - math.degrees(r / R)
    stops += [(a + (b - a) * i / n, 0) for i in range(1, n)] + [(a1 - math.degrees(s / R), e) for s, e in end[::-1]]
    for t, e in stops:
        u, v, t = w / 2 - e, d / 2 - e, math.radians(t)
        rings.append([((R + p) * math.sin(t), (R + p) * math.cos(t), z) for p, z in rounded([(-u, -v), (u, -v), (u, v), (-u, v)], max(r - e, .02), 2)])
    s = loft(rings, 50)
    return s if K._volume(s) > 0 else K.Solid(s.v, [q[::-1] for q in s.f], 50)


def clasp(m, L, a, t, more, paint, part, r=.17):
    """a wedge of gold round the ring at a degrees, t wide at its outer end, `more` thicker than the ring on every side"""
    R, h = (L["inner"] + L["outer"]) / 2, (L["outer"] - L["inner"]) / 2 + more
    s = plate(rounded([(-.40 * t, -h), (.40 * t, -h), (.5 * t, h), (-.5 * t, h)], .12, 1), L["deep"] + 2 * more, r, 2)
    T = turn(0, 0, -a)
    m.add(s, paint, spot(L, a, R), T, part=part, up=T @ (0, 1, 0))


def look(name):
    L = LOOKS[name]
    m = Model(name, loose=True)
    c, R, w, d = L["c"], (L["inner"] + L["outer"]) / 2, L["outer"] - L["inner"], L["deep"]
    gold, rim = name == "WorkshopMaxed", name == "WorkshopThreeQuarter"
    r = np.random.default_rng(4)
    for half, top, front, back in L["steps"]:
        tall = top - (max([q[1] for q in L["steps"] if q[1] < top] or [-.3])) + .25                       # each stands a little in the one below it
        m.add(rbox((2 * half, tall, back - front), .13, 2), "stone", (0, top - tall / 2, (front + back) / 2))
        if gold or rim:                                             # golden corners
            for s in (1, -1):
                m.add(rbox((.42, tall + .1, back - front + .14), .12, 2), "gold", (s * (half - .16), top - tall / 2 + .05, (front + back) / 2))
    x0, x1 = MILL[0], .5 - L["steps"][0][0]                         # the arm to the windmill: from under its foot into the lowest step
    m.add(rbox((x1 - x0, .8, 1.5), .13, 2), "stone", ((x0 + x1) / 2, -.06, MILL[1]))
    if gold or rim:
        m.add(rbox((x1 - x0 - .1, .7, 1.8), .1, 2), "gold", ((x0 + x1) / 2, -.13, MILL[1]))
    # the ring
    ends = {"Workshop": [45 * i for i in range(9)], "WorkshopQuarter": [0, 40, 78, 118, 155, 205, 242, 282, 320, 360], "WorkshopHalfway": [0, 52, 97, 150, 210, 263, 308, 360],
            "WorkshopThreeQuarter": [0, 48, 94, 148, 212, 266, 312, 360], "WorkshopMaxed": [0, 45, 92, 146, 214, 268, 315, 360]}[name]
    for i, (a0, a1) in enumerate(zip(ends, ends[1:])):
        part, gap = "Stone%d" % (i + 1), (.95 if name == "Workshop" else .2)
        k = r.uniform(.97, 1.03, 2) if name == "Workshop" else (1, 1)
        m.add(stone(R, w * k[0], d * k[1], a0 + gap, a1 - gap, .24 if name == "Workshop" else .3), "gold" if gold else "stone", (0, c, 0), part=part,
              tone=((206, 209, 236), (238, 238, 247)) if not gold else None)
        if rim:
            m.add(stone(L["outer"] - .02, .5, d + .3, a0 + gap, a1 - gap, .16), "gold", (0, c, 0), part=part)
        if name != "Workshop" and not (gold and i == 0) and not (name == "WorkshopQuarter" and a0 not in (0, 118, 242)):
            clasp(m, L, a0, 1.35 if gold else 1.7 if rim and i == 0 else 1.3, .34 if rim else .2, "gold2" if gold or rim else "gold", part)
    if gold:                                                        # the gem on its top
        for s in (1, -1):
            clasp(m, L, s * 15, 1.5, .34, "gold2", "Stone1" if s > 0 else "Stone7")
        top = c + R
        o = [(0, -1.75), (1.32, .1), (0, 2.25), (-1.32, .1)]
        m.add(plate(rounded(o, .16, 1), 1.9, .36, 2), "gold", (0, top + .15, 0), part="Stone1")
        m.add(plate(rounded([(x * .84, y * .84) for x, y in o], .14, 1), 2.7, .3, 2), "gold2", (0, top + .15, 0), part="Stone1")
        for s in (1, -1):
            ring = [[(x * q, y * q, z) for x, y in ([(0, -1.75), (1.32, .1), (0, 2.25), (-1.32, .1)])] for q, z in ((.62, 1.1), (.62, 1.45), (.32, 1.85))]
            g = loft(ring, 12)
            g = g if K._volume(g) > 0 else K.Solid(g.v, [q[::-1] for q in g.f], 12)
            m.add(g if s > 0 else g.at(rot=(0, 180, 0)), "blue", (0, top + .15, 0), part="Stone1", tone=((24, 104, 236), (120, 206, 255)))
    # the light round the opening
    q = L["inner"]
    m.add(hoop([(q - .1, -.3), (q + .08, -.3), (q + .08, .3), (q - .1, .3)], 48, 40), "cloud", (0, c, 0), part="Glow", keep=True)
    # wings and clouds
    for s, side in ((1, "R"), (-1, "L")):
        a, H, lean = L["wing"]
        at = spot(L, a, R + .1 * w)
        for i, (solid, paint) in enumerate(wing(H, (L["great"],), "down", "down", deep=.12, wide=1.06, tilt=7, lean=lean)):
            m.group([(solid, paint)], (s * at[0], at[1], 0), part=side + ("Quill%d" % (i + 1) if i < len(GREAT) else "Cap"), mirror=s < 0)
        if "low" in L:
            a, H, lean = L["low"]
            at = spot(L, a, R + .1 * w)
            m.group(wing(H, (L["great"],), "down", "down", (5, 4), deep=.13, wide=1.06, tilt=7, lean=lean), (s * at[0], at[1], 0), (0, -14 * s, 0), part=side + "Low", mirror=s < 0)
        heap(m, 3 if s > 0 else 8, [(s * x, y, z, e) for x, y, z, e in L["heap"]], .4, 2.6, part=side + "Plinth", foot=((172, 176, 240), (208, 213, 252)), head=((204, 210, 250), (243, 246, 255)), k=.3)
    return m


def quill(L, i):
    """a great feather: where it turns, seen from the wing's joint, and how many degrees up it points"""
    _, H, lean = L["wing"]
    rx, ry, tx, ty = GREAT[i][:4]
    p = turn(0, 0, -lean) @ np.array((rx * H, ry * H, 0))
    return {"RootX": round(float(p[0]), 3), "RootY": round(float(p[1]), 3), "Turn": round(math.degrees(math.atan2(ty - ry, tx - rx)) - lean, 1)}


def disc(name, L, n=48):
    """the whirl: a disc in the opening, thinner in its middle, the same picture on both of its sides"""
    R, prof = L["inner"] + .05, ((0, .05), (.35, .08), (.7, .14), (1, .22))
    v, f, uv = [], [], []
    for s in (-1, 1):
        base = len(v)
        for q, z in prof:
            for i in range(n):
                a = math.tau * i / n
                v.append((q * R * math.sin(a), L["c"] + q * R * math.cos(a), s * z))
                uv.append((.5 + .5 * q * math.sin(a), .5 + .5 * q * math.cos(a)))
        for k in range(len(prof) - 1):
            for i in range(n):
                j = (i + 1) % n
                t = [base + k * n + i, base + k * n + j, base + (k + 1) * n + j, base + (k + 1) * n + i]
                if k == 0:
                    t = [t[0], t[2], t[3]]
                f.append(t[::-1] if s < 0 else t)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(K.B @ np.array(p)) for p in v], [], f)
    lay = me.uv_layers.new(name="UV")
    for lp in me.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    want = {-1: K.B @ np.array((0, 0, -1.0)), 1: K.B @ np.array((0, 0, 1.0))}
    flip = [p for p in me.polygons if np.dot(p.normal, want[1 if K.rbx([tuple(p.center)])[0][2] > 0 else -1]) < 0]
    assert len(flip) in (0, len(me.polygons)), "the disc's sides look both ways"
    if flip:
        me.flip_normals()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def swirl(png, size=512):
    """the wind's picture: arms of light that run into the middle, each with a sharp edge before it and a soft one behind it, on a blue that deepens outward"""
    n = size * 2
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
    r, t = np.hypot(x, y), np.arctan2(y, x)

    def ease(a, b, v):
        u = np.clip((v - a) / (b - a), 0, 1)
        return u * u * (3 - 2 * u)

    def mix(a, b, u):
        return a + (np.array(b, float) - a) * u[..., None]
    out = np.zeros((n, n, 3)) + (30, 112, 236)
    out = mix(out, (46, 148, 252), ease(1.0, .62, r))
    out = mix(out, (92, 190, 255), ease(.62, .1, r))
    turns = 2.5 * np.log(r + .10)                                   # how far an arm has turned at this radius

    def arms(count, off, sharp, soft, a, b, seed):
        """how much light: `count` arms, fading in at radius a and out at b, no two alike"""
        u = (t + turns + off) / math.tau * count
        i, s = np.floor(u).astype(int) % count, u - np.floor(u)
        g = np.random.default_rng(seed)
        long, wide = g.uniform(.82, 1.12, count)[i], g.uniform(.75, 1.2, count)[i]
        body = np.clip(1 - s / np.clip(soft * wide * (.55 + .6 * (1 - r)), .05, 1), 0, 1) ** 1.5
        return body * ease(0, sharp, s) * ease(b * long, b * long * .62, r) * ease(a * .3, a, r)
    out = mix(out, (18, 88, 214), .55 * arms(5, .42, .3, .8, .2, 1.02, 2))                               # the shade beside every arm
    out = mix(out, (150, 218, 255), .75 * arms(5, .0, .12, .95, .06, 1.02, 3))
    out = mix(out, (255, 255, 255), .96 * arms(5, .0, .10, .52, .06, .97, 4))
    out = mix(out, (196, 236, 255), .55 * arms(8, .5, .16, .34, .3, 1.0, 5))
    out = mix(out, (255, 255, 255), .6 * arms(3, 1.1, .10, .22, .22, .86, 6))
    out = mix(out, (236, 250, 255), .92 * ease(.15, .02, r))
    out = mix(out, (120, 214, 255), .8 * ease(.90, 1.0, r))
    out = out.reshape(size, 2, size, 2, 3).mean((1, 3)) / 255
    im = bpy.data.images.new("swirl", size, size, alpha=False)
    im.colorspace_settings.name = "sRGB"
    im.pixels = np.concatenate([out, np.ones((size, size, 1))], 2).astype(np.float32).ravel()
    im.filepath_raw, im.file_format = png, "PNG"
    im.save()
    print("PICTURE %s %d px, 100 %% of it used" % (os.path.basename(png), size))


AWAY = {"Sails": (7, 1, 0), "Coin": (-5, 1, 0)}                     # what moves is lit beside the mill, so that it leaves no still shade on it


def dollar(m, h, paint, at, part=""):
    """a raised $ of the height h, read from the front"""
    up = [(.24 * math.cos(t), .19 + .19 * math.sin(t)) for t in np.radians((25, 60, 90, 130, 180, 230))]
    line = up + [(0, 0)] + [(-x, -y) for x, y in up[::-1]]
    m.add(K.tube([(-x * h, y * h, 0) for x, y in line], .075 * h, 8), paint, at, part=part)
    m.add(rbox((.12 * h, h, .13 * h), .04 * h), paint, at, part=part)


def WorkshopMill():
    """the windmill: a golden tower with a blue cap on a marble foot, four feathers for sails, and before it a box with a coin in its slot"""
    m = Model("WorkshopMill", loose=True)
    m.add(rbox((2.1, .9, 2.75), .16, 2), "stone", (0, -.02, -.135))
    y, z = 3.6, .3                                                  # the axle's height, the tower's middle
    m.add(lathe([(0, .3), (.78, .3), (.82, .38), (.82, .56), (.76, .66), (.7, .7), (.5, y - .45), (0, y - .45)], 24, 40), "gold", (0, 0, z))
    m.add(lathe([(0, y - .62), (.58, y - .62), (.66, y - .54), (.66, y - .42), (.58, y - .34), (0, y - .34)], 24, 40), "gold2", (0, 0, z))
    m.add(lathe([(0, y - .4), (.6, y - .4), (.62, y - .3), (.6, y + .1), (.47, y + .42), (.22, y + .62), (0, y + .66)], 24, 60), "azure", (0, 0, z))
    m.add(ball((.3, .3, .3), 10, 6), "gold2", (0, y + .74, z))
    m.add(lathe([(0, 0), (.15, 0), (.15, .75), (0, .75)], 12, 40), "gold2", (0, y, z - .4), (-90, 0, 0))         # the axle
    # the box, with a golden rim round its dark slot
    bz = -1.04
    m.add(rbox((1.44, 1.3, .9), .12, 2), "gold2", (0, 1.05, bz))
    m.add(rbox((1.1, .9, .1), .045), "azure", (0, 1.02, bz - .45))
    dollar(m, .7, "gold2", (0, 1.02, bz - .5))
    m.add(rbox((1.2, .2, .3), .04), "ink", (0, 1.66, bz))
    for s in (1, -1):
        m.add(rbox((1.4, .2, .16), .06), "gold", (0, 1.73, bz + s * .22))
        m.add(rbox((.15, .2, .5), .06), "gold", (s * .63, 1.73, bz))
    # the sails: white and blue feathers on golden spars
    hub = np.array((0, y, z - .98)) + AWAY["Sails"]
    for i in range(4):
        T = turn(0, 0, 90 * i + 20)
        f = plate(K.blade(0, .3, 0, 1.5, .84, .04, tip=.6, root=.62, n=4), .13, .055, 2).at(rot=(0, 16, 0))
        m.add(f, "down" if i % 2 else "sky", hub, T, part="Sails", up=T @ (0, 1, 0))
        m.add(rbox((.13, 1.16, .13), .05), "gold", hub + T @ np.array((0, .6, -.1)), T, part="Sails", up=T @ (0, 1, 0))
    m.add(lathe([(0, -.13), (.24, -.13), (.27, -.06), (.27, .06), (.2, .16), (0, .2)], 14, 40), "gold2", hub, (-90, 0, 0), part="Sails")
    # the coin
    at = np.array((0, 2.02, bz)) + AWAY["Coin"]
    m.add(lathe([(0, -.07), (.42, -.07), (.47, -.035), (.47, .035), (.42, .07), (0, .07)], 28, 40), "gold2", at, (90, 0, 0), part="Coin", up=(0, 0, 1))
    dollar(m, .56, "amber", at - (0, 0, .07), "Coin")
    return m


BAKE = dict(faint=.9, way=[(.4, -1, .72), (.4, -1, -.62)], soft=34.0, below=.62, full=.74)


def check(name, ob):
    """how far from the windmill's middle it stays (its sails are 1.5 long; measured on the other side, which has no arm), and how wide it is"""
    v = K.rbx([tuple(q.co) for q in ob.data.vertices])
    low = v[(v[:, 1] < 5) & (v[:, 0] > 0)]
    near = float(np.hypot(low[:, 0] + MILL[0], low[:, 2] - MILL[1]).min())
    print("CHECK %-16s %.2f from the windmill's middle (1.52 at least), x to %.2f, z %.2f .. %.2f, y to %.2f%s" % (
        name, near, np.abs(v[:, 0]).max(), v[:, 2].min(), v[:, 2].max(), v[:, 1].max(), "" if near > 1.52 and v[:, 2].min() > -3.45 else "  FAULT"))


def stand(name, x=0.0, z=0.0):
    """the exported look on a lawn with the size of a player beside it, for the previews"""
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    for o in [o for o in bpy.context.selected_objects if o.type == "MESH"]:
        k = o.name.split(".")[0][len(name):]
        m = K.shown(o, os.path.join(OUT, ("WorkshopSwirl" if k == "Swirl" else name) + ".png"))
        if k in ("Glow", "Swirl"):
            b = m.node_tree.nodes["Principled BSDF"]
            t = [q for q in m.node_tree.nodes if q.type == "TEX_IMAGE"][0]
            if k == "Swirl":
                m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = .55
            else:
                g = [min(1, q / 142 * 1.0) for q in LOOKS[name]["glow"]]
                b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*[q ** 2.2 for q in g], 1), 1.6
        o.matrix_world.translation = o.matrix_world.translation + K.Vector(K.B @ np.array((x, 0, z)))
    if name in LOOKS:
        stand("WorkshopMill", x + MILL[0], MILL[1])


def lawn(xs):
    g = Model("lawn")
    g.add(rbox((160, 1, 160), .1), "grass", (0, -.5, 0), tone=((132, 196, 84), (132, 196, 84)))
    for x in xs:                                                    # a player's size
        for c, size in (((0, 1.0, 0), (1.9, 2, .95)), ((0, 3, 0), (1.95, 2, 1)), ((-1.45, 3, 0), (.9, 2, .95)), ((1.45, 3, 0), (.9, 2, .95)), ((0, 4.55, 0), (1.15, 1.15, 1.15))):
            g.add(rbox(size, .15), "steel", (x + c[0], c[1], c[2] - 3.4), tone=((120, 126, 150), (176, 182, 200)))
    ob = g.objects(uv=False)
    mat = bpy.data.materials.new("lawn")
    mat.use_nodes = True
    a = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    mat.node_tree.links.new(a.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def row():
    """the five looks side by side, as in the concept"""
    K.scene()
    for i, n in enumerate(LOOKS):
        stand(n, -36 + 18 * i)
    lawn([-36 + 18 * i + 8 for i in range(5)])
    K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
    K.shoot(os.path.join(QA, "portal_row.jpg"), (0, 9, -100), (0, 7, 0), 16, (2000, 600))
    K.shoot(os.path.join(QA, "portal_row2.jpg"), (-58, 16, -80), (0, 6.6, 0), 24, (2000, 900))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    if "swirl" in args:
        K.scene()
        swirl(os.path.join(OUT, "WorkshopSwirl.png"))
        return
    if "row" in args:
        row()
        return
    for n in [a for a in args if a in LOOKS or a == "WorkshopMill"] or ["WorkshopMill", *LOOKS]:
        K.scene()
        m = WorkshopMill() if n == "WorkshopMill" else look(n)
        ob = m.objects(margin=.003)
        png = os.path.join(OUT, n + ".png")
        ground = Model("ground").add(rbox((60, 1, 60), .1), "grass", (0, -.5, 0)).objects(uv=False)
        K.bake(m, png, beside=[ground], **BAKE)
        v = K.rbx([tuple(q.co) for q in ob.data.vertices])
        print("MADE %-16s %5d tris  %s .. %s" % (n, len(ob.data.polygons), np.round(v.min(0), 2), np.round(v.max(0), 2)))
        if n == "WorkshopMill":
            rows = K.split(m, n)
            for p, o in rows:
                o.data.transform(K.Matrix.Translation(K.B @ -np.array(AWAY.get(p, (0, 0, 0)), float)))
            K.export(os.path.join(OUT, n), [(n + p, o, {"kind": "paint", "shadow": True}) for p, o in rows])
        else:
            L = LOOKS[n]
            check(n, ob)
            a, _, _ = L["wing"]
            R = (L["inner"] + L["outer"]) / 2 + .1 * (L["outer"] - L["inner"])
            more = {"attributes": {"Ring": [L["c"], L["inner"]], "Outer": L["outer"], "Hinge": [round(float(q), 3) for q in spot(L, a, R)[:2]], **({"LowHinge": [round(float(q), 3) for q in spot(L, L["low"][0], R)[:2]]} if "low" in L else {})}}
            kind = {"Glow": {"kind": "glow", "color": list(L["glow"])}, "Swirl": {"kind": "paint", "picture": "WorkshopSwirl"}}
            rows = [(n + p, o, kind.get(p, {"kind": "paint", "shadow": True})) for p, o in K.split(m, n, lambda p: p if p == "Glow" else "")]
            K.export(os.path.join(OUT, n), rows + [(n + "Swirl", disc(n + "Swirl", L), kind["Swirl"])], **more)
            for _, o, _ in rows:
                bpy.data.objects.remove(o)
            bpy.data.objects[n + "Swirl"].name = "done"
            f = n + "Film"
            rows = [(f + p, o, {**kind.get(p, {"kind": "paint"}), "picture": n, **({"attributes": quill(L, int(p[6:]) - 1)} if p[1:6] == "Quill" else {})}) for p, o in K.split(m, f)]
            K.export(os.path.join(OUT, f), rows + [(f + "Swirl", disc(f + "Swirl", L), kind["Swirl"])], **more)
        if "views" in args and n in LOOKS:
            K.scene()
            stand(n)
            lawn([6.8])
            K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
            h = LOOKS[n]["c"] * 1.45
            for i, (eye, at, fov) in enumerate((((0, h, -34), (0, h, 0), 34), ((-15, 9, -19), (0, h * .9, 0), 40), ((20, 8, 3), (0, h, 0), 44), ((7, 7, 24), (0, h, 0), 38))):
                K.shoot(os.path.join(QA, f"{n}_{i}.jpg"), eye, at, fov, (720, 800))
        elif "views" in args:
            K.scene()
            stand(n)
            lawn([])
            K.studio(front=-1, sky=(.55, .74, .98), sun=1.3)
            for i, (eye, fov) in enumerate((((0, 3.4, -13), 30), ((-7, 5.5, -9), 32), ((9, 3, 3), 32), ((3, 4, 11), 32))):
                K.shoot(os.path.join(QA, f"{n}_{i}.jpg"), eye, (0, 2.3, 0), fov, (720, 800))


if __name__ == "__main__":
    main()
