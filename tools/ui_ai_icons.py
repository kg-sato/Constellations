"""AI-generated glossy 3D object icons for Constellation's HUD (replaces the hand-drawn SDF object icons).

Steps (each rerunnable):
    python tools/ui_ai_icons.py gen   [names...] [--force]   generate missing raws (or all named ones with --force)
    python tools/ui_ai_icons.py cut   [names...]             key out the chroma background, fit to 256 x 256, add shadow
    python tools/ui_ai_icons.py sheet                        contact sheet -> qa/ui_art/ai_icons_sheet.png
    python tools/ui_ai_icons.py all   [names...]             gen + cut + sheet

Raw generations are cached in assets/ui/ai_raw/<name>.png (a forced regeneration keeps the old one as
<name>.prevN.png) and every API call is logged in assets/ui/ai_raw/gen_log.json, which also enforces the budget.
The first icon (ANCHOR) is generated from text only; every other icon gets the anchor raw as a style reference so
the set shares one look. Needs OPENROUTER_API_KEY in the environment (never printed or stored).
Old icons are copied once to assets/ui/old_sdf/ before the first overwrite. Fit/shadow match assets/ui/gen_ui_art.py:
art fits |x|,|y| <= 0.86 of the half-canvas, sits 0.02 high, shadow = alpha blurred 10 px at 1024, moved 17 px down, 42 %.
"""
import base64, io, json, os, shutil, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(ROOT, "assets", "ui")
RAW = os.path.join(UI, "ai_raw")
OLD = os.path.join(UI, "old_sdf")
QA = os.path.join(ROOT, "qa", "ui_art")
LOG = os.path.join(RAW, "gen_log.json")

MODEL = "google/gemini-nano-banana-3"
BUDGET = 70
ANCHOR = "icon_shop"
GREEN, MAGENTA = (0, 255, 0), (255, 0, 255)

STYLE = (
    "Style: chunky toy-like 3D rendered game icon like the HUD icons of today's most popular Roblox simulator games "
    "(Pet Simulator 99, Steal an Egg): bulky rounded shapes, very saturated colours, soft studio lighting from the "
    "upper left, smooth glossy plastic surfaces with bright specular highlights and soft ambient occlusion, and a "
    "thick, uniform, very dark outline (a near-black shade of the object's own colour) around the whole silhouette. "
    "Slight three-quarter view from a little above. One single object, centred, filling about 80 % of the frame, "
    "nothing cut off at the edges. Simple and readable as a tiny 48-pixel icon.")
BG = ("Background: perfectly flat solid pure {name} ({hex}) filling the entire image, with no gradient, no floor, "
      "no cast shadow, no reflection, no glow, no sparkles and no vignette. No text, letters or numbers, no border, "
      "no frame, no extra objects.")
REF = ("The attached image is a STYLE REFERENCE ONLY: match its rendering, outline thickness and colour treatment, "
       "lighting, gloss and level of detail exactly so both look like the same icon set, but do not copy its object "
       "or its background colour.")

