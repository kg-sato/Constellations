"""portal_pictures (owner, 2026-12-26: "make the portals look cooler"): what is seen in the training portals of tools/art/hub_portal.py.
    python tools/art/portal_pictures.py [sheet.jpg]
writes assets/models/HubSoft/<Look>Swirl.png (the first look's is WorkshopSwirl.png), one a look: a sky far down the funnel, bands of gas and
stars that wind into a bright middle, and blocks that fall in, smaller and smaller. Look for look: morning sky, lagoon, night with gold,
violet nebula, sunrise in all colours. And assets/textures/vfx/vfx_portal_arms.png + vfx_portal_blocks.png, white on nothing: the arms of light
and the blocks that Flight/PenStations turns in front of it, faster. Then: tools/soft_swap.py Props <Look ...>, tools/vfx_upload.py vfx_portal_arms vfx_portal_blocks."""
import json, os, sys  # noqa: E401
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HUB, VFX = os.path.join(ROOT, "assets", "models", "HubSoft"), os.path.join(ROOT, "assets", "textures", "vfx")
N, SS = 1024, 2
TWIST = 2.3                                                         # how far everything winds on its way in
# rim, deep, body = the sky from the edge to the middle; gas = its two bands; core = the light in the middle; arms, blocks = the tints of what turns in front
LOOKS = {
    "Workshop": dict(rim=(8, 58, 190), deep=(14, 96, 236), body=(40, 160, 255), gas=((86, 208, 255), (196, 244, 255)), core=(244, 254, 255), blocks=((255, 255, 255), (120, 220, 255))),
    "WorkshopQuarter": dict(rim=(0, 62, 120), deep=(0, 118, 176), body=(0, 186, 210), gas=((40, 236, 196), (190, 255, 214)), core=(250, 255, 226), blocks=((255, 222, 84), (170, 255, 226))),
    "WorkshopHalfway": dict(rim=(20, 12, 92), deep=(42, 30, 160), body=(74, 72, 232), gas=((112, 132, 255), (255, 196, 74)), core=(255, 244, 196), blocks=((255, 206, 70), (160, 176, 255))),
    "WorkshopThreeQuarter": dict(rim=(44, 0, 96), deep=(92, 10, 170), body=(156, 40, 240), gas=((240, 72, 220), (255, 160, 236)), core=(255, 236, 255), blocks=((255, 214, 90), (255, 140, 236))),
    "WorkshopMaxed": dict(rim=(96, 0, 116), deep=(214, 24, 132), body=(255, 96, 92), gas=((255, 176, 40), (255, 240, 120)), core=(255, 255, 240), blocks=((255, 255, 255), (120, 246, 255)), rainbow=True),
}


