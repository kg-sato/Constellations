"""_face: a cat's face built from measured proportions, not by eye (the owner, 28 December: "Analyze how the facial structure is supposed to look like instead of just guessing. have a actual
formula or solution instead of winging it").

How it was measured. The lion of his video (qa/refs_voxel/large/lion_head.jpg) shows edges of all three directions of its head. The slopes of the edges that run across (.05), of those that run
down the front (.42) and the rule that the three directions stand at right angles give the camera; left and right halves are equal, so each place in the picture has one place in space. The
two paws give the camera's own tilt (15.5 degrees). CAMERA is that camera, MARKS are the places in the picture, FACE the measures that follow.

Unit B = the width of the brow. Frame: the origin is the front edge of the nose, x to the side, y to the back along the bridge of the nose, z up from it. The bridge falls 22 degrees to the nose.
What makes it a lion:
 1. The nose lies right under the brow: only .76 B before it. The bridge is flat, low and broad and runs straight.
 2. The brow is no shelf. It is the front of the forehead itself, which stands up steeply behind the low bridge: .21 B high, two pads with a shallow hollow between them, full head width; two low
    tiers lean back above it, then the crown, .42 B over the bridge.
 3. The muzzle is almost as wide as the brow (.88 B) and .5 B deep; the nose is a large block, .72 B wide.
 4. The sides are one smooth plane each, from nose, lip and eye to the ear; they widen to the cheeks (1.33 B). The eye lies in that plane, right under the outer end of the brow, and is .47 B long.
 5. The lip runs parallel to the bridge to a corner under the eye's outer end. The jaw is long (1.2 B), .27 B deep, and drops 25 degrees.
check(render) lays the marks of a model over the picture and says how far each is off."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import Animal  # noqa: E402, F401
from _voxel import A, FIERCE, Socket, curve, drop, eye, sheet, tube, turn, unit  # noqa: E402, F401

# the picture = ORIGIN + CAMERA @ (x, y, z) * B_PX; right and down
CAMERA = np.array([[.76, .55, -.35], [.04, -.57, -.82]])
ORIGIN, B_PX = A(128, 388), 274.0
MARKS = {                                                   # name: (place in the picture, place in the head)
    "nose front left": ((55, 385), (-.36, 0, 0)), "nose front right": ((205, 390), (.36, 0, 0)), "nose back left": ((95, 347), (-.205, .12, .086)), "nose back right": ((180, 352), (.205, .12, .086)),
    "nose foot": ((135, 440), (0, -.05, -.18)), "lip cleft": ((170, 492), (0, -.01, -.455)), "lip corner front": ((270, 520), (.42, 0, -.565)), "lip second lobe": ((330, 490), (.456, .30, -.64)),
    "mouth corner": ((435, 415), (.55, .83, -.66)), "brow foot": ((240, 262), (0, .76, .03)), "brow pad left": ((137, 215), (-.50, .86, .14)), "brow pad right": ((345, 225), (.50, .84, .11)),
    "brow top": ((245, 190), (0, .93, .24)), "tier": ((250, 150), (0, 1.03, .34)), "hairline": ((270, 115), (0, 1.19, .39)), "eye inside": ((303, 262), (.34, .74, .063)),
    "eye below": ((318, 298), (.36, .71, -.07)), "eye outside": ((430, 240), (.63, 1.09, -.07)), "cheek": ((515, 250), (.66, 1.42, -.33)), "canine": ((275, 508), (.29, .16, -.645)),
    "canine tip": ((295, 572), (.27, .15, -.90)), "teeth below": ((232, 655), (0, -.04, -1.157)), "chin": ((345, 728), (.33, .03, -1.51)),
}


def cat_face(a, hinge, B=1.1, tilt=22, gape=31, light=(28, 148, 240), fine=.32, part="Head", jaw="Jaw", rows=FIERCE, deep=.085, R=None, tags="LR", crown=False, tusk=(1, 1)):
    """hinge = where the jaw turns in the creature; R = the frame of a head that is turned, tags = of its eyes; crown = no mane hides the forehead: it rises in calm steps, as the leopard's of the reference; tusk = how large its upper and lower fangs are. -> the frame of the head (a Block; its unit is B)"""
    R = turn(x=tilt) if R is None else R
    H = A(0, 1.20, -.66)                                    # the jaw's hinge in the head
    o = A(hinge) - R @ H * B
    b = a.block(part, o, R, fine, True, B)
    T = a.tones

    # ---- the sockets: the eyes lie in the sides of the face, sunk into a hollow under the brow
    p0, p1, pits = A(.345, .735, -.012), A(.645, 1.085, -.012), []
    for s, tag in zip((1, -1), tags):
        e = A(s, 1, 1)
        along = unit(R @ ((p1 - p0) * e))
        n = unit(np.cross(along, R @ (A(-.16, 0, .34) * e))) * s
        n = n if (R.T @ n)[0] * s > 0 else -n
        up = unit(np.cross(n, along))
        pits.append(Socket(b.at((p0 + p1) / 2 * e), n, s, .45 * B, rows, up if up[2] > 0 else -up, deep * B, tag))

    def loft(where, frame, st, tones, name="coat"):
        """a smooth skin over stations: (y, [(x, z), ...] from the middle of the top round to the middle below), the same on both sides; flat planes in the paint of the coat"""
        V, F, C = [], [], []
        P = [[frame.at((x, y, z)) for x, z in q] for y, q in st]
        Q = [[frame.at((-x, y, z)) for x, z in q] for y, q in st]
        mid = np.mean([p for r in P + Q for p in r], 0)

        def put(q, tone):
            q = [A(p) for p in q]
            q = [p for i, p in enumerate(q) if np.linalg.norm(p - q[i - 1]) > 1e-5]
            if len(q) < 3:
                return
            n = np.cross(q[1] - q[0], q[2] - q[0])
            if np.linalg.norm(n) < 1e-9:
                return
            n = unit(n)
            q = q if n @ (np.mean(q, 0) - mid) > 0 else q[::-1]
            n = n if n @ (np.mean(q, 0) - mid) > 0 else -n
            for w, m, light in [f for pit in pits for f in pit.cut(q, n)] if where == part and any(pit.near(q, n) for pit in pits) else [(q, n, 1.0)]:
                F.append(tuple(range(len(V), len(V) + len(w))))
                V.extend(w)
                C.append(a.paint(tone, A(w), np.tile(m, (len(w), 1))) * light)
        for side in (P, Q):
            for i in range(len(side) - 1):
                for j in range(len(side[0]) - 1):
                    t = tones(i, j) or name
                    p, q, r, s = side[i][j], side[i][j + 1], side[i + 1][j + 1], side[i + 1][j]
                    put((p, q, r), t), put((p, r, s), t)
            for e, k in ((side[0], 0), (side[-1], len(side) - 2)):
                for j in range(1, len(e) - 1):
                    put((e[0], e[j], e[j + 1]), tones(k, 0) or name)
        a.add(where, dict(V=A(V), F=F, C=np.vstack(C), U=np.zeros((len(V), 2)), smooth=False, shared=True))

    # ---- the skull and the sides of the face: smooth, large planes
    core = [(.10, [(0, .02), (.20, .02), (.37, -.22), (.39, -.50), (0, -.50)]), (.32, [(0, .015), (.23, .015), (.40, -.21), (.43, -.55), (0, -.55)]), (.56, [(0, .01), (.27, .01), (.43, -.20), (.465, -.60), (0, -.60)]),
            (.76, [(0, 0), (.30, 0), (.455, -.20), (.50, -.63), (0, -.63)]), (.90, [(0, .245), (.41, .235), (.535, -.13), (.555, -.64), (0, -.64)]), (1.03, [(0, .325), (.47, .315), (.61, -.10), (.59, -.64), (0, -.64)]),
            (1.20, [(0, .39), (.51, .38), (.655, -.10), (.62, -.65), (0, -.65)]), (1.42, [(0, .41), (.53, .40), (.675, -.10), (.64, -.66), (0, -.66)]), (1.95, [(0, .42), (.52, .41), (.66, -.10), (.60, -.60), (0, -.60)])]
    loft(part, b, core, lambda i, j: "pale" if i == 0 or i == 1 and j >= 1 or i == 2 and j == 3 else "mouth" if j == 3 else "mask" if i < 3 and "mask" in T else None)
    # ---- the brow: the front of the forehead in blocks
    b.box((.16, .36), (.785, 1.0), (-.02, .225), .05, both=True)                                                # the two pads: their outer half is cut higher, there the eye lies under them
    b.box((.30, .495), (.80, 1.0), (.080, .225), .05, both=True)
    b.box((.20, .46), (.755, 1.0), (.080, .190), .035, both=True)
    b.box((-.20, .20), (.805, 1.0), (.02, .21), 0)                                                              # the hollow between them
    b.box((-.475, .475), (.880, 1.10), (.225, .285), .03)                                                       # one band over both, and a flat one behind it
    b.box((-.43, .43), (1.00, 1.15), (.295, .340), .02)
    if crown:
        b.box((-.46, .46), (1.27, 1.99), (.30, .475), .05)
        b.box((.12, .33), (1.18, 1.40), (.30, .475), 0, both=True)                                              # its front edge is broken, not one straight ring
        b.box((.44, .70), (1.30, 1.86), (.02, .33), .06, both=True)                                             # the temple behind the eye
        b.box((.50, .725), (1.44, 1.80), (-.42, -.06), .05, both=True)                                          # and the cheek under it
    # ---- nose and lips
    b.slab([(-.07, .35, -.17, -.01), (-.03, .36, -.17, .015), (.05, .30, -.17, .045), (.135, .21, -.17, .08)], .03, "nose")
    b.box((-.12, .12), (-.055, .10), (-.235, -.10), .03, "nose")
    b.box((.018, .425), (-.03, .30), (-.55, -.12), .075, "pale", both=True)
    b.box((.02, .30), (-.045, .20), (-.50, -.20), .05, "pale", both=True)
    b.box((.10, .465), (.27, .56), (-.635, -.20), .06, "pale", both=True)
    b.box((-.34, .34), (.06, .9), (-1.2, -.49), 0, cut=True)
    # ---- three small bars of the cheek, from under the eye down to the jaw, each one step farther back
    side = lambda y, z: np.interp(y, [s[0] for s in core], [np.interp(-z, (.1, .65), (s[1][2][0], s[1][3][0])) for s in core])     # noqa: E731
    for i in range(3):
        y, z = .815 + .055 * i, -.20 - .16 * i
        for u in (0, .105):
            b.box((.30, side(y + u, z) + .036), (y + u, y + u + .070), (z - .16, z), 0, both=True)
    # ---- the eye lies in the side of the face
    for pit in pits:
        a.see(part, pit.tag, eye(pit.floor + pit.n * .004, pit.n, pit.side, light, T["coat"], .45 * B, rows, up=pit.up))
    # ---- the mouth: palate, a dark lip that runs back under the eye and round the corner into the jaw
    lip, tooth = T["lip"], T["tooth"]
    grow = lambda p, f, out=0: [A(p[0]) + (A(q) - A(p[0])) * f + (out * i * (f - 1) * .05, 0, 0) for i, q in enumerate(p)]     # noqa: E731
    j = a.block(jaw, A(hinge), R @ turn(x=gape), fine, True, B)
    for s in (1, -1):
        at = lambda *u, f=b: [f.at(A(p) * (s, 1, 1)) for p in u]                                               # noqa: E731, B023
        a.add(part, tube(at((0, -.035, -.485), (.10, -.045, -.55), (.24, -.04, -.565), (.40, -.02, -.575), (.445, .16, -.60), (.475, .34, -.645), (.505, .58, -.645), (.535, .78, -.635), (.56, .90, -.60)),
                         A([.022, .028, .030, .032, .032, .034, .034, .036, .014]) * B, lip, n=6, m=20))
        a.add(part + "Face", tube(at(*grow(((.285, .10, -.53), (.283, .085, -.66), (.27, .085, -.80), (.262, .10, -.90)), tusk[0])), A([.088, .075, .040, .006]) * B * tusk[0] ** .5, tooth, R @ A(0, -1, 0), 6, 7))
        for x in (.17, .06):
            a.add(part + "Face", drop(*at((x, .05, -.53), (x, .03, -.64)), .048 * B, .04 * B, R @ A(0, -1, 0), tooth, .04, 4, 5, 1.0))
        for i in range(3):
            y = .34 + .17 * i
            a.add(part + "Face", drop(*at((.40 + .02 * i, y, -.60), (.40 + .02 * i, y, -.76 + .02 * i)), .042 * B, .06 * B, R @ A(s, 0, 0), tooth, .03, 4, 5, 1.0))
    # ---- the jaw, in its own frame at the hinge: y to the back, z 0 = the lip
    jaw_ = [(-1.30, [(0, -.03), (.28, -.03), (.32, -.11), (.29, -.27), (0, -.28)]), (-.98, [(0, -.03), (.35, -.03), (.385, -.11), (.35, -.31), (0, -.32)]), (-.48, [(0, -.03), (.43, -.03), (.465, -.10), (.42, -.33), (0, -.35)]),
            (-.33, [(0, .10), (.46, .22), (.50, -.08), (.46, -.31), (0, -.34)]), (-.06, [(0, .20), (.50, .42), (.56, .0), (.51, -.25), (0, -.29)]), (.22, [(0, .20), (.52, .42), (.57, .05), (.50, -.12), (0, -.16)])]
    loft(jaw, j, jaw_, lambda i, k: "mouth" if k == 0 else None)
    j.box((.016, .31), (-1.365, -1.05), (-.29, -.035), .06, "pale", both=True)
    j.box((.12, .405), (-1.10, -.82), (-.33, -.04), .06, "pale", both=True)
    j.box((-.26, .26), (-1.28, .2), (-.10, .3), 0, cut=True)
    j.box((-.27, .27), (-1.28, -.86), (-.16, -.09), 0, "mouth")
    for s in (1, -1):
        at = lambda *u: [j.at(A(p) * (s, 1, 1)) for p in u]                                                     # noqa: E731, B023
        a.add(jaw, tube(at((0, -1.345, -.03), (.18, -1.345, -.025), (.30, -1.30, -.02), (.36, -1.04, -.015), (.41, -.64, -.01), (.44, -.42, .02), (.47, -.355, .16), (.495, -.31, .30)),
                        A([.024, .028, .032, .034, .036, .040, .040, .016]) * B, lip, n=6, m=16))
        a.add(jaw + "Face", tube(at(*grow(((.245, -1.17, -.06), (.246, -1.20, .06), (.240, -1.215, .17), (.232, -1.21, .27)), tusk[1], 1)), A([.080, .068, .036, .006]) * B * tusk[1] ** .7, tooth, j.R @ A(0, -1, 0), 6, 7))
        for x in (.135, .045):
            a.add(jaw + "Face", drop(*at((x, -1.245, -.05), (x, -1.26, .055)), .043 * B, .036 * B, j.R @ A(0, -1, 0), tooth, .03, 4, 5, 1.0))
        for i in range(2):
            y = -.90 + .20 * i
            a.add(jaw + "Face", drop(*at((.31 + .04 * i, y, -.04), (.31 + .04 * i, y, .10)), .04 * B, .055 * B, j.R @ A(s, 0, 0), tooth, .03, 4, 5, 1.0))
    t = A(T["tongue"])
    a.add(jaw + "Face", tube([j.at(p) for p in ((0, .05, .02), (0, -.32, .03), (0, -.68, .0), (0, -.95, .02), (0, -1.10, .08))], A([(.20, .07), (.23, .08), (.21, .07), (.17, .05), (.07, .03)]) * B,
                             [T["throat"], t * (.845, .65, .78), t, t, np.minimum(255, t * (1.06, 1.405, 1.24))], j.R @ A(0, 0, 1), 8, 9))
    for x in (-.075, 0, .075):
        a.add(jaw + "Face", tube([j.at((x * w, y, z)) for w, y, z in ((1, -.25, .115), (1, -.66, .075), (.8, -.97, .075))], A([.014, .014, .008]) * B, t * .52, j.R @ A(0, 0, 1), 4, 5))
    # ---- behind the teeth: palate and throat, or one looks through the head
    b.box((-.33, .33), (.10, 1.25), (-.62, -.52), 0, "mouth")
    b.box((-.40, .40), (.98, 1.5), (-1.02, -.40), .06, "throat")
    b.jaw, b.pits = j, pits
    return b


