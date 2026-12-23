"""Edit mode: upload the storm scenes' models (assets/models/Cutscene, from tools/art/storm_blocks.py and film_clouds.py), insert each
into the open place and build ReplicatedStorage.Assets.Cutscene.<Name> for src/client/Pets/CutsceneArt.luau:

  StormGiant   the villain; anchors (Core, Face, Mouth, Top, FistL, FistR) on Root
  StormHand    his open hand with finger joints; PalmTorn, TornRim = the palm with a hole through it
  StormCloud   the little storm cloud that holds a pet; attribute "Cloud" = its hollow's window
  FilmClouds   the clouds every film flies through, each piece with its own origin at the model's; W01.. = the wall he breaks
  FilmProps    fire and smoke in blocks, rock and its embers, thrown ground, what the storm throws in each section, the crash plain's
               hills and grass (tools/art/film_props.py)

  python tools/cutscene_swap.py [StormGiant ...]   (none = all)   --no-upload reuses the last logged asset id,
                                                   --upload-only uploads and logs without touching Studio

Same contract as the pets (tools/stud_pets_swap.py): an invisible 0.05 stud Root (PrimaryPart), one anchored MeshPart per JSON part at
CFrame.new(bbox_center_roblox) with attributes Kind, Motion, JointParent and a "Joint" Attachment at pivot_roblox. No TextureID
anywhere, so Part.Color tints the vertex colours. Glow parts are Neon in glow_color. Their meshes keep full detail at any distance.
Refuses to install while Studio is in Play."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "Cutscene"
ORDER = ["StormGiant", "StormHand", "StormCloud", "FilmClouds", "FilmProps"]

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local HttpService = game:GetService("HttpService")
local m = SS.AssetInbox:FindFirstChild("__INBOX__")
assert(m, "insert missing")
local assets = RS:FindFirstChild("Assets")
assert(assets, "ReplicatedStorage.Assets missing")
local cut = assets:FindFirstChild("Cutscene") or Instance.new("Folder")
cut.Name = "Cutscene"
cut.Parent = assets
local info = HttpService:JSONDecode(__INFO__)
local function rgb(c) return Color3.fromRGB(c[1], c[2], c[3]) end
local out = Instance.new("Model")
out.Name = info.name
local root = Instance.new("Part")
root.Name = "Root"
root.Size = Vector3.one * 0.05
root.Transparency = 1
root.Anchored = true
root.CanCollide, root.CanQuery, root.CanTouch, root.CastShadow = false, false, false, false
root.CFrame = CFrame.new()
root.Parent = out
out.PrimaryPart = root
local rep = {}
for _, p in info.parts do
	local part = m:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	local c, pv = p.bbox_center_roblox, p.pivot_roblox
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = p.kind == "part"
	part.RenderFidelity = Enum.RenderFidelity.Precise
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1)
	part.TextureID = ""
	if p.kind == "glow" and p.glow_color then
		part.Color = rgb(p.glow_color)
		part.Material = Enum.Material.Neon
	end
	for _, ch in part:GetChildren() do
		if ch:IsA("SurfaceAppearance") or ch:IsA("Attachment") then ch:Destroy() end
	end
	part.Transparency = 0
	part:SetAttribute("Kind", p.kind)
	part:SetAttribute("Motion", p.motion)
	if p.parent then part:SetAttribute("JointParent", p.parent) end
	local a = Instance.new("Attachment")
	a.Name = "Joint"
	a.Parent = part
	a.WorldPosition = Vector3.new(pv[1], pv[2], pv[3])
	part.Parent = out
	table.insert(rep, p.name)
end
-- anchors: Attachments on Root at their model-space points
for name, v in info.anchors or {} do
	local a = Instance.new("Attachment")
	a.Name = name
	a.Parent = root
	a.WorldPosition = Vector3.new(v[1], v[2], v[3])
end
for name, s in info.attrs or {} do
	out:SetAttribute(name, s)
end
out:SetAttribute("Rig", "Cutscene")
out:SetAttribute("AssetId", "__AID__")
local old = cut:FindFirstChild(info.name)
if old then old:Destroy() end
out.Parent = cut
m:Destroy()
local _, size = out:GetBoundingBox()
return string.format("OK %s: %d parts, box %.1fx%.1fx%.1f", out:GetFullName(), #rep, size.X, size.Y, size.Z)
"""


def last_id(glb):
    log = json.loads((ROOT / "assets" / "uploads.json").read_text(encoding="utf-8"))
    hits = [e for e in log if pathlib.Path(e.get("file", "")).name == glb.name and "Cutscene" in e.get("file", "")]
    return hits[-1]["assetId"] if hits else None


def spec(name, info):
    """what STAGE needs from a model's JSON"""
    s = {"name": name, "parts": info["parts"], "anchors": info.get("anchors", {})}
    if "window" in info:
        s["attrs"] = {"Cloud": json.dumps({"window": info["window"]})}
    return s


def main():
    args = sys.argv[1:]
    want = [a for a in args if not a.startswith("--")]
    names = [n for n in ORDER if not want or n in want]
    install = "--upload-only" not in args
    if install and studio.playing():
        raise SystemExit("Studio is in Play mode (someone may be playtesting): install refused, try again in Edit mode")
    if install:
        print(studio.run('local f = game:GetService("ServerStorage"):FindFirstChild("AssetInbox") or Instance.new("Folder") '
                         'f.Name = "AssetInbox" f.Parent = game:GetService("ServerStorage") return "inbox ok"'))
    for name in names:
        glb = DIR / f"{name}.glb"
        info = json.loads((DIR / f"{name}.json").read_text(encoding="utf-8"))
        aid = last_id(glb) if "--no-upload" in args else None
        if not aid:
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)),
                                  "--name", f"Constellation_Cutscene_{name}", "--desc",
                                  "Constellation after-fall cutscene model"], capture_output=True, text=True, cwd=ROOT)
            line = [s for s in res.stdout.splitlines() if s.startswith("{")]
            if res.returncode or not line:
                print("UPLOAD FAILED", name, res.stdout[-300:], res.stderr[-300:])
                continue
            aid = json.loads(line[-1])["assetId"]
        print("asset", name, aid)
        if not install:
            continue
        inbox = f"Cutscene_{name}"
        for attempt in range(4):
            studio.run(f'local o = game:GetService("ServerStorage").AssetInbox:FindFirstChild("{inbox}") '
                       f'if o then o:Destroy() end return "x"')
            out = studio.call("insert_asset", {"assetId": str(aid), "assetName": inbox, "assetType": "Model",
                                               "parentPath": "game.ServerStorage.AssetInbox"})
            ok = "yes" in studio.run(f'return game:GetService("ServerStorage").AssetInbox:FindFirstChild("{inbox}") '
                                     f'and "yes" or "no"')
            print("insert", name, aid, "attempt", attempt + 1, "->", "ok" if ok else str(out)[-200:])
            if ok:
                break
            time.sleep(12)          # a fresh upload can still be processing
        else:
            continue
        code = (STAGE.replace("__INBOX__", inbox).replace("__AID__", str(aid))
                .replace("__INFO__", studio.lstr(json.dumps(spec(name, info)))))
        print("stage", name, "->", studio.run(code)[-400:])


if __name__ == "__main__":
    main()
