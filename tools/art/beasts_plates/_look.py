"""_look: pictures of a pet of plates in the light of the hub.
    python tools/art/beasts_plates/_look.py <Id> [round | poses | head | beside | flat] [size=700] [old]        -> qa/detail/plates/<Id>_<what>.jpg
round = from six sides; poses = stand, its POSES and shut lids; head = four times close; beside = the pet of today left, the new one right, the same camera, whole and head; flat = one dark colour; old = draw the pet of today
    python tools/art/beasts_plates/_look.py samples <Id ...>                                                    -> qa/detail/plates/samples.jpg
    python tools/art/beasts_plates/_look.py small <Id ...>          as on a phone, each pet 150 pixels high     -> qa/detail/plates/small.jpg
A pet's file says HEAD = (middle of its head, half its size) and POSES = {name: {part: (x, y, z) degrees}}; front up = x below 0, an open jaw = x above 0."""
import importlib
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT, TMP = os.path.join(ROOT, "qa", "detail", "plates"), os.path.join(ROOT, "qa", "detail", "plates", "tmp")
sys.path.insert(0, HERE)
glb = lambda pid, old=False: os.path.join(ROOT, "assets", "models", "BeastsVoxel" if old else "BeastsPlates", pid + ".glb").replace("\\", "/")        # noqa: E731


def view(pid, turn, up=8, close=1.0, head=None, old=False, **more):
    """a camera round the pet: turn = degrees from its front towards its left, up = degrees above it; it sees the pet of today and the new one whole, both at the same size"""
    a, b = np.radians((turn, up))
    way = np.array((np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)))
    if head:
        at, r = np.array(head[0], float), head[1]
    else:
        across, high = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a) * np.sin(b), np.cos(a) * np.sin(b), np.cos(b)))
        q = [p for o in (True, False) if os.path.exists(glb(pid, o)) for p in json.load(open(glb(pid, o)[:-4] + ".json"))["parts"] if p["kind"] != "glow"]
        c, s = (np.array([p[n] for p in q])[:, [0, 2, 1]] for n in ("bbox_center_roblox", "bbox_size_roblox"))
        c[:, 0] *= -1
        ends = [((c @ v - s @ abs(v) / 2).min(), (c @ v + s @ abs(v) / 2).max()) for v in (across, high)]
        at, r = across * np.mean(ends[0]) + high * np.mean(ends[1]), max(np.ptp(e) for e in ends) / 2 * 1.16
    eye = at + way * r * 3.5 / close
    return dict(glb=glb(pid, old), eye=eye.tolist(), at=at.tolist(), lens=70, **more)


def draw(views, size):
    os.makedirs(TMP, exist_ok=True)
    tag = str(os.getpid())
    for i, v in enumerate(views):
        v.update(out=os.path.join(TMP, "%s_%d.jpg" % (tag, i)), size=v.get("size", [size, size]))
    job = os.path.join(TMP, tag + ".json")
    json.dump(views, open(job, "w"))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "art", "turn.py"), os.path.join(HERE, "_shot.py"), job], capture_output=True, text=True, cwd=ROOT)
    assert "DRAWN" in r.stdout, r.stdout[-1500:] + r.stderr[-1500:]
    got = [Image.open(v["out"]).convert("RGB") for v in views]
    for v in views:
        os.remove(v["out"])
    os.remove(job)
    return got


def sheet(images, wide, path, names=()):
    w, h = images[0].size
    s = Image.new("RGB", (w * wide, h * ((len(images) + wide - 1) // wide)), (255, 255, 255))
    for i, im in enumerate(images):
        s.paste(im, (i % wide * w, i // wide * h))
        if i < len(names):
            ImageDraw.Draw(s).text((i % wide * w + 14, i // wide * h + 10), names[i], fill=(10, 20, 50), font=ImageFont.truetype("arial.ttf", max(18, w // 28)))
    s.save(path, quality=93)
    print(path)


def main():
    pid, what = sys.argv[1], (sys.argv[2:] + ["round"])[0]
    size, old = next((int(a[5:]) for a in sys.argv if a.startswith("size=")), 700), "old" in sys.argv
    if pid == "samples":
        ids = [a for a in sys.argv[2:] if "=" not in a]
        im = draw([view(i, importlib.import_module(i).VIEW, 8, old=o) for i in ids for o in (True, False)], size)
        sheet(im, 2, os.path.join(OUT, "samples.jpg"), [t for i in ids for t in (i + ": today", i + ": new")])
        return
    if pid == "small":
        ids, rows = sys.argv[2:], []
        got = draw([view(i, importlib.import_module(i).VIEW, 8, old=o) for o in (True, False) for i in ids], 900)
        for im in got:
            on = np.abs(np.asarray(im).astype(int) - np.asarray(im)[2, 2]).sum(2) > 60
            y, x = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
            im = im.crop((x[0], y[0], x[-1] + 1, y[-1] + 1))
            rows.append(im.resize((round(im.width * 150 / im.height), 150), Image.LANCZOS))
        s = Image.new("RGB", (260 * len(ids), 380), got[0].getpixel((2, 2)))
        for k, im in enumerate(rows):
            s.paste(im, (260 * (k % len(ids)) + (260 - im.width) // 2, 20 + 190 * (k // len(ids))))
        s.save(os.path.join(OUT, "small.jpg"), quality=95)
        print("small.jpg: above today, below new")
        return
    m = importlib.import_module(pid)
    path = os.path.join(OUT, "%s%s_%s.jpg" % (pid, "_old" if old else "", what))
    if what == "round":
        sheet(draw([view(pid, t, u, old=old) for t, u in ((32, 8), (90, 4), (0, 4), (-40, 28), (150, 14), (25, -25))], size), 3, path)
    elif what == "flat":
        sheet(draw([view(pid, t, 6, old=o, flat=True) for o in (True, False) for t in (35, 90, 0)], size), 3, path)
    elif what == "poses":
        sheet(draw([view(pid, t, 8, pose=q, lids=n == "lids") for n, q in {"stand": {}, **m.POSES, "lids": {}}.items() for t in (m.VIEW, -70)], size), 4, path, [n for n in ("stand", *m.POSES, "lids") for _ in (0, 1)])
    elif what == "head":
        sheet(draw([view(pid, t, u, head=m.HEAD, old=old) for t, u in ((40, 6), (0, 4), (88, 2), (24, -18))], size), 2, path)
    elif what == "beside":
        sheet(draw([view(pid, m.VIEW, 8, old=o) for o in (True, False)] + [view(pid, 90, 6, old=o) for o in (True, False)] + [view(pid, 0, 6, old=o) for o in (True, False)], size), 2, path, ("today", "new"))


if __name__ == "__main__":
    main()
