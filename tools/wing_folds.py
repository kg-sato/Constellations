"""How each creature's wings lie when they are closed: looks at the models, tries thousands of turns of every wing about its
hinge and keeps the one that lies closest along the flank without going through the body or into the ground, leading edge up, tip to the back.
A bat's or a dragon's wing (creature_bones.BATS) folds up instead: the arm back, the forearm forward again, the fingers together along the back.
    python tools/wing_folds.py [Id ...] [write] [from=<folder>]        writes src/client/Pets/WingFolds.luau; with Ids it only prints theirs, with Ids and write it renews their rows
Run it again after the models got a new skin. Pets/PetBody reads the turns; a creature that is not in the list folds by PetBody's own guess."""
import json
import pathlib
import re
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import creature_bones as B

ROOT = pathlib.Path(__file__).resolve().parents[1]
BEASTS = B.GAME
LOOK = B.look()                                                                         # who has no model there keeps the wings of the game
WING = re.compile(r"^(Wing|Under|Echo)\d?[LR]$|^(Wing|Echo)\d[LR]$")
SOLID = re.compile(r"^(Body|Neck\d?|Chest|Head|Leg|Shin|Mane|Shell|Coil|Tail|Belly|Cloak|Ruff)")
CLEAR = {"AngelCapybara"}                                                               # corners of its blocks looked through the feathers: its wing lies a little farther out, clear of all of them
CLOSED = {"HerculesBeetle"}                                                             # drawn with its wing cases shut
HAND = {"SunScarab": {"WingL": [.547, .699, -.460, 2.226], "WingR": [.547, -.699, .460, 2.226]}}   # laid by hand: hidden under the cases of its dome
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


def turn_of(ax, an):
    K = np.array(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)))
    return np.eye(3) + np.sin(an) * K + (1 - np.cos(an)) * K @ K


