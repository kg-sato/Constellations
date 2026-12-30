"""All creatures in the voxel look, without Studio:
    python tools/art/beasts_voxel/_all.py [build] [check] [sheets] [workers=4] [Id ...]       no word = all three, no Ids = every creature that is not made by hand
build   _step.py for each one through tools/art/turn.py, a failed one a second time; what Blender said: qa/beasts/voxel/log/<Id>.txt
check   tools/hybrid_check.py against the carved twins -> qa/beasts/voxel/check.txt
sheets  one picture for each section, three quarters beside the face, with names, a red name where the check found something -> qa/beasts/voxel/all_<section>.jpg"""
import concurrent.futures as cf
import pathlib
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
QA = ROOT / "qa/beasts/voxel"
words, sys.argv = sys.argv[1:], [sys.argv[0], "mix"]
sys.path.insert(0, str(ROOT / "tools"))
import hybrid_check as C  # noqa: E402
import mix_all as M  # noqa: E402

C.B = ROOT / "assets/models/BeastsVoxel"
HAND = {f.stem for f in pathlib.Path(__file__).parent.glob("[A-Z]*.py")} - {"LunarWolf"}         # made by hand: never written over; the wolf comes from _step.py with a mane of its own (_manes.py)


def build(pid):
    for lean in ((), (), ("lean=1",), ("lean=2",)):         # a failed one again, one with too many triangles leaner
        out = subprocess.run([sys.executable, "tools/art/turn.py", "tools/art/beasts_voxel/_step.py", pid, "colour", *lean], cwd=ROOT, capture_output=True, text=True, errors="replace")
        text = out.stdout + out.stderr
        (QA / "log" / (pid + ".txt")).write_text(text, encoding="utf-8")
        done = re.search(r"^%s: (\d+) triangles" % pid, text, re.M)
        if done and "Traceback" not in text and int(done[1]) <= 30000:
            return pid, True
    return pid, bool(done)


def sheet(n, ids, wrong):
    w, h, font = 520, 468, ImageFont.truetype("arialbd.ttf", 26)
    out = Image.new("RGB", (4 * w + 24, -(-len(ids) // 2) * (h + 44)), "#14213a")
    d = ImageDraw.Draw(out)
    for i, pid in enumerate(ids):
        x, y = i % 2 * (2 * w + 24), i // 2 * (h + 44)
        if (QA / (pid + ".jpg")).exists():
            im = Image.open(QA / (pid + ".jpg")).convert("RGB")
            out.paste(im.crop((0, 0, im.width, im.height // 2)).resize((2 * w, h), Image.LANCZOS), (x, y + 40))
        d.text((x + 8, y + 5), re.sub(r"(?<=[a-z])(?=[A-Z])", " ", pid) + ("   " + wrong[pid][:58] if pid in wrong else ""), font=font, fill=(255, 130, 120) if pid in wrong else "white")
    out.save(QA / ("all_%s.jpg" % n), quality=86)


def main():
    jobs = [a for a in words if a in ("build", "check", "sheets")] or ["build", "check", "sheets"]
    ids = [a for a in words if a in M.PETS] or [p for p in M.PETS if p not in HAND]
    if "build" in jobs:
        (QA / "log").mkdir(parents=True, exist_ok=True)
        with cf.ThreadPoolExecutor(int(next((a[8:] for a in words if a.startswith("workers=")), 4))) as pool:
            failed = [p for p, ok in pool.map(build, ids) if not ok]
        print(len(ids) - len(failed), "of", len(ids), "built; failed:", failed, flush=True)
    text = QA / "check.txt"
    if "check" in jobs:
        lines = []
        for p in ids:
            bad, tris = C.compare(p)
            bad = [q for q in bad if not re.fullmatch(r"\d+ triangles", q)] + (["%d triangles" % tris[1]] if tris and tris[1] > 30000 else [])      # the checker's own limit is the old one
            if bad:
                lines.append(p + " | " + "; ".join(bad))
        text.write_text("\n".join(lines), encoding="utf-8")
        print(len(ids) - len(lines), "of", len(ids), "without a fault\n" + "\n".join(lines), flush=True)
    if "sheets" in jobs:
        wrong = dict(q.split(" | ", 1) for q in text.read_text(encoding="utf-8").splitlines()) if text.exists() else {}
        for n in sorted({M.PETS[p] for p in ids}):
            sheet(n, [p for p in M.PETS if M.PETS[p] == n], wrong)
        print("sheets", QA / "all_<section>.jpg")


if __name__ == "__main__":
    main()
