"""The folding wings (tools/art/fold_wings.py, src/client/Flight/WingRig.luau) without Studio: puts the bones of a pair in any pose, on the real corners.
    python tools/fold_check.py <Id ...>        five shares folded, then every state played by the real driver: the lowest claw (soles at -3.65), how deep anything goes
                                               into body, legs, head, arms or past the middle, how high and wide it is (studs)
    python tools/fold_check.py <Id> tuck [n]   the best shoulder angles for the tucked wing (n = which wing of a side)
VW_OUT_ROOT = the folder a trial was built in. As a module: load(id), still(pair, shares), skin(pair, frames)."""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "art"))
import wing_bones as wb  # noqa: E402
import os  # noqa: E402
DIR = pathlib.Path(os.environ.get("VW_OUT_ROOT") or ROOT) / "assets" / "models" / "VoxelWings"


def axis(a, deg):
    """turns by deg (an array) round the unit axis a: (n, 3, 3)"""
    t = np.radians(np.atleast_1d(deg).astype(float))
    c, s, (x, y, z) = np.cos(t), np.sin(t), a
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], float)
    return np.eye(3) + s[:, None, None] * K + (1 - c)[:, None, None] * (K @ K)


def load(tid, src=None):
    d = pathlib.Path(src) if src else DIR
    mesh, rest = wb.read(d / f"{tid}.glb")
    info = json.loads((d / f"{tid}.json").read_text(encoding="utf-8"))
    P = dict(id=tid, mesh=mesh, info=info, skel=info["skeleton"], sides={})
    for side, name in ((1, "WingR"), (-1, "WingL")):
        names = [name + "_0_1"] + [f"{name}_{b['Name']}" for b in P["skel"]["Bones"]]
        up = [-1] + [names.index(f"{name}_{b['Parent']}") if b["Parent"] else 0 for b in P["skel"]["Bones"]]
        P["sides"][side] = dict(name=name, names=names, up=up, rest=np.array([rest[n] for n in names]))
    return P


def shoulder(side, flap, sweep, pitch, lean=0.0):
    """the turn of a whole wing at its shoulder, torso axes; lean: how far forward the body lies in the air (degrees)"""
    s, c = np.sin(np.radians(lean)), np.cos(np.radians(lean))
    return axis((0, -s, c), side * np.asarray(flap)) @ axis((0, c, s), -side * np.asarray(sweep)) @ axis((1, 0, 0), np.asarray(pitch))


def still(P, share, lean=0.0, ch=None):
    """the bones' turns at a share folded (0 spread, 0.5 as drawn, 1 tucked), one frame; ch: another share for a joint {"Elbow": 0.2}"""
    out = {}
    lerp = lambda b, p: np.array(b["Spread"]) * (1 - 2 * p) * (1 - p) + np.array(b["Tuck"]) * p * (2 * p - 1)                   # noqa: E731
    W = {w["Id"]: w for w in P["skel"]["Wings"]}
    for side, S in P["sides"].items():
        T = np.tile(np.eye(4), (len(S["names"]), 1, 1))
        for i, b in enumerate(P["skel"]["Bones"], 1):
            p = (ch or {}).get(b["Ch"], share)
            l, w, t = lerp(b, p)
            M = (axis((0, 0, 1), side * t) @ axis((1, 0, 0), l) @ axis((0, 1, 0), side * w))[0]
            if not b["Parent"]:
                q = W[b["Wing"]]
                R0 = S["rest"][i][:3, :3]
                f = np.array(q["Spread"]) * (1 - share) + np.array(q["Tuck"]) * share
                if b["Ch"] != "Hem":
                    M = R0.T @ shoulder(side, *f, lean)[0] @ R0 @ M
            T[i, :3, :3], T[i, :3, 3] = M, np.array(b["Slide"]) * [side, 1, 1] * max(2 * p - 1, 0)
        out[side] = T[None]
    return out


def skin(P, frames):
    """{mesh name: corners (frames, n, 3) in the Root's torso axes}; frames = {side: (frames, bones, 4, 4)} the bones' own turns"""
    out = {n: m["V"][None] for n, m in P["mesh"].items() if "J" not in m}
    for side, S in P["sides"].items():
        T, rest = frames[side], S["rest"]
        inv = np.linalg.inv(rest)
        G = np.zeros_like(T)
        for i, u in enumerate(S["up"]):
            G[:, i] = (rest[i] if u < 0 else G[:, u] @ (inv[u] @ rest[i])) @ T[:, i]
        A = G @ inv
        num = {n: i for i, n in enumerate(S["names"])}
        for n in P["mesh"]:
            if n.startswith(S["name"]):
                m = P["mesh"][n]
                J, V = np.vectorize(num.get)(m["J"]), np.c_[m["V"], np.ones(len(m["V"]))]
                out[n] = sum(m["W"][None, :, c, None] * np.einsum("fvij,vj->fvi", A[:, J[:, c]], V)[..., :3] for c in range(4))
        out["at" + str(side)] = G[:, :, :3, 3]
    return out


