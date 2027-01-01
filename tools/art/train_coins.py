"""The training's coins, a richer kind for every two sections (2027-01-01, owner: "have something so that newer sections / higher levels of the trainer give
better rewards like the treadmill and trainers in other games"). Every kind is the one coin (wind_set.py Coin, icon_train_coin.png) in other metals: its
golden rim and its blue face get their own colours by how light they are, the white wing stays. Kind 3 is the coin as it was.

    python tools/art/train_coins.py            writes assets/ui/train_coin_<k>.png (the model's picture) and icon_train_coin_<k>.png, and lists them
then python tools/ui_upload.py train_coin_1 icon_train_coin_1 ...     src/client/Flight/TunnelCoins.luau names them"""
import json, pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / "assets" / "ui"
GOLD = ((214, 110, 20), (255, 190, 48), (255, 246, 128))
# rim: dark, middle, light; face: dark, light
KINDS = {
    1: (((112, 50, 26), (196, 104, 60), (255, 190, 138)), ((44, 70, 104), (104, 146, 186))),      # copper
    2: (((146, 160, 194), (214, 225, 244), (255, 255, 255)), ((18, 92, 196), (84, 178, 252))),     # silver
    4: (GOLD, ((2, 112, 66), (70, 226, 132))),                                                    # jade
    5: (GOLD, ((156, 6, 44), (255, 84, 104))),                                                    # ruby
    6: (((138, 108, 190), (222, 206, 252), (255, 255, 255)), ((84, 14, 188), (190, 96, 255))),    # amethyst
    7: (((22, 138, 208), (118, 224, 255), (240, 255, 255)), ((16, 34, 120), (64, 120, 236))),     # diamond
    8: (((132, 40, 232), (255, 92, 196), (255, 240, 150)), ((22, 8, 78), (120, 56, 226))),        # star
}


def ramp(k, stops):
    at = np.linspace(0, 1, len(stops))
    return np.stack([np.interp(k, at, [s[i] for s in stops]) for i in range(3)], -1)


def paint(src, rim, face):
    a = np.asarray(src.convert("RGBA")).astype(float)
    rgb, out = a[..., :3], a.copy()
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    light = rgb @ (0.3, 0.59, 0.11)
    warm = np.clip((np.minimum(r, g * 1.9) - b - 30) / 60, 0, 1)            # how much of it is gold
    cold = np.clip((b - r - 70) / 60, 0, 1)                                 # and blue: the wing's own shade is only a little blue
    for part, stops in ((warm, rim), (cold, face)):
        seen = part > 0.9
        lo, hi = np.percentile(light[seen], (2, 98))
        k = np.clip((light - lo) / (hi - lo), 0, 1)
        dark = np.clip(light / lo, 0, 1)[..., None]                         # into the icon's ink
        out[..., :3] = out[..., :3] * (1 - part[..., None]) + ramp(k, stops) * dark * part[..., None]
    return Image.fromarray(out.round().astype("uint8"), "RGBA")


if __name__ == "__main__":
    skin = Image.open(ROOT / "assets" / "models" / "WindTunnel" / "Coin.png").convert("RGBA").resize((512, 512), Image.LANCZOS)
    icon = Image.open(UI / "icon_train_coin.png").convert("RGBA")
    names = []
    for k, (rim, face) in KINDS.items():
        for name, src in ((f"train_coin_{k}", skin), (f"icon_train_coin_{k}", icon)):
            im = paint(src, rim, face)
            (im.convert("RGB") if src is skin else im).save(UI / f"{name}.png")
            names.append(name)
    listed = UI / "manifest.json"
    rows = json.loads(listed.read_text(encoding="utf-8"))
    have = {e["name"] for e in rows}
    rows += [{"file": f"{n}.png", "name": n, "use": "Training: the coin of two winds, as " + ("a picture" if n.startswith("icon") else "the model wears it") + " (tools/art/train_coins.py)."} for n in names if n not in have]
    listed.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(*names)
