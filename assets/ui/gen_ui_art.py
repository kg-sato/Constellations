"""Hand-coded UI icon set and UI textures for Constellation (no source art, no AI: every shape is drawn here).

Each icon is a list of parts in back-to-front order. A part is a signed distance field (negative inside) on a
1024 x 1024 grid in units where the canvas spans -1..1 (y down). From the field the renderer derives the fill, a
same-hue dark outline band, a pillow bevel lit from the upper left with a specular hit, a lighter inner rim on the
lit side, a glossy white streak, and finally one soft drop shadow under the whole icon. Output is downsampled 4x
with LANCZOS to 256 x 256. Every icon is auto-fitted so the outlined art fills the same box (6 % margin).
Also writes five tinted-in-game textures and merges all entries into manifest.json, then renders QA contact
sheets into qa/ui_art/.
    python assets/ui/gen_ui_art.py [icon names...]"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter

UI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(UI))
QA = os.path.join(ROOT, "qa", "ui_art")

N = 1024
PX = 2.0 / N
_l = ((np.arange(N, dtype=np.float32) + 0.5) / N * 2 - 1).astype(np.float32)
GX, GY = np.meshgrid(_l, _l)
T_OUT = 0.085          # outline thickness in canvas units (4.25 % of the icon)
FIT = 0.86             # outlined art fits inside |x|,|y| <= FIT (7 % margin left for shadow)
YSHIFT = -0.02         # art sits a touch high so the shadow has room below
L3 = np.array([-0.5, -0.78, 0.85]); L3 /= np.linalg.norm(L3)
H3 = L3 + np.array([0, 0, 1.0]); H3 /= np.linalg.norm(H3)
L2 = np.array([-0.54, -0.84])


# ---------------------------------------------------------------- palettes (top, bottom, outline)
def pal(top, bot, out):
    top, bot, out = (np.array(c, np.float32) / 255 for c in (top, bot, out))
    return dict(top=top, bot=bot, out=out, light=top + (1 - top) * 0.6, dark=bot * 0.55 + out * 0.45)

GOLD = pal((255, 236, 110), (250, 158, 18), (122, 60, 8))
CYAN = pal((190, 250, 255), (30, 175, 240), (10, 80, 125))
GREEN = pal((170, 245, 95), (36, 168, 52), (16, 86, 32))
LEAF = pal((150, 238, 100), (30, 160, 60), (14, 84, 36))
PURPLE = pal((205, 140, 255), (118, 52, 210), (58, 20, 112))
RED = pal((255, 120, 105), (215, 30, 48), (110, 14, 28))
BLUE = pal((150, 222, 255), (36, 128, 240), (18, 56, 135))
ORANGE = pal((255, 200, 95), (245, 108, 22), (128, 48, 10))
PINK = pal((255, 170, 215), (232, 62, 150), (118, 18, 78))
CREAM = pal((255, 252, 238), (236, 210, 160), (128, 86, 44))
WHITE = pal((255, 255, 255), (200, 222, 250), (24, 30, 72))
SKY = pal((255, 255, 255), (150, 205, 255), (30, 70, 140))
SILVER = pal((240, 246, 255), (112, 145, 210), (40, 54, 104))
STONE = pal((215, 210, 235), (128, 120, 168), (56, 50, 92))
WOOD = pal((214, 140, 76), (140, 72, 32), (72, 32, 12))
GLASS = pal((240, 252, 255), (165, 210, 240), (34, 76, 120))
POTION = pal((210, 255, 120), (40, 205, 70), (16, 90, 34))
GEM = pal((235, 190, 255), (200, 60, 230), (84, 18, 110))
RUBY = pal((255, 140, 150), (220, 20, 60), (100, 10, 30))
EMERALD = pal((150, 255, 190), (20, 180, 100), (10, 80, 50))
NAVYLINE = np.array((24, 30, 72), np.float32) / 255


# ---------------------------------------------------------------- SDF primitives (x, y arrays; y down)
def length(x, y):
    return np.sqrt(x * x + y * y)

def rot(x, y, cx, cy, a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); dx, dy = x - cx, y - cy
    return c * dx + s * dy, -s * dx + c * dy

def circle(x, y, cx, cy, r):
    return length(x - cx, y - cy) - r

def box(x, y, cx, cy, hw, hh, r=0.0, a=0.0):
    lx, ly = rot(x, y, cx, cy, a)
    qx, qy = np.abs(lx) - hw + r, np.abs(ly) - hh + r
    return length(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def ellipse(x, y, cx, cy, a, b, ang=0.0):
    lx, ly = rot(x, y, cx, cy, ang)
    k = length(lx / a, ly / b)
    g = length(lx / (a * a), ly / (b * b)) + 1e-6
    return k * (k - 1) / g

def poly(x, y, pts, r=0.0):
    pts = [(float(a), float(b)) for a, b in pts]
    d = None; s = np.ones_like(x)
    for i in range(len(pts)):
        ax, ay = pts[i]; bx, by = pts[i - 1]
        ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay
        h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        dd = (wx - ex * h) ** 2 + (wy - ey * h) ** 2
        d = dd if d is None else np.minimum(d, dd)
        c1 = y >= ay; c2 = y < by; c3 = ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d) - r

def stroke(x, y, pts, r0, r1=None):
    """Capsule polyline; radius tapers from r0 to r1 along its length."""
    r1 = r0 if r1 is None else r1
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) or 1.0; acc = 0.0; d = None
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay
        h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
        t = (acc + h * seg[i]) / tot
        dd = length(wx - ex * h, wy - ey * h) - (r0 + (r1 - r0) * t)
        d = dd if d is None else np.minimum(d, dd)
        acc += seg[i]
    return d

def bez(p0, p1, p2, n=20):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]

def arcpts(cx, cy, R, a0, a1, n=24):
    return [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]

def starpts(cx, cy, R, r, n=5, rot0=-90.0):
    return [(cx + (R if k % 2 == 0 else r) * math.cos(math.radians(rot0 + k * 180 / n)),
             cy + (R if k % 2 == 0 else r) * math.sin(math.radians(rot0 + k * 180 / n))) for k in range(2 * n)]

def xform(pts, cx, cy, s=1.0, a=0.0):
    a = math.radians(a); c, sn = math.cos(a), math.sin(a)
    return [(cx + s * (c * px - sn * py), cy + s * (sn * px + c * py)) for px, py in pts]

def U(*ds):
    out = ds[0]
    for d in ds[1:]:
        out = np.minimum(out, d)
    return out

def sub(a, b):
    return np.maximum(a, -b)

def smin(a, b, k=0.08):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


# ---------------------------------------------------------------- parts
def P(d, p, **kw):
    """kind: solid (shaded, outlined), line (flat outline-coloured detail), flat (flat colour decal),
    glow (soft radial light; d = distance from centre), spark (white four-point sparkle)."""
    o = dict(d=d, pal=p, kind="solid", ow=T_OUT, gloss=True, facet=None, alpha=1.0, sig=0.3, color=None)
    o.update(kw)
    return o

def L(d, color, **kw):
    return P(d, None, kind="line", ow=0, color=np.array(color, np.float32) / 255 if len(color) == 3 and max(color) > 1 else color, **kw)

def F(d, color, alpha=1.0, **kw):
    return P(d, None, kind="flat", ow=0, color=np.array(color, np.float32) / 255, alpha=alpha, **kw)

def G(x, y, cx, cy, sig, color, alpha=0.6):
    return P(length(x - cx, y - cy), None, kind="glow", ow=0, sig=sig, color=np.array(color, np.float32) / 255, alpha=alpha)

def S(x, y, cx, cy, R):
    pts = [(cx + (R if k % 2 == 0 else R * 0.26) * math.cos(math.radians(-90 + k * 45)),
            cy + (R if k % 2 == 0 else R * 0.26) * math.sin(math.radians(-90 + k * 45))) for k in range(8)]
    return P(poly(x, y, pts, 0.004), None, kind="spark", ow=0, color=np.ones(3, np.float32))


# ---------------------------------------------------------------- shared builders
def star5(x, y, cx, cy, R, p, ratio=0.48, facet=0.16, ow=T_OUT, rot0=-90.0):
    rr = 0.05 * R / 0.4
    return P(poly(x, y, starpts(cx, cy, R - rr, (R - rr) * ratio, 5, rot0), rr), p,
             facet=(cx, cy, 5, rot0, facet) if facet else None, ow=ow)

def crown_parts(x, y, cx, cy, s, with_gems=True):
    body = [(-0.78, 0.28), (-0.86, -0.42), (-0.42, -0.08), (0.0, -0.62), (0.42, -0.08), (0.86, -0.42), (0.78, 0.28)]
    parts = [P(U(poly(x, y, xform(body, cx, cy, s), 0.05 * s),
                 circle(x, y, cx - 0.86 * s, cy - 0.47 * s, 0.13 * s),
                 circle(x, y, cx, cy - 0.68 * s, 0.14 * s),
                 circle(x, y, cx + 0.86 * s, cy - 0.47 * s, 0.13 * s)), GOLD),
             P(box(x, y, cx, cy + 0.36 * s, 0.86 * s, 0.17 * s, 0.08 * s), GOLD, gloss=False)]
    if with_gems:
        g = 0.055 if s < 0.6 else T_OUT * 0.7
        parts += [P(circle(x, y, cx, cy + 0.36 * s, 0.13 * s), RUBY, ow=g, gloss=False),
                  P(poly(x, y, xform([(0, -1), (1, 0), (0, 1), (-1, 0)], cx - 0.5 * s, cy + 0.36 * s, 0.1 * s), 0.01), EMERALD, ow=g, gloss=False),
                  P(poly(x, y, xform([(0, -1), (1, 0), (0, 1), (-1, 0)], cx + 0.5 * s, cy + 0.36 * s, 0.1 * s), 0.01), EMERALD, ow=g, gloss=False)]
        if s >= 0.6:
            parts.append(P(poly(x, y, xform([(0, -1), (0.8, 0), (0, 1), (-0.8, 0)], cx, cy - 0.12 * s, 0.17 * s), 0.01), EMERALD, ow=g,
                           facet=(cx, cy - 0.12 * s, 2, 0, 0.18)))
    return parts

def gift_parts(x, y, boxp, ribp=GOLD):
    return [
        P(box(x, y, 0, 0.3, 0.64, 0.5, 0.07), boxp),
        P(box(x, y, 0, 0.32, 0.14, 0.48, 0.02), ribp, gloss=False),
        P(box(x, y, 0, -0.27, 0.76, 0.17, 0.07), boxp),
        P(box(x, y, 0, -0.27, 0.16, 0.17, 0.02), ribp, gloss=False),
        P(ellipse(x, y, -0.34, -0.64, 0.32, 0.2, 30), ribp),
        F(ellipse(x, y, -0.3, -0.62, 0.15, 0.065, 30), ribp["dark"] * 255),
        P(ellipse(x, y, 0.34, -0.64, 0.32, 0.2, -30), ribp),
        F(ellipse(x, y, 0.3, -0.62, 0.15, 0.065, -30), ribp["dark"] * 255),
        P(box(x, y, 0, -0.55, 0.14, 0.13, 0.07), ribp),
    ]

def paw_parts(x, y, cx, cy, s, p, ow=T_OUT, gloss=True):
    pad = smin(smin(circle(x, y, cx, cy + 0.26 * s, 0.36 * s), circle(x, y, cx - 0.27 * s, cy + 0.42 * s, 0.27 * s), 0.12 * s),
               circle(x, y, cx + 0.27 * s, cy + 0.42 * s, 0.27 * s), 0.12 * s)
    toes = [(-0.64, -0.14, -22), (-0.24, -0.52, -8), (0.24, -0.52, 8), (0.64, -0.14, 22)]
    return [P(ellipse(x, y, cx + tx * s, cy + ty * s, 0.18 * s, 0.24 * s, a), p, ow=ow, gloss=gloss) for tx, ty, a in toes] + \
           [P(pad, p, ow=ow, gloss=gloss)]

def wing_parts(x, y, sx, sy, side, p, tilt=0.0, mid=True):
    """Cartoon wing drawn for the left side (shoulder (sx, sy) lower right, tip upper left): four overlapping primaries
    hanging down-left from the top edge, then a covert blob over their roots. tilt turns it (degrees, + = tip up);
    side +1 mirrors it into a right wing."""
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def pt(dx, dy):
        dx, dy = c * dx - s_ * dy, s_ * dx + c * dy
        return (sx + (-dx if side > 0 else dx), sy + dy)
    def ang(a):
        a = a + tilt
        return 180 - a if side > 0 else a
    arm = bez((0.05, 0.0), (-0.12, -0.72), (-0.96, -0.72), 21)
    parts, mids = [], []
    for t, a, ln in [(0.95, 176, 0.7), (0.75, 160, 0.98), (0.55, 145, 1.08), (0.35, 130, 1.02), (0.15, 115, 0.8)]:
        rx, ry = arm[int(round(t * 20))]
        r = math.radians(a)
        cx, cy = pt(rx + math.cos(r) * ln * 0.45, ry + math.sin(r) * ln * 0.45)
        parts.append(P(ellipse(x, y, cx, cy, ln * 0.55, 0.14, ang(a)), p, gloss=False))
        mx, my = pt(rx + math.cos(r) * ln * 0.2, ry + math.sin(r) * ln * 0.2)
        mids.append(P(ellipse(x, y, mx, my, ln * 0.36, 0.15, ang(a)), p, gloss=False))
    parts += mids[1:] if mid else []
    hx, hy = pt(0.0, 0.0)
    parts.append(P(smin(stroke(x, y, [pt(*q) for q in arm], 0.27, 0.1), circle(x, y, hx, hy, 0.22), 0.08), p))
    return parts

def feather_parts(x, y, cx, cy, ang, hl, hw, p, qp=None):
    """Lens-shaped feather centred at (cx, cy), long axis at ang degrees, with a quill and two notches."""
    o = (hl * hl - hw * hw) / (2 * hw); R = o + hw
    lx, ly = rot(x, y, cx, cy, ang)
    d = np.maximum(length(lx, ly - o), length(lx, ly + o)) - R
    for t, sgn in [(0.18, 1), (-0.25, -1)]:
        nx = t * hl; ny = sgn * hw * 0.95
        d = sub(d, poly(lx, ly, [(nx - 0.02, ny), (nx + 0.16, ny), (nx + 0.02, ny - sgn * 0.08)]))
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    shaft_in = stroke(x, y, [(cx - ux * hl * 0.85, cy - uy * hl * 0.85), (cx + ux * hl * 0.8, cy + uy * hl * 0.8)], 0.022, 0.008)
    return [P(stroke(x, y, [(cx - ux * (hl + 0.14), cy - uy * (hl + 0.14)), (cx - ux * hl * 0.6, cy - uy * hl * 0.6)], 0.045), qp or p, gloss=False),
            P(d, p), L(shaft_in, (p["out"] * 0.6 + p["bot"] * 0.4))]

def disc(x, y, p):
    return P(circle(x, y, 0, 0, 0.86), p)

def constellation(x, y, pts, links, color=(255, 246, 200), r=0.05, w=0.016, alpha=1.0):
    """Day 7 game motif: star dots joined by thin lines, the Constellation look on an icon's face."""
    parts = [F(stroke(x, y, [pts[a], pts[b]], w), color, alpha * 0.85) for a, b in links]
    for i, (px_, py_) in enumerate(pts):
        parts.append(F(circle(x, y, px_, py_, r * (1.25 if i == 0 else 1.0)), color, alpha))
    return parts


