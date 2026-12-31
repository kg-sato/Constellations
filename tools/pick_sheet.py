"""One sheet a section of what the pick shows (Pets/PickStage), out of the clips of tools/film_lab.py pick_z<n>: his last picture, the way in, all three, the pointer
on the left and on the right one, the answer.
    python tools/pick_sheet.py [worker] [device] [case ...]        e.g. pick pc_16x9 pick_z1 pick_z8   -> qa/detail/pick/<case>[_phone].jpg"""
import io, json, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LATE = 0.28  # the clip begins that much before the marks' own clock
AT = [(-0.15, "the fall's last picture"), (0.3, "the lens leaves him"), (0.78, "out of the clouds"), (2.25, "all three"), (3.7, "pointer on the left"), (4.6, "pointer on the right"), (6.42, "the pick"), (6.62, "the rush")]


def main():
    args = sys.argv[1:]
    worker, dev = (args + ["pick", "pc_16x9"])[:2] if len(args) > 1 else ("pick", "pc_16x9")
    out = ROOT / "qa" / "detail" / "pick"
    out.mkdir(parents=True, exist_ok=True)
    for case in args[2:]:
        clip = ROOT / "qa" / "lab" / f"{worker}_{dev}_{case}.mp4"
        pick = float(json.loads(clip.with_suffix(".marks.json").read_text())["pick"]) + LATE
        ims = []
        for s, name in AT:
            d = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{pick + s:.2f}", "-i", str(clip), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
            i = Image.open(io.BytesIO(d)).convert("RGB")
            i = i.resize((960, i.height * 960 // i.width))
            t = ImageDraw.Draw(i)
            t.text((11, 9), f"{s:+.2f} s  {name}", fill=(0, 0, 0), font=ImageFont.load_default(22))
            t.text((10, 8), f"{s:+.2f} s  {name}", fill=(255, 236, 120), font=ImageFont.load_default(22))
            ims.append(i)
        h = ims[0].height
        sheet = Image.new("RGB", (1920, h * ((len(ims) + 1) // 2)))
        for k, i in enumerate(ims):
            sheet.paste(i, (k % 2 * 960, k // 2 * h))
        name = out / f"{case.replace('_z', '_')}{'' if dev.startswith('pc') else '_' + dev.split('_')[0]}.jpg"
        sheet.save(name, quality=90)
        print(name, sheet.size)


if __name__ == "__main__":
    main()
