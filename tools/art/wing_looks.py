"""The eight looks of the Sky Tree's background wings (owner, 2026-12-21: "I meant it more as if the skill tree upgrades also
upgraded the background wings"): one 1024 px sheet a look, drawn by src/client/UI/SkyTreeWings.luau, whose LOOKS, cells, arm and
maths are read here through the Luau command line, so nothing is kept equal by hand. Same relief as wing_tree.py.

    python tools/art/wing_looks.py [1 .. 8]        (default: all looks)

A sheet: a long and a short flight feather along +x (root at the left, leading edge up), the down over the arm, the arm, two
small bits that drift round the wings, and the Olympian's halo."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from title_font import smooth  # noqa: E402
from wing_tree import GOLD, K, ROOT, UI, over, ramp, shrink  # noqa: E402

LUAU = ROOT.parents[1] / "Vendor" / "luau" / "luau.exe"
STUB = """
local mt = {}
local function new(x, y) return setmetatable({ x or 0, y or 0 }, mt) end
mt.__index = function(t, k)
	if k == "X" then return rawget(t, 1) elseif k == "Y" then return rawget(t, 2) elseif k == "Magnitude" then return math.sqrt(t[1] ^ 2 + t[2] ^ 2) end
	return nil
end
mt.__add = function(a, b) return new(a.X + b.X, a.Y + b.Y) end
mt.__sub = function(a, b) return new(a.X - b.X, a.Y - b.Y) end
mt.__mul = function(a, b) if type(a) == "number" then a, b = b, a end return new(a.X * b, a.Y * b) end
Vector2 = { new = new, zero = new(0, 0) }
Color3 = { fromRGB = function(r, g, b) return { r, g, b } end, new = function(r, g, b) return { r * 255, g * 255, b * 255 } end }
local function json(v)
	if type(v) == "table" then
		local o = {}
		if #v > 0 or next(v) == nil then for i, x in ipairs(v) do o[i] = json(x) end return "[" .. table.concat(o, ",") .. "]" end
		for k, x in pairs(v) do if type(x) ~= "function" then table.insert(o, string.format("%q:%s", tostring(k), json(x))) end end
		return "{" .. table.concat(o, ",") .. "}"
	end
	return if type(v) == "string" then string.format("%q", v) elseif type(v) == "number" then string.format("%.6g", v) else tostring(v)
end
"""


def luau(module, code):
    """run `code` after a UI module (a local of its name) in the Luau command line; what it hands to give(...) comes back"""
    src = (ROOT / "src" / "client" / "UI" / f"{module}.luau").read_text(encoding="utf-8").replace("--!nocheck", "")
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as f:
        f.write(f"{STUB}\nlocal {module} = (function()\n{src}\nend)()\nlocal function give(v) print(json(v)) end\n{code}")
    out = subprocess.run([str(LUAU), f.name], capture_output=True, text=True, encoding="utf-8")
    os.unlink(f.name)
    if out.returncode or not out.stdout.strip():
        raise SystemExit((out.stdout + out.stderr)[:2000])
    return json.loads(out.stdout)


W = luau("SkyTreeWings", "give({ Cells = SkyTreeWings.Cells, Looks = SkyTreeWings.LOOKS, Arm = SkyTreeWings.ARM, Square = SkyTreeWings.SQUARE, Root = SkyTreeWings.ROOT })")
CELL, LOOKS = W["Cells"], W["Looks"]
C = lambda *v: np.array(v, np.float32) / 255
Q = 4  # the arm and its down are worked out this many times bigger
SIDE = CELL["arm"][2] * Q  # px of their square, and
PU = SIDE / W["Square"]["Size"]  # px a unit in it


# ---------------------------------------------------------------------------------------------- relief and colour
def light(height, px=1.0, soft=1.2, at=(-.25, .80, .55)):
    """normals of a height field in the pixels' own unit; how much light and how much shine each point gets"""
    gy, gx = np.gradient(ndimage.gaussian_filter(height, soft))
    n = np.stack([-gx / px, gy / px, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lamp = np.array(at) / np.linalg.norm(at)
    refl = 2 * n[..., 2:] * n - np.array([0, 0, 1])
    shine = np.zeros_like(height)
    for vec, size, edge, power in (((-.30, .78, .54), .92, .06, 1.0), ((.45, .72, .52), .955, .035, .5)):
        vec = np.array(vec) / np.linalg.norm(vec)
        shine = np.maximum(shine, smooth(refl @ vec, size - edge, size + edge) * power)
    return n @ lamp - lamp[2], shine, n


def tone(rgb, lit, dark=.62, bright=.30, shade=None):
    """a colour under light: deeper and richer in the shade (or toward `shade`), toward white in the light (lit = 0 is a flat face)"""
    d, b = np.clip(-lit * dark * 1.8, 0, .85)[..., None], np.clip(lit * bright * 2.2, 0, 1)[..., None]
    deep = rgb ** 1.35 * .62 if shade is None else rgb * C(*shade)
    rgb = rgb * (1 - d) + deep * d
    return rgb + (1 - rgb) * b


def put(rgb, a, col, cover):
    return over(rgb, a, np.broadcast_to(np.asarray(col, np.float32), rgb.shape), np.clip(cover, 0, 1))


FAT = 1.0  # lines are drawn this much thicker (a covert is a feather drawn small)


def rim(mask, px, colour, alpha=1.0, shadow=.34, drop=5):
    """the start of a picture: a soft shadow and an outline `px` wide in the look's own deep colour under a mask"""
    px = px * FAT
    ink = np.clip(px * K - ndimage.distance_transform_edt(~mask) + .5, 0, 1)
    dark = ndimage.gaussian_filter(np.roll(ink, int(drop * K), 0), 5 * K) * shadow
    return np.broadcast_to(C(*colour), mask.shape + (3,)).copy(), np.maximum(ink * alpha, dark)


def inner(mask):
    return ndimage.distance_transform_edt(mask) / K  # sheet px in from the edge


def curve(pts):
    """a smooth line through (t, value) points"""
    t, v = zip(*pts)
    return PchipInterpolator(t, v)


def noise(shape, scale, seed, octaves=4, stretch=(1, 1)):
    """soft cloudy noise, 0 .. 1"""
    rng, out, amp = np.random.default_rng(seed), np.zeros(shape, np.float32), 1.0
    for _ in range(octaves):
        g = rng.random((max(2, int(shape[0] / scale * stretch[0]) + 3), max(2, int(shape[1] / scale * stretch[1]) + 3))).astype(np.float32)
        out += amp * ndimage.zoom(g, (shape[0] / (g.shape[0] - 2), shape[1] / (g.shape[1] - 2)), order=3)[: shape[0], : shape[1]]
        scale, amp = scale / 2, amp * .5
    out -= out.min()
    return out / out.max()


def cracks(shape, n, seed, stretch=1.0):
    """a cracked plate: how far each point is from the nearest crack (px), and its plate's number"""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    h, w = shape
    p = np.stack([rng.random(n) * w / stretch, rng.random(n) * h], -1)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    wob = 9 * K
    xs = xs + wob * (noise(shape, 40 * K, seed + 1) - .5) * 2
    ys = ys + wob * (noise(shape, 40 * K, seed + 2) - .5) * 2
    d, i = cKDTree(p).query(np.stack([xs / stretch, ys], -1).reshape(-1, 2), k=2)
    return ((d[:, 1] - d[:, 0]) / 2).reshape(shape), i[:, 0].reshape(shape)


# ---------------------------------------------------------------------------------------------- a flight feather's space
class Blade:
    """a feather's cell: t along it (0 root, 1 tip), v off its shaft (sheet px, + the trailing side), x and y"""

    def __init__(self, cell, length, arch, drop=0):
        w, h = CELL[cell][2:]
        ys, xs = np.mgrid[0:h * K, 0:w * K].astype(np.float32)
        self.x, self.y = (xs + .5) / K - W["Root"], (ys + .5) / K - h / 2
        self.L = length
        self.t = np.clip(self.x / length, 0, 1)
        self.shaft = arch(self.t) if callable(arch) else arch * 4 * self.t * (1 - self.t)
        self.v = self.y + self.shaft - drop

    def mask(self, lead, trail):
        """lead, trail: the vane's width on each side along t"""
        self.lead, self.trail = lead(self.t), trail(self.t)
        self.reach = np.where(self.v < 0, -self.v / np.maximum(self.lead, .5), self.v / np.maximum(self.trail, .5))
        return (self.v > -self.lead) & (self.v < self.trail) & (self.x > 0) & (self.x < self.L)


def picture(rgb, a):
    return shrink(np.clip(rgb, 0, 1).astype(np.float32), np.clip(a, 0, 1).astype(np.float32))


def rnd(k, seed=0):
    """a steady random number, 0 .. 1, for each whole number of an array"""
    return np.modf(np.abs(np.sin(k * 127.1 + seed * 311.7) * 43758.5453))[0]


def segments(shape, lines, x0, y0):
    """distance (sheet px) of every point to a set of lines (lists of x, y in the feather's space)"""
    from PIL import ImageDraw
    im = Image.new("L", (shape[1], shape[0]))
    d = ImageDraw.Draw(im)
    for pts in lines:
        d.line([((x + x0) * K, (y + y0) * K) for x, y in pts], fill=255, width=2)
    return ndimage.distance_transform_edt(np.asarray(im) == 0) / K


def tongue(b, pts, widths, n=900):
    """a curved tapering strip in a Blade's space: a Bezier through 4 points and its half width along it. Returns how deep
    inside each point is (sheet px, negative outside) and how far along the strip it is"""
    s = np.linspace(0, 1, n)[:, None]
    p = [np.array(q, np.float32) for q in pts]
    c = (1 - s) ** 3 * p[0] + 3 * (1 - s) ** 2 * s * p[1] + 3 * (1 - s) * s * s * p[2] + s ** 3 * p[3]
    h, w = b.t.shape
    seed, where = np.ones((h, w), bool), np.zeros((h, w), np.float32)
    r, q = ((c[:, 1] + h / K / 2) * K).astype(int), ((c[:, 0] + W["Root"]) * K).astype(int)
    ok = (r >= 0) & (r < h) & (q >= 0) & (q < w)
    seed[r[ok], q[ok]], where[r[ok], q[ok]] = False, s[ok, 0]
    d, (iy, ix) = ndimage.distance_transform_edt(seed, return_indices=True)
    along = ndimage.gaussian_filter(where[iy, ix], 2 * K)
    return curve(widths)(along) - d / K, along


# ---------------------------------------------------------------------------------------------- the flight feathers
def plume(cell, L, wide=86, seed=3):
    """1: a fat round plume of down with a soft fringe"""
    b = Blade(cell, L, 8)
    half = curve([(0, .16), (.10, .46), (.30, .86), (.56, 1), (.78, .96), (.92, .74), (1, .0)])
    p = 24.0 * max(1, FAT * .8)
    s = b.x - np.abs(b.v) * .55
    k = np.floor(s / p)
    c = s / p - k - .5
    side = np.where(b.v > 0, 50, 0)
    edge = wide * half(b.t) - (9 + 9 * rnd(k + side, seed)) * smooth(np.abs(c), .10, .5)
    m = (np.abs(b.v) < edge) & (b.x > 0) & (b.x < L)
    m = ndimage.gaussian_filter(m.astype(np.float32), 3.2 * K) > .5
    e = np.clip(np.abs(b.v) / np.maximum(wide * half(b.t), 6), 0, 1.2)
    lock = np.sqrt(np.clip(1 - (2 * c) ** 2, 0, 1)) * smooth(e, .22, .95)
    h = 40 * np.sqrt(np.clip(1 - (np.abs(b.v) / (wide * 1.12)) ** 2, 0, 1)) + 6 * lock + 12 * np.sqrt(1 - (1 - np.clip(inner(m) / 20, 0, 1)) ** 2)
    lit, shine, _ = light(h * K, 1.0, 2.4 * K)
    hair = np.cos(2 * np.pi * (b.x - np.abs(b.v) * .55 + 5 * np.sin(b.v / 21)) / 9) * smooth(np.abs(b.v), 6, 34)
    col = C(178, 208, 252) + (C(255, 255, 255) - C(178, 208, 252)) * smooth(b.t, .02, .42)[..., None]
    col = col + (C(255, 230, 190) - col) * (.75 * np.exp(-((b.t - .24) / .17) ** 2) * np.exp(-(b.v / 44) ** 2))[..., None]
    col = col * (1 - (.30 * smooth(e, .55, 1.05) * smooth(np.abs(2 * c), .5, 1))[..., None] * (1 - C(170, 200, 250)))
    col = tone(col, lit + .012 * hair, .62, .20, (172, 202, 250))
    rgb, a = rim(m, 3.6, (118, 154, 224), .85)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .5 * K))


