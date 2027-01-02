--!nocheck
-- NextStep (2027-01-02, the audit: after the tour "nothing tells him what to do"): what a new player can do now, one short line in the HUD's own coach line
-- (HUDController.SetCoach: plain words under the pill, no box, it takes no touch). The guide before it went on Day 21 (owner: "No arrows or guide"), so this
-- one is quiet: only on a first visit, only after WAIT seconds in which nothing else stands in the hub, never beside the big button of a place (UI/PromptUI),
-- which says its own word, and it is over after TEN minutes, or once he has trained and bought wings by himself.
--   Put your pet in the pen!     a pet waits in his bag and the pen has room: the whole first visit, beside the big button too, with the red mark on Pets
--   New wings at the Wing Shop!  he can pay for the next pair
--   Train at your pen!           it brings him nearer to the next section, and he has not just trained
--   Step on the Launch Pad!      else
--   Mount({ State, Calm = () -> nothing else stands in the hub, Say = (text or nil) })   Run()
--   PetWaits()      the first of them is true now
--   TrainsFor()     the section the training brings him to (TunnelRules.Road): nil once his flight reaches it, for then he should fly, and after the last one
--   JustTrained()   since his last flight, or less than REST seconds ago (the offer card "Train" asks it too)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WingsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local PenOffer = require(script.Parent:WaitForChild("PenOffer"))
local PromptUI = require(script.Parent:WaitForChild("PromptUI"))
local Rules = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("TunnelRules"))

local NextStep = {}

local WAIT, TEN, REST = 4, 600, 60 -- seconds

local o = nil
local first = false -- this is his first visit
local trainedAt, trained = -math.huge, false -- when he came out of the training last, and whether he has not flown since

function NextStep.TrainsFor()
	local r = Rules.Road(Kit.Num("BestZone", 0), Kit.Num("EquippedWingTier", 1), Kit.Trained(), Kit.SpeedPct())
	return if r.State == "fill" then r.Goal else nil
end

function NextStep.JustTrained()
	return trained or os.clock() - trainedAt < REST
end

function NextStep.PetWaits()
	return first and PenOffer.Waits()
end

local function line(age)
	if NextStep.PetWaits() then
		return "Put your pet in the pen!"
	end
	local tier = Kit.Num("WingTier", 1)
	if age > TEN or (trainedAt > 0 and tier > 1) or PromptUI.At() then
		return nil
	end
	local wings = WingsConfig.List[tier + 1]
	if wings and Kit.Num("Stardust", 0) >= wings.Cost then
		return "New wings at the Wing Shop!"
	end
	return if NextStep.TrainsFor() and not NextStep.JustTrained() then "Train at your pen!" else "Step on the Launch Pad!"
end

function NextStep.Mount(opts)
	o = opts
	local lp = Players.LocalPlayer
	lp:GetAttributeChangedSignal("Training"):Connect(function()
		if lp:GetAttribute("Training") ~= true then
			trainedAt, trained = os.clock(), true
		end
	end)
	o.State.Signals.FlightStateChanged:Connect(function(new)
		trained = trained and new ~= "Flying"
	end)
end

function NextStep.Run()
	while Players.LocalPlayer:GetAttribute("DataLoaded") ~= true do
		task.wait(0.5)
	end
	first = Kit.Num("BestZone", 0) < 1
	local from, calm = os.clock(), nil
	while first do
		task.wait(0.25)
		local now = os.clock()
		local text = if o.Calm() then line(now - from) else nil
		calm = if text then calm or now else nil
		o.Say(if calm and now - calm >= WAIT then text else nil)
	end
end

return NextStep
