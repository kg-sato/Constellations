"""The set of a boss's entrance (docs/BOSS_FILMS.md), one pack for each boss: its body, its sign, its place and its home.
    python tools/art/turn.py tools/art/film_sets_boss.py BlizzardTitan [only=BlizzardTitanWall,...] [views]      -> assets/models/FilmSets/SetBossBlizzardTitan.glb, .json
The models stand in tools/art/boss_sets/<Id>.py, what they have in common in boss_kit.py. tools/film_lab.py runs this by itself when the creature's file is newer than its pack."""
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boss_kit as B  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
pid = next((a for a in args if "=" not in a and a != "views"), None)
if not pid or not os.path.exists(os.path.join(B.HERE, "boss_sets", pid + ".py")):
    raise SystemExit("which boss? " + " ".join(sorted(f[:-3] for f in os.listdir(os.path.join(B.HERE, "boss_sets")) if f.endswith(".py"))))
spec = importlib.util.spec_from_file_location("set_" + pid, os.path.join(B.HERE, "boss_sets", pid + ".py"))      # (its creature's script has the same name)
spec.loader.exec_module(importlib.util.module_from_spec(spec))
wrong = [n for n in B.T.MODELS if not n.startswith(pid)]
assert not wrong, f"the names of its models begin with {pid}: {wrong}"
B.T.run("Boss" + pid)
