"""frost_props: what Frostfall (docs/FROSTFALL.md) brings into the hub, the event's six pictures and icon_afk, the sleeping moon of the
bonus for time away. Headless Blender 4.3 only.

  "<blender.exe>" -b --factory-startup -t 4 -P tools/art/frost_props.py -- [HubFrostSleigh|OlympusPotion] [views]
  "<blender.exe>" -b --factory-startup -t 4 -P tools/art/frost_props.py -- icons [icon_snowflake ...]
  python -P tools/art/frost_props.py cut [icon_snowflake ...]        the pictures' edge and shadow, into assets/ui

Library and contract of the models: hub_stations.py (front = Blender -Y, 1 m = 1 stud, Blender (x, y, z) -> Roblox (-x, z, y)).
  HubFrostSleigh   the event's stand: Boreas' sleigh on a drift of block snow, a snowman with a gold laurel on the coach box,
                   the Olympus Potion as the star of the load. WingL (near), WingR (far) and Arm are moved by HubAmbience
  OlympusPotion    the bottle alone, two studs high; Cork, CorkWingL and CorkWingR are parts of their own (Cine/PotionFilm)
Names that end in GlassGlow and IceGlow are see-through shells: Glow keeps them out of the baked light (relight.py), so that what
is inside them is lit as if they were not there; the JSON's "glass" gives each its colour and transparency (hub_props_swap.py).
"""
import json, math, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OLYMPUS = {"nectar": (255, 196, 60), "shell": (255, 246, 214, .62), "ice": (150, 214, 255, .42)}


