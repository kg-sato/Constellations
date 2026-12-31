"""Does a player see where to fly? One Play, a flight with each of the named wings on a seasoned save, each filmed as he sees it; eight pictures of every flight on one sheet, and the console's errors.
    python tools/studio_lock.py <name> -- python tools/way_film.py <word> <tier ...> [phone_20x9] [steer]        -> qa/detail/way/<word>_t<tier>.mp4, <word>.jpg
steer = he does not follow the rings but swings left and right past them: do the arrows still lead from him to the next ring? (about 45 s a flight; starts and stops Play)"""
import json, pathlib, re, subprocess, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flight_feel_lib as fl, review_play as rp, studio, ui_sweep  # noqa: E401,E402

WORD, A = sys.argv[1], sys.argv[2:]
TIERS, DEV, STEER = [int(a) for a in A if a.isdigit()], next((a for a in A if a.startswith(("phone", "ipad"))), None), "steer" in A
OUT = rp.ROOT / "qa" / "detail" / "way"
rp.OUT = OUT
FF = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
SAVE = {"WingPower": 90000, "WingTier": 16, "EquippedWingTier": TIERS[0], "Stardust": 5e6, "TotalFlights": 40, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 16, "SeenZone": 16, "BestDistance": 900}
SWING = "task.spawn(function() while p:GetAttribute('ActiveState') ~= 'Flying' do task.wait() end task.wait(1.5) local s = os.clock() while p:GetAttribute('ActiveState') == 'Flying' do local t = os.clock() - s " \
        "p:SetAttribute('QASteerX', math.sin(t * 1.3)) p:SetAttribute('QASteerY', 0.5 * math.cos(t)) task.wait() end p:SetAttribute('QASteerX', nil) p:SetAttribute('QASteerY', nil) end) return 1"
FLY = "task.spawn(function() local t0 = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t0 < 30 do task.wait() end p:SetAttribute('QAFlyFrom', os.clock()) while p:GetAttribute('ActiveState') == 'Flying' do task.wait() end " \
      "p:SetAttribute('QAFlyTo', os.clock()) end) p:SetAttribute('QAClip', os.clock()) p:SetAttribute('QAFlyFrom', nil) p:SetAttribute('QAFlyTo', nil) return 1"
last = lambda code: studio.run(fl.LP + code, "Client").strip().splitlines()[-1]
studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', '{json.dumps(SAVE)}') return 1", "Edit")
if DEV:
    ui_sweep.set_device(*next(x for x in ui_sweep.DEVICES if x[0] == DEV)[1:], "Edit")
at = {}
try:
    print("play", studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
    fl.ready()
    for tier in TIERS:
        fl.wing(tier)
        last(FLY)
        if STEER:
            last(SWING)
        rp.clip(tier, "way", 27, lambda: studio.run(fl.M1, "Server"))
        at[tier] = last("return (p:GetAttribute('QAFlyFrom') or 0) - p:GetAttribute('QAClip') .. ' ' .. (p:GetAttribute('QAFlyTo') or os.clock()) - p:GetAttribute('QAClip') .. ' ' .. tostring(p:GetAttribute('HudFlightAreaPct'))")
        print(tier, at[tier], flush=True)
        last("local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Hub' and os.clock() - t < 60 do task.wait(0.25) end p:SetAttribute('AutoTest', nil) return 1")
    con = studio.call("get_console_output", {})
    bad = [x for x in con.splitlines() if re.search(r"(?i)error|attempt to|exhausted|stack begin|warn", x)]
    print("errors", len(bad), *bad[:12], sep="\n  ", flush=True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-30:], flush=True)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
    if DEV:
        ui_sweep.set_device(*ui_sweep.DEVICES[0][1:], "Edit")
from PIL import Image  # noqa: E402
rows = []
for tier, line in at.items():
    mp4, (a, b) = OUT / f"{tier:02d}_way.mp4", [float(x) for x in line.split()[-3:-1]]
    new = OUT / f"{WORD}_t{tier}.mp4"
    mp4.replace(new)
    long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(new)], capture_output=True, text=True).stdout)
    b = min(b, long) - .4
    pics = []
    for k in range(8):
        f = OUT / "_w.png"
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{a + 1 + (b - a - 1) * (k + .5) / 8:.2f}", "-i", str(new), "-frames:v", "1", "-vf", "scale=960:-2", str(f)])
        pics.append(Image.open(f).convert("RGB"))
    rows.append(pics)
w, h = rows[0][0].size
sheet = Image.new("RGB", (w * 2, h * 4 * len(rows)))
for n, pics in enumerate(rows):
    for k, p in enumerate(pics):
        sheet.paste(p.resize((w, h)), (w * (k % 2), h * (4 * n + k // 2)))
sheet.save(OUT / f"{WORD}.jpg", quality=86)
print("sheet", OUT / f"{WORD}.jpg")
