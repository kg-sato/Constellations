"""The loading screen's pictures for the game, cut as the v7 review board draws them (tools/loading_board.py), at most 1024
pixels a side (Roblox's image limit), into assets/ui/ with a manifest row each; then upload them with
`python tools/ui_upload.py load_sky load_bankF ...` and copy their ids into src/first/LoadingScreen.client.luau (ASSETS).
The clouds are the films' blocks since 2026-12-22 (owner: "Make sure that the artstyle for everything is the same"), rendered by
`blender -b --factory-startup -t 4 -P tools/art/block_puffs.py -- load <folder>`; same sizes and
haze as before, the near one a little out of focus.
    python tools/loading_art.py <folder of cloud_*.png> [<folder of logo text.png, wing.png>]    (no logo folder: the clouds alone)
Prints each picture's size and, for the logo, where its pieces sit in the board's 1920-wide render (LOGO_AT in the script)."""
import json
import pathlib
import sys

from PIL import Image, ImageOps

LOGO = len(sys.argv) > 2
sys.argv = [sys.argv[0], sys.argv[1], ".", sys.argv[2] if LOGO else "."]  # loading_board reads its folders from argv when imported
import loading_board as lb  # noqa: E402

UI = pathlib.Path(__file__).resolve().parents[1] / "assets" / "ui"


def fit(im, n=1024):
    k = min(1, n / max(im.size))
    return im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def room(im, n):
    """clear pixels round a picture: the size its script and the tier cards count on"""
    return ImageOps.expand(im, n, (255, 255, 255, 0))


pics = {
    "load_bankF": (lb.cloud("bank", 1500, .5, 0, True), "Loading screen far cloud bank, hazed, foot melts into the haze."),
    "load_smallF": (room(lb.cloud("small", 420, .42), 2), "Loading screen small far cloud, hazed."),
    "load_midF": (room(lb.cloud("mid", 520, .4), 2), "Loading screen middle far cloud, hazed."),
    "load_mid": (lb.cloud("mid", 900, .08), "Loading screen middle cloud."),
    "load_big": (lb.cloud("big", 1300), "Loading screen big near cloud."),
    "load_near": (room(lb.cloud("mid", 620, 0, 4), 36), "Loading screen cloud that rushes along the bottom edge, a little out of focus."),
}
if LOGO:
    lg = lb.logo()
    pics |= {
        "load_sky": (lb.sky().convert("RGB"), "Loading screen sky: deep blue to pale horizon, sun glow and rays behind the logo (board v7)."),
        "load_text": (lg["text"][0], "Loading screen sculpted name FLY & SAVE PETS! with its ink edge (logo v6)."),
        "load_wing": (lg["wing"][0], "Loading screen logo wing (left one; the right is the same image mirrored)."),
    }
man = json.loads((UI / "manifest.json").read_text(encoding="utf-8"))
have = {e["name"] for e in man}
for name, (im, use) in pics.items():
    im = fit(im)
    im.save(UI / f"{name}.png", optimize=True)
    print(name, im.size)
    if name not in have:
        man.append({"file": f"{name}.png", "name": name, "use": use})
(UI / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
if LOGO:
    print("LOGO_AT", {k: v[1] for k, v in lg.items()}, "source sizes", {k: v[0].size for k, v in lg.items()})
