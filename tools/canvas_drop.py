"""Put this pass's review cards on the Canvas Studio board (Documents/Roblox/tools/canvas-studio): copies new or changed
files from a card folder into the studio's drop folder (data/inbox). The open canvas page turns them into pending cards.
    python tools/canvas_drop.py [folder under qa]      (default: d19_canvas)
Card files: name.html = live sandbox (CONTROLS header), name.md = note, name.json = {"kind": "reference" | "capture",
"path": "<file inside Games/Constellation>", "title": "..."}. A file is dropped again only after it changed."""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
INBOX = ROOT.parents[1] / "tools" / "canvas-studio" / "data" / "inbox"
src = ROOT / "qa" / (sys.argv[1] if len(sys.argv) > 1 else "d19_canvas")
log = src / ".dropped.json"
seen = json.loads(log.read_text(encoding="utf-8")) if log.exists() else {}
INBOX.mkdir(parents=True, exist_ok=True)
for f in sorted(src.iterdir()):
    if f.suffix.lower() in (".html", ".md", ".json") and not f.name.startswith(".") and seen.get(f.name) != f.stat().st_mtime:
        shutil.copyfile(f, INBOX / f.name)
        seen[f.name] = f.stat().st_mtime
        print("dropped", f.name)
log.write_text(json.dumps(seen, indent=1), encoding="utf-8")
