"""Gives the creatures' wings, tails and arms joints inside: a wing gets an elbow, a wrist and (bats and dragons) a joint for every finger, so that it
folds up along the back; a tail, a tentacle, a fin bends in a wave instead of swinging like a board. Same meshes, same parts, same hinges.
    python tools/creature_bones.py [Id ...] [from=<folder>]
Reads the models as their builders leave them (<folder>/<Id>.glb, .json), writes <folder>/boned/<Id>.glb and .json (which bones a
part has and where; the installer takes these files when they are there and of today) and tests itself: every corner is held by its bones in full, and at
rest nothing moves. After a new skin `python tools/creature_shapes.py` runs this and all else that depends on the shapes."""
import hashlib
import json
import pathlib
import re
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
GAME = ROOT / "assets/models/BeastsVoxel"             # the look that stands in the game, change it when all of another look are in: every tool that reads the meshes of the creatures asks look()
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
A = np.array

# Wings with skins between fingers, as their builders draw the left one (tools/art/beasts/<Id>.py, x out, y back, z up): the part's hinge, the shoulder, the elbow, the
# wrist, the end of every finger from the front to the back, the end of the skin that hangs from the elbow, and of the one at the body
BATS = {
    "NebulaDragon": ((.62, -.75, 4.05), (.45, -.75, 3.85), (2.05, .35, 5.35), (2.75, -.55, 7.05), ((5.35, .75, 8.75), (5.75, 1.95, 6.85), (5.0, 2.95, 5.0), (3.7, 3.35, 3.7)), (1.75, 2.85, 3.35), (.55, 1.9, 3.4)),
    "StormDragon": ((.75, -.55, 3.2), (.55, -.55, 3.05), (1.95, .55, 4.65), (2.95, -.95, 6.25), ((5.45, -.75, 4.85), (5.35, .70, 3.10), (4.45, 1.95, 2.00), (3.10, 2.85, 2.05)), (1.70, 2.90, 2.75), (.80, 1.95, 3.05)),
    "RadarBat": ((.72, .05, 4.02), (.60, .05, 3.95), (2.10, .72, 5.05), (3.10, -.20, 6.40), ((5.75, .50, 6.35), (5.55, 1.20, 4.20), (4.45, 1.65, 2.75), (3.02, 1.75, 2.05)), (1.80, 1.80, 2.35), (.60, .95, 2.40)),
    "HeraldRooster": ((.72, -.05, 4.05), (.72, -.05, 4.05), (1.95, .75, 4.75), (2.55, .15, 6.55), ((4.85, .55, 8.15), (5.35, 1.15, 6.25), (4.75, 1.65, 4.35), (3.55, 1.95, 3.05)), (2.15, 1.75, 2.75), (1.05, 1.55, 2.55)),
    "ParadoxPtero": ((.60, -.55, 5.10), (.45, -.55, 5.05), (2.05, .20, 5.60), (3.00, -.75, 7.05), ((6.90, 1.05, 8.55), (6.10, 2.15, 6.65), (4.85, 2.75, 4.95)), (2.45, 2.65, 3.75), (.70, 1.75, 3.95)),
    "FrostMammoth": ((1.05, -.35, 5.0), (1.05, -.35, 5.0), (2.35, .45, 6.35), (2.75, -.25, 7.95), ((5.25, .95, 8.85), (5.75, 1.95, 7.15), (5.0, 2.75, 5.55)), (2.75, 2.75, 4.75), (1.55, 1.75, 4.45)),
}
WING = re.compile(r"^(Wing|Under|Echo)\d?[LR]$")
LIMP = re.compile(r"^(Tail\w*|TwinTail|Tentacle\d|Plumes|Fluke|Streamers|Ribbon[LR]?|Hair|Fin\d?[LR]|TwinFin[LR])$")


def look(args=None):
    """the folder named with from= (another look with the same parts, e.g. from=assets/models/BeastsMix), else the look in the game"""
    return next((ROOT / a[5:] for a in args or sys.argv if a.startswith("from=")), GAME)


