"""Pictures of the flying areas from the middle of the way, without a flight: the camera stands where the flight's stands, in the section's own light (tools/coverage_probe.py's view).
Behind tools/studio_lock.py; starts and stops Play, about 3 s a picture.
    python tools/sections_scan.py <out.jpg> zones=2,6,16 at=0.1,0.3,0.5,0.7,0.9 ["tries=;A.Density=0.31;L.Brightness=2 A.Color=C(120,150,230)"]
A row a section; at = shares of its length, tries = the same place under several lights, each some Luau (L = Lighting, A = its Atmosphere, C = Color3.fromRGB; empty = the
section's own). The first picture of a section can still wear the light of the sky before: the engine takes a second to light the world by a new one."""
import os, pathlib, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
OPT = dict(a.split("=", 1) for a in sys.argv[2:])
OUTFILE = sys.argv[1]
sys.argv = [sys.argv[0], "scan"]
import coverage_probe as P  # noqa: E402
import studio, studio_win  # noqa: E401,E402
from PIL import Image, ImageDraw  # noqa: E402
import re  # noqa: E402

R = pathlib.Path(__file__).resolve().parents[1]
LEN = {int(z): (int(a), int(b)) for z, a, b in re.findall(r"\bId = (\d+), Name = .*?StartS = (\d+), EndS = (\d+)", (R / "src/shared/Config/ZonesConfig.luau").read_text(encoding="utf-8"))}
zones = [int(z) for z in OPT["zones"].split(",")]
at = [float(x) for x in OPT.get("at", "0.3").split(",")]
tries = OPT.get("tries", "").split(";")
W, H = 800, 450
P.OUT = R / "qa" / "sections" / "scan"
P.OUT.mkdir(parents=True, exist_ok=True)
P.seed(P.SAVE)
print("play", studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
rows = []
try:
    for _ in range(30):
        if studio.run(P.LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(1)
    time.sleep(2)
    studio.run(P.PREP, "Client")
    time.sleep(1.5)
    studio.run(P.PREP, "Client")
    studio._graphics(True)
    for z in zones:
        a, b = LEN[z]
        row = []
        for u in at:
            s = str(round(a + (b - a) * u))
            studio.run(P.FOCUS.replace("__S__", s), "Server")
            studio.run(P.VIEW.replace("__ZONE__", str(z)).replace("__S__", s).replace("__SKY__", "false"), "Client")
            studio.run(P.LOADED, "Client")
            for k, code in enumerate(tries):
                if code:
                    studio.run("local L = game:GetService('Lighting') local A, C = L:FindFirstChildOfClass('Atmosphere'), Color3.fromRGB " + code + " return 1", "Client")
                    time.sleep(0.3)
                name = f"z{z}_{u}_{k}"
                P.shot(name)
                row.append((f"{z} at {u} {code}"[:60], Image.open(P.OUT / f"{name}.png").convert("RGB").resize((W, H))))
        rows.append(row)
        print("section", z, flush=True)
finally:
    studio._graphics(False)
    print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])
    P.seed(None)
sheet = Image.new("RGB", (W * max(map(len, rows)), H * len(rows)))
d = ImageDraw.Draw(sheet)
for y, row in enumerate(rows):
    for x, (label, im) in enumerate(row):
        sheet.paste(im, (x * W, y * H))
        d.text((x * W + 8, y * H + 6), label, fill="white", font_size=28, stroke_width=3, stroke_fill="black")
sheet.thumbnail((2400, 4000))
sheet.save(R / OUTFILE, quality=86)
print(sheet.size)
