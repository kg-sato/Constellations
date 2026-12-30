"""The loading screen's clouds as shapes the engine draws by itself (owner, 2026-12-29: "the loading screens vfx such as cloud and text
glow doesnt load fast enough and it looks bad for the first few seconds"). A picture has to be fetched first; a Frame with round
corners and two colours is there in the first frame, and the painted clouds are nothing but round blocks. So the same blocks are laid
out again, seen by the same camera (loading_scene.py), in the colours the finished picture has at that place: each is a round plate
(its top, lit by the sun) with a second one before it (its front). The ones that show most are taken.
    blender -b --factory-startup -P tools/art/loading_trace.py -- <blocks.json>       where the blocks stand
    python tools/art/loading_trace.py <blocks.json> [preview.png]                     -> SHAPES in src/first/LoadingScreen.client.luau
A plate is 26 signs: its middle x and y (+ 500), width and height in 1/3000 of the picture's width (3 hex each), its turn in quarter
degrees + 128 (2), the colours above and below (6 each). Run both again when loading_scene.py paints other clouds."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
try:
    import bpy  # noqa: F401
except ImportError:
    bpy = None

if bpy:
    out = sys.argv[sys.argv.index("--") + 1]
    sys.argv = sys.argv[:sys.argv.index("--") + 1]
    code = open(os.path.join(HERE, "loading_scene.py"), encoding="utf-8").read()
    head, tail = code.split('\nif "sky" in WHAT:')
    __file__ = os.path.join(HERE, "loading_scene.py")
    exec(compile(head, "loading_scene.py", "exec"))
    C.Pile.mesh = lambda self: self.h.blocks  # noqa: F821
    now, pages = [], {}

    def show(blocks, at):
        now.extend([[*(c[i] + at[i] for i in range(3))], list(size), [list(r) for r in R], bev] for c, size, R, bev, *_ in blocks)

    def shot(name, centre, wide, w, h):
        pages[name] = {"centre": list(centre), "wide": wide, "w": w, "h": h, "down": DOWN, "blocks": list(now)}  # noqa: F821
        now.clear()

    def pixels(*_):
        pass
    exec(compile('if "sky" in WHAT:' + tail.replace("    sky()", "    pass"), "loading_scene.py", "exec"))
    json.dump(pages, open(out, "w"))
    print({k: len(p["blocks"]) for k, p in pages.items()})
    sys.exit()

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

UNIT, ROUND = 3000, 0.2


def cover(xs, ys, s):
    """how much of every pixel the plate s = (x, y, w, h, turn) covers, and where the pixel lies between its top (0) and foot (1)"""
    x, y, w, h, a = s
    c, k = math.cos(a), math.sin(a)
    u, v = (xs - x) * c + (ys - y) * k, -(xs - x) * k + (ys - y) * c
    r = ROUND * min(w, h)
    d = np.hypot(np.maximum(np.abs(u) - w / 2 + r, 0), np.maximum(np.abs(v) - h / 2 + r, 0)) - r
    return np.clip(0.5 - d, 0, 1), np.clip(v / h + 0.5, 0, 1)


def plates(page, zoom, dx):
    """every block's two plates in pixels, the farthest first"""
    e = math.radians(page["down"])
    up, ahead = np.array((0, math.sin(e), math.cos(e))), np.array((0, math.cos(e), -math.sin(e)))
    k = page["w"] / page["wide"] * zoom
    at = lambda p: np.array(((p[0] - page["centre"][0]) * k + page["w"] * zoom / 2 - dx, page["h"] * zoom / 2 - (p - page["centre"]) @ up * k))
    out = []
    for c, size, R, _ in page["blocks"]:
        c, R = np.array(c), np.array(R)
        X, Y, Z = R[:, 0] * size[0] / 2, R[:, 1] * size[1] / 2, R[:, 2] * size[2] / 2
        mid, edge, high = at(c - Y), at(c - Y + X) - at(c - Y), at(c - Y) - at(c - Y + Z)
        a, w, h = math.atan2(edge[1], edge[0]), 2 * np.hypot(*edge), 2 * np.hypot(*high)
        lip = max(0, (at(c - Y + Z) - at(c + Y + Z))[1])  # how much of its top shows over its front
        down = np.array((-math.sin(a), math.cos(a)))
        front, top = (*mid, w, h, a), (*(mid - down * lip / 2), w * 0.985, h + lip, a)
        out.append((float((c - Y) @ ahead), top, front))
    return [(t, f) for _, t, f in sorted(out, key=lambda o: -o[0])]


