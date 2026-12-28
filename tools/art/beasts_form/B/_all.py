"""builds every creature of this folder that is older than its own file, its family file or the kit, four Blenders at a time, checks all of them (_check.py, and _trial.py for
what only the game shows: flicker, loose effect places, light, dark eyes) and prints a list of faults
    python tools/art/beasts_form/B/_all.py [Id ...] [dry]        no Ids = all; dry = only say what would be built
Pictures as always in qa/beasts/form; the grey, close and pose pictures and a log of every build in qa/tmp/form_all."""
import pathlib
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MODELS, OUT = ROOT / "assets/models/BeastsForm/B", ROOT / "qa/tmp/form_all"
AT_ONCE = 4


def sources(file, seen=None):
    """a file and all files of this folder that it takes something from, over any number of steps"""
    seen = {file} if seen is None else seen | {file}
    for name in re.findall(r"^\s*(?:import|from) (_\w+)", file.read_text(encoding="utf8"), re.M):
        other = HERE / (name + ".py")
        if other.exists() and other not in seen:
            seen = sources(other, seen)
    return seen


def built(pid):
    """when its model was last written, 0 = never; the json is written last"""
    f = MODELS / (pid + ".json")
    return f.stat().st_mtime if f.exists() and (MODELS / (pid + ".glb")).exists() else 0


def build(pid):
    """-> what went wrong, or None. Blender ends well even when the script in it broke off, so only the age of what it wrote counts"""
    start = time.time()
    with open(OUT / (pid + ".log"), "w", encoding="utf8", errors="replace") as log:
        subprocess.run([sys.executable, "tools/art/turn.py", "tools/art/beasts_form/B/%s.py" % pid, "out=" + OUT.as_posix()], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    last = OUT / (pid + "_test.jpg")                        # the last thing that a whole build writes
    whole = built(pid) > start and last.exists() and last.stat().st_mtime > start
    print("%s %s %s, %d s" % (time.strftime("%H:%M:%S"), pid, "built" if whole else "BROKE OFF", time.time() - start), flush=True)
    if not whole:
        lines = [q.strip() for q in (OUT / (pid + ".log")).read_text(encoding="utf8").splitlines() if "Error" in q]
        return "%s | build broke off: %s" % (pid, lines[-1][:200] if lines else "see qa/tmp/form_all/%s.log" % pid)


def main():
    words = sys.argv[1:]
    ids = [w for w in words if w != "dry"] or sorted(p.stem for p in HERE.glob("[A-Z]*.py"))
    unknown = [i for i in ids if not (HERE / (i + ".py")).exists()]
    if unknown:
        sys.exit("no such creature here: " + " ".join(unknown))
    old = [i for i in ids if built(i) < max(f.stat().st_mtime for f in sources(HERE / (i + ".py")))]
    print("%d creatures, %d to build: %s" % (len(ids), len(old), " ".join(old)), flush=True)
    if "dry" in words:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(AT_ONCE) as pool:
        faults = [f for f in pool.map(build, old) if f]
    there = [i for i in ids if built(i)]
    faults += ["%s | was never built" % i for i in ids if i not in there and not any(f.startswith(i + " |") for f in faults)]
    ask = lambda tool: subprocess.run([sys.executable, str(HERE / tool), *there], cwd=ROOT, capture_output=True, text=True, encoding="utf8", errors="replace")      # noqa: E731
    said = ask("_check.py")
    lines = said.stdout.splitlines()
    verdict = [q for q in lines if re.match(r"\d+ of \d+ built", q)]
    faults += [q for q in lines if " | " in q and q not in verdict]
    if not verdict:                                         # the check itself broke off: no silence about it
        faults.append("the check broke off: " + (said.stderr.strip().splitlines() or ["no word"])[-1][:200])
    game = ask("_trial.py")
    notes = game.stdout.splitlines()
    if game.returncode:
        faults.append("the trial broke off: " + (game.stderr.strip().splitlines() or ["no word"])[-1][:200])
    print("\n".join(["", *verdict, "%d faults:" % len(faults), *faults, "", "%d creatures with something that only the game shows:" % len(notes), *notes]))
    sys.exit(bool(faults))


if __name__ == "__main__":
    main()
