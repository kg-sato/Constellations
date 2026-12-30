"""Edit mode: upload the pieces of the seven rarest reveal worlds (tools/art/reveal_worlds.py output in
assets/models/RevealWorlds) and build ReplicatedStorage.Assets.RevealWorlds.<World>.<Piece>, which
src/client/Pets/RevealWorlds/RareWorldKit.luau clones; upload their skies and pictures (tools/reveal_worlds_art.py output in
assets/reveal_worlds) and write the ids into src/client/Pets/RevealWorlds/RareWorldArt.luau. Run it under tools/studio_lock.py.

  python tools/reveal_worlds_install.py [World ...]     (none = those of the seven rarest worlds that changed since their last
                                                         upload, and their pictures; the packs of tools/art/reveal_sets.py share
                                                         the folder and are only taken when they are named)
  python tools/reveal_worlds_install.py pictures        only the skies and pictures that are new or changed (Rim<World> comes from tools/art/edge_pieces.py)

Each piece is a MeshPart with its turning point in the attribute Pivot (studs from the middle of its box) and, for the sky
panes, At and Dir. A piece of kind glow is Neon and keeps its vertex colours; kind tex takes its picture at run time."""
import hashlib
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import section_sky_upload as images  # noqa: E402
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "RevealWorlds"
LOG = DIR / "installed.json"
MINE = ("Stage", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret", "Ascended", "Primordial")
SKIES = ("Dawn", "Trails", "Night", "Hours", "Deep", "Prism", "Void", "Zenith", "Unlit", "FirstFire")
BORROWED = {"Solar": ROOT / "assets" / "sky_events" / "uploads.json"}  # painted and uploaded for the sky events
PICTURES = ("RoseGlass", "Galaxy", "Aurora", "Cracks", "StormPaneL", "StormPaneR", "Solar_Dn", "SunSign", "Swirl", *("Rim" + w for w in MINE[1:]))

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local box = game:GetService("ServerStorage").AssetInbox:FindFirstChild("__NAME__")
assert(box, "insert missing")
local root = RS.Assets:FindFirstChild("RevealWorlds") or Instance.new("Folder")
root.Name = "RevealWorlds"
root.Parent = RS.Assets
local old = root:FindFirstChild("__WORLD__")
if old then
	old:Destroy()
end
local out = Instance.new("Folder")
out.Name = "__WORLD__"
local n = 0
for _, p in game:GetService("HttpService"):JSONDecode(__INFO__) do
	local part = box:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	assert(math.abs(part.Size.X - p.size[1]) < 0.2 + p.size[1] * 0.01, "size of " .. p.name .. ": " .. tostring(part.Size))
	for _, c in part:GetChildren() do
		c:Destroy()
	end
	part.CFrame = CFrame.new()
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.RenderFidelity = Enum.RenderFidelity.Precise
	part.Material = if p.kind == "glow" then Enum.Material.Neon elseif p.kind == "glass" then Enum.Material.Glass else Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1)
	part.TextureID = ""
	part:SetAttribute("Pivot", Vector3.new(p.pivot[1], p.pivot[2], p.pivot[3]))
	if p.at then
		part:SetAttribute("At", Vector3.new(p.at[1], p.at[2], p.at[3] or 0))
	end
	if p.dir then
		part:SetAttribute("Dir", Vector2.new(p.dir[1], p.dir[2]))
	end
	part.Name = p.name
	part.Parent = out
	n += 1
end
out:SetAttribute("AssetId", "__AID__")
out.Parent = root
box:Destroy()
return "OK __WORLD__ " .. n
"""


ART = ROOT / "assets" / "reveal_worlds"
LUAU = ROOT / "src" / "client" / "Pets" / "RevealWorlds" / "RareWorldArt.luau"


def pictures():
    images.LOG = ART / "uploads.json"
    log = json.loads(images.LOG.read_text(encoding="utf-8")) if images.LOG.exists() else {}
    files = [f for f in [f"{s}_{f}.png" for s in SKIES for f in images.FACES] + [f"{p}.png" for p in PICTURES] if (ART / f).exists()]
    images.upload(ART, files, log, "tools/reveal_worlds_art.py, reveal worlds", images.LOG)
    ids = {}
    for s, f in BORROWED.items():
        ids |= {k[:-4]: v["id"] for k, v in json.loads(f.read_text(encoding="utf-8")).items() if k.startswith(s + "_")}
    want = len({*ids, *(f[:-4] for f in files)})
    ids |= {pathlib.Path(f).stem: v["id"] for f, v in log.items() if v.get("id") and f in files}  # last: Solar has a floor of ours
    skies = sorted({k[:-3] for k in ids if k[-3:] == "_Bk"})
    out = ["--!strict", "-- Written by tools/reveal_worlds_install.py from assets/reveal_worlds (painted by tools/reveal_worlds_art.py). Do not edit.",
           "-- Skies are in the order Bk Dn Ft Lf Rt Up.", "return {", "\tSky = {"]
    out += ['\t\t%s = { %s },' % (s, ", ".join('"rbxassetid://%s"' % ids.get(f"{s}_{f}", 0) for f in images.FACES)) for s in skies]
    out += ["\t},", "\tPicture = {"] + ['\t\t%s = "rbxassetid://%s",' % (k, v) for k, v in sorted(ids.items()) if "_" not in k] + ["\t},", "}", ""]
    LUAU.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print("pictures", len(ids), "of", want, flush=True)


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    todo = []
    for glb in sorted(DIR.glob("*.glb")):
        h = hashlib.md5(glb.read_bytes()).hexdigest()
        if glb.stem in names or (not names and glb.stem in MINE and log.get(glb.stem, {}).get("md5") != h):
            todo.append((glb, h))
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is testing. Try again later.")
    if todo:
        studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                   'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"')
    for glb, h in todo:
        world = glb.stem
        cur = log.get(world, {})
        aid = cur.get("assetId") if cur.get("md5") == h else None
        if not aid:
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)), "--name", f"Constellation_RevealWorld_{world}",
                                  "--desc", "Constellation reveal world pieces, voxel"], capture_output=True, text=True, cwd=ROOT)
            line = [s for s in res.stdout.splitlines() if s.startswith("{")]
            if res.returncode or not line:
                print("UPLOAD FAILED", world, res.stdout[-300:], res.stderr[-300:], flush=True)
                continue
            aid = json.loads(line[-1])["assetId"]
            log[world] = {"assetId": aid, "md5": h, "staged": False}
            LOG.write_text(json.dumps(log, indent=1))
        name = f"RevealWorld_{world}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        for _ in range(5):  # a fresh upload can still be processing
            out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model", "parentPath": "game.ServerStorage.AssetInbox"})
            if '"status":"error"' not in str(out):
                break
            time.sleep(12)
        time.sleep(1)
        info = json.loads(glb.with_suffix(".json").read_text(encoding="utf-8"))["pieces"]
        got = studio.run(STAGE.replace("__NAME__", name).replace("__WORLD__", world).replace("__AID__", str(aid)).replace("__INFO__", studio.lstr(json.dumps(info))))
        print("stage", world, aid, "->", got[-300:], flush=True)
        log[world]["staged"] = "OK " + world in got
        LOG.write_text(json.dumps(log, indent=1))
    if names in ([], ["pictures"]) and ART.exists():
        pictures()


if __name__ == "__main__":
    main()