# ---------------------------------------------------------------- icons
def i_stardust(x, y):
    moon = sub(circle(x, y, -0.16, 0.06, 0.7), circle(x, y, 0.16, -0.14, 0.56))
    return [P(moon, GOLD), star5(x, y, 0.38, -0.06, 0.42, CYAN, 0.5), S(x, y, 0.3, -0.12, 0.1), S(x, y, -0.5, -0.36, 0.11)]

def i_wingpower(x, y):
    arrow = [(0, -0.44), (0.32, -0.06), (0.14, -0.06), (0.14, 0.36), (-0.14, 0.36), (-0.14, -0.06), (-0.32, -0.06)]
    return wing_parts(x, y, 0.16, 0.22, -1, GOLD, 10) + [P(poly(x, y, xform(arrow, 0.5, 0.42, 1.05), 0.045), GOLD)]

def i_overdrive(x, y):
    bolt = [(-0.04, -0.86), (0.4, -0.86), (0.12, -0.22), (0.44, -0.22), (-0.2, 0.88), (-0.03, 0.1), (-0.36, 0.1)]
    zig1 = [(-0.62, -0.62), (-0.44, -0.46), (-0.62, -0.32), (-0.42, -0.14)]
    zig2 = [(0.62, 0.0), (0.46, 0.18), (0.64, 0.3), (0.42, 0.52)]
    shard = lambda cx, cy, s: poly(x, y, xform([(0, -1), (0.45, 0), (0, 1), (-0.45, 0)], cx, cy, s, 20), 0.01)
    return [G(x, y, 0.05, 0.0, 0.55, (110, 230, 255), 0.55),
            P(stroke(x, y, zig1, 0.045), CYAN, gloss=False, ow=0.06), P(stroke(x, y, zig2, 0.045), CYAN, gloss=False, ow=0.06),
            P(poly(x, y, bolt, 0.05), GOLD),
            P(shard(0.62, -0.62, 0.16), CYAN, ow=0.06, gloss=False), P(shard(-0.6, 0.5, 0.13), CYAN, ow=0.06, gloss=False),
            S(x, y, -0.05, -0.55, 0.11)]

