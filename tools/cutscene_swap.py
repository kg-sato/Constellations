"""Edit mode (plan 2026-12-19, Aeolus' wind jars): upload the after-fall cutscene models (tools/art/aeolus.py,
wind_jar.py, crash_site.py output in assets/models/Cutscene), insert each into the open place and build
ReplicatedStorage.Assets.Cutscene.<Name>:

  Aeolus     the storm god on his cloud; string attribute "Poses" (the JSON poses table that
             src/client/Pets/CutsceneArt.luau reads), anchor Attachments (Face, Mouth, Jar1..3) on Root
  WindJar    the clay jar; its cracks unlit (SmoothPlastic, dark) until the game lights them; the model "Shards"
             (WindJarShards.glb, hidden) inside it; attribute "Jar" (crack stages, rarity colours, note)
  StormCloud the little storm cloud that holds a stolen pet (storyboards v3, 2026-12-20; tools/art/storm_cloud.py):
             its puffs, the Core glow (white until the game colours it), attribute "Cloud" (palette, anchors, window)
  CrashSite  the island; attribute "Dressing" (dressing table per section, roles, marble, note), section 1 applied,
             Root at the ground under the pile so Model:PivotTo(the set CFrame) places it
  StormMonster the after-fall villain (owner's v7, 2026-12-21; tools/art/storm_monster.py): Smile hidden, anchors
             (Core, Face, Mouth, Top, FistL, FistR) on Root, attribute "Monster" (palette, anchors, mouth, note)
  StormGiant, StormHand, FilmClouds   the fall film's big pieces (2026-12-21; tools/art/storm_film.py): the monster in
             round puffs, its open hand with finger joints, and the canyon's clouds (every piece with its own origin at
             the model's). Their meshes keep full detail at any distance (RenderFidelity Precise)

  python tools/cutscene_swap.py [Aeolus WindJar StormCloud CrashSite StormMonster ...]   (none = all)   --no-upload reuses the last logged asset id,
                                                             --upload-only uploads and logs without touching Studio

Same contract as the pets (tools/stud_pets_swap.py): an invisible 1x1x1 Root (PrimaryPart), one anchored MeshPart per
JSON part at CFrame.new(bbox_center_roblox) with attributes Kind, Motion, JointParent and a "Joint" Attachment at
pivot_roblox. The Root is 0.05 studs, so GetBoundingBox() of a jar ends at its foot. No TextureID anywhere, so
Part.Color tints the vertex colours. Glow parts are Neon in glow_color. A model already there that this script did not
install (a stand-in) moves to ServerStorage.QA_Keep.CutsceneStandIns. Refuses to install while Studio is in Play."""
import json, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = ROOT / "assets" / "models" / "Cutscene"
FILM = ["StormGiant", "StormHand", "FilmClouds"]
ORDER = ["Aeolus", "WindJar", "WindJarShards", "StormCloud", "CrashSite", "StormMonster"] + FILM   # the shards go into WindJar, so after it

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
local hidden = {}
for _, n in info.hidden or {} do hidden[n] = true end
local out = Instance.new("Model")
out.Name = info.name
local root
if not info.into then
	root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one * 0.05
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide, root.CanQuery, root.CanTouch, root.CastShadow = false, false, false, false
	local r = info.root or {0, 0, 0}
	root.CFrame = CFrame.new(r[1], r[2], r[3])
	root.Parent = out
	out.PrimaryPart = root
end
local rep = {}
for _, p in info.parts do
	local part = m:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	local c, pv = p.bbox_center_roblox, p.pivot_roblox
	part.CFrame = CFrame.new(c[1], c[2], c[3])
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = p.kind == "part"
	if info.precise then part.RenderFidelity = Enum.RenderFidelity.Precise end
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
	part.Transparency = if hidden[p.name] or info.into then 1 else 0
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
-- the jar's cracks: unlit until the game lights them (never hidden: they fill the clay)
for _, n in info.unlit or {} do
	local p = out:FindFirstChild(n)
	p.Material = Enum.Material.SmoothPlastic
	p.Color = rgb(info.unlit_color)
end
if info.unlit_color then out:SetAttribute("UnlitCrack", rgb(info.unlit_color)) end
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
-- the crash site wears section 1 until the game applies the landing's section
if info.dressing then
	local d, roles = info.dressing["1"], info.roles
	local function set(n, col, show)
		local p = out:FindFirstChild(n)
		if not p then return end
		if col then p.Color = rgb(col) end
		p.Transparency = if show == false then 1 else 0
	end
	for _, n in roles.Top do set(n, d.Top) end
	for _, n in roles.Rock do set(n, d.Rock) end
	for _, n in roles.Trim do set(n, d.Trim) end
	for _, n in roles.Mound do set(n, d.Mound) end
	for fam, names in roles.Cover do
		for i, n in names do set(n, if fam == d.Cover then d.CoverColors[i] else nil, fam == d.Cover) end
	end
	for _, n in roles.Dress do set(n, d.Show[n], d.Show[n] ~= nil) end
	for _, n in d.Neon or {} do out:FindFirstChild(n).Material = Enum.Material.Neon end
	out:SetAttribute("Section", 1)
end
out:SetAttribute("Rig", "Cutscene")
out:SetAttribute("AssetId", "__AID__")
if info.into then
	local host = cut:FindFirstChild(info.into)
	assert(host, "install " .. info.into .. " first")
	local old = host:FindFirstChild("Shards")
	if old then old:Destroy() end
	out.Name = "Shards"
	out.Parent = host
else
	local old = cut:FindFirstChild(info.name)
	if old and old:GetAttribute("Rig") ~= "Cutscene" then -- somebody's stand-in: keep it for rollback
		local keep = SS:FindFirstChild("QA_Keep") or Instance.new("Folder")
		keep.Name = "QA_Keep"
		keep.Parent = SS
		local f = keep:FindFirstChild("CutsceneStandIns") or Instance.new("Folder")
		f.Name = "CutsceneStandIns"
		f.Parent = keep
		local prev = f:FindFirstChild(info.name)
		if prev then prev:Destroy() end
		old.Parent = f
	elseif old then
		old:Destroy()
	end
	out.Parent = cut
end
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
    s = {"name": name, "parts": info["parts"], "hidden": info.get("hidden", []), "anchors": info.get("anchors", {}), "precise": name in FILM}
    if name == "Aeolus":
        s["attrs"] = {"Poses": json.dumps(info["poses"])}
    elif name == "WindJar":
        s["unlit"], s["unlit_color"] = info["crack_stages"], info["unlit_crack"]
        s["attrs"] = {"Jar": json.dumps({k: info[k] for k in ("crack_stages", "unlit_crack", "rarity_colors", "anchors",
                                                              "note")})}
    elif name == "StormCloud":
        s["attrs"] = {"Cloud": json.dumps({k: info[k] for k in ("palette", "rarity_colors", "anchors", "window", "note")})}
    elif name == "StormMonster":
        s["attrs"] = {"Monster": json.dumps({k: info[k] for k in ("palette", "anchors", "mouth", "note")})}
    elif name == "WindJarShards":
        s["into"] = "WindJar"
    elif name == "CrashSite":
        s["root"] = info["anchors"]["Root"]
        s["dressing"], s["roles"] = info["dressing"], info["roles"]
        s["attrs"] = {"Dressing": json.dumps({k: info[k] for k in ("dressing", "roles", "marble", "anchors", "note")})}
    return s


def main():
    args = sys.argv[1:]
    want = [a for a in args if not a.startswith("--")]
    names = [n for n in ORDER if not want or n in want or (n == "WindJarShards" and "WindJar" in want)]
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
