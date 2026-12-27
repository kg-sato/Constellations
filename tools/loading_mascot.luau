-- Edit: copies the Angel Capybara next to the loading screen, so that it is there first (src/first/LoadingScreen.client.luau).
-- Run it again when the pet's model changes, then save the place:
--   python tools/studio_lock.py main -- python tools/studio.py luau tools/loading_mascot.luau Edit
local first = game:GetService("ReplicatedFirst")
local old = first:FindFirstChild("LoadingMascot")
if old then
	old:Destroy()
end
local pet = game:GetService("ReplicatedStorage").Assets.Pets.AngelCapybara:Clone()
pet.Name = "LoadingMascot"
local parts = 0
for _, p in pet:GetDescendants() do
	if p:IsA("BasePart") then
		if string.match(p.Name, "^Bird") then -- the bird of its hub trick
			p:Destroy()
		else
			parts += 1
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		end
	end
end
pet.Parent = first
return `LoadingMascot: {parts} parts in ReplicatedFirst`