def i_luck(x, y):
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    hx = 16 * np.sin(t) ** 3; hy = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    heart = [(px / 34.0, (py + 1.5) / 34.0) for px, py in zip(hx, hy)]  # ~1 wide, point at +y
    parts = [P(stroke(x, y, bez((0.02, 0.1), (0.16, 0.5), (0.4, 0.86)), 0.075, 0.06), LEAF, gloss=False)]
    leaves = None
    for phi in (135, 45, -135, -45):
        r = math.radians(phi); cx, cy = 0.37 * math.cos(r), 0.37 * math.sin(r)
        h = poly(x, y, xform(heart, cx, cy, 0.72, phi + 90), 0.0)
        leaves = h if leaves is None else np.minimum(leaves, h)
    parts.append(P(leaves, LEAF))
    seam = LEAF["out"] * 0.7 + LEAF["bot"] * 0.3
    for a in (0, 90, 180, 270):
        r = math.radians(a)
        parts.append(L(stroke(x, y, [(0, 0), (0.42 * math.cos(r), 0.42 * math.sin(r))], 0.03, 0.012), seam))
    for phi in (135, 45, -135, -45):
        r = math.radians(phi)
        parts.append(F(stroke(x, y, [(0.1 * math.cos(r), 0.1 * math.sin(r)), (0.5 * math.cos(r), 0.5 * math.sin(r))], 0.022, 0.008), (205, 255, 160), 0.8))
    parts += [star5(x, y, 0.56, -0.56, 0.33, GOLD, 0.5, facet=0.1), S(x, y, -0.45, -0.25, 0.11), S(x, y, -0.2, 0.52, 0.08)]
    return parts

def i_index(x, y):
    cover = [(-0.92, -0.36), (0.0, -0.18), (0.92, -0.36), (0.92, 0.52), (0.0, 0.7), (-0.92, 0.52)]
    left = bez((-0.8, -0.5), (-0.38, -0.66), (-0.02, -0.38)) + bez((-0.02, 0.54), (-0.4, 0.34), (-0.8, 0.42))
    right = [(-px, py) for px, py in left][::-1]
    tan = (196, 150, 98)
    # Day 7: the pages are a star chart (one constellation across the spread), not ruled lines of text
    lines = constellation(x, y, [(-0.56, -0.28), (-0.3, -0.1), (-0.48, 0.2), (-0.18, 0.3), (0.2, 0.0), (0.44, -0.24), (0.52, 0.22)],
                          [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (4, 6)], color=(70, 90, 180), r=0.045, w=0.014)
    return [P(poly(x, y, cover, 0.05), PURPLE, gloss=False), P(poly(x, y, left, 0.02), CREAM), P(poly(x, y, right, 0.02), CREAM),
            L(stroke(x, y, [(0, -0.36), (0, 0.55)], 0.03), CREAM["out"])] + lines + \
           [star5(x, y, 0.56, -0.62, 0.32, GOLD, 0.5, facet=0.1), S(x, y, 0.2, -0.76, 0.1)]

def i_trash(x, y):
    body = [(-0.54, -0.38), (0.54, -0.38), (0.42, 0.78), (-0.42, 0.78)]
    grooves = [L(stroke(x, y, [(gx, -0.2), (gx * 0.8, 0.6)], 0.04), RED["out"] * 0.7 + RED["bot"] * 0.3) for gx in (-0.24, 0.0, 0.24)]
    return [P(stroke(x, y, [(-0.17, -0.56), (-0.17, -0.74), (0.17, -0.74), (0.17, -0.56)], 0.06), RED, gloss=False),
            P(poly(x, y, body, 0.07), RED)] + grooves + [P(box(x, y, 0, -0.48, 0.68, 0.11, 0.08), RED)]

def i_daily(x, y):
    # Day 7: tonight's gift, a night-blue box with a crescent-moon tag and stars (was a plain blue gift)
    night = pal((150, 170, 255), (60, 52, 190), (24, 18, 96))
    moon = sub(circle(x, y, 0.42, 0.44, 0.2), circle(x, y, 0.52, 0.37, 0.16))
    return gift_parts(x, y, night) + constellation(x, y, [(-0.5, 0.1), (-0.32, 0.42), (-0.52, 0.62)], [(0, 1), (1, 2)], r=0.05) + \
           [P(moon, GOLD, ow=0.06), S(x, y, -0.42, -0.12, 0.1)]

def i_gift(x, y):
    # Day 7: a gift sealed with a gold star (was a plain pink gift)
    return gift_parts(x, y, PINK) + [star5(x, y, 0, 0.36, 0.24, GOLD, 0.48, facet=0.1, ow=0.05), S(x, y, 0.42, 0.12, 0.11)]

