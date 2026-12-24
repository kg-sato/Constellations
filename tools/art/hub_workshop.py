"""hub_workshop: WorkshopBits, what the upgrade films (Cine/WorkshopFilm) throw about: a clod out of the hub's lawn and a loose feather.
    blender -b --factory-startup -P tools/art/hub_workshop.py
writes assets/models/HubProps/WorkshopBits.glb and its row in hub_workshop.json; `python tools/hub_props_swap.py WorkshopBits` installs it. The
start gate in its three looks and the upgrade pad, which this script made too until 2026-12-23, come from hub_portal.py; the old ones are in git
(28519a4f)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_stations as H  # noqa: E402


def bits():
    """WorkshopBits.glb, what the upgrade films throw about, near the lens too: the main object is a clod out of the hub's
    lawn, a stud across (grass with a stud on it, soil that crumbles away below), WorkshopBitsFeather a loose feather, 3
    studs long and near white, so that MeshPart.Color tints it"""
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


if __name__ == "__main__":
    H.JSON_NAME = "hub_workshop.json"
    H.prop(900, (3.8, 1.2, 1.3), 0.0, None, extra=("Feather",))(bits)
    H.REG["WorkshopBits"] = H.REG.pop("bits")
    print("BITS", H.build("WorkshopBits")["tris_per_object"])
