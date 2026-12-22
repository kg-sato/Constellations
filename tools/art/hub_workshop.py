"""hub_workshop: the Workshop in front of every pet pen in its three looks, and the round upgrade pad beside it
(owner-approved board qa/canvas/9-training/v4-workshop-simple, drawn by tools/art/concepts_v4.py `station`; the pad is
TFA-19's). Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_workshop.py -- [Workshop|WorkshopHalfway|WorkshopMaxed|WorkshopPad] [views]

Uses hub_stations as the library (contract, checks, renders). A look is two posts on plinths with round bolts, a cap and
a finial on each, one glowing bar between them (the <Name>Glow object, Neon in game) and a round mat under the bar:
nothing else. The looks follow the pen owner's Workshop levels (WorldConfig.Train.Stages): Workshop = Start (wood, gold
balls, which glow with the bar), WorkshopHalfway (blue, white wings), WorkshopMaxed (purple and gold, gold wings, a star
on each post). Origin = the middle of the mat on the floor, front (-Y) = the plaza. WorldBuilder/Plots stands all three
on WorldConfig.Train.Rig and shows one; the trainee hangs from its bar, 1.4 studs behind it, so their wings beat behind
the posts. It puts a WorkshopPad beside each look, PAD studs to its right and 1.8 to its front.
The board's pieces are smooth: only hidden faces (the plinths' undersides, a block inside the pad) carry StudUV, which
the library's check asks of every main object.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import hub_stations as H  # noqa: E402
from hub_stations import M, S  # noqa: E402

H.JSON_NAME = "hub_workshop.json"

# concepts_v4.station(x, h, w, post, trim, glow, cap, t): post height h, post spacing w, thickness t; mat = the board's
# glowing mat top as a plain colour (Neon would bloom on the floor); pad = the pad's distance to the right (w / 2 + 2.6,
# the Maxed one 0.1 further so it clears the plinth's corner). The colours are not concepts_v4's numbers: the hub's light
# deepens the plaza side (blue (58, 110, 235) showed as (16, 98, 245)) and washes out the flat tops, so each was moved,
# from captures in game, to come out as the board's picture has it.
LOOKS = {
    "Workshop": dict(h=7.2, w=6.0, t=1.0, post=(192, 150, 102), trim=(146, 110, 80), mat=(255, 200, 60), glow=(255, 196, 70), pad=5.6),
    "WorkshopHalfway": dict(h=9.2, w=7.4, t=1.15, post=(104, 146, 255), trim=(240, 246, 255), mat=(80, 222, 245), glow=(70, 235, 255), pad=6.3),
    "WorkshopMaxed": dict(h=11.6, w=9.0, t=1.35, post=(132, 94, 210), trim=(255, 194, 72), mat=(250, 136, 225), glow=(255, 96, 220), pad=7.2),
}
WHITE, GOLD, STAR = (250, 250, 255), (255, 194, 72), (255, 235, 180)
SPOT = 1.4  # the trainee's spot behind the bar (WorldConfig.Train.Spot - Rig): where the views put the avatar


def ball(part, at, r, pal):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
    part._take(bm, pal, local=S.T(at))


def feather(part, x, z, y, length, a, wr, wm, depth, pal):
    """one flat feather from (x, z), `a` degrees up from +x: the board's 5-point kite (full width wr at the root, wm at
    0.8 of its length, a point at the tip)"""
    pts = [(0, -wr), (length * 0.8, -wm), (length, 0), (length * 0.8, wm), (0, wr)]
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    part.prism([(x + u * ca - v * sa, z + u * sa + v * ca) for u, v in pts], depth, at=(0, y, 0), pal=pal, axis="y",
               bev=0.03)


def look(name):
    L = LOOKS[name]
    h, w, t = L["h"], L["w"], L["t"]
    p = M(name)
    bolt = tuple(round(c * 0.88) for c in L["post"])  # the board's bolts show by their shading, which the hub's flat light drops
    for _ in p.sides():  # the +x post, mirrored
        px = w / 2
        # plinth (its underside carries the StudUV), post from inside it, a round bolt every 2 studs front and back,
        # the cap over the post's top
        p.m.blk((1.9 * t, 1.9 * t, 0.74), (px, 0, 0.33), pal=L["trim"], bev=0.12, uvflat="ftblr")
        p.m.blk((1.05 * t, 1.05 * t, h - 0.3), (px, 0, (h + 0.3) / 2), pal=L["post"], bev=0.1, uvflat=True)
        for k in range(1, int(h // 2)):
            for f in (-1, 1):
                p.m.cyl(0.26 * t, 0.12, at=(px, f * 0.54 * t, k * 2), rot=(90, 0, 0), pal=bolt, sides=12)
        p.m.blk((1.5 * t, 1.5 * t, 0.6), (px, 0, h), pal=L["trim"], bev=0.1, uvflat=True)
        z = h + 0.3  # the cap's top
        if name == "Workshop":
            ball(p.g, (px, 0, z + 0.35), 0.5, L["glow"])
        elif name == "WorkshopHalfway":
            for k, (ln, a) in enumerate(((2.3, 58), (1.8, 30), (1.3, 4))):  # three white feathers, staggered in depth
                feather(p.m, px, z + 0.5 - 0.15 * k, 0.04 * k, ln, a, 0.24, 0.32, 0.3, WHITE)
        else:
            for k, (ln, a) in enumerate(((3.4, 62), (2.8, 40), (2.2, 18), (1.5, -4))):
                feather(p.m, px, z + 0.6 - 0.15 * k, 0.04 * k, ln, a, 0.3, 0.4, 0.36, GOLD)
            p.m.prism(S.star_pts(5, 0.62, 0.62 * 0.46), 0.35, at=(px, -0.75, z - 1.6), pal=STAR, axis="y", bev=0.03)
    p.g.cyl(0.24 * t, w, at=(0, 0, h - 1.1), rot=(0, 90, 0), pal="white", sides=16, bev=0.05)  # the bar, its ends inside the posts
    p.m.cyl(0.36 * w, 0.24, at=(0, 0, 0.12), pal=L["trim"], sides=32, bev=0.06)  # the mat: rim, then its top
    p.m.cyl(0.3 * w, 0.24, at=(0, 0, 0.2), pal=L["mat"], sides=32, bev=0.06)
    print("BAR %s centre z %.2f, top of the look %.2f" % (name, h - 1.1, max(v.z for v in p.m.verts + p.g.verts)))
    return p


def Workshop():
    return look("Workshop")


def WorkshopHalfway():
    return look("WorkshopHalfway")


def WorkshopMaxed():
    return look("WorkshopMaxed")


for _fn in (Workshop, WorkshopHalfway, WorkshopMaxed):
    _L = LOOKS[_fn.__name__]
    _wide = _L["w"] / 2 + {"Workshop": 0.95 * _L["t"], "WorkshopHalfway": 2.4, "WorkshopMaxed": 2.6}[_fn.__name__]
    H.prop(4000, (2 * _wide + 0.4, _L["h"] + 4.3, 0.72 * _L["w"] + 0.2), 0.0, _L["glow"], sym=True,
           human=(0, SPOT, 0))(_fn)


@H.prop(600, (3.0, 0.5, 3.0), 0.0, (255, 205, 20), sym=True, human=(2.2, 0, 0))
def WorkshopPad():
    p = M("WorkshopPad")
    p.m.cyl(1.5, 0.3, at=(0, 0, 0.15), pal=(146, 156, 178), sides=24, bev=0.05)
    p.m.cyl(1.22, 0.3, at=(0, 0, 0.3), pal=(255, 178, 55), sides=24, bev=0.05)
    p.m.blk((1.4, 1.4, 0.1), (0, 0, 0.13), pal=(146, 156, 178))  # hidden inside the rim: the StudUV face the check asks for
    return p


if __name__ == "__main__":
    H.main(only=list(LOOKS) + ["WorkshopPad"])
