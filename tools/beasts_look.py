"""Looks at the creatures in the running game, on a stage of its own high over the hub, in the hub's light (starts and stops Play).
    python tools/studio_lock.py <name> -- python tools/beasts_look.py moves|walk|colours|pen <Id ...> [clip]
    python tools/studio_lock.py <name> -- python tools/beasts_look.py sections|reel|swap <number ...>      (reel 17 = the nine that are sold or hatched)
    python tools/studio_lock.py <name> -- python tools/beasts_look.py signs
moves    puts Pets/CreatureMoves and Pets/Moves of the disk into Studio, plays each signature move twice and writes qa/beasts/game/move_<Id>.jpg:
         twelve pictures over its time, from three quarters, the player beside it; clip = also move_<Id>.mp4. Prints what the move could not find
walk     from the side: standing, walking, running -> walk_<Id>.jpg
colours  plain, Golden, Ruby, Diamond, Midnight, Rainbow side by side -> colours_<Id>.jpg
pen      no stage: the creatures stand in the player's own pen and the first one walks beside him. A real click on each: tap_<Id>.jpg a second later,
         and whether it made its move; pen.jpg from the gate, window.jpg = the Pets window
sections every installed creature of a section in the pen next to his (the server writes his own from the save), its rarest beside him, and that one clicked -> section_<n>_pen.jpg, _beside.jpg, _move.jpg
reel     every creature of a section: four moments of its signature move and two of it walking past the camera -> section_<n>_reel.jpg, a clip of each: reel_<Id>.mp4
gait     <Id ...>, close, once from the side and once from the front quarter: it stands, sets out, walks, turns, stops; one that flies then takes off,
         flies a bend and lands -> gait_<as>_<Id>_side.mp4 and _front.mp4 (as=<word>, else now), gait_<as>.jpg = twelve pictures of each view
eyes     <Id ...>, its head from near: it stands and looks about, makes its own move, then rests till its lids sink -> eyes_<as>_<Id>_head.mp4, eyes_<as>_1.jpg =
         24 pictures of each
behind   <Id ...>: he runs through the hub, turns and jumps with each of them behind him (mut=<a rare colour>) -> behind_<Id>.mp4 and .jpg
fly      <Id ...>: a real flight with each of them behind him, from his own camera -> fly_<Id>.mp4 and .jpg
gate     the same for <Id ...>, not on the stage but on the lawn before the gate of his pen, seen from a player's eyes -> gate_reel.jpg, gate_<Id>.mp4
roam     up to ten <Id ...> in the pen next to his for 25 s, on a PC and on a phone, he walks up to it: who goes where, do two touch, a real click on one that
         walks; then the same under Reduced Motion and in Performance Mode -> roam_<how many>_<screen>.mp4 and .jpg, tap_walking.jpg (up to five: only the film on the PC)
bird     the Angel Capybara alone in his pen until its bird comes to visit -> bird.jpg
signs    far from his pen the Pets window by real clicks: Take Out, Place Best, Merge, Delete; back at the pen every name sign is read letter by letter
         -> signs.jpg
swap     a section in the pen next to his, half of it in rare colours, while the camera comes from 130 studs to 30: do the far twins (Assets.PetsFar)
         give way without a jump? -> section_<n>_swap.jpg and .mp4
The stage uses the game's own pose code (PetVisualController.QAGait), so what is seen here is what a pen or a follower does."""
import json
import os
import pathlib
import re
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "beasts" / "game"
LP = "local p = game:GetService('Players').LocalPlayer "
STAGE = LP + r"""local ps = p.PlayerScripts
local PVC, Gait = require(ps.PetVisualController), require(ps.Pets.PetGait)
local Moves = require(ps.Pets.CreatureMoves)
for _, n in { 'QABeasts' } do local o = workspace:FindFirstChild(n) if o then o:Destroy() end end
local f = Instance.new('Folder') f.Name = 'QABeasts' f.Parent = workspace
local base = CFrame.new(0, 900, 0)
local floor = Instance.new('Part') floor.Size = Vector3.new(400, 2, 400) floor.CFrame = base * CFrame.new(0, -1, 0) floor.Anchored = true
floor.Color = Color3.fromRGB(118, 200, 84) floor.Material = Enum.Material.SmoothPlastic floor.Parent = f
local root = p.Character.HumanoidRootPart root.Anchored = true
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end
local cam = workspace.CurrentCamera
local RS = game:GetService('RunService') pcall(function() RS:UnbindFromRenderStep('QABeasts') end)
local function look(from, to) RS:BindToRenderStep('QABeasts', 3000, function() cam.CameraType = Enum.CameraType.Scriptable cam.FieldOfView = 40 cam.CFrame = CFrame.lookAt(from, to) end) end -- after the game's own camera
local function make(id, cf, mut)
	local m = PVC.BuildPetModel(id, 1, mut or 'None') m:PivotTo(cf) m.Parent = f
	local rig, walk = PVC.QAGait(m, cf)
	return m, rig, walk
end
local function beside(cf) p.Character:PivotTo(cf * CFrame.new(0, 3, 0)) end
"""
MOVE = STAGE + """
local m, rig, walk = make('%s', base)
local mv = Moves.New(rig, m, '%s') rig.move = mv
if not mv then return 'NO MOVE' end
local h, _, s = rig.h, m:GetBoundingBox()
beside(base * CFrame.new(-(0.5 * s.X + 3), 0, 1))
local far = 0.9 * math.max(h * 1.5, s.X, s.Z) + 4
look((base * CFrame.new(0.55 * far, 0.55 * h + 1, -1.0 * far)).Position, (base * CFrame.new(-1, 0.5 * h, -0.1 * s.Z)).Position)
workspace:SetAttribute('QABeast', nil)
task.spawn(function()
	local t0, n = os.clock(), 0
	while os.clock() - t0 < 60 and m.Parent do
		local dt = RS.RenderStepped:Wait()
		walk(0, dt, false)
		local ask = workspace:GetAttribute('QABeast')
		if ask and ask ~= n then n = ask mv:Play(true) end
		workspace:SetAttribute('QABeastT', if mv.on then mv.t else -1)
	end
end)
task.wait(1.2)
return string.format('TIME %%.2f high %%.1f', mv.move.Time, h)"""
REEL = STAGE + """
local id, gate = '%s', %s
local eye = nil
if gate then
	local W = require(game.ReplicatedStorage.Config.WorldConfig) base = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) * CFrame.new(-3, 0, -38)
	local ray = RaycastParams.new() ray.FilterType = Enum.RaycastFilterType.Exclude ray.FilterDescendantsInstances = { p.Character, f, workspace.PetVisuals }
	local hit = workspace:Raycast((base * CFrame.new(0, 30, 0)).Position, Vector3.new(0, -60, 0), ray) base += Vector3.new(0, hit.Position.Y - base.Y, 0)
	eye = function(at) return Vector3.new(at.X, base.Y + 5, at.Z) end
end
local m, rig, walk = make(id, base)
local mv = Moves.New(rig, m, id) rig.move = mv
if not mv then return 'NO MOVE' end
local h, _, s = rig.h, m:GetBoundingBox()
beside(base * CFrame.new(-(0.5 * s.X + 3), 0, 1))
local far = 0.9 * math.max(h * 1.5, s.X, s.Z) + 4
local from = (base * CFrame.new(0.55 * far, 0.55 * h + 1, -1.0 * far)).Position
look(if eye then eye(from) else from, (base * CFrame.new(-1, 0.5 * h, -0.1 * s.Z)).Position)
local v = Gait.Speed(rig.gait, false)
workspace:SetAttribute('QABeast', 0)
task.spawn(function()
	local on = 0
	while m.Parent do
		local dt = RS.RenderStepped:Wait()
		local ask = workspace:GetAttribute('QABeast')
		if ask == 1 and on == 0 then on = 1 mv:Play(true) end
		if ask == 2 and on == 1 then on = 2 mv:Stop() m:Destroy() m, rig, walk = make(id, base * CFrame.new(0, 0, v))
			beside(base * CFrame.new(-60, 0, 0)) local side = (base * CFrame.new(far, 0.45 * h + 0.5, 0)).Position
			look(if eye then eye(side) else side, (base * CFrame.new(0, 0.45 * h, 0)).Position) end
		walk(if on == 2 then v * dt else 0, dt, false)
	end
end)
task.wait(1)
return string.format('TIME %%.2f', mv.move.Time)"""
GAIT = STAGE + """
local id, front = '%s', %s
for i = -30, 30 do local s = floor:Clone() s.Size, s.CFrame, s.Color = Vector3.new(400, 0.1, 1), base * CFrame.new(0, 0, i * 2), Color3.fromRGB(150, 220, 112) s.Parent = f end -- stripes, to see a foot slide
local m, rig, walk = make(id, base * CFrame.new(0, 0, 14))
local a, h, _, s = rig.gait, rig.h, m:GetBoundingBox()
beside(base * CFrame.new(-80, 0, 0))
local air = if a.home == 'ground' then 0 elseif a.home == 'hover' then 1 else 0
local flies, v = a.home ~= 'ground' and a.home ~= 'hover', Gait.Speed(a, false)
local long = if flies then 15 else 8.5
local far = 0.72 * math.max(h * 1.55, s.X * 0.8, s.Z) + 3
local at, eye = base * CFrame.new(0, 0, 14), nil
RS:BindToRenderStep('QABeasts', 3000, function() cam.CameraType = Enum.CameraType.Scriptable cam.FieldOfView = 46
	local p = at.Position eye = if eye then eye:Lerp(p, 0.15) else p
	cam.CFrame = CFrame.lookAt(eye + (if front then Vector3.new(0.6 * far, 0.42 * h + 1, -far) else Vector3.new(1.1 * far, 0.3 * h + 0.5, 0)), eye + Vector3.new(0, 0.42 * h, 0)) end)
workspace:SetAttribute('QABeast', 0)
local function ramp(t, x, y) return math.clamp((t - x) / (y - x), 0, 1) end
task.spawn(function()
	local t = 0
	while m.Parent do
		local dt = RS.RenderStepped:Wait()
		if workspace:GetAttribute('QABeast') == 1 then t += dt end
		local go = ramp(t, 1.4, 1.75) - ramp(t, 6.6, 7)
		local turn = -(ramp(t, 4.4, 4.7) - ramp(t, 5.9, 6.2)) * math.rad(60) * dt
		if flies then
			air = ramp(t, 8.4, 9.2) - ramp(t, 13, 13.8)
			go += (ramp(t, 9, 9.8) - ramp(t, 12.4, 13.2)) * 1.6
			turn += (ramp(t, 10.4, 10.8) - ramp(t, 11.8, 12.2)) * math.rad(60) * dt
		end
		at = walk(go * v * dt, dt, false, turn, air) + Vector3.new(0, air * (if flies then 0.6 * h else 0), 0)
		if air > 0 and flies then for _, d in m:GetDescendants() do if d:IsA('BasePart') then d.CFrame += Vector3.new(0, air * 0.6 * h, 0) end end end
	end
end)
task.wait(1)
return string.format('LONG %%.1f', long)"""
EYES = STAGE + """
local id = '%s' --%s
local m, rig, walk = make(id, base)
local mv = Moves.New(rig, m, id) rig.move = mv
local _, s = m:GetBoundingBox() beside(base * CFrame.new(-80, 0, 0))
local head = m:FindFirstChild('EyeL', true) or m:FindFirstChild('LidL', true) or m:FindFirstChild('Head', true)
local other = m:FindFirstChild('EyeR', true) or m:FindFirstChild('LidR', true) or head
local at = (head.Position + other.Position) / 2 local far = math.max(3.2 * (head.Position - other.Position).Magnitude, 6 * head.Size.Y, 0.3 * rig.h)
look(at + Vector3.new(0.45, 0.1, -1).Unit * far, at)
workspace:SetAttribute('QABeast', 0)
task.spawn(function() local t, done = 0, false
	while m.Parent do local dt = RS.RenderStepped:Wait()
		if workspace:GetAttribute('QABeast') == 1 then t += dt end
		if t > 6 and not done and mv then done = true mv:Play(true) end
		walk(0, dt, false) end end)
task.wait(1)
return string.format('LONG %%.1f', 6 + (if mv then mv.move.Time else 0) + 13)"""
WALK = STAGE + """
local id, big, list = '%s', 1, {}
for i, how in { 'stand', 'walk 0', 'walk 0.25', 'walk 0.5', 'run 0', 'run 0.5' } do
	local m, rig, walk = make(id, base)
	local a, fast = rig.gait, string.sub(how, 1, 3) == 'run'
	local _, s = m:GetBoundingBox() big = math.max(big, s.Z, s.Y)
	if how == 'stand' then for _ = 1, 60 do walk(0, 1 / 60, false) end else
		local v, want = Gait.Speed(a, fast), tonumber(string.match(how, ' (.+)'))
		for _ = 1, 90 do walk(v / 60, 1 / 60, fast) end
		for _ = 1, 400 do if (a.ph - want) %% 1 < 0.03 then break end walk(v / 240, 1 / 240, fast) end
	end
	list[i] = m
end
for i, m in list do
	local want = base * CFrame.new(((i - 1) %% 3 - 1) * big * 1.3, 0, -math.floor((i - 1) / 3) * big * 1.3) * CFrame.Angles(0, math.rad(90), 0)
	local y0 = m.PrimaryPart.CFrame
	for _, d in m:GetDescendants() do if d:IsA('BasePart') then d.CFrame = want * y0:ToObjectSpace(d.CFrame) end end
end
beside(base * CFrame.new(-2.1 * big, 0, 2))
look((base * CFrame.new(0, big * 1.9, big * 3.6)).Position, (base * CFrame.new(-0.2 * big, big * 0.4, -big * 0.4)).Position)
task.wait(1.5) return 'ok'"""
COLOURS = STAGE + """
local id, big = '%s', 1
for i, mut in { 'None', 'Golden', 'Ruby', 'Diamond', 'Cosmic', 'Rainbow' } do
	local m, rig, walk = make(id, base, mut)
	local _, s = m:GetBoundingBox() big = math.max(big, s.X, 0.8 * s.Z)
	local cf = base * CFrame.new(((i - 1) %% 3 - 1) * big * 1.25, 0, -math.floor((i - 1) / 3) * big * 1.5) * CFrame.Angles(0, math.rad(148), 0)
	local y0 = m.PrimaryPart.CFrame
	for _, d in m:GetDescendants() do if d:IsA('BasePart') then d.CFrame = cf * y0:ToObjectSpace(d.CFrame) end end
end
beside(base * CFrame.new(-1.9 * big, 0, 1))
look((base * CFrame.new(0, big * 1.9, big * 3.3)).Position, (base * CFrame.new(-0.15 * big, big * 0.3, -big * 0.6)).Position)
task.wait(2) return 'ok'"""


