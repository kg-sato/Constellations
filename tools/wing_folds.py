"""How each creature's wings lie when they are closed: looks at the models (assets/models/Beasts), tries thousands of turns of every wing about its
hinge and keeps the one that lies closest along the flank without going through the body or into the ground, leading edge up, tip to the back.
    python tools/wing_folds.py [Id ...]        writes src/client/Pets/WingFolds.luau (all) or only prints (some)
Run it again after the models got a new skin. Pets/PetBody reads the turns; a creature that is not in the list folds by PetBody's own guess."""
import json
import pathlib
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
BEASTS = ROOT / "assets/models/Beasts"
WING = re.compile(r"^(Wing|Under|Echo)\d?[LR]$|^(Wing|Echo)\d[LR]$")
SOLID = re.compile(r"^(Body|Neck\d?|Chest|Head|Leg|Shin|Mane|Shell|Coil|Tail|Belly|Cloak|Ruff)")
CLOSED = {"HerculesBeetle"}                                                             # drawn with its wing cases shut
FLAT_BACK = {"CloverLadybug", "AmbrosiaBee", "ZephyrDragonfly", "LeafsailAnt", "LanternFirefly", "SunScarab", "PhotonMantis", "NovaCaterpillar"}  # an insect lays them on its back


def meshes(path):
    """name -> (points, triangles) in the frame of the game: studs of the file, Y up, the creature looks to -Z"""
    f = path.read_bytes()
    n = struct.unpack("<I", f[12:16])[0]
    j, b = json.loads(f[20:20 + n]), f[28 + n:]

    def read(i, kind, width):
        a, v = j["accessors"][i], j["bufferViews"][j["accessors"][i]["bufferView"]]
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        size = np.dtype(kind).itemsize * width
        step = v.get("byteStride", size)
        raw = np.frombuffer(b, np.uint8, count=step * (a["count"] - 1) + size, offset=at)
        rows = np.lib.stride_tricks.as_strided(raw, (a["count"], size), (step, 1))
        return np.frombuffer(rows.tobytes(), kind).reshape(a["count"], width)

    out = {}
    for node in j["nodes"]:
        if "mesh" not in node:
            continue
        P, T, base = [], [], 0
        for p in j["meshes"][node["mesh"]]["primitives"]:
            v = read(p["attributes"]["POSITION"], "<f4", 3) + np.array(node.get("translation", (0, 0, 0)))
            kind = {5121: "u1", 5123: "<u2", 5125: "<u4"}[j["accessors"][p["indices"]]["componentType"]]
            P.append(v * (-1, 1, -1))
            T.append(read(p["indices"], kind, 1).reshape(-1, 3).astype(int) + base)
            base += len(v)
        out[node["name"]] = (np.concatenate(P), np.concatenate(T))
    return out


def spread(P, T, count, rng):
    """points all over a surface"""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) + 1e-12
    t = rng.choice(len(T), count, p=area / area.sum())
    u, v = rng.random((2, count, 1))
    flip = u + v > 1
    u, v = np.where(flip, 1 - u, u), np.where(flip, 1 - v, v)
    return a[t] + u * (b[t] - a[t]) + v * (c[t] - a[t])


def axis_angle(R):
    an = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if an < 1e-4:
        return np.array((0, 1, 0)), 0
    if an > 3.1:
        w, v = np.linalg.eigh((R + R.T) / 2)
        ax = v[:, -1]
        s = np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]))
        return ax * (1 if ax @ s >= 0 else -1), an
    return np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1])) / (2 * np.sin(an)), an


def frame(u, n):
    u = u / np.linalg.norm(u)
    n = n - u * (n @ u)
    n /= np.linalg.norm(n)
    return np.stack((u, n, np.cross(u, n)), 1)