def i_shop(x, y):
    # Day 7: the game's own shop, a winged star crate (was a stock shopping cart)
    dk = GREEN["out"] * 0.65 + GREEN["bot"] * 0.35
    wings = wing_parts(x, y, -0.62, -0.14, -1, SKY, 30, False) + wing_parts(x, y, 0.62, -0.14, 1, SKY, 30, False)
    return [G(x, y, 0, -0.1, 0.6, (190, 255, 150), 0.45)] + wings + \
           [P(box(x, y, 0, 0.5, 1.0, 0.66, 0.12), GREEN),
            L(stroke(x, y, [(-0.84, 0.02), (0.84, 0.02)], 0.04), dk),
            P(box(x, y, 0, -0.22, 1.1, 0.22, 0.1), GREEN),
            star5(x, y, 0, 0.52, 0.56, GOLD, 0.48, facet=0.12),
            S(x, y, -0.7, 0.86, 0.14), S(x, y, 0.84, -0.7, 0.16)]


def i_pets(x, y):
    # Day 7: a pet's face (a sky fox with a star on its brow) instead of a stock paw print
    head = smin(ellipse(x, y, 0, 0.12, 0.66, 0.54), poly(x, y, [(-0.62, 0.1), (0.62, 0.1), (0.0, 0.78)], 0.1), 0.12)
    ear = lambda sx: poly(x, y, [(sx * 0.2, -0.3), (sx * 0.74, -0.86), (sx * 0.7, -0.16)], 0.06)
    inner = lambda sx: poly(x, y, [(sx * 0.34, -0.32), (sx * 0.66, -0.66), (sx * 0.62, -0.26)], 0.03)
    cheeks = U(ellipse(x, y, -0.3, 0.38, 0.3, 0.2, 20), ellipse(x, y, 0.3, 0.38, 0.3, 0.2, -20), ellipse(x, y, 0, 0.52, 0.18, 0.2))
    eye = lambda sx: ellipse(x, y, sx * 0.27, 0.06, 0.085, 0.12, sx * -12)
    return [P(ear(-1), ORANGE, gloss=False), P(ear(1), ORANGE, gloss=False),
            F(inner(-1), (255, 236, 220)), F(inner(1), (255, 236, 220)),
            P(head, ORANGE),
            F(cheeks, (255, 246, 232)),
            L(U(eye(-1), eye(1)), NAVYLINE),
            F(U(circle(x, y, -0.29, 0.02, 0.03), circle(x, y, 0.25, 0.02, 0.03)), (255, 255, 255)),
            L(ellipse(x, y, 0, 0.66, 0.08, 0.06), NAVYLINE),
            star5(x, y, 0, -0.3, 0.16, CYAN, 0.48, facet=0, ow=0.04),
            S(x, y, 0.64, 0.42, 0.1)]

def i_wings(x, y):
    # Day 7: the player's wings with a star gem between them and a constellation on the feathers (was plain wings)
    return [G(x, y, 0, 0.2, 0.4, (190, 220, 255), 0.5)] + \
           wing_parts(x, y, -0.1, 0.3, -1, SKY, 18, False) + wing_parts(x, y, 0.1, 0.3, 1, SKY, 18, False) + \
           constellation(x, y, [(-0.7, -0.3), (-0.46, -0.02), (-0.66, 0.16)], [(0, 1), (1, 2)], color=(60, 110, 200), r=0.04, w=0.014) + \
           constellation(x, y, [(0.7, -0.3), (0.46, -0.02), (0.66, 0.16)], [(0, 1), (1, 2)], color=(60, 110, 200), r=0.04, w=0.014) + \
           [P(poly(x, y, xform([(0, -1), (0.7, 0), (0, 1), (-0.7, 0)], 0, 0.3, 0.26), 0.02), GEM, facet=(0, 0.3, 2, 0, 0.2), ow=0.06)]

def i_egg(x, y):
    lx, ly = x, y - 0.1
    b = np.where(ly < 0, 0.88, 0.66)
    k = length(lx / 0.64, ly / b); g = length(lx / 0.64 ** 2, ly / b ** 2) + 1e-6
    egg = k * (k - 1) / g
    pts = [(-0.3, -0.42), (0.08, -0.22), (0.32, 0.16), (-0.06, 0.4), (-0.34, 0.12)]
    gl = (214, 150, 40)
    parts = [P(egg, CREAM)]
    for i in range(len(pts) - 1):
        parts.append(L(stroke(x, y, [pts[i], pts[i + 1]], 0.022), gl))
    parts.append(L(stroke(x, y, [pts[1], pts[4]], 0.022), gl))
    for i, (px_, py_) in enumerate(pts):
        parts.append(star5(x, y, px_, py_, 0.13 if i % 2 == 0 else 0.1, GOLD, 0.45, facet=0, ow=0.05))
    parts.append(S(x, y, 0.36, -0.42, 0.1))
    return parts

def i_lock(x, y):
    hole = U(circle(x, y, 0, 0.22, 0.12), poly(x, y, [(-0.05, 0.24), (0.05, 0.24), (0.09, 0.54), (-0.09, 0.54)], 0.02))
    return [P(stroke(x, y, [(-0.38, 0.0)] + arcpts(0, -0.36, 0.38, 180, 360) + [(0.38, 0.0)], 0.11), SILVER),
            P(box(x, y, 0, 0.34, 0.64, 0.48, 0.13), GOLD), L(hole, GOLD["out"] * 0.8)]

def i_paw(x, y):
    # Day 7: the paw alone in green (the green disc behind it is gone)
    return paw_parts(x, y, 0, 0.02, 0.95, GREEN)

def i_close(x, y):
    return [P(smin(box(x, y, 0, 0, 0.82, 0.21, 0.2, 45), box(x, y, 0, 0, 0.82, 0.21, 0.2, -45), 0.05), WHITE)]

def i_timer(x, y):
    face_ow = 0.045
    hands = U(stroke(x, y, [(0, 0.14), (0, -0.24)], 0.05), stroke(x, y, [(0, 0.14), (0.22, 0.26)], 0.05))
    ticks = U(*[stroke(x, y, [(0.4 * math.cos(math.radians(a)), 0.14 + 0.4 * math.sin(math.radians(a))),
                              (0.48 * math.cos(math.radians(a)), 0.14 + 0.48 * math.sin(math.radians(a)))], 0.03) for a in (0, 90, 180, 270)])
    return [P(box(x, y, 0, -0.7, 0.1, 0.12, 0.03), GOLD, gloss=False), P(box(x, y, 0, -0.84, 0.24, 0.09, 0.06), GOLD, gloss=False),
            P(box(x, y, 0.56, -0.5, 0.11, 0.08, 0.03, 45), GOLD, gloss=False),
            P(circle(x, y, 0, 0.14, 0.74), GOLD),
            P(circle(x, y, 0, 0.14, 0.53), pal((255, 255, 255), (220, 232, 250), (122, 60, 8)), ow=face_ow, gloss=False),
            L(ticks, (150, 160, 190)), L(hands, NAVYLINE), L(circle(x, y, 0, 0.14, 0.07), NAVYLINE)]

def i_chevron(x, y):
    return [P(stroke(x, y, [(-0.26, -0.64), (0.32, 0.0), (-0.26, 0.64)], 0.21), WHITE)]