def vane(b, lead, trail, splits=()):
    m = b.mask(curve(lead), curve(trail))
    for at, deep in splits:  # the trailing vane parts along its barbs
        into = np.clip((b.trail - b.v) / deep, 0, 1.2)
        cx = at * b.L - (b.trail - b.v) * 1.3
        m &= ~((np.abs(b.x - cx) < 9 * np.clip(1 - into, 0, 1) ** .8) & (into < 1) & (b.v > 0))
    return m


def quill(b, w0, w1, end=.96):
    """the shaft: 1 on its middle, 0 off it"""
    w = w0 + (w1 - w0) * b.t
    return np.sqrt(np.clip(1 - (b.v / w) ** 2, 0, 1)) * (1 - smooth(b.t, end - .1, end))


def white(cell, L):
    """2: the classic flight feather, glossy white, blue in its shade"""
    b = Blade(cell, L, .026 * L)
    m = vane(b, [(0, 6), (.08, 12), (.34, 66), (.62, 76), (.84, 60), (.96, 28), (1, 2)], [(0, 6), (.08, 14), (.30, 86), (.58, 104), (.80, 90), (.94, 48), (1, 2)], [(.56, 40), (.74, 34)] if cell == "long" else [(.62, 36)])
    q = quill(b, 8, 3)
    barb = np.cos(2 * np.pi * (b.x - np.abs(b.v) * 1.45) / 25) * smooth(np.abs(b.v), 5, 22) * smooth(b.t, .08, .3) * (1 - smooth(b.t, .90, 1))
    h = 24 * np.sqrt(1 - (1 - np.clip(inner(m) / 30, 0, 1)) ** 2) + 10 * q + 1.5 * barb
    lit, shine, _ = light(h * K, 1.0, 1.0 * K)
    col = C(168, 198, 248) + (C(255, 255, 255) - C(168, 198, 248)) * smooth(b.t, .0, .36)[..., None]
    col = col * (1 - (.15 * smooth(b.v, -4, 50))[..., None] * (1 - C(120, 160, 240)) * 1.6)
    col = tone(col, lit, .62, .25, (172, 200, 250)) * (1 - .08 * (1 - barb[..., None]) * .5 * (1 - C(150, 180, 240)))
    col = col + (1 - col) * np.maximum(shine * .8, q * .5)[..., None]
    rgb, a = rim(m, 5, (78, 106, 188), .95)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


