"""fold_wings (2026-12-27, the owner: wings that work "like real bird wings ... tucked when idle and only fully expand when flying"): the builder of
the folding wings. One skinned mesh a side with named bones, and the skeleton's whole way to fold as data in the model's JSON. Nothing about a pair is
in the game's code: Flight/WingRig.luau reads the skeleton and moves whatever hangs on it.

python tools/art/turn.py tools/art/fold_wings.py <Id ...>        (how to make the next pair: docs/WING_RIG.md)
then: python tools/fold_check.py <Id>        (distances to the body, the ground and the other wing in every state) and tools/art/fold_film.py (pictures)
then: python tools/studio_lock.py main -- python tools/voxel_wings_swap.py <Id>        (upload and install, as for the other pairs)

A wing is drawn in its own plane as the RIGHT one is seen from behind: u out from the spine, v up, d toward the camera behind him; angles are counter-
clockwise from "straight out". It is drawn HALF OPEN: neither the tucked nor the spread wing bends the skin far from that. Skel.bone() takes three
angles in the plane for every bone: spread, drawn, tucked. What the driver needs of them (each bone's own turn) is worked out here.

How a pair folds is only a choice of those angles:
  umbrella  fingers round a wrist close against the forearm (bat, dragon)      fan     blades round one point slide over each other
  petals    whole petals turn up behind the back (butterfly)                   elbow   a long arm folds twice, its blades lie along it (glider)
  lie       plumes on a bare arm lie down along it
JSON "skeleton": Span = the open wings' size for the shop's picture; Style = the beat it flies with (Flight/WingStyles.luau), Tune = the pair's own changes to it (WingStyles S.Vary); "jets" (@pair(jets=[(bone, (x, y, z), size)])) = flames that blow along the bone from that point in its axes, x mirrored on the left; Wings = 1 to 3 a side, each { Id, Lag, Gain, Spread, Tuck: flap, sweep, pitch
of its shoulder in degrees (Spread's flap is the one that lays the open wing level in the air: about minus the height of its tip over the shoulder) }; Bones, parents first = { Name, Parent, Wing, Ch = which joint moves it (Arm, Elbow, Wrist, Fan, Web, Hem), Spread, Tuck =
lift, twist, turn in degrees away from the drawn pose, Slide = studs it moves when tucked, Order = 0 .. 1 from the front finger to the last, Link, Links,
Along = its place from the shoulder to the tip, Soft = how far it gives }. A pair's name for a bone is <Part>_<Name>; "<Part>_0_1" stays with the body.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wild_wings as ww  # noqa: E402
from wild_wings import *  # noqa: E402,F403
from wild_wings import vw, Geo, v3, at, bez, hsh, vnoise, smooth, mixc, circle, boulder, lathe  # noqa: E402

S0 = 0.14                                       # the wing's plane lies this far behind the Root
PAIRS = {}


class Skel:
    """the bones of one wing a side, in its plane; every angle is (spread, drawn, tucked)"""
    def __init__(self):
        self.wings, self.list, self.by = [], [], {}

    def wing(self, id_, at_, spread, tuck, lag=0.0, gain=1.0):
        """at_ = its shoulder (u, v, d); spread, tuck = (flap, sweep, pitch) of the whole wing there"""
        self.wings.append(dict(Id=id_, At=v3(at_), Lag=lag, Gain=gain, Spread=list(spread), Tuck=list(tuck)))
        return id_

    def bone(self, name, parent, ch, angles, length, at_=None, order=0.5, link=1, links=1, lift=(0, 0), twist=(0, 0), slide=(0, 0, 0), soft=1.0, bent=False):
        """parent: a bone's name, or a wing's Id for the first bone at its shoulder. at_: where it begins (a point, or a share along its parent).
        lift, twist = degrees out of the plane and round itself (spread, tucked). bent: the angles are from its parent's, not from "straight out" """
        w = next((w for w in self.wings if w["Id"] == parent), None)
        up = None if w else self.by[parent]
        a = [x + (up["A"][i] if bent and up else 0) for i, x in enumerate(angles)]
        head = w["At"] if w else at_ if isinstance(at_, Vector) else up["Head"].lerp(up["Tail"], 1.0 if at_ is None else at_) if at_ is None or isinstance(at_, (int, float)) else v3(at_)
        tail = head + Vector((cos(rad(a[1])), sin(rad(a[1])), 0)) * length
        pa = up["A"] if up else (0, 0, 0)
        rel = [(a[i] - pa[i]) - (a[1] - pa[1]) for i in (0, 2)]
        b = dict(Name=name, Parent=None if w else parent, Wing=w["Id"] if w else up["Wing"], Ch=ch, A=a, Head=head, Tail=tail, Len=length, Order=order, Link=link, Links=links,
                 Spread=[lift[0], twist[0], rel[0]], Tuck=[lift[1], twist[1], rel[1]], Slide=list(slide), Soft=soft)
        self.list.append(b)
        self.by[name] = b
        return b

    def finger(self, name, parent, angles, lengths, order, ch="Fan", at_=None, soft=1.0, d=None):
        """a chain of links: angles = one (spread, drawn, tucked) a link, "straight out" = 0"""
        up = parent
        for i, (a, l) in enumerate(zip(angles, lengths)):
            b = self.bone(f"{name}_{i + 1}", up, ch, a, l, at_ if i == 0 else None, order, i + 1, len(lengths), soft=soft)
            if i == 0 and d is not None:
                b["Head"] = Vector((b["Head"].x, b["Head"].y, d))
                b["Tail"] = Vector((b["Tail"].x, b["Tail"].y, d))
            up = b["Name"]
        return self.path(name)

    def path(self, name):
        """the joints of a chain, as a path"""
        ls = [b for b in self.list if b["Name"].rsplit("_", 1)[0] == name]
        return [ls[0]["Head"]] + [b["Tail"] for b in ls]

    def web(self, name, parent, a, b, share=0.55, **kw):
        """the belly of the skin between two chains: it stands between their first links, and the air pushes it out"""
        A, B = self.by[a], self.by[b]
        pa, pb = self.path(a.rsplit("_", 1)[0]), self.path(b.rsplit("_", 1)[0])
        ang = [(x + y) / 2 for x, y in zip(A["A"], B["A"])]
        p = (at(pa, share) + at(pb, share)) / 2
        return self.bone(name, parent, "Web", ang, 0.6, p, order=(A["Order"] + B["Order"]) / 2, **kw)