# name: (subject, chroma). Magenta keys anything green so the key never eats the object.
ICONS = {
    "icon_shop": ("a red plastic shopping basket with one big curved carry handle arching over it, a few white "
                  "highlights on the rim, empty", GREEN),
    "icon_index": ("a thick closed blue hardcover book, slightly angled, with rounded gold metal corner caps, a gold "
                   "star emblem on the front cover and cream page edges visible on the side", GREEN),
    "icon_pets": ("a chunky brown leather backpack with a front pocket, buckled straps and an orange paw-print patch "
                  "on the front pocket", GREEN),
    "icon_wings": ("a pair of fluffy white feathered angel wings spread symmetrically left and right, joined in the "
                   "middle, with shiny gold trim along their top edges", GREEN),
    "icon_gift": ("a wrapped gift box: a purple cube box with a shiny gold ribbon crossing it and a big gold bow on "
                  "top", GREEN),
    "icon_daily": ("a desk calendar: a red top band with two silver binder rings, a white page showing a simple grid "
                   "of small rounded squares, one square stamped with a big green check mark", MAGENTA),
    "icon_chest": ("a closed wooden pirate treasure chest with a rounded lid, thick gold metal bands and corners and "
                   "a gold front lock", GREEN),
    "icon_settings": ("a single grey metal cog wheel (settings gear) with chunky rounded teeth and a round hole in the "
                      "centre, seen almost front-on", GREEN),
    "icon_stardust": ("money: one big thick shiny gold coin, slightly angled, with a raised five-point star embossed "
                      "on its face, and two smaller gold star coins stacked behind it", GREEN),
    "icon_wingpower": ("a 'power up' stat icon: a single white feathered wing seen from the side, with a big bright "
                       "green upward-pointing arrow in front of its lower half", MAGENTA),
    "icon_luck": ("a green four-leaf clover with heart-shaped leaves and a short curved stem", MAGENTA),
    "icon_overdrive": ("a bold yellow lightning bolt with an orange underside", GREEN),
    "icon_potion": ("a round-bottomed potion flask filled to the top with opaque glowing bright green liquid, a brown "
                    "cork stopper and a small four-leaf clover label on the front", MAGENTA),
    "icon_speed": ("a sky-blue and white running sneaker with a small white feathered wing on its side, seen from the "
                   "side, pointing right", GREEN),
    "icon_timer": ("a stopwatch with a red case, a white face with one black hand and a few tick marks, and a "
                   "push-button crown on top", GREEN),
    "icon_egg": ("a pet egg: a smooth cream-white egg standing upright with light blue and gold five-point star "
                 "spots on its shell", GREEN),
    "icon_crown": ("a gold royal crown with five rounded points tipped with little balls, red and blue gems on the "
                   "band", GREEN),
    "icon_star": ("a chunky puffy gold five-point star with rounded points", GREEN),
}

# fit/shadow constants shared with assets/ui/gen_ui_art.py (work at 1024, downsample 4x)
N, FIT, YSHIFT = 1024, 0.86, -0.02
SH_BLUR, SH_DY, SH_A, SH_RGB = 10, 17, 0.42, (8, 10, 28)


# ---------------------------------------------------------------- generation
def _log():
    return json.load(open(LOG)) if os.path.exists(LOG) else []


def _call(content):
    body = {"model": MODEL, "modalities": ["image", "text"], "image_config": {"aspect_ratio": "1:1"},
            "messages": [{"role": "user", "content": content}]}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                                  "Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=300))
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(msg)["error"]["message"].split(" Manage it")[0]
        except (ValueError, KeyError, TypeError):
            msg = msg[:200]
        if e.code in (401, 402, 403):  # key, credit or limit problem: retrying would only burn budget entries
            raise SystemExit("OpenRouter refused (%d): %s" % (e.code, msg))
        raise RuntimeError("HTTP %d: %s" % (e.code, msg))
    imgs = d["choices"][0]["message"].get("images") or []
    if not imgs:
        raise RuntimeError("no image returned: %s" % str(d["choices"][0]["message"].get("content"))[:200])
    url = imgs[0]["image_url"]["url"]
    return Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGB")


