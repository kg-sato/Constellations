"""The loading screen's pixel flier (Day 20, owner: "a simple 2d voxel or pixel animation where its a person flying
and it represents the loading but its diagonal, similar to our game"): a chibi winged kid flying up and to the right
on a 1:2 pixel diagonal, in three wing frames (up, mid, down). Shapes are laid out along the flight line and
rasterised to a pixel grid, outlined, then run-length packed for Luau (one Frame per run of one colour).
    python tools/art/pixel_flier.py          print the Luau table and write qa/tmp/pixel_flier.png (8x preview)"""
import math
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAL = {  # letter -> colour
    "K": (24, 26, 44),     # outline
    "S": (255, 206, 156),  # skin
    "H": (120, 72, 40),    # hair
    "B": (64, 156, 255),   # shirt
    "b": (40, 110, 210),   # shirt shade
    "P": (92, 104, 178),   # trousers
    "D": (226, 72, 72),    # shoes (red, so the feet read at the tail)
    "R": (255, 150, 140),  # cheek
    "W": (255, 255, 255),  # wing
    "w": (196, 224, 255),  # wing shade
    "G": (255, 214, 64),   # wing root (gold)
    "E": (24, 26, 44),     # eye
}
U = (2 / math.sqrt(5), -1 / math.sqrt(5))  # forward: up and to the right, 1:2
V = (1 / math.sqrt(5), 2 / math.sqrt(5))   # belly side: down and to the right


def to_local(x, y, ox, oy):
    dx, dy = x - ox, y - oy
    return dx * U[0] + dy * U[1], dx * V[0] + dy * V[1]


def capsule(u, v, u0, v0, u1, v1, r):
    """distance test to the segment (u0, v0)-(u1, v1), radius r"""
    du, dv = u1 - u0, v1 - v0
    t = max(0, min(1, ((u - u0) * du + (v - v0) * dv) / max(du * du + dv * dv, 1e-9)))
    return (u - u0 - t * du) ** 2 + (v - v0 - t * dv) ** 2 <= r * r