def cli(code):
    return studio.run(code, "Client")


def shot(name):
    png = OUT / (name + ".png")
    os.environ["STUDIO_SHOT"] = str(png)
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})
    if not png.exists():
        print("NO PICTURE", name, flush=True)
        return None
    Image.open(png).convert("RGB").save(png.with_suffix(".jpg"), quality=90)
    png.unlink()
    print("PICTURE", png.with_suffix(".jpg"), flush=True)


WHERE = LP + """local m = workspace.PetVisuals[if %s then 'Followers' else 'Pedestals']:FindFirstChild('%s')
if not m then return 'NOT THERE' end
local cam, h = workspace.CurrentCamera, m:GetExtentsSize().Y
local why = 'clear' local q, on = cam:WorldToScreenPoint(m.PrimaryPart.Position + Vector3.new(0, 0.45 * h, 0))
for _, g in p.PlayerGui:GetGuiObjectsAtPosition(q.X, q.Y) do if g.Active or g:IsA('GuiButton') then on, why = false, g:GetFullName() end end -- a sign or a button takes the click
if cam.CameraType == Enum.CameraType.Scriptable then on, why = false, 'the camera is held' end -- a film runs
return string.format('AT %%d %%d %%s TAPS %%d %%s', q.X, q.Y, tostring(on), m:GetAttribute('QATaps') or 0, why)"""


