"""One flight through all sections, filmed as the player sees it, and two pictures out of every section (owner, 2026-12-31: "the flying areas has currently too many things
going on so we should simplyfy it"). Starts and stops Play.
    python tools/studio_lock.py <name> -- python tools/sections_film.py <word>        -> qa/sections/<word>.mp4, <word>_1.jpg, _2.jpg (eight sections each: 40 and 75 % of the way through it)"""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
word = sys.argv[1]
sys.argv = [sys.argv[0], "qa/sections/run"]
import rewards_shots as R  # noqa: E402  film(), last(), live()
from daily_shots import LP, ROOT, studio  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OUT = ROOT / "qa" / "sections"
OUT.mkdir(parents=True, exist_ok=True)
SAVE = {"WingPower": 9e13, "WingTier": 16, "EquippedWingTier": 16, "Stardust": 5e6, "TotalFlights": 40, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 1, "SeenZone": 16}
M1 = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
WATCH = LP + """
local Z = require(game:GetService('ReplicatedStorage').Config.ZonesConfig) local CM = require(game:GetService('ReplicatedStorage').Shared.CorridorMath)
local t0, out, last = nil, {}, 0
game:GetService('RunService').RenderStepped:Connect(function()
	if p:GetAttribute('ActiveState') ~= 'Flying' then return end
	t0 = t0 or os.clock()
	local z = Z.ZoneAt(CM.toCorridor(p.Character.HumanoidRootPart.Position))
	if z ~= last then last = z table.insert(out, z .. '=' .. string.format('%.2f', os.clock() - (p:GetAttribute('QAFilm') or os.clock()))) p:SetAttribute('QAZones', table.concat(out, ' ')) end
end) return 1"""

studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', '{json.dumps(SAVE)}') return 1", "Edit")
try:
    print("play", studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
    for _ in range(40):
        if R.last(LP + "return tostring(p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub')").endswith("true"):
            break
        time.sleep(1.5)
    time.sleep(3)
    R.last(WATCH)
    R.live(["video_capture", json.dumps({"is_start": True, "datamodel_type": "Client"})], 45)
    R.last(LP + "p:SetAttribute('QAFilm', os.clock()) return 1")
    studio.run(M1, "Server")
    t = time.time()
    while time.time() - t < 150:
        s = R.last(LP + "return tostring(p:GetAttribute('ActiveState')) .. ' | ' .. tostring(p:GetAttribute('QAZones'))")
        if "|" in s and s.split(" |")[0] not in ("Flying", "Hub", "Launching", "Charging") and "=" in s:
            break
        time.sleep(1.5)
    print(s, flush=True)
    got = R.live(["video_capture", json.dumps({"is_start": False, "datamodel_type": "Client"})], 90)
    m = re.search(r'"video"\s*:\s*"([^"]+)"', got)
    shutil.copyfile(m[1].replace("\\\\", "\\"), OUT / f"{word}.mp4") if m else print("no film", got[-300:], flush=True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-30:], flush=True)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
(OUT / f"{word}.txt").write_text(s, encoding="utf-8")
at = [(int(a), float(b)) for a, b in re.findall(r"(\d+)=([\d.]+)", s)]
end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(OUT / f"{word}.mp4")], capture_output=True, text=True).stdout)
W, H = 960, 540
for n, part in enumerate((at[:8], at[8:16])):
    sheet = Image.new("RGB", (2 * W, H * len(part)))
    d = ImageDraw.Draw(sheet)
    for y, (z, t0) in enumerate(part):
        t1 = next((b for a, b in at if b > t0), end - 1)
        for x, k in enumerate((.4, .75)):
            f = OUT / "_f.png"
            subprocess.run([R.FFMPEG, "-v", "error", "-y", "-ss", f"{t0 + (t1 - t0) * k:.2f}", "-i", str(OUT / f"{word}.mp4"), "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", str(f)])
            sheet.paste(Image.open(f), (x * W, y * H))
        d.text((12, y * H + 8), f"{z}", fill="white", font_size=40, stroke_width=3, stroke_fill="black")
    sheet.save(OUT / f"{word}_{n + 1}.jpg", quality=86)
print("sheets", word)
