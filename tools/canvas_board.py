"""Coordinator: keep this pass's review cards on the Canvas Studio board (Documents/Roblox/tools/canvas-studio, running at
127.0.0.1:4177) through its API. Replaces tools/canvas_drop.py's drop folder when the cards should also be arranged.
    python tools/canvas_board.py [folder under qa]      (default: d19_canvas)
    python tools/canvas_board.py --drop [folder]        only copy new or changed card files into the studio's drop folder
                                                        (data/inbox): an OPEN canvas page adds them itself, in a row under
                                                        the board, and nothing the owner is doing there is overwritten
What one run does: removes the studio's starter demo cards (a copy of the board is kept first), makes or updates one
card per card file (name.html = live sandbox with a CONTROLS header, name.md = note, name.json = {"kind": "reference" |
"capture", "path": "<file inside Games/Constellation>", "title": "..."}), lays the cards out in rows by the number in the
file name (00 start, 01-29 HUB, 30-49 UI, 50-69 TRAINING, 70-89 FIRST RUN) and wires references and BEFORE captures into
each row's note, and the note into its live cards and AFTER captures. Status, comment and slider values on a card are kept.
An open canvas page does not reload by itself: refresh it after a run, before changing anything on it."""
import json, pathlib, re, shutil, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
STUDIO = ROOT.parents[1] / "tools" / "canvas-studio"
API = "http://127.0.0.1:" + str(json.loads((STUDIO / "config.json").read_text(encoding="utf-8"))["port"])
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC = ROOT / "qa" / (ARGS[0] if ARGS else "d19_canvas")
DEMO = {"ref-lobby-01", "ref-lobby-07", "ref-ui-01", "ref-ui-05", "ref-ui-06", "note-pet", "note-shop", "sb-pet", "sb-shop",
        "cap-reveal", "cap-shop", "note-export", "lane-1", "lane-2", "lane-3", "lane-4", "lane-5"}
ROWS = [(0, "START HERE"), (1, "HUB"), (30, "UI LOCK"), (50, "TRAINING"), (70, "FIRST RUN")]  # first file number, lane title
SIZE = {"note": (340, 320), "reference": (320, 300), "capture": (470, 340), "sandbox": (860, 550)}
ORDER = {"note": 0, "reference": 1, "sandbox": 2, "capture": 3}
GAP, WRAP = 50, 5600  # studs between cards; a row wraps to a second line past this x


def http(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=None if body is None else json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def card(f):
    """(kind, data) of one card file."""
    text = f.read_text(encoding="utf-8")
    if f.suffix == ".html":
        m = re.search(r"<title>([^<]{1,80})</title>", text, re.I)
        return "sandbox", {"title": m.group(1).strip() if m else f.stem, "code": text}
    if f.suffix == ".md":
        m = re.search(r"^#{1,3}\s+(.{1,80})$", text, re.M)
        return "note", {"title": m.group(1).strip() if m else f.stem, "code": text}
    spec = json.loads(text)
    assert (ROOT / spec["path"]).exists(), f"{f.name}: no file {spec['path']}"
    return spec["kind"], {"title": spec["title"], "path": spec["path"]}


def drop():
    """Copy card files the board does not have yet (by title), or whose text changed, into the studio's inbox."""
    have = {n["data"].get("title"): n["data"].get("code") for n in http("GET", "/api/board")["nodes"]}
    inbox = STUDIO / "data" / "inbox"
    for f in sorted(SRC.iterdir()):
        if f.suffix in (".html", ".md", ".json") and not f.name.startswith("."):
            kind, data = card(f)
            if data["title"] not in have or (data.get("code") is not None and have[data["title"]] != data["code"]):
                shutil.copyfile(f, inbox / f.name)
                print("dropped", f.name)


def main():
    if "--drop" in sys.argv:
        return drop()
    board = http("GET", "/api/board")
    old = {n["id"]: n for n in board["nodes"]}
    gone = {i for i, n in old.items() if i in DEMO or n["data"].get("lineage") in DEMO}
    backup = ""
    if gone:  # cards are about to be removed: keep the board as it was
        backup = f"; backup board.before-canvas_board-{time.strftime('%Y%m%d-%H%M%S')}.json"
        shutil.copyfile(STUDIO / "data" / "board.json", STUDIO / "data" / backup[9:])
    by_title = {n["data"].get("title"): n for i, n in old.items() if i not in gone}  # cards an earlier drop made, found by title
    files = sorted(f for f in SRC.iterdir() if f.suffix in (".html", ".md", ".json") and not f.name.startswith("."))
    nodes, ours, taken = [], [], set()
    for f in files:
        kind, data = card(f)
        nid = "d19-" + re.sub(r"^d19-", "", f.stem)
        prev = old.get(nid) or by_title.get(data["title"])
        keep = {k: prev["data"][k] for k in ("status", "comment", "params", "summary", "editNote", "model", "lineage") if prev and k in prev["data"]}
        if prev:
            taken.add(prev["id"])
        data = {"status": "pending", "comment": "", **({"version": 1} if kind in ("sandbox", "note") else {}), **({"params": {}} if kind == "sandbox" else {}), **data, **keep}
        if f.name.startswith("d19-00"):
            data["exportTarget"] = True  # the start note carries the export block (counts and the export button)
        w, h = SIZE[kind]
        ours.append({"id": nid, "type": kind, "position": {"x": 0, "y": 0}, "width": w, "height": h if kind != "note" or not data.get("exportTarget") else 420, "data": data, "_n": int(re.search(r"d19-(\d+)", f.name).group(1))})
    # lay out: one block per row, notes first, then references, live cards, BEFORE captures, AFTER captures
    y, edges = 0, []
    for k, (first, title) in enumerate(ROWS):
        last = ROWS[k + 1][0] if k + 1 < len(ROWS) else 10**6
        row = [n for n in ours if first <= n["_n"] < last]
        if not row:
            continue
        row.sort(key=lambda n: (ORDER[n["type"]], "AFTER" in n["data"]["title"], n["_n"]))
        nodes.append({"id": f"d19-lane-{first}", "type": "lane", "position": {"x": 0, "y": y}, "data": {"title": title, "status": "pending", "comment": ""}})
        y += 110
        x, line_h = 0, 0
        for n in row:
            if x and x + n["width"] > WRAP:
                x, y = 0, y + line_h + GAP
                line_h = 0
            n["position"] = {"x": x, "y": y}
            x += n["width"] + GAP
            line_h = max(line_h, n["height"])
        y += line_h + 190
        note = next((n for n in row if n["type"] == "note" and not n["data"].get("exportTarget")), None)
        for n in row if note else []:
            if n is note:
                continue
            into = n["type"] == "reference" or "BEFORE" in n["data"]["title"]
            a, b = (n["id"], note["id"]) if into else (note["id"], n["id"])
            edges.append({"id": f"e-{a}-{b}", "source": a, "target": b})
    for n in ours:
        n.pop("_n")
    kept = [n for i, n in old.items() if i not in gone and i not in taken and not i.startswith("d19-")]  # the owner's own cards stay
    ids = {n["id"] for n in kept + nodes + ours}
    kept_edges = [e for e in board["edges"] if e["source"] in ids and e["target"] in ids and not e["id"].startswith("e-d19-")]
    http("PUT", "/api/board", {"version": 1, "nodes": kept + nodes + ours, "edges": kept_edges + edges})
    print(f"removed {len(gone)} demo cards, {len(ours)} Day 19 cards in {sum(1 for n in nodes if n['type'] == 'lane')} rows, {len(edges)} wires, {len(kept)} other cards kept{backup}")


if __name__ == "__main__":
    main()
