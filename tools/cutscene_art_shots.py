"""Edit mode (plan 2026-12-19, Aeolus' wind jars): photograph the installed after-fall art
(ReplicatedStorage.Assets.Cutscene, tools/cutscene_swap.py) for the review canvas. Builds a test-only stage in an empty
spot far from the map (Workspace.QA_CutsceneArt), poses, lights and dresses clones there, captures them with
screen_capture, removes the stage again and writes qa/canvas/1-rescue-loop/v5-art-{aeolus,jars,crash-site}.jpg with a
.json card each (raw captures in qa/cutscene_art/studio).
    python tools/cutscene_art_shots.py        (refuses while Studio is in Play)"""
import json, os, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "qa" / "cutscene_art" / "studio"
OUT = ROOT / "qa" / "canvas" / "1-rescue-loop"
POSES = ["Glare", "Puff", "Blow", "FistShake", "Laugh"]
ROW = [("unlit", "Common", 0), ("stage 1 Rare", "Rare", 1), ("stage 2 Epic", "Epic", 2),
       ("stage 3 Legendary", "Legendary", 3), ("uncorked Mythic", "Mythic", 3), ("shatter set", "Mythic", -1)]
SECTIONS = [1, 3, 9, 11]

STAGE = r"""
local RS = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local cut = RS.Assets.Cutscene
local old = workspace:FindFirstChild("QA_CutsceneArt")
if old then old:Destroy() end
local base
for _, c in { Vector3.new(9000, 2500, 9000), Vector3.new(-9000, 2500, 9000), Vector3.new(9000, 2500, -9000), Vector3.new(-9000, 2500, -9000) } do
	local ok, hits = pcall(function() return workspace:GetPartBoundsInBox(CFrame.new(c + Vector3.new(1850, 0, 0)), Vector3.new(4000, 700, 800)) end)
	if not ok or #hits == 0 then base = c break end -- (no spatial query in this datamodel: the first spot)
end
assert(base, "no empty spot for the stage")
local f = Instance.new("Folder")
f.Name = "QA_CutsceneArt"
f.Parent = workspace
local views = {}
local function view(name, eye, look)
	views[name] = { eye = { eye.X, eye.Y, eye.Z }, look = { look.X, look.Y, look.Z } }
end
local function rgb(c) return Color3.fromRGB(c[1], c[2], c[3]) end

-- Aeolus in each pose (the pose math of src/client/Pets/CutsceneArt.luau)
local aeolus = cut.Aeolus
local poses = HttpService:JSONDecode(aeolus:GetAttribute("Poses"))
local ALT = { Eyes = "eyes", EyesShut = "eyes", Mouth = "mouth", MouthPuff = "mouth", MouthBlow = "mouth", MouthLaugh = "mouth", MouthGrit = "mouth" }
for i, name in __POSES__ do
	local place = CFrame.new(base + Vector3.new((i - 1) * 160, 0, 0))
	local m = aeolus:Clone()
	m.Parent = f
	local parts, rest, J, parent = {}, {}, {}, {}
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p:FindFirstChild("Joint") then
			table.insert(parts, p)
			rest[p] = p.CFrame
			J[p.Name] = p.Joint.WorldPosition
			parent[p.Name] = p:GetAttribute("JointParent")
		end
	end
	local pose = poses[name]
	local T = {}
	local function TT(n, depth)
		if T[n] then return T[n] end
		if depth > 30 or not J[n] then return CFrame.identity end
		local a = pose.joints[n] or { 0, 0, 0 }
		local pT = if parent[n] then TT(parent[n], depth + 1) else CFrame.identity
		local d = Vector3.new(a[4] or 0, a[5] or 0, a[6] or 0)
		T[n] = pT * CFrame.new(J[n] + d) * CFrame.Angles(math.rad(a[1]), math.rad(a[2]), math.rad(a[3])) * CFrame.new(-J[n])
		return T[n]
	end
	for _, p in parts do
		local t = TT(p.Name, 0)
		local puff = tonumber(pose.puff) or 1
		if p.Name == "Cheeks" and puff ~= 1 then
			local r = rest[p]
			p.Size *= puff
			p.CFrame = place * t * CFrame.new(J.Cheeks + (r.Position - J.Cheeks) * puff) * r.Rotation
		else
			p.CFrame = place * t * rest[p]
		end
		local alt = ALT[p.Name]
		if alt then
			p.Transparency = if p.Name == pose[alt] then 0 else 1
		elseif p.Name == "Lightning" then
			p.Transparency = if name == "FistShake" then 0 else 1
		end
	end
	m.Root.CFrame = place
	view("aeolus_" .. name, place * Vector3.new(-10, 25, -44), place * Vector3.new(0, 21, 0))
end

-- the crash site dressed for a section (the install's rule, tools/cutscene_swap.py)
local site = cut.CrashSite
local dress = HttpService:JSONDecode(site:GetAttribute("Dressing"))
local function siteAt(pos, id)
	local m = site:Clone()
	m.Parent = f
	m:PivotTo(CFrame.new(pos))
	local d, roles = dress.dressing[tostring(id)], dress.roles
	local function set(n, col, show)
		local p = m:FindFirstChild(n)
		if not p then return end
		if col then p.Color = rgb(col) end
		p.Transparency = if show == false then 1 else 0
	end
	for _, n in roles.Top do set(n, d.Top) end
	for _, n in roles.Rock do set(n, d.Rock) end
	for _, n in roles.Trim do set(n, d.Trim) end
	for _, n in roles.Mound do set(n, d.Mound) end
	for fam, names in roles.Cover do
		for k, n in names do set(n, if fam == d.Cover then d.CoverColors[k] else nil, fam == d.Cover) end
	end
	for _, n in roles.Dress do set(n, d.Show[n], d.Show[n] ~= nil) end
	for _, n in d.Neon or {} do m:FindFirstChild(n).Material = Enum.Material.Neon end
	return m
end

-- a wind jar: rarity colour on the first `stage` cracks; stage -1 = the shards pushed apart
local jar = cut.WindJar
local jinfo = HttpService:JSONDecode(jar:GetAttribute("Jar"))
local function jarAt(cf, rarity, stage, uncork)
	local m = jar:Clone()
	m.Parent = f
	m:PivotTo(cf)
	local col = rgb(jinfo.rarity_colors[rarity])
	for k, n in jinfo.crack_stages do
		local p = m:FindFirstChild(n)
		if k <= stage or stage < 0 then
			p.Material = Enum.Material.Neon
			p.Color = col
		end
	end
	if uncork then
		local c = m.Cork
		local j = c.Joint.WorldPosition
		c.CFrame = CFrame.new(j + cf.UpVector * 1.0) * CFrame.Angles(0, 0, math.rad(28)) * CFrame.new(-j) * c.CFrame
	end
	if stage < 0 then
		for _, n in { "Body", "Cork", "Crack1", "Crack2", "Crack3" } do m[n].Transparency = 1 end
		local centre = cf * Vector3.new(0, 1.15, 0)
		for _, s in m.Shards:GetChildren() do
			if s:IsA("BasePart") then
				s.Transparency = 0
				local dir = s.Position - centre
				s.CFrame = s.CFrame + (if dir.Magnitude > 0.01 then dir.Unit else Vector3.yAxis) * 0.75
			end
		end
	end
	return m
end

-- the pick shot: section 1, three jars lit Common / Rare / Legendary at their anchors, facing the camera
-- (each scene sits along X, so the cameras, which look along Z, see none of the others)
local sp = base + Vector3.new(1600, 0, 0)
local s1 = siteAt(sp, 1)
local cam, aim = s1.Root.CamPick.WorldPosition, s1.Root.PickAim.WorldPosition
for k, r in { "Common", "Rare", "Legendary" } do
	local at = s1.Root["Jar" .. k].WorldPosition
	jarAt(CFrame.lookAt(at, Vector3.new(cam.X, at.Y, cam.Z)), r, 3, false)
end
view("jars_pick", cam, aim)

-- the jar row on a test floor: unlit, the stages, uncorked, the shatter set
local rowAt = base + Vector3.new(2400, 0, 0)
local floor = Instance.new("Part")
floor.Name = "QAFloor"
floor.Anchored = true
floor.Size = Vector3.new(60, 1, 30)
floor.CFrame = CFrame.new(rowAt - Vector3.new(0, 0.5, -6))
floor.Color = Color3.fromRGB(110, 210, 70)
floor.Material = Enum.Material.SmoothPlastic
floor.TopSurface = Enum.SurfaceType.Smooth
floor.Parent = f
for k, r in __ROW__ do
	local x = ((#__ROW__ + 1) / 2 - k) * 4.2 -- the camera looks along +Z, so +X is screen left
	jarAt(CFrame.new(rowAt + Vector3.new(x, 0, 0)), r[2], r[3], r[1] == "uncorked Mythic")
end
view("jars_row", rowAt + Vector3.new(0, 4.2, -14.5), rowAt + Vector3.new(0, 1.2, 0))

-- the site in several sections, from high and to the side
for k, id in __SECTIONS__ do
	local pos = base + Vector3.new(3200 + (k - 1) * 160, 0, 0)
	siteAt(pos, id)
	view("site_" .. id, pos + Vector3.new(-26, 22, 38), pos + Vector3.new(1, -3, -2))
end
return HttpService:JSONEncode(views)
"""


