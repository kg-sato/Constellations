"""Coordinator only (Studio Edit): put an uploaded voxel model in place of its smooth template.
  python tools/vox_swap.py <Name> <assetId> <Kind> [--restore]
The smooth template is moved once to ServerStorage.SmoothBackup.<Folder>.<Name> (kept for a revert); --restore puts it
back. The voxel copy goes through tools/gates/normalize_asset.luau like every other asset, and the swap is logged in
assets/models/Vox/swapped.json."""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
NORM = (ROOT / "tools" / "gates" / "normalize_asset.luau").read_text(encoding="utf-8")
LOG = ROOT / "assets" / "models" / "Vox" / "swapped.json"
FIX = """local m = game.ReplicatedStorage.Assets.__FOLDER__:FindFirstChild("__NAME__") if not m then return "missing" end
m:SetAttribute("Vox", true)
local root = m.PrimaryPart or m:FindFirstChild("Root")
local n = 0
for _, p in m:GetDescendants() do
  if p:IsA("MeshPart") and root and p ~= root then
    local welds = {}
    for _, w in m:GetDescendants() do
      if w:IsA("WeldConstraint") and w.Enabled and (w.Part0 == p or w.Part1 == p) then w.Enabled = false table.insert(welds, w) end
    end
    p.CFrame = CFrame.new(p.Position) * root.CFrame.Rotation
    for _, w in welds do w.Enabled = true end
    n += 1
  end
end
return "tagged, meshes squared to root: " .. n"""
# Multi-part models (moving parts, build_info "centres"): Open Cloud turns the whole assembly about Y by an odd angle
# (8 deg for the v3 wings, checked 2026-12-07), so squaring each mesh in place would scramble the layout. Instead the
# largest part anchors the layout: every part gets the root's rotation at its built offset, and the Root moves with it.
FIX2 = """local m = game.ReplicatedStorage.Assets.__FOLDER__:FindFirstChild("__NAME__") if not m then return "missing" end
m:SetAttribute("Vox", true)
local root = m:FindFirstChild("Root")
local exp = {__CENTRES__}
local best, bv
for _, p in m:GetDescendants() do
  if p:IsA("MeshPart") and exp[p.Name] then
    local v = p.Size.X * p.Size.Y * p.Size.Z
    if not bv or v > bv then best, bv = p, v end
  end
end
if not (root and best) then return "no root or no named parts" end
local welds = {}
for _, w in m:GetDescendants() do
  if w:IsA("WeldConstraint") and w.Enabled then w.Enabled = false table.insert(welds, w) end
end
local base = CFrame.new(best.Position) * root.CFrame.Rotation * CFrame.new(-exp[best.Name])
local out = {}
for _, p in m:GetDescendants() do
  if p:IsA("MeshPart") and exp[p.Name] then
    p.CFrame = base * CFrame.new(exp[p.Name])
    table.insert(out, p.Name)
  end
end
root.CFrame = base
for _, w in welds do w.Enabled = true end
m.PrimaryPart = root
m.WorldPivot = root.CFrame
m:PivotTo(CFrame.new())
local _, size = m:GetBoundingBox()
m:SetAttribute("BBoxSize", size)
return string.format("placed %s, bbox %.2f %.2f %.2f", table.concat(out, ","), size.X, size.Y, size.Z)"""
FOLDERS = {"Pet": "Pets", "Wing": "Wings", "CorridorProp": "CorridorProps", "Prop": "Props", "Egg": "Eggs"}


def main():
    name, aid, kind = sys.argv[1:4]
    folder = FOLDERS[kind]
    if "--fix" in sys.argv:  # re-square an already swapped model without re-inserting it
        print(studio.run(FIX.replace("__FOLDER__", folder).replace("__NAME__", name)))
        return
    if "--restore" in sys.argv:
        print(studio.run(f'''local b = game.ServerStorage:FindFirstChild("SmoothBackup") and game.ServerStorage.SmoothBackup:FindFirstChild("{folder}")
local m = b and b:FindFirstChild("{name}") if not m then return "no backup" end
local f = game.ReplicatedStorage.Assets.{folder} local cur = f:FindFirstChild("{name}") if cur then cur:Destroy() end
m.Parent = f return "restored"'''))
        return
    print(studio.run(f'''local ss = game.ServerStorage
local b = ss:FindFirstChild("SmoothBackup") or Instance.new("Folder") b.Name = "SmoothBackup" b.Parent = ss
local bf = b:FindFirstChild("{folder}") or Instance.new("Folder") bf.Name = "{folder}" bf.Parent = b
local cur = game.ReplicatedStorage.Assets.{folder}:FindFirstChild("{name}")
if cur and not bf:FindFirstChild("{name}") and cur:GetAttribute("Vox") ~= true then cur.Parent = bf end
local inbox = ss:FindFirstChild("AssetInbox") or Instance.new("Folder") inbox.Name = "AssetInbox" inbox.Parent = ss
local o = inbox:FindFirstChild("{name}") if o then o:Destroy() end return "backup ok"'''))
    out = studio.call("insert_asset", {"assetId": str(aid), "assetName": name, "assetType": "Model",
                                       "parentPath": "game.ServerStorage.AssetInbox"})
    print("insert", out[-200:])
    time.sleep(1)
    info = json.loads((ROOT / "assets" / "models" / "Vox" / "build_info.json").read_text(encoding="utf-8")).get(name, {})
    att = ",".join(str(x) for x in info.get("attachCFrame", []))  # wings: back offset from the UpperTorso centre
    code = (NORM.replace("__SRC__", f"ServerStorage.AssetInbox.{name}").replace("__NAME__", name).replace("__KIND__", kind)
            .replace("__ASSETID__", str(aid)).replace("__TRIS__", str(info.get("tris", 0))).replace("__ATTACH__", att))
    res = studio.run(code)
    print("normalize", res[-200:])
    # Open Cloud imports these GLBs with the MeshPart turned about Y (180 deg for the chick, about -130 deg for the wings;
    # checked in Studio 2026-12-07). The GLB is authored in game axes, so give every mesh the root's rotation. Welds are
    # switched off while moving, or the whole welded assembly would turn with the mesh.
    if info.get("centres"):
        cen = ", ".join("%s = Vector3.new(%s)" % (k, ", ".join(str(x) for x in v)) for k, v in info["centres"].items())
        print(studio.run(FIX2.replace("__FOLDER__", folder).replace("__NAME__", name).replace("__CENTRES__", cen)))
    else:
        print(studio.run(FIX.replace("__FOLDER__", folder).replace("__NAME__", name)))
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    log[name] = {"assetId": aid, "kind": kind, "time": time.strftime("%Y-%m-%d %H:%M")}
    LOG.write_text(json.dumps(log, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
