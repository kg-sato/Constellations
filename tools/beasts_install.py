"""Puts the creatures of tools/art/beasts (<folder>/<Id>.glb and .json) into the open place, Edit mode only. tools/creature_shapes.py does this and all that
comes before it in one go.
    python tools/studio_lock.py <name> -- python tools/beasts_install.py <Id ...|all> [again] [from=<folder>] [upload]
all = every finished creature but those in HOLD. A creature whose files have not changed since the last time is skipped (a hash on its template in the
place, and in assets/models/Beasts/ids.json for the upload); again = also those. upload = only sends the files to Roblox, four at
a time; that needs no Studio, so do it before you queue for the lock. Prints INSTALLED, same or FAILED for each and ends with
exit 1 when one failed. from = the models of another look with the same parts, e.g. from=assets/models/BeastsMix (docs/MIX_LOOK.md); without it the look in
the game (GAME in tools/creature_bones.py). All looks keep their uploads, so going back costs nothing. Its Footprint in PetsConfig is written too, and
PetsConfig, WingFolds and FusionWays (where he stands on it in a merge) are synced.

ReplicatedStorage.Assets.Pets.<Id>: an invisible Root at the feet (front -Z) and one MeshPart per JSON part. The template already has its
size in the game (JSON game_height), so scale 1 is the size Normal. Attributes of the model: Rig "Creature", GameHeight, SeatY (where a
rider stands), SeatAhead (how far before its middle, if not there), AssetId, Hash. Of a part: Kind (part / face / glow / lid), Motion, JointParent (PetVisualController.motionCF), and an
Attachment "Joint" at its hinge. Of an eye: LookRight, LookUp (how far it can slide, Pets/PetEyes). An Attachment "Fx_<name>" marks each place an effect comes from (JSON emit), its front the creature's.
Parts and lids carry the stud tile or, if the JSON says uv "mottle ...", the mottled picture (docs/VOXEL_LOOK.md); a glow is Neon in its colour, a lid is
invisible until the blink. Assets.PetsSkin: the mottling as a SurfaceAppearance, for the rare colours, whose tint a TextureID would hide.
Assets.PetsGrey.<Id>: the same shapes in greys, for the rare colours (PetVisualController.applyMutation).
Assets.PetsFar.<Id> and PetsGrey.<Id>Far: its far twin, one mesh and one for what glows (made by tools/art/beast_far.py, run that first)."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import creature_bones  # noqa: E402
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DIR = creature_bones.look()
FAR = DIR / "far"
IDS = ROOT / "assets/models/Beasts/ids.json"    # Id -> { hash of an uploaded file: its asset id }, of all looks
CONFIG = ROOT / "src" / "shared" / "Config" / "PetsConfig.luau"
HOLD = set("".split())   # Ids here are neither uploaded nor installed: models whose look is not cleared yet (docs/CREATURE_BRIEF.md, last section)
ONE = threading.Lock()
STUD = "rbxassetid://85038186601744"            # assets/textures/StudRelief.png
MOTTLE = "rbxassetid://124936630027888"         # tools/art/beasts_voxel/mottle.png
SKIN = "rbxassetid://133057424518298"           # the same mottling as black with alpha


def picture(d, plain=STUD):
    return MOTTLE if d.get("uv", "").startswith("mottle") else plain


STAGE = r"""
local RS, SS = game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
local info = game:GetService("HttpService"):JSONDecode(__INFO__)
local m = SS.AssetInbox:FindFirstChild("Beast_" .. info.id)
assert(m, "the upload did not come in")
local k = info.k
local function v(p) return Vector3.new(p[1], p[2], p[3]) * k end
local function plain(part)
	for _, c in part:GetChildren() do
		c:Destroy()
	end
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
end
local out = Instance.new("Model")
out.Name = info.id
local root = Instance.new("Part")
root.Name, root.Size, root.Transparency, root.CFrame = "Root", Vector3.one * 0.2, 1, CFrame.identity
plain(root)
root.CastShadow, root.Parent = false, out
out.PrimaryPart = root
-- the joints inside a wing, a tail, a tentacle (tools/creature_bones.py): the first bone stays with its part and carries the others
local chains = {}
for _, p in info.parts do
	if p.bones then
		local part, b = m:FindFirstChild(p.name, true), m:FindFirstChild(p.name .. "_0", true)
		assert(part and b and b:IsA("Bone"), "no bones in " .. p.name)
		chains[p.name] = { b, part.CFrame:ToObjectSpace(b.WorldCFrame) }
	end