class Skin(ww.Wing):
    """draws the pieces of a wing and ties each corner to its bones: `bind` = f(point in the plane) -> {bone: weight}"""
    def __init__(self, skel, tint, lift=0.45):
        super().__init__("Top", lambda q: Vector((q[0], S0 + q[2], q[1])), {}, tint, lift)
        self.skel, self.bind, self.w = skel, None, {}

    def put(self, seg, vs, fs, cols, *a, tie=None, **kw):
        cls = a[1] if len(a) > 1 else kw.get("cls", False)           # False = the body, True = light in the pair's glow colour, "Glass" = see-through, in its own colours (ww.LOOKS)
        g = self.geo("Body", cls)
        super().put("Body", vs, fs, cols, *a, **kw)
        ws = tie or [self.bind(v3(q)) for q in vs]
        self.w.setdefault(id(g), (g, []))[1].extend(ws)

    # ways to tie --------------------------------------------------------------------------------
    def stiff(self, name):
        self.bind = lambda q: {name: 1.0}

    def chain(self, name, soft=0.35):
        """along a chain: each link carries its own stretch, over `soft` of a link the two share it"""
        ls = [b for b in self.skel.list if b["Name"].rsplit("_", 1)[0] == name or b["Name"] == name]
        self.bind = lambda q: along_chain(ls, q, soft)


def along_chain(ls, q, soft=0.35):
    best = None
    for i, b in enumerate(ls):
        u = b["Tail"] - b["Head"]
        t = (q - b["Head"]).dot(u) / u.length_squared
        c = min(max(t, 0), 1)
        d = ((b["Head"] + u * c) - q).xy.length
        if best is None or d < best[0] - 1e-6:
            best = d, i, c
    _, i, t = best
    if t > 1 - soft / 2 and i + 1 < len(ls):
        k = 0.5 * smooth(1 - soft / 2, 1.0, t)
        return {ls[i]["Name"]: 1 - k, ls[i + 1]["Name"]: k}
    if t < soft / 2 and i > 0:
        k = 0.5 * (1 - smooth(0.0, soft / 2, t))
        return {ls[i]["Name"]: 1 - k, ls[i - 1]["Name"]: k}
    return {ls[i]["Name"]: 1.0}