def picture(P):
    """how far the open wings are raised in the shops' pictures, so that a wide flat pair fills a square frame as well; and how large they are then"""
    W, best = P["skel"]["Wings"], None
    base = [list(w["Spread"]) for w in W]
    for flap in range(0, 49, 6):
        for w, b in zip(W, base):
            w["Spread"] = [b[0] + flap * w["Gain"], b[1], b[2]]
        V = skin(P, still(P, 0))
        A = np.concatenate([V[k][0] for k in P["mesh"] if k.startswith("Wing")] + [V["Mount"][0]])
        wide, low, high = 2 * abs(A[:, 0]).max(), A[:, 1].min(), A[:, 1].max()
        if best is None or (high - low) / wide > best[0] + 0.04:
            best = ((high - low) / wide, dict(Flap=flap, Wide=round(float(wide), 2), Low=round(float(low), 2), High=round(float(high), 2)))
        if best[0] >= 0.68:
            break
    for w, b in zip(W, base):
        w["Spread"] = b
    return best[1]


def larger(P, size=1.3):
    """for every wing of a side the smallest change of its tucked shoulder [flap, sweep, pitch, studs it rises] that keeps it off the ground and off the other side at the
    largest Wing Size (WorkshopConfig: 1.3); the driver takes as much of it as the size needs"""
    S, wing, out = P["sides"][1], {f"{P['sides'][1]['name']}_{b['Name']}": b["Wing"] for b in P["skel"]["Bones"] if b["Ch"] != "Hem"}, []
    names = [n for n in P["mesh"] if n.startswith(S["name"]) and "J" in P["mesh"][n]]
    mains = {n: P["mesh"][n]["J"][np.arange(len(P["mesh"][n]["V"])), P["mesh"][n]["W"].argmax(1)] for n in names}
    for w in P["skel"]["Wings"]:
        tuck, best = list(w["Tuck"]), None
        pick = {n: np.array([wing.get(b) == w["Id"] for b in mains[n]]) for n in names}
        root = next(S["rest"][S["names"].index(f"{S['name']}_{b['Name']}")][:3, 3] for b in P["skel"]["Bones"] if b["Wing"] == w["Id"])
        for sweep in (0, -12, -24, 12):
            for flap in (0, 6, 12, 18, 26, -8, -16):
                for back in (0, 8, 16, 24, 32, 40):
                    w["Tuck"] = [tuck[0] + flap, tuck[1] + sweep, tuck[2] - back]
                    Q = skin(P, still(P, 1, ch={"Arm": 0.38, "Elbow": 0.9}))
                    V = np.concatenate([Q[n][0][pick[n]] for n in names]) * size
                    V = V[np.linalg.norm(V - root * size, axis=1) > 1]
                    under, mid = -3.4 - V[:, 1].min(), max(-V[:, 0].min(), 0)
                    hit = sum(max((np.array(h) - np.abs(V - AT - np.array(c))).min(1).max(), 0) for b in ("body", "legs", "head") for c, h in BODY[b])
                    for rise in (0, 0.15, 0.3):
                        cost = 8 * max(under - rise, 0) + 6 * mid + 6 * hit + 0.01 * (abs(flap) + abs(sweep) + abs(back)) + 0.5 * rise
                        if best is None or cost < best[0]:
                            best = (cost, [flap, sweep, -back, rise], round(max(under - rise, 0), 2), round(mid, 2), round(hit, 2))
        w["Tuck"] = tuck
        print(P["id"], w["Id"], "larger:", best[1], "under, past the middle, in the body:", best[2:])
        out.append(best[1])
    return out