end
for name, c in chains do
	c[1].Parent = nil
end
for _, p in info.parts do
	local part = m:FindFirstChild(p.name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. p.name)
	plain(part)
	part.Size *= k
	part.CFrame = CFrame.new(v(p.bbox_center_roblox))
	part.CastShadow = p.kind == "part"
	part.Material, part.Color = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1)
	if p.glow_color then
		part.Material, part.Color = Enum.Material.Neon, Color3.fromRGB(p.glow_color[1], p.glow_color[2], p.glow_color[3])
	end
	part.TextureID = if p.kind == "part" or p.kind == "lid" then "__STUD__" else ""
	part.Transparency = if p.kind == "lid" then 1 else 0
	part:SetAttribute("Kind", p.kind)
	part:SetAttribute("Motion", p.motion)
	part:SetAttribute("JointParent", p.parent)
	if p.look then
		part:SetAttribute("LookRight", v(p.look[1]))
		part:SetAttribute("LookUp", v(p.look[2]))
	end
	part.Parent = out
	local a = Instance.new("Attachment")
	a.Name, a.Parent = "Joint", part
	a.WorldPosition = v(p.pivot_roblox)
	part:SetAttribute("JointBone", p.on)
	local chain = chains[p.name]
	if chain then
		local b = chain[1]
		for _, c in b:GetDescendants() do
			c.CFrame = c.CFrame.Rotation + c.CFrame.Position * k
		end
		b.Parent, b.CFrame = part, chain[2].Rotation + chain[2].Position * k
		for _, q in p.bones do
			local own = b:FindFirstChild(q.name, true)
			assert(own, "no bone " .. q.name)
			local off = (own.WorldPosition - v(q.at)).Magnitude
			assert(off < 0.05, string.format("bone %s is %.2f studs from its place", q.name, off))
		end
	end
end
for _, p in info.parts do -- what lights up on it bends with it: standing loose, a mesh finds only bones of its own
	local on = p.kind ~= "part" and p.parent and out:FindFirstChild(p.parent)
	local first = on and on:FindFirstChild(p.parent .. "_0")
	if first then
		local part = out:FindFirstChild(p.name)
		local copy = first:Clone()
		copy.Parent, copy.CFrame = part, part.CFrame:ToObjectSpace(first.WorldCFrame)
	end
end
for name, at in info.emit do
	local part = out:FindFirstChild(info.emit_on[name])
	assert(part, "no part " .. info.emit_on[name] .. " for " .. name)
	local a = Instance.new("Attachment")
	a.Name, a.Parent = "Fx_" .. name, part
	a.WorldPosition = v(at)
end
for name, value in { Rig = "Creature", GameHeight = info.high, SeatY = info.seat, SeatAhead = info.ahead, AssetId = info.asset, Hash = info.hash } do
	out:SetAttribute(name, value)
end
local grey = Instance.new("Folder")
grey.Name = info.id
for _, p in info.parts do
	local part = m:FindFirstChild("Grey_" .. p.name, true)
	if part then
		plain(part)
		part.Name, part.Parent = p.name, grey
	end
end
local greys = RS.Assets:FindFirstChild("PetsGrey") or Instance.new("Folder")
greys.Name, greys.Parent = "PetsGrey", RS.Assets
for _, q in { { RS.Assets.Pets, out }, { greys, grey } } do -- the old one goes when the new one is whole
	local old = q[1]:FindFirstChild(info.id)
	if old then
		old:Destroy()
	end
	q[2].Parent = q[1]
