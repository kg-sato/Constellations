"""The bosses (tools/art/beasts_boss) and the pets of plates (tools/art/beasts_plates) take the place of their old models: copies assets/models/BeastsBoss and BeastsPlates
into the look the game uses (assets/models/BeastsVoxel). The old ones are kept once in assets/models/BeastsVoxel/before_plates. Then the usual way: tools/creature_shapes.py,
tools/beasts_install.py, tools/art/pet_pics.py (docs/VOXEL_LOOK.md).
    python tools/plates_in.py <Id ...|all>      prints the ids that changed"""
import json
import pathlib
import shutil
import sys

M = pathlib.Path(__file__).resolve().parents[1] / "assets" / "models"
GAME, KEEP = M / "BeastsVoxel", M / "BeastsVoxel" / "before_plates"
# how high a boss stands in the game, in studs. Their own files say up to 28 (their films show them larger still); behind a player that hid him, the launch bar and half
# of the hub (tools/beasts_look.py behind, 31 December). So they are the largest pets by far, but not over 20 to 21 high and 24 wide
HIGH = dict(AuroraWyrm=20, SunScarab=14.4, SirenManatee=20, RadiantLlama=21, BlizzardTitan=18, FrozenHydra=18, AngelCapybara=16.8)
have = {f.stem: f for d in ("BeastsPlates", "BeastsBoss") for f in (M / d).glob("*.glb")}
want = sys.argv[1:]
if not want:
    sys.exit(__doc__)
KEEP.mkdir(exist_ok=True)
for pid in sorted(have) if want == ["all"] else want:
    info = json.loads(have[pid].with_suffix(".json").read_text(encoding="utf-8"))
    info["game_height"] = HIGH.get(pid, info["game_height"])
    new = have[pid].read_bytes(), json.dumps(info).encode()
    old = GAME / f"{pid}.glb", GAME / f"{pid}.json"
    if new == tuple(f.read_bytes() for f in old):
        continue
    for f, b in zip(old, new):
        if not (KEEP / f.name).exists():
            shutil.copy2(f, KEEP / f.name)
        f.write_bytes(b)
    print(pid)