def where(pet, beside):
    return re.search(r"AT (-?\d+) (-?\d+) (\w+) TAPS (\d+)[^\n\"]*", cli(WHERE % ("true" if beside else "false", pet)))


def pen(pets):
    studio.run(f"local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('EquippedPetSpecies', '{pets[0]}') p:SetAttribute('EquippedPetScale', 1) return 1", "Server")
    cli(LP + "local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) p.Character:PivotTo(f * CFrame.new(5, 5, -22) * CFrame.Angles(0, math.pi, 0)) task.wait(1) "
        "local c = workspace.CurrentCamera c.CFrame = CFrame.lookAt(f * Vector3.new(5, 14, -36), f * Vector3.new(0, 4, 0)) task.wait(2) return 1")
    kind = "local function t() return workspace.CurrentCamera.CameraType.Name end return t()"
    for beside, pet in [(True, pets[0]), *((False, p) for p in pets)]:
        name, hit, w = ("the follower " if beside else "in the pen ") + pet, False, None
        for _ in range(25):                     # they walk about, and a notice may cover them: click when one is in the picture, clear of the HUD
            w = where(pet, beside)
            if not w or w[3] != "true" or not (250 < int(w[1]) < 1700 and 90 < int(w[2]) < 950):
                time.sleep(1)
                continue
            studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(w[1]), "y": int(w[2])}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
            time.sleep(0.5)
            after = where(pet, beside)
            if after and int(after[4]) > int(w[4]):
                hit = True
                time.sleep(0.7)
                shot(f"tap_{'beside_' if beside else ''}{pet}")
                time.sleep(2)
                break
            time.sleep(1)
        print("TAP", name, "answered the click with its move" if hit else "DID NOT ANSWER", w and w[0], "camera", cli(kind).strip()[-12:], flush=True)
    cli(LP + "p:SetAttribute('QAOpenScreen', 'Pets') task.wait(2.5) return 1")
    shot("window")
    cli(LP + "p:SetAttribute('QAOpenScreen', '') return 1")


def fill(n, muts=("None",) * 10, only=()):
    """the section's installed creatures (or only these) into the pen next to his, the rarest beside him"""
    which = "table.find(only, d.Id)" if only else f"d.Section == {n}"
    return json.loads(re.search(r"\[.*\]", studio.run(f"""local P = require(game.ReplicatedStorage.Config.PetsConfig) local p = game:GetService('Players'):GetPlayers()[1]
local plot, list, only = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex') % 8 + 1], {{}}, game:GetService('HttpService'):JSONDecode('{json.dumps(list(only))}')
for _, d in P.List do local m = game.ReplicatedStorage.Assets.Pets:FindFirstChild(d.Id) if {which} and m and m:GetAttribute('GameHeight') then table.insert(list, d) end end
table.sort(list, function(a, b) return P.Rarities[a.Rarity].Tier > P.Rarities[b.Rarity].Tier end)
local ids, muts = {{}}, game:GetService('HttpService'):JSONDecode('{json.dumps(muts)}')
for k = 1, 10 do local ped, d = plot['Pedestal_' .. k], list[k]
	ped:SetAttribute('Unlocked', true) ped:SetAttribute('PetScale', 1) ped:SetAttribute('PetSize', 'Normal') ped:SetAttribute('PetMut', if d then muts[k] else 'None') ped:SetAttribute('PetRarity', if d then d.Rarity else 'Common') ped:SetAttribute('PetSpecies', if d then d.Id else '')
	if d then table.insert(ids, d.Id) end end
if list[1] then p:SetAttribute('EquippedPetSpecies', list[1].Id) p:SetAttribute('EquippedPetScale', 1) end
return game:GetService('HttpService'):JSONEncode(ids)""", "Server"))[0])