# ------------------------------------------------------------------------------------------------ the proof

def shoot(parts, frame, cam=CAMERA, origin=ORIGIN, px=B_PX, size=(560, 768), up=2, skip=("Lid",), ground=(0, 0, 0)):
    """the model as the camera of the reference sees it: a plain z-buffer, no light but the paint and a little shade by direction"""
    w, h = size[0] * up, size[1] * up
    img, deep = np.tile(A(ground), (h, w, 1)).astype(float), np.full((h, w), 1e9)
    away = np.cross(cam[0], cam[1])
    for name, q in parts.items():
        if name.startswith(skip):
            continue
        for p in q:
            v = (A(p["V"]) - frame.o) @ frame.R / frame.k
            s, d = (origin + v @ cam.T * px) * up, v @ away
            c = A(p["C"])
            for f in p["F"]:
                for i in range(1, len(f) - 1):
                    t = [f[0], f[i], f[i + 1]]
                    a, b, e = s[t]
                    area = (b[0] - a[0]) * (e[1] - a[1]) - (e[0] - a[0]) * (b[1] - a[1])
                    if abs(area) < 1e-6:
                        continue
                    x0, x1 = max(0, int(min(a[0], b[0], e[0]))), min(w - 1, int(max(a[0], b[0], e[0])) + 1)
                    y0, y1 = max(0, int(min(a[1], b[1], e[1]))), min(h - 1, int(max(a[1], b[1], e[1])) + 1)
                    if x0 > x1 or y0 > y1:
                        continue
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
                    l1 = ((X - a[0]) * (e[1] - a[1]) - (e[0] - a[0]) * (Y - a[1])) / area
                    l2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / area
                    l0 = 1 - l1 - l2
                    z = l0 * d[t[0]] + l1 * d[t[1]] + l2 * d[t[2]]
                    ok = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3) & (z < deep[y0:y1 + 1, x0:x1 + 1])
                    if ok.any():
                        deep[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]
                        img[y0:y1 + 1, x0:x1 + 1][ok] = (l0[..., None] * c[t[0]] + l1[..., None] * c[t[1]] + l2[..., None] * c[t[2]])[ok]
    from PIL import Image
    return Image.fromarray(np.clip(img, 0, 255).astype("u1")).resize(size, Image.LANCZOS)