def prism(cell, L):
    """3: a long thin cut blade of pearl that takes its hue in the game"""
    b = Blade(cell, L, lambda t: .060 * L * t ** 2.1, .026 * L)
    m = b.mask(curve([(0, 5), (.10, 14), (.50, 47), (.76, 52), (.92, 30), (1, 0)]), curve([(0, 5), (.10, 18), (.44, 60), (.70, 66), (.88, 40), (1, 0)]))
    outer = b.reach > .56
    seg = np.floor(b.x / L * 5.2 + b.reach * np.where(b.v < 0, .75, .95) + np.where(outer, .4, 0))
    face = np.where(b.v < 0, np.where(outer, 1.0, .96), np.where(outer, .82, .89)) + .09 * (rnd(seg + np.where(b.v < 0, 0, 40) + np.where(outer, 80, 0), 5) - .5)
    face = ndimage.gaussian_filter(face, .5 * K)
    ix = b.x / L * 5.2 + b.reach * np.where(b.v < 0, .75, .95) + np.where(outer, .4, 0)
    edge = np.maximum(np.exp(-((np.abs(np.modf(ix)[0] - .5) - .5) / .020) ** 2) * .5, np.exp(-((b.reach - .56) / .05) ** 2) * .6) * (np.abs(b.v) > 2)
    ridge = quill(b, 4, 2.5, 1.0)
    pearl = np.stack([1 - .07 * np.sin(b.x / 90 + b.v / 40), 1 - .07 * np.sin(b.x / 90 + b.v / 40 + 2.1), 1 - .05 * np.sin(b.x / 90 + b.v / 40 + 4.2)], -1)
    col = np.clip(face[..., None] * pearl, 0, 1)
    col = col + (1 - col) * np.clip(edge + ridge * .9, 0, 1)[..., None]
    glow = np.exp(-inner(m) / 7)
    col = col + (1 - col) * (glow * np.where(b.v < 0, .75, .30))[..., None]
    rgb, a = rim(m, 5, (112, 96, 158), .90)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


