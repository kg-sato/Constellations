"""jsonlock (coordinator): cross-process lock + atomic read-modify-write for the shared assets/models/*.json files, so
parallel S4 batch builders (Blender's Python and system Python alike) never lose each other's rows.
    import jsonlock; jsonlock.update(path, lambda data: data, default)"""
import json, os, time


def update(path, fn, default):
    lock = path + ".lock"
    t0 = time.time()
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            if time.time() - t0 > 30:  # a killed holder left the lock behind; every update holds it for milliseconds
                try:
                    os.remove(lock)
                except OSError:
                    pass
                t0 = time.time()
            time.sleep(0.05)
    try:
        data = default
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        data = fn(data)
        tmp = "%s.tmp%d" % (path, os.getpid())
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        for attempt in range(20):  # Windows refuses the swap while a reader has the file open
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(0.05)
        return data
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


if __name__ == "__main__":  # self-check: 2 processes x 40 increments must give 80
    import subprocess, sys, tempfile
    p = os.path.join(tempfile.mkdtemp(), "t.json")
    if len(sys.argv) > 1:
        for _ in range(40):
            update(sys.argv[1], lambda d: {"n": d.get("n", 0) + 1}, {})
    else:
        procs = [subprocess.Popen([sys.executable, __file__, p]) for _ in range(2)]
        [x.wait() for x in procs]
        with open(p, encoding="utf-8") as f:
            n = json.load(f)["n"]
        print("jsonlock self-check", "OK" if n == 80 else "FAIL", n)
