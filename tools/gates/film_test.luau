-- Self-check of src/client/Cine/Film.luau (python tools/studio_lock.py coord -- python tools/studio.py luau tools/gates/film_test.luau)
local cine, box = game:GetService("StarterPlayer").StarterPlayerScripts.Cine, Instance.new("Folder")
local top, flight = Instance.new("Folder"), Instance.new("Folder") -- Film asks Flight/FXKit beside its own folder
box.Parent, flight.Name, flight.Parent = top, "Flight", top
local kit = cine.Parent.Flight.FXKit:Clone()
kit.Parent = flight
local fast = cine.FilmSpeed:Clone()
fast.Parent = box
local src = cine.Film:Clone()
src.Parent = box
local Film = require(src)
local fired, shakes = {}, 0
local moving = Vector3.new(0, 0, -50)
local f = Film.new({ Space = CFrame.new(100, 0, 0), Length = 10,
	Shots = { { At = 0, Cam = { Vector3.zero, Vector3.new(0, 10, 0), Vector3.new(0, 10, 90) }, Look = function() return moving end, Mm = { 35, 85 }, Ease = "Linear" },
		{ At = 4, Cam = Vector3.new(0, 0, 40), Look = Vector3.zero, Mm = 24, Blend = 0.5, Hand = 1, Roll = 10, Soft = 0.5, Grade = { Tint = Color3.new(1, 0.5, 0.5), In = 0.1 } } },
	Slow = { { At = 2, Speed = 0.25, For = 1, In = 0.1, Out = 0.1 } },
	Cues = { { At = 3, Do = function() table.insert(fired, "c") end }, { At = 1, Do = function() table.insert(fired, "a") end }, { At = 1, Shake = { 1, 1 } }, { At = 6, Do = function() table.insert(fired, "drop") end }, { At = 7, Keep = true, Do = function() table.insert(fired, "keep") end } },
	Shake = function() shakes += 1 end })
local cf, fov = f:View()
assert((cf.Position - Vector3.new(100, 0, 0)).Magnitude < 1e-3, "starts at its first point in Space")
assert(math.abs(fov - 37.85) < 0.05, "35 mm is 37.8 degrees")
assert(cf.LookVector:Dot((moving - cf.Position).Unit) > 0.9999, "a look function is a world point")
local real, prev, worst = 0, cf, 0
while f.T < 3.95 do
	f:Step(1 / 60)
	real += 1 / 60
	cf, fov = f:View()
	worst = math.max(worst, (cf.Position - prev.Position).Magnitude)
	prev = cf
end
assert(real > 4.6 and real < 5, "slow motion stretches the real time: " .. real)
assert(worst < 1.2, "evenly fast along an uneven curve, no jump: " .. worst)
assert(table.concat(fired) == "ac" and shakes == 1, "cues in time order: " .. table.concat(fired))
for _ = 1, 12 do
	f:Step(1 / 60)
	cf = f:View()
end
assert((cf.Position - Vector3.new(100, 0, 40)).Magnitude > 1, "a whip is still on its way after 0.15 s")
for _ = 1, 60 do
	f:Step(1 / 60)
	cf, fov = f:View()
end
assert((cf.Position - Vector3.new(100, 0, 40)).Magnitude < 1, "and arrives")
assert(math.abs(fov - Film.fov(24)) < 1e-3 and f:Shot() == 2)
f:Jump(9)
assert(table.concat(fired) == "ackeep", "a skip runs only the Keep cues: " .. table.concat(fired))
f:Stop()
local L = game:GetService("Lighting")
assert(not L:FindFirstChild("FilmGrade") and not L:FindFirstChild("FilmFocus") and not L:FindFirstChild("FilmWhip"), "Stop takes the lens off")
require(fast).Set(true)
local g = Film.new({ Length = 10, Shots = { { At = 0, Cam = Vector3.zero, Look = Vector3.new(0, 0, -9) } } })
g:Step(0.1)
assert(g.Rate == 2 and math.abs(g.T - 0.2) < 1e-6, "Fast Cutscenes doubles the clock: " .. g.T)
g.Top = 1.2
g:Step(0.1)
assert(g.Rate == 1.2 and math.abs(g.T - 0.32) < 1e-6, "but not past the film's own limit: " .. g.T)
g:Stop()
local function rolled(on: boolean): number -- Reduce Shakes takes the tilt and the sway, and nothing else
	require(kit).SetState({ Settings = { ReducedMotion = on } })
	local r = Film.new({ Length = 10, Shots = { { At = 0, Cam = { Vector3.zero, Vector3.new(0, 0, 40) }, Look = Vector3.new(0, 0, -90), Mm = { 20, 60 }, Roll = 20, Hand = 1, Ease = "Linear" } } })
	r:Step(2.5) -- (twice as fast since the test above)
	local view, lens = r:View()
	r:Stop()
	assert(math.abs(view.Position.Z - 20) < 0.5 and math.abs(lens - Film.fov(40)) < 0.1, "the lens travels and zooms with it, too")
	return math.abs(view.RightVector.Y)
end
assert(rolled(false) > 0.3 and rolled(true) < 1e-3, "Reduce Shakes: no roll")
src:Destroy()
return "FILM TEST PASS real=" .. string.format("%.2f", real)