def thunder(cell, L):
    """4: a jagged blade of lightning with a glowing vein"""
    b = Blade(cell, L, 0)
    lin = lambda pts: (lambda t: np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
    skew = np.clip((b.x - np.abs(b.v) * .62) / L, 0, 1)
    lead = lin([(0, 7), (.06, 16), (.30, 74), (.302, 42), (.58, 84), (.582, 46), (.80, 50), (1, 0)])(skew)
    trail = lin([(0, 7), (.07, 20), (.20, 86), (.202, 48), (.42, 104), (.422, 56), (.64, 92), (.642, 46), (.82, 48), (1, 0)])(skew)
    m = (b.v > -lead) & (b.v < trail) & (b.x > 0) & (b.x < L)
    m = ndimage.gaussian_filter(m.astype(np.float32), .9 * K) > .5
    d = inner(m)
    lit, shine, n = light(np.minimum(d, 19) * 1.05 * K, 1.0, .7 * K)
    plate = np.floor(b.x / L * 7 + np.where(b.v < 0, -1, 1) * b.v / 60)
    col = np.stack([np.interp(b.t, [0, .35, .72, 1], c) for c in ((.03, .06, .20, .72), (.16, .46, .78, .98), (.66, .98, 1, 1))], -1).astype(np.float32)
    col = col * (.86 + .26 * rnd(plate, 2))[..., None]
    col = tone(np.clip(col, 0, 1), lit, .62, .46)
    pts, x, i = [(4, 0)], 4.0, 0
    while x < L * .93:
        x += (54, 84, 66, 92)[i % 4] * (1 - .25 * x / L)
        pts.append((min(x, L * .96), (-15, 13, -10, 17)[i % 4] * (1 - .6 * x / L)))
        i += 1
    twigs = [[pts[j], (pts[j][0] + 40, pts[j][1] + (-40 if pts[j][1] < 0 else 46) * (1 - .4 * pts[j][0] / L))] for j in range(2, len(pts) - 2)]
    x0, y0 = W["Root"], CELL[cell][3] / 2
    vein, twig = segments(m.shape, [pts], x0, y0), segments(m.shape, twigs, x0, y0)
    core = np.clip(4.2 * (1 - .5 * b.t) - vein + .5, 0, 1) + np.clip(1.9 - twig + .5, 0, 1) * .9
    halo = np.exp(-vein / 13) * .85 + np.exp(-twig / 8) * .5
    col = col + (C(120, 246, 255) - col) * np.clip(halo, 0, .92)[..., None]
    col = col + (1 - col) * np.clip(core, 0, 1)[..., None]
    rgb, a = rim(m, 5, (8, 38, 132), .95)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


def rock(shape, n, seed, heat, stretch=1.0):
    """basalt plates with lava in their seams; heat (0 .. 1) melts the rock into fire"""
    gap, plate = cracks(shape, n, seed, stretch)
    gap = gap / K
    lit, shine, _ = light(np.minimum(gap, 9) * 1.5 * K + 3 * K * noise(shape, 26 * K, seed + 5), 1.0, 1.1 * K)
    stone = tone(C(64, 40, 52) * (.75 + .6 * rnd(plate, seed))[..., None], lit * 1.3, .7, .30)
    wide = 1.6 + 7.5 * heat
    seam = np.exp(-np.clip(gap - wide * .5, 0, None) / (1.2 + 2.6 * heat))
    glow = np.exp(-gap / (6 + 16 * heat)) * (.35 + .65 * heat)
    fire = ramp([(150, 16, 6), (236, 58, 8), (255, 128, 14), (255, 202, 54), (255, 248, 190)], np.clip(.42 * seam + .58 * heat + .10 * noise(shape, 60 * K, seed + 9), 0, 1))
    col = stone + (C(255, 84, 12) - stone) * np.clip(glow, 0, 1)[..., None] * .75
    melt = np.clip(np.maximum(seam, smooth(heat, .55, .95)), 0, 1)[..., None]
    return col * (1 - melt) + fire * melt


def magma(cell, L):
    """5: a flame that curls up, rock at its root and fire at its tips"""
    b = Blade(cell, L, 0)
    k = .86
    d1, s1 = tongue(b, [(0, 4), (.36 * L, 62 * k), (.74 * L, 44 * k), (L, -100 * k)], [(0, 7), (.10, 38 * k), (.30, 72 * k), (.55, 58 * k), (.80, 28 * k), (1, 0)])
    d2, s2 = tongue(b, [(.20 * L, 44 * k), (.38 * L, 98 * k), (.60 * L, 112 * k), (.74 * L, 30 * k)], [(0, 30 * k), (.45, 24 * k), (.8, 11 * k), (1, 0)])
    d3, s3 = tongue(b, [(.22 * L, 6 * k), (.40 * L, -26 * k), (.56 * L, -30 * k), (.62 * L, -112 * k)], [(0, 40 * k), (.45, 26 * k), (.8, 10 * k), (1, 0)])
    d4, s4 = tongue(b, [(.48 * L, 22 * k), (.64 * L, 2 * k), (.76 * L, -8 * k), (.82 * L, -92 * k)], [(0, 30 * k), (.45, 20 * k), (.8, 8 * k), (1, 0)])
    d3, s3 = np.maximum(d3, d4), np.where(d3 > d4, s3, s4)
    dep = np.maximum(d1, np.maximum(d2, d3))
    m = dep > 0
    heat = np.where((d1 >= d2) & (d1 >= d3), smooth(s1, .42, 1.0), np.where(d2 >= d3, smooth(s2, .20, 1), smooth(s3, .20, 1)))
    d = inner(m)
    heat = np.clip(ndimage.gaussian_filter(heat, 6 * K) + .55 * np.exp(-d / 6), 0, 1)
    col = rock(m.shape, int(46 * (L / 900)), 11 if cell == "long" else 23, heat, 1.7)
    lick = np.sin(b.x / 34 + 5 * noise(m.shape, 120 * K, 4)) * .5 + .5
    col = col + (C(255, 240, 150) - col) * (np.exp(-((d - 15) / 9) ** 2) * smooth(heat, .5, .9) * .5 * lick)[..., None]
    rgb, a = rim(m, 5, (128, 16, 4), .95)
    glow = ndimage.gaussian_filter(m.astype(np.float32), 5 * K) * .55 * smooth(CELL[cell][3] / 2 - np.abs(b.y), 1, 9)
    rgb, a = np.where((a > glow)[..., None], rgb, C(255, 96, 16)), np.maximum(a, glow)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


def crystal(cell, L):
    """6: one cut shard, clear and cold"""
    b = Blade(cell, L, 0)
    lead = lambda t: np.interp(t, [0, .16, .74, 1], [0, 78, 88, 0])
    trail = lambda t: np.interp(t, [0, .24, .82, 1], [0, 92, 84, 0])
    m = b.mask(lead, trail)
    u = np.where(b.v < 0, -b.reach, b.reach)  # -1 the leading edge .. 1 the trailing edge
    base, top = np.interp(u, [-1, -.3, .45, 1], [.16, .20, .27, .24]), np.interp(u, [-1, -.3, .45, 1], [.74, .70, .78, .82])
    band = np.where(u < -.30, 0, np.where(u < .45, 1, 2))
    zone = np.where(b.t < base, 0, np.where(b.t < top, 1, 2))
    tones = np.array([[.50, .74, .20], [.84, .52, .28], [1.0, .74, .42]])[zone, band]
    streak = noise(m.shape, 90 * K, 6, 3, (1, .22))
    val = tones + .16 * (streak - .5) + .10 * (b.t - .5)
    lines = np.minimum(np.abs(u + .30), np.abs(u - .45)) * np.maximum(b.lead + b.trail, 1) / 2
    cut = np.minimum(np.abs(b.t - base), np.abs(b.t - top)) * L * .8
    edge = np.maximum(np.exp(-(lines / 2.4) ** 2), np.exp(-(cut / 2.4) ** 2))
    col = ramp([(52, 96, 206), (92, 158, 240), (140, 206, 255), (206, 238, 255), (255, 255, 255)], np.clip(val, 0, 1))
    veins = segments(m.shape, [[(.30 * L, 30), (.42 * L, 4), (.47 * L, -34)], [(.42 * L, 4), (.60 * L, 22)], [(.58 * L, -50), (.66 * L, -8), (.80 * L, 6)]], W["Root"], CELL[cell][3] / 2)
    edge = np.maximum(edge, np.exp(-(veins / 1.6) ** 2) * .6)
    d = inner(m)
    edge = np.maximum(edge, np.exp(-(d / 4.5) ** 2) * np.where(b.v < 0, 1, .55))
    col = col + (1 - col) * np.clip(edge * .95, 0, 1)[..., None]
    col = col + (1 - col) * (np.exp(-(((b.x - .60 * L) / (.26 * L)) ** 2 + ((b.v + 44) / 12) ** 2)) * .8)[..., None]
    rgb, a = rim(m, 4.5, (74, 106, 190), .92)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


def star(x, y, cx, cy, r, thin=.10):
    """a four pointed sparkle"""
    u, v = np.abs(x - cx) / r, np.abs(y - cy) / r
    ray = np.exp(-(v / thin) ** 1.2) * np.clip(1 - u, 0, 1) ** 1.6 + np.exp(-(u / thin) ** 1.2) * np.clip(1 - v, 0, 1) ** 1.6
    return np.clip(ray + np.exp(-((u ** 2 + v ** 2) / .030)), 0, 1)


def galaxy(cell, L):
    """7: a broad feather cut out of the night"""
    b = Blade(cell, L, .026 * L, -6)
    m = vane(b, [(0, 8), (.08, 26), (.34, 80), (.60, 86), (.82, 56), (.94, 24), (1, 0)], [(0, 8), (.08, 34), (.30, 96), (.54, 108), (.78, 84), (.92, 40), (1, 0)], [(.66, 34)])
    n1, n2 = noise(m.shape, 150 * K, 21, 5), noise(m.shape, 90 * K, 34, 5)
    val = np.clip(.10 + .62 * n1 ** 1.5 + .30 * b.t, 0, 1)
    col = ramp([(20, 8, 66), (52, 18, 132), (104, 40, 206), (168, 74, 246), (236, 150, 255)], val)
    col = col + (C(255, 92, 206) - col) * (smooth(n2, .55, .85) * .55)[..., None]
    col = col + (C(70, 150, 255) - col) * (smooth(1 - n2, .62, .9) * .45)[..., None]
    q = quill(b, 7, 2.5)
    d = inner(m)
    lit, shine, _ = light((20 * np.sqrt(1 - (1 - np.clip(d / 24, 0, 1)) ** 2) + 9 * q) * K, 1.0, 1.0 * K)
    col = tone(col, lit, .45, .30)
    col = col + (C(255, 214, 255) - col) * np.clip(np.exp(-(d / 5.5) ** 2) * .85 + q * .55, 0, 1)[..., None]
    rng = np.random.default_rng(8 if cell == "long" else 9)
    dots = np.zeros(m.shape, np.float32)
    h = CELL[cell][3]
    for _ in range(int(120 * L / 700)):
        x, y, r = rng.random() * L, (rng.random() - .5) * h * .9, rng.uniform(.8, 2.3)
        i, j = int((y + h / 2) * K), int((x + W["Root"]) * K)
        e = int(4 * r * K)
        ys, xs = np.mgrid[max(i - e, 0):min(i + e, m.shape[0]), max(j - e, 0):min(j + e, m.shape[1])]
        dots[ys, xs] = np.maximum(dots[ys, xs], np.exp(-((ys - i) ** 2 + (xs - j) ** 2) / (r * K) ** 2) * rng.uniform(.5, 1))
    for x, v, r in ((.34, -34, 30), (.52, 38, 24), (.70, -20, 36), (.86, 22, 20)):
        dots = np.maximum(dots, star(b.x, b.v, x * L, v, r))
    col = col + (1 - col) * np.clip(dots * (d > 5), 0, 1)[..., None]
    rgb, a = rim(m, 5, (26, 8, 84), .96)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


def olympian(cell, L):
    """8: white feathers with a gold shaft, edged and tipped in gold"""
    b = Blade(cell, L, .030 * L)
    m = vane(b, [(0, 7), (.08, 14), (.32, 68), (.58, 78), (.80, 58), (.93, 28), (1, 0)], [(0, 7), (.08, 16), (.28, 88), (.55, 106), (.78, 86), (.92, 44), (1, 0)], [(.58, 38)] if cell == "long" else [])
    q = quill(b, 10, 4, 1.0)
    d = inner(m)
    barb = np.cos(2 * np.pi * (b.x - np.abs(b.v) * 1.45) / 27) * smooth(np.abs(b.v), 7, 26) * smooth(b.t, .08, .3)
    wave = b.t - .10 * np.clip(b.reach, 0, 1) - .10 * (FAT < 1.5) - .030 * np.abs(np.sin(np.clip(b.reach, 0, 1) * np.pi * 2))
    gild = np.maximum(smooth(wave, .690 if FAT < 1.5 else .9, .696 if FAT < 1.5 else .906), np.maximum(smooth(7.5 - d, -.5, .5), (q > .02) * 1.0))  # the tip, the hem and the shaft
    h = 22 * np.sqrt(1 - (1 - np.clip(d / 28, 0, 1)) ** 2) + 12 * q + 1.5 * barb + 5 * ndimage.gaussian_filter(gild, .8 * K)
    lit, shine, _ = light(h * K, 1.0, .9 * K)
    pearl = C(196, 208, 246) + (C(255, 255, 255) - C(196, 208, 246)) * smooth(b.t, 0, .4)[..., None]
    pearl = tone(pearl * (1 - (.14 * smooth(b.v, -4, 50))[..., None] * (1 - C(140, 160, 230)) * 1.4), lit, .70, .22, (170, 184, 244))
    pearl = pearl + (1 - pearl) * (shine * .7)[..., None]
    gold = ramp(GOLD, np.clip(.62 + 1.15 * lit + .10 * np.sin(b.x / 40), 0, 1))
    gold = gold + (1 - gold) * (shine * .85)[..., None]
    col = pearl * (1 - gild[..., None]) + gold * gild[..., None]
    rgb, a = rim(m, 4.5, (122, 66, 6), .92)
    return over(rgb, a, col, ndimage.gaussian_filter(m.astype(np.float32), .4 * K))


FEATHER = [plume, white, prism, thunder, magma, crystal, galaxy, olympian]


# ---------------------------------------------------------------------------------------------- the arm and its down
def bone(q):
    a, B = 1 - q, W["Arm"]
    return tuple(a ** 3 * B[0][k] + 3 * a * a * q * B[1][k] + 3 * a * q * q * B[2][k] + q ** 3 * B[3][k] for k in (0, 1))


def at(p):  # tree units to px of the big square
    return (p[0] - W["Square"]["X"]) * PU, (p[1] - W["Square"]["Y"]) * PU


def fan(look, q):
    """the way the flight feathers point where the arm is at q (radians, up is positive)"""
    g = LOOKS[look]
    f = np.clip((g["Q"][0] - q) / (g["Q"][0] - g["Q"][1]), 0, 1) * (len(g["A"]) - 1)
    return np.radians(np.interp(f, range(len(g["A"])), g["A"]))


def rows(look, paint, spec, tint=None):
    """rows of small feathers along the arm: spec = (units long, how many, units wide, px of the painted feather's length)
    a row, the longest first; tint(q) a colour for each"""
    global FAT
    sheet = Image.new("RGBA", (SIDE, SIDE))
    root, h = W["Root"], CELL["short"][3]
    for units, n, wide, L in spec:
        FAT = L / (units * PU) * Q * .9
        one = Image.fromarray((picture(*paint("short", L)) * 255 + .5).astype("uint8"), "RGBA").crop((0, 0, min(L + 2 * root, CELL["short"][2]), h))
        FAT = 1.0
        for i in range(n):  # from the shoulder to the wrist: each lies on the one under it, as the flight feathers do
            q = .02 + .98 * i / (n - 1)
            long = units * np.interp(q, [0, .18, .70, 1], [.44, .84, 1, .66])
            kx, ky = long * PU / L, wide * PU / 180 * np.interp(q, [0, .2, .8, 1], [.74, 1, 1, .84])
            im = one.resize((max(1, round(one.width * kx)), max(1, round(h * ky))), Image.LANCZOS)
            if tint:
                r = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) * C(*tint(q))).astype("uint8"), "RGB")
                r.putalpha(im.getchannel("A"))
                im = r
            a = fan(look, q)
            x, y = at(bone(q))
            d = im.width / 2 - root * kx
            im = im.convert("RGBa").rotate(np.degrees(a), Image.BICUBIC, expand=True).convert("RGBA")
            px, py = round(x + np.cos(a) * d - im.width / 2), round(y - np.sin(a) * d - im.height / 2)
            layer = Image.new("RGBA", sheet.size)
            layer.paste(im, (px, py))
            sheet.alpha_composite(layer)
    return np.asarray(sheet, np.float32) / 255


