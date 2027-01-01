"""Edit mode: upload the hub films' sets (tools/art/film_sets.py output in assets/models/FilmSets) and build
ReplicatedStorage.Assets.FilmSets.<Model>, which src/client/Cine/Sets.luau clones. Run it under tools/studio_lock.py.

  python tools/film_sets_swap.py [Far Forge Fusion Hall Gift]  (no names = every pack)   --no-upload reuses the last id

Each run also makes FilmSets.Stone, CloudTile and GoldLeaf: SurfaceAppearances with the plain pictures vfx_stone, vfx_cloudtile and vfx_goldleaf
(tools/vfx_upload.py), because a script in the game may not give one its ColorMap. The Hall's statues sleep in the one, the films' great clouds
wear the other (Cine/CloudWall).

One asset per pack. Each model's WorldPivot is its own origin, named in film_sets.py. <Model>_Glow* parts are Neon and
<Model>_Tint* parts near white: the films give both their colours. Meshes with places for it (filmkit's stud) get the classic studs:
the pets' StudRelief over painted colours, the hub floor's see-through StudTile where a film sets the colour."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "FilmSets"

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local box = game:GetService("ServerStorage").AssetInbox:FindFirstChild("__NAME__")
assert(box, "insert missing")
local folder = RS.Assets:FindFirstChild("FilmSets") or Instance.new("Folder")
folder.Name = "FilmSets"
folder.Parent = RS.Assets
local rep = {}
for id, info in game:GetService("HttpService"):JSONDecode(__INFO__) do
	local cur = folder:FindFirstChild(id)
	if cur then
		cur:Destroy()
	end
	local out = Instance.new("Model")
	out.Name = id
	for name, p in info.parts do
		local part = box:FindFirstChild(name, true)
		assert(part and part:IsA("MeshPart"), "no MeshPart " .. name)
		assert(math.abs(part.Size.X - p.size[1]) < 0.1 + p.size[1] * 0.01, "size of " .. name .. ": " .. tostring(part.Size))
		part.CFrame = CFrame.new(p.centre[1], p.centre[2], p.centre[3])
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
		part.Material = if p.glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
		part.Color = Color3.new(1, 1, 1)
		if string.find(id, "King") or string.find(id, "ForgeSmith") or string.find(id, "ForgeArm") then -- giants near the lens: the engine's simpler copies fray at the edges
			part.RenderFidelity = Enum.RenderFidelity.Precise
		end
		if p.stud == "painted" then
			part.TextureID = "rbxassetid://__RELIEF__"
		elseif p.stud then -- a TextureID would hide the part's own colour, which the film sets
			local s = Instance.new("SurfaceAppearance")
			s.Name, s.ColorMap, s.AlphaMode, s.Parent = "Studs", "rbxassetid://__TILE__", Enum.AlphaMode.Overlay, part
		end
		part.Parent = out
	end
	out.WorldPivot = CFrame.new()
	out:SetAttribute("Tris", info.tris)
	out:SetAttribute("AssetId", "__AID__")
	out:SetAttribute("Pack", "__PACK__")
	out.Parent = folder
	table.insert(rep, id)
end
box:Destroy()
return "OK " .. table.concat(rep, " ")
"""

SKIN = r"""
local folder = game:GetService("ReplicatedStorage").Assets.FilmSets
local old = folder:FindFirstChild("__SKIN__")
if old then
	old:Destroy()
end
local s = Instance.new("SurfaceAppearance")
s.Name, s.ColorMap, s.AlphaMode = "__SKIN__", "__ID__", Enum.AlphaMode.Overlay
if "__GLOW__" ~= "" then -- light from inside: the film that wants it turns it up (Cine/CloudWall), a script in the game cannot set the picture itself
	s.EmissiveMaskContent, s.EmissiveStrength = Content.fromUri("__GLOW__"), 0
end
s.Parent = folder
return "OK __SKIN__ " .. s.ColorMap
"""


def last_id(glb):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    hits = [e for e in log if pathlib.Path(e.get("file", "")).name == glb.name and "FilmSets" in e.get("file", "")]
    return hits[-1]["assetId"] if hits else None


def picture(name):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    return str([e for e in log if e.get("file", "").startswith("assets/textures/" + name)][-1]["assetId"])


def upload(pack):
    glb = DIR / f"Set{pack}.glb"
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)), "--name", f"Constellation_FilmSet_{pack}",
                          "--desc", "Constellation film set, stud-voxel"], capture_output=True, text=True, cwd=ROOT)
    line = [s for s in res.stdout.splitlines() if s.startswith("{")]
    if res.returncode or not line:
        print("UPLOAD FAILED", pack, res.stdout[-300:], res.stderr[-300:])
        return None
    return json.loads(line[-1])["assetId"]


def stage(pack, aid, dm="Edit"):
    """builds the pack's models out of AssetInbox/FilmSet_<pack>; dm "Server" puts them into a running game (tools/film_lab.py)"""
    info = json.loads((DIR / f"Set{pack}.json").read_text(encoding="utf-8"))["models"]
    return studio.run(STAGE.replace("__NAME__", f"FilmSet_{pack}").replace("__AID__", str(aid)).replace("__PACK__", pack).replace("__RELIEF__", picture("StudRelief.png"))
                      .replace("__TILE__", picture("StudTile.png")).replace("__INFO__", studio.lstr(json.dumps(info))), dm)


def main():
    args = sys.argv[1:]
    packs = [a for a in args if not a.startswith("-")] or [p.stem[3:] for p in sorted(DIR.glob("Set*.json"))]
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is testing. Try again later.")
    print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                     'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for pack in packs:
        aid = (last_id(DIR / f"Set{pack}.glb") if "--no-upload" in args else None) or upload(pack)
        if not aid:
            continue
        name = f"FilmSet_{pack}"
        studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return "x"')
        for _ in range(4):  # a fresh upload can still be processing
            out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model", "parentPath": "game.ServerStorage.AssetInbox"})
            if '"status":"error"' not in str(out):
                break
            time.sleep(12)
        print("insert", pack, aid, "->", str(out)[-120:])
        time.sleep(1)
        print("stage", pack, "->", stage(pack, aid)[-300:])
    log = json.loads((ROOT / "assets" / "ui" / "uploads.json").read_text(encoding="utf-8"))
    for skin, name in (("Stone", "vfx_stone"), ("CloudTile", "vfx_cloudtile"), ("GoldLeaf", "vfx_goldleaf")):
        if name in log:
            print(studio.run(SKIN.replace("__ID__", log[name]["id"]).replace("__SKIN__", skin).replace("__GLOW__", log["vfx_cloudglow"]["id"] if skin == "CloudTile" else "")))


if __name__ == "__main__":
    main()