end
m:Destroy()
local _, size = out:GetBoundingBox()
return string.format("OK %d parts %d greys %d spots, %.1f x %.1f x %.1f studs", #info.parts, #grey:GetChildren(), #info.spots, size.X, size.Y, size.Z)
"""


# the far twin: the same place and size in the game as the creature
STAGE_FAR = r"""
local RS = game:GetService("ReplicatedStorage")
local info = game:GetService("HttpService"):JSONDecode(__INFO__)
local m = game:GetService("ServerStorage").AssetInbox:FindFirstChild("BeastFar_" .. info.id)
assert(m, "the upload did not come in")
local out, grey, root = Instance.new("Model"), Instance.new("Folder"), Instance.new("Part")
out.Name, grey.Name = info.id, info.id .. "Far"
root.Name, root.Size, root.Transparency, root.CFrame = "Root", Vector3.one * 0.2, 1, CFrame.identity
root.Anchored, root.CanCollide, root.CanQuery, root.CanTouch, root.CastShadow, root.Parent = true, false, false, false, false, out
out.PrimaryPart = root
local bones = {} -- of the open and of the closed one: its legs, its wings, its tail
for _, set in { "Far", "FarShut" } do
	local own, b = m:FindFirstChild(set, true), m:FindFirstChild(set .. "_0", true)
	if info.meshes[set] and info.bones then -- (the far twins made before 28 December have none)
		assert(own and b and b:IsA("Bone"), "no bones in " .. set)
		local at = own.CFrame:ToObjectSpace(b.WorldCFrame)
		for _, c in b:GetDescendants() do
			c.CFrame = c.CFrame.Rotation + c.CFrame.Position * info.k
		end
		bones[set] = { b, CFrame.new(Vector3.new(table.unpack(info.meshes[set].center)) * info.k) * (at.Rotation + at.Position * info.k) }
	end
end
for _, q in bones do
	q[1].Parent = nil
end
for name, q in info.meshes do
	local part = m:FindFirstChild(name, true)
	assert(part and part:IsA("MeshPart"), "no MeshPart " .. name)
	for _, c in part:GetChildren() do
		c:Destroy()
	end
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Size *= info.k
	part.CFrame = CFrame.new(Vector3.new(table.unpack(q.center)) * info.k)
	local glows, grey_ = string.find(name, "Glow$") ~= nil, string.find(name, "^Grey_") ~= nil
	part.Material, part.Color, part.TextureID = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), if glows then "" else info.picture
	if glows then
		part.Material, part.Color = Enum.Material.Neon, Color3.fromRGB(table.unpack(info.glow_color))
	end
	part:SetAttribute("Kind", if glows then "glow" else "part")
	part.Name = string.gsub(name, "^Grey_", "")
	part.Parent = if grey_ then grey else out
	if info.bones and not grey_ then -- (the grey one is only a shape for this one: ApplyMesh)
		local set = if string.find(name, "Shut") then "FarShut" else "Far"
		local copy = bones[set][1]:Clone()
		copy.Parent, copy.CFrame = part, part.CFrame:ToObjectSpace(bones[set][2])
		for key, at in info.bones do
			local b = if key == "Body" then copy else copy:FindFirstChild(set .. "_" .. key)
			local off = if b then (b.WorldPosition - Vector3.new(table.unpack(at)) * info.k).Magnitude else 0 -- (one that moves no corner does not come through the upload)
			assert(off < 0.05, string.format("bone %s is %.2f studs from its place", key, off))
		end
	end
end
out:SetAttribute("Hash", info.hash)
for _, q in { { "PetsFar", out }, { "PetsGrey", grey } } do
	local f = RS.Assets:FindFirstChild(q[1]) or Instance.new("Folder")
	f.Name, f.Parent = q[1], RS.Assets
	local old = f:FindFirstChild(q[2].Name)
	if old then
		old:Destroy()
	end
	q[2].Parent = f