class Arm:
    """the square round the arm: how far every point is from a line along it (units) and where along it (0 shoulder, 1 end)"""

    def __init__(self, line=None):
        ys, xs = np.mgrid[0:SIDE, 0:SIDE].astype(np.float32)
        self.x, self.y = (xs + .5) / PU + W["Square"]["X"], (ys + .5) / PU + W["Square"]["Y"]
        self.d, self.q, self.s = self.near(line or [bone(q) for q in np.linspace(0, 1, 400)])

    def near(self, line, reach=None):
        """distance, place and side (+ outward, under the arm) of every point against a line of points (units); `reach`: only
        that far round the line, further off is just far"""
        p = np.array(line, np.float32)
        step = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        s = np.linspace(0, step[-1], max(8, int(step[-1] * PU * 1.5)))
        px = np.stack([np.interp(s, step, p[:, 0]), np.interp(s, step, p[:, 1])], -1)
        c, r = (((px[:, 0] - W["Square"]["X"]) * PU).astype(int).clip(0, SIDE - 1), ((px[:, 1] - W["Square"]["Y"]) * PU).astype(int).clip(0, SIDE - 1))
        g = int((reach or 99) * PU)
        r0, r1, c0, c1 = max(r.min() - g, 0), min(r.max() + g + 1, SIDE), max(c.min() - g, 0), min(c.max() + g + 1, SIDE)
        seed, where = np.ones((r1 - r0, c1 - c0), bool), np.zeros((r1 - r0, c1 - c0), np.int32)
        seed[r - r0, c - c0], where[r - r0, c - c0] = False, np.arange(len(s))
        d, (iy, ix) = ndimage.distance_transform_edt(seed, return_indices=True)
        i = where[iy, ix]
        way = np.gradient(px, axis=0)
        win = (slice(r0, r1), slice(c0, c1))
        side = way[i, 0] * (self.y[win] - px[i, 1]) - way[i, 1] * (self.x[win] - px[i, 0])
        out = [np.full((SIDE, SIDE), v, np.float32) for v in (99, 0, 1)]
        for o, v in zip(out, (ndimage.gaussian_filter(d, 1.5) / PU, ndimage.gaussian_filter(i / len(s), 6 if reach is None else 1.5), np.sign(side))):
            o[win] = v
        return out


def base(mask, px, colour, alpha=.95, shadow=.42):
    """a shadow and an outline (px of the sheet) round a mask in the big square"""
    ink = np.clip(px * Q - ndimage.distance_transform_edt(~mask) + .5, 0, 1)
    dark = ndimage.gaussian_filter(np.roll(ink, 4 * Q, 0), 4 * Q) * shadow
    return np.broadcast_to(C(*colour), mask.shape + (3,)).copy(), np.maximum(ink * alpha, dark)


def lay(rgb, a, col, mask):
    return over(rgb, a, np.clip(col, 0, 1), ndimage.gaussian_filter(mask.astype(np.float32), .5 * Q))


def metal(height, stops, sheen=.85, flat=.56):
    """height in units"""
    lit, shine, n = light(height * PU, 1.0, 1.2 * Q)
    col = ramp(stops, np.clip(flat + 1.05 * lit + .06 * n[..., 1], 0, 1))
    return col + (1 - col) * (shine * sheen)[..., None]


def tube(d, r):
    return np.sqrt(np.clip(r * r - d * d, 0, None))


def studs(A, h, spots, rise=.9):
    """round studs on a height field: (x, y, radius)"""
    for x, y, r in spots:
        dd = np.hypot(A.x - x, A.y - y)
        h = np.where(dd < r * 1.25, np.maximum(h - .06 * np.exp(-((dd - r * 1.1) / .04) ** 2), 0), h)
        h = np.maximum(h, (h.max() * rise + tube(dd, r)) * (dd < r))
    return h


SILVER = [(58, 66, 104), (112, 124, 164), (176, 188, 216), (226, 234, 250), (255, 255, 255)]
OPAL = [(150, 96, 206), (206, 146, 238), (246, 196, 246), (255, 230, 250), (255, 255, 255)]
STORM = [(4, 14, 84), (10, 44, 172), (22, 96, 240), (84, 186, 255), (214, 250, 255)]


def arm_down(A):
    """1: no arm shows, only a roll of soft puffs"""
    return rows(0, plume, [(1.9, 8, 1.7, 300)])


def arm_gold(A):
    """2: a gold tube that tapers to the wrist, a raised strap along it and round studs"""
    r = np.interp(A.q, [0, .10, .5, .9, 1], [.50, .56, .50, .36, .30])
    h = tube(A.d, r) + .05 * smooth(r * .56 - A.d, -.02, .02) - .05 * np.exp(-((A.d - r * .74) / .03) ** 2)
    h = studs(A, h, [(*bone(q), rr) for q, rr in zip(np.linspace(.05, .97, 8), np.linspace(.27, .19, 8))])
    rgb, a = base(A.d < r, 2.6, (104, 54, 6))
    return lay(rgb, a, metal(h, GOLD), A.d < r)


def arm_pearl(A):
    """3: a smooth ribbon of opal, pointed at both ends"""
    r = np.interp(A.q, [0, .16, .5, .84, 1], [.10, .50, .56, .40, .04])
    h = np.minimum(r - A.d, .30) * .9 + .10 * np.exp(-(A.d / .06) ** 2)
    col = metal(h, OPAL, .7, .62)
    col = col * np.stack([1 - .10 * np.sin(A.q * 16), 1 - .10 * np.sin(A.q * 16 + 2.1), 1 - .04 * np.sin(A.q * 16 + 4.2)], -1)
    rgb, a = base(A.d < r, 2.4, (112, 74, 168))
    return lay(rgb, a, col, A.d < r)


