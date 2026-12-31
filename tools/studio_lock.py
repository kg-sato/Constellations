"""One Studio, several workers: run a command only while holding the Studio lock, so two workers never sync, start Play,
capture or upload at the same time (assets/uploads.json and the Play session are shared).
    python tools/studio_lock.py <your name> -- <command ...>      e.g.  python tools/studio_lock.py reveal -- python tools/ship.py Pets
Waits in line until the lock is free (first come, first served; up to 8 h), runs the command, frees the lock and exits
with its code.
A running command keeps its lock fresh; one that nobody has touched for 25 min was left behind by a worker that died and is broken. `python tools/studio_lock.py status`
prints who holds it and who waits.
    python tools/studio_lock.py --side <your name> -- <command ...>
a second lane that runs beside the first, for work that neither changes the place nor starts Play nor captures: reading things in
Edit. Not for tools/sound_measure.py fetch: it freezes Studio for up to 2 s at a time, which spoils a film. tools/ui_upload.py needs no lane.
    python tools/studio_lock.py --next <your name> -- <command ...>
the front of the line for the coordinator (name main): what the owner asked for last. A worker the coordinator has allowed it
comes third, and two others go between two such jobs, so that nobody waits for ever behind them."""
import ctypes, os
import pathlib
import subprocess
import sys
import time

LOCK = pathlib.Path(__file__).resolve().parents[1] / "qa" / ".studio_lock"
FIRST = sys.argv[1:2] == ["--next"]
if FIRST:
    del sys.argv[1]
if sys.argv[1:2] == ["--side"]:
    del sys.argv[1]
    LOCK = LOCK.with_name(".side_lock")
STALE = 25 * 60
LINE = LOCK.with_name(LOCK.name.replace("lock", "queue"))  # one file per waiting worker, named by its start time and touched while it waits


def line():
    out = []
    for t in sorted(LINE.glob("*")):
        try:
            if time.time() - t.stat().st_mtime > 30:  # its worker is gone
                t.unlink()
            else:
                out.append(t.name)
        except OSError:
            pass
    return out


def holder():
    try:
        return (LOCK / "owner").read_text(encoding="utf-8").strip()
    except OSError:
        return "?"


def gone():  # its holder was killed and could not give it back; 90 s, as the job itself may still end
    pid = holder().rpartition("#")[2]
    if not pid.isdigit() or time.time() - LOCK.stat().st_mtime < 90:
        return False
    k, code = ctypes.windll.kernel32, ctypes.c_ulong()
    h = k.OpenProcess(0x1000, False, int(pid))
    alive = bool(h) and bool(k.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259
    if h:
        k.CloseHandle(h)
    return not alive


if sys.argv[1:2] == ["status"]:
    print(f"held by {holder()} for {time.time() - (LOCK / 'owner').stat().st_mtime:.0f} s" if (LOCK / "owner").exists() else "free", "| waiting:", ", ".join(n.split("_")[1] for n in line()) or "nobody")
    sys.exit(0)
if len(sys.argv) < 4 or sys.argv[2] != "--":
    sys.exit(__doc__)
name, cmd = sys.argv[1], sys.argv[3:]
t0 = time.time()
LINE.mkdir(exist_ok=True)
place, mark = t0, ""
if FIRST and name == "main":
    place = 0
elif FIRST:  # behind the two oldest who came after the last job of this kind; the + marks it for the next one
    q, mark = line(), "+"
    last = max((i for i, n in enumerate(q) if n.split("_")[1].endswith("+")), default=-1)
    rest = q[last + 1:][:2] or q[-1:]
    place = float(rest[-1].split("_")[0]) + 0.001 if rest else t0
ticket = LINE / f"{place:014.3f}_{name}{mark}_{os.getpid()}"
while True:
    ticket.touch()
    if line()[:1] != [ticket.name]:
        time.sleep(2)
        continue
    try:
        LOCK.mkdir()  # atomic: only one worker gets it
        ticket.unlink(missing_ok=True)
        break
    except FileExistsError:
        if LOCK.exists() and (time.time() - LOCK.stat().st_mtime > STALE or gone()):
            print(f"breaking a stale lock held by {holder()}", flush=True)
            for f in LOCK.iterdir():
                f.unlink()
            LOCK.rmdir()
            continue
        if time.time() - t0 > 8 * 3600:
            ticket.unlink(missing_ok=True)
            sys.exit(f"gave up: Studio is still held by {holder()}")
        time.sleep(2)
mine = f"{name} {' '.join(cmd)[:120]} #{os.getpid()}"
(LOCK / "owner").write_text(mine, encoding="utf-8")
if LOCK.name == ".studio_lock" and LOCK.with_name(".lab.json").exists() and not name.startswith("lab-"):  # tools/film_lab.py left its Play session open for the next film
    subprocess.run([sys.executable, str(LOCK.parents[1] / "tools" / "film_lab.py"), "--stop"], check=False)
t1 = time.time()
print(f"[lock] {name} has Studio after {t1 - t0:.0f} s", flush=True)
try:
    run = subprocess.Popen(cmd)
    while run.poll() is None:
        try:
            run.wait(60)
        except subprocess.TimeoutExpired:
            if holder() == mine:
                os.utime(LOCK)
    code = run.returncode
finally:
    if holder() == mine:  # not when it ran past STALE and the lock is another worker's by now
        for f in LOCK.iterdir():
            f.unlink()
        LOCK.rmdir()
    with open(LOCK.with_name(".studio_log"), "a", encoding="utf-8") as log:  # who held Studio how long, to find slow jobs
        log.write(f"{time.strftime('%H:%M:%S')} {name} waited {t1 - t0:.0f} s, held {time.time() - t1:.0f} s: {' '.join(cmd)[:160]}\n")
sys.exit(code)