def lows(tid, src=None):
    """writes into the pair's JSON, for every bone, the point of its skin that hangs lowest when tucked (in the bone's axes): the driver keeps those off the ground"""
    P = load(tid, src)
    S, V, best = P["sides"][1], skin(P, still(P, 1)), {}
    for n, m in P["mesh"].items():
        if n.startswith(S["name"]) and "J" in m:
            main = m["J"][np.arange(len(m["V"])), m["W"].argmax(1)]
            for b in set(main.tolist()):
                at = np.where(main == b)[0]
                i = at[V[n][0, at, 1].argmin()]
                if b not in best or V[n][0, i, 1] < best[b][0]:
                    best[b] = (V[n][0, i, 1], np.linalg.inv(S["rest"][S["names"].index(b)]) @ np.r_[m["V"][i], 1])
    f = (pathlib.Path(src) if src else DIR) / f"{tid}.json"
    info = json.loads(f.read_text(encoding="utf-8"))
    for w, big in zip(info["skeleton"]["Wings"], larger(P)):
        w["Big"] = big
    info["skeleton"]["Picture"] = picture(P)
    for b in info["skeleton"]["Bones"]:
        low = best.get(f"{S['name']}_{b['Name']}")
        if low:
            b["Low"] = [round(float(x), 2) for x in low[1][:3]]
    f.write_text(json.dumps(info, indent=1), encoding="utf-8")


# his body in the Root's frame (the torso's middle is 0.45 lower and 0.62 in front): middle, half its size
AT = np.array([0, -0.45, -0.62])
BODY = {"body": [((0, -0.1, 0), (1, 0.9, 0.5))], "legs": [((0, -2.2, 0), (0.99, 1, 0.5))], "head": [((0, 1.4, 0), (0.6, 0.6, 0.6))], "arms": [((1.5, -0.2, 0), (0.5, 1, 0.5)), ((-1.5, -0.2, 0), (0.5, 1, 0.5))]}
FEET = -3.65


def depth(P, posed):
    """worst of all frames, studs: how deep corners more than a stud from the shoulder go into the body, past the middle, under the ground; and how high and wide it is"""
    out = dict(lowest=9.0, highest=-9.0, wide=0.0, middle=0.0, **{b: 0.0 for b in BODY})
    for side, S in P["sides"].items():
        V = np.concatenate([posed[n] for n in P["mesh"] if n.startswith(S["name"])], 1)
        far = np.linalg.norm(V - S["rest"][0][:3, 3], axis=2) > 1
        out["lowest"], out["highest"], out["wide"] = min(out["lowest"], V[..., 1].min()), max(out["highest"], V[..., 1].max()), max(out["wide"], (V[..., 0] * side).max())
        out["middle"] = max(out["middle"], np.where(far, -V[..., 0] * side, 0).max())
        for b, boxes in BODY.items():
            for c, h in boxes:
                out[b] = max(out[b], np.where(far, (np.array(h) - np.abs(V - AT - np.array(c))).min(2), 0).max())
    return {k: round(float(v), 2) for k, v in out.items()}


# ------------------------------------------------------------------------------------------------ the real driver, played offline
def lua(v):
    if isinstance(v, dict):
        return "{" + ", ".join("[%s] = %s" % (json.dumps(k), lua(x)) for k, x in v.items() if x is not None) + "}"
    if isinstance(v, (list, tuple)):
        return "{" + ", ".join(lua(x) for x in v) + "}"
    return json.dumps(v)


