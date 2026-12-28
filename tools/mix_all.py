"""The last run over all creatures in the MIX look (docs/MIX_LOOK.md), without Studio:
    python tools/mix_all.py [build] [check] [sheets] [workers=4] [skip=Id,Id] [Id ...]        no word = all three, no Ids = every creature of PetsConfig
build    every creature once with tools/art/beast_mix.py, `workers` Blenders at a time through tools/art/turn.py; a failed one is tried a second time.
         The words that Blender said: qa/beasts/mix/log/<Id>.txt
check    tools/hybrid_check.py mix over all of them -> qa/beasts/mix/check.txt
sheets   one picture for each section, carved beside cubes, a red frame round what the check calls wrong -> qa/beasts/mix/final_<n>.jpg (17 = winter and sold ones)"""
import concurrent.futures as cf
import pathlib
import re
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / "qa/beasts/mix"
PETS = {}
for row in (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8").splitlines():
    m = re.search(r'\{ Id = "(\w+)", Name = .*?Section = (\d+)', row)
    if m:
        PETS[m[1]] = 17 if "Exclusive = true" in row else int(m[2])


def build(pid):
    log = QA / "log" / f"{pid}.txt"
    for _ in range(2):
        t = time.time()
        out = subprocess.run([sys.executable, "tools/art/turn.py", "tools/art/beast_mix.py", pid], cwd=ROOT, capture_output=True, text=True, errors="replace")
        text = out.stdout + out.stderr
        log.write_text(text, encoding="utf-8")
        done = re.search(r"^BEAST \w+ tris (\d+)", text, re.M)
        if done and "Traceback" not in text:
            return pid, int(done[1]), time.time() - t
    return pid, 0, time.time() - t


def sheet(n, ids, wrong):
    w, h, cols = 460, 414, 2
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
    out = Image.new("RGB", (cols * (2 * w + 20), -(-len(ids) // cols) * (h + 40)), (24, 28, 40))
    d = ImageDraw.Draw(out)
    for i, pid in enumerate(ids):
        x, y = i % cols * (2 * w + 20) + 6, i // cols * (h + 40) + 4
        for k, p in enumerate((ROOT / "qa/beasts" / f"{pid}.jpg", QA / f"{pid}.jpg")):
            if p.exists():
                im = Image.open(p).convert("RGB")
                a, b = im.size                              # the three-quarter view is the upper right quarter
                out.paste(im.crop((a // 2, 0, a, b // 2)).resize((w, h), Image.LANCZOS), (x + k * (w + 4), y + 32))
        d.text((x, y), pid + ("  " + wrong[pid][:64] if pid in wrong else ""), font=font, fill=(255, 120, 110) if pid in wrong else (255, 255, 255))
        if pid in wrong:
            d.rectangle((x - 3, y + 29, x + 2 * w + 6, y + h + 34), outline=(255, 70, 60), width=4)
    path = QA / f"final_{n}.jpg"
    out.save(path, quality=88)
    return path


def main():
    words = [a for a in sys.argv[1:] if a in ("build", "check", "sheets")] or ["build", "check", "sheets"]
    left = next((a[5:].split(",") for a in sys.argv[1:] if a.startswith("skip=")), [])
    ids = [i for i in ([a for a in sys.argv[1:] if a in PETS] or list(PETS)) if i not in left]
    strange = [a for a in left + sys.argv[1:] if a not in PETS and a not in words and not a.startswith(("workers=", "skip="))]
    if strange:
        sys.exit(f"no such creature: {strange}")
    workers = next((int(a[8:]) for a in sys.argv[1:] if a.startswith("workers=")), 4)
    (QA / "log").mkdir(parents=True, exist_ok=True)
    failed = []
    if "build" in words:
        with cf.ThreadPoolExecutor(workers) as pool:
            for k, f in enumerate(cf.as_completed([pool.submit(build, i) for i in ids]), 1):
                pid, tris, sec = f.result()
                failed += [] if tris else [pid]
                print(f"{k}/{len(ids)} {pid} {tris or 'FAILED, see its log'} {sec:.0f} s", flush=True)
    if "check" in words:
        out = subprocess.run([sys.executable, "tools/hybrid_check.py", "mix", *ids], cwd=ROOT, capture_output=True, text=True)
        (QA / "check.txt").write_text(out.stdout + out.stderr, encoding="utf-8")
        print(out.stdout + out.stderr)
    text = (QA / "check.txt").read_text(encoding="utf-8") if (QA / "check.txt").exists() else ""
    wrong = dict(re.findall(r"^(\w+) \| (.+)$", text, re.M))
    if "sheets" in words:
        for n in sorted({PETS[i] for i in ids}):
            print(sheet(n, [i for i in ids if PETS[i] == n], wrong))
    if failed:
        sys.exit(f"not built: {failed}")


if __name__ == "__main__":
    main()
