"""Renews everything that depends on the shapes of the creatures. Run it after a creature got a new model or a new skin, then upload and install it.
    python tools/creature_shapes.py [Id ...] [from=<folder>]                          no Ids = all
1. tools/creature_bones.py: the joints inside wings, tails, fins and arms     2. tools/wing_folds.py: how the wings lie when they are closed (always
all of them, it is one file)     3. tools/art/beast_far.py: the far twins, open and closed     4. tools/gait_film.py check: does everyone still stand firm
from = the models of another look, e.g. from=assets/models/BeastsMix; the far twins are always made from assets/models/Beasts."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def run(*args):
    r = subprocess.run([sys.executable, *args], cwd=ROOT)
    if r.returncode:
        sys.exit("STOPPED at " + " ".join(args))


def main():
    pets = [a for a in sys.argv[1:] if not a.startswith("from=")]
    look = [a for a in sys.argv[1:] if a.startswith("from=")]
    run("tools/creature_bones.py", *pets, *look)
    run("tools/wing_folds.py", *look)
    if not look:
        run("tools/art/turn.py", "tools/art/beast_far.py", *(pets or ["all"]))
    run("tools/gait_film.py", "check", *pets)
    print("Now: python tools/beasts_install.py", *(pets or ["all"]), *look, "upload, then the same without upload under the Studio lock, and sync WingFolds.")


if __name__ == "__main__":
    main()