def arm_storm(A):
    """4: a bolt: the bone breaks left and right on its way up, with a barb at every break"""
    P = [(1.0, .5), (.35, -1.6), (1.35, -2.4), (.45, -4.7), (1.75, -5.2), (1.55, -7.3), (3.2, -6.95), (7.0, -9.6)]
    w = [.10, .50, .62, .66, .66, .58, .50, .02]
    d, q, s = A.near(P)
    seg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))])
    r = np.interp(q * seg[-1], seg, w)
    m = d < r
    for (x, y), (u, v), n in ((P[1], (-.70, -.45), .42), (P[2], (1.0, .75), .46), (P[3], (-.72, -.62), .44), (P[4], (1.05, .85), .46), (P[5], (-.75, -1.0), .42)):
        dd, qq, _ = A.near([(x, y), (x + u, y + v)], .8)
        m |= dd < n * (1 - qq)
    m = ndimage.gaussian_filter(m.astype(np.float32), .8 * Q) > .5
    e = ndimage.distance_transform_edt(m) / PU
    lit, shine, _ = light(np.minimum(e, .26) * 1.1 * PU, 1.0, .8 * Q)
    col = tone(np.stack([np.interp(A.q, [0, 1], c) for c in ((.05, .10), (.22, .46), (.80, 1))], -1).astype(np.float32), lit, .70, .55)
    core = np.clip(1 - np.abs(d) / .07, 0, 1) * (1 - smooth(q, .86, .97)) * smooth(q, .02, .08)
    col = col + (C(120, 244, 255) - col) * np.clip(np.exp(-d / .20) * .85 * m, 0, 1)[..., None]
    col = col + (1 - col) * smooth(core, .1, .5)[..., None]
    rgb, a = base(m, 2.6, (6, 22, 104))
    return lay(rgb, a, col, m)


def arm_rock(A):
    """5: a limb of basalt with lava in its seams and horns at its joints"""
    r = np.interp(A.q, [0, .10, .45, .85, 1], [.34, .62, .60, .46, .12]) * (1 + .16 * np.sin(A.q * 41) * np.sin(A.q * 17))
    m = A.d < r
    for q, u, v, n in ((.30, -1.0, -.75, .40), (.56, -1.05, -1.1, .42), (.80, -.35, -1.5, .40), (1.0, 1.5, -.95, .36)):
        x, y = bone(q)
        dd, qq, _ = A.near([(x - u * .2, y - v * .2), (x + u * .6, y + v * .45), (x + u, y + v * 1.15)], .8)
        m |= dd < n * (1 - qq) ** .8
    e = ndimage.distance_transform_edt(m) / PU
    col = rock((SIDE, SIDE), 700, 31, .16 * smooth(e, .5, .1))
    lit, shine, _ = light(np.sqrt(np.clip(1 - (1 - np.clip(e / .5, 0, 1)) ** 2, 0, 1)) * .5 * PU, 1.0, 1.4 * Q)
    col = tone(np.clip(col * 1.1, 0, 1), lit, .55, .22)
    col = col + (C(255, 120, 20) - col) * (np.exp(-e / .05) * .8)[..., None]
    rgb, a = base(m, 2.6, (110, 14, 4))
    return lay(rgb, a, col, m)


def arm_silver(A):
    """6: an angular blade of silver, a horn at its wrist"""
    P = [(1.25, .9), (.55, -2.2), (.85, -5.0), (2.5, -7.4), (6.2, -9.9)]
    d, q, s = A.near(P)
    seg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))])
    r = np.interp(q * seg[-1], seg, [.03, .60, .78, .62, .02])
    m = d < r * np.where(s > 0, .80, 1.15)
    m = ndimage.gaussian_filter(m.astype(np.float32), .8 * Q) > .5
    e = np.clip(1 - d / np.maximum(r * np.where(s > 0, .80, 1.15), .02), 0, 1)
    val = np.where(s > 0, .34, .80) + .16 * (1 - e) * np.where(s > 0, -1, 1) + .10 * np.sin(q * 9)
    val = val + .45 * np.exp(-(d / .045) ** 2) + .30 * np.exp(-(ndimage.distance_transform_edt(m) / PU / .05) ** 2) * (s < 0)
    rgb, a = base(m, 2.4, (52, 62, 118))
    return lay(rgb, a, ramp(SILVER, np.clip(val, 0, 1)), m)


def curl(x, y, turn, size, way=1, n=70):
    """a scroll: a line that winds up into a small spiral, starting at (x, y) toward `turn` (radians, up positive)"""
    pts, a = [(x, y)], turn
    for i in range(n):
        f = i / n
        a += way * (.02 + .16 * f ** 1.5) * 1.35
        l = size * .075 * (1 - .72 * f)
        pts.append((pts[-1][0] + np.cos(a) * l, pts[-1][1] - np.sin(a) * l))
    return pts


def arm_scroll(A):
    """7: gold filigree: a slim tube that throws scrolls to both sides, violet stones at its joints"""
    r = np.interp(A.q, [0, .12, .5, .9, 1], [.16, .36, .34, .26, .10])
    dep = r - A.d
    for q, turn, size, way in ((.44, 150, 1.0, -1), (.62, 142, 1.5, -1), (.84, 118, 1.7, -1), (.24, -40, 1.5, 1), (.50, -18, 1.7, 1), (.74, 4, 1.7, 1), (1.0, 40, 1.7, -1), (.02, -80, 1.1, 1)):
        dd, qq, _ = A.near(curl(*bone(q), np.radians(turn), size, way), .6)
        dep = np.maximum(dep, (.20 - .10 * qq) - dd)
        dep = np.maximum(dep, .17 * smooth(qq, .97, .99) - dd * smooth(qq, .97, .99))
    m = dep > 0
    e = ndimage.distance_transform_edt(m) / PU
    h = np.sqrt(np.clip(.30 ** 2 - (.30 - np.clip(e, 0, .30)) ** 2, 0, None))
    rgb, a = base(m, 2.4, (96, 44, 8))
    rgb, a = lay(rgb, a, metal(h, GOLD), m)
    for q, rr in ((.08, .30), (.40, .34), (.72, .30), (.97, .26)):
        x, y = bone(q)
        dd = np.hypot(A.x - x, A.y - y)
        rgb, a = lay(rgb, a, metal(tube(dd, rr * 1.45), GOLD), dd < rr * 1.45)
        gem = np.clip(.42 - .8 * (A.y - y) / rr * .5 + .5 * np.exp(-((A.y - y - rr * .55) ** 2 + (A.x - x) ** 2) / (rr * .5) ** 2), 0, 1)
        gem = gem + smooth(1 - np.hypot((A.x - x) / rr / .5, (A.y - y + rr * .45) / rr / .26), 0, .3) * .7
        rgb, a = lay(rgb, a, ramp([(44, 8, 116), (98, 36, 206), (156, 84, 250), (222, 170, 255), (255, 240, 255)], np.clip(gem, 0, 1)), dd < rr)
    return rgb, a


def arm_laurel(A):
    """8: the gold arm again, heavier, wreathed in laurel, pearls along it"""
    r = np.interp(A.q, [0, .10, .5, .9, 1], [.40, .56, .52, .42, .22])
    rgb, a = np.zeros((SIDE, SIDE, 3), np.float32), np.zeros((SIDE, SIDE), np.float32)
    leaves = []
    for i in range(9):
        q = .02 + .93 * i / 8
        x, y = bone(q)
        x2, y2 = bone(min(q + .02, 1)) if q < .98 else (x + .02, y - .006)
        way = np.arctan2(y2 - y, x2 - x)
        for side in (-1, 1):
            an = way + side * np.radians(58)
            l = 1.95 - .45 * q
            leaves.append([(x + np.cos(an - side * .42 * f) * l * f, y + np.sin(an - side * .42 * f) * l * f) for f in np.linspace(0, 1, 20)])
    for line in leaves:
        dd, qq, s = A.near(line, .8)
        w = .40 * np.sin(np.pi * np.clip(qq, 0, 1) ** .85) ** .75
        m = (dd < w) & (qq < .995)
        c2, a2 = base(m, 2.0, (104, 50, 4), .95, .30)
        rgb, a = over(rgb, a, c2, a2)
        rgb, a = lay(rgb, a, metal(np.sqrt(np.clip(w - dd, 0, None)) * .36 - .10 * np.exp(-(dd / .035) ** 2), GOLD, .8, .60) * np.where(s > 0, .86, 1.0)[..., None], m)
    h = tube(A.d, r) + .06 * smooth(r * .56 - A.d, -.02, .02) - .05 * np.exp(-((A.d - r * .74) / .03) ** 2)
    c2, a2 = base(A.d < r, 2.6, (104, 50, 4))
    rgb, a = over(rgb, a, c2, a2)
    rgb, a = lay(rgb, a, metal(h, GOLD), A.d < r)
    for q in np.linspace(.06, .97, 7):
        x, y = bone(q)
        rr = .30 - .06 * q
        dd = np.hypot(A.x - x, A.y - y)
        rgb, a = lay(rgb, a, metal(-tube(dd, rr * 1.3), GOLD, .4, .40), dd < rr * 1.25)
        v = np.clip(.82 - .45 * (A.y - y) / rr - .35 * (dd / rr) ** 3 + .35 * np.exp(-((A.y - y - rr * .6) ** 2 + (A.x - x) ** 2) / (rr * .45) ** 2), 0, 1)
        v = v + smooth(1 - np.hypot((A.x - x + rr * .25) / rr / .34, (A.y - y + rr * .40) / rr / .24), 0, .4)
        rgb, a = lay(rgb, a, ramp([(150, 150, 214), (206, 210, 246), (242, 242, 255), (255, 255, 255)], np.clip(v, 0, 1)), dd < rr)
    return rgb, a


