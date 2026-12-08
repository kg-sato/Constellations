"""Coordinator only (Day 2 P3): upload the baked wing tiers (tools/art/wing_tiers.py output in assets/models/WingTiers),
insert each into the open place and stage it in ServerStorage.QA_Keep.WingTiers.<Id> with WingL / WingR placed against
an UpperTorso at the origin, ready for tools/gates/build_wings.luau.

  python tools/wing_tiers_swap.py [Id ...]        (no ids = all six)   add --no-upload to reuse the last logged asset id

Blender (+X left, -Y front, +Z up, origin UpperTorso centre) to UpperTorso space is (-x, z, y): measured on the spike 8
avatar (part_pivot WingL 3.06, 2.261, 2.11 -> torso-relative -3.06, 2.11, 2.261, no rotation)."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "WingTiers"
IDS = ["FeatherStarter", "PrismFeathers", "ThunderWings", "AeroJets", "LunarShards", "GalaxyWings"]

STAGE = """
local inbox = game:GetService("ServerStorage").AssetInbox
local m = inbox:FindFirstChild("__NAME__")
assert(m, "insert missing")
local keep = game:GetService("ServerStorage").QA_Keep
local f = keep:FindFirstChild("WingTiers") or Instance.new("Folder")
f.Name = "WingTiers"
f.Parent = keep
local old = f:FindFirstChild("__ID__")
if old then old:Destroy() end
local out = Instance.new("Model")
out.Name = "__ID__"
local piv = game:GetService("HttpService"):JSONDecode(__PIV__)
local rep = {}
for name, p in piv do
	local part = m:FindFirstChild(name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. name)
	part.CFrame = CFrame.new(-p[1], p[3], p[2])
	part.Anchored = true
	part.Parent = out
	table.insert(rep, string.format("%s size %.2f %.2f %.2f tex %s", name, part.Size.X, part.Size.Y, part.Size.Z, part.TextureID))
end
out:SetAttribute("AssetId", "__AID__")
out.Parent = f
m:Destroy()
return "OK " .. table.concat(rep, " | ")
"""


def last_id(glb):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    hits = [e for e in log if pathlib.Path(e.get("file", "")).name == glb.name and "WingTiers" in e.get("file", "")]
    return hits[-1]["assetId"] if hits else None


def main():
    args = sys.argv[1:]
    ids = [a for a in args if a in IDS] or IDS
    print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                     'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for tid in ids:
        glb = DIR / f"{tid}.glb"
        info = json.loads((DIR / f"{tid}.json").read_text(encoding="utf-8"))
        aid = last_id(glb) if "--no-upload" in args else None
        if not aid:
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)),
                                  "--name", f"Constellation_Wing_{tid}", "--desc", "Constellation wing tier (baked shell)"],
                                 capture_output=True, text=True, cwd=ROOT)
            line = [s for s in res.stdout.splitlines() if s.startswith("{")]
            if res.returncode or not line:
                print("UPLOAD FAILED", tid, res.stdout[-300:], res.stderr[-300:])
                continue
            aid = json.loads(line[-1])["assetId"]
        name = f"Tier_{tid}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                           "parentPath": "game.ServerStorage.AssetInbox"})
        print("insert", tid, aid, "->", str(out)[-200:])
        time.sleep(1)
        code = (STAGE.replace("__NAME__", name).replace("__ID__", tid).replace("__AID__", str(aid))
                .replace("__PIV__", studio.lstr(json.dumps(info["part_pivot"]))))
        print("stage", tid, "->", studio.run(code)[-400:])


if __name__ == "__main__":
    main()