def trace(page, name, half, most, wrap):
    zoom = 0.5
    im = Image.open(os.path.join(ROOT, "assets/ui", name + ".png")).convert("RGBA")
    if half is not None:
        im = im.crop((512 * half, 0, 512 * half + 512, 512))
    im = im.resize((int(im.width * zoom), int(im.height * zoom)), Image.LANCZOS)
    t = np.asarray(im).astype(float)
    H, W = t.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W] + 0.5
    todo = []
    for top, front in plates(page, zoom, 512 * zoom * (half or 0)):
        for lit, s in ((True, top), (False, front)):
            r = (abs(s[2]) + abs(s[3])) / 2
            if -r < s[0] < W + r and -r < s[1] < H + r:
                todo.append([s, lit])

    def owners(list_):
        """which plate shows in every pixel"""
        own = np.full((H, W), -1)
        for i, (s, _) in enumerate(list_):
            r = 0.5 * math.hypot(s[2], s[3]) + 1
            x0, x1, y0, y1 = int(max(0, s[0] - r)), int(min(W, s[0] + r + 1)), int(max(0, s[1] - r)), int(min(H, s[1] + r + 1))
            if x1 > x0 and y1 > y0:
                k = cover(xs[y0:y1, x0:x1], ys[y0:y1, x0:x1], s)[0]
                own[y0:y1, x0:x1][k > 0.5] = i
        return own
    # what shows least goes, a part at a time, so what it had covered is counted for the ones behind
    while True:
        seen = np.bincount(owners(todo).ravel() + 1, minlength=len(todo) + 1)[1:]
        n = max(most, int(len(todo) * 0.75))
        keep = sorted(np.argsort(-seen)[:n])
        todo = [todo[i] for i in keep if seen[i] > 3]
        if len(todo) <= most:
            break
    own = owners(todo)
    text, page_ = "", np.zeros((H, W, 4))
    page_[..., :3] = (72, 152, 252)

    def lay(s, a, b, k, v):
        q = UNIT / W
        page_[..., :3] += (a + (b - a) * v[..., None] - page_[..., :3]) * k[..., None]
        page_[..., 3] = np.maximum(page_[..., 3], k * 255)
        return ("%03x%03x%03x%03x%02x" % (round(s[0] * q) + 500, round(s[1] * q) + 500, round(s[2] * q), round(s[3] * q), round(math.degrees(s[4]) * 4) + 128)
                + "%02x%02x%02x%02x%02x%02x" % tuple(int(round(c)) for c in (*a, *b)))
    if wrap:  # a sea has a body behind its blocks, from where it is closed all along; it runs on under the next picture
        shut = int(np.argmax((t[..., 3] > 200).mean(1) > 0.93)) + 2
        s = (W / 2, (shut + H * 1.12) / 2, W * 1.3, H * 1.12 - shut, 0)
        a, b = np.percentile(t[shut:shut + 6, :, :3], 30, (0, 1)), t[-4:, :, :3].mean((0, 1))
        text += lay(s, a, b, *cover(xs, ys, s))
    for i, (s, _) in enumerate(todo):
        k, v = cover(xs, ys, s)
        w = (own == i) * (t[..., 3] > 200) * 1.0
        if w.sum() < 4:
            continue
        cs = []
        for part in (w * (v < 0.5), w * (v >= 0.5)):  # its colour in the middle of either half, carried on to the ends
            part = part if part.sum() > 3 else w
            cs.append((part[..., None] * t[..., :3]).sum((0, 1)) / part.sum())
        va, vb = [(p * v).sum() / max(p.sum(), 1e-6) if p.sum() > 3 else d for p, d in ((w * (v < 0.5), 0.25), (w * (v >= 0.5), 0.75))]
        step = (cs[1] - cs[0]) / max(vb - va, 0.25)
        a, b = np.clip(cs[0] - step * va * 0.8, 0, 255), np.clip(cs[1] + step * (1 - vb) * 0.8, 0, 255)
        text += lay(s, a, b, k, v)
    miss = ((page_[..., 3] > 128) != (t[..., 3] > 128)).mean()
    print(f"{name} {half}: {len(text) // 26} plates, outline differs in {100 * miss:.1f} % of the picture")
    return text, page_, t


if __name__ == "__main__":
    pages = json.load(open(sys.argv[1]))
    made, sheets = {}, []
    for key, name, half, most, wrap in (("heap1", "load_heaps", 0, 56, False), ("heap2", "load_heaps", 1, 56, False), ("sea", "load_sea", None, 84, True), ("far", "load_far", None, 84, True)):
        made[key], got, want = trace(pages[name], name, half, most, wrap)
        sheets.append((got, want))
    if len(sys.argv) > 2:
        rows = []
        for got, want in sheets:
            pics = []
            for a in (got, want):
                bg = Image.new("RGBA", (a.shape[1], a.shape[0]), (72, 152, 252, 255))
                bg.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))
                pics.append(np.asarray(bg.convert("RGB")))
            row = np.concatenate(pics, 1)
            rows.append(np.pad(row, ((0, 6), (0, 1100 - row.shape[1]), (0, 0))))
        Image.fromarray(np.concatenate(rows)).save(sys.argv[2])
    path = os.path.join(ROOT, "src/first/LoadingScreen.client.luau")
    code = open(path, encoding="utf-8").read()
    table = "local SHAPES: { [string]: string } = {\n" + "".join(f'\t{k} = "{v}",\n' for k, v in made.items()) + "}\n"
    new = re.sub(r"local SHAPES: \{ \[string\]: string \} = \{\n.*?\n\}\n", lambda _: table, code, flags=re.S)
    if new != code:
        open(path, "w", encoding="utf-8", newline="\n").write(new)
        print("wrote SHAPES,", len(table), "signs")
