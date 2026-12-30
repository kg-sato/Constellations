--!nocheck
-- Toasts (S5, Wave 1; Day 11: the flat coloured bars of the owner's reference game): short bars stacked at the top centre on ScreenGui "Toasts" (DisplayOrder 30). At most 3
-- visible (the oldest leaves when a 4th arrives; the newest is the lowest), ~3.2 s each, the same text is ignored for 2 s (no spam). Kinds:
-- ClosestUpgrade, RareDrop, Error, Info, Reward (server Notify + local ClientState.Toast).
-- Read-only (Active = false): toasts never block taps, except kinds in TAPPABLE (ClosestUpgrade): a transparent hit
-- button 1.6x the toast height (>= 44 px on phones) calls Toasts.OnTap(kind, data), set by HUDController.
-- Wave 3: data.Life (seconds on screen, default LIFE).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local UIText = require(script.Parent:WaitForChild("UIText"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local Toasts = {}

local MAX = 3
local LIFE = 3.2
local DEDUPE = 2
local TW, TH, GAP = 0.8, 0.064, 0.012 -- toast size and gap in layout units (x Soft); 2026-12-22: wide enough that every line of a stack has letters of one size

local TAPPABLE = { ClosestUpgrade = true }
local HIT_H = TH * 1.6 -- tap box height in layout units; place() raises it to >= 46 px on small screens
local hitH = HIT_H
local wide = 1 -- the stack's own width over the one it has now: in a narrow lane a notice takes more of it, so its letters keep their size

Toasts.OnTap = nil -- fn(kind, data)
Toasts.Stale = nil -- fn(kind, data) -> true when the notice is no longer true (HUDController)

local gui, stack = nil, nil
local items = {} -- newest first
local seen = {} -- text -> os.clock()
local held, pending = false, {} -- SetHeld(true) during the pet reveal: toasts wait in `pending` (oldest first)
local holders = {} -- who holds: the reveal and the Workshop beat each let go of their own hold only

-- 2026-12-22 (owner: "make sure no backgrounds are stale solids"): weather of its kind blows through every notice
-- (WindowScene.Strip), a rare pet's news through the world of its own tier. { until the pictures are there, scene, ink }
local ink = Color3.fromHex
local LOOKS = {
	Sky = { "Sky", "ToastSky", ink("#123C86") },
	Lime = { "Lime", "ToastGreen", ink("#14602C") },
	Gold = { "Gold", "ToastGold", ink("#8A4A06") },
	Red = { "Red", "ToastRed", ink("#56081C") },
}
local STYLE = { Error = LOOKS.Red, Info = LOOKS.Sky, Reward = LOOKS.Lime, ClosestUpgrade = LOOKS.Gold, RareDrop = LOOKS.Gold }

-- shown when a toast arrives without any text (FlightClient sends { Text, Reason? }; server Notify sends typed payloads)
local DEFAULT_TEXT = {
	Error = "That didn't work. Try again!",
	Info = "Not right now!",
	Reward = "Reward collected!",
	ClosestUpgrade = "Almost there! New wings are close",
	RareDrop = "Someone found a rare pet!",
}

local function describe(kind, data)
	if type(data.Text) == "string" and data.Text ~= "" then
		return data.Text
	end
	if kind == "ClosestUpgrade" then
		local def = tonumber(data.Tier) and WingsConfig.List[tonumber(data.Tier)]
		local name = data.Name or (def and def.Name) or "Your next wings"
		local cost = UITheme.fmtShort(data.Cost or (def and def.Cost) or 0)
		if data.Affordable then -- one big landing can jump past the 80% mark straight to "can afford"
			return string.format("%s ready! Tap to buy", name) -- 44 letters at most, or it is no longer drawn in the title's letters
		end
		return string.format("Almost there! %s: $%s", name, cost)
	elseif kind == "RareDrop" then
		local pet = PetsConfig.Get(tostring(data.SpeciesId or ""))
		local who = data.PlayerName or data.Player or data.Name or "Someone"
		local petName = data.PetName or (pet and pet.Name) or "a rare pet"
		return string.format("%s found %s %s %s!", tostring(who), if string.find(tostring(data.Rarity), "^[AEIOU]") then "an" else "a", string.upper(tostring(data.Rarity or "")), petName)
	end
	return UIText.reason(data) or DEFAULT_TEXT[kind] or DEFAULT_TEXT.Info
end

local flip = false -- Day 20: while a window is open the stack sits over it at the bottom centre and grows upward
local alone, most = false, 2 -- a phone that has no room for a stack shows one notice at a time (SetFrame); how many may stand
local LATER = { ClosestUpgrade = true, RareDrop = true } -- then news that answers nothing he did waits until there is room

local function waits(kind)
	return held or (alone and LATER[kind] == true)
end

local function relayout()
	local slot = TH + GAP
	local total = MAX * TH + (MAX - 1) * GAP
	for i, it in items do
		local y = ((#items - i) * slot + TH / 2) / total
		local target = UDim2.fromScale(0.5, if flip then 1 - y else y)
		if it.Placed and not (UITheme.Motion and UITheme.Motion.reduced) then
			TweenService:Create(it.Group, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = target }):Play()
		else
			it.Group.Position = target
		end
		if it.Hit then
			it.Hit.Position = target
		end
		it.Placed = true
	end
end

local function remove(it)
	local i = table.find(items, it)
	if not i then
		return
	end
	table.remove(items, i)
	if it.Hit then
		it.Hit:Destroy()
		it.Hit = nil
	end
	UITheme.fadeGroup(it.Group, false, 0.22)
	task.delay(0.25, function()
		it.Group:Destroy()
	end)
	relayout()
end

-- kind: see STYLE; data: Notify payload ({ Text } / { Message } / { reason } for plain messages)
function Toasts.Push(kind, data)
	if not stack then
		return
	end
	data = if type(data) == "table" then data else {}
	if Toasts.Stale and Toasts.Stale(kind, data) then
		return
	end
	if waits(kind) then
		table.insert(pending, { kind, data })
		if #pending > MAX then
			local out = 1 -- the oldest goes, but not what he got or bought while there is another
			for i, p in pending do
				if p[1] ~= "Reward" then
					out = i
					break
				end
			end
			table.remove(pending, out)
		end
		return
	end
	local ok, text = pcall(describe, kind, data)
	if not ok or type(text) ~= "string" or text == "" then
		return
	end
	local now = os.clock()
	if seen[text] and now - seen[text] < DEDUPE then
		return
	end
	seen[text] = now
	for t, at in seen do
		if now - at > DEDUPE then
			seen[t] = nil
		end
	end

	local total = MAX * TH + (MAX - 1) * GAP
	local g = UITheme.frame(stack, { Name = "Toast", Transparency = 1, Size = UDim2.fromScale(1, TH / total), Position = UDim2.fromScale(0.5, if flip then 1 - (TH / 2) / total else (TH / 2) / total), ZIndex = 5 })

	-- Day 14 (owner: the top pop-ups look bad): the pill hugs its text like Snipe for Baddies' notices instead of a
	-- fixed 0.6-wide bar ("Hello" sat in a bar wider than the offer card). Text height = 0.66 x 0.9 of the toast.
	local pw = math.clamp((UITheme.wide(text, 0.594 * TH) + 0.8 * TH) / TW, 0.18, 0.985)
	local pill = UITheme.frame(g, { Name = "Pill", Size = UDim2.fromScale(math.min(pw * wide, 0.985), 0.9), ZIndex = 1 })
	local look, tier = STYLE[kind] or STYLE.Info, if kind == "RareDrop" then PetsConfig.Rarities[data.Rarity] else nil
	local edge = if tier then UITheme.shade(tier.Color, -0.72) else look[3]
	UITheme.gradient(pill, if tier then { UITheme.shade(tier.Color, 0.25), UITheme.shade(tier.Color, -0.15) } else UITheme.Gradients[look[1]], 90)
	UITheme.corner(pill, 0.2)
	WindowScene.Strip(pill, if tier then data.Rarity else look[2], 0.2, pw * TW / (0.9 * TH))
	WindowScene.Veil(pill, edge, 0.2, 0, { 0, 1, 0.12, 0.72, 0.3, 0.6, 0.7, 0.6, 0.88, 0.72, 1, 1 })
	local rim = UITheme.frame(pill, { Name = "Edge", Transparency = 1, ZIndex = 5 }) -- over the weather, or it would hide the light line
	UITheme.corner(rim, 0.2)
	UITheme.chipEdge(rim, edge)
	UITheme.label(pill, { Name = "Text", Text = text, Size = UDim2.fromScale(1 - 0.75 * TH / (pw * TW), 0.66), Position = UDim2.fromScale(0.5, UITheme.LABEL_Y), ZIndex = 6, Glow = true })

	local it = { Group = g, Kind = kind, Data = data, Pill = pill, Wide = pw }
	if TAPPABLE[kind] then -- beside the notice, not in it: the group it fades in clips
		local hit = Instance.new("TextButton")
		hit.Name = "Tap"
		hit.AnchorPoint = Vector2.new(0.5, 0.5)
		hit.Size = UDim2.fromScale(1, hitH / total)
		hit.Position = g.Position
		hit.BackgroundTransparency = 1
		hit.Text = ""
		hit.AutoButtonColor = false
		hit.ZIndex = g.ZIndex + 1
		hit.Parent = stack
		hit.Activated:Connect(function()
			if Toasts.OnTap then
				Toasts.OnTap(kind, data)
			end
			remove(it)
		end)
		it.Hit = hit
	end
	table.insert(items, 1, it)
	while #items > most do
		remove(items[#items])
	end
	relayout()
	UITheme.pop(pill, 0.5, 0.26)
	task.delay(math.clamp(tonumber(data.Life) or LIFE, 1, 10), function()
		remove(it)
	end)
end

local function flush()
	local q, done = pending, {}
	pending = {}
	for _, entry in q do
		local ok, text = pcall(describe, entry[1], entry[2])
		if ok and not done[text] then
			done[text], seen[text] = true, nil -- replays are not spam, the same words twice are
		end
		Toasts.Push(entry[1], entry[2])
	end
end

-- HUDController holds toasts while the landing reveal runs so the stack never covers the revealed pet; visible
-- toasts go back to the queue and everything replays (oldest first) when the hold ends.
function Toasts.SetHeld(on, who: string)
	holders[who] = if on == true then true else nil
	on = next(holders) ~= nil
	if on == held then
		return
	end
	if on then
		for i = #items, 1, -1 do
			local it = items[i]
			table.insert(pending, { it.Kind, it.Data })
			remove(it)
		end
		held = true
		return
	end
	held = false
	flush()
end

local frameTop, frameMaxW, frameLane = 0.115, 0.92, nil -- stack top (gui height scale), max width (gui width scale), the lane it stands in (UITheme.laneX)

local function place(mt)
	local k = mt.Soft
	local w = math.min(TW * k, frameMaxW * mt.W / mt.H)
	stack.Size = UDim2.fromScale(w, (MAX * TH + (MAX - 1) * GAP) * k)
	stack.AnchorPoint = Vector2.new(0.5, if flip then 1 else 0)
	stack.Position = UDim2.fromScale(UITheme.laneX(frameLane, w * mt.H / mt.W), if flip then 0.985 else frameTop)
	most = if alone then 1 elseif mt.Touch then math.clamp(math.floor((0.985 - frameTop + GAP * k) / ((TH + GAP) * k)), 1, 2) else 2 -- never more than two (owner, 2026-12-27: "so that the ui doesnt look cluttered"), none under the screen's edge
	hitH = math.max(HIT_H, 46 / (k * mt.H))
	wide = TW * k / w
	local total = MAX * TH + (MAX - 1) * GAP
	for _, it in items do
		it.Pill.Size = UDim2.fromScale(math.min(it.Wide * wide, 0.985), 0.9)
		if it.Hit then
			it.Hit.Size = UDim2.fromScale(1, hitH / total)
		end
	end
end

-- HUDController keeps the stack clear of its clusters: top = gui height scale, maxW = gui width scale, lane and single: phones only
function Toasts.SetFrame(top, maxW, lane, single)
	frameTop, frameMaxW, frameLane = top or frameTop, maxW or frameMaxW, lane
	local more = alone and not single
	alone = single == true
	if gui and stack then
		place(UITheme.metrics(gui))
		for i = #items, 1, -1 do -- oldest first
			local it = items[i]
			if waits(it.Kind) then
				table.insert(pending, { it.Kind, it.Data })
				remove(it)
			elseif i > most then
				remove(it)
			end
		end
	end
	if more then
		flush()
	end
end

-- where the notices on screen end, share of the gui's height; 0 = there is none (the ring pays of a phone stay below it)
function Toasts.Foot()
	return if #items > 0 then stack.Position.Y.Scale + stack.Size.Y.Scale * #items / MAX else 0
end

-- Day 20 (owner: banners drew over open windows, between the title and the X): with a window open the toasts rise
-- above it (a purchase result still shows) and stack from the bottom edge, clear of the title bar and tabs
function Toasts.SetModal(on)
	flip = on == true and not (gui and UITheme.metrics(gui).Touch) -- a phone's window has its buttons there: the notice goes over it, in the top bar row (HUDController)
	if gui then
		gui.DisplayOrder = if on then 45 else 30
	end
	if gui and stack then
		place(UITheme.metrics(gui))
		relayout()
	end
end

function Toasts.Mount(playerGui)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "Toasts", 30)
	stack = UITheme.cluster(gui, "Stack", Vector2.new(0.5, 0), "pinned under the top edge, grows downward", 1)
	UITheme.watchLayout(gui, place)
	return gui
end

return Toasts
