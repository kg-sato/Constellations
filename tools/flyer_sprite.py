"""Coordinator only (starts and stops Play). Cut out the player's own avatar in the game's real flight pose with its real wings:
fly a test run, copy the character over one wing beat, show the copies in ViewportFrames on black and on white, and work the
transparency out from the two pictures.   python tools/flyer_sprite.py <out folder> [wing tier]   -> flyer_1.png .. flyer_8.png"""
import os
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flight_feel_lib as fl  # noqa: E402
import studio  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

OUT = pathlib.Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
TIER = int(sys.argv[2]) if len(sys.argv) > 2 else 1
LP = "local p = game:GetService('Players').LocalPlayer "
COPY = LP + r"""
local t0 = os.clock()
while p:GetAttribute('ActiveState') ~= 'Flying' do task.wait() if os.clock() - t0 > %d then return 'NOT FLYING ' .. tostring(p:GetAttribute('AutoTestState')) end end
task.wait(1.6)
local char = p.Character
local store = Instance.new('Folder') store.Name = 'FlyerCopies' store.Parent = game:GetService('ReplicatedStorage')
local arch = {}
for _, d in char:GetDescendants() do if not d.Archivable then d.Archivable = true table.insert(arch, d) end end
char.Archivable = true
for i = 1, 8 do
	local c = char:Clone()
	c.Name = 'F' .. i
	for _, d in c:GetDescendants() do
		if d:IsA('BasePart') then d.Anchored = true
		elseif d:IsA('JointInstance') or d:IsA('WeldConstraint') or d:IsA('Constraint') or d:IsA('LuaSourceContainer') or d:IsA('ParticleEmitter') or d:IsA('Trail') or d:IsA('Beam') or d:IsA('BillboardGui') or d:IsA('Sound') then d:Destroy() end
	end
	c.Parent = store
	task.wait(0.065)
end
local names = {}
for _, d in char:GetChildren() do table.insert(names, d.Name .. ':' .. d.ClassName) end
return 'COPIED ' .. table.concat(names, ' ')"""
SHOW = LP + r"""
local bg, first = %s, %d
local pg = p.PlayerGui
if pg:FindFirstChild('FlyerShot') then pg.FlyerShot:Destroy() end
local g = Instance.new('ScreenGui') g.Name = 'FlyerShot' g.IgnoreGuiInset = true g.DisplayOrder = 100000 g.Parent = pg
local f = Instance.new('Frame') f.Size = UDim2.fromScale(1, 1) f.BorderSizePixel = 0 f.BackgroundColor3 = bg f.Parent = g
for i = 0, 1 do -- two to a picture: with four, the spread wings were cut off at the tile's edge
	local c = game:GetService('ReplicatedStorage').FlyerCopies['F' .. (first + i)]:Clone()
	local v = Instance.new('ViewportFrame') v.BackgroundTransparency = 1 v.BorderSizePixel = 0
	v.Position, v.Size = UDim2.fromScale(0.5 * i, 0.08), UDim2.fromScale(0.5, 0.92)
	v.Ambient, v.LightColor, v.LightDirection = Color3.fromRGB(238, 240, 250), Color3.fromRGB(255, 248, 232), Vector3.new(0, -1, 0)
	v.Parent = f
	local w = Instance.new('WorldModel') w.Parent = v
	c.Parent = w
	local root = c:FindFirstChild('HumanoidRootPart')
	local look = root.CFrame.LookVector
	local fwd = Vector3.new(look.X, 0, look.Z).Unit
	local up = Vector3.yAxis
	local side = fwd:Cross(up) -- the camera stands on this side: the flyer heads to the right of the picture
	local cam = Instance.new('Camera') cam.FieldOfView = 20 cam.Parent = v v.CurrentCamera = cam
	local mid = root.Position + up * 2.1 - fwd * 2.4
	local from = (side * 0.80 + fwd * 0.55 + up * 0.22).Unit
	v.LightDirection = -(from + up * 0.7).Unit
	cam.CFrame = CFrame.lookAt(mid + from * 45, mid)
end
task.wait(0.6)
local s = workspace.CurrentCamera.ViewportSize
return 'VIEW ' .. s.X .. 'x' .. s.Y"""


def shoot(name):
    path = OUT / name
    os.environ["STUDIO_SHOT"] = str(path)
    studio.call("screen_capture", {"capture_id": "flyer", "datamodel_type": "Client"})
    return np.asarray(Image.open(path).convert("RGB")).astype(float)


print(studio.call("start_stop_play", {"is_start": True})[-30:])
try:
    fl.ready()
    got = studio.run(COPY % 20, "Client") if TIER == 1 else ""  # a new player's first flight, already under way
    if "COPIED" not in got:
        fl.wing(TIER)
        studio.run(LP + "local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Hub' and os.clock() - t < 45 do task.wait(0.2) end task.wait(1)", "Client")
        studio.run(fl.M1, "Server")
        got = studio.run(COPY % 40, "Client")
    print(got[:90])
    n = 1
    for first in (1, 3, 5, 7):
        print(studio.run(SHOW % ("Color3.new(0, 0, 0)", first), "Client")[-40:])
        k = shoot("_k.png")
        studio.run(LP + "p.PlayerGui.FlyerShot.Frame.BackgroundColor3 = Color3.new(1, 1, 1) task.wait(0.3)", "Client")
        w = shoot("_w.png")
        a = np.clip(1 - (w - k).mean(2) / 255, 0, 1)
        rgb = np.where(a[..., None] > .01, k / np.maximum(a, .01)[..., None], 0)
        full = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype("uint8"), "RGBA")
        W, H = full.size
        for i in range(2):
            full.crop((W // 2 * i + 3, int(H * .08) + 3, W // 2 * (i + 1) - 3, H - 3)).save(OUT / f"flyer_{n}.png")
            n += 1
finally:
    print(studio.call("start_stop_play", {"is_start": False})[-30:])
