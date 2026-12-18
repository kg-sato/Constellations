"""The tilted 3D side card (Pets stat card; ScreenKit Kit.card3D), drawn here, no source art.

Measured on References/H_Lobby_UI_Lock/TSR-05 (1920 x 1080): the stat card is a card turned about its upright axis, the
right edge nearer: left edge 654 px, right edge 755 px (x1.154), 450 px wide, the top edge rising 6.2 degrees and the
bottom edge falling 7.0, both sides upright; a black edge about 6 px, thicker on the right and under it, and a thin
light line inside the edge. Everything is drawn flat and then warped with one perspective map, so the round corners,
the inside line and the wing mark all turn with the card. Three pictures on the same 600 x 1000 canvas:
  ui_card3d_back    the dark edge and the slab's side walls (light grey: ImageColor3 tints them)
  ui_card3d_face    the face, flat white (a UIGradient on the ImageLabel is the rarity fill; also the sheen's mask)
  ui_card3d_detail  untinted lights and shades over the face: inside line, top gloss, corner shade, a faint wing pair
Prints the Luau numbers for Kit.CARD3D (the face's box on the canvas and the edge angles) and merges manifest.json.
    python assets/ui/gen_card3d.py [tilt_deg] [thick]      then: python tools/ui_upload.py ui_card3d_back ui_card3d_face ui_card3d_detail"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

UI = os.path.dirname(os.path.abspath(__file__))
QA = os.path.join(os.path.dirname(os.path.dirname(UI)), "qa", "ui_art")

# tunables: the sliders of qa/canvas/3-pets-screen/v4-plan.html
TILT = float(sys.argv[1]) if len(sys.argv) > 1 else 6.2      # degrees the top edge rises (TSR-05: 6.2)
THICK = float(sys.argv[2]) if len(sys.argv) > 2 else 0.032   # slab thickness, share of the face width (TSR about 0.012)
HORIZON = 0.468   # share of the tilt taken by the top edge (TSR-05: 6.2 of 6.2 + 7.0 by height)
ASPECT = 0.62     # face width / height along its middle (TSR-05: 450 / 705 = 0.64)
CW, CH = 600, 1000
S = 2             # canvas supersample
EDGE = 6.5        # dark edge, canvas px
CORNER = 0.07     # corner radius, share of the face width


def geometry():
    t = math.tan(math.radians(TILT))
    ex, ey = THICK * 0.8, THICK  # the slab runs right and down, in face widths
    ml, mt = EDGE + 2, EDGE + 2
    # widest face that fits: width fw, middle height fw / ASPECT, right edge taller by (fw * t / HORIZON) / 2
    fw = CW - ml - (EDGE + 2)
    fw = min(fw / (1 + ex), (CH - mt - EDGE - 2) / (1 / ASPECT + t / HORIZON / 2 + ey))
    hc = fw / ASPECT
    dh = fw * t / HORIZON                      # right edge height - left edge height
    hl, hr = hc - dh / 2, hc + dh / 2
    xl, xr = ml, ml + fw
    ytr = mt
    ytl = ytr + dh * HORIZON
    return dict(fw=fw, hc=hc, hl=hl, hr=hr, xl=xl, xr=xr, ytl=ytl, ytr=ytr, ybl=ytl + hl, ybr=ytr + hr, ex=ex * fw, ey=ey * fw)


def homography(src, dst):
    """3 x 3 map taking the four src points to the four dst points."""
    a, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(a, float), np.array(b, float))


def wing(d, cx, cy, w, side, fill):
    """A stylised wing: a fan of separate feathers from a shoulder, side = 1 right or -1 left."""
    n = 6
    for i in range(n):
        k = i / (n - 1)
        ang = math.radians(-74 + 98 * k)          # from up round to down-and-out
        ln = w * (0.56 - 0.24 * k)
        wd = w * (0.05 - 0.012 * k)
        pts = []
        for j in range(48):
            a = j / 48 * math.tau
            t = (math.cos(a) + 1) / 2             # 0 at the root, 1 at the tip
            px, py = (0.12 + 0.88 * t) * ln, math.sin(a) * wd * (0.45 + 0.75 * t * (1 - t) * 2)
            pts.append((cx + side * (px * math.cos(ang) - py * math.sin(ang)), cy + px * math.sin(ang) + py * math.cos(ang)))
        d.polygon(pts, fill=fill)


def main():
    g = geometry()
    fs = 3                                        # flat layers at 3 x the face size
    fwp, fhp = int(round(g["fw"] * fs)), int(round(g["hc"] * fs))
    r = CORNER * fwp
    # flat layers (card space)
    mask = Image.new("L", (fwp, fhp), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fwp - 1, fhp - 1), radius=r, fill=255)
    rim = Image.new("L", (fwp, fhp), 0)
    inset, lw = 0.03 * fwp, max(2, int(0.008 * fwp))
    ImageDraw.Draw(rim).rounded_rectangle((inset, inset, fwp - 1 - inset, fhp - 1 - inset), radius=r - inset * 0.7, outline=255, width=lw)
    yy, xx = np.mgrid[0:fhp, 0:fwp].astype(np.float32)
    u, v = xx / fwp, yy / fhp
    gloss = np.clip(1 - v / 0.26, 0, 1) ** 1.6 * 0.2           # white, strongest along the top
    cornerd = np.clip((np.hypot((u - 0.5) / 0.62, (v - 0.36) / 0.62) - 0.62) / 0.6, 0, 1)
    shade = cornerd ** 1.5 * 0.42 + np.clip((v - 0.5) / 0.5, 0, 1) * 0.16   # black, toward the corners and the foot
    wings = Image.new("L", (fwp, fhp), 0)
    wd = ImageDraw.Draw(wings)
    for side in (1, -1):
        wing(wd, fwp * (0.5 + side * 0.04), fhp * 0.36, fwp * 0.8, side, 255)
    wings = wings.filter(ImageFilter.GaussianBlur(fwp * 0.004))

    # one perspective map for all of them: canvas (x S) -> flat
    quad = [(g["xl"], g["ytl"]), (g["xr"], g["ytr"]), (g["xr"], g["ybr"]), (g["xl"], g["ybl"])]
    co = homography([(x * S, y * S) for x, y in quad], [(0, 0), (fwp, 0), (fwp, fhp), (0, fhp)])

    def warp(img):
        return np.asarray(img.transform((CW * S, CH * S), Image.PERSPECTIVE, tuple(co), Image.BICUBIC), np.float32) / 255

    def flat(arr):
        return Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8), "L")

    m = warp(mask)
    # the slab: the face swept right and down; `near` = how much of the sweep covers a pixel (1 at the face's edge)
    n = int(max(g["ex"], g["ey"]) * S)
    near = np.zeros_like(m)
    right = np.zeros_like(m)
    for i in range(n + 1):
        k = i / n
        near += ndimage.shift(m, (g["ey"] * S * k, g["ex"] * S * k), order=1, mode="constant")
        right = np.maximum(right, ndimage.shift(m, (0, g["ex"] * S * k), order=1, mode="constant"))
    slab = np.clip(near, 0, 1)
    near = near / (n + 1)
    solid = np.maximum(slab, m)
    dist = ndimage.distance_transform_edt(solid < 0.5)
    edge = np.clip(EDGE * S - dist + 0.5, 0, 1)                # round dilation by the edge width
    alpha = np.maximum(solid, edge)
    wall = np.clip(slab - m, 0, 1)
    lum = right * (0.62 + 0.3 * near) + (1 - right) * (0.34 + 0.2 * near)   # the right wall catches the light
    back = 0.07 * (1 - wall) + lum * wall

    def save(name, rgb, a):
        if np.isscalar(rgb) or rgb.ndim == 2:
            rgb = np.stack([rgb * np.ones_like(a)] * 3, -1)
        im = Image.fromarray(np.clip(np.dstack([rgb, a]) * 255, 0, 255).astype(np.uint8), "RGBA")
        im = im.resize((CW, CH), Image.LANCZOS)
        im.save(os.path.join(UI, name + ".png"))
        return im

    b = save("ui_card3d_back", back, alpha)
    f = save("ui_card3d_face", 1.0, m)
    # detail: black shade, then white lights, composited over nothing, cut to the face
    sh, gl, wg, rm = warp(flat(shade)), warp(flat(gloss)), warp(wings) * 0.075, warp(rim) * 0.5
    white = 1 - (1 - gl) * (1 - wg) * (1 - rm)                 # the lights together
    a = 1 - (1 - sh) * (1 - white)
    col = np.where(a > 1e-4, white / np.maximum(a, 1e-4), 1.0)  # white over black, premultiplied out
    d = save("ui_card3d_detail", np.clip(col, 0, 1), a * m)

    # a look at them together (not uploaded)
    os.makedirs(QA, exist_ok=True)
    demo = Image.new("RGBA", (CW * 2 + 60, CH + 40), (70, 110, 160, 255))
    for i, (top, bot, wallc) in enumerate((((255, 120, 190), (214, 30, 110), (92, 14, 52)), ((255, 205, 90), (240, 130, 20), (110, 52, 8)))):
        grad = np.linspace(0, 1, CH)[:, None, None] * (np.array(bot) - np.array(top)) + np.array(top)
        face = np.asarray(f, np.float32) / 255
        back_ = np.asarray(b, np.float32) / 255
        fc = Image.fromarray(np.dstack([np.broadcast_to(grad, (CH, CW, 3)) * face[..., :3], face[..., 3:] * 255]).astype(np.uint8), "RGBA")
        bc = Image.fromarray(np.dstack([back_[..., :3] * np.array(wallc), back_[..., 3:] * 255]).astype(np.uint8), "RGBA")
        for layer in (bc, fc, d):
            demo.alpha_composite(layer, (20 + i * (CW + 20), 20))
    demo.convert("RGB").save(os.path.join(QA, "card3d_demo.jpg"), quality=90)

    # manifest + the numbers ScreenKit needs
    mp = os.path.join(UI, "manifest.json")
    man = json.load(open(mp, encoding="utf-8"))
    uses = {
        "ui_card3d_back": "Tilted 3D side card (Kit.card3D): the dark edge and the slab's side walls, light grey; tint with ImageColor3.",
        "ui_card3d_face": "Tilted 3D side card: the face, flat white; a UIGradient on the ImageLabel is the fill; also the sheen's mask.",
        "ui_card3d_detail": "Tilted 3D side card: inside line, top gloss, corner shade and a faint wing pair over the face; never tinted.",
    }
    man = [e for e in man if e["name"] not in uses] + [{"file": k + ".png", "name": k, "use": v} for k, v in uses.items()]
    open(mp, "w", encoding="utf-8").write(json.dumps(man, indent=1) + "\n")
    topc, botc = (g["ytl"] + g["ytr"]) / 2, (g["ybl"] + g["ybr"]) / 2
    bot_deg = math.degrees(math.atan((g["ybr"] - g["ybl"]) / g["fw"]))
    print("-- assets/ui/gen_card3d.py %.1f %.3f" % (TILT, THICK))
    print("Kit.CARD3D = { Aspect = %.4f, X = %.4f, Y = %.4f, W = %.4f, H = %.4f, Top = %.2f, Bottom = %.2f, Side = %.4f }" % (
        CW / CH, (g["xl"] + g["xr"]) / 2 / CW, (topc + botc) / 2 / CH, g["fw"] / CW, (botc - topc) / CH, -TILT, bot_deg, (g["hr"] - g["hl"]) / g["hc"]))
    print(json.dumps({k: round(v, 1) for k, v in g.items()}))


if __name__ == "__main__":
    main()
