"""Blender by turns, so that many builders do not fill the PC's memory: at most SLOTS headless Blenders at once, the others wait.
    python tools/art/turn.py <script.py> [args ...]        runs  blender -b --factory-startup -t 3 -P <script.py> -- <args ...>"""
import os
import pathlib
import subprocess
import sys
import time

BLENDER = r"C:\Users\kgsat\Documents\Scheduler\build\tools\blender-4.3.2-windows-x64\blender.exe"
SLOTS = 8
DIR = pathlib.Path(__file__).resolve().parents[2] / "qa" / ".blender_slots"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    DIR.mkdir(parents=True, exist_ok=True)
    mine = None
    while not mine:
        for k in range(SLOTS):
            f = DIR / str(k)
            try:
                if f.exists() and time.time() - f.stat().st_mtime > 30:  # its owner died: a living one touches it
                    f.unlink()
                os.close(os.open(f, os.O_CREAT | os.O_EXCL))
                mine = f
                break
            except OSError:
                pass
        else:
            time.sleep(1)
    try:
        p = subprocess.Popen([BLENDER, "-b", "--factory-startup", "-t", "3", "-P", sys.argv[1], "--", *sys.argv[2:]], creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)  # films in Studio go first
        while p.poll() is None:
            mine.touch()
            time.sleep(1)
        sys.exit(p.returncode)
    finally:
        mine.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
