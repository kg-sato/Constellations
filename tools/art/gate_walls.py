"""gate_walls (owner, 2026-12-26: "make the sections where you transition from one biome to another covered, so basically you cant see
the next section unless its through the portal"): the end of a section, one wall across the corridor with the gate in its middle.
    "<blender 4.3.exe>" -b --factory-startup -t 4 -P tools/art/gate_walls.py -- [gate 2..16 ...] [views] [draft]
Writes assets/models/GateWalls/GateWall_<gate>.glb and gate_walls.json, checks them, and with "views" paints
qa/gates1227/draft_<gate>.png: the flight view 300 studs before the gate, in the section's own light. draft = without the soft
light, only to look at.

The wall before gate z is made of the blocks of section z - 1's own wall (section_walls.py), so it has its matter, its colours and
its trees, towers and craters. What is done to them here:
  * the gate's outline is read from its own model: its opening is cut out, the wall ends inside the gate's frame, and round the
    frame it stands back, then comes forward in steps toward the side walls;
  * beyond the ends of the section's wall its blocks go on mirrored, below its foot the lowest row goes on down through the floor;
  * where its skyline is low, plain rock fills it up, so nothing of the next section looks over it; the back is plain blocks.
A wall is built in the game's studs, in the gate's own frame: CorridorMath.frameAt(StartS) turned half round about its up axis is
where its origin belongs ("at" in the JSON = the middle of the mesh from there)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import section_walls as W  # noqa: E402
import relight  # noqa: E402

OUT = os.path.join(W.ROOT, "assets", "models", "GateWalls")
QA = os.path.join(W.ROOT, "qa", "gates1227")
MAX_TRIS = 9000         # each of the two halves of a wall, soft light baked in
CELL = (5.0, 3.0, 6.0)  # studs of one block of the grid: across, along the route, up
BACK = 14               # the wall's back stands this far behind the gate's middle
WIDE, LOW, HIGH = 66, 62, 56  # blocks from the flight line to the side, down, and up to where the skyline has to reach
MORE = {2: 24}          # blocks more on the right: Breeze Valley has no side wall there (its temple stands behind), the ridge runs out by itself
SCALE = {2: 1.390, 3: 1.337, 4: 1.448, 5: 1.511, 6: 1.390, 7: 1.390, 8: 1.390, 9: 1.448, 10: 1.390, 11: 1.337}  # Corridor.luau FitWidth
SILL = {8: -62, 13: -74}  # these two gates stand on legs: the wall is their threshold, so many studs below the flight line

# gate: (which place of the section's wall lies on the flight line (x, z in its studs), plain rock, what lies on top of it)
SPEC = {
    2: ((0, 95), "Rock", "Grass"), 3: ((-32, 100), "Lilac", "White"), 4: ((0, 100), "Basalt", "Moss"), 5: ((0, 100), "HullD", "Hull"),
    6: ((0, 100), "MoonM", "MoonL"), 7: ((0, 135), "Rock", "Cap"), 8: ((0, 95), "Rock", "Ash"), 9: ((0, 110), "IceM", "Snow"),
    10: ((0, 100), "SlateD", "Deck"), 11: ((0, 150), "Rock", "RockL"), 12: ((0, 130), "Marble", "Gold"), 13: ((0, 120), "Marble", "Step"),
    14: ((0, 100), "Ochre", "Bone"), 15: ((0, 105), "Bark", "Moss"), 16: ((0, 80), "Rock", "Shell"),
}

RAINBOW = {"R0", "R1", "R2", "R3", "R4", "R5"}
DROP = {  # what the gate would leave only scraps of: (x, d = studs before the back, z in the section's wall, colour) -> away with it
    3: lambda x, d, z, key: key in RAINBOW and x < 70,
    12: lambda x, d, z, key: abs(x) < 50 and z < 226 and key in {"Gold", "GoldD", "Statue", "Face", "Blue", "Rose"},
    13: lambda x, d, z, key: abs(x) < 22 and 30 < z < 100 and d > 25,
}


def outline(z):
    """the gate as seen from the route, a grid of studs [y + 200, x + 200] -> (its frame, its opening)"""
    j, blob = relight.read(os.path.join(W.ROOT, "assets", "models", "Vox", "corridor", "ArchGate_%d.glb" % z))
    solid = np.zeros((400, 400), bool)
    gy, gx = np.mgrid[0:400, 0:400] - 199.5
    for m in j["meshes"]:
        for q in m["primitives"]:
            v, f = relight.get(j, blob, q["attributes"]["POSITION"]), relight.get(j, blob, q["indices"]).astype(int).reshape(-1, 3)
            v = v * SCALE.get(z, 1) * (-1, 1, 1)  # the game turns a file half round
            for a, b, c in v[f][:, :, :2]:
                x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) + 199
                x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 201
                X, Y = gx[y0:y1, x0:x1], gy[y0:y1, x0:x1]
                e = [(q_[0] - p[0]) * (Y - p[1]) - (q_[1] - p[1]) * (X - p[0]) for p, q_ in ((a, b), (b, c), (c, a))]
                solid[y0:y1, x0:x1] |= (np.minimum.reduce(e) >= 0) | (np.maximum.reduce(e) <= 0)
    shut = solid.copy()
    if z in SILL:
        shut[:200 + SILL[z]] = True
    hole, new = np.zeros_like(solid), np.zeros_like(solid)
    new[200, 200] = True
    while new.any():
        hole |= new
        grown = np.zeros_like(new)
        grown[1:] |= new[:-1]
        grown[:-1] |= new[1:]
        grown[:, 1:] |= new[:, :-1]
        grown[:, :-1] |= new[:, 1:]
        new = grown & ~hole & ~shut
    assert not (hole[0].any() or hole[:, 0].any()), "gate %d is open" % z
    run = lambda a, ax, way: np.flip(np.maximum.accumulate(np.flip(a, ax), ax), ax) if way else np.maximum.accumulate(a, ax)  # noqa: E731
    return solid, hole | (run(hole, 0, 0) & run(hole, 0, 1) & run(hole, 1, 0) & run(hole, 1, 1))  # (what hangs in the opening is opening)


def reach(mask, cols):
    """how many studs each block of the wall is away from the mask's nearest stud"""
    ys, xs = np.nonzero(mask[::4, ::4])
    pts = np.c_[xs * 4 - 198, ys * 4 - 198].astype(np.float32)
    mid = np.stack(np.meshgrid((np.arange(cols) - WIDE + .5) * CELL[0], (np.arange(-LOW, 80) + .5) * CELL[2], indexing="ij"), -1).reshape(-1, 2).astype(np.float32)
    out = np.concatenate([np.sqrt(((m[:, None] - pts) ** 2).sum(-1)).min(1) for m in np.array_split(mid, 40)])
    return out.reshape(cols, LOW + 80)