def ease(a, b, v):
    u = np.clip((v - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def mix(a, b, u):
    return a + (np.asarray(b, float) - a) * u[..., None]


def polar(n):
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1
    r, t = np.hypot(x, y), np.arctan2(y, x)
    return r, t, t + TWIST * np.log(r + .09)


def noise(r, w, seed, turns=3, rings=5, octaves=4):
    """soft noise that winds in with everything else: `turns` lumps round, `rings` from the middle out, without a seam"""
    out, amp, all_ = np.zeros_like(r), 1.0, 0
    g = np.random.default_rng(seed)
    for _ in range(octaves):
        grid = g.uniform(0, 1, (rings + 2, turns))
        u, v = (w / np.pi / 2 % 1) * turns, np.clip(np.sqrt(r), 0, 1) * rings
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i, v - j
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        a, b = grid[j, i % turns], grid[j, (i + 1) % turns]
        c, d = grid[j + 1, i % turns], grid[j + 1, (i + 1) % turns]
        out += amp * ((a + (b - a) * fu) * (1 - fv) + (c + (d - c) * fu) * fv)
        all_, amp, turns, rings = all_ + amp, amp * .5, turns * 2, rings * 2
    return out / all_


def arms(r, w, count, off, sharp, soft, a, b, seed):
    """`count` arms of light with a sharp edge before and a soft one behind, no two alike"""
    u = (w + off) / np.pi / 2 * count
    i, s = np.floor(u).astype(int) % count, u - np.floor(u)
    g = np.random.default_rng(seed)
    long, wide = g.uniform(.82, 1.12, count)[i], g.uniform(.75, 1.2, count)[i]
    body = np.clip(1 - s / np.clip(soft * wide * (.55 + .6 * (1 - r)), .05, 1), 0, 1) ** 1.5
    return body * ease(0, sharp, s) * ease(b * long, b * long * .62, r) * ease(a * .3, a, r)


def cubes(n, seed, count, colours, size, near=.13, far=.88, faint=0.0, shades=(1.0, .80, .62)):
    """blocks on their way in: a cube each, seen from a corner, three shades, smaller toward the middle; RGBA"""
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = np.random.default_rng(seed)
    for k in range(count):
        arm, u = k % 5, (k // 5 + g.uniform(.1, .9)) / (count / 5)
        r = near + (far - near) * u ** .8
        t = 2 * np.pi * arm / 5 - TWIST * np.log(r + .09) + g.uniform(-.2, .2)
        s = size * (.16 + .84 * r) * g.uniform(.6, 1.25) * n / 2
        cx, cy = (1 + r * np.cos(t)) * n / 2, (1 + r * np.sin(t)) * n / 2
        tip = g.uniform(0, 2 * np.pi)
        hexa = [(cx + s * np.cos(tip + np.pi / 3 * q), cy + s * np.sin(tip + np.pi / 3 * q)) for q in range(6)]
        c = np.array(colours[g.integers(0, len(colours))], float)
        a = int(255 * (1 - faint * (1 - r)))
        for q, shade in zip((0, 2, 4), shades):
            face = [(cx, cy), hexa[q], hexa[q + 1], hexa[(q + 2) % 6]]
            d.polygon(face, fill=(*np.clip(c * shade + 18 * (shade == 1), 0, 255).astype(int), a))
    return im


def small(a):
    """back to its size from the bigger one it was drawn at"""
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((N, N), Image.LANCZOS)


def sky(name):
    L, n = LOOKS[name], N * SS // 2
    r, t, w = polar(n)
    seed = 11 + list(LOOKS).index(name)
    out = np.zeros((n, n, 3)) + np.array(L["rim"], float)
    out = mix(out, L["deep"], ease(1.02, .72, r))
    out = mix(out, L["body"], ease(.8, .28, r))
    a, b = noise(r, w, seed), noise(r, w + 1.7, seed + 50, 4, 4)
    if L.get("rainbow"):                                            # every arm of the sunrise its own colour
        hues = np.array([(255, 60, 130), (255, 130, 40), (255, 214, 50), (60, 220, 150), (50, 170, 255), (150, 80, 255)], float)
        u = (w / np.pi / 2 % 1) * len(hues)
        i, f = np.floor(u).astype(int) % len(hues), u - np.floor(u)
        f = ease(.32, .68, f)[..., None]
        out = mix(out, hues[i] * (1 - f) + hues[(i + 1) % len(hues)] * f, .88 * ease(1.04, .7, r))
    for level, k in ((.47, .42), (.56, .5), (.65, .5)):             # gas in clear steps, as a cartoon paints it
        out = mix(out, L["gas"][0], k * ease(level, level + .035, a) * ease(1.0, .7, r) * (.5 if L.get("rainbow") else 1))
    for level, k in ((.60, .55), (.68, .6)):
        out = mix(out, L["gas"][1], k * ease(level, level + .03, b) * ease(.92, .55, r))
    out = mix(out, np.array(L["rim"]) * .8, .5 * arms(r, w, 5, .5, .3, .8, .2, 1.04, 2))
    out = mix(out, L["gas"][1], .6 * arms(r, w, 5, .0, .10, .7, .08, 1.02, 3))
    out = mix(out, (255, 255, 255), .75 * arms(r, w, 5, .0, .07, .26, .08, .95, 4))
    out = mix(out, L["core"], .85 * ease(.36, .06, r))
    out = mix(out, (255, 255, 255), ease(.17, .05, r))
    out = mix(out, np.array(L["rim"]) * .55, .8 * ease(.80, .985, r))  # the shade under the ring: it lies deep
    im = small(out).convert("RGBA")
    g, d = np.random.default_rng(seed + 9), None
    stars = Image.new("RGBA", (N * 2, N * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(stars)
    for _ in range(90):
        q, z = g.uniform(.25, .97), g.uniform(0, 2 * np.pi)
        s = N * g.choice([.004, .006, .009, .016], p=[.4, .35, .18, .07]) * (.4 + q)
        x, y = N * (1 + q * np.cos(z)), N * (1 + q * np.sin(z))
        if s > N * .009:                                            # a big one twinkles: four points
            d.polygon([(x + e * (3.4 if i % 2 == 0 else .7) * s * np.cos(i * np.pi / 4), y + e * (3.4 if i % 2 == 0 else .7) * s * np.sin(i * np.pi / 4)) for i, e in enumerate([1] * 8)], fill=(255, 255, 255, 250))
        else:
            d.rectangle([x - s, y - s, x + s, y + s], fill=(255, 255, 255, 235))
    halo = stars.filter(ImageFilter.GaussianBlur(7))
    for layer in (halo, stars):
        im.alpha_composite(layer.resize((N, N), Image.LANCZOS))
    blocks = cubes(N * 2, seed + 30, 46, L["blocks"], .062, faint=.35)
    lit = blocks.filter(ImageFilter.GaussianBlur(10))
    lit.putalpha(lit.getchannel("A").point(lambda v: int(v * .6)))
    im.alpha_composite(lit.resize((N, N), Image.LANCZOS))
    im.alpha_composite(blocks.resize((N, N), Image.LANCZOS))
    return im.convert("RGB")


def front():
    """(arms, blocks): white with alpha, 512 px; nothing touches the edge, so that they turn without a corner showing"""
    n = 1024
    r, t, w = polar(n)
    a = np.clip(.95 * arms(r, w, 3, .4, .08, .36, .16, .97, 21) + .55 * arms(r, w, 7, 1.3, .10, .20, .34, .99, 22), 0, 1)
    rim = ease(.86, .955, r) * ease(.99, .965, r) * (.55 + .45 * np.clip(np.sin(t * 9 + 5 * noise(r, t, 5, 5, 1)), 0, 1))  # light that runs along the ring
    a = np.clip(a + .9 * rim, 0, 1) * ease(.995, .97, r)
    im = np.dstack([np.full((n, n, 3), 255.0), a * 255]).astype(np.uint8)
    b = cubes(n, 77, 25, ((255, 255, 255),), .075, .3, .87, shades=(1.0, .9, .78))
    lit = b.filter(ImageFilter.GaussianBlur(9))
    lit.putalpha(lit.getchannel("A").point(lambda v: int(v * .5)))
    lit.alpha_composite(b)
    return Image.fromarray(im, "RGBA").resize((512, 512), Image.LANCZOS), lit.resize((512, 512), Image.LANCZOS)


def tinted(im, c, k=1.0):
    q = np.asarray(im, float) * (*(np.array(c) / 255), k)
    return Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGBA")


def main():
    a, b = front()
    man = os.path.join(VFX, "manifest.json")
    rows = json.load(open(man, encoding="utf-8"))
    for name, im, what in (("vfx_portal_arms", a, "Arms of light and the light on the ring's edge, turned over a training portal; white, tinted by the look."),
                           ("vfx_portal_blocks", b, "Shaded blocks that wind into a training portal, turned over it; white, tinted by the look.")):
        ImageOps.mirror(im).save(os.path.join(VFX, name + ".png"))  # on the model the skies are seen from behind: so all wind the same way
        row = {"file": name + ".png", "name": name, "use": what}
        rows = [row if q["name"] == name else q for q in rows] if any(q["name"] == name for q in rows) else rows + [row]
    raw = open(man, "rb").read()
    text = json.dumps(rows, indent=1, ensure_ascii=False) + ("\n" if raw.endswith(b"\n") else "")
    open(man, "w", encoding="utf-8", newline="\r\n" if b"\r\n" in raw else "\n").write(text)
    sheet = Image.new("RGB", (5 * 520, 1050), (120, 220, 110))
    disc = Image.new("L", (N, N), 0)
    ImageDraw.Draw(disc).ellipse([4, 4, N - 4, N - 4], fill=255)
    for i, name in enumerate(LOOKS):
        im = sky(name)
        im.save(os.path.join(HUB, name + "Swirl.png"))
        for row, full in enumerate((im.convert("RGBA"), im.convert("RGBA"))):
            if row:
                for f, turn, c, k in ((a, 40, LOOKS[name]["gas"][1], .8), (b, 75, LOOKS[name]["blocks"][0], 1)):
                    full.alpha_composite(tinted(f.rotate(turn, Image.BICUBIC), c, k).resize((N, N), Image.LANCZOS))
            sheet.paste(full.convert("RGB").resize((500, 500), Image.LANCZOS), (i * 520 + 10, row * 520 + 10), disc.resize((500, 500)))
    if len(sys.argv) > 1:
        sheet.save(sys.argv[1], quality=90)
    print("ok", len(LOOKS), "skies")


if __name__ == "__main__":
    main()