def hue(q):
    """the prism's hue at a place of the fan (0 the shoulder, 1 the wrist): SkyTreeWings tints its flight feathers the same way"""
    import colorsys
    return tuple(255 * v for v in colorsys.hsv_to_rgb((.80 + .97 * (1 - q) * .82) % 1.0, .38, 1.0))


DOWN = [
    lambda: rows(0, plume, [(4.4, 7, 2.5, 330), (3.0, 7, 2.2, 300)]),
    lambda: rows(1, white, [(5.4, 13, 1.75, 460), (4.1, 13, 1.6, 400), (2.8, 13, 1.4, 340)]),
    lambda: rows(2, prism, [(5.8, 10, 1.7, 460), (3.9, 10, 1.55, 380)], hue),
    lambda: rows(3, thunder, [(5.2, 7, 2.2, 440), (3.4, 7, 1.9, 360)]),
    lambda: rows(4, magma, [(5.2, 9, 2.2, 440), (3.7, 9, 2.0, 360)]),
    lambda: rows(5, crystal, [(2.7, 8, 1.25, 340)]),
    lambda: rows(6, galaxy, [(5.4, 8, 2.6, 420), (3.7, 8, 2.2, 360)]),
    lambda: rows(7, olympian, [(5.6, 12, 1.95, 460), (4.2, 12, 1.75, 400), (2.8, 12, 1.5, 340)]),
]
ARM = [arm_down, arm_gold, arm_pearl, arm_storm, arm_rock, arm_silver, arm_scroll, arm_laurel]


# ------------------------------------------------------------------------------------------------- the air round them
N = CELL["bit"][2]


def spot(k=6):
    """a bit's cell, worked out k times bigger: x and y from its middle, in sheet px"""
    ys, xs = np.mgrid[0:N * k, 0:N * k].astype(np.float32)
    return (xs + .5) / k - N / 2, (ys + .5) / k - N / 2


def small(rgb, a, k=6):
    pic = np.dstack([np.clip(rgb, 0, 1) * a[..., None], a]).reshape(N, k, N, k, 4).mean((1, 3))
    pic[..., :3] /= np.maximum(pic[..., 3:], 1e-4)
    return pic


def drift(paint, L, long, turn):
    """one of the look's own feathers, small, on the wind"""
    global FAT
    FAT = L / long * .42
    im = Image.fromarray((picture(*paint("short", L)) * 255 + .5).astype("uint8"), "RGBA").crop((0, 0, L + 2 * W["Root"], CELL["short"][3]))
    FAT = 1.0
    p = np.asarray(im).copy()  # its root is a point: on the wing it lies under others
    ys, xs = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    p[..., 3] = p[..., 3] * smooth(xs - 1.5 * np.abs(ys - im.height / 2), 0, 20)
    im = Image.fromarray(p, "RGBA")
    k = long / im.width
    im = im.convert("RGBa").resize((long, round(im.height * k)), Image.LANCZOS).rotate(turn, Image.BICUBIC, expand=True)
    out = Image.new("RGBa", (N, N))
    out.paste(im, ((N - im.width) // 2, (N - im.height) // 2))
    return np.asarray(out.convert("RGBA"), np.float32) / 255


def glint(stops, r=68, thin=.10, second=0.0, glow=.35):
    """a four pointed sparkle with a soft glow, white in the middle; `second`: a smaller cross between its points"""
    x, y = spot()
    d2 = x * x + y * y
    ray = lambda u, v, r_: np.clip(1 - np.abs(u) / r_, 0, 1) ** 1.1 * np.exp(-(np.abs(v) / (thin * r_ * np.clip(1 - np.abs(u) / r_, .02, 1))) ** 1.6)
    v = np.maximum(ray(x, y, r), ray(y, x, r))
    if second:
        p, q = (x + y) * .7071, (y - x) * .7071
        v = np.maximum(v, np.maximum(ray(p, q, r * second), ray(q, p, r * second)))
    v = np.maximum(v, np.exp(-d2 / (r * .13) ** 2))
    soft = np.exp(-d2 / (r * .30) ** 2) * glow + np.exp(-d2 / (r * .55) ** 2) * glow * .4
    a = np.clip(np.maximum(v * 1.5, soft) * smooth(70 - np.sqrt(d2), 0, 8), 0, 1)
    return small(ramp(stops, np.clip(v * 1.5 + soft * .3, 0, 1)), a)


def bolt():
    """a small lightning bolt"""
    from PIL import ImageDraw
    k = 6
    im = Image.new("L", (N * k, N * k))
    ImageDraw.Draw(im).polygon([((x + 71) * k, (y + 71) * k) for x, y in ((14, -62), (-34, 6), (-6, 8), (-22, 62), (36, -12), (6, -14), (32, -62))], fill=255)
    m = ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, 1.6 * k) > .5
    e = ndimage.distance_transform_edt(m) / k
    lit, _, _ = light(np.minimum(e, 7) * k, 1.0, .8 * k)
    col = tone(np.broadcast_to(C(84, 206, 255), m.shape + (3,)).astype(np.float32), lit, .6, .45)
    col = col + (1 - col) * smooth(e, 6, 11)[..., None]
    ink = np.clip(4 - ndimage.distance_transform_edt(~m) / k + .5, 0, 1)
    glow = np.exp(-(ndimage.distance_transform_edt(~m) / k / 9) ** 2) * .45
    rgb = np.broadcast_to(C(10, 40, 150), m.shape + (3,)) * ink[..., None] + np.broadcast_to(C(90, 220, 255), m.shape + (3,)) * (1 - ink[..., None])
    rgb, a = over(rgb.astype(np.float32), np.maximum(ink, glow * smooth(70 - np.hypot(*spot()), 0, 10)), col, m.astype(np.float32))
    return small(rgb, a)


def burst():
    """a spark: jagged threads of light out of one point"""
    x, y = spot()
    v = np.exp(-(x * x + y * y) / 11 ** 2)
    rng = np.random.default_rng(12)
    for i in range(7):
        an, r, w = i * 2 * np.pi / 7 + rng.random() * .5, 38 + 26 * rng.random(), 0
        px, py = 0.0, 0.0
        for j in range(4):
            an2 = an + (rng.random() - .5) * 1.5
            qx, qy = px + np.cos(an2) * r / 4, py + np.sin(an2) * r / 4
            t = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / ((r / 4) ** 2), 0, 1)
            d = np.hypot(x - px - t * (qx - px), y - py - t * (qy - py))
            v = np.maximum(v, np.exp(-(d / (3.4 - .7 * j)) ** 2) * (1 - .12 * j))
            v = np.maximum(v, np.exp(-(d / 9) ** 2) * .28)
            px, py = qx, qy
    return small(ramp([(20, 90, 240), (60, 180, 255), (150, 240, 255), (255, 255, 255)], np.clip(v, 0, 1)), np.clip(v * 1.2, 0, 1))


