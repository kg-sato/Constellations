"""Coordinator only (Studio Edit): upload voxel corridor props (tools/art/sky_props2.py) and swap them in.
  python tools/vox_install.py <Name ...>        no names = every GLB in assets/models/Vox/corridor
Upload: tools/oc_upload.py (logs the id in assets/uploads.json). Swap: tools/vox_swap.py (backup, normalise, log). A name
whose GLB has not changed since its last swap is skipped. Afterwards: python tools/build_world.py Corridor."""
import hashlib, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "models" / "Vox" / "corridor"
DONE = SRC / "installed.json"


def run(*argv):
    r = subprocess.run([sys.executable, *argv], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=400)
    return (r.stdout + r.stderr).strip()


done = json.loads(DONE.read_text(encoding="utf-8")) if DONE.exists() else {}
failed = []
for name in sys.argv[1:] or sorted(p.stem for p in SRC.glob("*.glb")):
    glb = SRC / (name + ".glb")
    sha = hashlib.sha1(glb.read_bytes()).hexdigest()
    if done.get(name, {}).get("sha") == sha:
        print("same   ", name)
        continue
    out = run("tools/oc_upload.py", str(glb), "--name", "Constellation " + name)
    m = re.search(r'"assetId": "?(\d+)', out)
    if not m:
        print("UPLOAD FAILED", name, out[-300:], flush=True)
        failed.append(name)
        continue
    out = run("tools/vox_swap.py", name, m.group(1), "CorridorProp")
    good = "tagged" in out and "missing" not in out
    print("ok     " if good else "SWAP FAILED", name, m.group(1), out.splitlines()[-1][-160:] if good else out[-600:], flush=True)
    if not good:
        failed.append(name)
        continue
    done[name] = {"sha": sha, "assetId": m.group(1)}
    DONE.write_text(json.dumps(done, indent=1), encoding="utf-8")
print("failed", failed)