ROAM = LP + r"""local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1)
local K, long, go = 0.92, SECONDS, p.Character.HumanoidRootPart
local pets = {}
for _, m in workspace.PetVisuals.Pedestals:GetChildren() do
	if (f:PointToObjectSpace(m.PrimaryPart.Position) * Vector3.new(1, 0, 1)).Magnitude < 25 then
		local _, s = game.ReplicatedStorage.Assets.Pets[m.Name]:GetBoundingBox()
		table.insert(pets, { m = m, s = s * m:GetScale() / game.ReplicatedStorage.Assets.Pets[m.Name]:GetScale(), way = 0, far = 0 })
	end
end
local function deep(a, b) -- how far two turned boxes are in each other
	local least = math.huge
	for _, q in { a, b } do for _, v in { q.r, q.l } do
		local r = 0
		for _, o in { a, b } do r += K * o.s.X / 2 * math.abs(v:Dot(o.r)) + K * o.s.Z / 2 * math.abs(v:Dot(o.l)) end
		least = math.min(least, r - math.abs((a.at - b.at):Dot(v)))
	end end
	return least
end
local t0, most, some, n, touch, worst, shows, came = os.clock(), 0, 0, 0, 0, 0, {}, false
while os.clock() - t0 < long do
	local dt = task.wait(0.25) n += 1
	if not came and os.clock() - t0 > 2 then came = true p.Character:PivotTo(f * CFrame.new(5, 5, -21) * CFrame.Angles(0, math.pi, 0)) end
	local moving = 0
	for _, q in pets do
		local c = f:ToObjectSpace(q.m.PrimaryPart.CFrame)
		local at = c.Position * Vector3.new(1, 0, 1)
		q.v = if q.at then (at - q.at).Magnitude / dt else 0
		q.way += q.v * dt q.first = q.first or at q.far = math.max(q.far, (at - q.first).Magnitude)
		q.at, q.y, q.r, q.l = at, c.Position.Y, c.RightVector, c.LookVector
		moving += if q.v > 0.7 then 1 else 0
	end
	most, some = math.max(most, moving), some + if moving > 0 then 1 else 0
	for i, a in pets do for j = i + 1, #pets do local b = pets[j]
		if a.y < b.y + 0.9 * b.s.Y and b.y < a.y + 0.9 * a.s.Y then local d = deep(a, b)
			if d > 0.15 then touch += 1 if d > worst then worst = d shows[1] = a.m.Name .. '-' .. b.m.Name end end end
	end end
end
local r = {} for _, q in pets do table.insert(r, string.format('%s %.0f/%.0f', q.m.Name, q.way, q.far)) end
return string.format('ROAM %d pets, somebody moves %.0f%%, at most %d at once, touching %d of %d looks, deepest %.1f studs %s | way/farthest: %s', #pets, 100 * some / n, most, touch, n, worst, shows[1] or '', table.concat(r, ', '))"""
WALKER = LP + """local W = require(game.ReplicatedStorage.Config.WorldConfig) local f, was = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1), {}
for _, m in workspace.PetVisuals.Pedestals:GetChildren() do was[m] = m.PrimaryPart.Position end task.wait(0.2)
local best, name = 0.2, 'NONE' for m, at in was do local d = ((m.PrimaryPart.Position - at) * Vector3.new(1, 0, 1)).Magnitude if d > best and d < 5 and (f:PointToObjectSpace(at) * Vector3.new(1, 0, 1)).Magnitude < 25 then best, name = d, m.Name end end
return 'WALKS ' .. name"""


def tap_walking():
    cli("workspace:SetAttribute('QACam', true) task.wait(0.1) workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1")     # a call cannot unbind what another one bound
    cli(LP + "local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1) p.Character:PivotTo(f * CFrame.new(5, 5, -22) * CFrame.Angles(0, math.pi, 0)) task.wait(1) "
        "local c = workspace.CurrentCamera c.CFrame = CFrame.lookAt(f * Vector3.new(5, 17, -40), f * Vector3.new(0, 3, 0)) task.wait(1) return 1")
    missed = []
    for _ in range(60):
        pet = re.search(r"WALKS (\w+)", cli(WALKER))[1]
        w = where(pet, False) if pet != "NONE" else None
        if not w or w[3] != "true" or not (100 < int(w[1]) < 1800 and 90 < int(w[2]) < 950):
            missed.append(f"{pet} {w and w[0]}")
            continue
        studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(w[1]), "y": int(w[2])}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
        time.sleep(0.4)
        after = where(pet, False)
        missed.append(f"{pet} clicked {w[0]}, then {after and after[0]}")
        if after and int(after[4]) > int(w[4]):
            still = cli(WALKER)
            shot("tap_walking")
            print("TAP on", pet, "while it walked: it made its move;", "it stands" if pet not in still else "IT WALKS ON", flush=True)
            break
    else:
        print("TAP: NO WALKING ONE ANSWERED", *dict.fromkeys(missed), sep=" | ", flush=True)


