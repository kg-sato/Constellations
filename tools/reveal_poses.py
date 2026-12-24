"""Draws the player's poses and reactions (src/client/Flight/BodyPose.luau, Pets/RevealDouble.luau) as a sheet, without Studio: a block body put
through the joints' own sums (Apply, React, Ground), seen as the reveal films see him: from the front, on his right.
    python tools/reveal_poses.py <out.jpg> [name ...] [yaw=45] [n=8] [every=0.16]     no names = all reactions, acts = RevealDouble's
A reaction is one row, n pictures `every` seconds apart; a pose is one picture. yaw = degrees from his face to his right side."""
import math, pathlib, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = (ROOT / "src/client/Flight/BodyPose.luau").read_text(encoding="utf-8").replace("\r\n", "\n")
BOTH = {"LElbow": "Elbow", "RElbow": "Elbow", "LKnee": "Knee", "RKnee": "Knee"}
KINDS = ["LArm", "RArm", "LElbow", "RElbow", "LLeg", "RLeg", "LKnee", "RKnee", "Neck", "Waist", "Root", "RootDrop", "RootMove"]
W, H, SCALE = 190, 230, 33  # px, px, px a stud


# the tables of the file ---------------------------------------------------------------------------------------------------
def table(text, i):
    """the Luau table that opens at text[i], and where it ends"""
    out, n, i = {}, 0, i + 1
    while True:
        m = re.compile(r"(?:\s|,|--[^\n]*)*").match(text, i)
        i = m.end()
        if text[i] == "}":
            return out, i + 1
        m = re.compile(r"(\w+)\s*=\s*").match(text, i)
        key = m[1] if m else None
        i = m.end() if m else i
        if text[i] == "{":
            v, i = table(text, i)
        elif text[i] == '"':
            j = text.index('"', i + 1)
            v, i = text[i + 1:j], j + 1
        else:
            m = re.compile(r"([VK])\(([^)]*)\)|(-?[\d.]+)").match(text, i)
            if m[1]:
                v = np.array([float(x) for x in m[2].split(",")] + [0, 0], float)[:3] * (math.radians(1) if m[1] == "K" else 1)
            else:
                v = float(m[3])
            i = m.end()
        if key is None:
            n += 1
            key = n
        out[key] = v


POSES = table(SRC, SRC.index("local POSES: { [string]: Pose } = {") + len("local POSES: { [string]: Pose } = "))[0]
for name, p in table(SRC, SRC.index("for name, p in {") + len("for name, p in "))[0].items():
    POSES[name] = {k: v if k == "RootDrop" else v * math.radians(1) for k, v in p.items()}
ACTS = (ROOT / "src/client/Pets/RevealDouble.luau").read_text(encoding="utf-8").replace("\r\n", "\n").split("local ACTS: { [string]: any } = ")[1].split("\nM.ACTS")[0]
ACTS = table(ACTS.replace("P({", "{").replace("})", "}").replace("d(", "V("), 0)[0]
for name, p in ACTS.items():
    POSES[name] = {k: v if k == "RootDrop" else v * math.radians(1) for k, v in p.items()}
REACTIONS = table(SRC, SRC.index("local REACTIONS: { [string]: any } = {") + len("local REACTIONS: { [string]: any } = "))[0]
ZERO = np.zeros(3)


def get(p, k):
    return p.get(k, p.get(BOTH.get(k, "")))


def mix(a, b, t):
    out = {}
    for k in KINDS:
        va, vb = get(a, k), get(b, k)
        if va is not None or vb is not None:
            va, vb = (ZERO if v is None else v for v in (va, vb))
            out[k] = va + (vb - va) * t
    return out


def key_pose(key):
    p = dict(POSES[key[1]])
    for k, v in key.get("Add", {}).items():
        p[k] = (ZERO if get(p, k) is None else get(p, k)) + v
    return p


def ease(how, u):
    if how in ("out", "over"):
        u = u ** 1.35
    if how == "out":
        return 1 - (1 - u) ** 3
    if how == "in":
        return u * u
    if how == "over":
        return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2
    return u * u * (3 - 2 * u)


def react(name, t):
    act = REACTIONS[name]
    size = max(k for k in act if isinstance(k, int))
    i, was, stood = 1, POSES["rest"], ZERO
    while True:
        key = act[i]
        pose, move = key_pose(key), key.get("Move", ZERO)
        length = key[2] + key.get("Hold", 0)
        if t < length or i == size and "Loop" not in act:
            u = min(max(t / key[2], 0), 1)
            at = stood + (move - stood) * u * (2 - u) + np.array([0, 4 * key.get("Hop", 0) * u * (1 - u), 0])
            out = mix(was, pose, ease(key.get(3), u))
            if "Turn" in key:
                out["Root"] = out.get("Root", ZERO) + np.array([0, math.radians(key["Turn"]) * u * u * (3 - 2 * u), 0])
            return out, at
        t -= length
        was, stood = pose, move
        i = int(act["Loop"]) if i == size else i + 1


# the body: part, the joint it hangs on, that joint's place on the part above and on itself, its size, its colour -----------
SUIT, LIMB, SKIN = (74, 78, 104), (104, 110, 146), (246, 236, 222)
BODY = [("Hips", None, (0, -1, 0), (0, -0.2, 0), (2, 0.4, 1), SUIT), ("Chest", "Waist", (0, 0.2, 0), (0, -0.8, 0), (2, 1.6, 1), SUIT),
        ("Head", "Neck", (0, 0.8, 0), (0, -0.6, 0), (1.2, 1.2, 1.2), SKIN)]
