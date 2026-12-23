"""The hand on the QTE's button (src/client/UI/QteUI.luau): a white cartoon glove that points at what it presses, in the icons' own look
(assets/ui/gen_ui_pack.py: thick black edge, light from the top left). Writes assets/ui/qte_hand.png and its row in manifest.json;
tools/ui_upload.py qte_hand puts it on Roblox.
    python tools/art/qte_art.py"""
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / "assets" / "ui"
sys.path[:0] = [str(UI), str(pathlib.Path(__file__).resolve().parent)]
import jsonlock  # noqa: E402
from gen_ui_pack import OUTLINE, SEP, SS, Canvas, capsule_pts  # noqa: E402

LIGHT, DARK, SHADE = "#FFFFFF", "#D3E2FA", "#7F9BD0"
TILT = 22  # degrees: it comes from the lower right, as a right hand does


def hand(size=256):
    c = Canvas(size)
    finger = c.poly(capsule_pts((0.40, 0.60), (0.40, 0.185), 0.088, 0.082))
    palm = c.rrect(0.31, 0.50, 0.82, 0.83, 0.13)
    folded = [c.poly(capsule_pts((x, 0.60), (x, y), 0.073, 0.073)) for x, y in ((0.545, 0.475), (0.665, 0.50), (0.765, 0.545))]
    thumb = c.poly(capsule_pts((0.415, 0.705), (0.215, 0.545), 0.085, 0.075))
    cuff = c.rrect(0.345, 0.815, 0.79, 0.945, 0.05)
    c.outline(c.OR(finger, palm, thumb, cuff, *folded), OUTLINE)
    c.glossy(cuff, "#FFD84A", "#F39A0A", shade="#A85E00", gloss=0.4)
    c.outline(c.OR(finger, palm, thumb, *folded), SEP)
    c.glossy(palm, LIGHT, DARK, shade=SHADE, gloss=0)
    c.outline(thumb, SEP)
    c.glossy(thumb, LIGHT, DARK, shade=SHADE, gloss=0)
    c.paint(c.AND(c.erode(palm, 0.012), c.ellipse(0.49, 0.735, 0.13, 0.085)), "#DEE9FB")  # the thumb grows out of the palm
    for f in reversed(folded):
        c.outline(f, SEP)
        c.glossy(f, LIGHT, DARK, shade=SHADE, gloss=0)
    c.outline(finger, SEP)
    c.glossy(finger, LIGHT, DARK, shade=SHADE, gloss=0)
    img = Image.fromarray((np.clip(c.rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
    pre = np.asarray(img, np.float32)
    pre[..., :3] *= pre[..., 3:] / 255  # turned and shrunk with the colour weighted by its cover: no grey hem
    img = Image.fromarray(pre.astype(np.uint8), "RGBA").rotate(TILT, Image.BICUBIC).resize((size, size), Image.LANCZOS)
    out = np.asarray(img, np.float32)
    a = np.maximum(out[..., 3:], 1)
    out[..., :3] = np.clip(out[..., :3] * 255 / a, 0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


if __name__ == "__main__":
    im = hand()
    im.save(UI / "qte_hand.png", optimize=True)
    row = {"file": "qte_hand.png", "name": "qte_hand", "use": "The QTE's button (QteUI.luau): the hand that shows where to press"}
    jsonlock.update(str(UI / "manifest.json"), lambda man: [r for r in man if r["name"] != row["name"]] + [row], [])
    print("wrote", UI / "qte_hand.png", im.getbbox())