def i_settings(x, y):
    g = circle(x, y, 0, 0, 0.62)
    for k in range(8):
        a = k * 45
        r = math.radians(a)
        g = smin(g, box(x, y, 0.72 * math.cos(r), 0.72 * math.sin(r), 0.16, 0.17, 0.06, a), 0.06)
    return [P(sub(g, circle(x, y, 0, 0, 0.25)), SILVER)]

def i_check(x, y):
    # Day 7: a green tick on its own (no disc behind it)
    return [P(stroke(x, y, [(-0.62, 0.02), (-0.16, 0.5), (0.68, -0.48)], 0.2), GREEN)]

def i_plus(x, y):
    # Day 7: a green plus on its own (no disc behind it)
    return [P(U(box(x, y, 0, 0, 0.78, 0.22, 0.14), box(x, y, 0, 0, 0.22, 0.78, 0.14)), GREEN)]

def i_info(x, y):
    # Day 7: a blue "i" on its own (no disc behind it)
    return [P(U(circle(x, y, 0, -0.56, 0.2), box(x, y, 0, 0.22, 0.2, 0.56, 0.12)), BLUE)]

def i_star(x, y):
    return [star5(x, y, 0, 0.05, 0.92, GOLD, 0.48, facet=0.1), S(x, y, -0.22, -0.18, 0.13)]

def i_pedestal(x, y):
    dk = STONE["out"] * 0.5 + STONE["bot"] * 0.5
    gem = [(-0.32, -0.46), (-0.17, -0.66), (0.17, -0.66), (0.32, -0.46), (0.0, -0.06)]
    return [G(x, y, 0, -0.42, 0.42, (210, 150, 255), 0.7),
            P(box(x, y, 0, 0.66, 0.74, 0.13, 0.06), STONE), P(poly(x, y, [(-0.36, 0.12), (0.36, 0.12), (0.46, 0.56), (-0.46, 0.56)], 0.03), STONE, gloss=False),
            L(stroke(x, y, [(-0.18, 0.18), (-0.18, 0.5)], 0.03), dk), L(stroke(x, y, [(0.18, 0.18), (0.18, 0.5)], 0.03), dk),
            P(box(x, y, 0, 0.06, 0.62, 0.11, 0.06), STONE),
            P(poly(x, y, gem, 0.03), GEM, facet=(0, -0.4, 3, -90, 0.2)),
            S(x, y, -0.5, -0.62, 0.12), S(x, y, 0.52, -0.28, 0.09)]

def i_crown(x, y):
    return crown_parts(x, y, 0, 0.12, 1.0) + [S(x, y, -0.45, -0.1, 0.11)]

def i_potion(x, y):
    glass = smin(circle(x, y, 0, 0.26, 0.6), box(x, y, 0, -0.38, 0.19, 0.3, 0.05), 0.1)
    wave = -0.02 + 0.045 * np.sin(x * 9.0)
    liquid = np.maximum(circle(x, y, 0, 0.26, 0.49), wave - y)
    return [G(x, y, 0, 0.3, 0.5, (130, 255, 120), 0.55),
            P(glass, GLASS, gloss=False),
            P(liquid, POTION, ow=0, gloss=False),
            F(circle(x, y, -0.18, 0.36, 0.07), (230, 255, 200), 0.85), F(circle(x, y, 0.16, 0.18, 0.05), (230, 255, 200), 0.85),
            F(circle(x, y, 0.05, 0.52, 0.04), (230, 255, 200), 0.85),
            F(stroke(x, y, arcpts(0, 0.26, 0.44, 195, 250, 12), 0.04, 0.02), (255, 255, 255), 0.85),
            P(box(x, y, 0, -0.64, 0.26, 0.07, 0.05), GLASS, gloss=False),
            P(box(x, y, 0, -0.8, 0.17, 0.12, 0.05), WOOD, gloss=False),
            S(x, y, 0.42, -0.3, 0.1)]

def i_chest(x, y):
    band = lambda cx: P(box(x, y, cx, 0.4, 0.09, 0.4, 0.02), GOLD, gloss=False)
    lband = lambda cx: P(box(x, y, cx, -0.36, 0.09, 0.2, 0.02, -9), GOLD, gloss=False)
    return [G(x, y, 0.1, -0.12, 0.34, (255, 236, 130), 0.9),
            P(box(x, y, 0, 0.4, 0.82, 0.42, 0.07), WOOD),
            L(stroke(x, y, [(-0.7, 0.4), (0.7, 0.4)], 0.025), WOOD["out"] * 0.7 + WOOD["bot"] * 0.3),
            band(-0.56), band(0.56),
            F(poly(x, y, [(-0.8, 0.0), (0.8, 0.0), (0.8, -0.28), (-0.8, -0.06)]), (255, 246, 180)),
            P(box(x, y, 0, -0.36, 0.84, 0.2, 0.12, -9), WOOD),
            lband(-0.56), lband(0.56),
            P(box(x, y, 0, 0.18, 0.15, 0.17, 0.05), GOLD, gloss=False),
            L(U(circle(x, y, 0, 0.14, 0.045), box(x, y, 0, 0.22, 0.02, 0.06)), GOLD["out"]),
            S(x, y, 0.56, -0.74, 0.12), S(x, y, -0.2, -0.72, 0.08)]

def i_sound(x, y):
    spk = [(-0.76, -0.22), (-0.42, -0.22), (-0.06, -0.6), (-0.06, 0.6), (-0.42, 0.22), (-0.76, 0.22)]
    return [P(poly(x, y, spk, 0.08), BLUE),
            P(stroke(x, y, arcpts(-0.1, 0, 0.4, -42, 42, 16), 0.085), BLUE, gloss=False),
            P(stroke(x, y, arcpts(-0.1, 0, 0.7, -42, 42, 20), 0.085), BLUE, gloss=False)]

def i_music(x, y):
    note = U(ellipse(x, y, -0.44, 0.52, 0.25, 0.19, -22), ellipse(x, y, 0.36, 0.38, 0.25, 0.19, -22),
             stroke(x, y, [(-0.23, 0.46), (-0.23, -0.44)], 0.07), stroke(x, y, [(0.57, 0.32), (0.57, -0.62)], 0.07),
             poly(x, y, [(-0.3, -0.38), (0.64, -0.6), (0.64, -0.36), (-0.3, -0.14)], 0.05))
    return [P(note, PURPLE), S(x, y, -0.5, -0.4, 0.12)]

def i_skip(x, y):
    tri = lambda ox: poly(x, y, [(ox - 0.36, -0.56), (ox + 0.36, 0.0), (ox - 0.36, 0.56)], 0.08)
    return [P(tri(-0.32), WHITE), P(tri(0.34), WHITE)]

def i_speed(x, y):
    lines = [P(stroke(x, y, [(ax, ay), (ax + 0.34 * ln, ay - 0.34 * ln)], 0.05), SKY, gloss=False, ow=0.06)
             for ax, ay, ln in [(-0.86, -0.02, 0.9), (-0.66, 0.34, 1.1), (-0.3, 0.66, 0.9)]]
    return lines + feather_parts(x, y, 0.18, -0.12, -45, 0.72, 0.31, SKY, qp=SKY)

def i_stamina(x, y):
    plus = U(box(x, y, 0.5, 0.5, 0.3, 0.1, 0.07), box(x, y, 0.5, 0.5, 0.1, 0.3, 0.07))
    return [G(x, y, -0.05, -0.1, 0.45, (255, 220, 110), 0.6)] + \
           feather_parts(x, y, -0.06, -0.12, -55, 0.74, 0.31, GOLD) + [P(plus, GREEN), S(x, y, -0.48, -0.5, 0.11)]


