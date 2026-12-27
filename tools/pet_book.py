"""Every pet model for the review page (owner, 2026-12-27: "for the final review add all the pet models aswell"): in a running game each
one stands on a plain floor, the camera goes once round it, it walks a few steps and does its trick. 6 seconds a pet, no sound.
    python tools/studio_lock.py main -- python tools/pet_book.py [Id ...]      -> qa/review/pets/<Id>.mp4 (starts and stops Play)"""
import json, pathlib, subprocess, sys, time  # noqa: E401
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win  # noqa: E401,E402
from clip_recorder import DEVICE, Recorder  # noqa: E402
from PIL import Image  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "review" / "pets"
SECONDS = 6
SHOW = """local ids = game:GetService('HttpService'):JSONDecode('%s')
local p = game:GetService('Players').LocalPlayer
local PVC = require(p.PlayerScripts:WaitForChild('PetVisualController', 10))
local Config = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
if #ids == 0 then for _, l in { Config.List, Config.Exclusives } do for _, e in l do table.insert(ids, e.Id) end end end
local RS = game:GetService('RunService')
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') and g.Name ~= 'QABookHost' then g.Enabled = false end end
game:GetService('StarterGui'):SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
p.Character.HumanoidRootPart.Anchored = true
p.Character:PivotTo(CFrame.new(0, 860, 90))
local floor = Instance.new('Part')
floor.Shape, floor.Anchored, floor.Size, floor.Color, floor.Material = Enum.PartType.Cylinder, true, Vector3.new(1, 260, 260), Color3.fromRGB(196, 214, 244), Enum.Material.SmoothPlastic
floor.CFrame = CFrame.new(0, 899.5, 0) * CFrame.Angles(0, 0, math.pi / 2)
floor.Parent = workspace
local gui = Instance.new('ScreenGui') gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder, gui.ScreenInsets = false, true, 1e6, Enum.ScreenInsets.None
local pink = Instance.new('Frame') pink.Size, pink.BackgroundColor3, pink.BorderSizePixel, pink.Parent = UDim2.fromScale(1, 1), Color3.new(1, 0, 1), 0, gui
gui.Parent = p.PlayerGui
local S = %d
local t0, at, model, bad, tall, wide, walked, tricked = os.clock() + 2, 0, nil, {}, 4, 4, false, false
p:SetAttribute('QABook', 'running')
RS:BindToRenderStep('QABook', 3000, function()
	local t = os.clock() - t0
	if t < 0 then return end
	gui.Enabled = false
	local i = math.floor(t / S) + 1
	if i ~= at then
		at = i
		if model then PVC.RemoveRevealPet(model) model = nil end
		if i > #ids then
			RS:UnbindFromRenderStep('QABook')
			p:SetAttribute('QABook', 'done ' .. #ids .. ' ' .. table.concat(bad, ' | '))
			return
		end
		local id = ids[i]
		walked, tricked = false, false
		local ok, err = pcall(function()
			PVC.SpawnRevealPets({}, CFrame.new(0, 900, 0)) -- restarts the clock of its net, which clears a reveal pet nobody announced
			model = PVC.SpawnAerialPet({ SpeciesId = id, Rarity = Config.Get(id).Rarity, SizeTier = 'Normal', Scale = 1, MutMod = 'None' }, CFrame.new(0, 900, 0), 0, { Walk = true, GroundY = 900 })
			local _, e = model:GetBoundingBox()
			tall, wide = e.Y, math.max(e.X, e.Z)
		end)
		if not ok then table.insert(bad, id .. ': ' .. tostring(err)) end
	end
	if not model then return end
	local s = t %% S
	local far = 1.5 * math.max(tall, 0.8 * wide) + 0.55 * wide + 1.5
	local a = math.rad(-25) + 2 * math.pi * math.clamp(s / 3.2, 0, 1)
	local mid = Vector3.new(0, 900 + 0.48 * tall, 0)
	if s > 3.3 then
		if not walked then
			walked = true
			pcall(PVC.RevealWalkTo, model, Vector3.new(0, 900, -1.6 * wide - 2), 1, nil, false)
		end
		mid += Vector3.new(0, 0, model:GetPivot().Position.Z)
	end
	if s > 4.4 and not tricked then
		tricked = true
		pcall(PVC.PlayPetTrick, model)
	end
	-- a pet looks along -Z: the camera starts before it
	workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
	workspace.CurrentCamera.FieldOfView = 40
	local eye = mid + Vector3.new(math.sin(a), 0.32, -math.cos(a)) * far * 1.25
	workspace.CurrentCamera.CFrame = CFrame.lookAt(eye, mid)
end)
p:SetAttribute('QABookIds', game:GetService('HttpService'):JSONEncode(ids))"""
# a script of its own inside the game: a tool's own require gives a second copy of every module, in which no pet can be drawn
INSIDE = """local p = game:GetService('Players').LocalPlayer
local g = Instance.new('ScreenGui') g.Name, g.ResetOnSpawn, g.Parent = 'QABookHost', false, p.PlayerGui
local s = Instance.new('LocalScript') s.Source, s.Parent = %s, g
for _ = 1, 300 do if p:GetAttribute('QABookIds') then break end task.wait() end
return p:GetAttribute('QABookIds') or 'no answer from inside'"""
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "BestZone": 6}


def pink_end(raw):
    """the second the pink sheet goes away"""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-t", "60", "-vf", "fps=30,scale=16:9", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n, last = 16 * 9 * 3, None
    for k in range(len(p) // n):
        f = p[k * n:(k + 1) * n]
        r, g, b = (sum(f[c::3]) / (n / 3) for c in range(3))
        if r > 200 and g < 60 and b > 200:
            last = k
    assert last is not None, "no pink sheet in the film"
    return (last + 1) / 30


def cut(raw, at, pid):
    dst = OUT / f"{pid}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at + 0.12:.3f}", "-t", f"{SECONDS - 0.2}", "-i", str(raw), "-vf", "crop=ih:ih,scale=480:480,fps=30", "-an", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)], check=True, creationflags=0x4000)
    png = dst.with_suffix(".png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.1", "-i", str(dst), "-frames:v", "1", str(png)], check=True)
    Image.open(png).convert("RGB").save(dst.with_suffix(".jpg"), quality=80)
    png.unlink()


def main(ids):
    OUT.mkdir(parents=True, exist_ok=True)
    raw = OUT.parent / "pet_book.mkv"
    print("view", studio.run(DEVICE, "Edit").strip()[-12:])
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    print("play", studio.call("start_stop_play", {"is_start": True})[-20:])
    rec = Recorder(raw)
    try:
        for _ in range(30):
            if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(8)  # the opening film's end, the first pictures
        studio_win.run("wake")
        rec.start()
        said = studio.run(INSIDE % studio.lstr(SHOW % (json.dumps(ids), SECONDS)), "Client").strip()
        ids = json.loads(said[said.index("["):])
        until = time.time() + SECONDS * len(ids) + 60
        while time.time() < until:
            time.sleep(5)
            say = studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('QABook'))", "Client").strip()
            if "done" in say:
                break
        print(say)
        time.sleep(1)
    finally:
        rec.stop()
        print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
    t0 = pink_end(raw)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda q: cut(raw, t0 + SECONDS * q[0], q[1]), enumerate(ids)))
    print("clips", len(ids), "from", round(t0, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1:])