end
m:Destroy()
return "OK far"
"""


def upload(pet, glb, sha, ids):
    """the asset id of the file as it is now"""
    if sha in ids.get(pet, {}):
        return ids[pet][sha]
    for _ in range(2):                          # Roblox answers "Unknown Error" now and then
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "oc_upload.py"), str(glb.relative_to(ROOT)), "--name", "Constellation_BeastFar_" + pet[:-4] if pet.endswith(".far") else "Constellation_Beast_" + pet, "--desc", "Constellation creature"],
                           capture_output=True, text=True, cwd=ROOT)
        line = [s for s in r.stdout.splitlines() if s.startswith("{")]
        if line:
            break
    if r.returncode or not line:
        raise RuntimeError("upload: " + (r.stdout + r.stderr)[-300:])
    with ONE:
        ids.setdefault(pet, {})[sha] = str(json.loads(line[-1])["assetId"])
        IDS.write_text(json.dumps(ids, indent=1, sort_keys=True), encoding="utf-8")
    return ids[pet][sha]


def mark(ids):
    """in assets/uploads.json every upload of a creature that is not its model of today says "superseded", so that no tool picks an old one"""
    sys.path.insert(0, str(ROOT / "tools" / "art"))
    import jsonlock
    now = set()
    for f in (ROOT / "assets/models").glob("Beasts*/**/*.glb"):      # every look, the same with joints inside, the far twins
        if f.stem not in HOLD:
            now.add(ids.get(f.stem + (".far" if f.parent.name == "far" else ""), {}).get(hashlib.sha256(f.read_bytes()).hexdigest()[:16]))
    said = []

    def write(rows):
        for r in rows:
            if r.get("name", "").startswith(("Constellation_Beast_", "Constellation_BeastFar_")):
                r.pop("superseded", None)
                if str(r["assetId"]) not in now:
                    r["superseded"] = True
                    said.append(r["name"].split("_")[-1])
        return rows
    jsonlock.update(str(ROOT / "assets" / "uploads.json"), write, [])
    print(len(said), "older uploads marked as superseded in assets/uploads.json:", " ".join(sorted(said)), flush=True)


def read(pet):
    """the file, its hash and its JSON, looked over"""
    glb, d = DIR / (pet + ".glb"), json.loads((DIR / (pet + ".json")).read_text(encoding="utf-8"))
    names = {p["name"] for p in d["parts"]}
    lost = [p["name"] for p in d["parts"] if p["parent"] and p["parent"] not in names] + [s for s, on in d["emit_on"].items() if on not in names]
    if lost:
        raise RuntimeError("these hang on a part that is not there, build it again: " + " ".join(lost))
    j, _ = creature_bones.read(glb)
    place = {}                                      # a build that was stopped leaves a new .glb beside an old .json: its parts would stand in the wrong places
    for n in j["nodes"]:
        if "mesh" in n:
            box = [j["accessors"][q["attributes"]["POSITION"]] for q in j["meshes"][n["mesh"]]["primitives"]]
            place[n["name"]] = [(min(a["min"][i] for a in box) + max(a["max"][i] for a in box)) / 2 + n.get("translation", (0, 0, 0))[i] for i in range(3)]
    off = [p["name"] for p in d["parts"] if p["name"] not in place or max(abs(place[p["name"]][i] * (-1, 1, -1)[i] - p["bbox_center_roblox"][i]) for i in range(3)) > .02]
    if off:
        raise RuntimeError("the .json is not of this .glb, build it again: " + " ".join(off))
    boned = DIR / "boned" / (pet + ".glb")          # the same with joints inside its wings and tail (tools/creature_bones.py)
    if boned.exists():
        more = json.loads(boned.with_suffix(".json").read_text(encoding="utf-8"))
        if more["made_from"] != hashlib.sha256(glb.read_bytes()).hexdigest()[:16]:
            raise RuntimeError("its joints are out of date: python tools/creature_shapes.py " + pet)
        glb = boned
        for p in d["parts"]:
            p["bones"], p["on"] = more["parts"].get(p["name"]), more["hang"].get(p["name"])
    eyes = creature_bones.gaze(pet, d["parts"])
    for p in d["parts"]:
        if p["name"] in eyes:
            p["look"] = eyes[p["name"]]
    return glb, hashlib.sha256(glb.read_bytes()).hexdigest()[:16], d


def insert(name, asset, stage):
    said = ""
    for wait in (0, 4, 10, 20):                 # a fresh upload is sometimes not ready yet
        time.sleep(wait)
        studio.run(f'local o = game.ServerStorage.AssetInbox:FindFirstChild("{name}") if o then o:Destroy() end return 1')
        studio.call("insert_asset", {"assetId": asset, "assetName": name, "assetType": "Model", "parentPath": "game.ServerStorage.AssetInbox"})
        said = studio.run(stage)
        if "OK " in said:
            return said
        if "did not come in" not in said:
            break
    raise RuntimeError(said[-400:])


def far(pet, ids, there, again):
    """its far twin, made from the model of today"""
    glb = FAR / (pet + ".glb")
    d, own = json.loads((FAR / (pet + ".json")).read_text(encoding="utf-8")), json.loads((DIR / (pet + ".json")).read_text(encoding="utf-8"))
    if d["made_from"] != hashlib.sha256((DIR / (pet + ".glb")).read_bytes()).hexdigest()[:16]:
        raise RuntimeError("its far twin is out of date: tools/creature_shapes.py " + pet)
    sha = hashlib.sha256(glb.read_bytes()).hexdigest()[:16]
    info = {"id": pet, "k": own["game_height"] / own["height"], "meshes": d["meshes"], "bones": d.get("bones"), "glow_color": d.get("glow_color"), "picture": picture(own, "")}
    info["hash"] = hashlib.sha256((sha + json.dumps(info, sort_keys=True) + STAGE_FAR).encode()).hexdigest()[:16]
    if there.get(pet + ".far") == info["hash"] and not again:
        return "same"
    insert("BeastFar_" + pet, upload(pet + ".far", glb, sha, ids), STAGE_FAR.replace("__INFO__", studio.lstr(json.dumps(info))))
    return "INSTALLED"


def install(pet, ids, there, again):
    glb, sha, d = read(pet)
    mark = hashlib.sha256((sha + json.dumps(d, sort_keys=True) + STAGE + picture(d, "")).encode()).hexdigest()[:16]
    if there.get(pet) == mark and not again:
        return "same"
    asset = upload(pet, glb, sha, ids)
    k = d["game_height"] / d["height"]
    info = {"id": pet, "asset": asset, "hash": mark, "k": k, "high": d["game_height"], "seat": round(d["seat_y"] * k, 3), "ahead": round(d["seat_ahead"] * k, 3) if "seat_ahead" in d else None, "emit": d["emit"], "emit_on": d["emit_on"], "spots": list(d["emit"]),
            "parts": [{**{n: p.get(n) for n in ("name", "kind", "motion", "glow_color", "pivot_roblox", "bbox_center_roblox", "bones", "on", "look")},
                       "parent": "Body" if re.fullmatch("Leg[MN][LR]", p["name"]) else p.get("parent")} for p in d["parts"]]}     # the middle legs step by themselves (PetGait)
    said = insert("Beast_" + pet, asset, STAGE.replace("__STUD__", picture(d)).replace("__INFO__", studio.lstr(json.dumps(info))))
    return "INSTALLED " + said[said.index("OK ") + 3:].strip().strip('"')


def footprints(pets):
    """how long or wide each stands at the size Normal, into PetsConfig.Footprint"""
    text = old = CONFIG.read_bytes().decode("utf-8")
    a = text.index("PetsConfig.Footprint = {")
    z = text.index("} :: { [string]: number }", a)
    table = text[a:z]
    for pet in pets:
        d = json.loads((DIR / (pet + ".json")).read_text(encoding="utf-8"))
        foot = f"{pet} = {max(d['width'], d['length']) * d['game_height'] / d['height']:.2f}"
        table, n = re.subn(rf"\b{pet} = [\d.]+", foot, table)
        if not n:
            table = table.rstrip("\t") + f"\t{foot},\n"
    text = text[:a] + table + text[z:]
    if text != old:
        CONFIG.write_bytes(text.encode("utf-8"))


def main():
    again = "again" in sys.argv
    every = sorted(p.stem for p in DIR.glob("*.glb") if p.with_suffix(".json").exists())
    want = [a for a in sys.argv[1:] if a not in ("again", "upload") and not a.startswith("from=")]
    if not want:                                # an empty list never means everything: a slip sent unfinished models to Roblox (2026-12-27)
        sys.exit(__doc__)
    want = [p for p in every if p not in HOLD] if want == ["all"] else want
    held = [p for p in want if p in HOLD]
    if held:
        sys.exit("on hold, nothing done: " + " ".join(held))
    ids = json.loads(IDS.read_text(encoding="utf-8")) if IDS.exists() else {}
    if "upload" in sys.argv:
        def send(pet):
            try:
                glb, sha, _ = read(pet)
                was = sha in ids.get(pet, {})
                print(pet, "was there" if was else "UPLOADED", upload(pet, glb, sha, ids), flush=True)
                twin = FAR / (pet + ".glb")
                upload(pet + ".far", twin, hashlib.sha256(twin.read_bytes()).hexdigest()[:16], ids)
                return True
            except Exception as e:
                print(pet, "FAILED", str(e).strip()[-300:], flush=True)
                return False
        with ThreadPoolExecutor(4) as pool:
            good = all(list(pool.map(send, want)))
        mark(ids)
        sys.exit(0 if good else 1)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    out = studio.run("""local SS = game:GetService("ServerStorage")
