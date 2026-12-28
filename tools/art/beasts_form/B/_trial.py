"""Faults of the FORM models that only the game shows, read off the files (trial of 28 December). python tools/art/beasts_form/B/_trial.py [Id ...]   no Ids = all in BeastsForm/B
flicker  square studs (size in the game) where two faces of one part lie in one plane, look the same way and have different colours: they flicker
effects  places (JSON emit) that lie more than .35 studs farther from the surface than on the carved twin
light    mean light and contrast of the parts against the carved twin (0..100, linear vertex colours)
eyes     a glow that is dark: Neon turns (94, 55, 30) into red"""
import collections, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path.insert(0, str(ROOT / "tools"))
ids = sys.argv[1:]; sys.argv = ["x"]
import numpy as np, creature_bones as B, wing_folds as W
NEW, OLD = ROOT / "assets/models/BeastsForm/B", ROOT / "assets/models/Beasts"
def faces(f):
    j, b = B.read(f); d = json.loads(f.with_suffix(".json").read_text(encoding="utf-8")); kind = {p["name"]: p["kind"] for p in d["parts"]}
    for m in j["meshes"]:
        if kind.get(m["name"]) in ("part", "face"):
            V, C = [], []
            for q in m["primitives"]:
                t = B.get(j, b, q["indices"]).reshape(-1, 3).astype(int); c = B.get(j, b, q["attributes"]["COLOR_0"])[:, :3].astype(float)
                V.append(B.get(j, b, q["attributes"]["POSITION"]).astype(float)[t]); C.append((c / (255 if c.max() > 2 else 1))[t].mean(1))
            yield m["name"], kind[m["name"]], np.concatenate(V) * d["game_height"] / d["height"], np.concatenate(C)
def flicker(V, C):
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(n, axis=1) / 2; ok = a > .004; V, C, n, a = V[ok], C[ok], n[ok] / (2 * a[ok])[:, None], a[ok]
    key = collections.defaultdict(list); off = (V[:, 0] * n).sum(1); bad = 0; at = None
    for i in range(len(V)): key[tuple(np.round(n[i] * 50).astype(int)) + (int(round(off[i] * 50)),)].append(i)
    for q in key.values():
        for x in range(len(q) if len(q) <= 60 else 0):
            for y in range(x + 1, len(q)):
                i, l = q[x], q[y]
                if abs(C[i] - C[l]).max() < .06 or n[i] @ n[l] < .9995 or abs((V[l] - V[i, 0]) @ n[i]).max() > .004: continue
                s, g = (i, l) if a[i] < a[l] else (l, i); p = V[s].mean(0); e = [np.cross(V[g][(k + 1) % 3] - V[g][k], p - V[g][k]) @ n[g] for k in range(3)]
                if min(e) > 1e-4 or max(e) < -1e-4: bad += a[s]; at = p
    return bad, at
def light(f):
    A, L = [], []
    for _, kind, V, C in faces(f):
        if kind == "part": A.append(np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1)); L.append(C @ [.299, .587, .114])
    w, L = np.concatenate(A), np.concatenate(L); w = w / w.sum(); m = w @ L
    return 100 * m, 100 * np.sqrt(w @ (L - m) ** 2)
def near(folder, i):
    d = json.loads((folder / f"{i}.json").read_text(encoding="utf-8")); M = W.meshes(folder / f"{i}.glb"); r = np.random.default_rng(1)
    P = np.concatenate([W.spread(*M[p["name"]], min(6000, 400 + 6 * len(M[p["name"]][1])), r) for p in d["parts"] if p["kind"] != "lid" and p["name"] in M])
    return {n: np.linalg.norm(P - np.array(at), axis=1).min() * d["game_height"] / d["height"] for n, at in d["emit"].items()}
for i in ids or sorted(p.stem for p in NEW.glob("*.glb")):
    say = []
    f = [(n, round(b, 2), np.round(at, 1).tolist()) for n, _, V, C in faces(NEW / f"{i}.glb") for b, at in [flicker(V, C)] if b > .04]
    if f: say.append("flicker " + ", ".join(f"{n} {b}" for n, b, _ in sorted(f, key=lambda q: -q[1])))
    o, n = near(OLD, i), near(NEW, i); e = [f"{k} {o[k]:.2f}->{n[k]:.2f}" for k in n if k in o and n[k] > o[k] + .35]
    if e: say.append("effects " + ", ".join(e))
    (a, c), (x, y) = light(OLD / f"{i}.glb"), light(NEW / f"{i}.glb")
    if x - a > 8: say.append(f"light {a:.0f}->{x:.0f}, contrast {c:.0f}->{y:.0f}")
    g = [p["glow_color"] for p in json.loads((NEW / f"{i}.json").read_text(encoding="utf-8"))["parts"] if p["name"] == "EyeLGlow"]
    if g and max(g[0]) < 150: say.append(f"eyes {g[0]}")
    if say: print(i, "|", " | ".join(say), flush=True)