def generate(name, log, extra=""):
    subject, key = ICONS[name]
    keyname = "green" if key == GREEN else "magenta"
    text = "Create %s. %s %s %s" % (subject, STYLE, BG.format(name=keyname, hex="#%02X%02X%02X" % key), extra)
    content = []
    if name != ANCHOR:
        buf = io.BytesIO(); Image.open(os.path.join(RAW, ANCHOR + ".png")).save(buf, "PNG")
        content.append({"type": "text", "text": REF})
        content.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," +
                                                           base64.b64encode(buf.getvalue()).decode()}})
    content.append({"type": "text", "text": text.strip()})
    if len(log) >= BUDGET:
        raise RuntimeError("budget of %d generations used up" % BUDGET)
    entry = {"name": name, "model": MODEL, "t": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": False}
    log.append(entry)
    json.dump(log, open(LOG, "w"), indent=1)
    try:
        img = _call(content)
    except SystemExit:  # refused before generating: nothing was spent
        log.remove(entry); json.dump(log, open(LOG, "w"), indent=1)
        raise
    path = os.path.join(RAW, name + ".png")
    if os.path.exists(path):  # keep earlier takes
        k = 1
        while os.path.exists(os.path.join(RAW, "%s.prev%d.png" % (name, k))):
            k += 1
        os.replace(path, os.path.join(RAW, "%s.prev%d.png" % (name, k)))
    img.save(path)
    entry["ok"] = True; entry["size"] = list(img.size)
    return name


def step_gen(names, force, extra=""):
    os.makedirs(RAW, exist_ok=True)
    log = _log()
    todo = [n for n in names if force or not os.path.exists(os.path.join(RAW, n + ".png"))]
    if ANCHOR in todo:
        print("gen", generate(ANCHOR, log, extra), flush=True); todo.remove(ANCHOR)
        json.dump(log, open(LOG, "w"), indent=1)

    def one(n):
        for _ in range(2):
            try:
                return generate(n, log, extra)
            except Exception as e:  # noqa: BLE001 - report and retry once (each try counts against the budget)
                print("  %s failed: %s" % (n, e), flush=True)
        return None
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(one, todo):
            if r:
                print("gen", r, flush=True)
    json.dump(log, open(LOG, "w"), indent=1)
    print("generations used: %d / %d" % (len(log), BUDGET))


# ---------------------------------------------------------------- background removal
def key_out(rgb, key):
    """rgb uint8 HxWx3 on a flat chroma background -> float RGBA in 0..1 with the background removed."""
    f = rgb.astype(np.float32)
    k = np.array(key, np.float32)
    dist = np.sqrt(((f - k) ** 2).sum(-1))
    # how much key colour a pixel holds: green key -> G above max(R,B); magenta key -> min(R,B) above G
    if key == GREEN:
        ex = f[..., 1] - np.maximum(f[..., 0], f[..., 2])
    else:
        ex = np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
    ex = np.clip(ex / 255.0, 0, 1)
    # 1) flood fill from the border over near-key pixels (the dark outline stops it)
    near = (dist < 140) | (ex > 0.55)
    lab, _ = ndimage.label(near)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border[border > 0])
    # 2) enclosed holes (basket handle, cog centre): strict key anywhere, only blobs big enough to be background
    hole = (dist < 90) & ~bg
    hl, hn = ndimage.label(hole)
    if hn:
        sizes = ndimage.sum(hole, hl, range(1, hn + 1))
        bg |= np.isin(hl, 1 + np.nonzero(sizes >= 40)[0])
    # 3) soft edge: in a 3 px band around the background, alpha from the key amount, then unmix the key colour
    alpha = (~bg).astype(np.float32)
    band = ndimage.binary_dilation(bg, iterations=3) & ~bg
    alpha[band] = 1 - ex[band]
    out = f / 255.0
    a = np.maximum(alpha, 1e-3)[..., None]
    out = np.where(band[..., None], np.clip((out - (1 - a) * (k / 255.0)) / a, 0, 1), out)
    # despill the band: the key channel(s) may not exceed the others
    if key == GREEN:
        out[..., 1] = np.where(band, np.minimum(out[..., 1], np.maximum(out[..., 0], out[..., 2])), out[..., 1])
    else:
        spill = np.clip(np.minimum(out[..., 0], out[..., 2]) - out[..., 1], 0, 1) * band
        out[..., 0] -= spill; out[..., 2] -= spill
    alpha[bg] = 0
    # 4) drop specks: keep components holding at least 0.5 % of the largest one
    solid = alpha > 0.5
    cl, cn = ndimage.label(solid)
    if cn > 1:
        sizes = ndimage.sum(solid, cl, range(1, cn + 1))
        keep = ndimage.binary_dilation(np.isin(cl, 1 + np.nonzero(sizes >= sizes.max() * 0.005)[0]), iterations=3)
        alpha = np.where(keep, alpha, 0)
    return np.dstack([out, alpha])


