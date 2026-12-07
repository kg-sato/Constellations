"""publish (S4): upload graded GLBs through tools/oc_upload.py and write assets/models/manifest.json.

  python tools/art/publish.py [--dry] [Name ...]      (default: every model in build_info.json)

A model uploads when its audit row is OK and its self-grade (assets/models/grades.json) is >= MIN_GRADE (7: PASS and
NEEDS_MESH_POLISH both beat the procedural fallback; the manifest carries grade + status so the coordinator can choose).
An unchanged GLB (same sha1 as its last upload, kept in assets/models/uploaded.json) is not uploaded again. A failed
upload is retried once; after that the manifest keeps the GLB with assetId null. The API key stays inside oc_upload.py.
"""
import hashlib, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jsonlock  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS = os.path.join(ROOT, "assets", "models")
MIN_GRADE = 7


def load(name, default):
    p = os.path.join(MODELS, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return default


def upload(path, name):
    for attempt in (1, 2):
        res = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "oc_upload.py"), path, "--name",
                              "Constellation_" + name, "--type", "Model"], capture_output=True, text=True, cwd=ROOT)
        lines = [ln for ln in res.stdout.strip().splitlines() if ln.startswith("{")]
        if res.returncode == 0 and lines:
            aid = json.loads(lines[-1]).get("assetId")
            if aid:
                return str(aid), None
        err = (res.stderr or res.stdout).strip().splitlines()
        print("  upload attempt %d failed: %s" % (attempt, err[-1][:200] if err else "no output"))
    return None, "upload failed twice"


def main(args):
    dry = "--dry" in args
    names = [a for a in args if not a.startswith("--")]
    info = load("build_info.json", {})
    audit = {r["name"]: r for r in load("audit_tris.json", {}).get("models", [])}
    grades = load("grades.json", {}).get("models", {})
    done = load("uploaded.json", {})
    manifest = {m["name"]: m for m in load("manifest.json", [])}
    for name in (names or list(info)):
        b, a, g = info[name], audit.get(name), grades.get(name)
        path = os.path.join(ROOT, b["file"])
        with open(path, "rb") as f:
            sha = hashlib.sha1(f.read()).hexdigest()
        grade = g["grade"] if g else None
        status = g["status"] if g else "UNGRADED"
        row = dict(name=name, kind=b["kind"], file=b["file"], assetId=None, tris=a["tris"] if a else b["tris"],
                   grade=grade, status=status, sizeStuds=b.get("sizeStuds"))
        if b.get("attachCFrame"):
            row["attachCFrame"] = b["attachCFrame"]  # [x, y, z] studs from the UpperTorso centre: CFrame.new(x, y, z)
        ok = a is not None and a["status"] == "OK" and grade is not None and grade >= MIN_GRADE
        prev = done.get(name)
        if not ok:
            print("SKIP %-22s audit=%s grade=%s" % (name, a and a["status"], grade))
        elif prev and prev.get("sha1") == sha and prev.get("assetId"):
            row["assetId"] = prev["assetId"]
            print("KEEP %-22s assetId=%s (unchanged GLB)" % (name, row["assetId"]))
        elif dry:
            print("WOULD UPLOAD %s" % name)
        else:
            aid, err = upload(path, name)
            row["assetId"] = aid
            if aid:
                done[name] = {"assetId": aid, "sha1": sha}
                print("UP   %-22s assetId=%s" % (name, aid))
            else:
                row["error"] = err
                print("FAIL %-22s %s" % (name, err))
        manifest[name] = row
        # parallel batch builders share these files: merge this row into the latest copy under the lock
        if name in done:
            jsonlock.update(os.path.join(MODELS, "uploaded.json"), lambda d, n=name: {**d, n: done[n]}, {})
        order = {k: i for i, k in enumerate(load("build_info.json", info))}
        jsonlock.update(os.path.join(MODELS, "manifest.json"),
                        lambda d, r=row: sorted({**{m["name"]: m for m in d}, r["name"]: r}.values(),
                                                key=lambda m: order.get(m["name"], 999)), [])
    final = load("manifest.json", [])
    print("manifest: %d model(s), %d with assetId" % (len(final), sum(1 for m in final if m.get("assetId"))))


if __name__ == "__main__":
    main(sys.argv[1:])