MORE = r"""
function Obj:FindFirstChild(n, deep)
	for _, k in self.Kids do if k.Name == n then return k end end
	if deep then for _, k in self.Kids do local f = k:FindFirstChild(n, true) if f then return f end end end
	return nil
end
function Obj:GetScale() return SCALE end
function Obj:FindFirstAncestorWhichIsA() return nil end
services.HttpService = { JSONDecode = function() return SKELETON end }
Enum = { RotationOrder = { ZXY = 1 } }
local function Styles() __STYLES__ end
local function Rig() __RIG__ end
modules.WingStyles = Styles()
local function wear(style)
	local m = obj("Model", "Wings", { PrimaryPart = obj("Part", "Root", {}) })
	m.At = { Skeleton = "x", Style = style }
	local bones = {}
	for _, w in BONES do
		local p = obj("MeshPart", w[1], { CFrame = CFrame.identity })
		p.Parent = m
		table.insert(m.Kids, p)
		local by = {}
		for _, b in w[2] do
			local o = obj("Bone", b[1], { CFrame = cf(v3(b[3], b[4], b[5]), { table.unpack(b, 6, 14) }), Transform = CFrame.identity })
			o.Parent = by[b[2]] or p
			by[b[1]] = o
			table.insert(o.Parent.Kids, o)
			table.insert(bones, o)
		end
	end
	return m, bones
end
local WR = Rig()
local function say(name, x, bones)
	local out = {}
	for _, b in bones do
		local r, p = b.Transform.r, b.Transform.p
		for n = 1, 9 do table.insert(out, string.format("%.4g", r[n])) end
		table.insert(out, string.format("%.4g %.4g %.4g", p.X, p.Y, p.Z))
	end
	print("P " .. name .. " " .. string.format("%.4f ", x) .. table.concat(out, " "))
end
-- plays scenes = { { name, seconds, f(x) -> I } } one after the other; every `skip`-th frame is kept
local function play(style, fps, skip, scenes, full)
	math.randomseed(4)
	local m, bones = wear(style)
	local R, n = WR.Of(m), 0
	for _, s in scenes do
		local at = NOW
		while NOW < at + s[2] - 1e-6 do
			NOW += 1 / fps
			local I = s[3](NOW - at)
			I.Since = NOW - at
			WR.Step(R, I, 1 / fps, NOW, full ~= false)
			n += 1
			if n % skip == 0 then say(s[1], NOW - at, bones) end
		end
	end
end
local sin, pi = math.sin, math.pi
local function legs(x, go) return go * sin(2 * pi * (if go > 0.7 then 2.4 else 1.7) * x) end
SCENES = {
	stand = { "stand", 14, function() return { Mode = "hub", Go = 0, Clear = CLEAR, Tip = TIP } end }, -- (how high his back is, studs, and how far it leans forward, sine; nil = a usual body)
	walk = { "walk", 2.4, function(x) return { Mode = "hub", Go = 0.42, Half = 1, Legs = 0.6 * legs(x, 0.5) } end },
	run = { "run", 2, function(x) return { Mode = "hub", Go = math.min(1, 0.4 + 2 * x), Legs = legs(x, 1) } end },
	stop = { "stop", 1.6, function(x) return { Mode = "hub", Go = math.max(0, 1 - 4 * x) } end },
	turn = { "turn", 1.4, function(x) return { Mode = "hub", Go = 0.1, Lag = 1.1 * sin(pi * math.min(x / 0.6, 1)) } end },
	jump = { "jump", 0.52, function(x) return { Mode = "hub", Go = 0.1, Air = math.min(1, x / 0.1), Vy = 51 - 196 * x, Jump = NOW - x + 0.0001 } end },
	fall = { "fall", 1.1, function(x) return { Mode = "hub", Go = 0.1, Air = 1, Vy = -20 - 50 * x } end },
	land = { "land", 1.6, function(x) return { Mode = "hub", Go = 0, Air = math.max(0, 1 - x / 0.12), Vy = 0 } end },
	charge = { "charge", 1.3, function(x) return { Mode = "charge", Power = math.min(1.1, x) } end },
	launch = { "launch", 0.25, function() return { Mode = "launch", Fast = 0.2, Climb = 0.3 } end },
	fly = { "fly", 9, function(x) return { Mode = "fly", Fast = 0.4 } end },
	dive = { "dive", 2, function(x) return { Mode = "fly", Fast = 0.9, Climb = -0.9 } end },
	climb = { "climb", 3, function(x) return { Mode = "fly", Fast = 0.4, Climb = 0.8 } end },
	left = { "left", 3, function(x) return { Mode = "fly", Fast = 0.4, Bank = -math.min(1, 3 * x) } end },
	right = { "right", 3, function(x) return { Mode = "fly", Fast = 0.4, Bank = math.min(1, 3 * x) } end },
	ring = { "ring", 1.2, function(x) return { Mode = "fly", Fast = 0.4, Snap = NOW - x } end },
	brake = { "brake", 1, function(x) return { Mode = "flare" } end },
	tumble = { "tumble", 3, function(x) return { Mode = "freefall", Fast = 0.3 } end },
	hover = { "hover", 2, function(x) return { Mode = "hover" } end },
	ride = { "ride", 1.5, function(x) return { Mode = "ride" } end },
	blow = { "blow", 1, function(x) return { Mode = "train", Blow = NOW - x + 0.0001 } end },
	calmstand = { "calmstand", 4, function() return { Mode = "hub", Calm = true } end },
	calmfly = { "calmfly", 8, function() return { Mode = "fly", Fast = 0.4, Calm = true } end },
}
local function some(...) local out = {} for _, n in { ... } do table.insert(out, SCENES[n]) end return out end
NOW = 100
"""