def _resize(rgba, size):
    """Premultiplied LANCZOS resize of float RGBA (no dark/key fringes from the transparent area)."""
    im = Image.fromarray((rgba * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA").convert("RGBa")
    return np.asarray(im.resize(size, Image.LANCZOS).convert("RGBA"), np.float32) / 255


def cut(name):
    rgba = key_out(np.asarray(Image.open(os.path.join(RAW, name + ".png")).convert("RGB")), ICONS[name][1])
    ys, xs = np.nonzero(rgba[..., 3] > 0.05)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = rgba.shape[:2]
    s = FIT * N / max(w, h)  # art spans at most 0.86 of the canvas width/height
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    art = _resize(rgba, (nw, nh))
    canvas = np.zeros((N, N, 4), np.float32)
    x0 = (N - nw) // 2
    y0 = int(round((N - nh) / 2 + YSHIFT * N / 2))
    canvas[y0:y0 + nh, x0:x0 + nw] = art
    # soft drop shadow under everything (same as gen_ui_art.render_icon)
    a = Image.fromarray((canvas[..., 3] * 255).astype(np.uint8))
    sh = np.roll(np.asarray(a.filter(ImageFilter.GaussianBlur(SH_BLUR)), np.float32) / 255, SH_DY, 0) * SH_A
    ca = canvas[..., 3]
    alpha = ca + sh * (1 - ca)
    rgb = canvas[..., :3] * ca[..., None] + (np.array(SH_RGB, np.float32) / 255) * (sh * (1 - ca))[..., None]
    rgb = np.where(alpha[..., None] > 1e-4, rgb / np.maximum(alpha[..., None], 1e-4), 0)
    out = _resize(np.dstack([rgb, alpha]), (256, 256))
    img = Image.fromarray((out * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")
    dst = os.path.join(UI, name + ".png")
    os.makedirs(OLD, exist_ok=True)
    if os.path.exists(dst) and not os.path.exists(os.path.join(OLD, name + ".png")):
        shutil.copy2(dst, os.path.join(OLD, name + ".png"))
    img.save(dst)
    al = np.asarray(img)[..., 3]  # self-check: art + shadow stay off the tile edges
    assert al[:3].max() == 0 and al[:, :3].max() == 0 and al[:, -3:].max() == 0, name + " touches the edge"
    return img


def step_cut(names):
    for n in names:
        if os.path.exists(os.path.join(RAW, n + ".png")):
            cut(n); print("cut", n, flush=True)
        else:
            print("skip", n, "(no raw)")


# ---------------------------------------------------------------- QA sheet
def step_sheet():
    names = [n for n in ICONS if os.path.exists(os.path.join(UI, n + ".png"))]
    ims = {n: Image.open(os.path.join(UI, n + ".png")).convert("RGBA") for n in names}
    cols, cw, ch = 6, 256 + 48 + 36, 256 + 34
    rows = (len(names) + cols - 1) // cols
    bgs = [(26, 26, 46), (95, 211, 95), (255, 255, 255)]
    sheet = Image.new("RGBA", (cols * cw + 20, len(bgs) * (rows * ch + 20)), (60, 60, 60, 255))
    d = ImageDraw.Draw(sheet)
    for bi, bg in enumerate(bgs):
        oy = bi * (rows * ch + 20)
        sheet.paste(Image.new("RGBA", (cols * cw + 20, rows * ch + 10), bg + (255,)), (0, oy))
        for i, n in enumerate(names):
            x, y = 10 + (i % cols) * cw, oy + 8 + (i // cols) * ch
            sheet.alpha_composite(ims[n], (x, y))
            sheet.alpha_composite(ims[n].resize((48, 48), Image.LANCZOS), (x + 262, y + 104))
            d.text((x + 4, y + 258), n, fill=(128, 128, 128, 255))
    os.makedirs(QA, exist_ok=True)
    p = os.path.join(QA, "ai_icons_sheet.png")
    sheet.convert("RGB").save(p)
    print("sheet", p)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    step = args[0] if args else "all"
    names = args[1:] or list(ICONS)
    bad = [n for n in names if n not in ICONS]
    assert not bad, "unknown icons: %s" % bad
    if step in ("gen", "all"):
        step_gen(names, force)
    if step in ("cut", "all"):
        step_cut(names)
    if step in ("sheet", "all", "cut"):
        step_sheet()
