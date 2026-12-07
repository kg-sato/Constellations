"""Coordinator (Edit): close-up facing check for pet templates. Stages the given Assets.Pets templates in a row at
y 500 (workspace.QA_PetCheck), each turned 180 degrees so a pet built facing -Z looks at the +Z camera, captures
qa/pets_v2/check_<name>.png and removes the stage. A pet showing its back or side needs a yaw fix (tools/art/pet_install.py).
    python tools/pet_check.py <name> Id [Id ...]      (up to 8 ids)"""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
STAGE = """
local ids = game:GetService('HttpService'):JSONDecode('%s')
local old = workspace:FindFirstChild('QA_PetCheck') if old then old:Destroy() end
local f = Instance.new('Folder') f.Name = 'QA_PetCheck' f.Parent = workspace
local floor = Instance.new('Part') floor.Anchored = true floor.Size = Vector3.new(#ids * 9 + 6, 1, 14)
floor.Color = Color3.fromRGB(205, 215, 230) floor.CFrame = CFrame.new(0, 499.5, 0) floor.Parent = f
for i, id in ids do
  local t = game.ReplicatedStorage.Assets.Pets:FindFirstChild(id)
  if t then
    local m = t:Clone()
    local _, size = m:GetBoundingBox()
    m:ScaleTo(m:GetScale() * 6 / math.max(size.X, size.Y, size.Z))
    m:PivotTo(CFrame.new((i - (#ids + 1) / 2) * 9, 500, 0) * CFrame.Angles(0, math.pi, 0))
    local cf, sz = m:GetBoundingBox()
    m:PivotTo(m:GetPivot() + Vector3.new(0, 500 - (cf.Position.Y - sz.Y / 2), 0))
    m.Parent = f
  end
end
local RS = game:GetService('RunService') local cam = workspace.CurrentCamera local t0 = os.clock()
local w = #ids * 9
local cn; cn = RS.RenderStepped:Connect(function()
  if os.clock() - t0 > 12 then cn:Disconnect() return end
  cam.CameraType = Enum.CameraType.Scriptable cam.FieldOfView = 40
  cam.CFrame = CFrame.lookAt(Vector3.new(0, 505, 4 + w * 0.8), Vector3.new(0, 503, 0))
end)
return 'staged'"""


def main():
    name, ids = sys.argv[1], sys.argv[2:10]
    print(studio.run(STAGE % json.dumps(ids), "Edit"))
    time.sleep(1.5)
    os.environ["STUDIO_SHOT"] = str(ROOT / "qa" / "pets_v2" / f"check_{name}.png")
    print(studio.call("screen_capture", {"capture_id": "check_" + name})[-60:])
    print(studio.run("local f = workspace:FindFirstChild('QA_PetCheck') if f then f:Destroy() end return 'cleared'", "Edit"))


if __name__ == "__main__":
    main()