def check(a, frame, out):
    """beside each other: the reference, the model through the same camera, the reference with the edges of the model on it; the marks in both. Prints how far the measured places are from
    where the formula puts them"""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    ref = Image.open(os.path.join(root, "qa", "refs_voxel", "large", "lion_head.jpg")).convert("RGB").crop((0, 0, 560, 768))
    got = shoot(a.all(), frame)
    edge = got.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 26 else 0)
    both = ref.copy()
    both.paste((0, 60, 255), mask=edge)
    miss = {}
    for im in (ref, got):
        d = ImageDraw.Draw(im)
        for n, (p, q) in MARKS.items():
            x, y = ORIGIN + CAMERA @ A(q) * B_PX
            miss[n] = np.hypot(x - p[0], y - p[1]) / B_PX
            d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), outline=(0, 255, 120), width=2)
    sheet_ = Image.new("RGB", (1680, 768))
    for i, im in enumerate((ref, got, both)):
        sheet_.paste(im, (560 * i, 0))
    sheet_.save(out, quality=92)
    v = np.array(list(miss.values()))
    print("the formula against the picture: %.1f %% of the brow's width on average, %.1f %% at most (%s)" % (100 * v.mean(), 100 * v.max(), max(miss, key=miss.get)))
    print({k: round(100 * float(x), 1) for k, x in sorted(miss.items(), key=lambda q: -q[1])[:8]})
