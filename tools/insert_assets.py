"""Coordinator only: insert uploaded meshes from assets/models/manifest.json into the open place and normalise them into
ReplicatedStorage.Assets.<Folder>.<Name> (tools/gates/normalize_asset.luau). Skips entries already in assets/models/inserted.json
with the same asset id.   python tools/insert_assets.py [name ...]   (no names = every new entry)"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402  (tools/studio.py: run / call)

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAN = ROOT / "assets" / "models" / "manifest.json"
DONE = ROOT / "assets" / "models" / "inserted.json"
NORM = (ROOT / "tools" / "gates" / "normalize_asset.luau").read_text(encoding="utf-8")


def main():
    only = set(sys.argv[1:])
    man = json.loads(MAN.read_text(encoding="utf-8"))
    done = json.loads(DONE.read_text(encoding="utf-8")) if DONE.exists() else {}
    print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                     'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for e in man:
        name, aid = e.get("name"), e.get("assetId")
        if not aid or (only and name not in only) or str(done.get(name, {}).get("assetId")) == str(aid):
            continue
        studio.run(f'local f = game:GetService("ServerStorage").AssetInbox local o = f:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                           "parentPath": "game.ServerStorage.AssetInbox"})
        print("insert", name, aid, "->", out[-300:])
        time.sleep(1)
        att = e.get("attachCFrame") or ""
        if isinstance(att, (list, tuple)):
            att = ",".join(str(x) for x in att)
        code = (NORM.replace("__SRC__", f"ServerStorage.AssetInbox.{name}").replace("__NAME__", name)
                .replace("__KIND__", e.get("kind", "Prop")).replace("__ASSETID__", str(aid))
                .replace("__TRIS__", str(e.get("tris", 0))).replace("__ATTACH__", str(att)))
        res = studio.run(code)
        print("normalize", name, "->", res[-300:])
        if res.strip().startswith("OK") or "OK " in res:
            done[name] = {"assetId": aid, "kind": e.get("kind"), "time": time.strftime("%Y-%m-%d %H:%M")}
            DONE.write_text(json.dumps(done, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
