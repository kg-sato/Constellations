--!nocheck
-- PenOffer (owner, 2027-01-01: "add a button whenever you gain a new pet to immediately equip it and make sure that when its maxed it just says oen is
-- full instead of swapping the pets"): the two buttons at the end of every film that brings a pet, while its last picture stands.
--   PUT IN PEN     that very pet into a free space (HubAction PutInPen); of several as many as there is room for, the best first. A full pen: a grey
--                  "PEN IS FULL" that does nothing. Nothing is ever taken out for it
--   CONTINUE       on, without that. After PetsConfig.Wake.Ask seconds it goes on by itself. Not at his very first pet (2027-01-02: who pressed it there had
--                  no income at all, and nobody told him why): PUT IN PEN stands alone then, and waits LONE seconds for him
--   PenOffer.Ask(o) -> "pen" | "on" | "none"      yields until then. none = no pet of these is in his bag (a full bag, auto-delete): nothing is shown
--     o = { Pets = the server's records ({ Uid?, SpeciesId, SizeTier, MutMod }; without a Uid, as out of an egg or a bundle, the newest such pet he owns),
--           Low = the middle of the two (0.5) when they stand side by side at the lower edge, else one over the other at the right,
--               (Cards over them end at PenOffer.Top(): a phone keeps them off its own home line)
--           Auto = true: nobody looks on (Auto-Launch), Alive = () -> boolean: false ends it at once, Keys = false: he can walk about, so Enter, Space
--           and A are not the buttons' (else: the upper one, or CONTINUE when the pen is full) }
--   PenOffer.Button(parent, pets, o) -> p      the green one alone, for a window that has its own way on (UI/AirshipScreen); nil = none of them is his
--     o = Kit.button's (Rect, ZIndex), OnPlaced = fn      p = { Button, Box, Room = there was a space, First = these are all the pets he has, Busy,
--     Failed = the server did not take it, Put() }
--   PenOffer.Waits() -> boolean      a pet waits in his bag and the pen has a free space (UI/NextStep)
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local FilmSpeed = require(script.Parent.Parent:WaitForChild("Cine"):WaitForChild("FilmSpeed"))

local PenOffer = {}

local AUTO = 1.1 -- seconds they stand when nobody looks on
local LONE = 60 -- and how long the first pet's button waits; then home all the same, where UI/NextStep says it again
local DEAF = 0.35 -- seconds before they listen: he may still be tapping to skip
local FULL = "PEN IS FULL"
local TAKE = { [Enum.KeyCode.Return] = true, [Enum.KeyCode.Space] = true, [Enum.KeyCode.ButtonA] = true }

-- where the two at the lower edge begin, as a share of the whole screen's height
function PenOffer.Top()
	return if UserInputService.TouchEnabled then 0.8 else 0.845
end

local function serial(uid)
	return tonumber(string.match(uid, "%d+")) or 0 -- (HubServer and PetGachaServer count them up)
end

-- the pets of these that he owns and that do not stand in the pen yet (one he had frozen may), the best earner first
local function uidsOf(pets)
	local owned = Kit.Profile().OwnedPets or {}
	local uids, penned = {}, {}
	for _, slot in Kit.Profile().PlotSlots or {} do
		penned[slot.PetUid or ""] = true
	end
	for _, pet in pets do
		local uid = pet.Uid
		if uid == nil or uid ~= "" and not owned[uid] then
			uid = nil
			for id, own in owned do
				if own.SpeciesId == pet.SpeciesId and own.SizeTier == (pet.SizeTier or "Normal") and (own.MutMod or "None") == (pet.MutMod or "None")
					and not penned[id] and not table.find(uids, id) and (not uid or serial(id) > serial(uid)) then
					uid = id
				end
			end
		end
		if uid and uid ~= "" and not penned[uid] then
			table.insert(uids, uid)
		end
	end
	local found, earns = 0, {}
	for _ in Kit.Profile().UnlockedIndexIds or {} do
		found += 1
	end
	for _, uid in uids do
		earns[uid] = Kit.PetIncome(owned[uid], found)
	end
	table.sort(uids, function(a, b)
		return if earns[a] ~= earns[b] then earns[a] > earns[b] else serial(a) < serial(b)
	end)
	return uids
end

local function free()
	local slots, n = Kit.Profile().PlotSlots or {}, 0
	for k = 1, Kit.Num("MaxPedestals", 4) do
		n += if not slots[k] or (slots[k].PetUid or "") == "" then 1 else 0
	end
	return n
end

local function count(t)
	local n = 0
	for _ in t or {} do
		n += 1
	end
	return n
end

function PenOffer.Waits()
	local profile = Kit.Profile()
	local inside = 0
	for _, slot in profile.PlotSlots or {} do
		inside += if (slot.PetUid or "") ~= "" then 1 else 0
	end
	return count(profile.OwnedPets) > inside + count(profile.EquippedPets) and free() > 0 -- (the one that flies with him is in neither)
end

function PenOffer.Button(parent, pets, o)
	local uids = uidsOf(pets)
	if #uids == 0 then
		return nil
	end
	local room = free()
	local p = { Room = room > 0, First = count(Kit.Profile().OwnedPets) == #uids, Busy = false, Failed = false }
	function p.Put()
		if p.Busy or free() == 0 then
			return
		end
		p.Busy = true
		task.spawn(function()
			for _ = 1, 3 do -- (the server refuses two changes of a pen within a third of a second)
				local got, why = nil, nil
				local link = Kit.State().Signals.HubActionResult:Connect(function(action, ok, info)
					if action == "PutInPen" then
						info = if type(info) == "table" then info else {}
						got, why = ok, info.reason
					end
				end)
				Kit.HubAction("PutInPen", { Uids = uids })
				local sent = os.clock()
				while got == nil and os.clock() - sent < 3 and p.Box.Parent do
					task.wait()
				end
				link:Disconnect()
				if got then
					Kit.setButton(p.Button, "IN YOUR PEN!", "Gold")
					UITheme.pop(p.Button, 1.15, 0.3)
					Kit.State().PlaySfx("PetGreet", { Volume = 0.5, Pitch = 1.1 })
					if o.OnPlaced then
						o.OnPlaced()
					end
					return -- it stays busy: one press is all
				elseif why ~= "Slow down a little" then
					break
				end
				task.wait(0.35)
			end
			if free() == 0 then
				Kit.setButton(p.Button, FULL, "Slate")
			end
			p.Busy, p.Failed = false, true
		end)
	end
	local look = table.clone(o)
	look.Name, look.TSR, look.Corner = "PutInPen", true, 0.28
	look.Text = if room == 0 then FULL elseif #uids == 1 then "PUT IN PEN" else `PUT {math.min(room, #uids)} IN PEN`
	look.Kind = if room == 0 then "Slate" else "LimeTSR"
	look.OnActivated = o.OnActivated or p.Put
	p.Button, p.Box = Kit.button(parent, look)
	Kit.buttonIcon(p.Button, "icon_pets", nil, 3.6)
	p.Button.Label.TextWrapped = false
	p.Button.Label.TextScaled = true -- (again: unwrapping turns it off)
	if p.Room then
		UITheme.shine(p.Button, { Alpha = 0.45, Every = 2.6 })
	end
	return p
end

function PenOffer.Ask(o)
	FilmSpeed.Free(true) -- its round button lay on the corner of CONTINUE for its way out
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "PenOffer", 56)
	g.ScreenInsets, g.ClipToDeviceSafeArea = Enum.ScreenInsets.DeviceSafeInsets, false
	g:ClearAllChildren()
	local answer, from, go, goBox = nil, os.clock(), nil, nil
	local function heard(act)
		return function()
			if os.clock() - from > DEAF then
				act()
			end
		end
	end
	local pen
	pen = PenOffer.Button(g, o.Pets, { ZIndex = 4, OnActivated = heard(function()
		pen.Put()
	end), OnPlaced = function()
		goBox.Visible = false
		task.delay(0.7, function()
			answer = answer or "pen"
		end)
	end })
	if not pen then
		g:Destroy()
		return "none"
	end
	local auto = Players.LocalPlayer:GetAttribute("AutoTest")
	auto = o.Auto or type(auto) == "string" and auto ~= ""
	local alone = pen.First and pen.Room and not auto
	local function on()
		if not pen.Busy and not alone then
			answer = answer or "on"
		end
	end
	go, goBox = Kit.button(g, { Name = "Continue", Text = "CONTINUE", Kind = "Sky", TSR = true, Corner = 0.28, ZIndex = 4, OnActivated = heard(on) })
	UITheme.pop(pen.Button, 0.4, 0.3)
	UITheme.pop(go, 0.4, 0.3)
	local function place(mt)
		local low = o.Low
		local w, h = if low then math.min(0.26, 0.5 * mt.H / mt.W) else math.min(0.225, 0.46 * mt.H / mt.W), if mt.Touch then math.max(0.115, (if low then 48 else 54) / mt.H) else 0.115 -- a thumb's height on a phone
		for _, box in { pen.Box, goBox } do
			box.Size = UDim2.fromScale(w, h)
		end
		goBox.Visible = not alone
		pen.Box.Position = if low then UDim2.fromScale(if alone then low else low - 0.006 - w / 2, 0.98 - h / 2) else UDim2.fromScale(0.985 - w / 2, 0.905 - (if alone then 0.5 else 1.68) * h)
		goBox.Position = if low then UDim2.fromScale(low + 0.006 + w / 2, 0.98 - h / 2) else UDim2.fromScale(0.985 - w / 2, 0.905 - h / 2)
	end
	UITheme.watchLayout(g, place)
	local keys = UserInputService.InputBegan:Connect(function(input)
		if o.Keys ~= false and TAKE[input.KeyCode] and os.clock() - from > DEAF and not UserInputService:GetFocusedTextBox() and not GuiService.SelectedObject then
			if pen.Room then
				pen.Put()
			else
				on()
			end
		end
	end)
	if o.Keys ~= false and string.find(UserInputService:GetLastInputType().Name, "Gamepad") then
		GuiService.SelectedObject = if pen.Room then pen.Button else go
	end
	local last = if auto then AUTO elseif alone then LONE else PetsConfig.Wake.Ask
	while not answer and g.Parent and (not o.Alive or o.Alive()) and (pen.Busy or os.clock() - from < last) do
		task.wait()
		if alone and pen.Failed then -- it did not go in: CONTINUE comes after all
			alone, from, last = false, os.clock(), PetsConfig.Wake.Ask
			place(UITheme.metrics(g))
		end
	end
	keys:Disconnect()
	g:Destroy()
	return answer or "on"
end

return PenOffer