ICONS = [  # name, builder, manifest "use" for new entries (None keeps the existing entry's text)
    ("stardust", i_stardust, None), ("wingpower", i_wingpower, None), ("overdrive", i_overdrive, None),
    ("luck", i_luck, None), ("index", i_index, "Pet Index: open book with a star chart across its pages."), ("trash", i_trash, None), ("daily", i_daily, "Daily reward: night-blue gift with a moon tag and stars."),
    ("shop", i_shop, "Shop: winged star crate."), ("pets", i_pets, "Pets: a sky fox face with a star on its brow."), ("wings", i_wings, "Wings: wing pair with a star gem and constellations on the feathers."), ("egg", i_egg, None),
    ("lock", i_lock, None), ("paw", i_paw, "Equipped pets counter: green paw on its own."), ("close", i_close, None), ("timer", i_timer, None),
    ("gift", i_gift, "Gift: pink gift sealed with a gold star."),
    ("chevron", i_chevron, "Pager arrow: white chevron pointing right, navy outline. Flip it (rotate 180) for left."),
    ("settings", i_settings, "Settings button: silver-blue gear."),
    ("check", i_check, "Confirm / claimed / owned: green tick on its own."),
    ("plus", i_plus, "Add / buy more / expand slots: green plus on its own."),
    ("star", i_star, "Gold five-point star: ratings, rarity stars, favourites."),
    ("pedestal", i_pedestal, "Pet pedestals on a player's plot: stone pedestal with a glowing gem."),
    ("crown", i_crown, "VIP pass and VIP perks: gold crown with gems."),
    ("potion", i_potion, "Boosts / potions: round flask with glowing green liquid and a cork."),
    ("chest", i_chest, "Timed chests: wooden chest with gold bands, lid open with glow."),
    ("sound", i_sound, "Sound effects toggle: blue speaker with sound waves."),
    ("music", i_music, "Music toggle: purple beamed music note."),
    ("info", i_info, "Info / help button: blue i on its own."),
    ("skip", i_skip, "Skip a cutscene: two white right-pointing triangles, navy outline."),
    ("speed", i_speed, "Flight speed stat: light-blue feather with three speed lines."),
    ("stamina", i_stamina, "Flight stamina stat: glowing gold feather with a green plus."),
]


# ---------------------------------------------------------------- renderer
def aa(d):
    return np.clip(0.5 - d / PX, 0, 1)

def over(canvas, rgb, a):
    a = a[..., None]
    canvas[..., :3] = rgb * a + canvas[..., :3] * (1 - a)
    canvas[..., 3:] = a + canvas[..., 3:] * (1 - a)

def shade(part):
    d, p = part["d"], part["pal"]
    a = aa(d)
    rows = np.where(a.max(1) > 0.5)[0]
    y0, y1 = (GY[rows[0], 0], GY[rows[-1], 0]) if len(rows) else (-1, 1)
    v = np.clip((GY - y0) / max(y1 - y0, 1e-3), 0, 1)[..., None]
    base = p["top"] * (1 - v) + p["bot"] * v
    gy, gx = np.gradient(d, PX)
    gn = np.sqrt(gx * gx + gy * gy) + 1e-6; gx, gy = gx / gn, gy / gn
    inside = np.clip(-d, 0, None)
    maxin = float(inside.max())
    R = min(0.11, 0.8 * maxin + 1e-4)
    t = np.clip(inside / R, 0, 1)
    sl = 1.5 * (1 - t) ** 1.6
    nx, ny, nz = gx * sl, gy * sl, np.ones_like(sl)
    nn = np.sqrt(nx * nx + ny * ny + 1); nx, ny, nz = nx / nn, ny / nn, nz / nn
    sh = (nx * L3[0] + ny * L3[1] + nz * L3[2]) / L3[2]
    if part["facet"]:
        fx, fy, n, r0, amp = part["facet"]
        fx, fy = (fx - XF[0]) * XF[2], (fy - XF[1]) * XF[2] + YSHIFT
        ang = (np.degrees(np.arctan2(GY - fy, GX - fx)) - r0) % 360
        sh = sh + np.where(np.floor(ang / (180.0 / n)) % 2 == 0, amp, -amp) * np.clip(t * 1.5, 0, 1)
    sh = sh[..., None]
    col = np.where(sh > 1, base + (p["light"] - base) * np.clip((sh - 1) * 1.1, 0, 1),
                   base + (p["dark"] - base) * np.clip((1 - sh) * 0.85, 0, 1))
    spec = np.clip(nx * H3[0] + ny * H3[1] + nz * H3[2], 0, 1) ** 36 * 0.8 * (t < 1)
    lit = np.clip(-(gx * L2[0] + gy * L2[1]), 0, 1)
    band = np.clip((inside - 0.012) / PX, 0, 1) * np.clip((0.036 - inside) / PX, 0, 1)
    rim = band * lit ** 1.5 * 0.7
    hl = 0
    if part["gloss"] and maxin > 0.05:
        om = min(0.1, maxin * 0.6)
        ox, oy = int(round(0.55 * om / PX)), int(round(0.8 * om / PX))
        ds = np.roll(np.roll(d, oy, 0), ox, 1)  # the shape moved down-right
        hl = np.clip((inside - om * 0.32) / PX, 0, 1) * np.clip((ds - om * 0.05) / PX, 0, 1)
        hl = hl * np.clip(1 - v[..., 0] * 1.3, 0, 1) * 0.85
    w = np.clip(spec + rim + hl, 0, 1)[..., None]
    col = col + (1 - col) * w
    return np.clip(col, 0, 1), a

def draw(canvas, part):
    k = part["kind"]
    d = part["d"]
    if k == "glow":
        win = np.clip((0.97 - np.abs(GX)) / 0.15, 0, 1) * np.clip((0.97 - np.abs(GY)) / 0.15, 0, 1)
        a = part["alpha"] * np.exp(-(np.maximum(d, 0) / part["sig"]) ** 2) * win * win * (3 - 2 * win)
        over(canvas, part["color"], a.astype(np.float32)); return
    if k == "spark":
        g = 0.55 * np.exp(-(np.maximum(d + 0.02, 0) / 0.05) ** 2)
        over(canvas, part["color"], g.astype(np.float32))
        over(canvas, part["color"], aa(d)); return
    if k in ("line", "flat"):
        over(canvas, part["color"], aa(d) * part["alpha"]); return
    if part["ow"] > 0:
        oc = part.get("pal_out", part["pal"])["out"]
        over(canvas, oc, aa(d - part["ow"]))
    col, a = shade(part)
    over(canvas, col, a * part["alpha"])

XF = (0.0, 0.0, 1.0)