def lua_list(xs):
    return "{ " + ", ".join(lua_val(x) for x in xs) + " }"


def lua_val(x):
    if isinstance(x, (list, tuple)):
        return lua_list(x)
    if isinstance(x, str):
        return json.dumps(x)
    return str(x)


def capture(name, v):
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f"{name}.png"
    os.environ["STUDIO_SHOT"] = str(path)
    for _ in range(2):  # twice: the first frame after a camera jump can miss streamed meshes
        r = studio.call("screen_capture", {"capture_id": name, "camera_position": v["eye"],
                                           "look_at_position": v["look"], "datamodel_type": "Edit"})
    print(name, str(r)[-80:], flush=True)
    return Image.open(path).convert("RGB")


def font(size):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def crop(im, aspect):
    """the centre of a capture at width/height = aspect"""
    w, h = im.size
    cw = min(w, int(h * aspect))
    ch = int(cw / aspect)
    return im.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2))


def sheet(panels, cols, cell, title, path):
    """panels: [(image, label)] in a grid of `cols`, each cell (w, h) plus a label strip"""
    rows = (len(panels) + cols - 1) // cols
    lab, head = 54, 80
    W, H = cols * cell[0], head + rows * (cell[1] + lab)
    out = Image.new("RGB", (W, H), (24, 26, 38))
    d = ImageDraw.Draw(out)
    d.text((24, 18), title, fill=(240, 240, 250), font=font(36))
    for i, (im, label) in enumerate(panels):
        x, y = (i % cols) * cell[0], head + (i // cols) * (cell[1] + lab)
        out.paste(im.resize(cell, Image.LANCZOS), (x, y))
        d.text((x + 16, y + cell[1] + 10), label, fill=(230, 232, 245), font=font(28))
    out.save(path, quality=90)
    print("wrote", path.relative_to(ROOT), out.size)


def card(stem, title):
    (OUT / f"{stem}.json").write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/1-rescue-loop/{stem}.jpg",
                                                  "title": title}), encoding="utf-8")


