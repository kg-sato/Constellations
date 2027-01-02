"""Where he stands on each creature in "The raising", the third short film of a merge (src/client/Cine/FusionWays.luau). Needs no Blender and no Studio:
    python tools/art/raise_seats.py [sheet] [Id ...] [write] [from=<folder>]
Reads <folder>/<Id>.glb and .json (the look in the game, or the one after from=) as large as the film shows them, tries every spot of the creature from above and writes the best one of
each into the table SEATS of the film: the part he stands on, how far to its right, how high and how far back (its front is -Z, at the size Normal),
and how many degrees his legs are apart: a narrow back wants his feet together, one with a ridge has it between them.
Run it again when a creature is new or has another shape. A good spot carries both feet, has nothing standing up through him (horns, hair, fins, a
halo), is on the back or the shoulders rather than on the head, is not down at its feet, and is not hidden from the last lens, which looks at the two half from the side.
sheet = also draws them, he a man of blocks, into qa/beasts/raise_<n>.jpg. With names only those are measured and drawn, and nothing is written; with
names and write only their places in the table are renewed."""
import json
import pathlib
import re
import struct
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import creature_bones  # noqa: E402

DIR, FILM = creature_bones.look(), ROOT / "src/client/Cine/FusionWays.luau"
CELL = 0.1                                          # studs, in the film
VOID = -99.0                                       # nothing there
STANDS_ON = re.compile(r"(Body|Chest|Shell|Roof|Neck|Head|Crown|Arm|Fore|Case)\d?[LR]?$")
COST = {"Head": 0.35, "Crown": 0.35, "Neck": 0.15, "Arm": 0.5, "Fore": 0.8}      # against the back
PART = {"RelicPlesio": "Roof", "HollyCardinal": "Head", "RunetailSquirrel": "Head", "ScorpioScorpion": "Tail", "HerculesBeetle": "Wing", "CoralFlamingo": "Wing", "SunfurMonkey": "Mane", "DawnFalcon": "Wing"}      # chosen by eye
LENS = np.array([-0.68, 0.12, -0.72])               # from the creature to the last lens
FEET = {4: 0.64, 14: 1}                             # degrees his legs are apart: how far each foot, a stud wide, is from the middle then
# he: the boxes of a man with his arms held out (centre, half size), his feet at 0, his front -Z; the first two are his legs
MAN = [((s * 0.64, 1, 0), (0.5, 1, 0.5)) for s in (-1, 1)] + [((0, 3, 0), (1, 1, 0.5)), ((0, 4.6, 0), (0.6, 0.6, 0.6))] + [((s * 1.7, 3, 0), (0.5, 1, 0.5)) for s in (-1, 1)]


