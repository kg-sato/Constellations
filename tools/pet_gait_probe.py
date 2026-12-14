"""Coordinator only (starts and stops Play). Every pet's walk and run (Day 10, Pets/PetGait): two step cycles a gait,
measured foot by foot, then one picture a pet with four moments of the walk (front row) and the run (back row).
Pass rules (docs/DAY10_PLAN.md F.8): the legs the plan names, no NaN, a planted foot slides less than 0.05 studs (0.08
above 10 studs a second; a leg of one part: 0.25 leg lengths), no foot more than 0.05 under the ground, every knee bends its own way. Hopping gaits carry
the feet with the body, so only their NaN and depth count (0.12, the push-off turns the flat foot).
    python tools/pet_gait_probe.py [Id ...] [--no-shots]          pictures: qa/d10_gaits/<Id>.png"""
import json, os, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "art"))
import studio, studio_win  # noqa: E402
from limb_contract import LIMBS  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "d10_gaits"
IDS = [a for a in sys.argv[1:] if not a.startswith("-")] or list(LIMBS)
HEAD = """local p = game:GetService('Players').LocalPlayer
local ps = p.PlayerScripts
local PVC, Gait = require(ps:WaitForChild('PetVisualController', 10)), require(ps:WaitForChild('Pets', 10):WaitForChild('PetGait', 10))
local ID = '%s'
local function make(cf)
	local m = PVC.BuildPetModel(ID, 1, 'None', true)
	m.Name = 'QAGaitPet'
	m:PivotTo(cf)
	m.Parent = workspace
	local rig, walk = PVC.QAGait(m, cf)
	return m, rig, walk
end
"""
MEASURE = HEAD + """
local out = {}
for _, fast in { false, true } do
	local m, rig, walk = make(CFrame.new(0, 300, 0))
	local a = rig.gait
	local ground, dt = 300, 1 / 60
	local v = Gait.Speed(a, fast)
	for _ = 1, 90 do walk(v * dt, dt, fast) end
	local feet = {}
	for _, l in a.limbs do
		local i = l.lo or l.up
		table.insert(feet, { l = l, part = rig.parts[i], rest = rig.offsets[i]:PointToObjectSpace(Vector3.new(l.fx, l.fy, l.fz)), at = nil, slide = 0, sx = 0, sz = 0, far = 0, low = 0, knee = true, down = 0 })
	end
	local frames = math.ceil(2 * Gait.Stride(a, fast) / v / dt)
	local nan = false
	for _ = 1, frames do
		walk(v * dt, dt, fast)
		for _, f in feet do
			local w = f.part.CFrame * f.rest
			if w ~= w then nan = true end
			f.low = math.min(f.low, w.Y - ground - f.l.fy)
			if not a.g.hop and f.l.ty <= f.l.fy + 1e-4 then
				f.down += 1
				f.at = f.at or w
				f.slide = math.max(f.slide, ((w - f.at) * Vector3.new(1, 0, 1)).Magnitude)
				f.sx, f.sz = math.max(f.sx, math.abs(w.X - f.at.X)), math.max(f.sz, math.abs(w.Z - f.at.Z))
			else
				f.at = nil
			end
			if f.l.L2 > 0 then
				local bend = (f.l.up0 + f.l.turnUp) - (f.l.lo0 + f.l.turnUp + f.l.turnLo)
				if bend * f.l.bend < -0.02 then f.knee = false end
			end
		end
	end
	local rows = {}
	for _, f in feet do table.insert(rows, { key = f.l.key, slide = f.slide, sx = f.sx, sz = f.sz, hip = f.l.hy - f.l.fy, off = f.l.hz - f.l.fz, full = f.l.L1 + f.l.L2, low = f.low, knee = f.knee, two = f.l.L2 > 0, down = f.down / frames }) end
	out[if fast then 'run' else 'walk'] = { feet = rows, nan = nan, L = a.L, speed = v, hop = a.g.hop == true, legs = a.legs }
	m:Destroy()
end
return 'GAIT ' .. game:GetService('HttpService'):JSONEncode(out)"""
SHOOT = HEAD + """
for _, d in workspace:GetChildren() do if d.Name == 'QAGaitPet' then d:Destroy() end end
p.Character.HumanoidRootPart.Anchored = true -- off the launch pad, whose camera wins over this one
p.Character:PivotTo(CFrame.new(0, 860, 60))
local base = CFrame.new(0, 900, 0)
local big = 1
local list = {}
for row, fast in { false, true } do
	for k = 0, 3 do
		local m, rig, walk = make(base)
		local a = rig.gait
		local _, s = m:GetBoundingBox()
		big = math.max(big, s.Z, s.Y)
		local v = Gait.Speed(a, fast)
		for _ = 1, 90 do walk(v / 60, 1 / 60, fast) end
		for _ = 1, 400 do
			local d = (a.ph - k / 4) %% 1
			if d < 0.03 or a.walk.hop == nil and v == 0 then break end
			walk(v / 240, 1 / 240, fast)
		end
		table.insert(list, { m = m, row = row, k = k })
	end
end
for _, e in list do
	-- side by side in pictures: nose to the left, walk in front, run behind and above
	local want = base * CFrame.new((e.k - 1.5) * big * 1.25, (e.row - 1) * big * 1.2, 0) * CFrame.Angles(0, math.rad(90), 0)
	local root = e.m.PrimaryPart
	local y0 = root.CFrame
	for _, d in e.m:GetDescendants() do if d:IsA('BasePart') then d.CFrame = want * CFrame.new(0, 0.5, 0) * y0:ToObjectSpace(d.CFrame) end end
end
local cam = workspace.CurrentCamera
task.spawn(function()
	local t = os.clock()
	while os.clock() - t < 5 do
		cam.CameraType = Enum.CameraType.Scriptable
		cam.FieldOfView = 30
		cam.CFrame = CFrame.lookAt((base * CFrame.new(0, big * 1.5, big * 5.6)).Position, (base * CFrame.new(0, big * 1.05, 0)).Position)
		task.wait()
	end
end)
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end
task.wait(0.8) return 'ok'"""