def roam(pets):
    import overlap_shots as O
    print("ROAM", *fill(0, only=pets), flush=True)
    studio.run("game:GetService('Players'):GetPlayers()[1]:SetAttribute('EquippedPetSpecies', '') return 1", "Server")
    full = len(pets) > 5
    if full:                                    # before the films hold the camera
        time.sleep(8)
        tap_walking()
    away = LP + "local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1) p.Character:PivotTo(f * CFrame.new(0, 5, -85)) return 1"
    cli(away)
    cli(LP + """local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1)
workspace:SetAttribute('QACam', nil) game:GetService('RunService'):BindToRenderStep('QARoam', 3000, function() if workspace:GetAttribute('QACam') then return end local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 62 c.CFrame = CFrame.lookAt(f * Vector3.new(2, 13, -33), f * Vector3.new(0, 3, 0)) end) return 1""")
    time.sleep(9)
    for screen in ("pc_16x9", "phone_20x9")[:2 if full else 1]:
        O.device(screen)
        cli(away)
        time.sleep(4)
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        print(screen, cli(ROAM.replace("SECONDS", "25")).strip()[-900:], flush=True)
        v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if v:
            src = v[1].replace("\\\\", "\\")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-an", "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "23", str(OUT / f"roam_{len(pets)}_{screen}.mp4")])
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", "fps=0.64,scale=640:-2,tile=4x4", "-frames:v", "1", str(OUT / f"roam_{len(pets)}_{screen}.jpg")])
            print("PICTURE", OUT / f"roam_{len(pets)}_{screen}.jpg", flush=True)
    if not full:
        return
    for setting in ("ReducedMotion", "LowEffects"):
        cli("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { %s = true }) task.wait(2) return 1" % setting)
        print(setting, cli(ROAM.replace("SECONDS", "40")).strip()[-900:], flush=True)
        cli("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { %s = false }) task.wait(1) return 1" % setting)


def section(n):
    pets = fill(n)
    print("SECTION", n, len(pets), *pets, flush=True)
    if not pets:
        return
    cli(LP + "local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1) p.Character:PivotTo(f * CFrame.new(14, 5, -34) * CFrame.Angles(0, math.pi, 0)) "
        "for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end task.wait(5) "
        "local c, RS = workspace.CurrentCamera, game:GetService('RunService') RS:BindToRenderStep('QAPen', 3000, function() c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 55 c.CFrame = CFrame.lookAt(f * Vector3.new(0, 24, -34), f * Vector3.new(0, 1, 1)) end) task.wait(1) return 1")
    shot(f"section_{n}_pen")
    cli("""game:GetService('RunService'):UnbindFromRenderStep('QAPen') local p = game:GetService('Players').LocalPlayer local c, RS = workspace.CurrentCamera, game:GetService('RunService')
RS:BindToRenderStep('QAPen', 3000, function() local m = workspace.PetVisuals.Followers:FindFirstChildOfClass('Model') if not m then return end
local at, h, r = m.PrimaryPart.CFrame, m:GetExtentsSize(), p.Character.HumanoidRootPart.Position
local far = 0.8 * math.max(h.X, h.Y * 1.5, h.Z) + 9 c.CameraType = Enum.CameraType.Custom c.FieldOfView = 55
c.CFrame = CFrame.lookAt((at * CFrame.new(-0.45 * far, 0.5 * h.Y + 2, -far)).Position, at.Position:Lerp(r, 0.2) + Vector3.new(0, 0.42 * h.Y, 0)) end) task.wait(1) return 1""")
    shot(f"section_{n}_beside")
    for _ in range(4):
        w = where(pets[0], True)
        if not w:
            break
        studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(w[1]), "y": int(w[2])}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
        time.sleep(0.4)
        after = where(pets[0], True)
        if after and int(after[4]) > int(w[4]):
            time.sleep(0.5)
            shot(f"section_{n}_move")
            print("  the click on", pets[0], "was answered", flush=True)
            break
        time.sleep(1)                           # it was busy with a move of its own
    else:
        print("  the click on", pets[0], "WAS NOT ANSWERED", flush=True)
    cli("game:GetService('RunService'):UnbindFromRenderStep('QAPen') return 1")


def move(pet):
    said = cli(MOVE % (pet, pet))
    m = re.search(r"TIME ([\d.]+)", said)
    if not m:
        return print(pet, "FAILED", said[-300:], flush=True)
    time.sleep(0.5)
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    marks = cli("""local RS, out = game:GetService('RunService'), {}
local t0 = os.clock() for n = 1, 2 do task.wait(0.5) workspace:SetAttribute('QABeast', n) table.insert(out, os.clock() - t0) task.wait(%s + 0.7) end return 'AT ' .. table.concat(out, ' ')""" % m[1])
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    v = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not v:
        return print(pet, "NO VIDEO", r[-200:], flush=True)
    src, at = v[1].replace("\\\\", "\\"), [float(x) for x in re.search(r"AT ([\d. ]+)", marks)[1].split()]
    long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout or 0)
    total = at[1] + float(m[1]) + 0.7
    start = long - total + at[1]                # the clip starts a little before the clock and ends with it
    cells = []
    for i in range(12):
        png = OUT / f"_{i}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, start + float(m[1]) * (i + .5) / 12):.3f}", "-i", src, "-frames:v", "1", "-vf", "scale=560:-2", str(png)])
        if png.exists():
            cells.append(Image.open(png).convert("RGB").copy())
            png.unlink()
    if cells:
        w, h = cells[0].size
        sheet = Image.new("RGB", (w * 4, h * 3))
        for i, c in enumerate(cells):
            sheet.paste(c, (i % 4 * w, i // 4 * h))
        sheet.save(OUT / f"move_{pet}.jpg", quality=88)
        print("PICTURE", OUT / f"move_{pet}.jpg", said[-40:].strip(), flush=True)
    if "clip" in sys.argv:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, start - .3):.2f}", "-i", src, "-an", "-vf", "scale=960:-2", "-c:v", "libx264", "-crf", "24", str(OUT / f"move_{pet}.mp4")])
        print("CLIP", OUT / f"move_{pet}.mp4", flush=True)


def swap(n):
    pets = fill(n, ("None", "Golden", "None", "Ruby", "None", "Diamond", "None", "Cosmic", "None", "None"))
    cli(LP + """local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex') % 8 + 1)
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end
local u, t0 = 0, nil
game:GetService('RunService'):BindToRenderStep('QAPen', 3000, function() local c = workspace.CurrentCamera t0 = t0 or workspace:GetAttribute('QASwap') u = if t0 then math.clamp((workspace:GetServerTimeNow() - t0) / 6, 0, 1) else 0
local far = 130 - 100 * u c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 50 c.CFrame = CFrame.lookAt(f * Vector3.new(0, 0.45 * far, -0.9 * far), f * Vector3.new(0, 3, 0)) end) task.wait(3) return 1""")
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    said = cli(LP + """workspace:SetAttribute('QASwap', workspace:GetServerTimeNow()) local r = {} for i = 1, 12 do task.wait(0.5) local twins, whole = #workspace.PetVisuals.PedestalsFar:GetChildren(), #workspace.PetVisuals.Pedestals:GetChildren()
table.insert(r, twins .. '/' .. whole) end return 'TWINS ' .. table.concat(r, ' ')""")
    v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
    cli("workspace:SetAttribute('QASwap', nil) game:GetService('RunService'):UnbindFromRenderStep('QAPen') return 1")
    print("SWAP", n, *pets, said.strip()[-120:], flush=True)
    if v:
        src = v[1].replace("\\\\", "\\")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-an", "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "22", str(OUT / f"section_{n}_swap.mp4")])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", "fps=2,scale=800:-2,tile=3x4", "-frames:v", "1", str(OUT / f"section_{n}_swap.jpg")])
        print("PICTURE", OUT / f"section_{n}_swap.jpg", flush=True)


