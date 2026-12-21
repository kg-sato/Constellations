"""Record one cycle of a playable review card (an .html board with window.HOLD_T and window.P) as an MP4, so a card too big for
Canvas Studio's 200 KB sandbox cap still gets on the canvas as a looping capture card.
    python tools/card_video.py <card.html> <out.mp4> <seconds> [width height] [--phone] [--fps 30] [--start s]
Each frame is a headless Edge screenshot of the card frozen at that moment, taken in parallel batches; ffmpeg joins them."""
import argparse
import concurrent.futures as cf
import pathlib
import shutil
import subprocess
import tempfile

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FFMPEG = shutil.which("ffmpeg") or str(pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe")

ap = argparse.ArgumentParser()
ap.add_argument("card")
ap.add_argument("out")
ap.add_argument("seconds", type=float)
ap.add_argument("size", nargs="*", type=int, default=[1280, 720])
ap.add_argument("--phone", action="store_true")
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--start", type=float, default=0, help="the card's time at the first frame: one cycle in, so the loop's own fade-in is on the video")
a = ap.parse_args()
W, H = a.size
html = pathlib.Path(a.card).read_text(encoding="utf-8")
# kept until the video is made, so a second run only takes the missing frames; in the system temp folder, never beside the
# video: Canvas Studio would make a card of every frame in a live folder
tmp = pathlib.Path(tempfile.gettempdir()) / f"card_video_{pathlib.Path(a.out).stem}"
tmp.mkdir(exist_ok=True)
n = round(a.seconds * a.fps)


def frame(i):
    t = a.start + i / a.fps + 0.0001  # never exactly 0: the card starts its own clock there
    shot = tmp / f"f{i:04d}.png"
    if shot.exists() and shot.stat().st_size > 1000:
        return True
    page = tmp / f"f{i:04d}.html"
    page.write_text(html.replace("<script>", f"<script>window.HOLD_T={t:.4f};window.P={{seconds:8,size:1,phone:{'true' if a.phone else 'false'}}};", 1), encoding="utf-8")
    for _ in range(3):  # a busy machine now and then returns no picture: try again
        try:
            subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp / f'u{i}'}", f"--window-size={W},{H}",
                            "--virtual-time-budget=2500", f"--screenshot={shot}", page.as_uri()], capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:  # now and then one Edge hangs: subprocess.run has killed it, so try again
            pass
        if shot.exists() and shot.stat().st_size > 1000:
            break
    page.unlink()
    shutil.rmtree(tmp / f"u{i}", ignore_errors=True)
    return shot.exists()


with cf.ThreadPoolExecutor(8) as pool:
    got = list(pool.map(frame, range(n)))
assert all(got), f"{got.count(False)} frames missing"
subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(tmp / "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-crf", "20", "-preset", "slow", "-movflags", "+faststart", a.out], check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(a.out, pathlib.Path(a.out).stat().st_size // 1024, "KB", n, "frames")
