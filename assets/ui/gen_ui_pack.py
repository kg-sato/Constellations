"""Constellation UI PNG pack (S5). Run: python assets/ui/gen_ui_pack.py
Draws every UI image procedurally with PIL + numpy at 4x, then downscales (LANCZOS) for crisp anti-aliased edges.
Style: chunky glossy cartoon icons with a thick black outline (master prompt Section 4, refs REF-186..193),
plus white tiles that UITheme shows at low alpha (stud, stripes) and a soft top sheen.
Writes assets/ui/*.png and assets/ui/manifest.json ([{ "file", "name", "use" }], file relative to assets/ui) for
tools/ui_upload.py."""
import json
import math
import pathlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).resolve().parent
SS = 4  # supersample factor


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


class Canvas:
    def __init__(self, w, h=None):
        self.w, self.h = w, h or w
        self.W, self.H = self.w * SS, self.h * SS
        self.rgba = np.zeros((self.H, self.W, 4), np.float32)
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.yy, self.xx = yy / self.H, xx / self.W

    # ---------- masks (unit coords 0..1) ----------
    def mask(self):
        return Image.new("L", (self.W, self.H), 0)

    def pts(self, p):
        return [(x * self.W, y * self.H) for x, y in p]

    def poly(self, p):
        m = self.mask()
        ImageDraw.Draw(m).polygon(self.pts(p), fill=255)
        return m

    def circle(self, cx, cy, r):
        m = self.mask()
        ImageDraw.Draw(m).ellipse([(cx - r) * self.W, (cy - r) * self.H, (cx + r) * self.W, (cy + r) * self.H], fill=255)
        return m

    def ellipse(self, cx, cy, rx, ry, rot=0.0, n=120):
        a = math.radians(rot)
        p = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            p.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        return self.poly(p)

    def rrect(self, x0, y0, x1, y1, r):
        m = self.mask()
        ImageDraw.Draw(m).rounded_rectangle([x0 * self.W, y0 * self.H, x1 * self.W, y1 * self.H], radius=r * self.W, fill=255)
        return m

    def star(self, cx, cy, ro, ri, n=5, rot=-90.0):
        p = []
        for i in range(n * 2):
            r = ro if i % 2 == 0 else ri
            a = math.radians(rot + 180.0 * i / n)
            p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return self.poly(p)

    def line(self, p, w):
        m = self.mask()
        d = ImageDraw.Draw(m)
        d.line(self.pts(p), fill=255, width=int(w * self.W), joint="curve")
        for x, y in (p[0], p[-1]):
            d.ellipse([(x - w / 2) * self.W, (y - w / 2) * self.H, (x + w / 2) * self.W, (y + w / 2) * self.H], fill=255)
        return m

    @staticmethod
    def OR(*ms):
        out = ms[0]
        for m in ms[1:]:
            out = ImageChops.lighter(out, m)
        return out

    @staticmethod
    def AND(a, b):
        return ImageChops.darker(a, b)

    @staticmethod
    def SUB(a, b):
        return ImageChops.subtract(a, b)

    def dilate(self, m, d):
        px = d * self.W
        if px <= 0:
            return m
        b = m.filter(ImageFilter.GaussianBlur(px / 2.05))
        return b.point(lambda v: 255 if v > 5 else 0)

    def erode(self, m, d):
        return ImageChops.invert(self.dilate(ImageChops.invert(m), d))

    def shift(self, m, dx, dy):
        return m.transform(m.size, Image.AFFINE, (1, 0, -dx * self.W, 0, 1, -dy * self.H))

    def blur(self, m, d):
        return m.filter(ImageFilter.GaussianBlur(d * self.W))

    # ---------- painting ----------
    def paint(self, m, color, alpha=1.0, color2=None, axis="y", lo=None, hi=None):
        a = np.asarray(m, np.float32) / 255.0 * alpha
        if color2 is None:
            rgb = np.broadcast_to(hexc(color), (self.H, self.W, 3))
        else:
            if lo is None or hi is None:
                box = m.getbbox() or (0, 0, self.W, self.H)
                lo = box[1] / self.H if axis == "y" else box[0] / self.W
                hi = box[3] / self.H if axis == "y" else box[2] / self.W
            coord = self.yy if axis == "y" else self.xx
            t = np.clip((coord - lo) / max(hi - lo, 1e-6), 0, 1)[..., None]
            rgb = hexc(color) * (1 - t) + hexc(color2) * t
        dst = self.rgba
        da = dst[..., 3:4]
        sa = a[..., None]
        oa = sa + da * (1 - sa)
        safe = np.where(oa > 1e-6, oa, 1)
        dst[..., :3] = (rgb * sa + dst[..., :3] * da * (1 - sa)) / safe
        dst[..., 3:4] = oa

    def outline(self, m, w, color="#000000"):
        self.paint(self.dilate(m, w), color)

    def glossy(self, m, top, bottom, shade=None, gloss=0.55, rim=0.022, gloss_h=0.48):
        """Fill + bottom-right inner shade + top-left rim light + soft top sheen, all clipped to m."""
        self.paint(m, top, color2=bottom)
        if shade:
            band = self.AND(self.SUB(m, self.shift(m, -rim, -rim * 1.3)), m)
            self.paint(self.AND(self.blur(band, 0.006), m), shade, 0.55)
        light = self.AND(self.SUB(m, self.shift(m, rim * 0.8, rim)), self.erode(m, 0.004))
        self.paint(self.AND(self.blur(light, 0.004), m), "#FFFFFF", 0.45)
        box = m.getbbox()
        if box and gloss > 0:
            y0, y1 = box[1] / self.H, box[3] / self.H
            g = self.AND(self.erode(m, 0.035), self.rrect(0, 0, 1, y0 + (y1 - y0) * gloss_h, 0))
            gb = g.getbbox()
            if gb:
                gy0, gy1 = gb[1] / self.H, gb[3] / self.H
                ramp = np.clip(1 - (self.yy - gy0) / max(gy1 - gy0, 1e-6), 0, 1) ** 1.2  # sheen fades downward
                gm = np.asarray(self.blur(g, 0.004), np.float32) * ramp
                self.paint(Image.fromarray(gm.astype(np.uint8)), "#FFFFFF", gloss)

    def sparkle(self, cx, cy, r, alpha=1.0):
        k = 0.22
        p = [(cx, cy - r), (cx + r * k, cy - r * k), (cx + r, cy), (cx + r * k, cy + r * k),
             (cx, cy + r), (cx - r * k, cy + r * k), (cx - r, cy), (cx - r * k, cy - r * k)]
        self.paint(self.poly(p), "#FFFFFF", alpha)

    def save(self, name):
        img = Image.fromarray((np.clip(self.rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
        img = img.resize((self.w, self.h), Image.LANCZOS)
        img.save(OUT / f"{name}.png", optimize=True)
        return img


OUTLINE = 0.042  # outer black outline (fraction of icon size) ~ 10.8 px at 256
SEP = 0.022  # black separation line between overlapping parts


def rot_pts(pts, cx, cy, deg):
    a = math.radians(deg)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]


def circle_pts(cx, cy, r, n=72):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------------------------------------------------------------------------------------------------------------
# icons
# ---------------------------------------------------------------------------------------------------------------
def icon_stardust():
    c = Canvas(256)
    moon = c.SUB(c.circle(0.44, 0.54, 0.36), c.circle(0.60, 0.40, 0.31))
    star = c.star(0.70, 0.36, 0.20, 0.088, rot=-90)
    c.outline(c.OR(moon, star), OUTLINE)
    c.glossy(moon, "#FFF07A", "#F5A000", shade="#C26A00")
    c.outline(star, SEP)
    c.glossy(star, "#C9FBFF", "#1AA2F0", shade="#0B6FBF", gloss_h=0.55)
    c.sparkle(0.30, 0.66, 0.05)
    c.sparkle(0.70, 0.33, 0.035)
    return c.save("icon_stardust")


def capsule_pts(p0, p1, r0, r1, n=24):
    """Tapered capsule from p0 (radius r0) to p1 (radius r1): a feather."""
    (x0, y0), (x1, y1) = p0, p1
    a = math.atan2(y1 - y0, x1 - x0)
    pts = []
    for i in range(n + 1):  # tip half-circle
        t = a - math.pi / 2 + math.pi * i / n
        pts.append((x1 + r1 * math.cos(t), y1 + r1 * math.sin(t)))
    for i in range(n + 1):  # base half-circle
        t = a + math.pi / 2 + math.pi * i / n
        pts.append((x0 + r0 * math.cos(t), y0 + r0 * math.sin(t)))
    return pts


def feather_wing(c, mirror=False, ox=0.0, oy=0.0, s=1.0, rot=0.0):
    """Cartoon wing: a fan of tapered feathers (tips lower-left) under an arched covert (leading edge on top).
    Returns (union, covert, feathers back-to-front)."""
    def T(p):
        x, y = p
        x, y = rot_pts([(x, y)], 0.7, 0.5, rot)[0]
        x, y = ox + x * s, oy + y * s
        return (1 - x if mirror else x, y)

    specs = [  # base, tip, base radius, tip radius (top feather first)
        ((0.56, 0.26), (0.10, 0.22), 0.07, 0.062),
        ((0.58, 0.34), (0.12, 0.38), 0.07, 0.062),
        ((0.61, 0.42), (0.19, 0.54), 0.07, 0.060),
        ((0.64, 0.49), (0.31, 0.67), 0.068, 0.058),
        ((0.67, 0.55), (0.47, 0.77), 0.064, 0.055),
    ]
    feathers = [c.poly([T(p) for p in capsule_pts(b, t, r0 * 1.0, r1)]) for (b, t, r0, r1) in specs]
    arch = [T(p) for p in capsule_pts((0.80, 0.42), (0.30, 0.17), 0.13, 0.075)]
    covert = c.OR(c.poly(arch), c.poly([T(p) for p in circle_pts(0.72, 0.42, 0.15)]))
    return c.OR(covert, *feathers), covert, list(reversed(feathers))


def draw_wing(c, covert, feathers, line, f_top, f_bot, c_top, c_bot, shade):
    for f in feathers:
        c.outline(f, 0.011, line)
        c.glossy(f, f_top, f_bot, shade=shade, gloss=0.3, gloss_h=0.55)
    c.outline(covert, 0.013, line)
    c.glossy(covert, c_top, c_bot, shade=shade, gloss=0.5)


def icon_wingpower():
    c = Canvas(256)
    wing, covert, feathers = feather_wing(c, ox=0.05, oy=0.06, s=0.84)
    shaft = c.rrect(0.67, 0.58, 0.81, 0.92, 0.02)
    head = c.poly([(0.56, 0.62), (0.92, 0.62), (0.74, 0.38)])
    arrow = c.OR(shaft, head)
    c.outline(c.OR(wing, arrow), OUTLINE)
    draw_wing(c, covert, feathers, "#8A4A00", "#FFE27A", "#F09A10", "#FFF3A8", "#F7B526", "#B86A00")
    c.outline(arrow, SEP)
    c.glossy(arrow, "#B8F6FF", "#1E9BEA", shade="#0B5FB0", gloss_h=0.5)
    c.sparkle(0.42, 0.26, 0.04)
    return c.save("icon_wingpower")


def icon_wings():
    c = Canvas(256)
    lw, lc, lf = feather_wing(c, ox=0.0, oy=0.33, s=0.56, rot=30)
    rw, rc, rf = feather_wing(c, mirror=True, ox=0.0, oy=0.33, s=0.56, rot=30)
    c.outline(c.OR(lw, rw), OUTLINE)
    for (cov, fs) in ((lc, lf), (rc, rf)):
        draw_wing(c, cov, fs, "#3B6EA8", "#FFFFFF", "#AFD8FF", "#FFFFFF", "#CFE9FF", "#6FA6DC")
    c.sparkle(0.5, 0.42, 0.05)
    return c.save("icon_wings")


def icon_shop():
    c = Canvas(256)
    basket = c.poly([(0.20, 0.40), (0.88, 0.40), (0.78, 0.72), (0.30, 0.72)])
    handle = c.line([(0.10, 0.27), (0.19, 0.30), (0.30, 0.74), (0.80, 0.74)], 0.06)
    w1, w2 = c.circle(0.37, 0.84, 0.075), c.circle(0.72, 0.84, 0.075)
    crown = c.poly([(0.32, 0.38), (0.30, 0.16), (0.42, 0.27), (0.54, 0.08), (0.66, 0.27), (0.78, 0.16), (0.76, 0.38)])
    c.outline(c.OR(basket, handle, w1, w2, crown), OUTLINE)
    c.glossy(handle, "#FFE06B", "#E59A12", gloss=0)
    c.outline(basket, SEP)
    c.glossy(basket, "#7CF56A", "#1FA83A", shade="#127A2A")
    for x in (0.36, 0.48, 0.60, 0.72):
        slot = c.AND(c.rrect(x - 0.022, 0.47, x + 0.022, 0.66, 0.02), c.erode(basket, 0.02))
        c.paint(slot, "#0E6B22", 0.85)
    c.outline(crown, SEP)
    c.glossy(crown, "#FFF27A", "#F2A000", shade="#B86A00")
    c.outline(c.circle(0.54, 0.29, 0.045), 0.012)
    c.glossy(c.circle(0.54, 0.29, 0.045), "#9CFFC9", "#13B866", gloss=0.6)
    for w in (w1, w2):
        c.glossy(w, "#57D65A", "#1E8E33", gloss=0.3)
        c.paint(c.circle(0.37 if w is w1 else 0.72, 0.84, 0.028), "#FFE680")
    c.sparkle(0.24, 0.22, 0.045)
    return c.save("icon_shop")


def icon_index():
    c = Canvas(256)
    cover = c.poly([(0.08, 0.40), (0.50, 0.50), (0.92, 0.36), (0.92, 0.80), (0.50, 0.94), (0.08, 0.84)])
    left = c.poly([(0.13, 0.34), (0.48, 0.44), (0.48, 0.86), (0.14, 0.77)])
    right = c.poly([(0.52, 0.44), (0.87, 0.30), (0.86, 0.73), (0.52, 0.86)])
    star = c.star(0.76, 0.22, 0.17, 0.075, rot=-90)
    c.outline(c.OR(cover, left, right, star), OUTLINE)
    c.glossy(cover, "#B678FF", "#6A1FC8", shade="#3E0D85", gloss=0.25)
    c.paint(c.AND(c.line([(0.10, 0.83), (0.50, 0.93), (0.90, 0.79)], 0.03), cover), "#FFD23A")
    for pg in (left, right):
        c.outline(pg, 0.012, "#7A5A2A")
        c.paint(pg, "#FFFDF2", color2="#F0DDB0")
    for i in range(4):
        y = 0.50 + i * 0.075
        c.paint(c.AND(c.line([(0.19, y - 0.06), (0.43, y)], 0.012), left), "#C9A66B", 0.9)
        c.paint(c.AND(c.line([(0.57, y), (0.81, y - 0.08)], 0.012), right), "#C9A66B", 0.9)
    c.paint(c.line([(0.50, 0.45), (0.50, 0.87)], 0.016), "#7A5A2A")
    c.outline(star, SEP)
    c.glossy(star, "#FFF27A", "#F5A300", shade="#B86A00")
    c.sparkle(0.24, 0.20, 0.04)
    return c.save("icon_index")


def paw(c, cx, cy, s):
    pad = c.OR(c.ellipse(cx, cy + 0.12 * s, 0.25 * s, 0.20 * s), c.ellipse(cx, cy + 0.05 * s, 0.17 * s, 0.13 * s))
    toes = [c.ellipse(cx - 0.27 * s, cy - 0.12 * s, 0.095 * s, 0.12 * s, rot=-25),
            c.ellipse(cx - 0.10 * s, cy - 0.27 * s, 0.10 * s, 0.13 * s, rot=-8),
            c.ellipse(cx + 0.10 * s, cy - 0.27 * s, 0.10 * s, 0.13 * s, rot=8),
            c.ellipse(cx + 0.27 * s, cy - 0.12 * s, 0.095 * s, 0.12 * s, rot=25)]
    return pad, toes


def icon_pets():
    c = Canvas(256)
    pad, toes = paw(c, 0.5, 0.52, 1.0)
    c.outline(c.OR(pad, *toes), OUTLINE)
    c.glossy(pad, "#FFC266", "#E86A12", shade="#A8440A")
    for t in toes:
        c.outline(t, SEP)
        c.glossy(t, "#FFC872", "#EA7418", shade="#A8440A", gloss_h=0.6)
    c.sparkle(0.42, 0.64, 0.045)
    return c.save("icon_pets")


def icon_paw():
    c = Canvas(256)
    disc = c.circle(0.5, 0.5, 0.42)
    c.outline(disc, OUTLINE)
    c.glossy(disc, "#86FF5C", "#22B01C", shade="#137A12", gloss_h=0.42)
    pad, toes = paw(c, 0.5, 0.54, 0.62)
    shape = c.OR(pad, *toes)
    c.paint(c.dilate(shape, 0.02), "#0D5A10", 0.9)
    c.paint(shape, "#FFFFFF")
    return c.save("icon_paw")


def gift(c, name, box_top, box_bot, box_shade, rib_top, rib_bot):
    lid = c.rrect(0.12, 0.36, 0.88, 0.52, 0.03)
    box = c.rrect(0.18, 0.50, 0.82, 0.90, 0.03)
    loopL = c.ellipse(0.36, 0.25, 0.15, 0.10, rot=-20)
    loopR = c.ellipse(0.64, 0.25, 0.15, 0.10, rot=20)
    knot = c.circle(0.5, 0.33, 0.07)
    c.outline(c.OR(lid, box, loopL, loopR, knot), OUTLINE)
    for lp in (loopL, loopR):
        c.glossy(lp, rib_top, rib_bot, shade="#A86400", gloss=0.4)
        hole = c.ellipse(0.38 if lp is loopL else 0.62, 0.26, 0.06, 0.035, rot=(-20 if lp is loopL else 20))
        c.paint(hole, "#7A4300", 0.9)
    c.glossy(box, box_top, box_bot, shade=box_shade)
    c.outline(lid, SEP)
    c.glossy(lid, box_top, box_bot, shade=box_shade, gloss_h=0.6)
    rib = c.OR(c.AND(c.rrect(0.43, 0.30, 0.57, 0.95, 0), c.OR(lid, box)))
    c.paint(rib, rib_top, color2=rib_bot)
    c.paint(c.AND(c.SUB(rib, c.shift(rib, 0.012, 0)), rib), "#FFF6C0", 0.8)
    c.outline(knot, 0.014)
    c.glossy(knot, rib_top, rib_bot, gloss=0.5)
    c.sparkle(0.27, 0.68, 0.045)
    return c.save(name)


def icon_daily():
    return gift(Canvas(256), "icon_daily", "#8FE3FF", "#1E8EE6", "#0B5AA8", "#FFE46B", "#F0A010")


def icon_gift():
    return gift(Canvas(256), "icon_gift", "#FF8CC6", "#E0307F", "#9C1250", "#FFE46B", "#F0A010")


def icon_luck():
    c = Canvas(256)
    cx, cy = 0.46, 0.50
    leaves = []
    for ang in (45, 135, 225, 315):  # heart-shaped leaves: two lobes + a point at the centre
        a = c.poly(rot_pts(circle_pts(cx - 0.08, cy - 0.225, 0.105), cx, cy, ang))
        b = c.poly(rot_pts(circle_pts(cx + 0.08, cy - 0.225, 0.105), cx, cy, ang))
        t = c.poly(rot_pts([(cx - 0.17, cy - 0.20), (cx + 0.17, cy - 0.20), (cx, cy - 0.02)], cx, cy, ang))
        leaves.append(c.OR(a, b, t))
    stem = c.line([(cx, cy), (cx + 0.10, cy + 0.20), (cx + 0.08, cy + 0.38)], 0.06)
    star = c.star(0.78, 0.22, 0.16, 0.07, rot=-90)
    c.outline(c.OR(stem, *leaves, star), OUTLINE)
    c.glossy(stem, "#5FD84A", "#1E8E2E", gloss=0)
    for lf in leaves:
        c.outline(lf, 0.016)
        c.glossy(lf, "#8CF56E", "#1FAE3A", shade="#0E7424", gloss=0.45)
    c.paint(c.circle(cx, cy, 0.04), "#0E5A1A")
    c.outline(star, SEP)
    c.glossy(star, "#FFF27A", "#F5A300", shade="#B86A00")
    c.sparkle(0.30, 0.34, 0.04)
    c.sparkle(0.56, 0.66, 0.03)
    return c.save("icon_luck")


def icon_overdrive():
    c = Canvas(256)
    bolt = c.poly([(0.52, 0.08), (0.80, 0.08), (0.62, 0.39), (0.80, 0.39), (0.32, 0.93), (0.44, 0.53), (0.24, 0.53)])
    sparkL = c.poly([(0.10, 0.30), (0.22, 0.36), (0.16, 0.40), (0.26, 0.48), (0.12, 0.42), (0.17, 0.38)])
    sparkR = c.poly([(0.92, 0.56), (0.80, 0.60), (0.85, 0.64), (0.74, 0.72), (0.88, 0.66), (0.84, 0.62)])
    c.outline(c.OR(bolt, sparkL, sparkR), OUTLINE * 0.9)
    for s in (sparkL, sparkR):
        c.paint(s, "#9BF6FF", color2="#18B6F0")
    c.glossy(bolt, "#FFF7A0", "#FFA800", shade="#C46A00", gloss_h=0.42)
    c.sparkle(0.60, 0.20, 0.04)
    return c.save("icon_overdrive")


def icon_egg():
    c = Canvas(256)
    pts = []
    for i in range(140):
        t = 2 * math.pi * i / 140
        pts.append((0.5 + 0.32 * math.sin(t) * (1 - 0.16 * math.cos(t)), 0.54 - 0.40 * math.cos(t)))
    egg = c.poly(pts)
    c.outline(egg, OUTLINE)
    c.glossy(egg, "#FFFDF4", "#F3D58C", shade="#C9A04A", gloss_h=0.4)
    inner = c.erode(egg, 0.03)
    for (x, y, r, col) in ((0.36, 0.62, 0.07, "#7FD6FF"), (0.62, 0.74, 0.05, "#B98BFF"), (0.66, 0.50, 0.045, "#7FD6FF")):
        sp = c.AND(c.circle(x, y, r), inner)
        c.outline(sp, 0.008, "#2A3B6B")
        c.paint(sp, col)
    st = c.AND(c.star(0.46, 0.40, 0.08, 0.035), inner)
    c.outline(st, 0.008, "#7A4A00")
    c.paint(st, "#FFE04A", color2="#F5A300")
    return c.save("icon_egg")


def icon_lock():
    c = Canvas(256)
    ring = c.SUB(c.ellipse(0.5, 0.42, 0.22, 0.26), c.ellipse(0.5, 0.42, 0.12, 0.16))
    ring = c.AND(ring, c.rrect(0, 0, 1, 0.50, 0))
    legs = c.OR(c.rrect(0.28, 0.40, 0.38, 0.56, 0), c.rrect(0.62, 0.40, 0.72, 0.56, 0))
    shackle = c.OR(ring, legs)
    body = c.rrect(0.18, 0.46, 0.82, 0.92, 0.08)
    c.outline(c.OR(shackle, body), OUTLINE)
    c.glossy(shackle, "#F2F5FA", "#9AA6B8", shade="#5E6878", gloss=0.4)
    c.outline(body, SEP)
    c.glossy(body, "#FFE46B", "#F29A00", shade="#B05E00", gloss_h=0.45)
    hole = c.OR(c.circle(0.5, 0.64, 0.065), c.poly([(0.47, 0.66), (0.53, 0.66), (0.555, 0.80), (0.445, 0.80)]))
    c.paint(hole, "#3A2200")
    c.sparkle(0.30, 0.56, 0.035)
    return c.save("icon_lock")


def icon_trash():
    c = Canvas(256)
    body = c.poly([(0.24, 0.36), (0.76, 0.36), (0.70, 0.90), (0.30, 0.90)])
    lid = c.rrect(0.16, 0.24, 0.84, 0.37, 0.04)
    knob = c.rrect(0.40, 0.14, 0.60, 0.27, 0.04)
    c.outline(c.OR(body, lid, knob), OUTLINE)
    c.glossy(knob, "#FF7A7A", "#C81E1E", gloss=0.3)
    c.glossy(body, "#FF7070", "#D11A1A", shade="#8A0C0C")
    for x0, x1 in ((0.38, 0.36), (0.50, 0.50), (0.62, 0.64)):
        c.paint(c.line([(x0, 0.45), (x1, 0.82)], 0.035), "#8A0C0C", 0.9)
    c.outline(lid, SEP)
    c.glossy(lid, "#FF8A8A", "#D42222", shade="#8A0C0C", gloss_h=0.6)
    return c.save("icon_trash")


def icon_close():
    c = Canvas(256)
    a = c.poly(rot_pts([(0.40, 0.08), (0.60, 0.08), (0.60, 0.92), (0.40, 0.92)], 0.5, 0.5, 45))
    b = c.poly(rot_pts([(0.40, 0.08), (0.60, 0.08), (0.60, 0.92), (0.40, 0.92)], 0.5, 0.5, -45))
    x = c.dilate(c.OR(a, b), 0.02)
    c.outline(x, OUTLINE * 1.1)
    c.paint(x, "#FFFFFF", color2="#E3ECF5")
    return c.save("icon_close")


def icon_timer():
    c = Canvas(256)
    face = c.circle(0.5, 0.56, 0.36)
    crown = c.rrect(0.42, 0.08, 0.58, 0.20, 0.03)
    stem = c.rrect(0.46, 0.16, 0.54, 0.24, 0)
    side = c.poly(rot_pts([(0.47, 0.10), (0.57, 0.10), (0.57, 0.20), (0.47, 0.20)], 0.5, 0.56, 42))
    c.outline(c.OR(face, crown, stem, side), OUTLINE)
    c.glossy(crown, "#FF7A7A", "#C81E1E", gloss=0.3)
    c.glossy(side, "#FF7A7A", "#C81E1E", gloss=0)
    c.paint(stem, "#7A8494")
    c.glossy(face, "#FFE46B", "#F29A00", shade="#B05E00", gloss=0.3)
    dial = c.circle(0.5, 0.56, 0.27)
    c.outline(dial, 0.012)
    c.glossy(dial, "#FFFFFF", "#DCE6F2", gloss=0.25)
    for k in range(12):
        a = 2 * math.pi * k / 12
        r0, r1 = (0.205, 0.245) if k % 3 else (0.18, 0.245)
        c.paint(c.line([(0.5 + r0 * math.sin(a), 0.56 - r0 * math.cos(a)), (0.5 + r1 * math.sin(a), 0.56 - r1 * math.cos(a))], 0.018), "#2A3140")
    c.paint(c.line([(0.5, 0.56), (0.5, 0.38)], 0.04), "#1A1E29")
    c.paint(c.line([(0.5, 0.56), (0.63, 0.63)], 0.035), "#E23A3A")
    c.paint(c.circle(0.5, 0.56, 0.035), "#1A1E29")
    return c.save("icon_timer")


# ---------------------------------------------------------------------------------------------------------------
# tiles and sheen (white; UITheme shows them at low alpha: stud 6-10 %, stripes 8-12 %)
# ---------------------------------------------------------------------------------------------------------------
def stud_tile():
    c = Canvas(128)
    cx = cy = 0.5
    r = 0.30
    disc = c.circle(cx, cy, r)
    c.paint(c.dilate(disc, 0.03), "#FFFFFF", 0.10)  # faint base ring (stud foot)
    c.paint(disc, "#FFFFFF", 0.42)
    top = c.AND(c.SUB(disc, c.shift(disc, 0.05, 0.06)), disc)  # upper-left rim highlight
    c.paint(c.blur(top, 0.012), "#FFFFFF", 1.0)
    cap = c.circle(cx - 0.02, cy - 0.02, r * 0.72)
    c.paint(c.blur(cap, 0.03), "#FFFFFF", 0.35)
    low = c.AND(c.SUB(disc, c.shift(disc, -0.05, -0.06)), disc)  # lower-right shade = lower alpha
    rgba = c.rgba
    m = np.asarray(c.blur(low, 0.01), np.float32) / 255.0
    rgba[..., 3] = rgba[..., 3] * (1 - 0.75 * m)
    return c.save("stud_tile")


def stripes_tile():
    c = Canvas(128)
    period, width = 0.5, 0.25  # two stripes per tile -> tileable at 45 degrees
    u = (c.xx + c.yy) % period
    a = np.clip(np.minimum(u, width - u) * c.W * 1.0, 0, 1)  # 1-px soft edges at 4x
    a = np.where(u < width, a, 0).astype(np.float32)
    c.rgba[..., :3] = 1.0
    c.rgba[..., 3] = a
    return c.save("stripes_tile")


def gloss_top():
    c = Canvas(256, 128)
    shape = c.rrect(0.03, 0.06, 0.97, 0.94, 0.12)
    m = np.asarray(c.blur(shape, 0.01), np.float32) / 255.0
    fade = np.clip(1 - c.yy / 0.85, 0, 1) ** 1.4
    c.rgba[..., :3] = 1.0
    c.rgba[..., 3] = m * fade * 0.95
    return c.save("gloss_top")


MANIFEST = [
    ("stud_tile", "Classic stud, white with alpha shading, tileable. UITheme.tile shows it at 6-10 % inside dark panels and bar fills (REF-182)."),
    ("stripes_tile", "45-degree white stripes, tileable (period = half the tile). UITheme.tile shows it at 8-12 % on headers (REF-184)."),
    ("gloss_top", "Soft white top sheen for candy buttons and pills (shown at ~20 %)."),
    ("icon_stardust", "Stardust currency icon: gold crescent + cyan star (REF-186)."),
    ("icon_wingpower", "Wing Power currency icon: gold wing + cyan up arrow (REF-187)."),
    ("icon_shop", "Sidebar Shop: green cart with gold crown (REF-193)."),
    ("icon_wings", "Sidebar Wings: white feathered wing pair (REF-177)."),
    ("icon_index", "Sidebar Index: purple open book with gold star (REF-190)."),
    ("icon_pets", "Sidebar Pets: orange paw (REF-177)."),
    ("icon_daily", "Sidebar Daily: blue gift with gold ribbon (REF-192)."),
    ("icon_luck", "Luck pill: green four-leaf clover with gold star (REF-189)."),
    ("icon_overdrive", "Overdrive button/bar: gold bolt with cyan sparks (REF-188)."),
    ("icon_egg", "Egg stands / egg screens: cream egg with constellation spots."),
    ("icon_lock", "Locked slots / lock toggle: gold padlock."),
    ("icon_trash", "Delete / auto-delete: red bin (REF-191)."),
    ("icon_paw", "Equipped badge: green disc with white paw (REF-179)."),
    ("icon_close", "White X with black outline, for red close buttons."),
    ("icon_timer", "Timers / countdowns: gold stopwatch."),
    ("icon_gift", "Rewards / free gifts: pink gift with gold ribbon."),
]


def main():
    import sys
    only = set(sys.argv[1:])  # optional: names to redraw (iteration)
    for fn in (stud_tile, stripes_tile, gloss_top, icon_stardust, icon_wingpower, icon_shop, icon_wings, icon_index,
               icon_pets, icon_daily, icon_luck, icon_overdrive, icon_egg, icon_lock, icon_trash, icon_paw, icon_close,
               icon_timer, icon_gift):
        if not only or fn.__name__ in only:
            fn()
    # "file" is relative to assets/ui (tools/ui_upload.py reads UI / file and serves the folder over http)
    man = [{"file": f"{n}.png", "name": n, "use": u} for n, u in MANIFEST]
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print("wrote", len(man), "images")


if __name__ == "__main__":
    main()