def play(P, call, scale=1.0):
    """runs `call` (Luau: play(style, fps, skip, some("stand", ...))) with the real WingRig.luau; {scene: (times, {side: (frames, bones, 4, 4)})}"""
    import wing_motion_check as wmc
    sides = []
    for side, S in P["sides"].items():
        inv, rows = np.linalg.inv(S["rest"]), []
        for i, n in enumerate(S["names"]):
            M = S["rest"][i] if S["up"][i] < 0 else inv[S["up"][i]] @ S["rest"][i]
            rows.append([n, S["names"][S["up"][i]] if S["up"][i] >= 0 else "", *(M[:3, 3] * scale).round(6).tolist(), *M[:3, :3].ravel().round(7).tolist()])
        sides.append([S["name"], rows])
    src = lambda n: (ROOT / "src" / "client" / "Flight" / f"{n}.luau").read_text(encoding="utf-8").replace("--!strict", "", 1)                                 # noqa: E731
    code = wmc.STUBS + "\nlocal SCENES\nlocal SCALE, SKELETON, BONES = %g, %s, %s\n" % (scale, lua(P["skel"]), lua(sides)) + MORE.replace("__STYLES__", src("WingStyles")).replace("__RIG__", src("WingRig")) + "\n" + call
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "play.luau"
        f.write_text(code, encoding="utf-8")
        r = subprocess.run([str(wmc.LUAU), "-O2", "--codegen", str(f)], capture_output=True, text=True)
    if r.returncode or r.stderr.strip():
        sys.exit((r.stderr or r.stdout)[-1800:])
    out, nb = {}, len(P["skel"]["Bones"]) + 1
    for line in r.stdout.splitlines():
        if line.startswith("P "):
            _, name, *v = line.split()
            out.setdefault(name, []).append(np.array(v, float))
        else:
            print(line)
    res = {}
    for name, rows in out.items():
        A = np.array(rows)
        B = A[:, 1:].reshape(len(A), 2 * nb, 12)
        T = np.tile(np.eye(4), (len(A), 2 * nb, 1, 1))
        T[..., :3, :3], T[..., :3, 3] = B[..., :9].reshape(len(A), 2 * nb, 3, 3), B[..., 9:] / scale
        res[name] = (A[:, 0], {side: T[:, i * nb:(i + 1) * nb] for i, side in enumerate(P["sides"])})
    return res


ALL = 'play(nil, 60, 3, some("stand", "stand", "stand", "walk", "run", "stop", "turn", "jump", "land", "jump", "fall", "land", "charge", "launch", "fly", "left", "right", "climb", "dive", "ring", "brake", "tumble", "hover", "ride", "blow", "land", "stand", "calmstand", "calmfly", "calmstand"))'

def tuck(P, wing=0):
    """the best shoulder angles (flap, sweep, pitch) for the tucked wing, by what it touches; the ten best, cheapest first"""
    w, out = P["skel"]["Wings"][wing], []
    for f in range(0, 40, 4):
        for s in range(34, 82, 6):
            for p in range(-30, 1, 5):
                w["Tuck"] = [f, s, p]
                V = skin(P, still(P, 1))
                d, R = depth(P, V), V["WingR"][0]
                cost = 6 * max(d["middle"] - 0.02, 0) + 4 * max(-3.4 - d["lowest"], 0) + 6 * (d["legs"] + d["body"] + d["head"]) + 0.35 * d["wide"] + 0.2 * float(R[:, 2].max())
                out.append((round(cost, 2), (f, s, p), {k: d[k] for k in ("lowest", "middle", "body", "legs", "head", "wide")}))
    return sorted(out, key=lambda r: r[0])[:10]


if __name__ == "__main__":
    if sys.argv[2:3] == ["lows"]:                                                              # python tools/fold_check.py <Id> lows   (the builder does it by itself)
        sys.exit(lows(sys.argv[1]))
    if sys.argv[2:3] == ["tuck"]:                                                              # python tools/fold_check.py <Id> tuck [which wing of a side, 0 ..]
        for r in tuck(load(sys.argv[1]), int((sys.argv[3:] or ["0"])[0])):
            print(*r)
        sys.exit()
    for t in sys.argv[1:]:
        P = load(t)
        for p in (0, 0.25, 0.5, 0.75, 1):
            print(t, "%3d %% folded" % (100 * p), depth(P, skin(P, still(P, p))))
        for name, (_, T) in play(P, ALL).items():
            print("%-10s" % name, depth(P, skin(P, T)))
