"""film_alike (2026-12-23): which cutscenes look too much like one another? The owner: "Make sure that if there are alot of cutscenes, they are all unique".
    python -P tools/film_alike.py [part of a clip's name ...] [top=12] [out=qa/lab/alike.jpg]     the pairs of films whose pictures are nearest to each other
    python -P tools/film_alike.py --wall [part of a clip's name ...] [n=8] [out=qa/lab/wall.jpg]   one row a film: its pictures from the first to the last
    python -P tools/film_alike.py --moves                                                          body moves that more than three films use
It reads the clips of tools/film_lab.py (qa/lab/*.mp4; the newest PC clip of each case, _s _r _k and other devices left out unless named), two pictures a second without the
black bars. A picture is compared by where its light and its edges lie (what one sees as "the same shot") and by its colours. Two clips' likeness = the mean of the best matches
of all their pictures, so that one shared look at the player does not count much, a shared course does. 0 = the same film, about 1 = any two pictures."""
import json, pathlib, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB = ROOT / "qa" / "lab"
FF = str(next(pathlib.Path.home().glob("AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"), "ffmpeg"))
W, H = 96, 54
OPTS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
NAMES = [a for a in sys.argv[1:] if "=" not in a and not a.startswith("--")]


def moves():
    src = (ROOT / "src/client/Flight/BodyPose.luau").read_text(encoding="utf-8")
    body = src.split("REACTIONS", 1)[1]
    names = sorted(set(re.findall(r"^\t(?:\[\")?(\w+)(?:\"\])? = (?:function|\{)", body, re.M)) | set(re.findall(r"REACTIONS\.(\w+) =", src)))
    files = [f for d in ("Cine", "Pets", "Pets/RevealWorlds", "Flight") for f in (ROOT / "src/client" / d).glob("*.luau") if f.name != "BodyPose.luau"]
    texts = {f.stem: f.read_text(encoding="utf-8") for f in files}
    rows = [(n, [s for s, t in texts.items() if re.search(rf"[\"']{n}[\"']", t)]) for n in names]
    for n, who in sorted(rows, key=lambda r: -len(r[1])):
        if len(who) > 3:
            print(f"{len(who):3} {n:16}", " ".join(who))
    print(len(names), "moves,", sum(1 for _, w in rows if not w), "used by nobody")


def span(clip):
    """the film alone, without the hub before and after it: written beside the clip by tools/film_lab.py"""
    f = clip.with_suffix(".json")
    d = json.loads(f.read_text()) if f.exists() else None
    return (d["start"] + 0.5, d["start"] + sum(d["shots"]) - 0.15) if d else (0, 1e9)


def frames(clip):
    kept = LAB / ".frames" / f"{clip.stem}_{int(clip.stat().st_mtime)}.npy"
    if kept.exists():
        return np.load(kept).astype(np.float32) / 255
    raw = subprocess.run([FF, "-v", "error", "-i", str(clip), "-vf", f"fps=2,crop=iw:ih*0.74:0:ih*0.1,scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    kept.parent.mkdir(exist_ok=True)
    for old in kept.parent.glob(f"{clip.stem}_[0-9]*.npy"):
        if re.fullmatch(re.escape(clip.stem) + r"_\d{9,}", old.stem):
            old.unlink()
    np.save(kept, f)
    return f.astype(np.float32) / 255


def pool(a, y, x):  # mean of blocks: y rows, x columns
    n = a.shape[0]
    return a[:, :H // y * y, :W // x * x].reshape(n, y, H // y, x, W // x, -1).mean((2, 4)).reshape(n, -1)


def traits(f):
    lum = f @ np.array([0.3, 0.59, 0.11], np.float32)
    gy, gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1])), np.abs(np.diff(lum, axis=2, prepend=lum[:, :, :1]))
    light = pool(lum[..., None], 9, 16)
    light = (light - light.mean(1, keepdims=True)) / (light.std(1, keepdims=True) + 0.04)
    edge = pool(np.stack([gx, gy], -1), 9, 16)
    edge = (edge - edge.mean(1, keepdims=True)) / (edge.std(1, keepdims=True) + 0.004)
    return light / np.sqrt(light.shape[1]), edge / np.sqrt(edge.shape[1]), pool(f, 3, 4) * 1.6 / np.sqrt(36)


def far(a, b):  # every picture of a against every one of b
    d = 0
    for w, x, y in zip((0.4, 0.35, 1.1), a, b):
        d = d + w * np.sqrt(np.maximum((x * x).sum(1)[:, None] + (y * y).sum(1)[None] - 2 * x @ y.T, 0))
    return d


def one(clip, at, size):
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{max(0, at):.2f}", "-i", str(clip), "-map", "0:v:0", "-frames:v", "1", "-vf", f"crop=iw:ih*0.74:0:ih*0.1,scale={size[0]}:{size[1]}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", size, raw) if len(raw) == size[0] * size[1] * 3 else Image.new("RGB", size)