def judge(pid, rep):
    bad = []
    for g, r in rep.items():
        slack = 0.08 if r["speed"] > 10 else 0.05  # a fast run covers 0.2 studs a frame
        feet = r["feet"] if isinstance(r["feet"], list) else []
        parts = sum(2 if f["two"] else 1 for f in feet)
        if parts != len(LIMBS[pid]):
            bad.append(f"{g}: {parts} limb parts, want {len(LIMBS[pid])}")
        if r["nan"]:
            bad.append(f"{g}: NaN")
        for f in feet:
            if f["low"] < -(0.12 if r["hop"] else 0.05):
                bad.append(f"{g} {f['key']}: {-f['low']:.2f} under the ground")
            if not r["hop"] and f["slide"] > (slack if f["two"] else 0.25 * r["L"]):
                bad.append(f"{g} {f['key']}: slides {f['slide']:.2f}")
            if not f["knee"]:
                bad.append(f"{g} {f['key']}: knee bends the wrong way")
    return bad


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    studio_win.run("show")
    fails, full = 0, {}
    print("play", studio.call("start_stop_play", {"is_start": True})[-20:])
    try:
        for _ in range(30):
            if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        for pid in IDS:
            raw = studio.run(MEASURE % pid, "Client")
            if "GAIT " not in raw:
                fails += 1
                print("FAIL", pid, raw.strip()[-300:], flush=True)
                continue
            rep = full[pid] = json.loads(raw.split("GAIT ", 1)[1].strip().splitlines()[0])
            bad = judge(pid, rep)
            fails += bool(bad)
            slide = max([f["slide"] for r in rep.values() for f in (r["feet"] or [])] or [0])
            print("FAIL" if bad else "PASS", pid, f"speed {rep['walk']['speed']:.1f} / {rep['run']['speed']:.1f}, slide at most {slide:.3f}", bad[:6], flush=True)
            if "--no-shots" not in sys.argv:
                r = studio.run(SHOOT % pid, "Client").strip()
                if not r.endswith("ok"):
                    print("  no picture:", r[-200:])
                    continue
                os.environ["STUDIO_SHOT"] = str(OUT / f"{pid}.png")
                studio.call("screen_capture", {"capture_id": f"gait{pid}"})
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
        (OUT / "report.json").write_text(json.dumps(full, indent=1), encoding="utf-8")
    print("GAITS", len(IDS) - fails, "of", len(IDS), "pass")