for s, x in (("L", -1), ("R", 1)):
    BODY += [(s + "Up", s + "Arm", (x, 0.563, 0), (-0.5 * x, 0.394, 0), (1, 1.17, 1), LIMB), (s + "Low", s + "Elbow", (0, -0.334, 0), (0, 0.259, 0), (0.98, 1.05, 0.98), LIMB),
             (s + "Hand", None, (0, -0.5, 0), (0, 0.125, 0), (1.04, 0.36, 1.04), SKIN),
             (s + "Thigh", s + "Leg", (0.5 * x, -0.2, 0), (0, 0.42, 0), (1, 1.22, 1), SUIT), (s + "Shin", s + "Knee", (0, -0.4, 0), (0, 0.38, 0), (0.98, 1.2, 0.98), SUIT),
             (s + "Foot", None, (0, -0.55, 0), (0, 0.1, 0), (1.02, 0.3, 1.02), (40, 40, 52))]
ABOVE = {"Chest": "Hips", "Head": "Chest", "LUp": "Chest", "RUp": "Chest", "LThigh": "Hips", "RThigh": "Hips"} | {s + a: s + b for s in "LR" for a, b in (("Low", "Up"), ("Hand", "Low"), ("Shin", "Thigh"), ("Foot", "Shin"))}


def turn(a):
    (cx, cy, cz), (sx, sy, sz) = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def stand(pose, move):
    """each part's place and turn, the lowest foot or knee on the ground unless he hops"""
    root = turn(get(pose, "Root") if get(pose, "Root") is not None else ZERO)
    drop = get(pose, "RootDrop")
    at = {}
    for name, joint, c0, c1, size, _ in BODY:
        if name == "Hips":
            r, p = root, np.array([0, 3 - 1 - (0 if drop is None else drop[0] if hasattr(drop, "__len__") else drop) * 1.45, 0])
        else:
            pr, pp = at[ABOVE[name]]
            a = get(pose, joint) if joint else None
            r, p = pr @ turn(ZERO if a is None else a), pp + pr @ np.array(c0, float)
        at[name] = (r, p - r @ np.array(c1, float))
    low = min((p + r @ (np.array(s) * size / 2))[1] for (name, _, _, _, size, _), (r, p) in zip(BODY, at.values()) for s in np.ndindex(2, 2, 2) for s in [np.array(s) * 2 - 1])
    up = np.array([move[0], move[1] - min(low, 0) if low < 0 else move[1], move[2]])
    return {k: (r, p + up) for k, (r, p) in at.items()}


def draw(pose, move, yaw, words):
    a = math.radians(yaw)
    look = np.array([-math.sin(a), -0.12, math.cos(a)])  # he faces -Z; the lens is before him, on his right (+X)
    look /= np.linalg.norm(look)
    right = np.cross(look, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, look)
    xs, ys = np.meshgrid((np.arange(W) + 0.5 - W / 2) / SCALE, (H - 26 - np.arange(H)) / SCALE)
    o = xs[..., None] * right + ys[..., None] * up - look * 20
    best, img = np.full((H, W), 1e9), np.full((H, W, 3), (206, 226, 246), float)
    img[ys < 0] = (150, 196, 120)
    lamp = np.array([0.35, 0.85, -0.4]); lamp /= np.linalg.norm(lamp)
    for (name, _, _, _, size, color), (r, p) in zip(BODY, stand(pose, move).values()):
        lo, ld, half = (o - p) @ r, look @ r, np.array(size) / 2
        with np.errstate(divide="ignore", invalid="ignore"):
            t1, t2 = (-half - lo) / ld, (half - lo) / ld
        near, far = np.minimum(t1, t2), np.maximum(t1, t2)
        t = near.max(-1)
        hit = (t < far.min(-1)) & (t < best)
        axis = near.argmax(-1)
        n = np.zeros((H, W, 3)); np.put_along_axis(n, axis[..., None], -np.sign(ld)[axis][..., None], -1)
        shade = 0.62 + 0.38 * np.clip(n @ r.T @ lamp, 0, 1)
        c = np.broadcast_to(np.array(color, float), (H, W, 3)).copy()
        if name == "Head":  # two eyes and a mouth on the front
            q = lo + t[..., None] * ld
            front = (axis == 2) & (ld[2] > 0)
            eye = (abs(abs(q[..., 0]) - 0.24) < 0.08) & (abs(q[..., 1] - 0.06) < 0.13) | (abs(q[..., 0]) < 0.14) & (abs(q[..., 1] + 0.24) < 0.05)
            c[front & eye] = (20, 20, 30)
        img[hit] = (c * shade[..., None])[hit]
        best[hit] = t[hit]
    im = Image.fromarray(img.clip(0, 255).astype("uint8"))
    ImageDraw.Draw(im).text((4, 2), words, fill=(20, 20, 40), font=ImageFont.load_default(14))
    return im


if __name__ == "__main__":
    names = [a for a in sys.argv[2:] if "=" not in a]
    opts = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    yaw, n, every = float(opts.get("yaw", 45)), int(opts.get("n", 8)), float(opts.get("every", 0.16))
    rows, single = [], []
    for name in ACTS if names == ["acts"] else names or REACTIONS:
        if name in REACTIONS:
            rows.append([draw(*react(name, i * every), yaw, f"{name} {i * every:.2f}") for i in range(n)])
        else:
            single.append(draw(POSES[name], ZERO, yaw, name))
    rows += [single[i:i + n] for i in range(0, len(single), n)]
    sheet = Image.new("RGB", (n * W, len(rows) * H), (255, 255, 255))
    for y, row in enumerate(rows):
        for x, im in enumerate(row):
            sheet.paste(im, (x * W, y * H))
    sheet.save(sys.argv[1], quality=90)
    print(sys.argv[1], sheet.size, len(rows), "rows")