def load(pid):
    """name -> triangles (n, 3, 3) in the creature's own space, at the size Normal; the greys and the shut lids are left out"""
    raw, info = (DIR / f"{pid}.glb").read_bytes(), json.loads((DIR / f"{pid}.json").read_text())
    n = struct.unpack("<I", raw[12:16])[0]
    g, blob = json.loads(raw[20:20 + n]), raw[28 + n:]

    def data(i):
        a = g["accessors"][i]
        v, t, c = g["bufferViews"][a["bufferView"]], {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
        return np.frombuffer(blob, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)

    seen, out = {p["name"]: p for p in info["parts"] if p["kind"] != "lid"}, {}
    for node in g["nodes"]:
        if node.get("name") in seen and "mesh" in node:
            assert "rotation" not in node and "matrix" not in node, pid
            tris = np.concatenate([data(p["attributes"]["POSITION"])[data(p["indices"])[:, 0]] for p in g["meshes"][node["mesh"]]["primitives"]])
            tris = (tris * node.get("scale", (1, 1, 1)) + node.get("translation", (0, 0, 0))) * (-1, 1, -1)
            box = seen[node["name"]]
            assert np.allclose((tris.min(0) + tris.max(0)) / 2, box["bbox_center_roblox"], atol=0.02), f"{pid} {node['name']} is not where its json says"
            out[node["name"]] = tris.reshape(-1, 3, 3) * info["game_height"] / info["height"]
    return out, [info[k] * info["game_height"] / info["height"] for k in ("width", "height", "length")]


def raster(tris, cell=CELL):
    """the picture along the third axis: per cell the nearest (largest) depth and whose triangle it is; low = the place of cell 0, 0"""
    low = tris[:, :, :2].min((0, 1)) - cell
    w, h = np.ceil((tris[:, :, :2].max((0, 1)) - low) / cell).astype(int) + 2
    deep, who = np.full((w, h), VOID), np.full((w, h), -1)
    P = (tris[:, :, :2] - low) / cell
    for i, (p, z) in enumerate(zip(P, tris[:, :, 2])):
        (ax, ay), (bx, by), (cx, cy) = p
        area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        x0, y0 = np.floor(p.min(0)).astype(int)
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        if abs(area) < 1e-6:
            continue
        X, Y = np.mgrid[x0:x1, y0:y1]
        u = ((bx - X) * (cy - Y) - (cx - X) * (by - Y)) / area
        v = ((cx - X) * (ay - Y) - (ax - X) * (cy - Y)) / area
        d = np.where((u >= -0.01) & (v >= -0.01) & (u + v <= 1.01), u * z[0] + v * z[1] + (1 - u - v) * z[2], VOID)
        near = d > deep[x0:x1, y0:y1]
        deep[x0:x1, y0:y1][near], who[x0:x1, y0:y1][near] = d[near], i
    return deep, who, low


def turn(to):
    """the rows are right, up and towards a lens in the direction `to`"""
    to = np.array(to) / np.linalg.norm(to)
    right = np.cross((0, 1, 0), to)
    right /= np.linalg.norm(right)
    return np.array([right, np.cross(to, right), to])


def measure(pid):
    parts, (wide, high, long) = load(pid)
    s = min(5.4 / high, 7.2 / max(wide, long))      # as in FusionWays: begin
    least = 2.1 * s
    b = (least * max(least, min(12 / high, 20 / max(wide, long)))) ** 0.5
    info = json.loads((DIR / f"{pid}.json").read_text())
    aloft = {p["name"] for p in info["parts"] if p["name"] in info.get("own", ()) and p.get("motion") in ("reign", "float", "spin", "orbit", "sway")}       # what hovers carries nobody (_hover.py)
    names, tris = list(parts), np.concatenate(list(parts.values())) * b
    owner = np.repeat(np.arange(len(names)), [len(t) for t in parts.values()])
    top, who, low = raster(tris[:, :, [0, 2, 1]])
    lens = turn(LENS)
    veil, _, corner = raster(tris @ lens.T)
    body = parts["Body"] * b
    front, back = body[:, :, 2].min(), body[:, :, 2].max()
    dots = np.array([(x, y, 0) for x in (-0.8, 0, 0.8) for y in (1, 2, 3, 4, 5)])
    best = None

    def cells(x, z, x0, x1, dz0, dz1):              # the heights over a strip beside the spot
        i0, i1 = (int(round((x + a - low[0]) / CELL)) for a in (x0, x1))
        j0, j1 = (int(round((z + a - low[1]) / CELL)) for a in (dz0, dz1))
        out = np.full((i1 - i0, j1 - j0), VOID)
        a0, a1, c0, c1 = max(i0, 0), min(i1, top.shape[0]), max(j0, 0), min(j1, top.shape[1])
        if a1 > a0 and c1 > c0:
            out[a0 - i0:a1 - i0, c0 - j0:c1 - j0] = top[a0:a1, c0:c1]
        return out

    for x, z, apart in ((x, z, a) for x in np.arange(-5, 5.01, 0.5) for z in np.arange(low[1], low[1] + top.shape[1] * CELL, 0.2) for a in FEET):
        foot = FEET[apart]
        feet = np.concatenate([cells(x, z, -foot - 0.45, -foot + 0.45, -0.5, 0.5), cells(x, z, foot - 0.45, foot + 0.45, -0.5, 0.5)])
        ground = np.quantile(feet, 0.7)
        i, j = int(round((x - low[0]) / CELL)), int(round((z - low[1]) / CELL))
        if ground < 0 or not (0 <= i < top.shape[0] and 0 <= j < top.shape[1]):
            continue
        near = slice(max(i - 9, 0), i + 10), slice(max(j - 4, 0), j + 5)
        near = owner[who[near][np.abs(top[near] - ground) < 0.5]]
        if len(near) == 0:
            continue
        part = re.sub("(Glow|Face)$", "", names[np.bincount(near).argmax()])
        if part in aloft or not (part.startswith(PART[pid]) if pid in PART else STANDS_ON.match(part)):
            continue
        gap = np.clip(ground - feet, 0, 1.5).mean()                                      # what is under his soles is not there
        up = lambda a, over: np.clip(a - ground - over, 0, 3).mean()                      # noqa: E731  what stands up into him
        through = 3 * max(up(feet, 0.25), up(cells(x, z, -foot - 0.5, foot + 0.5, -0.6, 0.6), 1 if apart > 9 else 0.25)) + up(cells(x, z, -2.3, 2.3, -0.6, 0.6), 2) + 0.35 * up(cells(x, z, -2.5, 2.5, 0.6, 2.2), 1.5)
        p = (dots + (x, ground, z)) @ lens.T
        q = np.clip(np.round((p[:, :2] - corner) / CELL).astype(int), 0, np.array(veil.shape) - 1)
        inside = ((p[:, :2] - corner) / CELL < veil.shape).all(1) & (p[:, :2] >= corner).all(1)
        hidden = (inside & (veil[q[:, 0], q[:, 1]] > p[:, 2] + 0.6)).mean()
        kind = re.sub(r"\d*[LR]?$|\d+$", "", part)
        cost = 1.2 * gap + 3 * max(0, gap - 0.35) + 4 * through + 2.4 * hidden + COST.get(kind, 0) + 0.12 * abs(x) + (0.15 if x else 0) + 0.05 * abs(z - front - 0.3 * (back - front)) + 1.5 * max(0, 0.4 - ground / (b * high))
        if best is None or cost < best[0]:
            best = (cost, np.array([x, min(np.quantile(feet, 0.92), ground + 0.2), z]), part, gap, through, hidden, apart)
    assert best, f"{pid}: no spot"
    return {"id": pid, "at": best[1] / b, "part": best[2], "gap": best[3], "through": best[4], "hidden": best[5], "apart": best[6], "tris": tris, "man": best[1]}


def picture(m, to, size):
    """the creature in one colour a part, he in black, seen from `to`"""
    from PIL import Image
    box = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
    faces = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    legs = [((s * FEET[m["apart"]], 1, 0), h) for s, (_, h) in zip((-1, 1), MAN)]
    man = np.concatenate([(np.array(c) + box * h)[faces] for c, h in legs + MAN[2:]]) + m["man"]
    tris, look = np.concatenate([m["tris"], man]), turn(to)
    _, who, _ = raster(tris @ look.T)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    shade = 0.45 + 0.55 * np.abs(n @ (np.array([0.35, 0.8, 0.45]) @ look))
    color = np.where((np.arange(len(tris)) >= len(m["tris"]))[:, None], (225, 60, 50), (170, 185, 215)) * shade[:, None]
    img = np.full((*who.shape, 3), 250.0)
    img[who >= 0] = color[who[who >= 0]]
    im = Image.fromarray(img.transpose(1, 0, 2)[::-1].astype(np.uint8))
    im.thumbnail(size)
    return im


def sheet(all_, n):
    from PIL import Image, ImageDraw
    w, h, cols = 300, 250, 6
    s = Image.new("RGB", (w * cols, h * -(-len(all_) // cols)), "white")
    d = ImageDraw.Draw(s)
    for i, m in enumerate(all_):
        x, y = w * (i % cols), h * (i // cols)
        s.paste(picture(m, LENS, (w // 2 - 4, h - 34)), (x + 2, y + 30))
        s.paste(picture(m, (-1, 0.05, 0), (w // 2 - 4, h - 34)), (x + w // 2 + 2, y + 30))
        d.text((x + 4, y + 2), f"{m['id']} on {m['part']}\ngap {m['gap']:.2f} through {m['through']:.2f} hidden {m['hidden']:.2f}", fill="black")
    path = ROOT / f"qa/beasts/raise_{n}.jpg"
    s.save(path, quality=88)
    print(path)


def main():
    named = [a for a in sys.argv[1:] if a not in ("sheet", "write") and not a.startswith("from=")]
    config = (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
    ids = named or sorted(f.stem for f in DIR.glob("*.json") if f'Id = "{f.stem}"' in config)      # not the eggs
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as pool:
        found = list(pool.map(measure, ids))
    for m in found:
        if named or m["gap"] > 0.5 or m["through"] > 0.1 or m["hidden"] > 0.3:
            print("%-18s on %-6s at %5.2f %5.2f %5.2f  gap %.2f through %.2f hidden %.2f legs %d" % (m["id"], m["part"], *m["at"], m["gap"], m["through"], m["hidden"], m["apart"]))
    if not named or "write" in sys.argv:            # a beetle's wing cases lie shut on its back: he goes with that, not with their flutter
        cells = ["%s=%s,%g,%g,%g,%d" % (m["id"], re.sub("^(Case|Wing).", "Body", m["part"]), *(round(float(v), 2) + 0.0 for v in m["at"]), m["apart"]) for m in found]
        text = FILM.read_bytes().decode("utf-8")
        if named:
            old = re.search(r"-- SEATS, written by tools/art/raise_seats\.py\r?\n.*?\[\[(.*?)\]\]", text, re.S)[1].split()
            cells = sorted([c for c in old if c.split("=")[0] not in named] + cells, key=lambda c: c.split("=")[0])
        rows = ["\t" + " ".join(cells[i:i + 5]) for i in range(0, len(cells), 5)]
        new, n = re.subn(r"(-- SEATS, written by tools/art/raise_seats\.py\r?\n.*?\[\[\r?\n).*?(\]\])", lambda q: q[1] + "\n".join(rows) + "\n" + q[2], text, flags=re.S)
        assert n == 1, "no table SEATS in " + str(FILM)
        FILM.write_bytes(new.encode("utf-8"))
        print(len(cells), "seats written into", FILM.name)
    if "sheet" in sys.argv:
        for i in range(0, len(found), 36):
            sheet(found[i:i + 36], i // 36 + 1)


if __name__ == "__main__":
    main()