SIGNS = LP + """local C, R = require(game.ReplicatedStorage.Config.PetsConfig), {}
local key, bad = {}, 0 -- a letter -> its place on the sheet of letters: the same on every sign
local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
for round = 1, 2 do for k = 1, 10 do local ped = plot['Pedestal_' .. k] local sign, id = ped:FindFirstChild('Sign'), ped:GetAttribute('PetSpecies')
	if id ~= '' and sign then
		local t, face = sign:FindFirstChild('Title', true), nil
		face = t:FindFirstChild('Sculpt') and t.Sculpt.Face
		local want, i, wrong = C.Get(id).Name, 0, 0
		for ch in string.gmatch(t.Text, '%S') do i += 1 local c = face and face:GetChildren()[i]
			local at = if c and c.Visible then tostring(c.ImageRectOffset) else 'none' if c then ch ..= tostring(c.Image) end
			if at == 'none' then wrong += 1 elseif not key[ch] then key[ch] = at elseif key[ch] ~= at then wrong += 1 end end
		local shown = 0 for _, c in if face then face:GetChildren() else {} do if c.Visible then shown += 1 end end
		if string.lower(t.Text) ~= string.lower(want) or shown ~= i then wrong += 100 end
		if round == 2 then bad += if wrong > 0 then 1 else 0 table.insert(R, string.format('%d %s: text "%s", letters %d of %d, wrong %d', k, want, t.Text, shown, i, wrong)) end
	end end end
return 'SIGNS ' .. bad .. ' wrong | ' .. table.concat(R, ' | ')"""
BUTTON = LP + """local best for _, d in p.PlayerGui:GetDescendants() do
if d:IsA('GuiObject') and d.Name == '%s' and d.AbsoluteSize.X > 8 then local on, q = true, d while q and q:IsA('GuiObject') do on = on and q.Visible q = q.Parent end
if on and q and q:IsA('LayerCollector') and q.Enabled then best = d break end end end
if not best then return 'NONE' end local c = best.AbsolutePosition + best.AbsoluteSize / 2 return string.format('AT %%d %%d', c.X, c.Y)"""


def press(name):
    m = re.search(r"AT (-?\d+) (-?\d+)", cli(BUTTON % name))
    if m:
        studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(m[1]), "y": int(m[2])}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
    print("  pressed" if m else "  NO BUTTON", name, flush=True)
    time.sleep(1.2)
    return bool(m)


def signs():
    pens = LP + "local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) p.Character:PivotTo(f * CFrame.new(3, 5, %s) * CFrame.Angles(0, %s, 0)) task.wait(%s) return 1"
    over = LP + """local W = require(game.ReplicatedStorage.Config.WorldConfig) local f, c = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')), workspace.CurrentCamera workspace:SetAttribute('QACam', true)
game:GetService('RunService'):BindToRenderStep('QASigns', 3000, function() if not workspace:GetAttribute('QACam') then return end c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 70 c.CFrame = CFrame.lookAt(f * Vector3.new(0, 20, -30), f * Vector3.new(0, 5, 0)) end) return 1"""
    cli(pens % ("-24", "math.pi", "3"))
    cli(over)
    time.sleep(2)
    print("before:", cli(SIGNS).strip()[-900:], flush=True)
    for step in ("take out", "place best", "merge", "delete"):
        cli("workspace:SetAttribute('QACam', nil) task.wait(0.1) workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1")
        cli(pens % ("-95", "0", "2"))            # out of the signs' sight, his back to the pen
        cli(LP + "p:SetAttribute('QAOpenScreen', '') task.wait(0.2) p:SetAttribute('QAOpenScreen', 'Pets') task.wait(2) return 1")
        if step == "take out":
            press("Place1")
            press("Pen")
            press("Place2")
            press("Pen")
        elif step == "place best":
            press("PlaceBest")
        else:
            press("b0" if step == "merge" else "b3")   # a chick
            press("Merge" if step == "merge" else "Delete")
            press("Yes")
        shot("signs_" + step.replace(" ", "_"))
        cli(LP + "p:SetAttribute('QAOpenScreen', '') return 1")
        time.sleep(1)
        cli(pens % ("-24", "math.pi", "3"))
        cli("workspace:SetAttribute('QACam', true) task.wait(1.5) return 1")
        print("after", step + ":", cli(SIGNS).strip()[-900:], flush=True)
    shot("signs")


def ids(n):
    return re.findall(r"\w+", re.search(r"IDS ([\w ]*)", studio.run(f"""local r = {{'IDS'}} local C = require(game.ReplicatedStorage.Config.PetsConfig) for _, d in if {n} == 17 then C.Exclusives else C.List do
local m = game.ReplicatedStorage.Assets.Pets:FindFirstChild(d.Id) if ({n} == 17 or d.Section == {n}) and m and m:GetAttribute('GameHeight') then table.insert(r, d.Id) end end return table.concat(r, ' ')""", "Server"))[1])