def mix(*parts):
    """[(share, {bone: weight})] as one, the four strongest, together 1"""
    out = {}
    for k, w in parts:
        for b, x in w.items():
            out[b] = out.get(b, 0) + k * x
    out = dict(sorted(out.items(), key=lambda t: -t[1])[:4])
    s = sum(out.values())
    return {b: x / s for b, x in out.items() if x / s > 0.004}


# ------------------------------------------------------------------------------------------------ the file

def spread(skel):
    """how wide, low and high the open wings stand while the shop shows them (round the Root): {Wide, Low, High}"""
    at_, turn, pts = {}, {}, []
    for b in skel.list:
        a = rad(b["A"][0] - b["A"][1])
        w = next(w for w in skel.wings if w["Id"] == b["Wing"])
        R = lambda v, a: Vector((v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y * cos(a), 0))                                   # noqa: E731
        up = skel.by.get(b["Parent"])
        head = at_[b["Parent"]] + R(b["Head"] - up["Head"], turn[b["Parent"]]) if up else b["Head"]
        at_[b["Name"]], turn[b["Name"]] = head, a
        tip = head + R(b["Tail"] - b["Head"], a) * (1.25 if b["Link"] == b["Links"] and b["Ch"] == "Fan" else 1)
        pts += [w["At"] + R(tip - w["At"], rad(w["Spread"][0] + f * w["Gain"])) for f in (-6, 14, 34)]
    return dict(Wide=round(2 * max(p.x for p in pts), 2), Low=round(min(p.y for p in pts) - 0.2, 2), High=round(max(p.y for p in pts) + 0.2, 2))


