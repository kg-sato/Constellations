"""Two pictures out of each clip qa/lab/<worker>_pc_16x9_known<n>.mp4 (tools/film_lab.py <worker> known2 ... known16), eight sections a sheet.
    python tools/sections_sheet.py <worker> <out word> [n ...]     -> qa/sections/<word>_1.jpg, _2.jpg"""
import pathlib, subprocess, sys  # noqa: E401
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[1]
who, word, only = sys.argv[1], sys.argv[2], [int(a) for a in sys.argv[3:]] or list(range(2, 17))
W, H, K = 960, 540, (.55, .85)


def shots(n):
    f = R / f"qa/lab/{who}_pc_16x9_known{n}.mp4"
    if not f.exists():
        return n, None
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
    got = []
    for k in K:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{end * k:.2f}", "-i", str(f), "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        got.append(Image.frombytes("RGB", (W, H), raw))
    return n, got


with ThreadPoolExecutor(6) as pool:
    have = [(n, g) for n, g in pool.map(shots, only) if g]
for i in range(0, len(have), 8):
    part = have[i:i + 8]
    s = Image.new("RGB", (4 * W, H * ((len(part) + 1) // 2)))
    d = ImageDraw.Draw(s)
    for j, (n, g) in enumerate(part):
        for x, p in enumerate(g):
            s.paste(p, ((j % 2 * 2 + x) * W, j // 2 * H))
        d.text((j % 2 * 2 * W + 12, j // 2 * H + 8), str(n), fill="white", font_size=60, stroke_width=4, stroke_fill="black")
    s.thumbnail((2560, 2560))
    s.save(R / f"qa/sections/{word}_{i // 8 + 1}.jpg", quality=88)
print(len(have), "sections")