def fold(pid):
    rng = np.random.default_rng(1)
    d = json.loads((BEASTS / f"{pid}.json").read_text(encoding="utf-8"))
    M, h = meshes(BEASTS / f"{pid}.glb"), d["height"]
    parts = {p["name"]: p for p in d["parts"]}
    wings = [n for n in parts if WING.match(n) and parts[n]["motion"] == "flap"]
    wings.sort(key=lambda n: (n.startswith("Under") or "2" in n, n))
    if not wings or pid in CLOSED:
        return pid, {}

    def belongs(n, to):
        while n and n in parts:
            if n == to:
                return True
            n = parts[n]["parent"]
        return False

    solid = [spread(*M[n], 5000, rng) for n in M if n in parts and SOLID.match(n)]
    cell = .035 * h
    out = {}
    for side in (-1, 1):
        S = np.concatenate(solid)
        S = S[S[:, 0] * side > -.02 * h]
        half = {}
        for y, z, x in zip((S[:, 1] // cell).astype(int), (S[:, 2] // cell).astype(int), S[:, 0] * side):
            half[y, z] = max(half.get((y, z), 0), x)
        ys, zs = [k[0] for k in half], [k[1] for k in half]
        y0, z0 = min(ys), min(zs)
        grid = np.full((max(ys) - y0 + 1, max(zs) - z0 + 1), -1.)
        for (y, z), x in half.items():
            grid[y - y0, z - z0] = x
        back, top = np.percentile(S[:, 2], 97), M["Body"][0][:, 1].max() if "Body" in M else np.percentile(S[:, 1], 80)
        for name in [n for n in wings if np.sign(parts[n]["pivot_roblox"][0] or 1) == side]:
            hinge = np.array(parts[name]["pivot_roblox"])
            own = [n for n in M if n in parts and belongs(n, name)]
            W = np.concatenate([spread(*M[n], 260 if n == name else 60, rng) for n in own]) - hinge
            span = W[:260].mean(0)
            long = np.percentile(np.linalg.norm(W, axis=1), 97)
            u = span / np.linalg.norm(span)
            flat = W[:260] - np.outer(W[:260] @ u, u)
            w, v = np.linalg.eigh(flat.T @ flat)
            n = v[:, 1] if w[0] < 1e-9 * w[2] or abs(v[:, 0] @ u) > .7 else v[:, 0]             # the thin way through it
            lead = np.cross(n, u)
            lead *= 1 if lead @ (0, .6, -1) >= 0 else -1                                      # its front edge
            free = np.linalg.norm(W, axis=1) > .2 * long
            rest = frame(u, n)

            def cost(R):
                Q = W @ R.T + hinge
                x = Q[:, 0] * side
                iy, iz = (Q[:, 1] // cell).astype(int) - y0, (Q[:, 2] // cell).astype(int) - z0
                inside = (iy >= 0) & (iy < grid.shape[0]) & (iz >= 0) & (iz < grid.shape[1])
                wide = np.where(inside, grid[np.clip(iy, 0, grid.shape[0] - 1), np.clip(iz, 0, grid.shape[1] - 1)], -1)
                deep = np.where(wide > 0, np.clip(wide - x, 0, .5 * h), np.clip(-x, 0, None)) * free
                gap = np.clip(x - np.where(wide > 0, wide, 0), 0, None)
                an = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
                low = np.clip(.05 * h - Q[:, 1], 0, None)
                high = np.clip(Q[:, 1] - top - .06 * h, 0, None)
                up = (R @ lead)[1]
                c = 9 * deep.mean() / h + 2.2 * gap.mean() / h + 1.2 * np.percentile(x, 95) / h + 30 * low.mean() / h + 6 * high.mean() / h
                c += .3 * np.clip(Q[:, 2] - back, 0, None).mean() / h + 1.5 * np.clip(-(Q[:, 2] - hinge[2]) - .1 * h, 0, None).mean() / h
                if pid in FLAT_BACK:
                    return c + .03 * an - .12 * abs((R @ n)[1])
                return c + .05 * an - .16 * up

            best = (cost(np.eye(3)), np.eye(3))
            for yaw in np.radians((0, 12, 25, 40)):
                for rise in np.radians((-60, -45, -30, -18, -8, 2, 14, 28, 45)):
                    to = np.array((side * np.sin(yaw) * np.cos(rise), np.sin(rise), np.cos(yaw) * np.cos(rise)))
                    for roll in np.radians(range(0, 360, 20)):
                        a = np.cross(to, (0, 1, 0))
                        a /= np.linalg.norm(a)
                        R = frame(to, a * np.cos(roll) + np.cross(to, a) * np.sin(roll)) @ rest.T
                        c = cost(R)
                        if c < best[0]:
                            best = (c, R)
            for step in (.16, .08, .04):
                for _ in range(120):
                    r = rng.normal(size=3) * step
                    a = np.linalg.norm(r)
                    K = np.array(((0, -r[2], r[1]), (r[2], 0, -r[0]), (-r[1], r[0], 0))) / a
                    R = (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K) @ best[1]
                    c = cost(R)
                    if c < best[0]:
                        best = (c, R)
            twin = name[:-1] + ("R" if name[-1] == "L" else "L")
            if twin in out and np.allclose(np.array(parts[twin]["pivot_roblox"]) * (-1, 1, 1), hinge, atol=.03 * h):
                a = out[twin]
                ax, an = np.array((a[0], -a[1], -a[2])), a[3]
            else:
                ax, an = axis_angle(best[1])
            out[name] = [round(float(x), 3) for x in (*ax, an)]
            K = np.array(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)))
            R = np.eye(3) + np.sin(an) * K + (1 - np.cos(an)) * K @ K
            Q = W @ R.T + hinge                                                                 # the next one lies over it
            for y, z, x in zip((Q[:, 1] // cell).astype(int) - y0, (Q[:, 2] // cell).astype(int) - z0, Q[:, 0] * side):
                if 0 <= y < grid.shape[0] and 0 <= z < grid.shape[1]:
                    grid[y, z] = max(grid[y, z], x)
    return pid, out


def main():
    pets = sys.argv[1:] or sorted(p.stem for p in BEASTS.glob("*.json") if "parts" in json.loads(p.read_text(encoding="utf-8")) and (BEASTS / f"{p.stem}.glb").exists())
    with ProcessPoolExecutor(8) as pool:
        got = {p: w for p, w in pool.map(fold, pets) if w}
    rows = "".join("\t%s = { %s },\n" % (p, ", ".join("%s = { %s }" % (n, ", ".join("%g" % x for x in w[n])) for n in sorted(w))) for p, w in got.items())
    if sys.argv[1:]:
        print(rows)
        return
    (ROOT / "src/client/Pets/WingFolds.luau").write_text(
        "--!strict\n-- Written by tools/wing_folds.py from the models, do not edit: how each creature's wings lie when they are closed. Wing = its turn about its\n"
        "-- hinge: the axis (x, y, z) and the angle in radians. Pets/PetBody closes them with it.\nreturn {\n" + rows + "} :: { [string]: { [string]: { number } } }\n", encoding="utf-8", newline="\n")
    print(len(got), "creatures with wings")


if __name__ == "__main__":
    main()
