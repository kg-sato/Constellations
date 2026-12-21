"""Coordinator only (starts and stops Play). Cut out the player's own avatar in the game's real flight pose with its real wings,
seen from every side, so a review board can fly it in 3D (owner, 2026-12-21: "be 3D in terms of how he flys"): fly a test
run, copy the character over one wing beat, and show the copies in ViewportFrames from a grid of directions round the body,
each twice in one picture (on black and on white) to work the transparency out.
    python tools/flyer_sprite.py <out folder> [wing tier]
-> <view>_1.png .. <view>_8.png for each view "t<yaw>p<pitch>" (yaw 0 = his right side, 90 = his front, -30 = a little
   behind; pitch = how far above him the camera is), "big" (his front, larger, for the end where he flies into the
   camera), and views.json: per view its angles, pixels per stud, and where in the picture the body's centre sits."""
import json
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
local HS = game:GetService('HttpService')
local specs = HS:JSONDecode([==[%s]==])
local store = game:GetService('ReplicatedStorage').FlyerCopies
local pg = p.PlayerGui
if pg:FindFirstChild('FlyerShot') then pg.FlyerShot:Destroy() end
local g = Instance.new('ScreenGui') g.Name = 'FlyerShot' g.IgnoreGuiInset = true g.DisplayOrder = 100000 g.Parent = pg
local up = Vector3.yAxis
local function body(c) -- the copy's level frame: where it heads, and its right side
	local root = c.HumanoidRootPart
	local look = root.CFrame.LookVector
	local fwd = Vector3.new(look.X, 0, look.Z).Unit
	return root.Position, fwd, fwd:Cross(up)
end
local function half(d, a) -- half the part's depth along the axis a
	local cf = d.CFrame
	return math.abs(a:Dot(cf.RightVector)) * d.Size.X / 2 + math.abs(a:Dot(cf.UpVector)) * d.Size.Y / 2 + math.abs(a:Dot(cf.LookVector)) * d.Size.Z / 2
end
local function seen(d) return d:IsA('BasePart') and d.Transparency < 0.95 end
if store:GetAttribute('cf') == nil then -- the body's centre, the same point on every copy: the middle of all of them
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	for _, c in store:GetChildren() do
		local o, fwd, side = body(c)
		for _, d in c:GetDescendants() do
			if seen(d) then
				local r = d.Position - o
				local v, e = Vector3.new(r:Dot(fwd), r.Y, r:Dot(side)), Vector3.new(half(d, fwd), half(d, up), half(d, side))
				lo, hi = lo:Min(v - e), hi:Max(v + e)
			end
		end
	end
	local m = (lo + hi) / 2
	store:SetAttribute('cf', m.X) store:SetAttribute('cu', m.Y) store:SetAttribute('cs', m.Z)
end
local function mid(c)
	local o, fwd, side = body(c)
	return o + fwd * store:GetAttribute('cf') + up * store:GetAttribute('cu') + side * store:GetAttribute('cs'), fwd, side
end
local function dir(c, th, ph)
	local _, fwd, side = mid(c)
	local t, f = math.rad(th), math.rad(ph)
	return (side * math.cos(t) * math.cos(f) + fwd * math.sin(t) * math.cos(f) + up * math.sin(f)).Unit
end
local per, out = #specs, {}
for half_i, bg in { Color3.new(0, 0, 0), Color3.new(1, 1, 1) } do
	local f = Instance.new('Frame') f.BorderSizePixel = 0 f.BackgroundColor3 = bg
	f.Position, f.Size = UDim2.fromScale(0.5 * (half_i - 1), 0), UDim2.fromScale(0.5, 1) f.Parent = g
	for k, sp in specs do
		local v = Instance.new('ViewportFrame') v.BackgroundTransparency = 1 v.BorderSizePixel = 0
		v.Position, v.Size = UDim2.fromScale((k - 1) / per, 0.08), UDim2.fromScale(1 / per, 0.92)
		v.Ambient, v.LightColor = Color3.fromRGB(238, 240, 250), Color3.fromRGB(255, 248, 232)
		v.Parent = f
		local w = Instance.new('WorldModel') w.Parent = v
		local c = store['F' .. sp.copy]:Clone() c.Parent = w
		-- one size for every pose of a view: the widest reach of all eight copies seen from there
		local ex, ey = 0, 0
		for _, cc in store:GetChildren() do
			local m = mid(cc)
			local cf = CFrame.lookAt(m + dir(cc, sp.th, sp.ph), m, up)
			for _, d in cc:GetDescendants() do
				if seen(d) then
					local r = d.Position - m
					ex = math.max(ex, math.abs(r:Dot(cf.RightVector)) + half(d, cf.RightVector))
					ey = math.max(ey, math.abs(r:Dot(cf.UpVector)) + half(d, cf.UpVector))
				end
			end
		end
		task.wait()
		local tw, th = v.AbsoluteSize.X, v.AbsoluteSize.Y
		local scale = math.min(0.45 * tw / ex, 0.45 * th / ey) -- pixels per stud
		local m = mid(c)
		local d = dir(c, sp.th, sp.ph)
		local cam = Instance.new('Camera') cam.FieldOfView = 20 cam.Parent = v v.CurrentCamera = cam
		cam.CFrame = CFrame.lookAt(m + d * (th / (2 * math.tan(math.rad(10)) * scale)), m, up)
		v.LightDirection = -(d + up * 0.7).Unit -- lit from the camera's side and above, as the game's sun lights a flyer
		if half_i == 1 then table.insert(out, string.format('%%.3f', scale)) end
	end
end
task.wait(0.5)
return 'SCALES ' .. table.concat(out, ' ')"""
GRID = [(th, ph) for ph in (30, 8, -14) for th in (-30, 0, 30, 60, 90)]
BIG = (90, 4)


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
    views = {}
    jobs = [(f"t{th}p{ph}", th, ph, pair) for th, ph in GRID for pair in ((1, 2), (3, 4), (5, 6), (7, 8))]
    jobs += [("big", *BIG, (i,)) for i in range(1, 9)]
    t0 = time.time()
    for name, th, ph, copies in jobs:
        got = studio.run(SHOW % json.dumps([{"copy": i, "th": th, "ph": ph} for i in copies]), "Client")
        if "SCALES" not in got:
            raise SystemExit(f"{name}: {got[-500:]}")
        scales = [float(v) for v in got.split("SCALES")[-1].split()]
        im = shoot("_s.png")
        H, W = im.shape[:2]
        per = len(copies)
        for k, i in enumerate(copies):
            x0, x1, y0 = round(W / 2 * k / per), round(W / 2 * (k + 1) / per), round(H * .08)
            k_, w_ = im[y0 + 3:H - 3, x0 + 3:x1 - 3], im[y0 + 3:H - 3, W // 2 + x0 + 3:W // 2 + x1 - 3]
            a = np.clip(1 - (w_ - k_).mean(2) / 255, 0, 1)
            rgb = np.where(a[..., None] > .01, k_ / np.maximum(a, .01)[..., None], 0)
            Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype("uint8"), "RGBA").save(OUT / f"{name}_{i}.png")
            views[name] = {"th": th, "ph": ph, "scale": scales[k], "centre": [(x1 - x0) / 2 - 3, (H - y0) / 2 - 3]}
        print(name, copies, scales, f"{time.time() - t0:.0f}s", flush=True)
    (OUT / "views.json").write_text(json.dumps(views, indent=1))
finally:
    print(studio.call("start_stop_play", {"is_start": False})[-30:])