def main():
    if studio.playing():
        raise SystemExit("Studio is in Play mode (someone may be playtesting): captures refused, try again in Edit mode")
    subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], cwd=ROOT)
    code = (STAGE.replace("__POSES__", lua_list(POSES)).replace("__ROW__", lua_list(ROW))
            .replace("__SECTIONS__", lua_list(SECTIONS)))
    try:
        res = studio.run(code)
        views = json.loads(res[res.index("{"):res.rindex("}") + 1])
        OUT.mkdir(parents=True, exist_ok=True)
        shots = {n: capture(n, v) for n, v in views.items()}
    finally:
        print("cleanup", studio.run('local f = workspace:FindFirstChild("QA_CutsceneArt") if f then f:Destroy() end '
                                    'return "stage removed"')[-60:])
    sheet([(crop(shots["aeolus_" + p], 0.9), p) for p in POSES], 5, (540, 600),
          "Aeolus (installed art, Studio Edit mode): his five poses", OUT / "v5-art-aeolus.jpg")
    card("v5-art-aeolus", "v5 \u00b7 Art: Aeolus, five poses (Glare, Puff, Blow, FistShake, Laugh)")
    pick = crop(shots["jars_pick"], 16 / 9)
    row = crop(shots["jars_row"], 16 / 9)
    sheet([(pick, "pick shot: Common, Rare, Legendary jars lit at their anchors (section 1)"),
           (row, "unlit, stage 1 Rare, stage 2 Epic, stage 3 Legendary, uncorked Mythic, shatter set")], 1, (1440, 810),
          "Wind jars (installed art): rarity glows and crack stages", OUT / "v5-art-jars.jpg")
    card("v5-art-jars", "v5 \u00b7 Art: wind jars lit by rarity, crack stages, cork, shatter set")
    names = {1: "Breeze Valley", 3: "Thunder Spire", 9: "Cyber Mothership", 11: "Mount Olympus"}
    sheet([(crop(shots[f"site_{s}"], 4 / 3), f"{s} {names.get(s, '')}") for s in SECTIONS], 2, (960, 720),
          "Crash site (installed art): one island, dressed per section", OUT / "v5-art-crash-site.jpg")
    card("v5-art-crash-site", "v5 \u00b7 Art: crash site dressed for sections 1, 3, 9, 11")


if __name__ == "__main__":
    main()