def wall():
    clips, n, size = chosen(), int(OPTS.get("n", 8)), (int(OPTS.get("w", 240)), int(OPTS.get("w", 240)) * 5 // 12)
    clips = {k: c for k, c in clips.items() if c.with_suffix(".json").exists()}
    jobs = [(c, a + 0.7 + (b - a - 1.6) * i / (n - 1), size) for c in clips.values() for a, b in [span(c)] for i in range(n)]  # from the parting of the clouds on
    with ThreadPoolExecutor(6) as ex:
        pics = list(ex.map(lambda j: one(*j), jobs))
    sheet = Image.new("RGB", (size[0] * n, (size[1] + 14) * len(clips)), (12, 12, 16))
    draw = ImageDraw.Draw(sheet)
    for r, (name, c) in enumerate(clips.items()):
        a, b = span(c)
        draw.text((4, r * (size[1] + 14) + 1), f"{name}   {b - a + 0.65:.1f} s", fill=(255, 220, 90))
        for i in range(n):
            sheet.paste(pics[r * n + i], (i * size[0], r * (size[1] + 14) + 14))
    out = ROOT / OPTS.get("out", "qa/lab/wall.jpg")
    sheet.save(out, quality=84)
    print("wall", out, sheet.size, *clips)


def chosen():
    clips = {}
    for c in sorted(LAB.glob("*.mp4"), key=lambda c: c.stat().st_mtime):
        m = re.fullmatch(r"([a-z0-9]+)_((?:pc|phone|ipad|mac|ultrawide)_\w+?x\d+)_(.+)", c.stem)
        if not m or (NAMES and not any(n == c.stem or n in c.stem and not (LAB / f"{n}.mp4").exists() for n in NAMES)):
            continue
        if not NAMES and (m[2] != "pc_16x9" or re.search(r"_(s|r|k|Reduced)$", m[3])):
            continue
        clips[f"{m[3]} {m[2]}" if NAMES else m[3]] = c
    return clips


def main():
    clips = chosen()
    print(len(clips), "films:", " ".join(clips))
    with ThreadPoolExecutor(4) as pool_:
        F = dict(zip(clips, pool_.map(frames, clips.values())))
    F = {n: f for n, f in F.items() if len(f) >= 4}
    keep = {n: np.array([i for i, x in enumerate(f) if x.std() > 0.06 and span(clips[n])[0] <= i / 2 <= span(clips[n])[1]], int) for n, f in F.items()}  # not the clouds between two scenes, not black
    T = {n: traits(f[keep[n]]) for n, f in F.items() if len(keep[n]) >= 4}
    pairs, L = [], list(T)
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            d = far(T[a], T[b])
            near = (np.sort(d.min(1))[: max(3, len(d) * 2 // 3)].mean() + np.sort(d.min(0))[: max(3, d.shape[1] * 2 // 3)].mean()) / 2
            pairs.append((float(near), a, b, d))
    pairs.sort(key=lambda p: p[0])
    top = int(OPTS.get("top", 12))
    big = {}
    for near, a, b, _ in pairs[: top * 2]:
        print(f"{near:.2f}  {a}  ~  {b}")
    print("middle of all pairs %.2f" % np.median([p[0] for p in pairs]) if pairs else "")
    tw, th = 300, 125
    sheet = Image.new("RGB", (tw * 8 + 20, (th + 16) * min(top, len(pairs))), (12, 12, 16))
    draw = ImageDraw.Draw(sheet)

    def picture(n, i):  # the picture of that half second, sharper than the ones compared
        if (n, i) not in big:
            big[n, i] = one(clips[n], keep[n][i] / 2 + 0.1, (tw, th))
        return big[n, i]

    for r, (near, a, b, d) in enumerate(pairs[:top]):
        draw.text((4, r * (th + 16) + 2), f"{near:.2f}   {a}   ~   {b}", fill=(255, 220, 90))
        d, x = d.copy(), 0
        for _ in range(4):  # the four nearest pairs of pictures, each from another moment
            i, j = np.unravel_index(d.argmin(), d.shape)
            sheet.paste(picture(a, i), (x, r * (th + 16) + 15))
            sheet.paste(picture(b, j), (x + tw, r * (th + 16) + 15))
            x += tw * 2 + 6
            d[max(0, i - 2): i + 3] = 9
            d[:, max(0, j - 2): j + 3] = 9
    out = ROOT / OPTS.get("out", "qa/lab/alike.jpg")
    sheet.save(out, quality=82)
    print("sheet", out, sheet.size)


if __name__ == "__main__":
    moves() if "--moves" in sys.argv else wall() if "--wall" in sys.argv else main()