def bat_fold(pid, name, side, P, hinge, scale, h, grid, cell, y0, z0, body, rng):
    """the turns of a wing with fingers: the part's own and, on top of it, those of its bones"""
    bones, weigh, J = B.bat(pid, side, hinge, scale, B.copy_of(name))
    P = P[rng.choice(len(P), min(len(P), 700), replace=False)]
    w = weigh(P)
    n0 = np.linalg.svd(np.stack([J["elbow"], J["wrist"], *J["tips"], J["inner"]]) - J["arm"])[2][2]                 # the wing's plane
    u0 = [J["elbow"] - J["arm"], J["wrist"] - J["elbow"], *(t - J["wrist"] for t in J["tips"]), J["inner"] - J["elbow"]]
    count = len(J["tips"])
    n0 = n0 if np.cross(u0[0], u0[-1]) @ n0 > 0 else -n0

    def pose(q):
        tilt, flare, arm, fore, finger, space, skin = np.radians(q)
        out = np.array((-side, 0., 0.))
        back = np.array((np.sin(flare) * out[0], 0, np.cos(flare)))
        up = np.array((-np.sin(tilt) * out[0], np.cos(tilt), 0))
        up -= back * (up @ back)
        up /= np.linalg.norm(up)
        n1 = np.cross(back, -up)                                                      # so its hind edge looks down
        way = lambda a: np.cos(a) * back + np.sin(a) * up                               # noqa: E731
        to = [way(arm), way(np.pi - fore), *(way(finger - i * space) for i in range(count)), way(skin)]
        return [frame(v, n1) @ frame(u, n0).T for u, v in zip(u0, to)]

    def bent(Rs):
        S, E, W = J["arm"], J["elbow"], J["wrist"]
        e = S + Rs[0] @ (E - S)
        t = e + Rs[1] @ (W - E)
        at = [S + (P - S) @ Rs[0].T, e + (P - E) @ Rs[1].T, *(t + (P - W) @ Rs[2 + i].T for i in range(count)), e + (P - E) @ Rs[-1].T]
        return sum(w[:, [k]] * a for k, a in enumerate(at)), e, t

    top, mid, back = body

    def cost(q):
        Q, e, t = bent(pose(q))
        x = Q[:, 0] * -side
        iy, iz = (Q[:, 1] // cell).astype(int) - y0, (Q[:, 2] // cell).astype(int) - z0
        inside = (iy >= 0) & (iy < grid.shape[0]) & (iz >= 0) & (iz < grid.shape[1])
        wide = np.where(inside, grid[np.clip(iy, 0, grid.shape[0] - 1), np.clip(iz, 0, grid.shape[1] - 1)], -1)
        free = np.linalg.norm(P - hinge, axis=1) > .12 * h
        deep = np.where(wide > 0, np.clip(wide - x, 0, .3 * h), np.clip(-x, 0, None)) * free
        gap = np.clip(x - np.where(wide > 0, wide, 0), 0, None)
        low, high = np.clip(mid - Q[:, 1], 0, None), np.clip(Q[:, 1] - top - .10 * h, 0, None)
        return (11 * deep.mean() + 2.5 * gap.mean() + 7 * low.mean() + 4 * high.mean() + 1.2 * np.clip(Q[:, 2] - back, 0, None).mean() + 2 * np.clip(hinge[2] - .12 * h - Q[:, 2], 0, None).mean()) / h

    lo, hi = np.array((-10, -8, 5, -5, -28, 3, -45)), np.array((50, 25, 65, 50, 12, 8, -8))
    best = min(((cost(q), q) for q in lo + (hi - lo) * rng.random((500, 7))), key=lambda c: c[0])
    for step in (.15, .06, .025):
        for _ in range(250):
            q = np.clip(best[1] + rng.normal(size=7) * step * (hi - lo), lo, hi)
            c = cost(q)
            best = (c, q) if c < best[0] else best
    Rs = pose(best[1])
    own = {name: Rs[0], name + "_E": Rs[0].T @ Rs[1], **{f"{name}_F{i + 1}": Rs[1].T @ Rs[2 + i] for i in range(count)}, name + "_In": Rs[0].T @ Rs[-1]}
    return {n: axis_angle(q) for n, q in own.items()}, bent(Rs)[0]


def fold(pid):
    if pid in HAND:
        return pid, HAND[pid]
    rng = np.random.default_rng(1)
    at = LOOK if (LOOK / f"{pid}.glb").exists() else BEASTS
    d = json.loads((at / f"{pid}.json").read_text(encoding="utf-8"))
    M, h = meshes(at / f"{pid}.glb"), d["height"]
    parts = {p["name"]: p for p in d["parts"]}
    wings = [n for n in parts if (WING.match(n) or n[:3] == "Fin" and "WingL" in parts and "LegL" in parts) and parts[n]["motion"] == "flap"]
    wings.sort(key=lambda n: (n.startswith(("Under", "Fin")) or "2" in n, n))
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
            if pid in B.BATS:
                twin = name[:-1] + ("R" if name[-1] == "L" else "L")
                if twin in out:                                                                 # the other side, mirrored
                    out.update({n[:len(name) - 1] + name[-1] + n[len(name):]: [a[0], -a[1], -a[2], a[3]] for n, a in list(out.items()) if n.startswith(twin)})
                else:
                    trunk = M["Body"][0]
                    got, Q = bat_fold(pid, name, -side, M[name][0], hinge, d["scale_from_design"], h, grid, cell, y0, z0, (trunk[:, 1].max(), np.percentile(trunk[:, 1], 45), back), rng)
                    out.update({n: [round(float(x), 3) for x in (*ax, an)] for n, (ax, an) in got.items()})
                    for y, z, x in zip((Q[:, 1] // cell).astype(int) - y0, (Q[:, 2] // cell).astype(int) - z0, Q[:, 0] * side):     # the next one lies over it
                        if 0 <= y < grid.shape[0] and 0 <= z < grid.shape[1]:
                            grid[y, z] = max(grid[y, z], x + .01 * h)
                continue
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
                if pid in CLEAR:
                    c += 30 * np.percentile(deep, 97) / h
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
            Q = W @ turn_of(ax, an).T + hinge                                                                 # the next one lies over it
            for y, z, x in zip((Q[:, 1] // cell).astype(int) - y0, (Q[:, 2] // cell).astype(int) - z0, Q[:, 0] * side):
                if 0 <= y < grid.shape[0] and 0 <= z < grid.shape[1]:
                    grid[y, z] = max(grid[y, z], x)
    return pid, out


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("from=") and a != "write"]
    pets = names or sorted(p.stem for p in BEASTS.glob("*.json") if "parts" in json.loads(p.read_text(encoding="utf-8")) and (BEASTS / f"{p.stem}.glb").exists())
    with ThreadPoolExecutor(8) as pool:
        got = {p: w for p, w in pool.map(fold, pets) if w}
    file = ROOT / "src/client/Pets/WingFolds.luau"
    rows = "".join("\t%s = { %s },\n" % (p, ", ".join("%s = { %s }" % (n, ", ".join("%g" % x for x in w[n])) for n in sorted(w))) for p, w in got.items())
    if names:
        print(rows)
        if "write" not in sys.argv:
            return
        old = re.findall(r"(?m)^\t\w+ = .*\n", file.read_text(encoding="utf-8"))
        rows = "".join(sorted([r for r in old if r.split()[0] not in names] + rows.splitlines(True)))
    file.write_text(
        "--!strict\n-- Written by tools/wing_folds.py from the models, do not edit: how each creature's wings lie when they are closed. Wing = its turn about its\n"
        "-- hinge: the axis (x, y, z) and the angle in radians. Pets/PetBody closes them with it.\nreturn {\n" + rows + "} :: { [string]: { [string]: { number } } }\n", encoding="utf-8", newline="\n")
    print(rows.count("\n"), "creatures with wings")


if __name__ == "__main__":
    main()