def models():
    import bmesh
    import hub_stations as H
    import hub_shops as shops
    from hub_stations import M, S, Vector

    H.JSON_NAME = "hub_frost.json"
    H.PAL.update({"snow": (247, 250, 255), "snowD": (190, 216, 250), "ice": (150, 208, 250), "blue": (78, 134, 240), "blueD": (52, 92, 204),
                  "coal": (38, 44, 84), "carrot": (255, 146, 50), "rose": (240, 78, 112), "roseL": (255, 150, 176), "plush": (255, 226, 236),
                  "twig": (150, 98, 66), "corkL": (226, 170, 112), "corkD": (190, 132, 82), "shade": (62, 98, 178), "cheek": (255, 176, 196)})
    feather = shops.feather
    H.round = lambda v, n=0: round(v, max(n, 4))  # its check rounds a part's volume to a tenth: a cork's wing has less
    base, copy = H.check, H._copy

    def check(name):
        """the stand's check without its rule about studs: a bottle, a mitten and a snowman have none"""
        _, res = base(name)
        res.pop("stud_uv")
        return all(res.values()), res

    def see_through(name, *a, **k):
        """the check pictures, with the shells as they are in the game"""
        root, obs = copy(name, *a, **k)
        for o in obs:
            shell = next((v for k2, v in (("GlassGlow", OLYMPUS["shell"]), ("IceGlow", OLYMPUS["ice"])) if o.name.split(".")[0].endswith(k2)), None)
            if shell:
                mat = S.flat_mat(shell[:3])
                bs = next(n for n in mat.node_tree.nodes if n.type in ("BSDF_PRINCIPLED", "EMISSION", "BSDF_DIFFUSE"))
                out = next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
                clear, blend = mat.node_tree.nodes.new("ShaderNodeBsdfTransparent"), mat.node_tree.nodes.new("ShaderNodeMixShader")
                blend.inputs[0].default_value = shell[3]
                mat.node_tree.links.new(bs.outputs[0], blend.inputs[1])
                mat.node_tree.links.new(clear.outputs[0], blend.inputs[2])
                mat.node_tree.links.new(blend.outputs[0], out.inputs[0])
                mat.use_backface_culling = True
                o.data.materials.clear()
                o.data.materials.append(mat)
        return root, obs
    H.check, H._copy = check, see_through

    def soft(part, size, at=(0, 0, 0), rot=(0, 0, 0), pal="snow", r=None, seg=2, uvflat=True):
        """a block with round edges, as the clouds are made of"""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=r or .22 * min(size), segments=seg, affect="EDGES", profile=.5, clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        part._take(bm, pal, 0, False, S.T(at) @ S.R(rot), uvflat)

    def lathe(part, prof, at=(0, 0, 0), rot=(0, 0, 0), pal="gold", sides=12, uvflat=True):
        """one closed skin turned from [(radius, height)]: nothing inside it that a see-through shell would show"""
        bm = bmesh.new()
        rings = []
        for r, z in prof:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * (i + .5) / sides), r * math.sin(2 * math.pi * (i + .5) / sides), z)) for i in range(sides)])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        part._take(bm, pal, 0, False, S.T(at) @ S.R(rot), uvflat)

    def flake_pts(R):
        """the outline of a chunky six-armed snowflake, so that one piece has no crossing bars in it"""
        a, b, ub, lb = .165 * R, .13 * R, .60 * R, .36 * R
        out = []
        for k in range(6):
            t = math.radians(60 * k + 90)
            half = []
            for e in (-1, 1):
                s = (a + .5 * e * b) / .866
                half.append((ub + .866 * e * b + .5 * s, a))
                half.append((ub + .866 * e * b + .5 * lb, .866 * lb - .5 * e * b))
            side = [(1.732 * a, a), half[0], half[1], half[3], half[2], (R - .5 * a, a), (R, .5 * a)]
            whole = [(u, -v) for u, v in side] + [(u, v) for u, v in side[:0:-1]]
            out += [(u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)) for u, v in whole]
        return out

    def flake(part, R, at, rot, pal, thick=None):
        part.prism(flake_pts(R), thick or .34 * R, at=at, rot=rot, pal=pal, axis="y", uvflat=True)

    def cloudlet(part, at, k, yaw):
        """three round blocks: a small cloud in the nectar"""
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for u, w, size in ((0, .05, .26), (-.17, -.02, .19), (.16, -.03, .17)):
            soft(part, (size * k, size * k * .8, size * k * .9), (at[0] - u * k * s, at[1] + u * k * c, at[2] + w * k), (0, 0, yaw + 90), "snow", .3 * size * k, 1)

    def potion(p, cork, corkL, corkR, glass):
        """the Olympus Potion with its foot on the floor of the present frame, 2.2 high"""
        # nectar up to a little under the shoulder, the glass round it, gold below and above
        lathe(p.g, ((.20, .13), (.42, .24), (.55, .47), (.57, .70), (.50, .93), (.42, 1.04)), pal="white")
        lathe(glass, ((.26, .06), (.50, .17), (.66, .44), (.69, .70), (.60, .97), (.42, 1.17), (.25, 1.27)), pal="white")
        lathe(p.m, ((.46, -.02), (.46, .05), (.37, .11), (.34, .20)), pal="gold")
        for ang, z in ((-68, .60), (-122, .82), (-8, .80), (48, .50), (98, .80), (158, .52), (205, .74)):
            a = math.radians(ang)
            cloudlet(p.m, (.55 * math.cos(a), .55 * math.sin(a), z), .92, ang)
        for x, y, k in ((-.12, -.08, 1.0), (.2, .1, .8)):  # and two that swim on top
            cloudlet(p.m, (x, y, 1.06), k, 70)
        lathe(p.m, ((.30, 1.22), (.345, 1.25), (.345, 1.31), (.245, 1.37), (.235, 1.53), (.33, 1.56), (.33, 1.64), (.27, 1.67)), pal="gold")
        for y, turn in ((-.36, 0), (.36, 180)):
            p.m.prism(S.star_pts(5, .19, .085), .09, at=(0, y, 1.275), rot=(0, 0, turn), pal="goldD", axis="y", uvflat=True)
        for s in p.sides():
            soft(p.m, (.2, .24, .24), (.35, .0, 1.32), pal="snow", r=.06, seg=1)
            for i, (ang, L) in enumerate(((44, .62), (19, .84), (-6, .74))):
                feather(p.m, (.36, 1.33 - .05 * i), ang, L, .27, .13, "snow", .034 * (i - 1), yaw=14)
        lathe(cork, ((.19, 1.60), (.215, 1.80), (.25, 1.84), (.25, 1.93), (.21, 1.97)), pal="corkL", sides=10, uvflat=False)
        for s in p.sides():
            w = corkR if s > 0 else corkL
            for i, (ang, L) in enumerate(((62, .34), (30, .44))):
                feather(w, (.225, 1.89 - .03 * i), ang, L, .19, .1, "snow", .03 * i, yaw=10)

    GLASS = {}

    def glassed(p, shells):
        p.kinds = {k: "glass" for k in shells}
        GLASS[p.m.name] = shells
        return p

    @H.prop(3500, (2.6, 2.4, 1.6), 0.0, OLYMPUS["nectar"], extra=("Cork", "CorkWingL", "CorkWingR", "GlassGlow"), back=True, human=(2.8, 0, 0))
    def OlympusPotion():
        p = M("OlympusPotion", extra=("Cork", "CorkWingL", "CorkWingR", "GlassGlow"))
        potion(p, p.x["Cork"], p.x["CorkWingL"], p.x["CorkWingR"], p.x["GlassGlow"])
        return glassed(p, {"OlympusPotionGlassGlow": OLYMPUS["shell"]})

    BODY = [(-3.95, 1.7), (3.1, 1.7), (3.95, 2.35), (4.3, 3.5), (3.7, 3.72), (3.3, 3.25), (-2.75, 3.25), (-3.3, 3.95), (-3.7, 5.0), (-4.5, 5.25), (-4.62, 4.2), (-4.4, 2.6)]
    RIM = [(4.08, 3.66), (3.5, 3.5), (3.2, 3.32), (-2.7, 3.32), (-3.2, 3.96), (-3.62, 5.0), (-4.1, 5.3), (-4.6, 5.2)]
    RUN = [(-4.5, 1.02), (3.35, 1.02), (4.2, 1.3), (4.7, 1.95), (4.72, 2.62), (4.3, 2.98)]
    MID = 3.4  # the sleigh's middle line; it is 2.9 wide, so that a wing has room on each side of it

    def path(part, pts, y, wide, thick, pal):
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            d = Vector((b[0] - a[0], 0, b[1] - a[1]))
            part.blk((d.length + thick * .8, wide + .03 * (i % 2), thick), ((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2),
                     rot=(0, math.degrees(math.atan2(-d.z, d.x)), 0), pal=pal, bev=.09, uvflat=True)

    def snowman(p, x, y, z):
        """the merchant, his face to the visitor"""
        m = p.m
        with p.pet.at((x, y, z)):
            soft(m, (2.1, 1.95, 1.75), (0, 0, .86), pal="snow", r=.55, seg=3)
            soft(m, (1.72, 1.6, 1.45), (0, -.02, 2.32), pal="snow", r=.47, seg=3)
            for s in p.sides():
                soft(m, (.2, .14, .32), (.35, -.80, 2.42), pal="coal", r=.06, seg=1)
                soft(m, (.075, .06, .1), (.385, -.875, 2.5), pal="white", r=.02, seg=1)
                soft(m, (.3, .1, .18), (.56, -.755, 2.13), rot=(0, 0, 14), pal="cheek", r=.045, seg=1)
                soft(m, (.13, .1, .12), (.17, -.815, 1.93), pal="coal", r=.035, seg=1)
                soft(m, (.13, .1, .12), (.32, -.79, 2.02), pal="coal", r=.035, seg=1)
                for i, (ang, L) in enumerate(((60, .95), (32, 1.1), (4, .9))):  # his own small wings, behind him
                    feather(m, (.86, 1.45 - .08 * i), ang, L, .46, .2, "snow", .98 + .045 * i, yaw=-14)
            soft(m, (.13, .1, .12), (0, -.82, 1.9), pal="coal", r=.035, seg=1)
            m.spike((0, -.74, 2.24), (.05, -1.42, 2.18), .3, pal="carrot", sides=6)
            for k in range(3):
                soft(m, (.2, .12, .2), (0, -.985 + .0 * k, 1.28 - .36 * k), pal="gold", r=.05, seg=1)
            # the scarf: a thick ring where the two blocks meet, its ends down his left side
            soft(m, (1.66, 1.56, .4), (0, -.01, 1.66), rot=(0, 2, 0), pal="rose", r=.15, seg=2)
            soft(m, (.5, .3, .46), (.5, -.82, 1.6), rot=(0, 10, 0), pal="roseL", r=.1, seg=1)
            soft(m, (.4, .19, .98), (.56, -1.035, 1.08), rot=(0, -7, 0), pal="rose", r=.06, seg=1)
            soft(m, (.43, .22, .2), (.605, -1.035, .72), rot=(0, -7, 0), pal="snow", r=.05, seg=1)
            # the gold laurel: two rows of leaves round the head, open over the brow
            leaf = [(-.3, 0), (-.08, .15), (.14, .13), (.34, 0), (.14, -.13), (-.08, -.15)]
            for s in p.sides():
                for k in range(6):
                    a = math.radians(-66 + 29 * k)
                    for up in (-1, 1):
                        out = 1.035 + .011 * k + .02 * up
                        m.prism(leaf, .11, at=(.88 * math.cos(a) * out, .82 * math.sin(a) * out, 3.0 + .02 * k + .13 * up), rot=(0, 30 * up, math.degrees(a) - 90),
                                pal="gold" if up > 0 else "goldD", axis="y", uvflat=True)
            # the resting arm lies on the goods beside him; the other one waves (an object of its own)
            m.blk((.86, .17, .17), (-1.3, -.42, 1.05), rot=(0, 24, 8), pal="twig", bev=.05, uvflat=True)
            soft(m, (.42, .36, .42), (-1.72, -.48, 1.2), pal="rose", r=.12, seg=1)
            w = p.x["Arm"]
            w.blk((.17, .17, 1.35), (1.22, -.2, 1.86), rot=(0, 26, 0), pal="twig", bev=.05, uvflat=True)
            soft(w, (.52, .4, .58), (1.56, -.2, 2.62), rot=(0, 14, 0), pal="rose", r=.15, seg=2, uvflat=False)
            soft(w, (.2, .24, .3), (1.24, -.22, 2.56), rot=(0, -32, 0), pal="rose", r=.07, seg=1)
            soft(w, (.42, .34, .2), (1.45, -.2, 2.3), rot=(0, 14, 0), pal="snow", r=.07, seg=1)

    @H.prop(12000, (10, 11, 7.5), 0.0, OLYMPUS["nectar"], zones=[((-1.7, -1.5, .8), (2.8, .9, 9.0))], yfront=-1.5, back=True,
            extra=("WingL", "WingR", "Arm", "GlassGlow", "IceGlow"), human=(7.6, 0, 0))
    def HubFrostSleigh():
        p = M("HubFrostSleigh", extra=("WingL", "WingR", "Arm", "GlassGlow", "IceGlow"))
        m = p.m
        # the drift: a shelf of ice, snow you walk on, and heaps of round blocks round the runners
        m.prism(shops.outline(5.0, -1.5, 6.0, 1.2), .42, at=(0, 0, .11), pal="ice", axis="z", bev=.12)
        m.prism(shops.outline(4.78, -1.15, 5.86, 1.15), .46, at=(0, 0, .47), pal="snow", axis="z", bev=.16)
        for i, (x, y, w, d, h, turn) in enumerate((
                (-3.9, 2.5, 1.9, 1.7, .72, 4), (-2.3, 3.2, 2.0, 2.2, .52, -6), (-.3, 2.8, 2.4, 2.3, .60, 3), (1.9, 3.3, 2.2, 2.4, .50, -4), (3.7, 2.6, 1.8, 1.8, .66, 6),
                (-3.8, 4.9, 1.9, 1.7, .93, -5), (-1.7, 5.0, 2.3, 1.5, .74, 5), (.7, 4.95, 2.4, 1.6, .88, -3), (2.7, 5.0, 2.0, 1.5, .70, 4), (4.05, 4.75, 1.3, 1.6, 1.05, -6),
                (4.55, 1.75, .7, .8, .62, -8), (-4.3, -.3, .85, .9, .5, 12))):
            soft(m, (w, d, h + .3 - .011 * i), (x, y, .55 + h / 2 + .0055 * i), (0, 0, turn), "snow", .24)
        # the sleigh: one chubby block of blue with gold rails, on two gold runners
        m.prism(BODY, 2.9, at=(0, MID, 0), pal="blue", axis="y", bev=.16)
        for y in (-1.38, 1.38):
            path(m, RIM, MID + y, .4, .32, "gold")
        for x, z, turn in ((-4.52, 5.22, 12), (4.05, 3.66, -14)):  # the rails meet at the stern and over the bow
            m.blk((.36, 2.5, .3), (x, MID, z), (0, turn, 0), pal="gold", bev=.09, uvflat=True)
        for e in (-1, 1):  # a paler panel on each side, and gold stars on it
            m.prism([(-3.3, 1.98), (2.9, 1.98), (3.45, 2.42), (3.62, 2.95), (-3.55, 2.95), (-3.75, 2.5)], .16, at=(0, MID + 1.45 * e, 0), pal="ice", axis="y", bev=.05, uvflat=True)
            for x in (-2.5, -.3, 1.9):
                m.prism(S.star_pts(5, .38, .18), .16, at=(x, MID + 1.54 * e, 2.44), pal="gold", axis="y", uvflat=True)
            path(m, RUN, MID + 1.12 * e, .36, .3, "gold")
            for x in (-3.3, -.4, 2.5):
                m.blk((.32, .28, .72), (x, MID + 1.12 * e, 1.4), pal="goldD", bev=.07, uvflat=True)
        p.B((-2.6, MID - 1.12, 3.2), (1.75, MID + 1.12, 3.6), "plush", bev=.14, uvflat=True)
        # the load. In the middle and highest: the potion on its chest
        soft(m, (2.0, 2.0, 1.8), (-.35, MID, 4.44), pal="blueD", r=.14, seg=1, uvflat=False)
        for z in (3.8, 5.24):
            soft(m, (2.16, 2.16, .28), (-.35, MID, z), pal="gold", r=.08, seg=1)
        soft(m, (.5, .2, .54), (-.35, MID - 1.06, 4.56), pal="gold", r=.08, seg=1)
        with p.pet.at((-.35, MID, 5.39), scale=1.98):
            potion(p, m, m, m, p.x["GlassGlow"])
        # a small pet asleep in a block of ice at the foot of the coach box, snow on its lid
        ix, iy, iz, yaw = 3.72, .74, -2.86, -9
        lathe(p.x["IceGlow"], ((.98, 3.52), (1.08, 3.63), (1.08, 5.32), (.98, 5.43)), at=(ix, iy, iz), rot=(0, 0, yaw), pal="white", sides=4)
        with p.pet.at((ix, iy, 3.62 + iz), (0, 0, yaw + 10)):
            soft(m, (.80, .72, .70), (0, .04, .40), pal="shade", r=.22)
            soft(m, (.74, .62, .62), (0, -.08, 1.0), pal="shade", r=.2)
            for s in p.sides():
                soft(m, (.2, .18, .42), (.22, -.02, 1.38), rot=(0, 14, 0), pal="shade", r=.07, seg=1)
                soft(m, (.22, .3, .18), (.22, -.36, .15), pal="shade", r=.07, seg=1)
        soft(m, (1.46, 1.46, .26), (ix, iy, 5.51 + iz), (0, 0, yaw + 3), "snow", .1)
        soft(m, (.7, .62, .34), (ix + .2, iy - .2, 5.66 + iz), (0, 0, -14), "snow", .13)
        # a heap of big snowflakes against the sleigh's side, and one that slid down
        for R, at, rot, pal in ((1.08, (-3.5, .98, 1.70), (-16, 8, 4), "sky"), (.86, (-2.62, .62, 1.44), (-22, 24, -10), "white"), (.80, (-4.02, .30, 1.40), (-24, -12, 14), "white"),
                                (.70, (-3.0, -.42, .85), (-81, 0, 20), "sky"), (.86, (-2.02, MID - .5, 4.36), (-9, 14, 6), "sky")):
            flake(m, R, at, rot, pal)
        # the coach box and the merchant on it
        soft(m, (1.75, 2.4, 1.4), (2.72, MID, 4.1), pal="blueD", r=.14, seg=1, uvflat=False)
        soft(m, (1.95, 2.6, .32), (2.72, MID, 4.92), pal="rose", r=.12)
        snowman(p, 2.72, MID - .08, 5.0)
        # the sleigh's wings, one on each side of its stern: the far one stands steeper, so that both are seen from the front
        for part, e, base in ((p.x["WingL"], -1, 99), (p.x["WingR"], 1, 83)):
            soft(part, (1.0, .84, 1.0), (-2.75, MID + 1.55 * e, 3.3), (0, 24, 0), "gold", .18, 2)
            for row, (pal, n, L0, w) in enumerate((("snow", 4, 4.9, 1.06), ("sky", 4, 3.4, 1.0), ("snow", 3, 2.1, .96))):
                for i in range(n):
                    ang = base + 18 * i + 5 * row
                    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                    L = min(L0 * (1 - .06 * i), (1.98 + .08 * row) / max(-c, .01))
                    feather(part, (-2.75 + .1 * c, 3.3 + .1 * sn), ang, L, w, .18, pal, MID + e * (1.80 + .215 * row + .025 * i))
        return glassed(p, {"HubFrostSleighGlassGlow": OLYMPUS["shell"], "HubFrostSleighIceGlow": OLYMPUS["ice"]})

    H.main(only=["HubFrostSleigh", "OlympusPotion"])
    log = os.path.join(H.OUT, H.JSON_NAME)
    with open(log, encoding="utf-8") as f:
        data = json.load(f)
    for name, shells in GLASS.items():
        data[name]["glass"] = {k: list(v) for k, v in shells.items()}
    with open(log, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


# ------------------------------------------------------------------------------------------------ the pictures (the way of tree_icons.py)

def pictures():
    """tree_icons with ours in it: soft-edged pieces about 10 high, front -Y, up +Z, light heads and a shaded foot"""
    import tree_icons as T
    block, disc, plate, pillow, rounded, mix, WHITE = T.block, T.disc, T.plate, T.pillow, T.rounded, T.mix, T.WHITE
    SKY, DEEP = (92, 184, 255), (30, 108, 232)
    DARK = ((14, 20, 60), (34, 46, 104))
    ring = lambda r, n=40, wide=1.0: [(math.cos(2 * math.pi * k / n) * r * wide, math.sin(2 * math.pi * k / n) * r) for k in range(n)]

    def puffs(rows, y, low, high, deep=.8, part=""):
        """a cloud: round heads (x, z, r), the light on the upper ones"""
        z0, z1 = min(z for _, z, _ in rows), max(z for _, z, _ in rows)
        for i, (x, z, r) in enumerate(rows):
            k = (z - z0) / max(z1 - z0, .01)
            for o in [pillow((x, y - .05 * i, z), rounded([(-r, -r), (r, -r), (r, r), (-r, r)]), 2 * r * deep, (mix(low, high, .5 * k), mix(low, high, .35 + .65 * k), high), soft=2.6)]:
                o["part"] = part

    def snowflake():
        """six fat arms with one pair of short twigs each: at 20 pixels an arm is three wide and the gaps stay open"""
        ice = lambda z: (mix(DEEP, (128, 204, 255), .5 + z / 12), mix(SKY, WHITE, .5 + z / 9), mix((170, 222, 255), WHITE, .6 + z / 9))    # white above, sky blue below
        for k in range(6):
            t = math.radians(60 * k + 90)
            c, n = math.cos(t), math.sin(t)
            block((3.1 * c, .04 * k, 3.1 * n), (6.2, 2.5, 2.05), ice(3.1 * n), (0, -math.degrees(t), 0), .62)
            for e in (-1, 1):
                q = t + e * math.radians(58)
                x, z = 3.55 * c + 1.0 * math.cos(q), 3.55 * n + 1.0 * math.sin(q)
                block((x, .3 + .03 * k, z), (2.3, 1.9, 1.3), ice(z), (0, -math.degrees(q), 0), .45)
        disc((0, -1.2, 0), 1.95, 1.2, ((150, 212, 255), WHITE), (0, 0, 0), .45, sides=6)

    def bottle():
        """the Olympus Potion: a round belly of gold with clouds in it, a winged neck, a cork"""
        pillow((0, .6, -2.2), ring(4.75), 7.4, ((255, 214, 120), (255, 240, 196), (255, 252, 236)), soft=2.1)         # the glass
        pillow((0, -.7, -2.45), ring(3.95), 6.6, ((255, 126, 0), (255, 194, 12), (255, 246, 128)), soft=2.1)          # the nectar
        for x, z, k in ((1.45, -3.9, 1.0), (-2.05, -2.3, .72)):
            puffs(((x - 1.0 * k, z, .72 * k), (x + 1.0 * k, z - .02, .66 * k), (x, z + .38 * k, 1.0 * k)), -4.1, (226, 226, 250), WHITE)
        plate((-2.35, -3.4, .15), rounded([(-.95, -1.1), (-.35, -1.3), (.15, -.1), (1.15, .75), (.8, 1.15), (-.45, .45)], 3), .5, (WHITE, WHITE), 0, .16)   # the light on it
        for s in (-1, 1):                                                                                             # the wings of its neck
            for i, (ang, long, w) in enumerate(((38, 5.0, 1.75), (14, 4.7, 1.7), (-10, 3.7, 1.55))):
                half = ((0, .30), (.28, .46), (.60, .50), (.84, .42), (1, .16))
                pts = rounded([(u * long, -v * w) for u, v in half] + [(u * long, v * w) for u, v in reversed(half)], 2)
                pts = [(s * x, z) for x, z in pts][::s]
                plate((s * 1.35, .5 + .5 * i, 2.45 - .3 * i), pts, .95, (mix((168, 204, 255), WHITE, .25), WHITE), s * ang, .3)
        block((0, -.4, 1.95), (3.5, 3.5, 1.0), ((214, 128, 0), (255, 206, 40), (255, 244, 150)), bevel=.4)
        block((0, -.4, 3.3), (2.5, 2.5, 2.2), ((236, 150, 0), (255, 210, 44)), bevel=.4)
        block((0, -.4, 4.55), (3.4, 3.4, .95), ((226, 138, 0), (255, 214, 60), (255, 248, 170)), bevel=.4)
        block((0, -.3, 5.8), (2.75, 2.75, 2.0), ((150, 84, 42), (222, 152, 92), (255, 214, 158)), bevel=.45)

    def frozen():
        """a small round pet in a block of ice, snow on its lid"""
        bpy = T.bpy
        block((0, 2.6, -.4), (9.4, 1.4, 9.2), ((58, 132, 236), (120, 194, 255), (190, 232, 255)), bevel=.6)
        for x in (-4.35, 4.35):
            block((x, 0, -.4), (.8, 5.6, 9.0), ((92, 164, 246), (196, 234, 255)), bevel=.3)
        block((0, -.4, -4.6), (9.4, 6.2, .8), ((84, 156, 244), (150, 210, 255)), bevel=.3)
        pillow((0, .1, -1.55), ring(3.2, wide=1.12), 4.6, ((250, 84, 0), (255, 146, 20), (255, 206, 96)), soft=2.3)
        for s in (-1, 1):
            pillow((s * 1.95, .5, 1.45), ring(1.1), 1.7, ((250, 96, 6), (255, 164, 50)), soft=2.2)                 # ears
            pillow((s * 1.4, -.3, -4.3), ring(.8, wide=1.25), 1.7, ((250, 96, 6), (255, 164, 50)), soft=2.2)     # feet
            disc((s * 1.3, -2.15, -1.1), .82, .5, DARK, (0, 0, 0), .14, wide=.8)
            disc((s * 1.3 - .2, -2.42, -.78), .28, .2, (WHITE, WHITE), (0, 0, 0), .05)
            disc((s * 2.35, -1.75, -2.2), .58, .4, ((255, 70, 96), (255, 110, 120)), (0, 0, 0), .12, wide=1.3)
        disc((0, -2.25, -1.95), .32, .4, DARK, (0, 0, 0), .1, wide=1.4)
        before = set(bpy.context.scene.objects)
        block((0, -3.1, -.4), (9.4, 1.0, 9.2), ((120, 196, 255), (214, 242, 255)), bevel=.6)                           # the front of the ice, seen through
        ice = (set(bpy.context.scene.objects) - before).pop()
        m = ice.data.materials[0].copy()
        nt = m.node_tree
        clear, blend, out = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        blend.inputs[0].default_value = .86
        nt.links.new(nt.nodes["Principled BSDF"].outputs[0], blend.inputs[1])
        nt.links.new(clear.outputs[0], blend.inputs[2])
        nt.links.new(blend.outputs[0], out.inputs[0])
        ice.data.materials[0] = m
        for x, z, long, w in ((-2.9, 1.6, 3.6, .75), (-1.75, 1.35, 2.2, .4), (3.1, -3.4, 2.4, .6)):                     # light that runs over it
            block((x, -3.75, z), (long, .25, w), (WHITE, WHITE), (0, -52, 0), .12)
        puffs(((-3.6, 4.6, 1.3), (3.5, 4.55, 1.35), (-1.3, 4.95, 1.6), (1.35, 5.0, 1.55), (-4.1, 3.65, .8), (.3, 4.05, .8), (4.2, 3.35, .85)), -2.4, (178, 208, 250), WHITE, .9)

    def boreas():
        """the north wind's round face in his cloud of hair and beard, cheeks full, blowing"""
        puffs(((-3.9, 3.1, 1.9), (3.9, 3.1, 1.9), (-2.1, 4.7, 1.9), (2.1, 4.7, 1.9), (0, 5.3, 2.0), (-4.9, .9, 1.7), (4.9, .9, 1.7)), 1.2, (150, 188, 244), WHITE)
        pillow((0, 0, .9), ring(4.3, wide=1.06), 5.4, ((112, 160, 232), (164, 208, 252), (206, 232, 255)), soft=2.3)
        for s in (-1, 1):
            pillow((s * 2.65, -2.0, -.55), ring(1.75), 3.2, ((226, 112, 156), (255, 168, 192), (255, 206, 214)), soft=2.1)      # the full cheeks
            disc((s * 1.45, -2.65, 1.95), .74, .5, DARK, (0, 0, 0), .15, wide=.82)
            disc((s * 1.45 - .2, -2.95, 2.25), .24, .2, (WHITE, WHITE), (0, 0, 0), .05)
            block((s * 1.75, -2.75, 3.25), (2.5, 1.1, .95), ((206, 224, 255), WHITE), (0, s * 16, 0), .42)                       # brows
        pillow((0, -3.0, .85), ring(.95, wide=1.1), 2.2, ((224, 104, 140), (252, 160, 172), (255, 206, 206)), soft=2.2)
        puffs(((-4.4, -1.9, 1.6), (4.4, -1.9, 1.6), (-3.2, -3.6, 1.8), (3.2, -3.6, 1.8), (-1.5, -4.6, 1.8), (1.5, -4.6, 1.8), (0, -5.7, 1.7)), -1.0, (140, 182, 242), WHITE)
        disc((0, -3.6, -1.75), 1.2, 1.4, ((206, 96, 136), (255, 160, 180)), (0, 0, 0), .4)
        disc((0, -4.3, -1.75), .66, .7, ((20, 24, 74), (38, 44, 110)), (0, 0, 0), .15)
        # what he blows: three rounded streams that curl, toward the lower right, before everything
        for i, (z0, long, turn, curl) in enumerate(((-1.55, 6.2, -6, 1.15), (-2.35, 6.6, -24, 1.3), (-2.9, 5.0, -46, 1.1))):
            pts = []
            for k in range(26):
                t = k / 25
                w = .16 + .42 * math.sin(math.pi * min(t * 1.15, 1)) ** .8
                if t < .62:
                    x, z, d = t / .62 * long, 0, 90
                else:
                    q = (t - .62) / .38 * 4.4
                    x, z, d = long + curl * math.sin(q), curl * (1 - math.cos(q)), 90 + math.degrees(q)
                pts.append((x, z, w, math.radians(d)))
            outline = [(x - w * math.cos(d), z - w * math.sin(d)) for x, z, w, d in pts] + [(x + w * math.cos(d), z + w * math.sin(d)) for x, z, w, d in reversed(pts)]
            plate((.7, -5.2 - .5 * i, z0), outline, .7, ((150, 208, 255), WHITE), turn, .2, part="gust")

    def feathers(x, y, z, rows, s=1, foot=(150, 194, 255), part=""):
        """a little wing: fat feathers (angle, length, width) from one root, the first behind"""
        for i, (ang, long, w) in enumerate(rows):
            half = ((0, .30), (.28, .46), (.60, .50), (.84, .42), (1, .16))
            pts = rounded([(u * long, -v * w) for u, v in half] + [(u * long, v * w) for u, v in reversed(half)], 2)
            plate((x, y - .5 * i, z - .3 * i), [(s * a, b) for a, b in pts][::s], 1.0, (mix(foot, WHITE, .25), WHITE), s * ang, .32, part)

    def flake(x, y, z, r, turn=0, part=""):
        """a small snowflake: six stubby arms round a middle"""
        for k in range(6):
            t = math.radians(60 * k + turn)
            block((x + .55 * r * math.cos(t), y + .02 * k, z + .55 * r * math.sin(t)), (.95 * r, .9, .42 * r), ((150, 206, 255), WHITE), (0, -math.degrees(t), 0), .16 * r, part)
        disc((x, y - .2, z), .4 * r, .9, ((190, 226, 255), WHITE), (0, 0, 0), .15 * r, sides=6, part=part)

    def moon():
        """a fat crescent asleep on a cloud, a little wing on its back"""
        n, r, c, off = 60, 5.0, 3.7, (3.5, 2.1)                                                                      # its outer round, and the round that is cut out of it
        d = math.hypot(*off)
        a = math.acos((r * r + d * d - c * c) / (2 * r * d))                                                           # where the two meet, seen from the middle of each
        b, to = math.pi - math.acos((c * c + d * d - r * r) / (2 * c * d)), math.atan2(off[1], off[0])
        out = [(r * math.cos(to + a + (2 * math.pi - 2 * a) * k / n), r * math.sin(to + a + (2 * math.pi - 2 * a) * k / n)) for k in range(n + 1)]
        cut = [(off[0] + c * math.cos(to - b - (2 * math.pi - 2 * b) * k / n), off[1] + c * math.sin(to - b - (2 * math.pi - 2 * b) * k / n)) for k in range(1, n)]
        feathers(-3.4, 2.4, 3.3, ((158, 5.4, 2.5), (134, 5.0, 2.4), (110, 4.0, 2.1)), foot=(140, 182, 255))
        plate((0, 0, 2.3), rounded(out + cut, 2), 3.6, ((255, 158, 6), (255, 208, 30), (255, 248, 150)), 0, 1.25)
        ink = ((120, 58, 10), (150, 78, 14))
        for x, z, w in ((-3.25, 2.15, .92), (-.55, 1.45, .92)):                                                         # its closed eyes
            for k in range(17):
                t = -1 + k / 8
                disc((x + t * w, -1.95, z - .62 * (1 - t * t)), .25, .5, ink, (0, 0, 0), .06)
        for k in range(17):                                                                                            # a small smile
            t = -1 + k / 8
            disc((-2.15 + t * .62, -1.95, .4 - .4 * (1 - t * t)), .2, .5, ink, (0, 0, 0), .05)
        for x, z in ((-3.95, .75), (.05, -.2)):
            disc((x, -1.85, z), .72, .4, ((255, 128, 84), (255, 156, 104)), (0, 0, 0), .12, wide=1.25)
        puffs(((-4.7, -3.6, 1.8), (4.9, -3.5, 1.9), (-2.5, -3.1, 1.7), (2.7, -2.8, 2.0), (.1, -3.3, 1.8), (-3.2, -4.7, 1.7), (3.4, -4.6, 1.7), (.1, -4.8, 1.8)), -1.6, (150, 178, 246), WHITE, 1.0)

    def freeze():
        """a pet's paw turning to ice, a snowflake in its middle"""
        pad = ((-3.5, -2.9), (-2.3, -3.4), (0, -3.0), (2.3, -3.4), (3.5, -2.9), (4.0, -1.5), (3.2, .2), (2.0, 1.6), (.9, 2.3), (-.9, 2.3), (-2.0, 1.6), (-3.2, .2), (-4.0, -1.5))
        ice = ((24, 104, 236), (72, 176, 255), (196, 238, 255))
        pillow((0, 0, -1.3), rounded([(x * 1.18, z * 1.16) for x, z in pad]), 3.8, ice)
        for s in (-1, 1):
            block((s * 4.6, 0, 1.75), (2.7, 2.7, 3.3), ice, (0, s * 16, 0), 1.12)
            block((s * 1.74, 0, 4.2), (2.9, 2.9, 3.7), ice, (0, s * 5, 0), 1.22)
            puffs(((s * 4.75, 3.2, .95),), -.9, (214, 232, 255), WHITE)                                                # snow on its toes
            puffs(((s * 1.3, 5.85, .85), (s * 2.3, 5.75, .95)), -.9, (214, 232, 255), WHITE)
        flake(0, -2.3, -1.7, 2.7, 30, "flake")

    def trail():
        """a wing in flight with snowflakes falling out of it"""
        T.wing()
        for x, z, r, turn in ((-2.6, -7.6, 2.8, 10), (4.4, -7.4, 3.3, 25), (10.2, -3.9, 2.5, 0)):
            flake(x, -5.5, z, r, turn, "flake")

    T.BUILD.clear()
    T.BUILD.update({"icon_snowflake": snowflake, "icon_olympus": bottle, "icon_frozen": frozen, "icon_frost": boreas, "icon_afk": moon, "icon_freeze": freeze, "icon_snowtrail": trail})
    T.VIEW.update({"icon_frozen": 12})
    T.AIR.update({"icon_snowflake": (2.5, (.52, .72, 1, 1), .74), "icon_frozen": (2.6, (.8, .9, 1, 1), .8), "icon_frost": (2.5, (.6, .76, 1, 1), .76),
                  "icon_afk": (2.6, (.86, .9, 1, 1), .8), "icon_freeze": (2.6, (.6, .8, 1, 1), .78), "icon_snowtrail": T.AIR["icon_wingpower"]})
    return T


def paint_pictures(args):
    T = pictures()
    names = [n for n in args if n in T.BUILD] or list(T.BUILD)
    if T.bpy:
        return T.render(names)
    draft = "--draft" in args
    r = subprocess.run([T.BLENDER, "-b", "--factory-startup", "-t", "6", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", "icons", *names, *["--draft"] * draft], capture_output=True, text=True)
    if r.returncode:
        sys.exit((r.stdout + r.stderr)[-3000:])
    out = os.path.join(T.ROOT, "qa", "tree", "cut") if draft else os.path.join(T.ROOT, "assets", "ui")
    os.makedirs(out, exist_ok=True)
    for n in names:
        T.cut(n).save(os.path.join(out, n + ".png"))
        print("wrote", os.path.join(out, n + ".png"))


if __name__ == "__main__":
    if "icons" in sys.argv or "cut" in sys.argv:
        paint_pictures(sys.argv)
    else:
        models()
