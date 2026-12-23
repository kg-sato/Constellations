"""Open Cloud asset upload with the standard library only (no `requests`; it is not installed on this PC).
Same API and behaviour as ../../tools/upload_asset.py: POST https://apis.roblox.com/assets/v1/assets, then poll
/assets/v1/operations/{id}. Uploads are pre-approved by the owner (2026-10-28). The API key is read only from the
ROBLOX_API_KEY environment variable and is never printed or written.

  python tools/oc_upload.py <file> [--name N] [--desc D] [--type Model|Decal|Audio] [--user 872430111]

Prints one JSON line: {"file", "type", "assetId"} and appends it to assets/uploads.json.
Model (.glb .gltf .fbx .rbxm), Decal (.png .jpg), Audio (.mp3 .ogg .wav). UI images that must load in an
ImageLabel go through the coordinator's tools/img_upload.py instead (Decal ids fail in ImageLabels)."""
import argparse, json, os, sys, time, uuid, urllib.request, urllib.error, pathlib

TYPES = {
    ".fbx": ("Model", "model/fbx"), ".gltf": ("Model", "model/gltf+json"), ".glb": ("Model", "model/gltf-binary"),
    ".rbxm": ("Model", "model/x-rbxm"), ".png": ("Decal", "image/png"), ".jpg": ("Decal", "image/jpeg"),
    ".mp3": ("Audio", "audio/mpeg"), ".ogg": ("Audio", "audio/ogg"), ".wav": ("Audio", "audio/wav"),
}
ROOT = pathlib.Path(__file__).resolve().parents[1]
LOG = ROOT / "assets" / "uploads.json"


def call(url, key, data=None, ctype=None, method="GET"):
    req = urllib.request.Request(url, data=data, method=method, headers={"x-api-key": key})
    if ctype:
        req.add_header("Content-Type", ctype)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace")[:400]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--name")
    ap.add_argument("--desc", default="")
    ap.add_argument("--type")
    ap.add_argument("--user", default="872430111")
    a = ap.parse_args()
    ext = os.path.splitext(a.file)[1].lower()
    if ext not in TYPES:
        sys.exit(f"unsupported file type {ext}")
    kind, ctype = TYPES[ext]
    kind = a.type or kind
    key = os.environ.get("ROBLOX_API_KEY")
    if not key:
        sys.exit("ROBLOX_API_KEY is not set")
    blob = pathlib.Path(a.file).read_bytes()
    if len(blob) > 20 * 1024 * 1024:
        sys.exit("file over 20 MB")
    name = (a.name or pathlib.Path(a.file).stem)[:50]
    request = {"assetType": kind, "displayName": name, "description": a.desc,
               "creationContext": {"creator": {"userId": a.user}}}
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"request\"\r\n\r\n{json.dumps(request)}\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"{pathlib.Path(a.file).name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n").encode("utf-8") + blob + f"\r\n--{b}--\r\n".encode("utf-8")
    status, res = call("https://apis.roblox.com/assets/v1/assets", key, body, f"multipart/form-data; boundary={b}", "POST")
    if status >= 300:
        sys.exit(f"create failed: HTTP {status} {res}")
    op = (res.get("path") or res.get("operationId") or "").split("/")[-1]
    asset_id = None
    for _ in range(90):
        status, body2 = call(f"https://apis.roblox.com/assets/v1/operations/{op}", key)
        if body2.get("done"):
            asset_id = (body2.get("response") or {}).get("assetId")
            if not asset_id:
                sys.exit(f"operation finished without an asset id: {json.dumps(body2)[:300]}")
            break
        time.sleep(2)
    if not asset_id:
        sys.exit(f"timed out waiting for operation {op}")
    row = {"file": str(pathlib.Path(a.file).resolve().relative_to(ROOT)) if str(pathlib.Path(a.file).resolve()).startswith(str(ROOT)) else a.file,
           "type": kind, "assetId": asset_id, "name": name, "time": time.strftime("%Y-%m-%d %H:%M")}
    LOG.parent.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / "tools" / "art"))
    import jsonlock  # several uploads run at once: none may lose another's row
    jsonlock.update(str(LOG), lambda data: data + [row], [])
    print(json.dumps(row))


if __name__ == "__main__":
    main()