def ember():
    """a glowing cinder"""
    x, y = spot()
    d = np.hypot(x * 1.08 + 3 * np.sin(y / 9), y + 3 * np.sin(x / 8))
    v = np.clip(np.exp(-(d / 19) ** 4) + np.exp(-(d / 36) ** 2) * .45, 0, 1)
    return small(ramp([(214, 30, 4), (255, 92, 10), (255, 176, 40), (255, 240, 170), (255, 255, 245)], np.clip(v * 1.02, 0, 1)), np.clip(v * 1.15, 0, 1) * smooth(70 - np.hypot(x, y), 0, 14))


def flame():
    """one small lick of fire"""
    x, y = spot()
    t = np.clip((56 - y) / 116, 0, 1)  # 0 its foot .. 1 its tip
    mid = 15 * np.sin(t * 4.2) * t - 4
    w = 34 * np.interp(t, [0, .10, .30, .60, .85, 1], [0, .74, 1, .58, .22, 0])
    e = np.where((t > 0) & (t < 1), 1 - np.abs(x - mid) / np.maximum(w, .1), 0)
    core = np.clip(e * 1.5 - .3 * t, 0, 1)
    rgb = ramp([(206, 26, 0), (255, 96, 8), (255, 180, 36), (255, 244, 170), (255, 255, 240)], core)
    a = smooth(e, .0, .10)
    glow = ndimage.gaussian_filter(a, 8 * 6) * .7
    out, al = over(np.broadcast_to(C(255, 110, 20), rgb.shape).astype(np.float32), np.clip(glow, 0, 1), rgb, a)
    return small(out, al)


def leaf():
    """a gold laurel leaf"""
    k = 6
    x, y = spot()
    c, s_ = np.cos(.7), np.sin(.7)
    u, v = x * c - y * s_, x * s_ + y * c
    v = v - 9 * np.cos(u / 60 * 1.4) + 6
    t = np.clip((u + 58) / 116, 0, 1)
    w = 25 * np.sin(np.pi * t ** .85) ** .8
    m = (np.abs(v) < w) & (np.abs(u) < 57)
    h = np.sqrt(np.clip(w - np.abs(v), 0, None)) * 4.2 - 4 * np.exp(-(v / 1.8) ** 2) + 1.2 * np.cos((u - np.abs(v) * .9) / 11 * 2 * np.pi) * smooth(np.abs(v), 2, 8)
    lit, shine, _ = light(h * k, 1.0, .9 * k)
    col = ramp(GOLD, np.clip(.60 + 1.0 * lit, 0, 1))
    col = col + (1 - col) * (shine * .8)[..., None]
    ink = np.clip(4 - ndimage.distance_transform_edt(~m) / k + .5, 0, 1)
    rgb, a = over(np.broadcast_to(C(110, 54, 4), m.shape + (3,)).astype(np.float32), ink, col, m.astype(np.float32))
    return small(rgb, a)


def halo():
    """8: the ring of gold that floats over the wings, seen from a little below"""
    k = 4
    x0, y0, w, h = CELL["halo"]
    ys, xs = np.mgrid[0:h * k, 0:w * k].astype(np.float32)
    x, y = (xs + .5) / k - w / 2, (ys + .5) / k - h / 2
    a = np.linspace(0, 2 * np.pi, 9000)
    px, py = np.cos(a) * 128, np.sin(a) * 26
    seed, where = np.ones((h * k, w * k), bool), np.zeros((h * k, w * k), np.int32)
    c, r = ((px + w / 2) * k).astype(int), ((py + h / 2) * k).astype(int)
    seed[r, c], where[r, c] = False, np.arange(len(a))
    d, (iy, ix) = ndimage.distance_transform_edt(seed, return_indices=True)
    d, front = ndimage.gaussian_filter(d / k, 1.2), np.sin(a[where[iy, ix]]) * .5 + .5
    rad = 5.2 + 3.4 * ndimage.gaussian_filter(front, 6)
    m = d < rad
    lit, shine, _ = light(np.sqrt(np.clip(rad ** 2 - d ** 2, 0, None)) * k, 1.0, 1.1 * k)
    col = ramp(GOLD, np.clip(.64 + .9 * lit, 0, 1))
    col = col + (1 - col) * (shine * .9)[..., None]
    ink = np.clip(2.6 - (d - rad) + .5, 0, 1) * (d > 0)
    glow = np.exp(-(np.clip(d - rad, 0, None) / 6) ** 2) * .55 * smooth(np.minimum(w / 2 - np.abs(x), h / 2 - np.abs(y)), 0, 8)
    rgb = np.broadcast_to(C(255, 226, 120), m.shape + (3,)) * (1 - ink[..., None]) + np.broadcast_to(C(140, 70, 4), m.shape + (3,)) * ink[..., None]
    rgb, al = over(rgb.astype(np.float32), np.maximum(ink, glow), col, ndimage.gaussian_filter(m.astype(np.float32), .4 * k))
    pic = np.dstack([np.clip(rgb, 0, 1) * al[..., None], al]).reshape(h, k, w, k, 4).mean((1, 3))
    pic[..., :3] /= np.maximum(pic[..., 3:], 1e-4)
    return pic


SUN = [(255, 150, 20), (255, 196, 50), (255, 236, 150), (255, 255, 255)]
MOON = [(96, 150, 240), (150, 200, 255), (220, 240, 255), (255, 255, 255)]
VIOLET = [(128, 50, 240), (196, 110, 255), (242, 200, 255), (255, 255, 255)]
AIR = [
    lambda: (drift(plume, 300, 116, 34), drift(plume, 230, 92, -24)),
    lambda: (drift(white, 460, 136, 34), glint(SUN)),
    lambda: (glint([(255, 120, 214), (255, 176, 236), (255, 236, 252), (255, 255, 255)]), glint([(90, 200, 255), (150, 232, 255), (226, 252, 255), (255, 255, 255)], 62, .09, .55)),
    lambda: (bolt(), burst()),
    lambda: (ember(), flame()),
    lambda: (drift(crystal, 330, 128, 52), glint(MOON, second=.5)),
    lambda: (glint(VIOLET), glint([(80, 130, 255), (150, 190, 255), (230, 240, 255), (255, 255, 255)], 48, .12, .7, .6)),
    lambda: (glint(SUN, second=.45), leaf()),
]


def fit(pic):
    """the big square down to its cell"""
    if isinstance(pic, tuple):
        pic = np.dstack(pic)
    im = Image.fromarray((np.clip(pic, 0, 1) * 255 + .5).astype("uint8"), "RGBA").convert("RGBa")
    return np.asarray(im.resize(CELL["arm"][2:], Image.LANCZOS).convert("RGBA"), np.float32) / 255


def sheet(i):
    """one look's whole sheet"""
    out = np.zeros((1024, 1024, 4), np.float32)

    def cell(name, pic):
        x, y, w, h = CELL[name]
        out[y:y + h, x:x + w] = pic[:h, :w]
    for n, name in enumerate(("long", "short")):
        cell(name, picture(*FEATHER[i](name, LOOKS[i]["Px"][n])))
    cell("down", fit(DOWN[i]()))
    cell("arm", fit(ARM[i](Arm())))
    for name, pic in zip(("bit", "bit2"), AIR[i]()):
        cell(name, pic)
    if LOOKS[i].get("Second"):
        cell("halo", halo())
    clear = out[..., 3] < .02  # clear pixels keep the nearest colour, or edges go dark
    idx = ndimage.distance_transform_edt(clear, return_distances=False, return_indices=True)
    out[..., :3] = out[..., :3][tuple(idx)]
    im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype("uint8"), "RGBA")
    im.save(UI / f"tree_wings_{i + 1}.png", optimize=True)
    print("wrote tree_wings_%d" % (i + 1), LOOKS[i]["Name"], (UI / f"tree_wings_{i + 1}.png").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    picks = [int(v) for v in sys.argv[1:] if v.isdigit()] or range(1, 9)
    for n in picks:
        sheet(n - 1)
