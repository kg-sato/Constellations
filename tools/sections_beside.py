"""Before and after beside each other: for every section one second of two series of clips (tools/film_lab.py <worker> known2 ...), left the first, right the second.
    python tools/sections_beside.py <before worker> <after worker> <out.jpg> [n[@second[,second of the right clip]] ... | n=<left picture>,<right picture>]
The seconds are those of the clip (none given: all of SECOND, where both clips were in the section and not behind the clouds of the skip); a pair of pictures is for section 1,
which has no such clip."""
import pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[1]
a, b, out = sys.argv[1:4]
SECOND = {2: "2.1", 3: "3.1", 4: "2.1", 5: "3.1", 6: "2.6", 7: "3.1", 8: "3.1", 9: "2.6", 10: "2.6", 11: "2.6", 12: "2.6", 13: "5.1", 14: "5.1", 15: "5.1", 16: "5.1"}
given = dict(x.split("=") for x in sys.argv[4:] if "=" in x)
asked = dict.fromkeys(given) | (dict((x.split("@") + [None])[:2] for x in sys.argv[4:] if "=" not in x) or {str(n): None for n in SECOND})
W, H = 960, 540


def shot(who, n, t):
    f = R / f"qa/lab/{who}_pc_16x9_known{n}.mp4"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", str(f), "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw)


def pair(n):
    if n in given:
        return n, *(Image.open(R / f).convert("RGB").resize((W, H)) for f in given[n].split(","))
    t = (asked[n] or SECOND[int(n)]).split(",")
    return n, shot(a, n, t[0]), shot(b, n, t[-1])


with ThreadPoolExecutor(6) as pool:
    rows = list(pool.map(pair, asked))
s = Image.new("RGB", (2 * W + 8, len(rows) * (H + 8)))
d = ImageDraw.Draw(s)
for i, (n, x, y) in enumerate(rows):
    s.paste(x, (0, i * (H + 8)))
    s.paste(y, (W + 8, i * (H + 8)))
    d.text((12, i * (H + 8) + 8), n, fill="white", font_size=54, stroke_width=4, stroke_fill="black")
s.save(R / out, quality=88)
print(s.size)
