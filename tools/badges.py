"""The 16 achievements (Roblox badges; owner, 2027-01-01: "lets make the achievements right now for the game", then "make the badges higher
quality and follows other games' conventions"). Their list is src/shared/Config/AchievementsConfig.luau. As in hit games (Pet Simulator 99, Bubble Gum
Simulator, Blox Fruits, Arm Wrestle Simulator) a picture fills the whole circle: one large subject, a bright ground of rays, one big word.

  blender -b --factory-startup -P tools/art/badge_pets.py -- <folder> 1400 48 CloudPuppy:20:1.0:.05 SkyChick:24:.92:.05 LightningGriffin:24:1.04:.05
      MoonRabbit:22:.98:.0 RelicPlesio:28:.80:.03 SunScarab:0:1.4:-.10 CosmicLion:22:1.3:.0 BalloonPiglet:22:1.08:.02 BlazePanda:22:1.02:.05
      PrismFeathers:180:2.35:.03 FirstLightWings:180:1.85:.02                       their subjects, with room round them
  python tools/badges.py pictures <folder>        draws qa/store_pictures/badges/<Key>.png (512) and all.jpg
  python tools/badges.py list                     what stands on the site, and how many are free today (5 a day, the day begins at 0:00 UTC)
  python tools/badges.py ids                      writes the numbers of those that are on the site into the config (after making them by hand)
The site key may not make them: they are made on create.roblox.com/dashboard/creations/experiences/10782192587/badges/create, never more than `list` calls free."""
import json
import math
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "src/shared/Config/AchievementsConfig.luau"
PICS = ROOT / "qa/store_pictures/badges"
UI = ROOT / "assets/ui"
UNIVERSE = "10782192587"
ROW = re.compile(r'Key = "(\w+)", BadgeId = (\d+), Name = "([^"]+)", Desc = "([^"]+)"')


def rows():
    return [(m[1], int(m[2]), m[3], m[4]) for m in ROW.finditer(CONFIG.read_text("utf-8"))]


# ground (light, dark), subject, how large, how far down, word, its paint
GOLD, VIOLET, SKY = ((255, 214, 74), (255, 138, 20)), ((196, 120, 255), (104, 40, 226)), ((96, 220, 255), (20, 122, 246))
LOOK = {
    "Welcome": (SKY, "CloudPuppy", 1.40, -.01, "WELCOME!", "white"), "FirstRescue": (((255, 156, 206), (236, 52, 140)), "SkyChick", 1.42, -.02, "FIRST PET!", "white"),
    "Thunder": ("zone", 3, .62, -.07, "ZONE 3", "gold"), "NewWings": (((120, 240, 150), (18, 170, 96)), "PrismFeathers", 1.02, -.08, "NEW WINGS!", "white"),
    "Legendary": (GOLD, "LightningGriffin", 1.34, .05, "LEGENDARY!", "white"), "Pets50": (((126, 226, 255), (34, 96, 236)), "BalloonPiglet", 1.36, -.02, "50 PETS", "gold"),
    "Flights100": (((150, 214, 255), (52, 120, 246)), "flight", .74, -.07, "100 FLIGHTS", "gold"), "Mythic": (((255, 110, 176), (190, 16, 96)), "MoonRabbit", 1.38, .02, "MYTHIC!", "white"),
    "Zodiac": ("zone", 6, .62, -.07, "ZONE 6", "gold"), "Olympus": ("zone", 11, .62, -.07, "ZONE 11", "gold"),
    "Pets100": (((255, 190, 90), (240, 74, 30)), "BlazePanda", 1.36, -.02, "100 PETS", "gold"), "Secret": (((60, 250, 226), (4, 74, 104)), "RelicPlesio", 1.40, .03, "SECRET!", "white"),
    "AllWings": (VIOLET, "FirstLightWings", 1.02, -.07, "ALL WINGS!", "gold"), "FirstLight": ("zone", 16, .62, -.07, "ZONE 16", "gold"),
    "Boss": (((255, 132, 44), (120, 14, 22)), "SunScarab", 1.36, .0, "BOSS!", "gold"), "PetMaster": ("rainbow", "CosmicLion", 1.44, .03, "PET MASTER", "gold"),
}


