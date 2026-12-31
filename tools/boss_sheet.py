"""The pictures one looks at while a boss's entrance is made (docs/BOSS_FILMS.md):
    python tools/boss_sheet.py BlizzardTitan sky                     its two skies before they are uploaded: the storm, the same before the stroke, the home        -> qa/detail/boss/<Id>_sky.jpg
    python tools/boss_sheet.py BlizzardTitan models                  its set, after film_sets_boss.py <Id> views                                   -> qa/detail/boss/<Id>_set.jpg
    python tools/boss_sheet.py BlizzardTitan [worker] [phone_20x9]   the seven pictures of the owner's clip above, ours below (after film_lab.py)   -> qa/detail/boss/film_<Id>[_phone].jpg
    python tools/boss_sheet.py BlizzardTitan [worker] [phone_20x9] 3.2 5.9 ...      whole pictures at these seconds of the film                    -> qa/detail/boss/<Id>_frames[_phone].jpg
worker = the name film_lab.py was called with (else boss)."""
import io
import json
import math
import pathlib
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "detail" / "boss"
NAMES = "1 the sign alone|2 its light wakes|3 a first piece of it|4 close to the lens|5 it rises|6 the stroke, it swallows us|7 its home".split("|")
HIS = [(.6, 1.8), (2.3, 3.7), (4.6, 5.3), (6.75, 7.3), (8.35, 8.75), (9.6, 10.6), (11.6, 13.6)]
OURS = [(1.3, 2.3), (3.0, 3.95), (4.7, 6.1), (6.75, 7.65), (8.2, 8.8), (9.95, 10.8), (11.75, 13.2)]


def sky(boss):
    sys.path.insert(0, str(ROOT / "tools"))
    import section_sky as K
    rows = []
    for pitch, fov in ((12, 62), (34, 74)):
        f, r, t = K.dirv(0, pitch), np.array([1.0, 0, 0]), math.tan(math.radians(fov / 2))
        x, y = np.meshgrid(np.linspace(-1, 1, 960) * t * 16 / 9, np.linspace(1, -1, 540) * t)
        d = f + x[..., None] * r + y[..., None] * np.cross(r, f)
        rows.append(np.hstack([K.paint(boss + w, d / np.linalg.norm(d, axis=-1, keepdims=True)) for w in ("Storm", "Grey", "Home")]))
    return Image.fromarray(np.vstack(rows))


def models(boss):
    names = list(json.loads((ROOT / f"assets/models/FilmSets/SetBoss{boss}.json").read_text(encoding="utf-8"))["models"])
    s = Image.new("RGB", (2160, 320 * ((len(names) + 1) // 2)))
    for k, n in enumerate(names):
        s.paste(Image.open(ROOT / f"qa/lab/models/Boss{boss}_{n}.jpg").resize((1080, 320)), (k % 2 * 1080, k // 2 * 320))
    return s


def run(*a):
    return subprocess.run(["ffmpeg", "-v", "error", *map(str, a), "-"], capture_output=True).stdout


def shot(path, t):
    return Image.open(io.BytesIO(run("-ss", f"{t:.3f}", "-i", path, "-frames:v", 1, "-f", "image2pipe", "-c:v", "png"))).convert("RGB")


def begin(clip, boss):
    """the second of the clip at which the film begins: its White fills the picture just before the last shot"""
    way = (ROOT / f"src/client/Cine/BossWays/{boss}.luau").read_text(encoding="utf-8")
    stage = (ROOT / "src/client/Cine/BossStage.luau").read_text(encoding="utf-8")
    white = [int(v) for v in re.search(r"\bWhite = RGB\((\d+), (\d+), (\d+)\)", way + " White = RGB(206, 246, 236)").groups()]
    home = float(re.search(r"\bhome = ([\d.]+)", re.search(r"\bTimes = \{.*?\}", way + " Times = {}")[0] + re.search(r"TIMES = \{.*?\}", stage)[0])[1])
    f = np.frombuffer(run("-i", clip, "-vf", "fps=30,scale=32:18", "-f", "rawvideo", "-pix_fmt", "rgb24"), np.uint8).reshape(-1, 18, 32, 3).astype(int)
    pale = np.nonzero((np.abs(f[:, 3:15] - white).max(-1) < 18).mean((1, 2)) > .9)[0]
    if not len(pale):
        raise SystemExit(f"the white between the sixth and the seventh picture is not in {clip}")
    return float(pale.mean()) / 30 - home + .02


def main():
    boss, words = sys.argv[1], sys.argv[2:]
    if words[:1] in (["sky"], ["models"]):
        im, out = globals()[words[0]](boss), OUT / f"{boss}_{'sky' if words[0] == 'sky' else 'set'}.jpg"
    else:
        times = [float(w) for w in words if re.fullmatch(r"[\d.]+", w)]
        dev = next((w for w in words if re.fullmatch(r"[a-z]+_\d+x\d+", w)), "pc_16x9")
        worker = next((w for w in words if re.fullmatch(r"[a-z][a-z0-9]*", w)), "boss")
        clip = ROOT / f"qa/lab/{worker}_{dev}_boss_{boss}.mp4"
        t0, phone = begin(clip, boss), "" if dev == "pc_16x9" else "_" + dev.split("_")[0]
        if times:
            ims = [shot(clip, t0 + t) for t in times]
            w, h = 960, round(960 * ims[0].height / ims[0].width)
            im, out = Image.new("RGB", (2 * w, h * ((len(ims) + 1) // 2))), OUT / f"{boss}_frames{phone}.jpg"
            for i, p in enumerate(ims):
                im.paste(p.resize((w, h), Image.LANCZOS), (i % 2 * w, i // 2 * h))
        else:
            w, first = 480, shot(clip, t0 + 1.3)
            h = round(w * first.height / first.width)
            im, out = Image.new("RGB", (7 * (w + 8), 461 + 2 * (h + 6)), (18, 18, 24)), OUT / f"film_{boss}{phone}.jpg"
            d = ImageDraw.Draw(im)
            for i in range(7):
                x = i * (w + 8)
                d.text((x + 6, 7), NAMES[i], fill=(255, 235, 140))
                for k in range(2):
                    im.paste(shot(ROOT / "qa/refs_boss/boss.mp4", HIS[i][k]).resize((238, 423), Image.LANCZOS), (x + k * 241, 26))
                    im.paste(shot(clip, t0 + OURS[i][k]).resize((w, h), Image.LANCZOS), (x, 461 + k * (h + 6)))
    im.save(out, quality=90)
    print(out, im.size)


if __name__ == "__main__":
    main()
