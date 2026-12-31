"""_finish: from the pieces of _voxel.py to the creature's files. Parts, parents, kinds, hinges, effect places, feet and size come from the carved twin (assets/models/Beasts/<Id>.json);
the pieces only fill them. Every corner has its own colour and direction, the shared mottled picture is laid on from six sides, and every body part comes a second time as Grey_<part> for
the rare colours. Runs in any Python with numpy.
    save(id, parts, off)      parts = {name: [pieces]} in the units of the builders; off = where the carved twin's ground middle lies in them -> assets/models/BeastsVoxel/<Id>.glb, .json"""
import json
import os
import pathlib
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import creature_bones as B  # noqa: E402      reads and writes .glb

CARVED, OUT = (os.path.join(ROOT, "assets", "models", n) for n in ("Beasts", "BeastsVoxel"))
GREY = np.array([(0, .44, .32, .47), (.45, .86, .79, .84), (.8, 1, .985, 1), (1, 1, 1, 1)])               # as petlight.GREY: shade, body, light
SHARP = np.cos(np.radians(62))                                                                                  # a fold sharper than this stays an edge
rbx = lambda v: [round(float(-v[0]), 4), round(float(v[2]), 4), round(float(v[1]), 4)]                          # noqa: E731


def corners(q):
    """a piece as loose triangles -> places, directions, colours (n, 3 corners, 3)"""
    V, F, C = np.asarray(q["V"], float), [tuple(f) for f in q["F"]], np.asarray(q["C"], float)
    T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])
    P = V[T]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    size = np.linalg.norm(n, axis=1)
    ok = size > 1e-9                                        # the tips of locks end in triangles without a surface
    T, P, n, size = T[ok], P[ok], n[ok], size[ok]
    u = n / size[:, None]
    N = np.repeat(u[:, None], 3, 1)
    if q["smooth"]:
        at = [[] for _ in V]
        for t, tri in enumerate(T):
            for v in tri:
                at[v].append(t)
        for t, tri in enumerate(T):
            for k, v in enumerate(tri):
                near = np.array(at[v])
                near = near[u[near] @ u[t] > SHARP]
                m = n[near].sum(0)
                N[t, k] = m / max(np.linalg.norm(m), 1e-9)
    return P, N, C[T] / 255


def welded(*columns):
    """corners that are the same in everything become one"""
    x = np.hstack([np.asarray(c).reshape(len(columns[0]) * 3, -1) for c in columns])
    _, first, index = np.unique(np.round(x, 5), axis=0, return_index=True, return_inverse=True)
    return first, index.ravel()


def fitted(v, box, want):
    """a soft stretch of the outer thirds that brings the box of a creature to that of its carved twin; hinges in the middle stay, neighbours stay together. box, want = (from, to) each"""
    for ax, ((a, b), (A, B)) in enumerate(zip(np.transpose(box), np.transpose(want))):
        third = (b - a) / 3
        assert max(abs(A - a), abs(B - b)) < .08 * (b - a), "axis %d reaches from %.2f to %.2f, its carved twin from %.2f to %.2f: build nearer to it" % (ax, a, b, A, B)
        t0, t1 = np.clip((a + third - v[..., ax]) / third, 0, 1), np.clip((v[..., ax] - b + third) / third, 0, 1)
        v[..., ax] += (A - a) * t0 * t0 * (3 - 2 * t0) + (B - b) * t1 * t1 * (3 - 2 * t1)
    return v