def render_icon(fn):
    global XF
    Z = 1.8  # measure on a zoomed-out grid so art drawn past -1..1 is still seen
    parts = fn(GX * Z, GY * Z)
    ext = None
    for p in parts:
        if p["kind"] == "glow":
            continue
        e = p["d"] - p["ow"]
        ext = e if ext is None else np.minimum(ext, e)
    m = ext < 0
    xs = GX[0][m.any(0)] * Z; ys = GY[:, 0][m.any(1)] * Z
    cx, cy = (xs[0] + xs[-1]) / 2, (ys[0] + ys[-1]) / 2
    E = max(xs[-1] - xs[0], ys[-1] - ys[0]) / 2
    s = (FIT - T_OUT) / (E - T_OUT)
    XF = (cx, cy, s)
    parts = fn(cx + GX / s, cy + (GY - YSHIFT) / s)
    canvas = np.zeros((N, N, 4), np.float32)
    for p in parts:
        p["d"] = (p["d"] * s).astype(np.float32)
        p["sig"] = p["sig"] * s
        draw(canvas, p)
    # soft drop shadow under everything
    a = Image.fromarray((canvas[..., 3] * 255).astype(np.uint8))
    sh = np.asarray(a.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    sh = np.roll(sh, int(0.035 / PX), 0) * 0.42
    out = np.zeros_like(canvas); out[..., 3] = sh; out[..., :3] = np.array((8, 10, 28), np.float32) / 255 * sh[..., None]
    canvas[..., :3] = canvas[..., :3] + out[..., :3] * (1 - canvas[..., 3:])
    canvas[..., 3] = canvas[..., 3] + sh * (1 - canvas[..., 3])
    rgb = np.where(canvas[..., 3:] > 1e-4, canvas[..., :3] / np.maximum(canvas[..., 3:], 1e-4), 0)
    img = Image.fromarray((np.dstack([rgb, canvas[..., 3:]]) * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")
    return img.resize((256, 256), Image.LANCZOS)


# ---------------------------------------------------------------- textures
def tex_shadow():
    S2 = 1024; c = (np.arange(S2) + 0.5) / 4
    x, y = np.meshgrid(c, c)
    d = box(x, y, 128, 128, 84, 84, 28)  # rect 44..212, radius 28 (px of the 256 tile)
    a = np.clip(0.5 - d / 0.25, 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 * 13)).resize((256, 256), Image.LANCZOS)
    al = np.asarray(img, np.float32) / 255 * 0.55
    return Image.fromarray(np.dstack([np.zeros((256, 256, 3)), al[..., None]]).__mul__(255).astype(np.uint8), "RGBA")

def tex_innershade():
    S2 = 1024; c = (np.arange(S2) + 0.5) / 4
    x, y = np.meshgrid(c, c)
    d = box(x, y, 128, 128, 128, 128, 28)
    inside = np.clip(-d, 0, None)
    f = (1 - np.clip(inside / 52, 0, 1)) ** 2.4 * 0.5
    fb = (1 - np.clip((256 - y) / 60, 0, 1)) ** 2 * 0.28
    a = np.clip(f + fb, 0, 1) * np.clip(0.5 - d / 0.25, 0, 1)
    img = Image.fromarray(np.dstack([np.full((S2, S2, 3), 255), a[..., None] * 255]).astype(np.uint8), "RGBA")
    return img.resize((256, 256), Image.LANCZOS)

def tex_rays():
    S2 = 1024; c = (np.arange(S2) + 0.5) / S2 * 2 - 1
    x, y = np.meshgrid(c, c)
    th = np.arctan2(y, x); r = np.sqrt(x * x + y * y)
    ray = (0.5 + 0.5 * np.cos(16 * th)) ** 1.6
    fade = np.clip(1 - r, 0, 1) ** 1.3 * np.clip(r / 0.06, 0, 1) ** 0.5
    a = np.clip(ray * fade * 1.15, 0, 1)
    img = Image.fromarray(np.dstack([np.full((S2, S2, 3), 255), a[..., None] * 255]).astype(np.uint8), "RGBA")
    return img.resize((512, 512), Image.LANCZOS)

def wrapd(v):
    return (v + 0.5) % 1.0 - 0.5

def tex_stars():
    S2 = 1024; c = (np.arange(S2) + 0.5) / S2
    x, y = np.meshgrid(c, c)
    rng = np.random.default_rng(7)
    a = np.zeros((S2, S2), np.float32)
    stars = rng.random((9, 2)); dots = rng.random((26, 2))
    for i, (sx, sy) in enumerate(stars):
        R = (0.018 + 0.014 * rng.random())
        dx, dy = wrapd(x - sx), wrapd(y - sy)
        ad, bd = np.abs(dx), np.abs(dy)
        shape = np.sqrt(ad) + np.sqrt(bd) - math.sqrt(R)  # astroid four-point star
        a = np.maximum(a, np.clip(-shape / 0.012, 0, 1))
        a = np.maximum(a, 0.35 * np.exp(-(dx * dx + dy * dy) / (R * 0.5) ** 2))
    for sx, sy in dots:
        dx, dy = wrapd(x - sx), wrapd(y - sy)
        rr = 0.003 + 0.004 * rng.random()
        a = np.maximum(a, np.clip((rr - np.sqrt(dx * dx + dy * dy)) / 0.002 + 0.5, 0, 1) * (0.5 + 0.5 * rng.random()))
    # faint constellation links between close star pairs (wrap-safe, segments shorter than half a tile)
    for i in range(len(stars)):
        for j in range(i + 1, len(stars)):
            vx, vy = wrapd(stars[j][0] - stars[i][0]), wrapd(stars[j][1] - stars[i][1])
            if 0.12 < math.hypot(vx, vy) < 0.3:
                px_, py_ = wrapd(x - stars[i][0]), wrapd(y - stars[i][1])
                h = np.clip((px_ * vx + py_ * vy) / (vx * vx + vy * vy), 0.12, 0.88)
                dd = np.sqrt((px_ - vx * h) ** 2 + (py_ - vy * h) ** 2)
                a = np.maximum(a, np.clip((0.0016 - dd) / 0.0012 + 0.5, 0, 1) * 0.35)
    img = Image.fromarray(np.dstack([np.full((S2, S2, 3), 255), a[..., None] * 255]).astype(np.uint8), "RGBA")
    return img.resize((256, 256), Image.BOX)  # BOX keeps the tile periodic (4x4 blocks never straddle the seam)

def tex_dots():
    S2 = 512; c = (np.arange(S2) + 0.5) / S2
    x, y = np.meshgrid(c, c)
    a = np.zeros((S2, S2), np.float32)
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                continue
            dx, dy = wrapd(x - i / 8), wrapd(y - j / 8)
            r = np.sqrt(dx * dx + dy * dy)
            a = np.maximum(a, np.clip(1 - r / 0.03, 0, 1) ** 1.5)
    img = Image.fromarray(np.dstack([np.full((S2, S2, 3), 255), a[..., None] * 255]).astype(np.uint8), "RGBA")
    return img.resize((128, 128), Image.BOX)

TEXTURES = [
    ("ui_shadow", tex_shadow, "9-slice drop shadow of a rounded rectangle (black, alpha 0.55 core). ScaleType Slice, "
     "SliceCenter Rect(96, 96, 160, 160); the card edge sits at 44 px in from the tile edge, so pad the shadow image "
     "out by about 44 px (scaled by SliceScale) around the card."),
    ("ui_innershade", tex_innershade, "9-slice inner shade for recessed cards: white art (set ImageColor3 dark, about 0.3-0.6 "
     "transparency), transparent centre, darker toward the edge and more along the bottom; corner radius 28 px. "
     "ScaleType Slice, SliceCenter Rect(64, 64, 192, 192)."),
    ("ui_rays", tex_rays, "512 x 512 sunburst, 16 soft white rays fading to 0 at the circle edge (rotation-safe); behind "
     "featured cards, turn slowly; tint with ImageColor3."),
    ("ui_stars_tile", tex_stars, "Seamless 256 x 256 tile of small white four-point stars, dots and faint links; ScaleType "
     "Tile, TileSize about 256 px, shown at about 6 % alpha on dark panels."),
    ("ui_dots_tile", tex_dots, "Seamless 128 x 128 tile, soft diagonal dot grid (dots every 32 px on a 45-degree lattice); "
     "ScaleType Tile, TileSize 64-128 px, low alpha on card backgrounds."),
]


# ---------------------------------------------------------------- manifest + QA sheets
def merge_manifest(entries):
    path = os.path.join(UI, "manifest.json")
    man = json.load(open(path, encoding="utf-8"))
    names = {e["name"]: e for e in man}
    for name, use in entries:
        if name in names:
            if use:
                names[name]["use"] = use
        else:
            e = {"file": name + ".png", "name": name, "use": use}
            man.append(e); names[name] = e
    with open(path, "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1)
        f.write("\n")

def sheets(names):
    os.makedirs(QA, exist_ok=True)
    ims = {n: Image.open(os.path.join(UI, "icon_" + n + ".png")).convert("RGBA") for n in names}
    for bgname, bg in (("navy", (20, 26, 58)), ("green", (120, 220, 70))):
        for part, chunk in (("a", names[:16]), ("b", names[16:])):
            if not chunk:
                continue
            cw, ch, cols = 456, 266, 4
            rows = (len(chunk) + cols - 1) // cols
            sh = Image.new("RGBA", (cw * cols, ch * rows), bg + (255,))
            for k, n in enumerate(chunk):
                ox, oy = (k % cols) * cw + 4, (k // cols) * ch + 5
                xx = ox
                for sz in (256, 96, 48, 32):
                    im = ims[n] if sz == 256 else ims[n].resize((sz, sz), Image.LANCZOS)
                    sh.alpha_composite(im, (xx, oy + (256 - sz) // 2)); xx += sz + 6
            sh.save(os.path.join(QA, f"sheet_{bgname}_{part}.png"))
    # small sizes, 1:1 then shown 2x (nearest) so single pixels are visible
    sm = Image.new("RGBA", (len(names) * 52 + 8, 4 * 56), (0, 0, 0, 0))
    for r, (bg, sz) in enumerate([((20, 26, 58), 48), ((20, 26, 58), 32), ((120, 220, 70), 48), ((120, 220, 70), 32)]):
        row = Image.new("RGBA", (sm.width, 56), bg + (255,))
        for k, n in enumerate(names):
            row.alpha_composite(ims[n].resize((sz, sz), Image.LANCZOS), (8 + k * 52, (56 - sz) // 2))
        sm.alpha_composite(row, (0, r * 56))
    half = len(names) // 2 + 1
    for i, (a0, a1) in enumerate(((0, half), (half, len(names)))):
        crop = sm.crop((a0 * 52, 0, a1 * 52 + 8, sm.height))
        crop.resize((crop.width * 2, crop.height * 2), Image.NEAREST).save(os.path.join(QA, f"sheet_small_{i + 1}.png"))
    # beside the owner's references
    refs = [(186, "stardust"), (187, "wingpower"), (188, "overdrive"), (189, "luck"), (190, "index"), (191, "trash"),
            (192, "daily"), (193, "shop")]
    cmp_ = Image.new("RGBA", (8 * 260, 3 * 260), (226, 232, 240, 255))
    navy = Image.new("RGBA", (8 * 260, 260), (20, 26, 58, 255)); cmp_.alpha_composite(navy, (0, 520))
    for k, (rn, n) in enumerate(refs):
        rp = os.path.join(ROOT, "References", "F_UI_Icons_Thumbs", f"REF-{rn}.png")
        if not os.path.exists(rp):   # the references live on the dev PC only (not in the repository)
            continue
        r = Image.open(rp).convert("RGBA")
        r = r.crop((0, 19, 332, 351)).resize((256, 256), Image.LANCZOS)
        cmp_.alpha_composite(r, (k * 260 + 2, 2)); cmp_.alpha_composite(ims[n], (k * 260 + 2, 262)); cmp_.alpha_composite(ims[n], (k * 260 + 2, 522))
    if os.path.isdir(os.path.join(ROOT, "References")):
        cmp_.save(os.path.join(QA, "sheet_vs_refs.png"))
    # texture sheet: each texture on navy, the tiles 2 x 2 to show seams
    tx = Image.new("RGBA", (256 + 256 + 512 + 512 + 256 + 60, 520), (20, 26, 58, 255))
    xx = 10
    for n in ("ui_shadow", "ui_innershade"):
        im = Image.open(os.path.join(UI, n + ".png"))
        card = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        if n == "ui_shadow":
            base = Image.new("RGBA", (256, 256), (200, 210, 230, 255)); base.alpha_composite(im); tx.alpha_composite(base, (xx, 10))
        else:
            base = Image.new("RGBA", (256, 256), (70, 90, 170, 255))
            k = np.asarray(im).copy(); k[..., :3] = 0; base.alpha_composite(Image.fromarray(k)); tx.alpha_composite(base, (xx, 10))
        xx += 266
    tx.alpha_composite(Image.open(os.path.join(UI, "ui_rays.png")), (xx, 4)); xx += 522
    for n, s in (("ui_stars_tile", 256), ("ui_dots_tile", 128)):
        im = Image.open(os.path.join(UI, n + ".png"))
        t = Image.new("RGBA", (2 * s, 2 * s))
        for i in range(2):
            for j in range(2):
                t.alpha_composite(im, (i * s, j * s))
        tx.alpha_composite(t, (xx, 4)); xx += 2 * s + 10
    tx.save(os.path.join(QA, "sheet_textures.png"))


def selfcheck():
    for n in ("ui_stars_tile", "ui_dots_tile"):
        a = np.asarray(Image.open(os.path.join(UI, n + ".png")), np.float32)[..., 3]
        seam = np.abs(a[:, 0] - a[:, -1]).mean() + np.abs(a[0] - a[-1]).mean()
        inner = np.abs(a[:, 1:] - a[:, :-1]).mean(0).max() + np.abs(a[1:] - a[:-1]).mean(1).max()
        assert seam <= inner, (n, seam, inner)
    for n, (c0, c1) in (("ui_shadow", (96, 160)), ("ui_innershade", (64, 192))):
        a = np.asarray(Image.open(os.path.join(UI, n + ".png")), np.float32)[..., 3]
        assert a[c0:c1, c0:c1].std() < 1.0, (n, "centre not flat")
        assert a[c0:c1, :c0].std(0).max() < 1.0 and a[:c0, c0:c1].std(1).max() < 1.0, (n, "edge strips vary along their length")
    for n, _, _ in ICONS:
        a = np.asarray(Image.open(os.path.join(UI, "icon_" + n + ".png")))[..., 3]
        edge = max(a[:6].max(), a[-6:].max(), a[:, :6].max(), a[:, -6:].max())
        assert edge < 40, (n, "art touches the canvas edge", edge)


def main(only):
    if "--manifest" in only:   # only rewrite the manifest "use" texts (textures and icons untouched)
        merge_manifest([("icon_" + n, u) for n, _, u in ICONS])
        return
    entries = []
    for name, fn, use in ICONS:
        if only and name not in only:
            continue
        render_icon(fn).save(os.path.join(UI, "icon_" + name + ".png"))
        entries.append(("icon_" + name, use)); print("icon", name)
    if not only:
        for name, fn, use in TEXTURES:
            fn().save(os.path.join(UI, name + ".png")); entries.append((name, use)); print("tex", name)
        merge_manifest(entries)
        selfcheck()
    sheets([n for n, _, _ in ICONS])


if __name__ == "__main__":
    main(set(sys.argv[1:]))