local skin = game.ReplicatedStorage.Assets:FindFirstChild("PetsSkin") or Instance.new("SurfaceAppearance")
skin.Name, skin.ColorMap, skin.AlphaMode, skin.Parent = "PetsSkin", "__SKIN__", Enum.AlphaMode.Overlay, game.ReplicatedStorage.Assets
skin:SetAttribute("For", "__MOTTLE__")
local f = SS:FindFirstChild("AssetInbox") or Instance.new("Folder") f.Name = "AssetInbox" f.Parent = SS
local t = {} for _, m in game.ReplicatedStorage.Assets.Pets:GetChildren() do if m:GetAttribute("Hash") then table.insert(t, m.Name .. "=" .. m:GetAttribute("Hash")) end end
local twins = game.ReplicatedStorage.Assets:FindFirstChild("PetsFar") for _, m in if twins then twins:GetChildren() else {} do table.insert(t, m.Name .. ".far=" .. m:GetAttribute("Hash")) end
return "HAVE " .. table.concat(t, " ")""".replace("__SKIN__", SKIN).replace("__MOTTLE__", MOTTLE))
    if "HAVE" not in out:
        sys.exit("Studio does not answer: " + out[-300:])
    there = dict(re.findall(r"([\w.]+)=(\w{16})", out))
    done, failed = [], []
    for pet in want:
        try:
            if pet not in every:
                raise RuntimeError(f"no finished model in {DIR}")
            print(pet, install(pet, ids, there, again), "| far twin", far(pet, ids, there, again), flush=True)
            done.append(pet)
        except Exception as e:
            print(pet, "FAILED", str(e).strip()[-400:], flush=True)
            failed.append(pet)
    mark(ids)
    footprints(done)
    print(studio.sync(["PetsConfig", "WingFolds", "FusionWays"])[-200:])
    print(f"{len(done)} creatures in place, {len(failed)} failed", *failed)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
