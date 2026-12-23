"""The painted parts of the Daily Rewards and Playtime Gifts windows (owner, 2026-12-21: the bottom of Daily "should have
the same level of effort" as its sky; the gifts' colours are "too weak" and the ready section "too generic").
Sources: Figma AI raws of our own prompts in assets/ui/figma_raw/rewards5, and the chest, gift and wings icons (1024 raws).

    python tools/art/ui_rewards_art.py            every picture into assets/ui, and their manifest rows
    python tools/art/ui_rewards_art.py chests     only that step, to look at it (terrace, altars, chests, days, path, gift,
                                                  bow, burst, beam, bits)

    rew_terrace_l / _r   the marble terrace under Daily's sky, in two halves so it stays sharp; its top fades into the sky
    rew_altar_wood / _silver / _gold     the carved altars the chests stand on; name, amount and button go on their panels
    rew_days             the skies behind the day tiles, 2 x 2: morning wind, violet dusk, pink sunset, the golden sun
    rew_path             the stream of wind that leads from day to day: gold as far as the player has come, under it pale for
                         the days to come. DailyScreen cuts it into short pieces along a curve; it repeats every 256 px. In
                         the third row (264 x 128) the feather that rides it, its quill to the left
    rew_chest_<tier>, rew_lid_<tier>     each chest cut along its lid: the body with light inside, and the lid to lift off it
    rew_gift, rew_gift_lid, rew_gift_wing     the hero gift in pieces: the open box with light inside, its lid, one wing
    rew_gift_bow, rew_gift_top     that lid cut in two for the reward pop, where the bow flies off by itself: the bow, and the lid
                         with the ribbon's cross where the bow sat; both in the lid's frame
    rew_burst, rew_beam  the gold sunburst behind what is ready, and the light rising out of an open lid
    rew_bill, rew_coin   what flies out of a claim"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
UI = ROOT / "assets/ui"
SRC = UI / "figma_raw/rewards5"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/art")]
import jsonlock  # noqa: E402
import ui_figma_icons as F  # noqa: E402

USES = {}  # name -> what the manifest says about it


def out(name, im, use):
    im.save(UI / (name + ".png"))
    USES[name] = use
    print(name, im.size)


def ease(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgba(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def halves(name, im, use):
    """two pictures that share 16 columns at the middle: laid side by side with that overlap they show no seam. Where the
    picture is see-through both would show there, so the left half fades out across them and the right one makes up the rest"""
    w, lap = im.width, 8
    left, right = im.crop((0, 0, w // 2 + lap, im.height)), im.crop((w // 2 - lap, 0, w, im.height))
    if im.mode == "RGBA":
        l, r = np.asarray(left, np.float32) / 255, np.asarray(right, np.float32) / 255
        u = (np.arange(2 * lap, dtype=np.float32) + .5) / (2 * lap)
        full = r[:, :2 * lap, 3].copy()
        l[:, -2 * lap:, 3] = full * (1 - u)
        r[:, :2 * lap, 3] = 1 - (1 - full) / np.maximum(1 - full * (1 - u), 1e-4)
        left, right = rgba(l), rgba(r)
    out(name + "_l", left, use + " (left half)")
    out(name + "_r", right, use + " (right half)")


# ------------------------------------------------------------------------------------------------------------- Daily
def terrace():
    a = np.asarray(Image.open(SRC / "terrace_gen1.png").convert("RGB"), np.float32) / 255
    h, w = a.shape[:2]
    # the tall columns would stand behind day 1 and day 7: each side is filled with its neighbour, mirrored, up to the
    # flower knot the garland hangs from there
    left, right = 121, 1463
    a[:, :left] = a[:, left:2 * left][:, ::-1]
    a[:, right:] = a[:, 2 * right - w:right][:, ::-1]
    # the mirroring leaves a sliver of a baluster under each knot: the whole one under the flower knot next to it goes there
    leaf = lambda q: grow(ndimage.binary_opening(q[..., 1] > np.maximum(q[..., 0], q[..., 2]) + .03, iterations=2).astype(np.float32), 2)
    for frm, to in ((340, left), (1245, right)):
        src, dst = a[262:381, frm - 26:frm + 26].copy(), a[262:381, to - 26:to + 26]
        side = 1 - np.abs(np.arange(52) - 25.5)[None, :] / 26
        m = np.clip(side * 5, 0, 1) * (1 - np.maximum(leaf(src), leaf(dst)))
        dst += (src - dst) * ndimage.gaussian_filter(m, .7)[..., None]
    a[370:398, 1492:1526] = a[370:398, 1547:1581]  # and the mirror image of the feather at the wall's foot
    # clouds that lap over the floor's two corners were cut by the mirroring: they are laid on in the game instead
    ys = np.arange(h, dtype=np.float32)[:, None]
    # behind the balustrade the painting's sky is navy; Daily's clouds are light there
    lum = a @ np.array((.3, .59, .11), np.float32)
    navy = ease(a[..., 2] - a[..., 0], .42, .75) * ease(1 - lum, .4, .68) * ease(262 - ys, 0, 12)
    light = np.array((.66, .87, 1), np.float32)
    a += (light - a) * navy[..., None]
    # the wall and the clouds seen through it lie in blue shade, so marble, chests and gold light stand out before them
    # (the floor keeps its sun)
    shade = 1 - ease(ys, 392, 430)
    through = ease(a[..., 2] - a[..., 0], .10, .24) * shade  # sky and clouds between the balusters, not the marble
    a *= 1 - shade[..., None] * np.array((.13, .08, .01), np.float32)
    a *= 1 - through[..., None] * np.array((.42, .21, .02), np.float32)
    top, foot = 150, 600
    alpha = ease(ys, 158, 246) * np.ones((h, w), np.float32)
    im = rgba(np.dstack([a, alpha])).crop((0, top, w, foot))
    halves("rew_terrace", im, "Daily: marble terrace on the clouds, its top fades into the sky")


def weave(a):
    """winged suns woven into the altar's plain panel, a little lighter than its cloth (a = the altar, 0..1)"""
    h, w = a.shape[:2]
    big = Image.new("L", (90 * 4, 62 * 4), 0)
    pen = ImageDraw.Draw(big)
    for i in range(5):  # one wing: five blades fanned out from the sun, the top one longest; the other wing is its mirror
        turn, n = np.radians(34 - 17 * i), 34 - 4.5 * i
        t = np.linspace(0, 1, 24)
        wide = 3.6 * np.sqrt(np.clip(t * 1.5, 0, 1)) * np.sqrt(np.clip((1 - t) / .22, 0, 1))
        along = 11 + n * t
        side = np.r_[wide, -wide[::-1]]
        along = np.r_[along, along[::-1]]
        pen.polygon([(4 * (45 + x * np.cos(turn) - y * np.sin(turn)), 4 * (34 - x * np.sin(turn) - y * np.cos(turn))) for x, y in zip(along, side)], fill=255)
    big = np.asarray(big.resize((90, 62), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[:62, :90]
    mark = np.maximum(np.maximum(big, big[:, ::-1]), 1 - ease(np.hypot(xx - 44.5, yy - 33.5), 6.5, 8))
    cloth = np.zeros((h + 62, w + 180), np.float32)
    for row in range(-1, cloth.shape[0] // 44):  # every second row half a step on
        for col in range(cloth.shape[1] // 116):
            y, x = row * 44 + 40, col * 116 + 58 * (row % 2)
            if 0 <= y <= cloth.shape[0] - 62 and x + 90 <= cloth.shape[1]:
                cloth[y:y + 62, x:x + 90] = np.maximum(cloth[y:y + 62, x:x + 90], mark)
    cloth = cloth[:h, 45:45 + w]
    # the panel: centre .5225, .76 x .575 of the altar, as DailyScreen lays the words on it
    y, x = np.abs(np.arange(h) / h - .5225)[:, None], np.abs(np.arange(w) / w - .5)[None, :]
    panel = (1 - ease(y, .262, .285)) * (1 - ease(x, .372, .379))
    glow = 1 - ease(x, .02, .38)  # the cloth catches light in its middle
    a[..., :3] = a[..., :3] * (1 + panel * (.2 * cloth + .2 * glow - .1))[..., None] + (panel * cloth * .045)[..., None]


def altars():
    sheet = Image.open(SRC / "altars_gen2.png").convert("RGBA")
    for name, y0, y1 in (("wood", 40, 312), ("silver", 362, 655), ("gold", 680, 970)):
        a = np.asarray(sheet.crop((0, y0, 1024, y1)), np.float32) / 255
        a[..., 3] = ease(a[..., 3], .25, .8)  # the sheet's faint rim of haze goes
        lab, n = ndimage.label(a[..., 3] > .1)
        big = 1 + np.argmax(ndimage.sum(a[..., 3], lab, range(1, n + 1)))
        a[..., 3] *= ndimage.binary_dilation(lab == big, iterations=1)
        im = rgba(a)
        im = im.crop(im.getbbox())
        im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
        a = np.asarray(im, np.float32) / 255
        weave(a)
        im = rgba(a)
        out("rew_altar_" + name, im, "Daily: the %s chest's carved altar" % name)


# the line between lid and body, left to right, on the 1024 raws; `keep` = the part over it that stays on the body
# (the silver chest's left wing and shield, the gold one's wings and star), `inside` = the light's two colours
CHESTS = {
    "wood": ("icon_chest", [(0, 330), (78, 346), (88, 381), (120, 397), (150, 418), (200, 447), (250, 476), (283, 495), (305, 489), (330, 498), (350, 514),
        (366, 518), (400, 512), (466, 499), (522, 491), (548, 501), (600, 489), (650, 478), (700, 469), (742, 458), (800, 440), (826, 437),
        (850, 432), (900, 415), (912, 398), (915, 372), (1024, 350)], []),
    "silver": ("icon_chest_silver", [(0, 440), (243, 447), (280, 468), (320, 492), (350, 510), (375, 519), (400, 521), (420, 527), (470, 520),
        (506, 515), (520, 512), (690, 474), (720, 471), (735, 475), (800, 460), (814, 452), (1024, 440)],
        [[(0, 200), (100, 200), (206, 326), (226, 372), (238, 420), (240, 470), (215, 530), (200, 620), (0, 620)],
         [(514, 516), (516, 482), (534, 461), (600, 447), (660, 436), (679, 443), (697, 466), (699, 520)],
         [(814, 455), (814, 300), (830, 100), (1024, 100), (1024, 640), (800, 640)]]),
    "gold": ("icon_chest_gold", [(0, 500), (243, 503), (250, 520), (272, 528), (300, 534), (328, 537), (345, 545), (515, 566), (540, 568), (580, 573),
        (605, 575), (640, 577), (660, 574), (680, 565), (720, 545), (770, 515), (786, 503), (1024, 500)],
        [[(345, 545), (346, 491), (388, 501), (412, 480), (434, 447), (450, 460), (468, 500), (500, 500), (516, 503), (513, 560), (520, 580), (345, 580)],
         [(0, 60), (330, 60), (318, 312), (290, 345), (268, 392), (250, 450), (243, 500), (240, 520), (0, 520)],
         [(786, 503), (784, 430), (772, 360), (750, 316), (750, 60), (1024, 60), (1024, 520), (786, 520)]]),
}


def region(size, *polys):
    k = 2
    m = Image.new("L", (size[0] * k, size[1] * k))
    for p in polys:
        ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in p], fill=255)
    return np.asarray(m.resize(size, Image.LANCZOS), np.float32) / 255


def disc(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r + 1


def grow(m, r):
    return ndimage.grey_dilation(m, footprint=disc(r))


def shrink(m, r):
    return ndimage.grey_erosion(m, footprint=disc(r))


def lit(shape, line, reach):
    """the light inside: white at the body's edge, gold higher up"""
    h, w = shape
    edge = np.interp(np.arange(w), [p[0] for p in line], [p[1] for p in line])
    d = np.clip((edge[None, :] - np.arange(h)[:, None]) / reach, 0, 1)[..., None]
    c0, c1, c2 = (np.array(c, np.float32) / 255 for c in ((255, 255, 236), (255, 232, 104), (255, 164, 20)))
    return np.where(d < .45, c0 + (c1 - c0) * d / .45, c1 + (c2 - c1) * (d - .45) / .55)


def split(a, line, keep, reach):
    """a = the whole picture -> its body with light where the lid was, and the lid; laid on each other they are the picture"""
    h, w = a.shape[:2]
    size = (w, h)
    m = region(size, line + [(w, 0), (0, 0)]) * a[..., 3]
    if keep:
        m = m * (1 - region(size, *keep))
    m = grow(shrink(m, 8), 8) * m  # slivers of a wing or an outline the cut line grazed stay with the body
    lab, n = ndimage.label(m > .5)
    m = m * grow((lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1)))).astype(np.float32), 2)
    edge = 9  # px of the black line a cut gets
    rim = np.clip(grow(m, 3) - shrink(m, edge - 3), 0, 1)[..., None]
    lid = np.dstack([a[..., :3] * (1 - rim), np.maximum(m, grow(m, 3)) * grow(a[..., 3], 1)])
    inner = shrink(m, edge)[..., None]  # what the closed lid covers for certain
    under = np.clip(m[..., None] - inner, 0, 1)
    body = (a[..., :3] * (1 - inner) + lit((h, w), line, reach) * inner) * (1 - under)
    return np.dstack([body, a[..., 3]]), lid


