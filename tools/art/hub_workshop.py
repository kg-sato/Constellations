"""hub_workshop (owner, 2026-12-23: "a new model for where you begin training / the current bar. Remake that whole thing"): the start of the
training in front of every pet pen in its three looks, and the round upgrade pad beside it. A wind gate: two strong blocky wings stand on
clouds left and right of a round platform with a fan under a grille, and a string of bright wind hangs between them. The two posts with a
bar of 2026-12-20 are in git (92c945d).
    blender -b --factory-startup -t 4 -P tools/art/hub_workshop.py -- [Workshop|WorkshopHalfway|WorkshopMaxed|WorkshopPad|WorkshopBits] [views]
writes assets/models/HubProps/<Name>.glb, <Look>Film.glb and hub_workshop.json (no names = all); `python tools/hub_props_swap.py <Name ...>`
installs them, then `python tools/build_world.py Plots` puts them into the pens. WorkshopBits (what the films throw about, 2026-12-20) is built only
when it is named. "views" renders qa/train-art/<Name>_<0-5>.jpg.

In the game's axes, as wind_tunnel.py, whose blocks and light it borrows: origin = the middle of the platform on the floor, front (-Z) = the
plaza. The looks follow the pen owner's Workshop levels (WorldConfig.Train.Stages): Workshop = cloud white with sky blue; WorkshopHalfway = two
rows of feathers, golden shoulders; WorkshopMaxed = four wings, a star over the string, floating blocks. WorldBuilder/Plots stands all three on
WorldConfig.Train.Rig and shows one.
<Look>Film.glb is the look in pieces for the upgrade films (Cine/WorkshopFilm): the main object is what stands still, the platform with its fan and
the star; the Glow is the string; for each side (L = -x) Plinth (the clouds, the floating blocks), Post (the wing's arm: the middle of its box is
the middle of the wing's foot, its top the shoulder, because the film turns the wing round them and hangs the string there), Cap (the shoulder with
its feathers), BallGlow (the string's end) or Quill1.. (feathers that open and close round their root over the arm)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blockkit as K  # noqa: E402
import wind_tunnel as W  # noqa: E402
from wind_tunnel import GOLD, NAVY, SNOW, STEEL, WHITE, Blocks, bowl, hoop, plate, star, turn  # noqa: E402

OUT = os.path.join(W.ROOT, "assets", "models", "HubProps")
SKY, SKY2 = ((58, 148, 246), (140, 214, 255)), ((196, 226, 255), (74, 164, 250))
VIOLET, PEARL = ((196, 170, 255), (138, 100, 242)), ((226, 238, 255), (255, 255, 255))
# h = top of the arm (Post), px = its middle, t = its thickness, R = the platform, bar = height of the string (WorldConfig.Train.Stages.Bar), wide =
# how far the feathers reach. A Neon part comes out far brighter than its colour (wind_tunnel.py): these show as sky blue, gold and pink
LOOKS = {
    "Workshop": dict(h=7.2, px=2.95, t=1.2, R=2.25, bar=6.1, wide=5.7, glow=(80, 126, 142), blade=SKY, knob=SNOW,
                     arm=SNOW, joint=SNOW, long=SKY2, short=SNOW),
    "WorkshopHalfway": dict(h=9.2, px=3.15, t=1.3, R=2.5, bar=8.1, wide=6.3, glow=(142, 126, 84), blade=SKY, knob=GOLD,
                            arm=SNOW, joint=GOLD, long=PEARL, short=SKY),
    "WorkshopMaxed": dict(h=11.6, px=3.45, t=1.4, R=2.8, bar=10.5, wide=6.32, glow=(142, 96, 134), blade=VIOLET, knob=GOLD,
                          arm=GOLD, joint=GOLD, long=VIOLET, short=SNOW),
}
WIDE = 6.64                                                         # half of the room the widest look had: nothing reaches farther
QUILL = {"WorkshopHalfway": (58, 30, 4), "WorkshopMaxed": (62, 40, 18, -4)}         # the angles the film knows (WorkshopFilm QUILL)
MOST = {"Workshop": 4200, "WorkshopHalfway": 4900, "WorkshopMaxed": 6000, "WorkshopPad": 500}
DAY = W.lamps(((.3, -1, .5), .46), ((-.35, -1, -.4), .26), ((-.4, .1, 1), .15), ((.4, .1, -1), .1), air=((.78, .85, 1, .6), (.6, .66, 1, .52)))
SUN = W.lamps(((.3, -1, .5), .46), ((-.35, -1, -.4), .26), ((-.4, .1, 1), .15), ((.4, .1, -1), .1), air=((1, .9, .76, .62), (1, .66, .46, .52)))


def rope(path, r, arm=False):
    """a string along a path [(x, y)], round and thickest in its middle; arm: a square bar with broken edges, for the arm of a wing"""
    n = 8
    ring = [(c, s) for c, s in ((1, .5), (.5, 1), (-.5, 1), (-1, .5), (-1, -.5), (-.5, -1), (.5, -1), (1, -.5))] if arm else [(math.cos(math.tau * j / n), math.sin(math.tau * j / n)) for j in range(n)]

    def make(_):
        v, m, k = [], [], len(path)
        for i, (x, y) in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, k - 1)]
            d = math.dist(a, b)
            up = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d)
            q = (r[0], r[1]) if arm else (r * (.72 + .28 * math.sin(math.pi * i / (k - 1))),) * 2
            for c, s in ring:
                v.append((x + q[0] * up[0] * c, y + q[0] * up[1] * c, q[1] * s))
                m.append((up[0] * c, up[1] * c, s))
        f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)]
        f += [list(range(n))[::-1], [(k - 1) * n + j for j in range(n)]]
        m = np.array(m) / np.linalg.norm(m, axis=1)[:, None]
        return np.array(v) @ W.B.T, m @ W.B.T, f
    p = np.array(path)
    b = W.Body((*np.ptp(p, axis=0) + .1, 1.0))
    b.make = make
    return b


def quill(h, at, a, n, w, deep, col, s, root):
    """one broad feather, widest past its middle, its end cut blunt; on the right side as named, on the left (s = -1) mirrored"""
    a = a if s > 0 else 180 - a
    side = [(0, root * w / 2), (.6 * n, w / 2), (n, .19 * w)]
    h.put((s * at[0], at[1], 0), plate([(x, -y) for x, y in side] + side[::-1], deep, True), turn(0, -7 * s, 0) @ turn(0, 0, a), col=col,         # swept back a little, off the upgrade pad
          up=(math.cos(math.radians(a)), math.sin(math.radians(a)), 0), bevel=min(.3 * deep, .15 * w))


def platform(L, out):
    """a round platform: a soft rim, a dark well with a fan in it, a grille over it; the three stand free in the rim, a hair apart"""
    R, r = L["R"], L["R"] - .42
    rim, well, fan, bars = Blocks(.2), Blocks(.1), Blocks(.1), Blocks(.1)
    flat = turn(90, 0, 0)
    rim.put((0, .18, 0), hoop(18, [(R, -.22, 1, -.2), (R, .06, 1, .3), (R - .2, .22, 0, 1), (r, .08, -1, .4), (r, -.22, -1, -.2)]), flat, col=SNOW, up=UPW)
    well.put((0, 0, 0), bowl(18, [(-.04, r - .02, 0, -1), (.02, r - .02, 0, 1)], 10), col=NAVY)
    for i in range(4):
        blade = [(.2, -.16), (r * .62, -.24 * r), (r * .9, -.16 * r), (r * .94, .1), (r * .6, .3), (.2, .16)]
        fan.put((0, .15, 0), plate(blade, .09), turn(0, 90 * i + 20, 0) @ turn(90 - 9, 0, 0), col=L["blade"], bevel=.02)
    fan.put((0, .03, 0), bowl(10, [(0, .46, 1, 0), (.21, .42, .8, .6), (.3, .2, .2, 1)]), col=L["knob"])
    for a in (45, 135):
        bars.put((0, .33, 0), (2 * r - .04, .1, .15), (0, a, 0), col=STEEL, bevel=.03)
    bars.put((0, .33, 0), hoop(10, [(r * .62 + .08, -.05, 1, -1), (r * .62 + .08, .05, 1, 1), (r * .62 - .08, .05, -1, 1), (r * .62 - .08, -.05, -1, -1)]), flat, col=STEEL, up=UPW)
    out += [("", q, DAY) for q in (rim, bars, fan, well)]


UPW = (0, 1, 0)


# the feathers of a wing from its tip down: (height of the root, degrees up, length). A back row makes the wing's outline, a front row wraps the arm
BACK = {"Workshop": ((7.9, 74, 4.9), (7.1, 57, 4.8), (6.2, 42, 4.1), (5.3, 28, 3.6), (4.3, 15, 3.2), (3.3, 3, 2.8), (2.3, -9, 2.3)),
        "WorkshopHalfway": ((10.2, 75, 5.4), (9.5, 60, 5.5), (8.6, 45, 4.8), (7.6, 31, 4.2), (6.5, 18, 3.8), (5.3, 6, 3.4), (4.1, -6, 3.0), (2.9, -18, 2.4)),
        "WorkshopMaxed": ((12.8, 76, 5.4), (12.0, 61, 5.6), (11.1, 46, 4.9), (10.1, 32, 4.3), (9.0, 18, 3.8))}
FRONT = {"Workshop": ((7.6, 63, 3.2), (6.2, 40, 2.15), (4.8, 18, 1.95), (3.4, -4, 1.75)),       # short enough to end before the upgrade pad
         "WorkshopHalfway": ((7.4, -4, 2.5), (5.8, -14, 2.6), (4.2, -24, 2.3)), "WorkshopMaxed": ((9.8, 6, 2.7),)}
QUILLS = {"WorkshopHalfway": (4.0, 3.6, 2.9), "WorkshopMaxed": (4.2, 3.8, 3.3, 2.9)}                # and those that open and close in the films
LOW = ((6.1, 22, 3.6), (5.2, 2, 3.6), (4.2, -18, 3.6), (3.2, -38, 3.5)), ((5.7, 12, 2.5), (4.5, -12, 2.5), (3.3, -36, 2.4))       # the second pair


def look(name):
    """[(piece, heap, light)]: the look; what is painted first wins where two pieces meet"""
    L = LOOKS[name]
    h, px, t = L["h"], L["px"], L["t"]
    top, out = name == "WorkshopMaxed", []
    light = SUN if top else DAY
    for s in (1, -1):
        side = "R" if s > 0 else "L"
        ball, post, cap, cloud = Blocks(.2), Blocks(.24), Blocks(.24), Blocks(.24)

        def row(q, rows, w, deep, col, x0=0):                          # each a little thicker than the one above it, so that its edge shows on both faces
            for i, (y, a, n) in enumerate(rows):
                x = max(x0, .31 * w * math.sin(math.radians(a)) - .2) if x0 else 0      # a steep one stands farther out, or the corner of its root comes through the arm
                quill(q, (px + x, y), a, min(n, (L["wide"] - px - x) / math.cos(math.radians(a))), w, deep + .09 * i, col, s, .62)

        # the arm: bowed, its middle nearer to the string than its ends, as the front edge of a raised wing
        post.put((0, 0, 0), rope([(s * (px + x), y) for x, y in ((.22, .3), (-.2, .36 * h), (-.2, .7 * h), (.22, h))][::s], (.46, .56 * t), True), col=L["arm"])
        cap.put((s * (px + .1), h + .25, 0), (1.35, 1.1, 1.4 * t), (0, 0, -s * 10), col=L["joint"], bevel=.3)
        row(cap, FRONT[name], 1.8, 1.2 * t, L["short"], -.15)
        row(cap, BACK[name], 1.9, .5, L["long"], -.1)
        if name == "Workshop":                                      # where the string is tied
            ball.put((s * (px - .62), L["bar"], 0), bowl(8, [(-.44, .36, .3, -1), (-.16, .52, 1, -.3), (.16, .52, 1, .3), (.44, .36, .3, 1)]), (0, 0, 90), col=WHITE)
            out.append((side + "BallGlow", ball, None))
        else:
            for k, (a, n) in enumerate(zip(QUILL[name], QUILLS[name])):
                q = Blocks(.24)
                row(q, ((h + (.9 if top else .8) - .15 * k, a, n),), 1.8, 1.2 + .1 * k, L["short"])
                out.append((side + "Quill%d" % (k + 1), q, light))
        if top:                                                     # the second pair of wings
            row(cap, LOW[1], 1.7, 1.2 * t, L["short"], -.15)
            row(cap, LOW[0], 1.8, .5, GOLD, -.1)
            cap.put((s * (px - .15), 6.7, 0), (1.25, 1.1, 1.36 * t), (0, 0, s * 4), col=GOLD, bevel=.3)
        r = np.random.default_rng(3 if s > 0 else 8)
        W.heap(cloud, r, [(s * (px + .1), .48, 0, 2.0, 1.1, 2.0), (s * (px + .6), .36, -.6, 1.2, .8, 1.1), (s * (px + .95), .42, .75, 1.7, .94, 1.2)], tilt=5)
        if top:
            W.heap(cloud, r, [(s * 2.1, 14.7, .3, .9, .7, .8), (s * 1.2, 15.9, -.4, .6, .5, .56), (s * 2.5, 16.7, .1, .66, .54, .6), (s * .55, 17.2, .3, .44, .38, .42)], tilt=14)
        out += [(side + "Cap", cap, light), (side + "Post", post, light), (side + "Plinth", cloud, DAY)]
    if top:                                                         # over the string: it belongs to the platform, which stands still in the films
        star_ = Blocks(.1)
        star_.put((0, L["bar"] + 2.0, 0), plate(star(1.35, .5), .9), col=((255, 170, 24), (255, 222, 84)), bevel=0)
        out.append(("", star_, SUN))
    platform(L, out)
    glow, n = Blocks(.1), 8
    glow.put((0, 0, 0), rope([(px * (2 * i / n - 1), L["bar"] - .3 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)], .3), col=WHITE)
    return [("Glow", glow, None)] + out


def pad():
    """the round upgrade pad: a soft white rim, a golden top"""
    p = Blocks(.1)
    p.put((0, 0, 0), bowl(24, [(0, 1.487, 1, 0), (.2, 1.487, 1, .3), (.3, 1.38, .3, 1), (.3, 1.24, 0, 1)]), col=SNOW)
    p.put((0, .06, 0), bowl(24, [(0, 1.2, 1, 0), (.31, 1.2, 1, .3), (.39, 1.1, .3, 1)]), col=GOLD)
    return [("", p, SUN)]


def bits():
    """WorkshopBits.glb, what the upgrade films throw about, near the lens too: the main object is a clod out of the hub's
    lawn, a stud across (grass with a stud on it, soil that crumbles away below), WorkshopBitsFeather a loose feather, 3
    studs long and near white, so that MeshPart.Color tints it"""
    import hub_stations as H
    p = H.M("WorkshopBits", extra=("Feather",))
    rim = [(0.5, 0.12), (0.34, 0.45), (-0.08, 0.5), (-0.42, 0.38), (-0.5, -0.08), (-0.38, -0.44), (0.04, -0.5), (0.44, -0.33)]
    grass, blade, soil, deep, stone = (112, 186, 78), (82, 150, 56), (134, 92, 62), (104, 70, 48), (176, 166, 156)
    at = lambda k: [(x * k, y * k) for x, y in rim]
    p.m.prism(at(1), 0.24, at=(0, 0, 0.3), pal=grass, axis="z", taper=0.95, uvflat=True)
    p.m.cyl(0.21, 0.1, at=(-0.06, 0.05, 0.45), pal=grass, sides=10, bev=0.02, uvflat=True)
    for x, y, a, h in ((0.43, 0.27, 38, 0.2), (0.14, 0.46, 78, 0.13), (-0.27, 0.42, 120, 0.22), (-0.45, 0.14, 172, 0.14), (-0.43, -0.27, 212, 0.22), (-0.16, -0.46, 262, 0.13), (0.25, -0.4, 300, 0.2)):
        p.m.blk((0.1, 0.24, h), (x, y, 0.2 - h / 2), rot=(0, 0, a), pal=blade, bot=(1, 0.55), uvflat=True)  # grass hangs over the soil
    p.m.prism(at(0.72), 0.34, at=(0, 0, 0.03), pal=soil, axis="z", taper=1.25, uvflat=True)
    p.m.prism([(y * 0.4 + 0.05, -x * 0.4) for x, y in rim], 0.34, at=(0, 0, -0.27), pal=deep, axis="z", taper=1.5, uvflat=True)
    p.m.blk((0.17, 0.15, 0.13), (0.36, -0.12, -0.02), rot=(18, 0, 30), pal=stone, bev=0.02, uvflat=True)
    p.m.blk((0.12, 0.12, 0.1), (-0.27, 0.22, -0.12), rot=(0, 24, 12), pal=stone, bev=0.02, uvflat=True)
    f, edge = p.x["Feather"], [(0.5, 0.2), (0.86, 0.34), (1.2, 0.44), (1.54, 0.49), (1.88, 0.48), (2.2, 0.41), (2.5, 0.3), (2.76, 0.16)]  # along it, how wide
    for s, pal, split in ((1, (255, 255, 255), 4), (-1, (228, 235, 250), 2)):  # its two vanes, each split once by the wind
        for i, ((x0, w0), (x1, w1)) in enumerate(zip(edge, edge[1:])):
            back = 0.17 if i == split else 0.0
            barb = [(x0, 0), (x1, 0), (x1 + 0.62 * w1 - back, s * w1 * (1 - back)), (x0 + 0.62 * w0, s * w0)]
            f.prism(barb[::s], 0.07, pal=pal, axis="z", uvflat=True)
    f.prism([(0, -0.045), (2.6, -0.02), (3.05, 0), (2.6, 0.02), (0, 0.045)], 0.15, pal=(206, 219, 244), axis="z", uvflat=True)
    for x, a in ((0.36, 150), (0.42, -150), (0.3, 128), (0.33, -128)):  # down at its foot
        ca, sa = math.cos(math.radians(a)) * 0.17, math.sin(math.radians(a)) * 0.17
        f.blk((0.3, 0.07, 0.05), (x - ca / 2, sa, 0), rot=(0, 0, -a), pal=(240, 244, 255), uvflat=True)
    for v in f.verts:  # its tip curls up, its middle sags
        v.z += 0.085 * (v.x - 1.1) ** 2 - 0.05
    return p


# ------------------------------------------------------------------------------------------------ files

def write(name, parts, glow=None):
    """<name>.glb and its line for hub_workshop.json; parts = {suffix: mesh}"""
    K.OUT = OUT
    K.export(name, [{"name": name + n, "mesh": m, "kind": "glow" if n.endswith("Glow") else "part"} for n, m in parts.items()])
    os.remove(os.path.join(OUT, name + ".json"))                    # all of them share one
    v = np.concatenate([W.game(m[0]) for m in parts.values()])
    lo, hi = v.min(0), v.max(0)
    f = lambda q: [round(float(x), 4) for x in q]                   # noqa: E731
    return {"tris": sum(len(m[1]) for m in parts.values()), "tris_per_object": {name + n: len(m[1]) for n, m in parts.items()}, "size": f(hi - lo), "objects": [name + n for n in parts],
            "centres": {name + n: f((W.game(m[0]).min(0) + W.game(m[0]).max(0)) / 2) for n, m in parts.items()}, "glow_color": glow, "bbox_min": f(lo), "bbox_max": f(hi),
            "stud": {name + n: False for n in parts}, "origin": "the middle of the platform on the floor", "front": "-Z (Roblox LookVector)"}


def lit(name, groups):
    """the pieces cut to fit into each other, lit together, joined by name"""
    made = W.build(*groups, reach=2.6, most=MOST[name], tol=11, least=.45)
    for n, m in made.items():
        assert K.holes(m[0], m[1]) == 0, name + n + " is open"
    return made


PAD = {"Workshop": 5.6, "WorkshopHalfway": 6.3, "WorkshopMaxed": 7.2}     # WorldConfig.Train.Stages: the upgrade pad beside each look, 1.8 in front


def beside(name, mesh, low, high):
    """how far from the middle of its upgrade pad (1.487 round) the look stays between two heights"""
    p = W.game(mesh[0])[np.array(mesh[1])]                          # points all over its faces, not only their corners
    w = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6
    q = np.einsum("wk,fkx->fwx", w, p).reshape(-1, 3)
    q = q[(q[:, 1] > low) & (q[:, 1] < high)]
    return float(np.hypot(np.abs(q[:, 0]) - PAD[name], q[:, 2] + 1.8).min())


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "WorkshopBits" in args:                                      # as it was: only on request
        import hub_stations as H
        H.JSON_NAME = "hub_workshop.json"
        H.prop(900, (3.8, 1.2, 1.3), 0.0, None, extra=("Feather",))(bits)
        H.REG["WorkshopBits"] = H.REG.pop("bits")
        print("BITS", H.build("WorkshopBits")["tris_per_object"])
        return
    names = [a for a in args if a in (*LOOKS, "WorkshopPad")] or [*LOOKS, "WorkshopPad"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    at = os.path.join(OUT, "hub_workshop.json")
    with open(at, encoding="utf-8") as fh:
        rows = json.load(fh)
    shown, bad = {}, []
    for n in names:
        made = lit(n, pad() if n == "WorkshopPad" else look(n))
        whole = {"": K.join(*[m for q, m in made.items() if not q.endswith("Glow")])}
        if n in LOOKS:
            whole["Glow"] = K.join(*[m for q, m in made.items() if q.endswith("Glow")])
            rows[n + "Film"] = write(n + "Film", made, list(LOOKS[n]["glow"]))
            post, px = rows[n + "Film"]["centres"][n + "FilmRPost"], LOOKS[n]["px"]
            bad += [f"{n}: the arm's middle is at {post[0]}, not {px}"] * (abs(post[0] - px) > .02)
            foot, wing = beside(n, whole[""], -1, .5), beside(n, whole[""], .5, 99)
            print("PAD  %-16s the foot stays %.2f from its middle, the wings above it %.2f" % (n, foot, wing))
            bad += [f"{n}: it stands on the upgrade pad or hangs over it"] * (min(foot, wing) < 1.487)
        rows[n] = write(n, whole, list(LOOKS[n]["glow"]) if n in LOOKS else None)
        bad += [f"{n}: {rows[n]['tris']} triangles, {MOST[n]} allowed"] * (rows[n]["tris"] > MOST[n])
        bad += [f"{n}: reaches x {rows[n]['bbox_max'][0]}"] * (rows[n]["bbox_max"][0] > WIDE + .01)
        bad += [f"{n}: {w}" for w in W.flicker([(n + q, W.game(m[0]), m[1]) for q, m in whole.items()])]
        print("LOOK %-16s %5d tris  %s .. %s" % (n, rows[n]["tris"], rows[n]["bbox_min"], rows[n]["bbox_max"]))
        shown[n] = whole
    with open(at, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rows, fh, indent=1)
    print("FAULTS", bad or "none")
    if "views" in args:
        for n in names:
            W.COLORS[n + "Glow"] = LOOKS[n]["glow"] if n in LOOKS else WHITE[0]
            views(n, shown[n])


def views(name, parts):
    """from the plaza, its side, the pen, three quarters from the plaza and from above, and beside a player"""
    W.stage(front=-1)
    man = Blocks(.12)
    for c, size in (((0, 1.05, 1.4), (1.9, 2, .95)), ((0, 3, 1.4), (1.95, 2, 1)), ((-1.45, 3, 1.4), (.9, 2, .95)), ((1.45, 3, 1.4), (.9, 2, .95)), ((0, 4.55, 1.4), (1.15, 1.15, 1.15))):
        man.put(c, size, col=((120, 126, 150), (170, 176, 196)))
    W.stand(W.objects(name, parts))
    if name in LOOKS:
        W.stand(W.objects("man", {"": man.mesh()}))
    ground = Blocks(.1)
    ground.put((0, -.6, 0), (60, 1, 60), col=((156, 206, 112), (156, 206, 112)), bevel=0)
    W.stand(W.objects("ground", {"": ground.mesh()}))
    v = np.concatenate([W.game(m[0]) for m in parts.values()])
    c, big = (v.min(0) + v.max(0)) / 2, np.linalg.norm(np.ptp(v, axis=0))
    for i, (x, y, z) in enumerate(((0, .12, -1), (1, .16, -.1), (0, .2, 1), (.6, .3, -.8), (-.5, .95, -.6), (-.45, .12, -1))):
        q = np.array((x, y, z)) / np.linalg.norm((x, y, z))
        W.shoot(f"{name}_{i}.jpg", tuple(c + q * big * 1.45), tuple(c), 44, (640, 720))


if __name__ == "__main__":
    main()
