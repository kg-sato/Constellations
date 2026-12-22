"""Coordinator only (Day 7): upload the reveal VFX textures in assets/textures/vfx/ (tools/art/vfx_textures.py --day7,
listed in assets/textures/vfx/manifest.json) through Studio's upload_image, the same route as tools/ui_upload.py, and
merge their ids into the shared UI upload log (assets/ui/uploads.json) and src/shared/UI/UIAssetIds.luau. The reveal
code (RevealStage, PetVFX) reads them from UIAssetIds and keeps its Part-based effects while a name is missing.
Unchanged files (size + mtime) are skipped. A later tools/ui_upload.py run keeps these ids: it regenerates
UIAssetIds.luau from the same log.
    python tools/vfx_upload.py [name ...]"""
import json, pathlib, re, socket, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from ui_upload import LOG, write  # noqa: E402  its writer adds only our rows, also while another upload runs

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "textures" / "vfx"


def main():
    only = set(sys.argv[1:])
    man = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    todo = []
    for e in man:
        f = SRC / e["file"]
        if not f.exists() or (only and e["name"] not in only):
            continue
        stamp = f"{f.stat().st_size}:{int(f.stat().st_mtime)}"
        if log.get(e["name"], {}).get("stamp") == stamp and log[e["name"]].get("id"):
            continue
        todo.append((e["name"], e["file"], stamp))
    print("to upload:", len(todo))
    if todo:
        s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
        srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(SRC)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            time.sleep(1.5)
            for i in range(0, len(todo), 5):  # the flipbooks are ~0.5 MB each: small batches keep each Studio call short
                chunk = todo[i:i + 5]
                urls = {f"http://127.0.0.1:{port}/{file}": (name, stamp) for name, file, stamp in chunk}
                res = studio.call("upload_image", {"imagePaths": list(urls)})
                for url, (name, stamp) in urls.items():
                    m = re.search(re.escape(url) + r'"\s*:\s*"(rbxassetid://\d+)"', res)
                    if m:
                        write({name: {"id": m.group(1), "stamp": stamp, "time": time.strftime("%Y-%m-%d %H:%M")}})
                        print("ok", name, m.group(1))
                    else:
                        print("FAILED", name, res[-200:])
        finally:
            srv.terminate()
    print("ids:", write({}))


if __name__ == "__main__":
    main()
