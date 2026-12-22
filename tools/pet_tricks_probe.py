"""Coordinator only (starts and stops Play). Every pet's Day 8 style really runs: for every species in PetsConfig build the model, attach
its style, step the idle layer and the aura, and play the signature trick to its end (the burst fires half way).
Prints PASS or the first error per species. A wrong property type in one burst used to stop a reveal's frame.
    python tools/pet_tricks_probe.py"""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

RUN = """local p = game:GetService('Players').LocalPlayer
local ps = p.PlayerScripts
local PVC, Styles = require(ps:WaitForChild('PetVisualController', 10)), require(ps:WaitForChild('Pets', 10):WaitForChild('PetStyles', 10))
local out, n = {}, 0
local Config = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
for _, t in game:GetService('ReplicatedStorage').Assets.Pets:GetChildren() do
	if not Config.Get(t.Name) then continue end -- a sculpt of a later section
	for _, mut in { 'None', 'Rainbow' } do
		local m
		local ok, err = pcall(function()
			m = PVC.BuildPetModel(t.Name, 1, mut, true)
			m:PivotTo(CFrame.new(0, 60, 0))
			m.Parent = workspace
			local h = Styles.Attach(m, t.Name, 'reveal', 1)
			assert(h, 'no style')
			local now = os.clock()
			h:Step(now, 0, true, false)
			assert(h:Trick(true), 'trick refused')
			for k = 1, 60 do now += 0.1 h:Step(now, 0, true, false) end
			assert(h.burstDone, 'the burst never fired')
			h:Destroy()
		end)
		if m then m:Destroy() end
		n += 1
		if not ok then table.insert(out, t.Name .. ' ' .. mut .. ': ' .. tostring(err)) end
	end
end
return (if #out == 0 then 'PASS ' else 'FAIL ') .. n .. ' runs ' .. table.concat(out, ' | ')"""

print("play", studio.call("start_stop_play", {"is_start": True})[-20:])
try:
    for _ in range(30):
        if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    print(studio.run(RUN, "Client").strip())
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
