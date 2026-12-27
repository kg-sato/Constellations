"""How far the film double's wings may go before the left and the right one pass through each other: prints the REACH table of
src/client/Pets/RevealDouble.luau (per tier: the arm back when folded, up when open, up and down in a beat; degrees). Run it when a wing's
shape or size changes. Offline, about 20 s.   python -P tools/wing_reach.py [tier ...]"""
import json, pathlib, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, pi, sin
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ROOT / "assets/models/VoxelWings"
IDS = dict(enumerate(re.findall(r'\bId = "(\w+)"', (ROOT / "src/shared/Config/WingsConfig.luau").read_text(encoding="utf-8")), 1))


def glb(path):
    b = path.read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    j, buf, out = json.loads(b[20:20 + n]), b[28 + n:], {}
    for node in j["nodes"]:
        if "mesh" in node:
            v = []
            for p in j["meshes"][node["mesh"]]["primitives"]:
                a = j["accessors"][p["attributes"]["POSITION"]]
                view = j["bufferViews"][a["bufferView"]]
                v.append(np.frombuffer(buf, "<f4", count=a["count"] * 3, offset=view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3))
            out[node["name"]] = np.vstack(v)
    return out


def turn(flap, sweep):  # CFrame.Angles(0, -sweep, 0) * CFrame.Angles(0, 0, flap), the right side
    f, s = np.radians(flap), -np.radians(sweep)
    return np.array([[cos(s), 0, sin(s)], [0, 1, 0], [-sin(s), 0, cos(s)]]) @ np.array([[cos(f), -sin(f), 0], [sin(f), cos(f), 0], [0, 0, 1]])


def outer(tier):
    """the outer parts of the right side's two wings, in the torso's axes: points, elbow, shoulder"""
    P = {p["name"]: p for p in json.loads((FILES / f"{IDS[tier]}.json").read_text(encoding="utf-8"))["parts"]}
    out = {"Top": [], "Bottom": []}
    for name, v in glb(FILES / f"{IDS[tier]}.glb").items():
        p = P.get(name)
        seg = p and (p if p["kind"] == "segment" else P.get(p["parent"]))
        if seg and seg.get("side") == "R" and seg["parent"]:
            mid = (v.max(0) + v.min(0)) / 2
            pts = (v - mid) * [-1, 1, -1] + np.array(p["bbox_center_torso"])  # the file faces the other way
            out["Top" if seg["name"].startswith("Top") else "Bottom"].append((pts, np.array(seg["pivot_torso"]), np.array(P[seg["parent"]]["pivot_torso"])))
    return out


def least(parts, top, bottom):
    """how near the middle they come (below 0 = through the left wing, its mirror image)"""
    lo = 9.0
    for layer, (fi, si, fo, so) in (("Top", top), ("Bottom", bottom)):
        a, b = turn(fi, si), turn(fo, so)
        for v, elbow, shoulder in parts[layer]:
            lo = min(lo, float((((v - elbow) @ b.T + elbow - shoulder) @ a.T + shoulder)[:, 0].min()))
    return lo


def beat(parts, up, down):  # the double's own beat: RevealDouble's step
    mid, half = (up + down) / 2, (up - down) / 2
    pose = lambda ph, lag: (mid + half * cos(ph - lag * 2 * pi), 8 + 9 * sin(ph - lag * 2 * pi), 0.68 * half * cos(ph - (lag + 0.13) * 2 * pi), 6 + 9 * sin(ph - (lag + 0.13) * 2 * pi))
    return min(least(parts, pose(i / 24 * 2 * pi, 0), pose(i / 24 * 2 * pi, 0.14)) for i in range(24))


def row(tier):
    parts, best = outer(tier), (0, 0, 0)
    same = lambda *pose: least(parts, pose, pose)
    fold = next((s for s in range(58, -1, -2) if same(-8, s, 6, 24) >= 0.1), 0)
    wide = next((f for f in range(26, -1, -2) if same(f, -10, 10, -4) >= 0), 0)
    for up in range(44, -1, -2):
        for down in range(-32, 1, 2):
            if up - down <= max(best[0], 14):
                break
            if beat(parts, up, down) >= -0.05:
                best = (up - down, up, down)
                break
    return tier, f"{{ {fold}, {wide}, {best[1]}, {best[2]} }}, -- {tier} {IDS[tier]}"


if __name__ == "__main__":
    tiers = [t for t in [int(a) for a in sys.argv[1:]] or IDS if json.loads((FILES / f"{IDS[t]}.json").read_text(encoding="utf-8")).get("rig") != "Fold"]     # a folding pair has a driver of its own
    with ProcessPoolExecutor(4) as pool:
        for _, text in pool.map(row, tiers):
            print(text, flush=True)
