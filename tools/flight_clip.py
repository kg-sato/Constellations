"""Coordinator only (starts and stops Play). Film one flight per wing tier and cut a frame strip round the flyer, to judge
the wing beat and the body by eye.
    python tools/flight_clip.py <out-folder-under-qa> [tier ...] [from=3.5] [n=15] [fps=15] [steer=<Luau setting QASteerX / QASteerY from t>]"""
import pathlib, re, subprocess, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, review_play as rp, flight_feel_lib as fl  # noqa: E401,E402

opts = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
tiers = [int(a) for a in sys.argv[2:] if "=" not in a] or [1]
OUT = rp.ROOT / "qa" / sys.argv[1]
OUT.mkdir(parents=True, exist_ok=True)
rp.OUT = OUT
FF = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
start, n, fps = float(opts.get("from", 3.5)), int(opts.get("n", 15)), int(opts.get("fps", 15))
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    fl.ready()
    for tier in tiers:
        fl.wing(tier)
        rp.cli("p:SetAttribute('QASteerX', 0) p:SetAttribute('QASteerY', 0) return 1")
        if opts.get("steer"):
            rp.cli("task.spawn(function() while p:GetAttribute('ActiveState') ~= 'Flying' do task.wait() end local s = os.clock() "
                   f"while p:GetAttribute('ActiveState') == 'Flying' do local t = os.clock() - s {opts['steer']} task.wait() end end) return 1")
        rp.clip(tier, "flight", start + n / fps + 4, lambda: studio.run(fl.M1, "Server"))
        rp.cli("local t = os.clock() while not tostring(p:GetAttribute('AutoTestState')):match('^Done') and not tostring(p:GetAttribute('AutoTestState')):match('^Failed') and os.clock() - t < 60 do task.wait(0.25) end p:SetAttribute('QAReveal', '') return 1")
        time.sleep(1)
        mp4 = OUT / f"{tier:02d}_flight.mp4"
        subprocess.run([FF, "-y", "-v", "error", "-ss", str(start), "-i", str(mp4), "-vf", f"fps={fps},crop=iw*0.5:ih*0.62:iw*0.25:ih*0.24,scale=384:-1,tile=5x{(n + 4) // 5}", "-frames:v", "1", str(OUT / f"strip_t{tier}.jpg")], check=True)
        print("strip", OUT / f"strip_t{tier}.jpg")
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
