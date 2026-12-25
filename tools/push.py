"""Push main to GitHub (public repo; owner, 2026-12-24: "Push automatically"; 2026-12-22: "push only the code to main, no clips").
Looks through every commit that is not there yet first and pushes nothing if one holds a review clip or picture, a key or a file over 50 MB.
    python tools/push.py [--dry]"""
import re, subprocess, sys

KEYS = re.compile(r"sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AIza[\w-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|_\|WARNING:-DO-NOT-SHARE"
                  r"|(?i:api[_-]?key|secret|password|token)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9+/_-]{24,}[\"']")
MEDIA = re.compile(r"^(qa|References)/|\.(mp4|webm|mov|gif)$", re.I)
NEW = "origin/main..main"


def git(*a, feed=None):
    return subprocess.run(["git", *a], input=feed, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout


git("fetch", "-q", "origin", "main")
behind, ahead = map(int, git("rev-list", "--left-right", "--count", "origin/main...main").split())
if behind:
    sys.exit(f"GitHub has {behind} commits that are not here: nothing pushed")
bad = sorted({f for f in git("log", "--name-only", "--diff-filter=AM", "--format=", NEW).splitlines() if MEDIA.search(f)})
bad += sorted({"key? " + m[0][:12] + "..." for x in git("log", "-p", "--no-color", "--format=", NEW).splitlines() if x.startswith("+") for m in KEYS.finditer(x)})
shas = "\n".join(x.split()[0] for x in git("rev-list", "--objects", NEW).splitlines())
bad += ["over 50 MB: " + x for x in git("cat-file", "--batch-check=%(objectsize) %(objectname)", feed=shas).splitlines() if int(x.split()[0]) > 50 * 2**20]
if bad:
    sys.exit("nothing pushed:\n  " + "\n  ".join(bad[:20]))
if ahead and "--dry" not in sys.argv:
    subprocess.run(["git", "push", "-q", "origin", "main"], check=True)
    git("fetch", "-q", "origin", "main")
    assert git("rev-parse", "origin/main") == git("rev-parse", "main"), "GitHub is not at the local main"
print(f"{ahead} commits {'would go' if '--dry' in sys.argv else 'pushed'}, GitHub at {git('rev-parse', '--short', 'origin/main').strip()}")
