--!nocheck
-- AskOnce (owner, 2027-01-02, agreed to: "ask once for a favorite and for notifications after a great pet"): Roblox's own two windows, each once in
-- his life. A new pet that is rare for its section makes it due; it comes when he stands in the hub with nothing else on the screen. The server
-- says whether and which (HubAction "Ask": never in his first ten minutes, the favorite first, the notifications with a later pet) and has noted
-- it before the window comes, so a "no" is final.
--   AskOnce.Mount({ State, HubAction, Calm = nothing else is on the screen })   AskOnce.Run()
-- Studio: the LocalPlayer's QAAsked says which one was asked; QANoAsk = true keeps the window itself away.
local AvatarEditorService = game:GetService("AvatarEditorService")
local ExperienceNotificationService = game:GetService("ExperienceNotificationService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))

local AskOnce = {}
local QUIET = 2 -- so many seconds nothing else may have been on the screen

local o = nil
local known = nil -- the pets he had; nil until his save is here
local due = false

local function rare(pet) -- for its section; a pet that is only sold has none
	local def = PetsConfig.Get(tostring(pet.SpeciesId or ""))
	return def ~= nil and not def.Exclusive and PetsConfig.Rung(def.Id, tonumber(pet.Zone)) == 3
end

local function look()
	local owned = o.State.Profile.OwnedPets
	if type(owned) ~= "table" then
		return
	end
	for uid, pet in owned do
		if known and not known[uid] and rare(pet) then
			due = true
		end
	end
	known = {}
	for uid in owned do
		known[uid] = true
	end
end

local function quiet()
	local since = os.clock()
	while os.clock() - since < QUIET do
		task.wait(0.2)
		if not o.Calm() then
			since = os.clock()
		end
	end
end

local function show(what)
	quiet()
	local me = Players.LocalPlayer
	if RunService:IsStudio() then
		me:SetAttribute("QAAsked", what)
		if me:GetAttribute("QANoAsk") then
			return
		end
	end
	local ok, err = pcall(function()
		if what == "Favorite" then
			AvatarEditorService:PromptSetFavorite(game.PlaceId, Enum.AvatarItemType.Asset, true)
		else
			ExperienceNotificationService:PromptOptIn()
		end
	end)
	if not ok then
		warn("[AskOnce] " .. what .. ": " .. tostring(err))
	end
end

function AskOnce.Mount(opts)
	o = opts
	look()
	o.State.Signals.ProfileChanged:Connect(function(keys)
		if table.find(keys, "OwnedPets") then
			look()
		end
	end)
	o.State.Signals.HubActionResult:Connect(function(action, ok, info)
		if action == "Ask" and ok and type(info) == "table" and info.What then
			show(info.What)
		end
	end)
end

function AskOnce.Run()
	while true do
		task.wait(1)
		if due then
			quiet()
			due = false
			local ok, can = pcall(function() -- no for who is under 13, has them on, or has seen that window in the last 30 days
				return ExperienceNotificationService:CanPromptOptInAsync()
			end)
			o.HubAction("Ask", { Notify = ok and can == true })
		end
	end
end

return AskOnce
