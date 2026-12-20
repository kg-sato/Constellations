"""aeolus: the grumpy storm god of the after-fall cutscene (plan 2026-12-19, storyboard v2-01 storm gust). Headless Blender.

  "<blender.exe>" -b --factory-startup -P tools/art/aeolus.py -- [norender]

An upper body rising out of his storm cloud, stepped small-cube sculpt (sculpt.py) like the pets: wild storm-cloud hair,
gold laurel, grumpy V brows, puffable cheeks, a cloud beard, a blue robe with a pale sash, gold bracers, and his leather
wind bag in the right hand. Seen only at the fall, far off and in one close-up, so the shapes are big and the face reads
at a distance. Writes assets/models/Cutscene/Aeolus.glb + .json (pet contract, cutkit docstring) and the check renders
qa/cutscene_art/aeolus_poses.png (every pose), aeolus_faces.png (the face per pose) and aeolus_views.png.

Parts (parent): Cloud (none) > Torso > Head > Eyes, EyesShut, BrowL, BrowR, Cheeks, Mouth, MouthPuff, MouthBlow,
MouthLaugh, MouthGrit, Beard; Torso > UpperArmL/R > LowerArmL/R > HandL/R; HandR > WindBag; Cloud > Lightning (glow).
EyesShut, the Mouth* variants and Lightning are hidden at rest ("hidden" in the JSON); a pose names the eyes and the
mouth it shows. Poses: the JSON "poses" table (cutkit docstring for the sum): Glare (rest), Puff, Blow, FistShake, Laugh.
Arm poses are authored as directions (AIM) and stored as the joint angles the game applies.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import cutkit as K  # noqa: E402
import studlib as S  # noqa: E402
from sculpt import emit_all, pix, s_box, s_ell, s_fn, sculpt  # noqa: E402

NAME = "Aeolus"
KS = 4.3            # studs per design unit: about 38 studs from the bolts' tips to the hair
PITCH = 0.085       # the body's cube (0.37 studs); the cloud's is coarser
CLOUD_PITCH = 0.15

PAL = {
    "skin": (241, 201, 165), "skin2": (226, 176, 138), "nose": (232, 160, 128), "cheek": (240, 160, 146),
    "robe": (84, 104, 178), "robe2": (150, 170, 226), "gold": (255, 192, 36), "gold2": (255, 228, 120),
    "hair": (178, 186, 206), "hair2": (214, 220, 234), "beard": (222, 228, 240), "beard2": (194, 202, 222),
    "brow": (58, 62, 86), "pupil": (24, 26, 38), "lip": (200, 80, 86), "lipD": (86, 30, 36), "tooth": (250, 248, 240),
    "tongue": (255, 118, 136), "leather": (150, 96, 52), "leatherD": (112, 68, 36), "leather2": (182, 128, 76),
    # his storm cloud in the game's slab purples (UITheme.Looks.slab Edge, Wall, Tray; storyboards v3, 2026-12-20)
    "cloudD": (42, 12, 102), "cloud": (79, 33, 168), "cloudL": (140, 102, 230),
}
WHITE = [(236, 238, 246), (244, 245, 250), (250, 250, 252), (252, 252, 252)]

# joints (design units, front = -Y, up = +Z, +X = his left)
NECK = (0.0, -0.1, 4.75)
SHO_L, SHO_R = (2.25, 0.25, 4.2), (-2.25, 0.25, 4.2)
ELB_L, WRI_L = (3.45, 0.55, 3.05), (2.75, -0.25, 2.3)           # akimbo: the fist on his hip
ELB_R, WRI_R = (-3.45, 0.45, 3.1), (-3.95, -0.85, 3.75)         # the forearm forward and up, the fist round the bag's neck
HEAD_C, HEAD_H = (0.0, -0.4, 6.2), (1.25, 1.2, 1.28)
FY = HEAD_C[1] - HEAD_H[1]       # the face plane (front of the head)
MY = 5.36                        # the mouth's height


def unit(a, b):
    d = Vector(b) - Vector(a)
    return d / d.length


def build():
    p = K.Rig(NAME, KS, PITCH, dict(PAL, white=WHITE))

    # ---- the storm cloud: big round puffs, low in front so the robe and arms show, tall behind; dark underside,
    # every puff with a lit cap so they read one by one
    cl = p.part("Cloud", parent=None, motion="bob", pivot=(0, 0, 1.0))
    c = sculpt(p, cl, pitch=CLOUD_PITCH)
    PUFFS = ((0.0, 0.3, 0.85, 2.3, 0.62), (-2.6, 0.5, 0.9, 1.9, 0.6), (2.6, 0.5, 0.9, 1.9, 0.6),     # the bed
             (-1.4, -1.3, 1.25, 1.2, 0.62), (1.3, -1.35, 1.2, 1.25, 0.62), (0.0, -1.6, 1.05, 1.05, 0.6),  # front
             (-3.5, -0.9, 1.3, 1.3, 0.7), (3.5, -0.9, 1.3, 1.3, 0.7),                                  # sides
             (-5.0, 0.0, 1.05, 1.15, 0.7), (5.0, 0.1, 1.0, 1.1, 0.7), (-5.7, 0.9, 0.9, 0.8, 0.72),
             (5.8, 0.9, 0.85, 0.8, 0.72),
             (-2.4, 1.8, 1.9, 1.45, 0.75), (0.0, 2.0, 2.3, 1.55, 0.75), (2.4, 1.8, 1.95, 1.45, 0.75),      # behind him
             (-4.0, 1.3, 1.6, 1.15, 0.75), (4.1, 1.3, 1.55, 1.15, 0.75), (-1.2, 2.3, 2.9, 0.95, 0.8),
             (1.3, 2.4, 2.95, 0.9, 0.8))
    for x, y, z, r, f in PUFFS:
        c.ell((x, y, z), (r, r * 0.92, r * f), "cloud")
    c.paint(s_box((0, 0.5, 0.0), (6.6, 4.5, 0.62)), "cloudD")                                   # the dark underside
    for x, y, z, r, f in PUFFS:
        c.paint(s_ell((x, y - 0.15 * r, z + 0.45 * r * f), (0.78 * r, 0.78 * r, 0.55 * r * f)), "cloudL")

    # lightning: two zigzag bolts under the cloud, hidden at rest (the game flashes them)
    lg = sculpt(p, p.part("Lightning", parent="Cloud", kind="glow", glow=(225, 240, 255), pivot=(0, 0, 1.0)), pitch=PITCH)
    for pts in (((-2.7, -1.2, 0.5), (-2.2, -1.3, 0.05), (-2.6, -1.4, -0.35), (-2.1, -1.5, -0.85)),
                ((3.2, -1.0, 0.5), (3.55, -1.1, 0.0), (3.15, -1.2, -0.4), (3.5, -1.3, -0.82))):
        for a, b in zip(pts, pts[1:]):
            lg.cap(a, b, 0.11, 0.09, "white")

    # ---- torso: barrel chest in a blue robe, pale sash from his right shoulder to his left hip, gold belt and brooch
    T = p.part("Torso", parent="Cloud", motion="breathe", pivot=(0, 0.2, 1.6))
    t = sculpt(p, T)
    t.box((0, 0.3, 3.0), (2.1, 1.25, 1.75), "robe", rnd=0.7)
    t.ell((0, -0.4, 3.5), (1.95, 0.85, 1.25), "robe")                                         # chest
    t.ell((0, -0.45, 2.25), (2.0, 0.95, 1.05), "robe")                                        # belly
    for s in p.sides():
        t.ell(SHO_L, (0.88, 0.85, 0.8), "robe")                                               # shoulders (arm ball)
    t.ell(NECK, (0.75, 0.7, 0.55), "skin")
    t.paint(s_fn((-6.5, -6.5, 0.5), (6.5, 6.5, 8.5), lambda X, Y, Z: np.abs((X + 2.1) * 0.6 + (Z - 4.6) * 0.8) < 0.42),
            "robe2")
    t.paint(s_box((0, 0.3, 1.95), (3, 2.5, 0.13)), "gold")                                      # belt above the cloud
    t.ell((-1.5, -0.8, 4.2), (0.38, 0.32, 0.38), "gold")                                      # brooch on the sash
    t.ell((-1.5, -1.05, 4.2), (0.17, 0.12, 0.17), "gold2")

    # ---- head: big skull block, jaw, storm-cloud hair swept back, gold laurel, a bulb nose, a drooping mustache
    H = p.part("Head", parent="Torso", motion="nod", pivot=NECK)
    h = sculpt(p, H)
    h.box(HEAD_C, HEAD_H, "skin", rnd=0.42)
    h.ell((0, -0.75, 5.35), (1.05, 0.85, 0.55), "skin")                                       # jaw
    for s in p.sides():
        h.ell((1.27, -0.25, 6.15), (0.2, 0.32, 0.4), "skin2")                                 # ears
    h.ell((0, 0.45, 6.55), (1.5, 0.95, 1.4), "hair")                                          # back of the hair
    for i in range(8):                                                                        # the crown of puffs
        a = math.radians(170 - i * 160 / 7)
        x, z = 1.45 * math.cos(a), 6.5 + 1.25 * math.sin(a)
        h.ell((x, 0.1 + 0.15 * (i % 2), z), (0.62, 0.75, 0.55), "hair2" if i % 2 else "hair")
    for x, y, z, r in ((0.0, 1.35, 7.0, 0.8), (-0.9, 1.25, 6.4, 0.75), (0.95, 1.3, 6.6, 0.75), (0.2, 1.7, 6.1, 0.6),
                       (-1.35, 0.7, 5.7, 0.55), (1.35, 0.75, 5.75, 0.55), (0.6, 1.9, 7.3, 0.55), (-0.5, 1.8, 7.5, 0.5)):
        h.ell((x, y, z), (r, r * 0.9, r * 0.8), "hair" if (x > 0) == (y > 1.3) else "hair2")   # wind-swept back
    h.box((0, -0.35, 7.42), (1.15, 1.0, 0.22), "hair", rnd=0.18)                              # the top of the head
    for s in p.sides():                                                                       # laurel: five leaves a side
        for i in range(5):
            u = i / 4.0
            x, y, z = 0.22 + 1.08 * u, -1.6 + 1.0 * u * u, 7.3 - 0.22 * u
            h.ell((x, y, z), (0.3, 0.15, 0.17), "gold" if i % 2 else "gold2", rot=(0, -40 + 25 * u, 0))
    h.ell((0, -1.66, 7.36), (0.24, 0.14, 0.2), "gold2")                                      # the knot at the front
    h.ell((0, -1.75, 5.98), (0.33, 0.34, 0.42), "nose")                                       # bulb nose
    h.ell((0, -1.98, 5.86), (0.26, 0.2, 0.26), "nose")
    for s in p.sides():                                                                       # mustache, drooping curls
        h.cap((0.12, -1.86, 5.66), (0.7, -1.78, 5.5), 0.17, 0.15, "beard")
        h.cap((0.7, -1.78, 5.5), (0.92, -1.62, 5.28), 0.15, 0.11, "beard2")

    # brows: thick slate blocks, inner ends down (grumpy at rest), each on its own hinge
    for s in p.sides():
        b = sculpt(p, p.part("BrowL" if s > 0 else "BrowR", parent="Head", motion="brow", pivot=(0.56, -1.66, 6.86)))
        b.box((0.56, -1.66, 6.86), (0.5, 0.2, 0.16), "brow", rnd=0.08, rot=(0, -20, 0))

    # cheeks: one puffable piece (both cheeks), pivot at its centre so a Size change scales it in place
    ch = sculpt(p, p.part("Cheeks", parent="Head", motion="puff", pivot=(0, -1.62, 5.64)))
    for s in p.sides():
        ch.ell((0.72, -1.62, 5.64), (0.42, 0.3, 0.36), "cheek")

    # beard: four stepped rows of cloud over the chest, puffs on each row, whiskers up to the hair
    bd = sculpt(p, p.part("Beard", parent="Head", motion="sway", pivot=(0, -1.0, 5.2)))
    for (w, y, z, hz, d), key in zip(((1.2, -1.2, 4.88, 0.34, 0.55), (1.0, -1.3, 4.3, 0.32, 0.5),
                                      (0.72, -1.36, 3.76, 0.3, 0.45), (0.4, -1.38, 3.28, 0.26, 0.38)),
                                     ("beard", "beard2", "beard", "beard2")):
        bd.box((0, y, z), (w, d, hz), key, rnd=0.22)
        for k in range(-2, 3):                                                                # puffs along the row
            if abs(k) * 0.42 < w:
                bd.ell((k * 0.42 * w / 1.2, y - d + 0.05, z - hz * 0.4), (0.24, 0.16, 0.2), "beard")
    for s in p.sides():
        bd.ell((1.12, -0.85, 5.35), (0.34, 0.55, 0.6), "beard2")
        bd.ell((0.75, -1.25, 5.05), (0.4, 0.45, 0.32), "beard")
    bd.ell((0, -1.55, 3.0), (0.22, 0.22, 0.22), "beard")                                      # a curl at the tip

    # ---- face plates (rigid with the head): eyes, shut eyes, and the mouth shapes, standing on the face plane
    eyes = p.part("Eyes", parent="Head", kind="face")
    shut = p.part("EyesShut", parent="Head", kind="face")
    cell = PITCH
    EYE = ["wwwwww", "wwwwww", "wwkkww", "wwkkww"]          # looking a little down at the player: pupils low
    SHUT = ["......", ".kkkk.", "k....k", "......"]         # ^ ^ laughing eyes
    for s in (-1, 1):
        pix(p, eyes, EYE, (s * 0.5, FY, 6.42), cell, {"w": "white", "k": "pupil"}, depth=0.06)
        pix(p, shut, SHUT, (s * 0.5, FY, 6.42), cell, {"k": "pupil"}, depth=0.08)
    m = {nm: p.part(nm, parent="Head", kind="face") for nm in ("Mouth", "MouthPuff", "MouthBlow", "MouthLaugh", "MouthGrit")}
    pix(p, m["Mouth"], [".mmmmmm.", "mm....mm"], (0, FY, MY), cell, {"m": "lipD"}, depth=0.06)
    pix(p, m["MouthPuff"], [".llll.", "llllll", ".llll."], (0, FY, MY), cell, {"l": "lip"}, depth=0.06)
    m["MouthBlow"].cyl(0.27, 0.36, at=(0, FY - 0.16, MY), rot=(90, 0, 0), pal="lip", sides=8)     # pursed lips
    m["MouthBlow"].cyl(0.14, 0.03, at=(0, FY - 0.355, MY), rot=(90, 0, 0), pal="lipD", sides=8)
    pix(p, m["MouthLaugh"], ["tttttttttt", "dddddddddd", "dddddddddd", "dddrrrrddd", ".drrrrrrd."],
        (0, FY, MY - 0.1), cell, {"t": "tooth", "d": "lipD", "r": "tongue"}, depth=0.06)
    pix(p, m["MouthGrit"], ["dddddddd", "dtdtdtdt", "tdtdtdtd", "dddddddd"], (0, FY, MY), cell,
        {"t": "tooth", "d": "lipD"}, depth=0.06)

    # ---- arms: robe sleeves with a pale cuff, skin forearms with gold bracers, blocky fists
    for L, (sho, elb, wri) in ((True, (SHO_L, ELB_L, WRI_L)), (False, (SHO_R, ELB_R, WRI_R))):
        sx = "L" if L else "R"
        ua = sculpt(p, p.part("UpperArm" + sx, parent="Torso", motion="arm", pivot=sho))
        ua.cap(sho, elb, 0.66, 0.54, "robe")
        ua.ell(elb, 0.55, "robe")
        ua.paint(s_ell(elb, 0.62), "robe2")
        la = sculpt(p, p.part("LowerArm" + sx, parent="UpperArm" + sx, motion="arm", pivot=elb))
        la.cap(elb, wri, 0.48, 0.42, "skin")
        la.ell(elb, 0.48, "skin")
        u = unit(elb, wri)
        la.cap(tuple(Vector(wri) - u * 0.42), tuple(Vector(wri) - u * 0.05), 0.5, 0.48, "gold")   # bracer
        hd = sculpt(p, p.part("Hand" + sx, parent="LowerArm" + sx, motion="hand", pivot=wri))
        fc = Vector(wri) + u * 0.42
        hd.ell(wri, 0.42, "skin")
        hd.box(tuple(fc), (0.46, 0.44, 0.46), "skin", rnd=0.18)
        hd.paint(s_ell(tuple(fc + u * 0.4), (0.5, 0.5, 0.5)), "skin2")                      # knuckles

    # ---- the wind bag in his right fist: a fat leather sack hanging from its gathered neck, gold tie, patches
    fist = Vector(WRI_R) + unit(ELB_R, WRI_R) * 0.42
    bx, by, fz = fist.x - 0.05, fist.y - 0.05, fist.z
    wb = sculpt(p, p.part("WindBag", parent="HandR", motion="squeeze", pivot=tuple(fist)))
    wb.ell((bx - 0.1, by - 0.05, fz - 1.3), (0.86, 0.78, 0.85), "leather")
    wb.ell((bx - 0.05, by - 0.03, fz - 0.75), (0.64, 0.58, 0.5), "leather")
    wb.cap((bx, by, fz - 0.6), (bx, by, fz + 0.3), 0.28, 0.2, "leather2")                     # gathered neck
    wb.ell((bx, by, fz + 0.5), (0.3, 0.26, 0.18), "leather2")                                 # the puffed mouth
    wb.paint(s_box((bx, by, fz - 0.42), (0.6, 0.6, 0.09)), "gold")                            # the tie
    wb.paint(s_ell((bx - 0.65, by - 0.4, fz - 1.35), (0.4, 0.45, 0.38)), "leatherD")          # patches
    wb.paint(s_ell((bx + 0.4, by - 0.6, fz - 1.6), (0.32, 0.36, 0.3)), "leather2")
    return p


# ---- poses. ANG: degrees about the joint in Roblox model axes (Roblox X = his right, Y = up, Z = back), plus an
# optional offset in studs; AIM: a limb's world direction in design axes (+x his left, -y front, +z up), turned into
# the joint angle that points it there (minimal turn from its rest direction, through its parent's pose)
REST = {"UpperArmL": (SHO_L, ELB_L), "LowerArmL": (ELB_L, WRI_L), "UpperArmR": (SHO_R, ELB_R),
        "LowerArmR": (ELB_R, WRI_R)}
PARENT = {"Torso": "Cloud", "Head": "Torso", "UpperArmL": "Torso", "UpperArmR": "Torso", "LowerArmL": "UpperArmL",
          "LowerArmR": "UpperArmR", "HandL": "LowerArmL", "HandR": "LowerArmR", "WindBag": "HandR", "Beard": "Head",
          "BrowL": "Head", "BrowR": "Head", "Cheeks": "Head"}
ORDER = ["Torso", "Head", "Beard", "BrowL", "BrowR", "UpperArmL", "LowerArmL", "HandL", "UpperArmR", "LowerArmR", "HandR",
         "WindBag"]
SPEC = {
    "Glare": dict(ANG={"Head": [-6, 0, 0]}, eyes="Eyes", mouth="Mouth", puff=1.0),
    "Puff": dict(ANG={"Torso": [5, 0, 0], "Head": [10, 0, 0], "BrowL": [0, 0, -10], "BrowR": [0, 0, 10]},
                 AIM={"UpperArmL": (0.85, 0.35, -0.4), "UpperArmR": (-0.85, 0.3, -0.35)},
                 eyes="Eyes", mouth="MouthPuff", puff=1.55),
    "Blow": dict(ANG={"Torso": [-9, 0, 0], "Head": [-12, 0, 0], "BrowL": [0, 0, -12], "BrowR": [0, 0, 12],
                      "Beard": [-5, 0, 0]},
                 AIM={"UpperArmL": (0.75, 0.6, -0.3), "UpperArmR": (-0.75, 0.55, -0.25)},
                 eyes="Eyes", mouth="MouthBlow", puff=1.4),
    "FistShake": dict(ANG={"Head": [-4, -10, 0], "BrowL": [0, 0, -14], "BrowR": [0, 0, 14]},
                      AIM={"UpperArmL": (0.85, -0.3, 0.75), "LowerArmL": (0.05, -0.45, 1.0)},
                      eyes="Eyes", mouth="MouthGrit", puff=1.0, wobble={"LowerArmL": [14, 0, 0], "hz": 7}),
    "Laugh": dict(ANG={"Torso": [7, 0, 0], "Head": [18, 0, 0], "Beard": [-12, 0, 0, 0, -1.1, 0], "BrowL": [0, 0, 22, 0, 0.3, 0],
                       "BrowR": [0, 0, -22, 0, 0.3, 0]},
                  AIM={"UpperArmL": (0.5, -0.45, -0.75), "LowerArmL": (-0.9, -0.45, 0.1)},
                  eyes="EyesShut", mouth="MouthLaugh", puff=1.0, wobble={"Torso": [3, 0, 0], "Head": [5, 0, 0], "hz": 9}),
}
HIDDEN = ["EyesShut", "MouthPuff", "MouthBlow", "MouthLaugh", "MouthGrit", "Lightning"]
ALT = {"eyes": ["Eyes", "EyesShut"], "mouth": ["Mouth", "MouthPuff", "MouthBlow", "MouthLaugh", "MouthGrit"]}


def angles(Rd):
    """a rotation in design (Blender) axes -> CFrame.Angles degrees (R = Rx Ry Rz in Roblox axes)"""
    e = (K.C @ Rd @ K.C.transposed()).to_euler("ZYX")
    return [round(math.degrees(a), 1) + 0.0 for a in (e.x, e.y, e.z)]


def make_poses():
    out = {}
    for nm, sp in SPEC.items():
        world, joints = {}, {}
        for part in ORDER:
            pw = world.get(PARENT.get(part), Matrix.Identity(3))
            if part in sp.get("ANG", {}):
                a = sp["ANG"][part]
                Rl = K.rot_b(*a[:3]).to_3x3()
                joints[part] = list(a)
            elif part in sp.get("AIM", {}):
                a, b = REST[part]
                rest = Vector(b) - Vector(a)
                Rl = rest.rotation_difference(pw.inverted() @ Vector(sp["AIM"][part])).to_matrix()
                joints[part] = angles(Rl)
            else:
                Rl = Matrix.Identity(3)
            world[part] = pw @ Rl
        pose = {"joints": joints, "eyes": sp["eyes"], "mouth": sp["mouth"], "puff": sp["puff"]}
        if "wobble" in sp:
            pose["wobble"] = sp["wobble"]
        out[nm] = pose
    return out


POSES = make_poses()


def pose_hide(name):
    ps = POSES[name]
    return [n for g, ns in ALT.items() for n in ns if n != ps[g]] + ["Lightning"]


def posed(name, loc, yaw):
    root, obs, data = K.load(NAME, hide=pose_hide(name))
    K.pose_world(obs, data, POSES[name]["joints"], {"Cheeks": POSES[name]["puff"]})
    K.place(root, loc, yaw=yaw)
    return data


def render():
    os.makedirs(K.QA, exist_ok=True)
    S.new_scene()
    S.lights()
    x = 0.0
    for nm in POSES:
        posed(nm, (x, 0, 0), -24)
        S.text(nm, (x, -8, -1.5), 1.8)
        x += 36
    K.persp((x / 2 - 18, -280, 30), (x / 2 - 18, 0, 19), lens=50, width=3000, height=780)
    S.render_to(os.path.join(K.QA, "aeolus_poses.png"))
    S.new_scene()
    S.lights()
    x = 0.0
    for nm in POSES:
        fz = posed(nm, (x, 0, 0), -12)["anchors"]["Face"][1]
        x += 36
    K.ortho((x / 2 - 18, 0, fz - 3), 185, 3000, 730)
    S.render_to(os.path.join(K.QA, "aeolus_faces.png"))
    S.new_scene()
    S.lights()
    for i, yaw in enumerate((0, -90, 180)):
        posed("Glare", (i * 42, 0, 0), yaw)
    S.humanoid((-28, 0, 0), 0)
    K.persp((38, -215, 20), (38, 0, 17), lens=50, width=2600, height=900)
    S.render_to(os.path.join(K.QA, "aeolus_views.png"))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    S.new_scene()
    p = build()
    emit_all(p)
    data = p.finish()
    # anchors in model space: the face and mouth (camera and gust), three spots on his cloud for the jars
    anchors = {"Face": p.rbx((0, FY, 6.3)), "Mouth": p.rbx((0, FY - 0.5, MY)),
               "Jar1": p.rbx((3.9, -1.5, 1.75)), "Jar2": p.rbx((4.8, -1.0, 1.75)), "Jar3": p.rbx((5.6, -0.3, 1.6))}
    data = K.annotate(NAME, poses=POSES, hidden=HIDDEN, alt=ALT, anchors=anchors,
                      note="poses: degrees about each part's Joint in model axes, parent first (tools/art/cutkit.py "
                           "docstring); show the eyes and mouth parts it names, hide the other alt parts; puff = the "
                           "Cheeks size factor (scale about its Joint); wobble = an extra CFrame.Angles(those degrees * sin(t * hz * 2 pi)) "
                           "after the pose angles on those joints")
    K.report(data)
    for nm, ps in POSES.items():
        print("POSE", nm, ps)
    if "norender" not in argv:
        render()


if __name__ == "__main__":
    main()
