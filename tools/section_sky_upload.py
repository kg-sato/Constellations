"""Coordinator only, Edit mode: upload the nine section skyboxes (tools/section_sky.py output in assets/sky_sections) and
the shared stud tile (assets/textures/StudRelief.png) through Studio's upload_image (Image ids). Skips files whose
size + mtime are unchanged. Writes assets/sky_sections/uploads.json, appends new ids to assets/uploads.json and prints
the Luau table for src/client/Flight/EventSky.luau.
    python tools/section_sky_upload.py
    python tools/section_sky_upload.py BreezeValley ...   only these skies (the films' and events' too: section_sky.HOME has their
                                                          folders, each with its own uploads.json): a face that got a new id
                                                          has it put in place of the old one in every script that uses it"""
import json, pathlib, re, socket, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from section_sky import HOME  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKY = ROOT / "assets" / "sky_sections"
LOG = SKY / "uploads.json"
MAIN = ROOT / "assets" / "uploads.json"
SKIES = ["BreezeValley", "RainbowCloudlands", "ThunderSpire", "StarlightOrbit", "LunarCrater", "ZodiacNebula",
         "MarsMagmaCore", "SaturnianIceRings", "CyberMothership", "EventHorizon", "MountOlympus", "AstralPantheon",
         "ChronoSanctum", "WorldTree", "StarseaLagoon", "FirstLight"]
FACES = ["Bk", "Dn", "Ft", "Lf", "Rt", "Up"]


def serve(folder):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(folder)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    return srv, port


def upload(folder, files, log, note, to=LOG):
    todo = []
    for f in files:
        p = folder / f
        stamp = f"{p.stat().st_size}:{int(p.stat().st_mtime)}"
        if log.get(f, {}).get("stamp") != stamp or not log[f].get("id"):
            todo.append((f, stamp))
    if not todo:
        return
    srv, port = serve(folder)
    main = json.loads(MAIN.read_text(encoding="utf-8"))
    try:
        for i in range(0, len(todo), 6):
            chunk = todo[i:i + 6]
            urls = {f"http://127.0.0.1:{port}/{f}": (f, stamp) for f, stamp in chunk}
            res = studio.call("upload_image", {"imagePaths": list(urls)})
            for url, (f, stamp) in urls.items():
                m = re.search(re.escape(url) + r'"\s*:\s*"rbxassetid://(\d+)"', res)
                if m:
                    log[f] = {"id": m.group(1), "stamp": stamp, "time": time.strftime("%Y-%m-%d %H:%M")}
                    main.append({"file": f"{folder.relative_to(ROOT).as_posix()}/{f} ({note})", "type": "Image", "assetId": m.group(1),
                                 "note": "uploaded via Studio upload_image " + time.strftime("%Y-%m-%d")})
                    print("ok", f, m.group(1), flush=True)
                else:
                    print("FAILED", f, res[-200:], flush=True)
            to.write_text(json.dumps(log, indent=1), encoding="utf-8")
            MAIN.write_text(json.dumps(main, indent=1), encoding="utf-8")
    finally:
        srv.terminate()


def some(skies):
    new = {}
    for s in skies:
        folder = ROOT / "assets" / HOME.get(s, "sky_sections")
        to = folder / "uploads.json"
        log = json.loads(to.read_text(encoding="utf-8")) if to.exists() else {}
        files = [f"{s}_{f}.png" for f in FACES]
        old = {f: log.get(f, {}).get("id") for f in files}
        upload(folder, files, log, "tools/section_sky.py, skybox face", to)
        print(s, '= { "' + '", "'.join(log[f]["id"] for f in files if f in log) + '" }', "-- Bk Dn Ft Lf Rt Up")
        new |= {old[f]: log[f]["id"] for f in files if old[f] and log[f]["id"] != old[f]}
    for p in (ROOT / "src").rglob("*.luau"):
        raw = p.read_bytes().decode("utf-8")
        text = re.sub(r"\d{12,}", lambda m: new.get(m[0], m[0]), raw)
        if text != raw:
            p.write_bytes(text.encode("utf-8"))
            print("ids changed in", p.relative_to(ROOT).as_posix())
    print(len(new), "new ids")


def main():
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    if sys.argv[1:]:
        return some(sys.argv[1:])
    upload(SKY, [f"{s}_{f}.png" for s in SKIES for f in FACES], log, "tools/section_sky.py, Day 4 section skybox face")
    upload(ROOT / "assets" / "textures", ["CheckerStud.png", "StudTile.png"], log, "tools/art/stud_floor.py, Day 9 floor studs")
    floor = ROOT / "assets" / "textures" / "uploads.json"  # tools/build_world.py passes these to the WorldBuilder
    floor.write_text(json.dumps({k: f"rbxassetid://{log[k + '.png']['id']}" for k in ("CheckerStud", "StudTile")}, indent=1), encoding="utf-8")
    upload(ROOT / "assets" / "textures", ["StudRelief.png"], log, "tools/art/stud_texture.py, Day 4 stud tile for pets and wings")
    for s in SKIES:
        ids = [log.get(f"{s}_{f}.png", {}).get("id", "MISSING") for f in FACES]
        print(f'\t{s} = {{ "' + '", "'.join(ids) + '" },')
    print("StudRelief", log.get("StudRelief.png", {}).get("id"))


if __name__ == "__main__":
    main()