def solids(extra):
    """the wall's loose solids, each as a list of its (corners, key)"""
    up = list(range(len(extra)))

    def root(i):
        while up[i] != i:
            i = up[i]
        return i
    seen = {}
    for i, (co, _) in enumerate(extra):
        for p in co:
            q = tuple(round(a, 3) for a in p)
            up[root(i)] = root(seen.setdefault(q, i))
    out = {}
    for i, f in enumerate(extra):
        out.setdefault(root(i), []).append(f)
    return list(out.values())


def assemble(z):
    """-> a section_walls.Wall whose grid is the finished wall: block (i, j, k) lies at x = i * 5, z = (k - LOW) * 6 studs"""
    (cx, cz), rock, cap = SPEC[z]
    own = W.REG[next(k for k, v in W.REG.items() if v["section"] == z - 1)]
    src = own["build"]()
    col = {}
    drop = DROP.get(z, lambda *_: False)
    for (i, j, k), key in src.merged().cells.items():
        if not drop(i * 2.5, -j * 2.5, k * 2.5, key):
            col.setdefault((i, k), {})[-j] = key
    c0, a = round(cx / 2.5), round(cz / 2.5)
    solid, hole = outline(z)
    hole[154:246, 96:304] = True  # the flight window and 4 studs round it stay free, also where the gate's round corners reach into it
    cols = 2 * WIDE + MORE.get(z, 0)
    frame = reach(solid | hole, cols)
    open_ = np.zeros((cols, LOW + 80), bool)
    for i in range(cols):
        for k in range(LOW + 80):
            x, y = round((i - WIDE) * CELL[0]) + 200, round((k - LOW) * CELL[2]) + 200
            open_[i, k] = 0 <= x < 396 and 0 <= y < 395 and hole[max(0, y - 1):y + 7, max(0, x - 1):x + 6].any()
    w = W.Wall({})
    w.pal = src.pal
    v = w.grid(2.5)
    front, shift = {}, {}
    for i in range(cols):
        i0 = i - WIDE + c0
        i0 = -105 - i0 if i0 < -52 else 103 - i0 if i0 > 51 else i0
        out = max(0, i - 2 * WIDE + 8) // 4 * 4  # blocks into the end that runs out by itself
        hidden = abs(i - WIDE + .5) * CELL[0] > 250 and not (z in MORE and i > WIDE)  # behind the side walls
        fill = LOW + HIGH + int(8 * W.hsh(z, (i + 3) // 7, 1)) + int(3 * W.hsh(z, i // 3, 2))
        for k in range(LOW + 80):
            if open_[i, k] or out and not max(0, out - 16) * 1.8 + 3 * W.hsh(z, i // 4, 5) <= k < fill + 6 - out * 1.8:
                continue
            c = col.get((i0, max(0, k - LOW + a)), {})
            c = dict(c) if k - LOW + a < 120 and not hidden and k > LOW - 36 else {}
            x, y, r = abs(i - WIDE + .5) * CELL[0], (k - LOW + .5) * CELL[2], frame[i, k]
            rough = 7 * W.hsh(z, i // 4, k // 4, 3)  # the steps round the gate do not follow it like a ruler
            most = 6 if r < 7 else 11 if r < 18 + rough else 17 if r < 38 + rough else 99
            push = 0 if most < 99 else 10 if x > 195 else 4 if x > 160 else 0
            if most == 99 and y < -90 and x > 165:
                push += 6
            if c or k < fill:
                if k < fill:
                    least = 6 if most < 99 else 40 if y < -216 and x > 150 else 14 if hidden or k <= LOW - 36 else 7 + int(3 * W.hsh(z, i // 5, k // 5, 4))
                    top = k + 1 >= fill
                    for d in range(1, max(max(c, default=0), least) + 1):
                        c.setdefault(d, cap if top else rock)
                    back = 3 if most == 6 else int(4 * W.hsh(z, i // 9, k // 7, 6))  # behind: big plain blocks, a niche for the gate
                    c = {d: rock if d == back + 1 else q for d, q in c.items() if d > back}
                c = {**{d: rock for d in range(1, push + 1)}, **{d + push: q for d, q in c.items()}} if push else c
                c = {d: q for d, q in c.items() if d <= min(most, 40)}
                if not c:
                    continue
                front[(i, k)], shift[(i, k)] = max(c), (push, most)
                for d, q in c.items():
                    v.cells[(i - WIDE, -d, k)] = q
    todo = [(-WIDE, -1, 0)]  # what the cuts left hanging in the air goes: only blocks that hold on to the foot stay
    fast = {todo[0]: v.cells[todo[0]]}
    while todo:
        i, j, k = todo.pop()
        for q in ((i + 1, j, k), (i - 1, j, k), (i, j + 1, k), (i, j - 1, k), (i, j, k + 1), (i, j, k - 1)):
            if q in v.cells and q not in fast:
                fast[q] = v.cells[q]
                todo.append(q)
    v.cells = fast
    kept = []
    for s in solids(src.extra):
        if drop(*(s[0][0][0][q] * (-1 if q == 1 else 1) for q in range(3)), s[0][1]):
            continue
        s = [([(p[0] - 2.5 * c0, p[1], p[2] + 2.5 * (LOW - a)) for p in co], key) for co, key in s]
        ps = [p for co, _ in s for p in co]
        at = {(math.floor(p[0] / 2.5) + WIDE, math.floor(p[2] / 2.5)) for p in ps + [tuple(sum(q) / len(ps) for q in zip(*ps))]}
        if any(q not in shift and (not (0 <= q[0] < cols and 0 <= q[1] < LOW + 80) or open_[q]) or q in shift and shift[q][1] < 99 for q in at):
            continue
        push = max((shift[q][0] for q in at if q in shift), default=0)
        s = [([(p[0], p[1] - 2.5 * push, p[2]) for p in co], key) for co, key in s]
        ps = np.array([p for co, _ in s for p in co])
        held = any(-p[1] / 2.5 < front.get((math.floor(p[0] / 2.5) + WIDE, math.floor(p[2] / 2.5)), -9) + .02 for p in ps)
        kept.append([s, ps.min(0) - .5, ps.max(0) + .5, held])
    on = True
    while on:  # a solid stays if it stands on the wall, or on one that stays
        on = False
        for q in kept:
            if not q[3] and any(o[3] and (o[1] <= q[2]).all() and (o[2] >= q[1]).all() for o in kept):
                q[3] = on = True
    w.extra = [f for q in kept if q[3] for f in q[0]]
    return w, own


def build(z, draft=False):
    w, own = assemble(z)
    main, glow, bad = w.faces(2.5 * (WIDE + MORE.get(z, 0)), True)
    name = "GateWall_%d" % z
    game = lambda f: [(tuple((p[0] / 2.5 * CELL[0], p[1] / 2.5 * CELL[1] + BACK, (p[2] / 2.5 - LOW) * CELL[2]) for p in co), c) for co, c in f]  # noqa: E731
    W.A.begin()
    main, half = game(main), lambda f: sum(p[0] for p in f[0]) < 0  # noqa: E731
    parts = {name + "L": W.Shell([f for f in main if half(f)]), name + "R": W.Shell([f for f in main if not half(f)])}
    if glow:
        parts[name + "Glow"] = W.Shell(game(glow))
    obs, info = W.VM.finish_multi(name, parts, False)
    os.makedirs(OUT, exist_ok=True)
    glb = os.path.join(OUT, name + ".glb")
    W.VM.export_multi(obs, glb)
    raw = info["parts"][name + "L"] + info["parts"][name + "R"]
    print("RAW", name, info["parts"], "wrong way round", bad, flush=True)
    if not draft:
        relight.light = W.washed
        relight.relight(glb, glb, max(1, 13000 / raw))
    j = relight.read(glb)[0]
    tris = {m["name"]: sum(j["accessors"][q["indices"]]["count"] // 3 for q in m["primitives"]) for m in j["meshes"]}
    o = info["offset"]
    row = {"tris": tris,
           "size": [info["size"][0], info["size"][2], info["size"][1]], "at": [-o[0], o[2], o[1]],
           "centres": info["centres"], "glow_color": list(own["glow"]) if glow else None, "bad_normals": bad}
    path = os.path.join(OUT, "gate_walls.json")
    data = json.load(open(path)) if os.path.exists(path) else {}
    data[name] = row
    with open(path, "w") as f:
        json.dump({k: data[k] for k in sorted(data, key=lambda q: int(q.split("_")[1]))}, f, indent=1)
    print("BUILT", name, row, flush=True)
    return bad == 0 and max(tris.values()) <= MAX_TRIS


def place(z, scale=1.0, turn=0.0, at=(0, 0, 0)):
    """a model in the frame of gate z -> its place in Blender"""
    s = W.at(W.spans()[z - 1][0])
    return W.TO_BLENDER @ W.look_at(s, s + W.ALONG, W.ABOVE) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Translation(at) @ Matrix.Diagonal((scale,) * 3 + (1,)) @ W.FROM_FILE


def view(z, before=300):
    data = json.load(open(os.path.join(OUT, "gate_walls.json")))["GateWall_%d" % z]
    walls = {v["section"]: k for k, v in W.REG.items()}
    put = [(os.path.join(W.OUT, walls[q] + ".glb"), W.REG[walls[q]]["glow"], W.stands(q)) for q in (z - 1, z)]
    put.append((os.path.join(W.ROOT, "assets", "models", "Vox", "corridor", "ArchGate_%d.glb" % z), None, [place(z, SCALE.get(z, 1))]))
    put.append((os.path.join(OUT, "GateWall_%d.glb" % z), data["glow_color"], [place(z, 1, math.pi, data["at"])]))
    s = W.spans()[z - 1][0] - before
    os.makedirs(QA, exist_ok=True)
    pic = W.shot(put, W.LOOK[z - 1], W.look_at(W.at(s - 21, 0, 6.25), W.at(s + 30)), W.sky_png(z - 1, "b"), 960, 540)[0]
    W.write_png(pic, os.path.join(QA, "draft_%d.png" % z))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    gates = [int(a) for a in args if a.isdigit()] or list(SPEC)
    good = [z for z in gates if "look" in args or build(z, "draft" in args)]
    if "views" in args:
        for z in gates:
            view(z)
    print("SUMMARY good", good, "not", sorted(set(gates) - set(good)))
    if len(good) < len(gates):
        raise SystemExit(1)
