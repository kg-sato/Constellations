"""RealCards (spike M3): alpha feather cards on a real wing layout. Throwaway spike.

blender -b --factory-startup -P tools/art/wingspike/real_m3.py [-- noprev]

Paints a 1024 feather atlas (primary x2, secondary x2, covert, small covert) with numpy, then lays one gently bent card
per feather in anatomical rows (flight, greater/median/lesser/marginal coverts, alula). Cards are back-to-back
duplicates so the single-sided Roblox MeshPart reads from both sides. Writes RealCards.glb/.blend/.json, the atlas PNG
and Eevee previews into assets/models/WingSpike/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real_common as R

NAME = "RealCards"
SEGS = {"flight": 3, "greater": 2, "median": 2, "lesser": 1, "marginal": 1, "alula": 1, "scapular": 2}


def build_wing(feathers):
    verts, faces, uvs = [], [], []
    for f in feathers:
        ns = SEGS[f["row"]]
        n, d = R.outer_normal(f), f["dir"]
        dorsal = n[1] * d[0] - n[0] * d[1] > 0     # (t,s-) -> (t,s+) -> (t+1,s+) -> (t+1,s-) faces +h when true
        for front in (True, False):
            b = len(verts)
            for i in range(ns + 1):
                for s in (-1, 1):
                    verts.append(R.to_world(*R.card_point(f, i / ns, s)))
            for i in range(ns):
                q = [b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2]
                tq = [(i / ns, -1), (i / ns, 1), ((i + 1) / ns, 1), ((i + 1) / ns, -1)]
                if dorsal != front:
                    q, tq = q[::-1], tq[::-1]
                faces.append(q)
                uvs.append([R.card_uv(f, t, s) for t, s in tq])
    return verts, faces, uvs


def main():
    import bpy
    R.reset()
    os.makedirs(R.OUT, exist_ok=True)
    png = os.path.join(R.OUT, NAME + "_atlas.png")
    img = R.np_to_image(R.make_atlas(), NAME + "_atlas", png)
    mat = R.tex_material(NAME + "_mat", img, alpha_clip=True)
    feathers = R.layout(jitter=1.0)
    wl = R.mesh_object("WingL", *build_wing(feathers))
    wl.data.materials.append(mat)
    wr = R.mirror_copy(wl, "WingR")
    counts = {}
    for f in feathers:
        counts[f["row"]] = counts.get(f["row"], 0) + 1
    notes = ("M3 alpha feather cards: numpy-painted 1024 atlas (2 primary, 2 secondary, covert, small covert; rachis, "
             "angled barbs, clump splits, downy base, gold primary tips). %d cards per wing (%s), bent along their length "
             "(flight 3 segments, greater/median 2, small 1), laid in anatomical rows with each inner feather on top of "
             "its outer neighbour (roof tiles toward the body) and rows stacked 0.08 studs apart. Every card is a "
             "back-to-back duplicate so it reads from both sides without double-sided rendering. Needs alpha CUTOUT "
             "(glTF MASK 0.5); Roblox alpha is blended, so check sorting in Studio." % (len(feathers), counts))
    info = R.export([wl, wr], NAME, True, png, notes, extra=dict(cards_per_wing=len(feathers), rows=counts))
    if "noprev" not in sys.argv:
        R.render_views(NAME, [wl, wr])
        R.render_views(NAME + "_nodummy", [wl, wr], views=("back", "back34"), with_dummy=False)
        R.render_views(NAME + "_close", [wl], views=("back", "back34"), with_dummy=False, size=1024)
    return info


main()
