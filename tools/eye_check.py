"""Can one see the eyes? For every creature of the look in the game (or from=<folder>), without Blender: how much of each eye nothing covers, looked at from where it looks (the owner, 29 December: "the
owl is wrong": smooth plates had cut its eyes in half, and no check had seen it).
    python tools/eye_check.py [Id ...] [from=<folder>]        no Ids = all of PetsConfig
One line for each eye of which less than MOST is free. Exit code 1 when there is one."""
import concurrent.futures as cf
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import creature_bones  # noqa: E402
import hybrid_check as C  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
MOST = .70                                                  # a brow and a lid may take a little


def free(tri, own, o, d, far):
    """which rays from the places o in the direction d meet no triangle nearer than far, and what the others meet"""
    a, b, c = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    h = np.cross(d, c)
    det = (b * h).sum(1)
    ok = np.abs(det) > 1e-9
    a, b, c, h, det, own = a[ok], b[ok], c[ok], h[ok], det[ok], own[ok]
    out, by = np.ones(len(o), bool), {}
    for i, p in enumerate(o):
        s = p - a
        u = (s * h).sum(1) / det
        q = np.cross(s, b)
        v, t = q @ d / det, (q * c).sum(1) / det
        hit = np.flatnonzero((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-3) & (t < far))
        if len(hit):
            out[i] = False
            n = own[hit[np.argmax(t[hit])]]
            by[n] = by.get(n, 0) + 1
    return out, max(by, key=by.get, default="")


def look(pid, folder):
    parts = {n: v[f] for n, v, f in C.solid(folder / f"{pid}.glb", set())}
    got = []
    for n in sorted(parts):
        if not re.fullmatch(r"Eye[LR]\d*", n):
            continue
        t = np.concatenate([parts[n]] + ([parts[n + "Glow"]] if n + "Glow" in parts else []))
        w = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        size = np.linalg.norm(w, axis=1)
        d = (w * (size > 0)[:, None]).sum(0)
        d /= np.linalg.norm(d)
        others = {m: q for m, q in parts.items() if not m.startswith(("Lid", "Grey_")) and m not in (n, n + "Glow")}
        rest, own = np.concatenate(list(others.values())), np.repeat(list(others), [len(q) for q in others.values()])
        r = np.random.default_rng(1)
        k = r.choice(len(t), 160, p=size / size.sum())
        x = np.sort(r.random((160, 2)), axis=1)
        o = t[k, 0] * x[:, :1] + t[k, 1] * (x[:, 1:] - x[:, :1]) + t[k, 2] * (1 - x[:, 1:])
        wide = np.linalg.norm(np.ptp(o, axis=0))
        near = np.linalg.norm(rest.mean(1) - o.mean(0), axis=1) < 8 * wide
        seen, by = free(rest[near], own[near], o + d * 1e-3, d, 2.5 * wide)
        got.append((n, float(seen.mean()), by))
    return pid, got


def main():
    folder = next((ROOT / a[5:] for a in sys.argv[1:] if a.startswith("from=")), creature_bones.GAME)
    ids = [a for a in sys.argv[1:] if "=" not in a] or re.findall(r'\{ Id = "(\w+)", Name = "[^"]+", Rarity', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))
    wrong = 0
    with cf.ProcessPoolExecutor(8) as pool:
        for pid, got in pool.map(look, ids, [folder] * len(ids)):
            bad = [f"{n} {100 * s:.0f} % ({by} before it)" for n, s, by in got if s < MOST]
            wrong += bool(bad)
            if bad or len(ids) < 9:
                print(pid, "free:", ", ".join(bad or [f"{n} {100 * s:.0f} %" for n, s, _ in got]) or "no eyes that move")
    print(len(ids), "looked at,", wrong, "with a covered eye")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
