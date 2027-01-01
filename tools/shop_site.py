"""The shop's passes and products on the Roblox site: pictures, creating, checking. Names, texts and prices come from ShopConfig.luau.

  python tools/shop_site.py pictures          draws qa/store_pictures/passes/<Key>.png (512, all that matters inside the circle)
  python tools/shop_site.py list              what stands on the site, against ShopConfig; exit code 1 when something differs
  python tools/shop_site.py put <Key>|all     brings these to the site, for sale: creates one that is not there by name, else changes
                                              it to what ShopConfig says (with the word `picture` its picture too); writes its number behind Id =
Needs ROBLOX_API_KEY (read and write for passes and products); it is never printed. Things made on the site cannot be deleted."""
import io, json, os, pathlib, re, sys, time, urllib.error, urllib.request, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "src/shared/Config/ShopConfig.luau"
PICS = ROOT / "qa/store_pictures/passes"
UNIVERSE = "10782192587"
SITE = {  # kind: address, the list's name, the number's name, the picture's name
    "Passes": (f"https://apis.roblox.com/game-passes/v1/universes/{UNIVERSE}/game-passes", "gamePasses", "gamePassId", "iconAssetId"),
    "Products": (f"https://apis.roblox.com/developer-products/v2/universes/{UNIVERSE}/developer-products", "developerProducts", "productId", "iconImageAssetId"),
}
LINE = re.compile(r'\{ Key = "(\w+)", Id = (\d+), On = (\w+), Name = "([^"]+)", PriceRobux = (\d+), Desc = "([^"]+)", RandomLuck = (\w+) \}')
FACE = re.compile(r'^\t(\w+) = \{ Face = \{ hex\("(#\w+)"\), hex\("(#\w+)"\) \}, Icon = "(\w+)"', re.M)
UI = ROOT / "assets/ui"
OWN = {  # not on a card of the Shop's page, or a better picture than the card's icon
    "ReleaseBundle": ("#79D3FF", "#4637EC", ROOT / "qa/tmp/c6/tips/AngelCapybara.png"),
    "DoubleBundle": ("#86F28C", "#1C74EE", UI / "icon_cash.png", UI / "icon_luck.png"),
    "WinterEgg1": ("#BFF1FF", "#2F7BEA", UI / "icon_eggs_1.png"),
    "WinterEgg3": ("#BFF1FF", "#2F7BEA", UI / "icon_eggs_3.png"),
    "WinterEgg10": ("#BFF1FF", "#2F7BEA", UI / "icon_eggs_10.png"),
    "DoubleOffline": ("#8E8BFF", "#2A2C9E", UI / "icon_afk.png"),
}

TIMES = {"DoubleWingPower": "2x", "Training4": "4x", "Training8": "8x", "Training16": "16x"}  # written on the picture: the four wear the same wings


def items():
    text = CONFIG.read_text("utf-8")
    at = text.index("ShopConfig.Products = {")
    return {m[1]: dict(kind="Passes" if m.start() < at else "Products", id=int(m[2]), name=m[4], price=int(m[5]), desc=m[6]) for m in LINE.finditer(text)}


def call(url, data=None, ctype=None, method="GET"):
    head = {"x-api-key": os.environ["ROBLOX_API_KEY"]}
    if ctype:
        head["Content-Type"] = ctype
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=head), timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")


def there():
    return {kind: {p["name"]: p for p in call(url + "/creator?pageSize=50")[rows]} for kind, (url, rows, _, _) in SITE.items()}


