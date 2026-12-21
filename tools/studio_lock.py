"""One Studio, several workers: run a command only while holding the Studio lock, so two workers never sync, start Play,
capture or upload at the same time (assets/uploads.json and the Play session are shared).
    python tools/studio_lock.py <your name> -- <command ...>      e.g.  python tools/studio_lock.py reveal -- python tools/ship.py Pets
Waits until the lock is free (checks every 10 s, up to 40 min), runs the command, frees the lock and exits with its code.
A lock older than 25 min is taken as left behind by a worker that died and is broken. `python tools/studio_lock.py status`
prints who holds it."""
import pathlib
import subprocess
import sys
import time

LOCK = pathlib.Path(__file__).resolve().parents[1] / "qa" / ".studio_lock"
STALE = 25 * 60


def holder():
    try:
        return (LOCK / "owner").read_text(encoding="utf-8").strip()
    except OSError:
        return "?"


if sys.argv[1:2] == ["status"]:
    print(f"held by {holder()} for {time.time() - LOCK.stat().st_mtime:.0f} s" if LOCK.exists() else "free")
    sys.exit(0)
if len(sys.argv) < 4 or sys.argv[2] != "--":
    sys.exit(__doc__)
name, cmd = sys.argv[1], sys.argv[3:]
t0 = time.time()
while True:
    try:
        LOCK.mkdir()  # atomic: only one worker gets it
        break
    except FileExistsError:
        if LOCK.exists() and time.time() - LOCK.stat().st_mtime > STALE:
            print(f"breaking a stale lock held by {holder()}", flush=True)
            for f in LOCK.iterdir():
                f.unlink()
            LOCK.rmdir()
            continue
        if time.time() - t0 > 40 * 60:
            sys.exit(f"gave up: Studio is still held by {holder()}")
        time.sleep(10)
(LOCK / "owner").write_text(f"{name} {' '.join(cmd)[:120]}", encoding="utf-8")
print(f"[lock] {name} has Studio after {time.time() - t0:.0f} s", flush=True)
try:
    code = subprocess.run(cmd).returncode
finally:
    for f in LOCK.iterdir():
        f.unlink()
    LOCK.rmdir()
sys.exit(code)