def write(tid, cfg, skel, W, mount):
    """both sides as skinned objects, the back plate, the GLB and the JSON with the skeleton"""
    mat = vw.vc_material()
    objs, parts = [], []
    span = max(abs(b["Tail"].x) + abs(b["Tail"].y) for b in skel.list)
    for side, name in (("L", "WingL"), ("R", "WingR")):
        turn = -1 if side == "R" else 1
        place = lambda q: Vector((turn * q.x, S0 + q.z, q.y))                              # noqa: E731,B023
        arm = bpy.data.armatures.new("A_" + name)
        ao = bpy.data.objects.new("A_" + name, arm)
        bpy.context.scene.collection.objects.link(ao)
        bpy.context.view_layer.objects.active = ao
        bpy.ops.object.mode_set(mode="EDIT")
        back = Vector((0, 1, 0))
        root = arm.edit_bones.new(name + "_0_1")
        s = skel.wings[0]["At"]
        root.head, root.tail = place(s), place(s + Vector((0, 0.4, 0)))
        root.align_roll(back)
        for b in skel.list:
            e = arm.edit_bones.new(f"{name}_{b['Name']}")
            e.head, e.tail = place(b["Head"]), place(b["Tail"])
            e.align_roll(back)
            e.parent = arm.edit_bones[f"{name}_{b['Parent']}"] if b["Parent"] else root
        bpy.ops.object.mode_set(mode="OBJECT")
        pivot = place(s)
        for cls in (False, True, *ww.LOOKS):
            g = W.geos.get(("Top", "Body", "L", cls))
            if not g or not g.f:
                continue
            ws = W.w[id(g)][1]
            m = ww.mirror_geo(g) if side == "R" else g
            assert len(ws) == len(m.v), (len(ws), len(m.v))
            n = name + ("Glow" if cls else "") + (cls if isinstance(cls, str) else "")
            look = ww.LOOKS.get(cls, {})
            ob = ww.make_obj(n, m, Vector(), mat)
            for b in ["0_1"] + [b["Name"] for b in skel.list]:
                ob.vertex_groups.new(name=f"{name}_{b}")
            for i, w in enumerate(ws):
                for b, x in w.items():
                    ob.vertex_groups[f"{name}_{b}"].add([i], x, "REPLACE")
            ob.modifiers.new("Armature", "ARMATURE").object = ao
            ob.parent = ao
            objs += [ob]
            parts.append(dict(ob=ob, name=n, parent=name if cls else None, kind="glow" if cls else "segment", side=side, layer="Top", pivot=pivot, **({"glow_color": [255, 255, 255] if look.get("vertex_colors") else list(cfg["glow"])} if cls else {}), look=look))
        objs.append(ao)
    if mount and mount.f:
        ob = ww.make_obj("Mount", mount, Vector(), mat)
        objs.append(ob)
        parts.append(dict(ob=ob, name="Mount", parent=None, kind="extra", side=None, layer=None, pivot=Vector()))
    os.makedirs(vw.OUT, exist_ok=True)
    glb = os.path.join(vw.OUT, tid + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_yup=True, export_normals=True, export_texcoords=True, export_materials="EXPORT",
                              export_vertex_color="ACTIVE", export_skins=True, export_animations=False, export_def_bones=False, export_rest_position_armature=True)
    info = dict(id=tid, tier=cfg.get("tier", 0), rig="Fold", attach_torso=vw.ATTACH, parts=[], origin_note="As voxel_wings.py: every *_torso value is from the Root in UpperTorso axes. "
                "The pieces of a side are skinned to the bones named after its part; their places at rest are the drawn, half open wing.")
    for p in parts:
        lo, hi = vw.bbox([p["ob"]])
        q = {k: p[k] for k in ("name", "parent", "kind", "side", "layer", "glow_color") if k in p}
        q.update(pivot_torso=vw.to_torso(p["pivot"]), bbox_center_torso=vw.to_torso((lo + hi) / 2), bbox_size_torso=[round((hi - lo)[i], 3) for i in (0, 2, 1)], tris=vw.tris(p["ob"]))
        q.update(p.get("look", {}))
        if p["kind"] == "segment":                  # the longest finger's end: the tip trails start there
            last = max((b for b in skel.list if b["Ch"] == "Fan"), key=lambda b: (b["Tail"] - skel.wings[0]["At"]).length)["Tail"]
            q.update(seg="Outer", tip_torso=[round(last.x * (1 if p["side"] == "R" else -1), 3), round(last.y, 3), round(S0 + last.z, 3)])
        info["parts"].append(q)
    r3 = lambda v: [round(float(x), 3) for x in v]                                           # noqa: E731
    first = skel.wings[0]["At"]
    if cfg.get("jets"):
        info["jets"] = [dict(bone=b, at=list(p), size=s) for b, p, s in cfg["jets"]]
    info["skeleton"] = dict(Style=cfg["style"], Tune=cfg.get("tune", {}), Span=spread(skel), Wings=[dict(Id=w["Id"], Lag=w["Lag"], Gain=w["Gain"], Spread=w["Spread"], Tuck=w["Tuck"]) for w in skel.wings],
                            Bones=[dict(Name=b["Name"], Parent=b["Parent"], Wing=b["Wing"], Ch=b["Ch"], Spread=r3(b["Spread"]), Tuck=r3(b["Tuck"]), Slide=r3(b["Slide"]), Order=round(b["Order"], 3),
                                        Link=b["Link"], Links=b["Links"], Along=round(min((b["Tail"] - first).length / span, 1), 3), Len=round(b["Len"], 3), Soft=b["Soft"]) for b in skel.list])
    info["tris_total"] = sum(p["tris"] for p in info["parts"])
    with open(os.path.join(vw.OUT, tid + ".json"), "w") as fh:
        json.dump(info, fh, indent=1)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import fold_check
    fold_check.lows(tid, vw.OUT)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(vw.OUT, tid + ".blend"), compress=True)
    print("FOLD", tid, "tris", info["tris_total"], {p["name"]: p["tris"] for p in info["parts"]}, "bones a side", len(skel.list) + 1)
    return info, parts


def pair(tid, **cfg):
    def deco(fn):
        PAIRS[tid] = dict(cfg, draw=fn)
        return fn
    return deco