def pictures():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    faces = {k: (a, b, UI / (i + ".png")) for k, a, b, i in FACE.findall((ROOT / "src/client/UI/ShopScreen.luau").read_text("utf-8"))} | OWN
    PICS.mkdir(parents=True, exist_ok=True)
    N = 1024
    sheet = Image.new("RGB", (8 * 200, 4 * 200), (32, 34, 40))
    for n, key in enumerate(items()):
        top, low, *arts = faces[key]
        t, l = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (top, low))
        im = Image.new("RGB", (1, N))
        im.putdata([tuple(round(a + (b - a) * y / (N - 1)) for a, b in zip(t, l)) for y in range(N)])
        im = im.resize((N, N)).convert("RGBA")
        glow = Image.new("L", (N, N), 0)
        ImageDraw.Draw(glow).ellipse((N * .16, N * .12, N * .84, N * .80), fill=120)
        im = Image.composite(Image.new("RGBA", (N, N), "white"), im, glow.filter(ImageFilter.GaussianBlur(N * .11)))
        for i, path in enumerate(arts):
            art = Image.open(path).convert("RGBA")
            art = art.crop(art.getbbox())
            s = N * (.70 if "tips" in str(path) else .64 if len(arts) == 1 else .44) / max(art.size)
            art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
            off = 0 if len(arts) == 1 else round((i - .5) * N * .34)
            at = ((N - art.width) // 2 + off, (N - art.height) // 2 + off // 2)
            shade = Image.new("L", (N, N), 0)
            shade.paste(art.getchannel("A").point(lambda v: v * 90 // 255), (at[0], at[1] + N // 36))
            im = Image.composite(Image.new("RGBA", (N, N), tuple(c // 4 for c in l) + (255,)), im, shade.filter(ImageFilter.GaussianBlur(N / 50)))
            im.alpha_composite(art, at)
        if key in TIMES:
            font = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", round(N * .30))
            ImageDraw.Draw(im).text((N // 2, round(N * .76)), TIMES[key], font=font, fill="white", stroke_width=N // 38, stroke_fill=tuple(c // 4 for c in l), anchor="mm")
        im = im.convert("RGB").resize((512, 512), Image.LANCZOS)
        im.save(PICS / (key + ".png"))
        round_ = Image.new("L", (512, 512), 0)
        ImageDraw.Draw(round_).ellipse((0, 0, 511, 511), fill=255)
        sheet.paste(im.resize((190, 190)), (n % 8 * 200 + 5, n // 8 * 200 + 5), round_.resize((190, 190)))
    sheet.save(PICS / "_sheet.png")


def put(keys):
    want, have = items(), there()
    keys = [k for k in keys if k != "picture"]
    for key in list(want) if keys == ["all"] else keys:
        p = want[key]
        url, _, number, _ = SITE[p["kind"]]
        got = next((g for g in have[p["kind"]].values() if g[number] == p["id"]), None) or have[p["kind"]].get(p["name"])  # by its number: the name may have changed
        b, out = uuid.uuid4().hex, io.BytesIO()
        for name, value in (("name", p["name"]), ("description", p["desc"]), ("price", p["price"]), ("isForSale", "true")):
            out.write(f'--{b}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
        if not got or "picture" in sys.argv:
            out.write(f'--{b}\r\nContent-Disposition: form-data; name="imageFile"; filename="{key}.png"\r\nContent-Type: image/png\r\n\r\n'.encode())
            out.write((PICS / (key + ".png")).read_bytes() + b"\r\n")
        out.write(f"--{b}--\r\n".encode())
        new = call(url + (f"/{got[number]}" if got else ""), out.getvalue(), "multipart/form-data; boundary=" + b, "PATCH" if got else "POST")
        made = (got or new)[number]
        text = CONFIG.read_bytes().decode("utf-8")
        CONFIG.write_bytes(re.sub(r'(\{ Key = "%s", Id = )\d+' % key, lambda m: m[1] + str(made), text).encode("utf-8"))
        print("changed" if got else "created", key, made, flush=True)
        time.sleep(0.5)


def show():
    have, bad = there(), 0
    for key, p in items().items():
        _, _, number, picture = SITE[p["kind"]]
        s = have[p["kind"]].pop(next((n for n, g in have[p["kind"]].items() if g[number] == p["id"]), p["name"]), {})
        price = (s.get("priceInformation") or {}).get("defaultPriceInRobux")
        ok = (s.get("name"), s.get(number), s.get("description"), s.get("isForSale"), price) == (p["name"], p["id"], p["desc"], True, p["price"]) and bool(s.get(picture))
        bad += not ok
        print("ok " if ok else "BAD", p["kind"], key, p["id"], price, "for sale" if s.get("isForSale") else "off sale", "" if ok else s)
    print("others on the site:", [n for rows in have.values() for n in rows] or "none")
    sys.exit(bool(bad))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    {"pictures": pictures, "list": show, "put": lambda: put(sys.argv[2:])}.get(what, lambda: sys.exit(__doc__))()