def gait(pets, name, pool, eyes=False):
    """both views of each -> a strip of twelve pictures a view; eyes = one view, its head, 24 pictures"""
    film, name, many = (EYES, "eyes_" + name, 24) if eyes else (GAIT, "gait_" + name, 12)
    def strip(pet, src, long, view):
        out = OUT / f"{name}_{pet}_{view}.mp4"
        had = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout or 0)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, had - long):.2f}", "-i", src, "-an", "-vf", "crop=ih*1.35:ih,scale=720:-2", "-c:v", "libx264", "-crf", "22", str(out)])
        png = OUT / f"_{pet}_{view}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf", f"fps={many / long:.4f},scale=300:-2,tile=12x{many // 12}", "-frames:v", "1", str(png)])
        im = Image.open(png).convert("RGB").copy() if png.exists() else None
        png.unlink(missing_ok=True)
        return im
    jobs = []
    for pet in pets:
        for view in ("head",) if eyes else ("side", "front"):
            m = re.search(r"LONG ([\d.]+)", cli(film % (pet, "true" if view == "front" else "false")))
            if not m:
                print(pet, "FAILED", flush=True)
                break
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            cli(f"workspace:SetAttribute('QABeast', 1) task.wait({m[1]}) return 1")
            v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
            if v:
                jobs.append((pet, view, pool.submit(strip, pet, v[1].replace("\\\\", "\\"), float(m[1]), view)))
        print("GAIT", pet, flush=True)
    rows = [(p, v, j.result()) for p, v, j in jobs]
    rows = [r for r in rows if r[2]]
    W, H = rows[0][2].size
    for n in range(0, len(rows), 12):
        part = rows[n:n + 12]
        sheet = Image.new("RGB", (W, (H + 18) * len(part)), (20, 20, 30))
        for i, (p, v, im) in enumerate(part):
            ImageDraw.Draw(sheet).text((4, i * (H + 18) + 3), f"{p}, {v}: " + ("looks about, its own move, rests" if eyes else "stands, sets out, walks, turns, stops"), fill=(255, 255, 255))
            sheet.paste(im.crop((0, 0, W, H)), (0, i * (H + 18) + 18))
        sheet.save(OUT / f"{name}_{n // 12 + 1}.jpg", quality=86)
        print("PICTURE", OUT / f"{name}_{n // 12 + 1}.jpg", flush=True)


BEHIND = LP + """p.CameraMode = Enum.CameraMode.Classic local c, RS = workspace.CurrentCamera, game:GetService('RunService')
local r, hum = p.Character.HumanoidRootPart, p.Character.Humanoid
local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex'))
p.Character:PivotTo(f * CFrame.new(-6, 4, -60) * CFrame.Angles(0, math.pi, 0)) task.wait(3)
local eye = nil
RS:BindToRenderStep('QABehind', 3000, function() local m = workspace.PetVisuals.Followers:FindFirstChildOfClass('Model') if not m then return end
	local at = r.Position:Lerp(m:GetPivot().Position, 0.5) + Vector3.new(0, 4, 0) eye = if eye then eye:Lerp(at, 0.12) else at
	local far = 13 + 0.9 * m:GetExtentsSize().Magnitude c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 55 c.CFrame = CFrame.lookAt(eye + (f.Rotation * Vector3.new(0.75, 0.36, -0.7)).Unit * far, eye) end)
local t = 0 while t < 14 do local dt = RS.RenderStepped:Wait() t += dt
	local go = if t < 1.5 or t > 11.5 then Vector3.zero elseif t < 5 then Vector3.new(1, 0, 0) elseif t < 8 then Vector3.new(0.2, 0, -1) else Vector3.new(-1, 0, 0.1)
	hum:Move(f:VectorToWorldSpace(go)) if t > 6 and t < 6.05 then hum.Jump = true end end
RS:UnbindFromRenderStep('QABehind') c.CameraType = Enum.CameraType.Custom return 'WALKED'"""


def follow(pets, kind):
    """behind = he runs through the hub, turns and jumps, the pet with him; fly = a whole real flight from his own camera, the pet behind him"""
    mut = next((a[4:] for a in sys.argv if a.startswith("mut=")), "None")
    start = (ROOT / "tools/gates/m1_start.luau").read_text(encoding="utf-8")
    for pet in pets:
        studio.run(f"local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('EquippedPetScale', 1) p:SetAttribute('EquippedPetMut', '{mut}') p:SetAttribute('EquippedPetSpecies', '{pet}') return 1", "Server")
        time.sleep(3)
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        if kind == "behind":
            said = cli(BEHIND)
        else:
            print(studio.run(start, "Server")[-60:].strip(), flush=True)
            said = cli(LP + "local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 40 do task.wait(0.05) end local w = os.clock() - t task.wait(13) return 'FLEW ' .. w")
        v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        print(kind, pet, said.strip()[-120:], flush=True)
        if v:
            out = OUT / f"{kind}_{pet}.mp4"
            src = v[1].replace("\\\\", "\\")
            subprocess.run(["ffmpeg", "-y", "-v", "error", *(["-sseof", "-17"] if kind == "fly" else []), "-i", src, "-an", "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "22", str(out)])
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf", "fps=1,scale=640:-2,tile=4x4", "-frames:v", "1", str(out.with_suffix(".jpg"))])
            print("PICTURE", out.with_suffix(".jpg"), flush=True)
        if kind == "fly":                       # down, the reveal and home again before the next one
            cli(LP + "local t = os.clock() while not tostring(p:GetAttribute('AutoTestState')):match('^Done') and not tostring(p:GetAttribute('AutoTestState')):match('^Failed') and os.clock() - t < 110 do task.wait(0.25) end return tostring(p:GetAttribute('AutoTestState'))")


def cut(pet, src, back, length, kind):
    """the six pictures of a creature out of its film, whose end is `back` seconds after its move began, and the clip"""
    long = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout or 0)
    start, cells = long - back, []
    for i, t in enumerate([length * x for x in (.22, .42, .58, .78)] + [length + 1.25, length + 1.6]):
        png = OUT / f"_{pet}{i}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, start + t):.3f}", "-i", src, "-frames:v", "1", "-vf", "crop=ih*1.3:ih,scale=330:-2", str(png)])
        if png.exists():
            cells.append(Image.open(png).convert("RGB").copy())
            png.unlink()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, start - .2):.2f}", "-i", src, "-an", "-vf", "scale=960:-2", "-c:v", "libx264", "-crf", "26", str(OUT / f"{kind}_{pet}.mp4")])
    return cells


def reel(pets, pool, kind="reel"):
    studio.run("local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('EquippedPetSpecies', '') return 1", "Server")      # nobody stands before the camera
    films = {}
    for pet in pets:
        said = cli(REEL % (pet, "true" if kind == "gate" else "false"))
        m = re.search(r"TIME ([\d.]+)", said)
        if not m:
            print(pet, "FAILED", said[-300:], flush=True)
            continue
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        back = re.search(r"BACK ([\d.]+)", cli(f"""task.wait(0.4) local t0 = os.clock() workspace:SetAttribute('QABeast', 1) task.wait({m[1]} + 0.25)
workspace:SetAttribute('QABeast', 2) task.wait(2) return 'BACK ' .. os.clock() - t0"""))
        v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if v:
            films[pet] = pool.submit(cut, pet, v[1].replace("\\\\", "\\"), float(back[1]), float(m[1]), kind)
        else:
            print(pet, "NO VIDEO", flush=True)
    return films