def save(pid, parts, off, folder=OUT, whole=True, on=None, new=None, free=False, places=None, spots=None, loose=((0, 0, 0), (0, 0, 0)), bare=False):
    """whole = False: only the parts that are there yet, neither fitted nor complete; on = {part: its parent} of the eyes that the carved twin lacks; new = {part: its parent, kind, motion and
    pivot} of things the carved twin has not: then the creature may be taller than its twin and grows by that much in the game, its body stays as large as it was; free = it may be shorter than its twin, whose beak was longer;
    bare = no fur any more; spots = {effect place: where} on things that hover (_hover.py), those of `new`: they lie outside of the box that is fitted; loose = the sides (from, to) at which such a thing had been the
    outermost of the twin: there the creature ends where it ends"""
    if bare:                                                # an animal that has lost its fur (_bare.py) is as long and as high as it is: its body keeps its size in the game
        loose = ((0, 1, 0), (0, 1, 1))
    twin = json.load(open(os.path.join(CARVED, pid + ".json"), encoding="utf-8"))
    k, info = twin["scale_from_design"], {p["name"]: dict(p) for p in twin["parts"]}
    for name, p in (new or {}).items():
        info[name] = {**info.get(name, {}), "name": name, **{n: v for n, v in p.items() if n != "pivot"}}
        if "pivot" in p:
            info[name]["pivot_roblox"] = rbx((np.asarray(p["pivot"], float) - off) * k)
    if places:                                              # (joints, effect places, how much larger): a creature that stands otherwise than its carved twin
        for name, at in places[0].items():
            if "pivot_roblox" in info.get(name, {}):
                info[name]["pivot_roblox"] = rbx((at - off) * k)
        twin["emit"] = {n: rbx((places[1][n] - off) * k) for n in twin["emit"]}
    for name, at in (spots or {}).items():
        twin["emit"][name] = rbx((at - off) * k)
    made = []
    for name in parts:                                      # drawn eyes have parts of their own, which the carved twin lacks
        if name not in info:
            glow = name.endswith("Glow")
            made += [name] * (glow and not name.startswith("Eye"))                                              # a light that _crest.py gave to a body without one
            info[name] = dict(name=name, parent=(on or {}).get(name, name[:-4] if glow else "Head"), kind="glow" if glow else "lid" if name.startswith("Lid") else "face", motion="glow" if glow else "follow")
    missing = [n for n in info if not parts.get(n)]
    missing_ = [n for n in missing if not (new and info[n]["kind"] == "glow")]                                  # a light may go over to a new part
    assert not whole or not missing_, "parts of the carved twin without a surface: %s" % missing_
    info = {n: p for n, p in info.items() if n not in missing}
    geo = {n: [np.concatenate(c) for c in zip(*(corners(q) for q in parts[n]))] for n in info}
    for g in geo.values():
        g[0] = (g[0] - off) * k
    box = lambda but=(): (lambda q: (q.min(0), q.max(0)))(np.concatenate([g[0].reshape(-1, 3) for n, g in geo.items() if info[n]["kind"] != "lid" and n not in but]))            # noqa: E731
    lo, hi = box(new if spots is not None else ())
    print("%s: from %s to %s, before it is fitted to its carved twin" % (pid, lo.round(2), hi.round(2)))
    high = float(hi[2]) if new and spots is None or loose[1][2] else twin["height"]
    want = np.array([(lo[0], lo[1] if free or loose[0][1] else -twin["length"] / 2, 0), (hi[0], hi[1] if loose[1][1] else twin["length"] / 2, high)])
    if whole and not places:
        for g in geo.values():
            fitted(g[0], (lo, hi), want)
        lo, hi = want
    if spots is not None:
        lo, hi = box()
        high = float(hi[2])
    tile = .9 * twin["height"]
    lum = np.concatenate([g[2].reshape(-1, 3) @ (.3, .59, .11) for n, g in geo.items() if info[n]["kind"] == "part"])
    dark, pale = np.percentile(lum, [5, 95])
    pale = max(pale, dark + .12)
    j = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[],
             materials=[dict(name="vc", pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.85))])
    blob, out, grey = bytearray(), [], []

    def node(name, columns, faces, pivot):
        at = {n: B.put(j, blob, x, 5126, "VEC2" if x.shape[1] == 2 else "VEC3", 34962) for n, x in columns.items()}
        x = columns["POSITION"].astype("f4")
        j["accessors"][at["POSITION"]].update(min=x.min(0).tolist(), max=x.max(0).tolist())
        j["meshes"].append(dict(name=name, primitives=[dict(attributes=at, indices=B.put(j, blob, faces.reshape(-1, 1), 5125, "SCALAR", 34963), material=0)]))
        j["nodes"].append(dict(mesh=len(j["meshes"]) - 1, name=name, translation=[float(pivot[0]), float(pivot[2]), float(-pivot[1])]))
        j["scenes"][0]["nodes"].append(len(j["nodes"]) - 1)
    turned = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]]                                                        # noqa: E731
    for name, p in info.items():
        P, N, C = geo[name]
        kind = p["kind"]
        a, b = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
        if "pivot_roblox" in p and kind != "lid":
            pivot = np.array(p["pivot_roblox"]) * (-1, 1, 1)
            pivot = pivot[[0, 2, 1]]
        elif kind == "lid":                                 # the middle of its top edge: a blink lets it down from there
            pivot = np.array(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2]))
        else:
            pivot = np.array(((a + b) / 2)) if not name.endswith("Glow") else np.array(info[name[:-4]]["at"])
        p["at"] = pivot
        if kind == "glow":
            C = np.ones_like(C)
        uv = np.zeros((len(P), 3, 2))
        if kind in ("part", "lid"):                         # each side of the box shows another place of the picture
            ax = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1)
            for i, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
                uv[ax == i] = P[ax == i][:, :, [u, v]] / tile * (1, -1) + (.37 * i, .21 * i)
        first, index = welded(P, N, C, uv)
        P, N, C, uv = (x.reshape(len(index), -1)[first] for x in (P, N, C, uv))
        columns = dict(POSITION=turned(P - pivot), NORMAL=turned(N), COLOR_0=np.clip(C, 0, 1), TEXCOORD_0=uv)
        node(name, columns, index, pivot)
        if kind in ("part", "lid"):                         # the same shape in greys that keep light and dark, for the game's tints
            how = .20 * N[:, 2] - .10 * (N[:, 2] < -.5) - .035 * np.abs(N[:, 1]) + .22 * ((P[:, 2] - lo[2]) / (hi[2] - lo[2]) - .55)
            x = np.clip(.34 + .44 * np.clip((C @ (.3, .59, .11) - dark) / (pale - dark), 0, 1) + .60 * how, 0, 1)
            grey.append(("Grey_" + name, {**columns, "COLOR_0": np.stack([np.interp(x, GREY[:, 0], GREY[:, i]) for i in (1, 2, 3)], 1)}, index, pivot))
        p.update(pivot_roblox=rbx(pivot), bbox_center_roblox=rbx((a + b) / 2), bbox_size_roblox=[round(float(v), 4) for v in (b - a)[[0, 2, 1]]], tris=len(index) // 3)
        if kind == "glow" and ("glow_color" not in p or parts[name][0].get("light")):     # light = _crest.py gave it a colour of its own
            p["glow_color"] = [int(v) for v in parts[name][0]["C"][0]]
        out.append(p)
    for g in grey:
        node(*g)
    for p in out:
        del p["at"]
    size = hi - lo
    d = {**twin, "height": round(float(size[2]), 3), "length": round(float(size[1]), 3), "width": round(float(size[0]), 3), "tris": sum(p["tris"] for p in out),
         "uv": "mottle, one tile = 0.9 of the height", "parts": out}
    if free:
        d["own"] = ["length"]
    if places:
        d.update(game_height=round(twin["game_height"] * size[2] / twin["height"] * places[2], 2), seat_y=round(float(size[2]) * .8, 3), own=["height", "length", "width", "game_height", "emit", "seat_y", *places[0]])
    if new or (bare or spots is not None) and not places:     # its only hovering thing may be gone (_bare.py): its height and effect places are still its own
        new = new or {}
        d.update(game_height=round(twin["game_height"] * high / twin["height"] * (places[2] if places else 1), 2), own=[*(d["own"] if places else ("height", "game_height")), *new, *missing])
        if spots is not None or bare:
            d["own"] += [n for n in ("length", "emit") if n not in d["own"]]
    if made:
        d["own"] = [*d.get("own", ()), *made]
    os.makedirs(folder, exist_ok=True)
    B.write(pathlib.Path(folder, pid + ".glb"), j, blob)
    json.dump(d, open(os.path.join(folder, pid + ".json"), "w"), indent=1)
    print("%s: %d triangles, height %.2f length %.2f width %.2f (carved %.2f)" % (pid, d["tris"], size[2], size[1], size[0], twin["width"]))
    for p in out:                                           # a hinge that lies outside of its part would tear it off when it turns
        if p["name"].startswith(("Leg", "Shin")) and any(abs(a - b) > c / 2 + .3 for a, b, c in zip(p["pivot_roblox"], p["bbox_center_roblox"], p["bbox_size_roblox"])):
            print("   HINGE OFF ITS PART", p["name"])
    return d
