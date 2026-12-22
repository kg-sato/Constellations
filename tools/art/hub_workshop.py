"""hub_workshop: the Workshop in front of every pet pen in its three looks, and the round upgrade pad beside it
(owner-approved board qa/canvas/9-training/v4-workshop-simple, drawn by tools/art/concepts_v4.py `station`; the pad is
TFA-19's). Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -P tools/art/hub_workshop.py -- [Workshop|WorkshopHalfway|WorkshopMaxed|WorkshopPad] [views]
  ... -- film      the three looks in pieces for the upgrade films, and WorkshopBits, what flies about in them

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


def look(name, film=False):
    """film: the same look in pieces, each its own object, for the upgrade films (src/client/Cine/WorkshopFilm), where the
    machine works: per side (L = -x in game) Plinth, Post, Cap and Quill1.. (its feathers) or Ball, and one Star; the mat
    is the main object and the bar the Glow, as in the whole look"""
    L = LOOKS[name]
    h, w, t = L["h"], L["w"], L["t"]
    p = M(name + "Film", extra=PIECES[name]) if film else M(name)
    bolt = tuple(round(c * 0.88) for c in L["post"])  # the board's bolts show by their shading, which the hub's flat light drops
    for s in p.sides():  # the +x post, mirrored
        def part(piece):  # Blender's +x is -x in game
            return p.x[("L" if s > 0 else "R") + piece] if film else p.m
        px = w / 2
        # plinth (its underside carries the StudUV), post from inside it, a round bolt every 2 studs front and back,
        # the cap over the post's top
        part("Plinth").blk((1.9 * t, 1.9 * t, 0.74), (px, 0, 0.33), pal=L["trim"], bev=0.12, uvflat="ftblr")
        part("Post").blk((1.05 * t, 1.05 * t, h - 0.3), (px, 0, (h + 0.3) / 2), pal=L["post"], bev=0.1, uvflat=True)
        for k in range(1, int(h // 2)):
            for f in (-1, 1):
                part("Post").cyl(0.26 * t, 0.12, at=(px, f * 0.54 * t, k * 2), rot=(90, 0, 0), pal=bolt, sides=12)
        part("Cap").blk((1.5 * t, 1.5 * t, 0.6), (px, 0, h), pal=L["trim"], bev=0.1, uvflat=True)
        z = h + 0.3  # the cap's top
        if name == "Workshop":
            ball(part("BallGlow") if film else p.g, (px, 0, z + 0.35), 0.5, L["glow"])
        elif name == "WorkshopHalfway":
            for k, (ln, a) in enumerate(((2.3, 58), (1.8, 30), (1.3, 4))):  # three white feathers, staggered in depth
                feather(part("Quill%d" % (k + 1)), px, z + 0.5 - 0.15 * k, 0.04 * k, ln, a, 0.24, 0.32, 0.3, WHITE)
        else:
            for k, (ln, a) in enumerate(((3.4, 62), (2.8, 40), (2.2, 18), (1.5, -4))):
                feather(part("Quill%d" % (k + 1)), px, z + 0.6 - 0.15 * k, 0.04 * k, ln, a, 0.3, 0.4, 0.36, GOLD)
            part("Star").prism(S.star_pts(5, 0.62, 0.62 * 0.46), 0.35, at=(px, -0.75, z - 1.6), pal=STAR, axis="y", bev=0.03)
    p.g.cyl(0.24 * t, w, at=(0, 0, h - 1.1), rot=(0, 90, 0), pal="white", sides=16, bev=0.05)  # the bar, its ends inside the posts
    p.m.cyl(0.36 * w, 0.24, at=(0, 0, 0.12), pal=L["trim"], sides=32, bev=0.06)  # the mat: rim, then its top
    p.m.cyl(0.3 * w, 0.24, at=(0, 0, 0.2), pal=L["mat"], sides=32, bev=0.06)
    if not film:
        print("BAR %s centre z %.2f, top of the look %.2f" % (name, h - 1.1, max(v.z for v in p.m.verts + p.g.verts)))
    return p


PIECES = {name: [s + piece for s in "LR" for piece in ("Plinth", "Post", "Cap") + more] for name, more in (
    ("Workshop", ("BallGlow",)), ("WorkshopHalfway", ("Quill1", "Quill2", "Quill3")),
    ("WorkshopMaxed", ("Quill1", "Quill2", "Quill3", "Quill4", "Star")))}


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


def bits():
    """WorkshopBits.glb, what the upgrade films throw about, near the lens too: the main object is a clod out of the hub's
    lawn, a stud across (grass with a stud on it, soil that crumbles away below), WorkshopBitsFeather a loose feather, 3
    studs long and near white, so that MeshPart.Color tints it"""
    p = M("WorkshopBits", extra=("Feather",))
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


def films():
    """the three looks in pieces, <look>Film.glb: together exactly the look's own faces"""
    for name in LOOKS:
        H.REG[name + "Film"] = dict(H.REG[name], build=lambda name=name: look(name, True), extra=tuple(PIECES[name]))
        row = H.build(name + "Film")
        flat = lambda q: sorted((round(v.x, 4), round(v.y, 4), round(v.z, 4)) for part in [q.m, q.g] + list(q.x.values()) for v in part.verts)
        assert flat(look(name, True)) == flat(look(name)), name + ": the pieces are not the look"
        assert set(row["objects"]) == {name + "Film", name + "FilmGlow"} | {name + "Film" + e for e in PIECES[name]}
        print("FILM %s PASS %d objects %d tris" % (name, len(row["objects"]), row["tris"]))
    H.REG["WorkshopBits"] = dict(H.REG["Workshop"], build=bits, extra=("Feather",))
    row = H.build("WorkshopBits")
    assert set(row["objects"]) == {"WorkshopBits", "WorkshopBitsFeather"} and row["tris"] < 900, row
    print("BITS PASS", row["tris_per_object"], row["size"])


if __name__ == "__main__":
    if "film" in sys.argv:
        films()
    else:
        H.main(only=list(LOOKS) + ["WorkshopPad"])
