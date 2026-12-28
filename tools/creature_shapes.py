"""The one way from a creature's model to the game. Run it after a creature got a new model or a new skin; what is up to date is skipped, so it can be repeated.
    python tools/creature_shapes.py <Id ...|all> [from=<folder>] [game]
1. tools/creature_bones.py: the joints inside wings, tails, fins and arms     2. tools/wing_folds.py: how the wings lie when they are closed
3. tools/art/beast_far.py: the far twins, open and closed     4. tools/art/raise_seats.py: where he stands on it in a merge's film (look at qa/beasts/raise_1.jpg)
5. tools/gait_film.py check: does everyone still stand firm
game = then also: 6. upload (needs no Studio), 7. section by section: wait for the Studio lock, install, sync WingFolds, FusionWays and PetsConfig, and give
Studio back. It does not save the place.
from = the models of another look, e.g. from=assets/models/BeastsMix; without it the look in the game (GAME in tools/creature_bones.py)."""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def run(*args):
    r = subprocess.run([sys.executable, *args], cwd=ROOT)
    if r.returncode:
        sys.exit("STOPPED at " + " ".join(args))


def main():
    look = [a for a in sys.argv[1:] if a.startswith("from=")]
    pets = [a for a in sys.argv[1:] if a not in ("game", *look)]
    if not pets:                                    # an empty list never means everything
        sys.exit(__doc__)
    some = [] if pets == ["all"] else pets
    run("tools/creature_bones.py", *some, *look)
    run("tools/wing_folds.py", *some, "write", *look)
    run("tools/art/turn.py", "tools/art/beast_far.py", *pets, *look)
    run("tools/art/raise_seats.py", *some, "write", "sheet", *look)
    run("tools/gait_film.py", "check", *some, *look)
    if "game" in sys.argv:
        run("tools/beasts_install.py", *pets, *look, "upload")
        config = (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
        sections = {}
        for m in re.finditer(r'\{ Id = "(\w+)", Name = .*?Section = (\d+)', config):
            if not some or m[1] in some:
                sections.setdefault(m[2], []).append(m[1])
        for ids in sections.values():
            run("tools/studio_lock.py", "creatures", "--", sys.executable, "tools/beasts_install.py", *ids, *look)


if __name__ == "__main__":
    main()