def read(path):
    b = path.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def get(j, blob, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    k = WIDE[a["type"]]
    return np.frombuffer(blob, KIND[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def put(j, blob, x, kind, form, target=None):
    x = np.asarray(x, KIND[kind])
    blob += b"\0" * (-len(blob) % 4)
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": x.nbytes, **({"target": target} if target else {})})
    blob += x.tobytes()
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": kind, "count": len(x) if form != "MAT4" else len(x) // 16, "type": form})
    return len(j["accessors"]) - 1


def write(path, j, blob):
    blob += b"\0" * (-len(blob) % 4)
    j["buffers"] = [{"byteLength": len(blob)}]
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(b"glTF" + struct.pack("<II", 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))


def line_gap(P, a, b):
    """how far each point is from a stretch"""
    d = b - a
    t = np.clip((P - a) @ d / (d @ d), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def echo(points, k):
    """the pale copies behind the Ptero's wings (ParadoxPtero.wing): the same wing, turned and smaller"""
    root, a = A(BATS["ParadoxPtero"][1]), np.radians(-25 - 21 * k)
    return (A(points) - root) * (.96 - .08 * k) @ A(((np.cos(a), 0, np.sin(a)), (0, 1, 0), (-np.sin(a), 0, np.cos(a)))).T + root + (0, .55 + .55 * k, .10)


def bat(pid, side, pivot, scale, copy=None):
    """the joints of a wing with fingers and how far they hold a point -> [(name, parent, place)], weights(P)"""
    mine = lambda p: pivot + scale * A((-side * (p[0] - hinge[0]), p[2] - hinge[2], p[1] - hinge[1]))             # noqa: E731
    hinge, root, elbow, wrist, tips, inner, edge = BATS[pid]
    if copy is not None:
        root, elbow, wrist, *tips, inner, edge = echo([root, elbow, wrist, *tips, inner, edge], copy)
    S, E, W, T, In, Ed = mine(root), mine(elbow), mine(wrist), [mine(t) for t in tips], mine(inner), mine(edge)
    bones = [("E", None, E), *(("F%d" % (i + 1), "E", W) for i in range(len(T))), ("In", None, E)]
    # the stretches each bone holds, 0 = the wing's own part; a finger holds only from a little way out, so that the claws of the wrist go with the forearm
    lines = [(0, S, E), (0, S, Ed), (1, E * .85 + W * .15, W), *((2 + i, W * .86 + t * .14, t) for i, t in enumerate(T)), (2 + len(T), E * .85 + In * .15, In)]

    def weights(P):
        gap = np.full((len(P), len(bones) + 1), 9e9)
        for k, a, b in lines:
            gap[:, k] = np.minimum(gap[:, k], line_gap(P, a, b))
        near = np.sort(gap, 1)
        w = np.clip(1 / (gap + .004 * scale) - 1 / (near[:, 2:3] + .004 * scale), 0, None) ** 1.3          # only the two nearest, and none jumps
        w[np.arange(len(P)), gap.argmin(1)] += 1e-6
        return w / w.sum(1, keepdims=True)
    return bones, weights, {"arm": S, "elbow": E, "wrist": W, "tips": T, "inner": In}


def copy_of(name):
    return None if not name.startswith("Echo") else 1 if "2" in name else 0


def chain(P, pivot, shares, way=None):
    """joints at these shares of a limp part's length, along its middle"""
    s = (P - pivot) @ way if way is not None else np.linalg.norm(P - pivot, axis=1)
    long = np.percentile(s, 98)
    bones = []
    for i, q in enumerate(shares):
        band = np.abs(s - q * long) < .07 * long
        at = (P[band].min(0) + P[band].max(0)) / 2 if way is None and band.sum() > 5 else pivot + (way if way is not None else (P[s > .9 * long].mean(0) - pivot) / long) * q * long
        bones.append((str(i + 1), str(i) if i else None, at))
    soft = .55 * min(np.diff([0, *shares, 1]))

    def weights(Q):
        s = np.clip(((Q - pivot) @ way if way is not None else np.linalg.norm(Q - pivot, axis=1)) / long, 0, 1)
        w = np.zeros((len(Q), len(shares) + 1))
        w[:, 0] = 1
        for i, q in enumerate(shares):
            t = np.clip((s - q) / soft * .5 + .5, 0, 1)
            t = t * t * (3 - 2 * t)
            w[:, i + 1] = w[:, i] * t
            w[:, i] *= 1 - t
        return w
    return bones, weights, long


def make(pid):
    folder = look()
    src, out = folder / f"{pid}.glb", folder / "boned"
    d = json.loads((folder / f"{pid}.json").read_text(encoding="utf-8"))
    j, blob = read(src)
    h, parts = d["height"], {p["name"]: p for p in d["parts"]}
    node = {n["name"]: i for i, n in enumerate(j["nodes"]) if "mesh" in n}
    where = lambda i: A(j["nodes"][i].get("translation", (0, 0, 0)), float) * (-1, 1, -1)                          # noqa: E731  the file's own axes -> the game's
    points = lambda i: get(j, blob, j["meshes"][j["nodes"][i]["mesh"]]["primitives"][0]["attributes"]["POSITION"]).astype(float) * (-1, 1, -1) + where(i)      # noqa: E731
    legs = any(n.startswith("Leg") for n in parts)
    info = {"made_from": hashlib.sha256(src.read_bytes()).hexdigest()[:16], "parts": {}, "hang": {}}
    for name, p in parts.items():
        if p["kind"] != "part" or name not in node:
            continue
        pivot, P = A(p["pivot_roblox"], float), points(node[name])
        side = 1 if pivot[0] < 0 else -1                            # +1 = its left
        if WING.match(name) and p["motion"] == "flap":
            if pid in BATS:
                bones, weigh, _ = bat(pid, side, pivot, d["scale_from_design"], copy_of(name))
            else:
                u = P.mean(0) - pivot
                if np.linalg.norm(np.ptp(P, 0)) < .3 * h or np.linalg.norm(u) < .08 * h:
                    continue
                bones, weigh, _ = chain(P, pivot, (.36, .68), u / np.linalg.norm(u))
        elif name in ("Body", "Twin") and not legs:                 # a fish, a whale: the half behind its fins bends, too
            back = np.percentile(P[:, 2], 99) - pivot[2]
            if back < .24 * h:
                continue
            bones, weigh, _ = chain(P, pivot, (.3, .66), A((0, 0, 1.)))
        elif LIMP.match(name):
            bones, weigh, long = chain(P, pivot, (.34, .67))
            if long < .24 * h:
                continue
        else:
            continue
        with_it = [i for n, i in node.items() if n in (name, "Grey_" + name) or parts.get(n, {}).get("parent") == name and parts[n]["kind"] in ("glow", "face") and parts[n]["motion"] in ("glow", "follow", "none")]
        base = len(j["nodes"])
        gl = lambda q: [round(float(x), 6) for x in A(q) * (-1, 1, -1)]                                          # noqa: E731
        at = {None: pivot, **{b[0]: b[2] for b in bones}}
        index = {None: base, **{b[0]: base + 1 + i for i, b in enumerate(bones)}}
        j["nodes"].append({"name": name + "_0", "translation": gl(pivot), "children": [index[b[0]] for b in bones if b[1] is None]})
        for b in bones:
            j["nodes"].append({"name": f"{name}_{b[0]}", "translation": gl(b[2] - at[b[1]]), **({"children": c} if (c := [index[q[0]] for q in bones if q[1] == b[0]]) else {})})
        order = [None, *(b[0] for b in bones)]
        skins = {}
        for i in with_it:
            q = where(i)
            key = tuple(np.round(q, 5))
            if key not in skins:
                inv = np.tile(np.eye(4), (len(order), 1, 1))
                for k, b in enumerate(order):
                    inv[k, :3, 3] = (q - at[b]) * (-1, 1, -1)
                skins[key] = len(j.setdefault("skins", []))
                j["skins"].append({"name": "A_" + name, "joints": [index[b] for b in order], "inverseBindMatrices": put(j, blob, inv.transpose(0, 2, 1).ravel(), 5126, "MAT4")})
            for prim in j["meshes"][j["nodes"][i]["mesh"]]["primitives"]:
                Q = get(j, blob, prim["attributes"]["POSITION"]).astype(float) * (-1, 1, -1) + q
                w = weigh(Q)
                best = np.argsort(-w, 1)[:, :4]
                best = np.pad(best, ((0, 0), (0, 4 - best.shape[1])))
                v = np.take_along_axis(w, best, 1)
                v[:, w.shape[1]:] = 0
                v /= v.sum(1, keepdims=True)
                assert np.isfinite(v).all() and abs(v.sum(1) - 1).max() < 1e-6 and best.max() < len(order), (pid, name)
                prim["attributes"]["JOINTS_0"] = put(j, blob, np.where(v > 0, best, 0), 5121, "VEC4", 34962)
                prim["attributes"]["WEIGHTS_0"] = put(j, blob, v, 5126, "VEC4", 34962)
            j["nodes"][i]["skin"] = skins[key]
        # Blender's own files hold a skin's meshes and its first joint under one node; Roblox reads that
        roots = j["scenes"][0]["nodes"]
        for i in with_it:
            roots.remove(i)
        j["nodes"].append({"name": "A_" + name, "children": [*with_it, base]})
        roots.append(len(j["nodes"]) - 1)
        for n, q in parts.items():                                                                              # what hangs on it goes with the bone that holds its hinge
            if q["parent"] == name and q["kind"] == "part" and (k := int(weigh(A([q["pivot_roblox"]], float))[0].argmax())):
                info["hang"][n] = f"{name}_{order[k]}"
        info["parts"][name] = [{"name": f"{name}_{b[0]}", "up": f"{name}_{b[1]}" if b[1] else None, "at": [round(float(x), 4) for x in b[2]]} for b in bones]
    if info["parts"]:
        out.mkdir(exist_ok=True)
        write(out / f"{pid}.glb", j, blob)
        (out / f"{pid}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    else:                                                       # it has no limp part any more: the file of its last shape would stop the install
        for e in ("glb", "json"):
            (out / f"{pid}.{e}").unlink(missing_ok=True)
    return pid, {n: len(b) for n, b in info["parts"].items()}


def closed(pid, folder):
    """for the far twins (tools/art/beast_far.py): what closes the wings of one that stands or walks -> f(part, points in the game's axes) -> points, or None"""
    text = (ROOT / "src/client/Pets/WingFolds.luau").read_text(encoding="utf-8")
    row = re.search(r"(?m)^\t%s = \{(.*)\},$" % pid, text)
    home = re.search(r'(?m)^\t%s = \{ "\w+", "(\w+)"' % pid, (ROOT / "src/client/Pets/Bodies.luau").read_text(encoding="utf-8"))
    if not row or not home or home[1] == "hover":
        return None
    turns = {m[1]: [float(x) for x in m[2].split(",")] for m in re.finditer(r"(\w+) = \{ ([^}]*) \}", row[1])}
    d = json.loads((folder / f"{pid}.json").read_text(encoding="utf-8"))
    parts = {p["name"]: p for p in d["parts"]}

    def about(at, t):
        ax, an = A(t[:3]) / np.linalg.norm(t[:3]), t[3]
        K = A(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)))
        M = np.eye(4)
        M[:3, :3] = np.eye(3) + np.sin(an) * K + (1 - np.cos(an)) * K @ K
        M[:3, 3] = at - M[:3, :3] @ at
        return M

    def move(name, P):
        wing = name
        while wing and wing not in turns:
            wing = parts[wing]["parent"] if wing in parts else None
        if not wing:
            return P
        pivot = A(parts[wing]["pivot_roblox"], float)
        own = about(pivot, turns[wing])
        if pid not in BATS:
            return P @ own[:3, :3].T + own[:3, 3]
        bones, weigh, _ = bat(pid, 1 if pivot[0] < 0 else -1, pivot, d["scale_from_design"], copy_of(wing))
        M = {None: own}
        for b, up, at in bones:
            M[b] = M[up] @ about(at, turns[f"{wing}_{b}"])
        w = weigh(P)
        return sum(w[:, [k]] * (P @ m[:3, :3].T + m[:3, 3]) for k, m in enumerate(M.values()))
    return move


def gaze(pid, parts):
    """eyes that can look (the parts Eye<L|R><n> of the cube look) -> {part: (its slide when it looks right, its slide when it looks up)}, in studs of the file: as
    far as the hole it lies in has room, a little even where it fills it. The hole is as large as its closed lid; an eye alone in the middle has two half lids"""
    out = {}
    if not any(re.fullmatch(r"Eye[LR]\d?", p["name"]) and p["kind"] == "face" for p in parts):
        return out
    j, blob = read(look() / f"{pid}.glb")
    node = {n["name"]: n for n in j["nodes"] if "mesh" in n}

    def corners(name, what="POSITION"):
        n = node[name]
        v = [get(j, blob, q["attributes"][what]) for q in j["meshes"][n["mesh"]]["primitives"]]
        return np.concatenate(v).astype(float) * (-1, 1, -1) + A(n.get("translation", (0, 0, 0)), float) * (-1, 1, -1) if what == "POSITION" else np.concatenate(v)[:, :3]
    for p in parts:
        name = p["name"]
        if not re.fullmatch(r"Eye[LR]\d?", name) or p["kind"] != "face":
            continue
        E, other = corners(name), ("R" if name[3] == "L" else "L") + name[4:]
        mid = (E.min(0) + E.max(0)) / 2
        n = np.linalg.svd(E - E.mean(0), full_matrices=False)[2][2]                      # the eye is flat: out of its face
        light = corners(name, "COLOR_0").sum(1)
        shine = E[light > .97 * light.max()]                                                             # its points of light lie on top
        n *= np.sign((shine.mean(0) - E.mean(0)) @ n)
        lids = [q for q in ("Lid" + name[3:], *(["Lid" + other] if "Eye" + other not in node else [])) if q in node]
        L = np.concatenate([corners(q) for q in lids]) if lids else E                                    # one without lids: the little slide that every eye has
        ways = []
        for t in (A((-n[2], 0, n[0])), A((0, 1, 0)) - n * n[1]):                                        # as it turns to its right, as it turns up
            t /= np.linalg.norm(t)
            e, l = (E - mid) @ t, (L - mid) @ t
            ways.append([round(float(x), 4) for x in t * np.clip(min(l.max() - e.max(), e.min() - l.min()) / np.ptp(e), .06, .2) * np.ptp(e)])
        out[name] = tuple(ways)
    return out


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("from=")]
    pets = names or sorted(p.stem for p in look().glob("*.glb") if not p.stem.startswith("WinterEgg"))
    with ThreadPoolExecutor(8) as pool:
        got = list(pool.map(make, pets))
    for pid, n in got if names else ():
        print(pid, n)
    print(sum(1 for _, n in got if n), "creatures with joints inside,", sum(sum(n.values()) for _, n in got), "bones")


if __name__ == "__main__":
    main()