def sheet(name, films):
    W, H = 330, 254
    out = Image.new("RGB", (W * 9 + 20, (2 * H + 26) * -(-len(films) // 3)), (20, 20, 30))
    for k, (pet, job) in enumerate(films.items()):
        x, y = k % 3 * (3 * W + 10), k // 3 * (2 * H + 26)
        ImageDraw.Draw(out).text((x + 6, y + 6), pet + "      1-4 its move, 5-6 walking", fill=(255, 255, 255))
        for i, c in enumerate(job.result()):
            out.paste(c.crop((0, 0, W, H)), (x + (i % 2 if i < 4 else 2) * W, y + 24 + (i // 2 if i < 4 else i - 4) * H))
    out.save(OUT / f"{name}_reel.jpg", quality=88)
    print("PICTURE", OUT / f"{name}_reel.jpg", *films, flush=True)


def bird():
    said = cli(LP + """local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) p.Character:PivotTo(f * CFrame.new(6, 5, -12) * CFrame.Angles(0, math.pi, 0))
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end
game:GetService('RunService'):BindToRenderStep('QABird', 3000, function() local m = workspace.PetVisuals.Pedestals:FindFirstChild('AngelCapybara') if not m then return end local h = m:GetExtentsSize().Y local c, at = workspace.CurrentCamera, m.PrimaryPart.CFrame
	c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 40 c.CFrame = CFrame.lookAt((at * CFrame.new(0.7 * h, 0.8 * h, -2.2 * h)).Position, (at * CFrame.new(0, 0.6 * h, 0)).Position) end)
for i = 1, 160 do task.wait(0.5) local m = workspace.PetVisuals.Pedestals:FindFirstChild('AngelCapybara') local b = m and m:FindFirstChild('Bird', true) if b and b.Transparency < 0.1 then task.wait(0.9) return 'BIRD THERE after ' .. i / 2 end end return 'NO BIRD in 80 s'""")
    print(said.strip()[-60:], flush=True)
    shot("bird")
    cli("game:GetService('RunService'):UnbindFromRenderStep('QABird') return 1")


def main():
    kinds = [a for a in sys.argv[1:] if a in ("moves", "walk", "colours", "pen", "sections", "reel", "gate", "gait", "eyes", "behind", "fly", "roam", "bird", "swap", "signs")]
    pets = [a for a in sys.argv[1:] if a not in ("moves", "walk", "colours", "pen", "sections", "reel", "gate", "gait", "eyes", "behind", "fly", "roam", "bird", "swap", "signs", "clip") and not a.startswith(("as=", "mut="))]
    if "signs" in kinds:
        pets = ["NebulaDragon", "MagmaHound", "MarbleCerberus", "ZenithGiraffe"]
    if "bird" in kinds:
        pets = ["AngelCapybara"]
    if not kinds or not pets:
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    pool, done = ThreadPoolExecutor(4), []
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    if "moves" in kinds:
        print(studio.sync(["CreatureMoves", "Pets/Moves/"])[-200:], flush=True)
    save = {"WingPower": 42000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 5, "TotalFlights": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 6}
    if {"pen", "signs", "bird"} & set(kinds):
        rarity = {p: json.loads((ROOT / "assets/models/Beasts" / f"{p}.json").read_text())["rarity"] for p in pets}
        save["OwnedPets"] = {f"u{i}": {"SpeciesId": p, "Rarity": rarity[p], "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False} for i, p in enumerate(pets)}
        if "signs" in kinds:                    # three alike for the merging, and better ones than those in the pen
            for i, (p, r) in enumerate((("SkyChick", "Common"), ("SkyChick", "Common"), ("SkyChick", "Common"), ("SkyChick", "Common"), ("CosmicLion", "Sacred"), ("SunScarab", "Primordial"))):
                save["OwnedPets"][f"b{i}"] = {"SpeciesId": p, "Rarity": r, "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False}
        save["EquippedPets"] = ["u0"]
        save["PlotSlots"] = [{"PetUid": f"u{i}", "PendingStardust": 0, "LastTickUnix": 0} for i in range(len(pets))]
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1")
        studio.call("start_stop_play", {"is_start": True})
        for _ in range(60):
            if cli(LP + "return tostring(p:GetAttribute('DataLoaded') and p:GetAttribute('ActiveState') == 'Hub')").strip().endswith("true"):
                break
            time.sleep(1)
        time.sleep(5)
        if "signs" in kinds:
            signs()
            pets = []
        if "sections" in kinds:
            for n in pets:
                section(int(n))
        if "swap" in kinds:
            for n in pets:
                swap(int(n))
        if "reel" in kinds:
            done = [(f"section_{n}", reel(ids(int(n)), pool)) for n in pets]
        if "gate" in kinds:
            done = [("gate", reel(pets, pool, "gate"))]
        if "gait" in kinds:
            gait(pets, next((a[3:] for a in sys.argv if a.startswith("as=")), "now"), pool)
        if "eyes" in kinds:
            gait(pets, next((a[3:] for a in sys.argv if a.startswith("as=")), "now"), pool, True)
        for k in ("behind", "fly"):
            if k in kinds:
                follow(pets, k)
        if "roam" in kinds:
            try:
                roam(pets)
            finally:
                cli('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1')
        if "bird" in kinds:
            bird()
        if {"sections", "reel", "gate", "gait", "eyes", "behind", "fly", "roam", "bird", "swap"} & set(kinds):
            pets = []
        if "pen" in kinds:
            pen(pets)
            kinds.remove("pen")
        for pet in pets:
            for k in kinds:
                if k == "moves":
                    move(pet)
                else:
                    said = cli((WALK if k == "walk" else COLOURS) % pet)
                    if "ok" not in said:
                        print(pet, k, "FAILED", said[-400:], flush=True)
                    shot(f"{k}_{pet}")
        con = studio.call("get_console_output", {})
        for line in dict.fromkeys(x for x in con.splitlines() if re.search(r"CreatureMoves|Stack Begin|attempt to|infinite yield", x)):
            print("CONSOLE", line[:220], flush=True)
    finally:
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1")
    for n, films in done:
        sheet(n, films)


if __name__ == "__main__":
    main()