def pictures(folder):
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    sys.path.insert(0, str(ROOT / "qa/store_pictures/src5"))
    import uiword
    N, INK = 1024, (14, 28, 96)
    PICS.mkdir(parents=True, exist_ok=True)
    y, x = np.mgrid[0:N, 0:N].astype("f4")
    dx, dy = (x + .5) / N - .5, (y + .5) / N - .44
    far, turn = np.hypot(dx, dy), np.arctan2(dy, dx)
    d = np.hypot((x + .5) / N - .5, (y + .5) / N - .5) * 2

    def ground(light, dark, rays=14):
        """rays round the middle, light inside and deep at the rim"""
        k = np.clip(far / .62, 0, 1)[..., None] ** 1.15
        a = np.array(light, "f4") * (1 - k) + np.array(dark, "f4") * k
        edge = np.clip(np.sin(turn * rays + .3) * 30 * (far + .02) + .5, 0, 1)[..., None]
        a = a + (255 - a) * .17 * edge * np.clip(far / .16, 0, 1)[..., None]
        a = a + (255 - a) * (.62 * np.exp(-(far / .20) ** 2))[..., None]
        return a * (1 - .30 * np.clip((d - .80) / .25, 0, 1)[..., None])

    def rainbow():
        hues = np.array([(255, 74, 92), (255, 166, 38), (255, 226, 60), (76, 220, 110), (54, 176, 255), (150, 90, 255), (255, 92, 206), (255, 74, 92)], "f4")
        q = (turn / (2 * math.pi) + .5) * 7
        i, f = np.clip(q.astype(int), 0, 6), (q % 1)[..., None]
        a = hues[i] * (1 - f) + hues[i + 1] * f
        a = a * (1 - .28 * np.clip(far / .6, 0, 1)[..., None])
        edge = np.clip(np.sin(turn * 14 + .3) * 30 * (far + .02) + .5, 0, 1)[..., None]
        a = a + (255 - a) * .16 * edge
        return a + (255 - a) * (.66 * np.exp(-(far / .22) ** 2))[..., None]

    def place(im, art, size, down, line=9):
        """the subject with the game's dark line round it and a soft shadow"""
        art = art.crop(art.getbbox()) if line else art
        k = N * size / max(art.size)
        art = art.resize((round(art.width * k), round(art.height * k)), Image.LANCZOS)
        full = Image.new("RGBA", (N, N))
        aside = 0
        if not line:                                     # a pet: its head, not its picture, stands in the middle
            m = np.asarray(art.getchannel("A").crop((0, 0, art.width, round(art.height * .52)))).astype("f4")
            aside = max(-.14, min(.14, .5 - float((m.sum(0) * np.arange(art.width)).sum() / max(1, m.sum())) / art.width)) * art.width
        full.paste(art, (round((N - art.width) / 2 + aside), round((N - art.height) / 2 + down * N)))
        al = full.getchannel("A")
        big = al
        for _ in range(5):
            big = big.filter(ImageFilter.MaxFilter(5))
        big = big.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(255, int(v * 1.6)))
        shade = ImageChops.offset(big, 0, 22).filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * .45))
        im.paste(Image.new("RGB", (N, N), INK), (0, 0), shade)
        im.paste(Image.new("RGB", (N, N), INK), (0, 0), big)
        im.paste(full, (0, 0), full)

    sheet = Image.new("RGB", (8 * 260, 2 * 300), (30, 32, 40))
    for n, (key, _, name, _) in enumerate(rows()):
        look, what, size, down, text, colour = LOOK[key]
        if look == "zone":
            sky = Image.open(UI / f"zone_sky_{what:02d}.png").convert("RGB").crop((0, 0, 1024, 440))
            k = N * 1.0 / 440
            sky = sky.resize((round(1024 * k), N), Image.LANCZOS)
            left = (sky.width - N) // 2 + (430 if what in (6, 16, 11) else 0)        # beside its own landmark, which stands large in front
            a = np.asarray(sky.crop((left, 0, left + N, N)).filter(ImageFilter.GaussianBlur(3))).astype("f4")
            edge = np.clip(np.sin(turn * 14 + .3) * 30 * (far + .02) + .5, 0, 1)[..., None]
            a = a + (255 - a) * .13 * edge
            if what == 11:                                            # its own sky is cream: marble and gold need blue behind them
                a = a * .45 + np.array((40, 128, 246), "f4") * .55
            a = a + (255 - a) * (.42 * np.exp(-(far / .24) ** 2))[..., None]
            a = a * (1 - .30 * np.clip((d - .80) / .25, 0, 1)[..., None])
            art = Image.open(UI / f"zone_{what:02d}.png").convert("RGBA")
        else:
            a = rainbow() if look == "rainbow" else ground(*look)
            art = Image.open(UI / "load_wing.png").convert("RGBA") if what == "flight" else Image.open(pathlib.Path(folder) / f"{what}.png").convert("RGBA")
            if what == "flight":                                                     # the name's two wings
                pair = Image.new("RGBA", (art.width * 2 - 60, art.height))
                pair.alpha_composite(art, (art.width - 60, 0))
                pair.alpha_composite(art.transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
                art = pair
        im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
        place(im, art, size, down, line=0 if look != "zone" and what != "flight" else 9)
        low = np.clip(((y + .5) / N - .60) / .30, 0, 1)[..., None] ** 1.3 * .55      # the foot sinks into the dark, so that the word stands out
        im = Image.fromarray((np.asarray(im) * (1 - low) + np.array(INK) * low).astype("uint8")).convert("RGBA")
        cap = 118
        o, (_, wide, _) = uiword.word(text, int(round(cap / uiword.M["cap"])), colour)
        cap = min(cap * 1.04, cap * .70 * N / wide)
        uiword.lay(im, text, N / 2, N * .775, cap, colour, 1.2)
        ring = np.clip(1 - np.abs(d - .972) / .020, 0, 1)[..., None] ** .5           # a thin bright line at the rim
        im = np.asarray(im.convert("RGB")).astype("f4")
        im = Image.fromarray((im + (np.array((255, 240, 190)) - im) * ring * .9).clip(0, 255).astype("uint8")).resize((512, 512), Image.LANCZOS)
        im.save(PICS / f"{key}.png", optimize=True)
        ball = Image.new("L", (960, 960), 0)
        ImageDraw.Draw(ball).ellipse((0, 0, 959, 959), fill=255)
        at = (n % 8 * 260 + 10, n // 8 * 300 + 10)
        sheet.paste(im.resize((240, 240), Image.LANCZOS), at, ball.resize((240, 240), Image.LANCZOS))
        ImageDraw.Draw(sheet).text((at[0] + 120, at[1] + 262), name, fill="white", anchor="mm", font_size=21)
    sheet.save(PICS / "all.jpg", quality=92)
    print("16 pictures in", PICS)


def get(url):
    return json.loads(urllib.request.urlopen(url, timeout=30).read())


def free():
    return int(get(f"https://badges.roblox.com/v1/universes/{UNIVERSE}/free-badges-quota"))


def there():
    return {b["name"]: b for b in get(f"https://badges.roblox.com/v1/universes/{UNIVERSE}/badges?limit=100&sortOrder=Asc")["data"]}


def ids():
    have, s = there(), CONFIG.read_text("utf-8")
    for key, number, name, _ in rows():
        if name in have and number != have[name]["id"]:
            s, n = re.subn(rf'(Key = "{key}", BadgeId = )\d+', rf"\g<1>{have[name]['id']}", s)
            assert n == 1
    CONFIG.write_text(s, encoding="utf-8", newline="\n")
    listed()


def listed():
    have = {b["id"]: b for b in there().values()}
    for key, number, name, text in rows():
        b = have.get(number)
        print(f"{name:16s} {number or '-':>17}", "not made yet" if not b else "ok" if (b["name"], b["description"], b["enabled"]) == (name, text, True) else f"differs on the site: {b['name']} | {b['description']} | enabled {b['enabled']}")
    print("free today:", free())


if __name__ == "__main__":
    a = sys.argv[1:]
    {"pictures": lambda: pictures(a[1]), "list": listed, "ids": ids}[a[0]]()
