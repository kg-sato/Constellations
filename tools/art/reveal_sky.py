"""reveal_sky (owner, 2026-12-22: "Make sure that the artstyle for everything is the same, The blocky cartoon one of the clouds
looks pretty good"): the skies of three reveals, over the block clouds of tools/art/sky_clouds.py instead of soft banks and nets:
Leaf (Uncommon: a green spring morning), Lagoon (Rare: light in clear water), Crimson (Mythic: day gone black-red).
    python tools/art/reveal_sky.py [Leaf ...] [--size 1024]    paints assets/sky_reveal/<Sky>_<Bk|Dn|Ft|Lf|Rt|Up>.png, qa/reveal/sky_<Sky>.jpg
    python tools/studio_lock.py reveal -- python tools/art/reveal_sky.py --upload [Leaf ...]      Edit mode; prints the rows for RevealSet"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import section_sky as S  # noqa: E402
from event_sky import HERO, stars  # noqa: E402

HOME = ROOT / "assets" / "sky_reveal"


def leaf(d, elev, az):
    """light falls through the leaves up the flight path"""
    col = S.ramp(elev, [(-90, (96, 176, 112)), (0, (246, 255, 206)), (6, (196, 244, 168)), (18, (112, 214, 150)), (40, (40, 158, 134)), (90, (14, 92, 104))])
    sun = S.dirv(0, 40)
    a = S.ang(d, sun)
    px, py, ok = S.plane_deg(d, sun)
    phi = np.arctan2(py, px)
    col = S.over(col, (246, 255, 190), (np.cos(phi * 11 + 0.8) > 0.5) * S.smooth(66, 12, a) * (a > 5) * 0.2 * ok)
    for rr, al in ((48, 0.2), (30, 0.3), (17, 0.5), (9, 0.7)):
        col = S.over(col, (250, 255, 206), S.smooth(rr, rr * 0.35, a) * al)
    col = S.over(col, (255, 255, 240), S.smooth(5.4, 4.2, a))
    return S.photo(col, d, "Candy", tone=[(126, (38, 118, 92)), (157, (72, 166, 100)), (182, (126, 208, 116)), (202, (190, 238, 146)), (218, (244, 255, 206))])


def lagoon(d, elev, az):
    """under clear water: the light comes from above in broad shafts"""
    col = S.ramp(elev, [(-90, (30, 128, 190)), (0, (190, 252, 250)), (8, (112, 232, 240)), (22, (46, 186, 232)), (44, (22, 128, 214)), (90, (12, 74, 176))])
    sun = S.dirv(0, 62)
    a = S.ang(d, sun)
    px, py, ok = S.plane_deg(d, sun)
    phi = np.arctan2(py, px)
    col = S.over(col, (206, 252, 255), (np.cos(phi * 9 + 0.3) > 0.4) * S.smooth(84, 14, a) * (a > 6) * 0.2 * ok)
    for rr, al in ((54, 0.18), (34, 0.3), (19, 0.5), (10, 0.7)):
        col = S.over(col, (222, 255, 255), S.smooth(rr, rr * 0.35, a) * al)
    return S.photo(col, d, "Morning", tone=[(164, (22, 88, 176)), (188, (38, 140, 212)), (208, (84, 192, 234)), (226, (156, 232, 248)), (240, (236, 255, 255))])


def crimson(d, elev, az):
    """no sun is painted: the black moon and its corona are models that stand at HERO, so only their glow is here"""
    col = S.ramp(elev, [(-90, (30, 5, 14)), (0, (255, 128, 58)), (5, (232, 62, 42)), (15, (158, 22, 40)), (34, (78, 8, 32)), (62, (34, 4, 24)), (90, (16, 2, 18))])
    col = col + (stars(d, 17, 0.0014) * S.smooth(30, 50, elev))[..., None] * np.array([255.0, 214, 196])
    a = S.ang(d, HERO)
    for rr, al in ((56, 0.2), (36, 0.3), (22, 0.45), (13, 0.6)):
        col = S.over(col, (255, 92, 44), S.smooth(rr, rr * 0.35, a) * al)
    return S.photo(col, d, "Eclipse", tone=[(28, (44, 6, 28)), (54, (92, 12, 36)), (76, (148, 24, 42)), (98, (212, 54, 48)), (114, (255, 116, 62)), (128, (255, 190, 110))])


SKIES = {"Leaf": (leaf, ((150, 214, 132), (96, 176, 112))), "Lagoon": (lagoon, ((120, 208, 236), (30, 128, 190))), "Crimson": (crimson, ((120, 20, 36), (30, 5, 14)))}


def main():
    args = sys.argv[1:]
    size = int(args.pop(args.index("--size") + 1)) if "--size" in args else 1024
    names = [a for a in args if not a.startswith("--")] or list(SKIES)
    if "--upload" in args:
        import section_sky_upload as U
        U.HOME.update({n: "sky_reveal" for n in names})
        U.some(names)
        log = json.loads((HOME / "uploads.json").read_text(encoding="utf-8"))
        for n in names:
            print(f"\t{n} = {{ " + ", ".join('"%s"' % log[f"{n}_{f}.png"]["id"] for f in S.FACES) + " },")
        return
    for n in names:
        S.PAINT[n], S.FLOOR[n] = SKIES[n]
        cube = np.stack([S.paint(n, S.face_dirs(f, size)) for f in S.FACES])
        for i, f in enumerate(S.FACES):
            Image.fromarray(cube[i]).save(HOME / f"{n}_{f}.png", optimize=True)
        (ROOT / "qa" / "reveal").mkdir(parents=True, exist_ok=True)
        views = [S.preview(cube, 960, 540, pitch=p) for p in (12, 40)]
        Image.fromarray(np.concatenate(views, 1)).save(ROOT / "qa" / "reveal" / f"sky_{n}.jpg", quality=88)
        print(n, "seams", S.seam_test(cube))


if __name__ == "__main__":
    main()