def frame(wing_deg):
    W_, H_ = 44, 30
    ox, oy = 15.0, 18.0  # the hip
    grid = [[None] * W_ for _ in range(H_)]

    def paint(test, col):
        for y in range(H_):
            for x in range(W_):
                u, v = to_local(x + 0.5, y + 0.5, ox, oy)
                if test(u, v, x, y):
                    grid[y][x] = col

    def wing(a_deg, length, col, shade, du=0.0):
        # three feathers fanning from the shoulder toward the back (-v), bent toward the tail by a_deg
        su, sv = 5.0 + du, -1.6
        for k, (da, ln, c) in enumerate(((-14, length, col), (0, length - 1.5, col), (16, length - 3.5, shade))):
            a = math.radians(a_deg + da)
            eu, ev = su - math.sin(a) * ln, sv - math.cos(a) * ln
            paint(lambda u, v, x, y, eu=eu, ev=ev: capsule(u, v, su, sv, eu, ev, 1.7 - 0.25 * k), c)
        paint(lambda u, v, x, y: capsule(u, v, su, sv, su - 0.5, sv - 1.5, 1.4), "G")

    wing(wing_deg + 14, 10.5, "w", "w", -1.5)  # the far wing, behind the body, in shade
    # legs trailing behind (toward the bottom left), apart, red shoes at the ends
    paint(lambda u, v, x, y: capsule(u, v, 0, -1.1, -7.5, -1.6, 1.15), "P")
    paint(lambda u, v, x, y: capsule(u, v, 0, 1.2, -6.0, 2.8, 1.15), "P")
    paint(lambda u, v, x, y: capsule(u, v, -7.5, -1.6, -9.2, -1.8, 1.3), "D")
    paint(lambda u, v, x, y: capsule(u, v, -6.0, 2.8, -7.6, 3.2, 1.3), "D")
    # the body
    paint(lambda u, v, x, y: capsule(u, v, 0.5, 0, 6.5, 0, 2.3), "B")
    paint(lambda u, v, x, y: capsule(u, v, 0.5, 1.4, 6.5, 1.4, 0.9), "b")
    # the arm reaching forward under the head and past it, fist at its end
    paint(lambda u, v, x, y: capsule(u, v, 6, 2.0, 14.5, 3.4, 1.05), "B")
    paint(lambda u, v, x, y: capsule(u, v, 14.5, 3.4, 16, 3.6, 1.2), "S")
    # the head: an upright block (chibi), above the front of the body, hair on top and at the back, eye and cheek ahead
    hx, hy = ox + 10.5 * U[0] - 2.6 * V[0], oy + 10.5 * U[1] - 2.6 * V[1]
    paint(lambda u, v, x, y: abs(x + 0.5 - hx) <= 4.0 and abs(y + 0.5 - hy) <= 3.6, "S")
    paint(lambda u, v, x, y: abs(x + 0.5 - hx) <= 4.0 and hy - 3.6 <= y + 0.5 <= hy - 1.4, "H")
    paint(lambda u, v, x, y: hx - 4.0 <= x + 0.5 <= hx - 1.2 and abs(y + 0.5 - hy) <= 3.6, "H")
    ex, ey = int(hx + 1.6), int(hy)
    grid[ey][ex] = "E"
    grid[ey + 1][ex] = "E"
    grid[ey + 2][ex + 1] = "R"
    # the near wing, over the body
    wing(wing_deg, 12, "W", "w")
    # outline: an empty pixel next to a filled one (4 neighbours)
    out = [row[:] for row in grid]
    for y in range(H_):
        for x in range(W_):
            if grid[y][x] is None and any(0 <= x + dx < W_ and 0 <= y + dy < H_ and grid[y + dy][x + dx] is not None
                                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = "K"
    return out


def main():
    frames = [frame(a) for a in (-20, 25, 70)]  # wings up, mid, down
    H_, W_ = len(frames[0]), len(frames[0][0])
    xs = [x for f in frames for y in range(H_) for x in range(W_) if f[y][x]]
    ys = [y for f in frames for y in range(H_) for x in range(W_) if f[y][x]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    prev = Image.new("RGB", ((w + 2) * 3 * 8, (h + 2) * 8), (70, 120, 220))
    lua = ["local FLIER_W, FLIER_H = %d, %d -- pixels\nlocal FLIER_HIP = { %.4f, %.4f } -- the hip, share of the sprite (its anchor on the line)" % (w, h, (15.5 - x0) / w, (18.5 - y0) / h), "local FLIER = { -- frame -> runs of one colour { x, y, length, colour letter } (tools/art/pixel_flier.py)"]
    for fi, f in enumerate(frames):
        runs = []
        for y in range(y0, y1 + 1):
            x = x0
            while x <= x1:
                c = f[y][x]
                if c is None:
                    x += 1
                    continue
                n = 1
                while x + n <= x1 and f[y][x + n] == c:
                    n += 1
                runs.append("{%d,%d,%d,\"%s\"}" % (x - x0, y - y0, n, c))
                for k in range(n):
                    px, py = (fi * (w + 2) + 1 + x - x0 + k) * 8, (1 + y - y0) * 8
                    prev.paste(PAL[c], (px, py, px + 8, py + 8))
                x += n
        lua.append("\t{ " + ", ".join(runs) + " },")
    lua.append("}")
    lua.append("local FLIER_PAL = { " + ", ".join('%s = Color3.fromRGB(%d, %d, %d)' % (k, *v) for k, v in PAL.items()) + " }")
    os.makedirs(os.path.join(ROOT, "qa", "tmp"), exist_ok=True)
    prev.save(os.path.join(ROOT, "qa", "tmp", "pixel_flier.png"))
    print("\n".join(lua))
    print("-- runs per frame:", [sum(1 for _ in l.split("},")) for l in lua[2:5]])


if __name__ == "__main__":
    main()