def chests():
    for tier, (raw, line, keep) in CHESTS.items():
        body, lid = split(F.load(raw), line, keep, 150)
        box = rgba(body).getbbox()  # one frame for both pieces, so they are laid on each other at the same place and size
        s = 512 / max(box[2] - box[0], box[3] - box[1])
        for name, im in (("rew_chest_" + tier, body), ("rew_lid_" + tier, lid)):
            im = rgba(im).crop(box)
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            out(name, im, "Daily: the %s chest's %s" % (tier, "lid" if "lid" in name else "body, light inside"))


def days():
    """each cell is seen through a window that slides over it, with the cash on its middle: what counts is its rim and foot"""
    wind = Image.open(SRC / "tiles_gen1.png").convert("RGB").crop((518, 518, 1018, 1018))
    sky = Image.open(SRC / "dusk_gen1.png").convert("RGB")
    cells = [wind, sky.crop((1124, 92, 1584, 552)), sky.crop((560, 40, 1020, 500)), sky.crop((130, 20, 590, 480))]
    sheet = Image.new("RGB", (1024, 1024))
    # the deep colour the words stand on at the foot of each, and how far the painting is pulled to its day's colour
    for i, (im, deep, pull, to) in enumerate(zip(cells, ("#0A2F9A", "#3A1391", "#8A1470", "#C25A00"), (0, .3, .35, .8), (None, "#8F45E8", "#F0489F", "#FFB51E"))):
        a = np.asarray(im.resize((512, 512), Image.LANCZOS), np.float32) / 255
        if to:  # its light and dark, painted again in the day's colour from deep to nearly white
            c, d = (np.array([int(x[k:k + 2], 16) for k in (1, 3, 5)], np.float32) / 255 for x in (to, deep))
            v = (a @ np.array((.35, .5, .15), np.float32))[..., None]
            ramp = np.where(v < .5, d + (c - d) * ease(v, 0, .5), c + (np.array((1, .98, .86), np.float32) - c) * ease(v, .5, 1))
            a += (ramp - a) * pull
        a = np.clip((a - .5) * 1.12 + .54, 0, 1)
        d = np.array([int(deep[k:k + 2], 16) for k in (1, 3, 5)], np.float32) / 255
        a += (d - a) * (.62 * ease(np.arange(512, dtype=np.float32) / 512, .52, .95))[:, None, None]
        sheet.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), (i % 2 * 512, i // 2 * 512))
    out("rew_days", sheet, "Daily: the skies behind the day tiles, 2 x 2 cells of 512 px: days 1-2, 3-4, 5-6 and 7")


# ------------------------------------------------------------------------------------------------------------- Gifts
def path():
    k, size, loop = 4, 128, 256
    y, x = np.mgrid[0:size * k, 0:loop * k].astype(np.float32)
    x, y = (x + .5) / k, (y + .5) / k - size / 2
    a = 2 * np.pi * x / loop
    top, low = 46 + 3.5 * np.sin(a + .3), 46 + 3.5 * np.sin(a + 3.2)  # its edges breathe a little
    v = np.where(y < 0, y / top, y / low)  # -1 the upper edge .. 1 the lower
    m = np.abs(v) < 1
    band = (v + .16 - .34 * np.sin(a)) / (.26 * (.75 + .45 * np.sin(a - 1.1)))  # one broad light that winds through it
    light, fold = 1 - ease(np.abs(band), .55, 1.05), np.exp(-((band - 1.25) / .42) ** 2)
    line = np.clip(8.5 - ndimage.distance_transform_edt(~np.hstack([m, m, m]))[:, loop * k:2 * loop * k] / k, 0, 1)
    body = ndimage.gaussian_filter(m.astype(np.float32), .4 * k, mode=("constant", "wrap"))[..., None]
    rows = []
    for stops, shade, shine, ink in ((((255, 246, 150), (255, 222, 66), (255, 184, 22), (246, 152, 8)), (228, 122, 0), (255, 255, 225), (120, 52, 0)),
                                     (((255, 255, 255), (238, 248, 255), (206, 229, 255), (178, 212, 252)), (140, 186, 244), (255, 255, 255), (58, 112, 206))):
        c = np.dstack([np.interp(v, (-1, -.3, .44, 1), [s[i] / 255 for s in stops]) for i in range(3)])
        c += (np.array(shade) / 255 - c) * (fold * .55)[..., None]
        c += (np.array(shine) / 255 - c) * (light * .85)[..., None]
        c = np.array(ink) / 255 * (1 - body) + c * body
        # down to half size (drawn 15 to 40 px high in the game, and Roblox shrinks a picture with no smoothing), colour
        # and cover apart, so that clear pixels keep the edge's colour
        p = np.dstack([c, np.maximum(line, body[..., 0])])
        p[..., :3] *= p[..., 3:]
        p = p.reshape(size // 2, 2 * k, loop // 2, 2 * k, 4).mean((1, 3))
        near = ndimage.distance_transform_edt(p[..., 3] < .02, return_distances=False, return_indices=True)
        p[..., :3] = (p[..., :3] / np.maximum(p[..., 3:], 1e-4))[tuple(near)]
        rows.append(np.hstack([p, p]))
    import wing_tree  # its feather's shape: v is the way off the shaft in units, lead and trail how far the vane reaches there
    m, along, v, lead, trail = wing_tree.blade({"L": 4.8, "W": 1.5, "bend": .10, "cuts": [(.40, .6), (.60, .6), (.78, .4)]})
    big = m.shape[0] / size
    side = np.where(v < 0, v / np.maximum(lead, 1e-3), v / np.maximum(trail, 1e-3))
    c = np.dstack([np.interp(side, (-1, .1, 1), s) for s in ((1, 1, .70), (1, .98, .86), (1, 1, 1))])
    c += (np.array((.36, .60, .94)) - c) * (np.exp(-(v / .06) ** 2) * (1 - ease(along, .72, .92)) * .85)[..., None]
    line = np.clip(8.5 - ndimage.distance_transform_edt(~m) / big, 0, 1)
    body = ndimage.gaussian_filter(m.astype(np.float32), .1 * big)[..., None]
    c = np.array((16, 26, 92)) / 255 * (1 - body) + c * body
    f = rgba(np.dstack([c, np.maximum(line, body[..., 0])])).convert("RGBa").resize((132, size // 2), Image.BOX).convert("RGBA")
    third = np.zeros((size // 2, loop, 4))
    third[:, :132] = np.asarray(f, np.float32) / 255
    out("rew_path", rgba(np.vstack([*rows, third])), "Daily: the stream of wind from day to day, gold and pale, cut along a curve, and the feather that rides it")


def gift():
    a = F.load("icon_gift")
    h, w = a.shape[:2]
    _, lid = split(a, GIFT, [], 150)
    below = region((w, h), [(x, y + 7) for x, y in GIFT] + [(w, h), (0, h)])[..., None]
    up = 46  # px of the box's sides the lid hides
    box = np.zeros_like(a)
    # the opening, seen from above: its light, then the sides carried up to its front edge, then the box as it was
    front = [(170, 511 - up), (285, 550 - up), (410, 590 - up), (530, 626 - up), (556, 633 - up), (580, 628 - up), (664, 594 - up), (775, 548 - up), (858, 511 - up)]
    hole = region((w, h), front + [(474, 352)])
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xs - 514) / 330) ** 2 + ((ys - 480) / 125) ** 2)[..., None]
    c0, c1, c2 = (np.array(c, np.float32) / 255 for c in ((255, 255, 240), (255, 226, 90), (255, 140, 20)))
    light = np.where(d < .6, c0 + (c1 - c0) * np.clip(d / .6, 0, 1), c1 + (c2 - c1) * np.clip((d - .6) / .5, 0, 1))
    ring = grow(hole, 9)[..., None]
    box[..., :3] = light * hole[..., None]
    box[..., 3:] = ring
    # (only what lies under the opening's front edge: past its two ends the copy would stand up as horns)
    side = np.roll(a * below, -up, 0) * region((w, h), [(150, front[0][1] + 2)] + front + [(878, front[-1][1] + 2), (878, h), (150, h)])[..., None]
    box = box * (1 - side[..., 3:]) + side * side[..., 3:]
    old = a[..., 3:] * below
    box = np.dstack([box[..., :3] * (1 - old) + a[..., :3] * old, np.maximum(box[..., 3:], old)])
    line = Image.new("L", (w, h))
    ImageDraw.Draw(line).line(front, fill=255, width=13, joint="curve")
    line = np.asarray(line.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255
    box = np.dstack([box[..., :3] * (1 - line), np.maximum(box[..., 3:], line)])
    both = rgba(np.maximum(box, lid)).getbbox()
    s = 512 / (both[3] - both[1])
    for name, im, use in (("rew_gift", box, "Gifts: the hero gift's open box, light inside"), ("rew_gift_lid", lid, "Gifts: the hero gift's lid, same frame as its box")):
        im = rgba(im).crop(both)
        out(name, im.resize((round(im.width * s), 512), Image.LANCZOS), use)
    wings = F.load("icon_wings")
    m = region((w, h), [(513, 0), (w, 0), (w, h), (513, h)]) * wings[..., 3]
    rim = np.clip(m - shrink(m, 6), 0, 1)[..., None] * (np.arange(w)[None, :, None] < 530)
    wing = rgba(np.dstack([wings[..., :3] * (1 - rim), m]))
    wing = wing.crop(wing.getbbox())
    out("rew_gift_wing", wing.resize((round(wing.width * 420 / wing.height), 420), Image.LANCZOS), "Gifts: one wing, its root at the left edge; mirrored for the other side")


def bow():
    a = np.asarray(Image.open(UI / "rew_gift_lid.png").convert("RGBA"), np.float32) / 255
    h, w = a.shape[:2]
    # the bow = the gold inside its own black line: two loops, the knot, two tails
    gold = (a[..., 0] > .55) & (a[..., 2] < .55) & (a[..., 1] > .28) | (a[..., :3].min(-1) > .55)
    lab, _ = ndimage.label(gold & (a[..., 3] > .5))
    m = np.isin(lab, [lab[y, x] for x, y in ((130, 60), (350, 60), (235, 120), (130, 185), (330, 180))])
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, disc(7)))
    far = ndimage.distance_transform_edt(~m)
    line = np.clip(9.5 - far, 0, 1)  # the same black line all round
    out("rew_gift_bow", rgba(np.dstack([a[..., :3] * np.clip(1.5 - far, 0, 1)[..., None], line])), "Reward pop: the bow of rew_gift_lid by itself, same frame")

    # the lid under it. Its front edges: under them its sides, where every column is carried up from under the bow's shadow
    ys, xs = np.mgrid[0:h, 0:w]
    edge = np.where(xs < 253, 165 + .33 * (xs - 14), 243 - .415 * (xs - 253))
    lid = a.copy()
    for x0, x1, y in ((46, 98, 236), (98, 169, 250), (311, 379, 262), (379, 408, 232)):
        for x in range(x0, x1):
            k = min(1, (x - 45) / 18, (408 - x) / 18)  # the light on the edge fades out where the bow cut it
            top = int(edge[0, x]) - 5
            lid[top:y, x] += (a[y, x] - lid[top:y, x]) * k
    # over them its top, seen in the sides' own slant: violet, the ribbon's two bands across each other, the black line behind it
    B = (210, 87)
    face = region((w, h), [(15, 164), B, (440, 165), (253, 243)])
    k = 4
    top, rim = Image.new("RGB", (w * k, h * k), (184, 40, 252)), Image.new("L", (w * k, h * k))
    d = ImageDraw.Draw(top)
    for p in ([(98, 193), (290, 116), (350, 137), (168, 213)], [(313, 219), (72, 138), (134, 114), (376, 193)]):  # each along two edges of the lid
        d.polygon([(x * k, y * k) for x, y in p], fill=(255, 230, 6))
        for q in (p[:2], p[2:]):
            d.line([(x * k, y * k) for x, y in q], fill=(0, 0, 0), width=5 * k)
    ImageDraw.Draw(rim).line([(x * k, y * k) for x, y in ((30, 158), B, (424, 159))], fill=255, width=21 * k, joint="curve")
    top, rim = (np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255 for im in (top, rim))
    top *= (1.04 - .14 * ease(243 - ys, 20, 160))[..., None]  # it darkens a little to the back
    side = (ys >= edge - 4)[..., None]
    old = a[..., 3] * ((xs < 48) | (xs > 406) | side[..., 0])  # what stays of the picture: the sides, and the two corners beside the bow
    rgb = np.where(side, lid[..., :3], lid[..., :3] * old[..., None] * (1 - face[..., None]) + np.clip(top, 0, 1) * face[..., None])
    out("rew_gift_top", rgba(np.dstack([rgb, np.maximum(np.maximum(old, rim), face)])), "Reward pop: rew_gift_lid without its bow, same frame")


def polar(n, k=3):
    ys, xs = (np.mgrid[0:n * k, 0:n * k].astype(np.float32) + .5) / (n * k) * 2 - 1
    return np.sqrt(xs * xs + ys * ys), np.arctan2(ys, xs)


def small(a, k=3):
    n = a.shape[0] // k
    return a.reshape(n, k, n, k, -1).mean((1, 3))


def burst():
    # light on a bright sky needs a colour of its own: a gold sun, its curved rays running out to points: long amber ones,
    # short bright ones between them, over a soft halo
    n, rays = 512, 11
    r, t = polar(n, 4)
    px = 2 / n  # one px of the picture, in the units of r
    turn = 2 * np.pi / rays

    def points(shift, bend, tip, wide):
        off = np.abs((t + bend * r + shift) % turn - turn / 2) * r  # how far from the ray's middle line
        half = np.where(r < tip, wide * np.clip(1 - r / tip, 0, 1) ** .8 * np.minimum(1, r / .3), -px)
        return 1 - ease(off - half, -px, px)

    long, short = points(0, .95, .985, .125), points(turn / 2, .95, .74, .10)
    heart = 1 - ease(r, .10, .42)
    halo = (1 - ease(r, .20, .98)) ** 1.3 * .55
    light = np.stack([np.interp(r, [.2, .6, 1], c) for c in ((255, 255, 255), (222, 192, 158), (70, 32, 4))], -1)
    bright = np.stack([np.interp(r, [.2, .75], c) for c in ((255, 255), (246, 226), (140, 62))], -1)
    white = np.array((255, 254, 232), np.float32)
    rgb, v = np.broadcast_to(np.array((255, 214, 70), np.float32), light.shape), halo
    for color, mask in ((light, long * (1 - .3 * ease(r, .6, 1))), (bright, short), (np.array((255, 238, 128), np.float32), 1 - ease(r, .28, .46)), (white, heart)):
        over = v + mask - v * mask
        rgb = (rgb * (v * (1 - mask))[..., None] + color * mask[..., None]) / np.maximum(over, 1e-4)[..., None]
        v = over
    a = small(np.dstack([rgb / 255 * v[..., None], v]).astype(np.float32), 4)
    a[..., :3] /= np.maximum(a[..., 3:], 1e-4)
    out("rew_burst", rgba(a), "Daily and Gifts: the gold sunburst behind whatever is ready")


def beam():
    # the light out of an open lid: a cone that widens as it rises, with soft streaks in it
    h, w, k = 512, 384, 2
    ys, xs = (np.mgrid[0:h * k, 0:w * k].astype(np.float32) + .5) / k
    up, u = 1 - ys / h, (xs / w - .5) * 2
    half = .42 + .56 * up
    d = u / half
    streak = .80 + .20 * np.sin(d * 9 + .8) * np.sin(d * 4.3 + 2)
    v = (1 - ease(np.abs(d), .55, 1)) * streak * (1 - ease(up, .25, 1)) * ease(up, 0, .04)
    low, top = np.array((255, 255, 226), np.float32) / 255, np.array((255, 220, 84), np.float32) / 255
    rgb = low + (top - low) * ease(up, .05, .6)[..., None]
    a = np.dstack([rgb, v]).reshape(h, k, w, k, 4).mean((1, 3))
    out("rew_beam", rgba(a), "Daily: the light rising out of a ready chest")


def bits():
    # what flies out of a claim: the front bill of the bill fan and the front coin of the cash pile
    a = F.load("icon_cash_fan")
    bill = [(289, 129), (302, 125), (414, 184), (426, 196), (424, 212), (311, 418), (297, 427), (283, 423), (181, 368), (174, 354), (178, 341), (279, 141)]
    b = F.load("icon_cash_pile")
    t = np.linspace(0, 2 * np.pi, 90)
    x, y, turn = 151 * np.cos(t), 173 * np.sin(t), np.radians(18)
    coin = list(zip(434 + x * np.cos(turn) - y * np.sin(turn), 749 + x * np.sin(turn) + y * np.cos(turn)))
    for name, src, poly in (("rew_bill", a, bill), ("rew_coin", b, coin)):
        im = rgba(np.dstack([src[..., :3], src[..., 3] * region((src.shape[1], src.shape[0]), poly)]))
        im = im.crop(im.getbbox())
        im.thumbnail((160, 160), Image.LANCZOS)
        out(name, im, "Daily and Gifts: a %s that flies out of a claim" % name[4:])


STEPS = [terrace, altars, chests, days, path, gift, bow, burst, beam, bits]

if __name__ == "__main__":
    want = sys.argv[1:]
    for step in STEPS:
        if not want or step.__name__ in want:
            step()

    def rows(m):
        for name, use in USES.items():
            row = next((r for r in m if r["name"] == name), None)
            if not row:
                row = {"file": name + ".png", "name": name}
                m.append(row)
            row["use"] = use
        return m
    if not want:
        jsonlock.update(str(UI / "manifest.json"), rows, [])