def build(tid):
    cfg = PAIRS[tid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    skel = Skel()
    W = Skin(skel, cfg.get("tint", (60, 40, 80)))
    mount = cfg["draw"](skel, W)
    info, parts = write(tid, cfg, skel, W, mount)
    for p in parts:
        assert not p["ob"].data.copy().validate(), p["name"]
    return info, parts


# ------------------------------------------------------------------------------------------------ T7: a dragon of rock and lava
from wild_wings import ROCK, ROCK2, LAVA0, LAVA1, LAVA2  # noqa: E402


def rock_plate(S):
    """slabs of basalt on a bed of lava; the shoulders are boulders sunk into it"""
    g = Geo()
    for s in (0, 1, -1):
        W = ww.Wing("Mount", lambda q, k=s or 1: Vector((q[0] * k, q[2], q[1])), {}, (96, 20, 26))
        top = Vector((S.x, S.y, S0 + S.z))
        if s:
            boulder(W, g, (top.x, top.y, top.z - 0.32), 0.44, 3, (1, 1, 0.85), ROCK2)
        else:
            W.ball(g, (0, -0.32, -0.12), 0.74, lambda v: mixc(LAVA1, LAVA2, vnoise(v.x * 4, v.y * 4, 2)), (0.95, 1.05, 0.3), 5, 10, sm=False)
            for z, r, k in ((0.1, 0.34, 1), (-0.38, 0.33, 2), (-0.88, 0.27, 4)):
                boulder(W, g, (0, z, -0.02), r, k, (1.15, 0.72, 0.75), mixc(ROCK, ROCK2, 0.3 * (k % 2)))
    for v in g.v:                                   # above the shoulders it stays behind the back: nothing shows beside the neck from in front
        if v.z > vw.UT.z + 0.78 and v.y < -0.11:
            v.y = 0.1 * v.y - 0.1
    return g


@pair("MagmaWings", tier=7, style="dragon", tint=(96, 20, 26), glow=(255, 132, 36))
def magma(K, W):
    A = K.wing("A", (0.42, 0.12, 0.2), spread=(-20, 6, 0), tuck=(15, 52, -27))
    K.bone("Arm", A, "Arm", (33, 2, -18), 1.8)
    K.bone("Fore", "Arm", "Elbow", (62, 88, 112), 2.55)
    K.bone("Hand", "Fore", "Wrist", (10, -45, -92), 0.5)
    J = K.by["Hand"]["Head"]
    f = [K.finger("F1", "Hand", [(38, -26, -80), (24, -37, -86), (4, -52, -94)], (1.9, 1.65, 1.35), 0.0, at_=J, d=0.02),
         K.finger("F2", "Hand", [(8, -44, -85), (-5, -54, -90), (-22, -66, -98)], (1.8, 1.55, 1.25), 0.33, at_=J, d=0.0),
         K.finger("F3", "Hand", [(-26, -63, -90), (-43, -76, -97)], (2.25, 1.95), 0.67, at_=J, d=-0.02),
         K.finger("F4", "Hand", [(-60, -83, -95), (-78, -96, -102)], (2.2, 1.95), 1.0, at_=J, d=-0.04)]
    hem = K.finger("Hem", A, [(-60, -78, -86), (-94, -92, -88)], (1.25, 1.35), 1.0, ch="Hem", d=0.16)
    for i in (1, 2, 3):
        K.web(f"Web{i}", "Hand", f"F{i}_1", f"F{i + 1}_1")
    arm, fore = [K.by["Arm"]["Head"], K.by["Arm"]["Tail"]], [K.by["Fore"]["Head"], K.by["Fore"]["Tail"]]
    K.bone("Web4", "Arm", "Web", (-20, -40, -70), 0.6, (arm[1] + hem[-1] + f[3][-1]) / 3 + Vector((0, 0, -0.1)), order=1.0)

    def rock(path, name, r0, r1, n, claw=0.0, seed=0, d=0.0):
        """basalt chunks strung on a core of lava, each on one bone, ending in a hooked claw"""
        path = [p + Vector((0, 0, d)) for p in path]
        W.chain(name)
        W.tube(0, [at(path, 0.01 + 0.96 * i / 6) for i in range(7)], lambda t: 0.62 * (r0 + (r1 - r0) * t), WHITE, sec=4, sm=False, cls=True)
        ls = [b for b in K.list if b["Name"].rsplit("_", 1)[0] == name or b["Name"] == name]
        for i in range(n):
            a, b = (i + 0.05) / n, (i + 0.95) / n
            k = r0 + (r1 - r0) * (a + b) / 2
            w = along_chain(ls, at(path, (a + b) / 2), 0.0)
            W.bind = lambda q, w=w: w                                                      # a rock never bends
            prof = [(x * (0.86 + 0.3 * hsh(i, j, seed)), z * (0.86 + 0.3 * hsh(i, j, seed + 9))) for j, (x, z) in enumerate(circle(6, 0.3 * i))]
            W.tube(0, [at(path, a + (b - a) * q) for q in (0, 0.45, 1)], lambda t, k=k: k * (0.8 + 0.34 * sin(pi * t)), ROCK if i % 2 else mixc(ROCK, ROCK2, 0.5), sec=prof, sm=False)
        if claw:
            W.stiff(ls[-1]["Name"])
            hook(path[-1], (path[-1] - path[-2]).normalized(), claw, r1 * 1.2)

    def hook(e, t, claw, r, turn=1):
        side = Vector((t.y, -t.x, 0)) * turn
        pts = [e - t * 0.16, e + t * claw * 0.4 + side * 0.04 * claw, e + t * claw * 0.75 + side * 0.17 * claw, e + t * claw + side * 0.42 * claw]
        W.tube(0, pts, lambda q: r * (1 - q) + 0.012, lambda q, a: mixc(ROCK2, LAVA2, smooth(0.45, 1, q)), sec=6, sm=False)

    def cord(path, name, r0, r1):
        W.chain(name)
        W.tube(0, [at(path, i / 6) for i in range(7)], lambda t: r0 + (r1 - r0) * t, lambda t, a: mixc(ROCK2, LAVA0, 0.7 * t), sec=5, sm=False)

    links = lambda n: [b for b in K.list if b["Name"].rsplit("_", 1)[0] == n or b["Name"] == n]                                      # noqa: E731
    F = [links(f"F{i + 1}") for i in range(4)]
    for i in range(3):                              # between two fingers a rib of the skin runs from the wrist outward: v = from one finger to the next
        a, b, sa, sb = f[i], f[i + 1], F[i], F[i + 1]
        nu, nv, seed, scallop = 7, 6, (2, 5, 11)[i], (0.3, 0.28, 0.24)[i]
        cut = lambda v, s=seed, c=scallop: 1 - c * sin(pi * v) - (0.08 * hsh(int(v * 6.99), 1, s) if 0.05 < v < 0.95 else 0)              # noqa: E731

        def fn(u, v, a=a, b=b, cut=cut):
            q = 0.05 + 0.95 * u * cut(v)
            return at(a, q).lerp(at(b, q), v) + Vector((0, 0, -0.16 * sin(pi * v) * u))

        def tie(u, v, a=a, b=b, sa=sa, sb=sb, web=f"Web{i + 1}", cut=cut):
            q = 0.05 + 0.95 * u * cut(v)
            belly = 0.62 * sin(pi * v) * sin(pi * min(q * 0.85, 1)) ** 0.7
            return mix(((1 - belly) * (1 - v), along_chain(sa, at(a, q))), ((1 - belly) * v, along_chain(sb, at(b, q))), (belly, {web: 1.0}))
        lava(W, fn, tie, nu, nv, seed, (2, 2, 1)[i], 2)

    def arm_at(v):
        """the front edge of the inner skin: down the upper arm, up the forearm"""
        return arm[0].lerp(arm[1], v / 0.42) if v < 0.42 else fore[0].lerp(fore[1], (v - 0.42) / 0.58)

    def arm_tie(v):
        return {"Arm": 1.0} if v < 0.34 else {"Fore": 1.0} if v > 0.5 else {"Arm": 1 - (v - 0.34) / 0.16, "Fore": (v - 0.34) / 0.16}
    low = lambda v: hem[-1].lerp(f[3][-1], v)                                              # noqa: E731
    cut4 = lambda v: 1 - 0.24 * sin(pi * v) ** 0.8 - (0.07 * hsh(int(v * 8.99), 1, 8) if 0.05 < v < 0.95 else 0)                            # noqa: E731

    def edge(q, v):
        """a corner between the arm and the hem; at the body it follows the body's edge, at the last finger that finger"""
        p = arm_at(v).lerp(low(v), q)
        p = p.lerp(at(hem, q), smooth(0.25, 0.0, v))
        return p.lerp(at(f[3], q), smooth(0.75, 1.0, v))

    def fn4(u, v):
        q = 0.02 + 0.98 * u * cut4(v)
        return edge(q, v) + Vector((0, 0, -0.1 - 0.12 * sin(pi * v) * u))

    def tie4(u, v):
        q = 0.02 + 0.98 * u * cut4(v)
        belly = 0.5 * sin(pi * v) * sin(pi * min(q, 1)) ** 0.7
        side, last = smooth(0.25, 0.0, v), smooth(0.75, 1.0, v)
        mid = 1 - side - last
        low_ = mix((1 - v, along_chain(links("Hem"), hem[-1])), (v, along_chain(F[3], f[3][-1])))
        return mix(((1 - belly) * mid * (1 - q), arm_tie(v)), ((1 - belly) * mid * q, low_), ((1 - belly) * side, along_chain(links("Hem"), at(hem, q)) if q > 0.12 else {"0_1": 1.0}),
                   ((1 - belly) * last, along_chain(F[3], at(f[3], q))), (belly, {"Web4": 1.0}))
    lava(W, fn4, tie4, 7, 12, 8, 3, 3)
    rock(arm, "Arm", 0.42, 0.36, 4, seed=1, d=0.08)
    rock(fore, "Fore", 0.36, 0.28, 6, seed=2, d=0.16)
    for i, (r, n) in enumerate(((0.26, 8), (0.21, 7), (0.19, 6), (0.18, 5))):
        rock(f[i], f"F{i + 1}", r, 0.09, n, (0.75, 0.7, 0.65, 0.6)[i], seed=3 + i)
    cord(hem, "Hem", 0.13, 0.05)
    W.stiff("Fore")                                 # the thumb: a great hook on the wrist, and a spur on the elbow
    u = (fore[1] - fore[0]).normalized()
    hook(fore[1] + u * 0.2 + Vector((0, 0, 0.12)), Vector((u.x * cos(rad(14)) - u.y * sin(rad(14)), u.x * sin(rad(14)) + u.y * cos(rad(14)), 0)), 1.05, 0.24)
    hook(fore[0] - u * 0.1 + Vector((0, 0, 0.12)), (-u + Vector((0.55, 0, 0))).normalized(), 0.75, 0.19, -1)
    boulder(W, 0, (*fore[1].xy, 0.2), 0.46, 8)
    W.ball(0, (*fore[1].xy, 0.6), 0.2, WHITE, rows=4, cols=6, sm=False, cls=True)
    boulder(W, 0, (*fore[0].xy, 0.24), 0.37, 5)
    W.stiff("Arm")
    boulder(W, 0, (*arm[0].xy, 0.2), 0.38, 9)
    return rock_plate(K.wings[0]["At"])


def lava(W, fn, tie, nu, nv, seed, drips, cracks, th=0.07):
    """a skin of lava: dark at the root, bright at the torn hem, with cracks of light in it and drops hanging from it"""
    def col(u, v):
        k = u + 0.14 * (vnoise(u * 5, v * 5, seed) - 0.5)
        return mixc(mixc(LAVA0, LAVA1, smooth(0.05, 0.6, k)), LAVA2, smooth(0.62, 1.0, k))
    ws = [tie(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    m = nv + 1
    rim = [i * m for i in range(nu + 1)] + [nu * m + j for j in range(1, m)] + [i * m + nv for i in range(nu - 1, -1, -1)] + list(range(nv - 1, 0, -1))
    W.sheet(0, fn, nu, nv, th, col, tie=ws + ws + [ws[i] for i in rim] * 2)
    for j in range(cracks):
        v0 = (j + 0.75) / (cracks + 0.5)
        path = [(0.2 + 0.68 * i / 4, v0 + 0.12 * (hsh(i, j, seed) - 0.5)) for i in range(5)]
        t = [tie(u, v) for u, v in path]
        W.tube(0, [v3(fn(u, v)) for u, v in path], lambda q: 0.018 + 0.042 * q, WHITE, th + 0.005, BOX, cls=True, tie=[x for x in t for _ in BOX] + [t[k] for k in (0, -1) for _ in BOX])
    for j in range(drips):
        v0 = (j + 0.75) / (drips + 0.5)
        p, L = v3(fn(1.0, v0)), 0.34 + 0.3 * hsh(j, seed, 4)
        t, u = tie(1.0, v0), (p - v3(fn(0.6, v0))).normalized()
        W.bind = lambda q, t=t: t
        W.gem(0, p - u * 0.24, p + u * L, 0.1, WHITE, 6, 0.3, 0.72, 0.95, cls=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for tid in [a for a in argv if a in PAIRS] or list(PAIRS):
        build(tid)
