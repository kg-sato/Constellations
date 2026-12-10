--!nocheck
-- Toasts (S5, Wave 1): short candy pills stacked at the top centre on ScreenGui "Toasts" (DisplayOrder 30). At most 3
-- visible (the oldest leaves when a 4th arrives), ~3.6 s each, the same text is ignored for 2 s (no spam). Kinds:
-- ClosestUpgrade, Breakthrough, RareDrop, Error, Info, Reward (server Notify + local ClientState.Toast).
-- Read-only (Active = false): toasts never block taps, except kinds in TAPPABLE (ClosestUpgrade): a transparent hit
-- button 1.6x the toast height (>= 44 px on phones) calls Toasts.OnTap(kind, data), set by HUDController.
-- Wave 3: kind Salute (incoming Sky Salute, tappable = answer it) and data.Life (seconds on screen, default LIFE).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local UIText = require(script.Parent:WaitForChild("UIText"))

local Toasts = {}

local MAX = 3
local LIFE = 3.6
local DEDUPE = 2
local TW, TH, GAP = 0.68, 0.058, 0.012 -- toast size and gap in layout units (x Soft)

local TAPPABLE = { ClosestUpgrade = true, Salute = true }
local HIT_H = TH * 1.6 -- tap box height in layout units; place() raises it to >= 46 px on small screens
local hitH = HIT_H

Toasts.OnTap = nil -- fn(kind, data)

local gui, stack = nil, nil
local items = {} -- newest first
local seen = {} -- text -> os.clock()
local held, pending = false, {} -- SetHeld(true) during the pet reveal: toasts wait in `pending` (oldest first)

local STYLE = {
	Error = { Kind = "Red", Icon = "glyph_alert", Fallback = { Glyph = "!", Kind = "Red" } },
	Info = { Kind = "Sky", Icon = "glyph_info", Fallback = { Glyph = "i", Kind = "Sky" } },
	Reward = { Kind = "Lime", Icon = "icon_gift" },
	ClosestUpgrade = { Kind = "Gold", Icon = "icon_wings" },
	Breakthrough = { Kind = "Purple", Icon = "glyph_star", Fallback = { Glyph = "★", Kind = "Purple" } },
	RareDrop = { Kind = "Purple", Icon = "icon_paw" },
	Salute = { Kind = "Gold", Icon = "glyph_salute" },
}

-- shown when a toast arrives without any text (FlightClient sends { Text, Reason? }; server Notify sends typed payloads)
local DEFAULT_TEXT = {
	Error = "That didn't work. Try again!",
	Info = "Not right now!",
	Reward = "Reward collected!",
	ClosestUpgrade = "Almost there! New wings are close",
	Breakthrough = "BREAKTHROUGH!",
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
			return string.format("%s ready to buy! Tap for Wings", name)
		end
		return string.format("Almost there! %s cost %s Stardust", name, cost)
	elseif kind == "Breakthrough" then
		-- name only: with the reward appended the text scaled down to ~9 px; the reveal milestone / summary cards list it
		return "BREAKTHROUGH! " .. string.upper(tostring(data.Name or "New section"))
	elseif kind == "RareDrop" then
		local pet = PetsConfig.Get(tostring(data.SpeciesId or ""))
		local who = data.PlayerName or data.Player or data.Name or "Someone"
		local petName = data.PetName or (pet and pet.Name) or "a rare pet"
		return string.format("%s found a %s %s!", tostring(who), string.upper(tostring(data.Rarity or "")), petName)
	end
	return UIText.reason(data) or DEFAULT_TEXT[kind] or DEFAULT_TEXT.Info
end

local function relayout()
	local slot = TH + GAP
	local total = MAX * TH + (MAX - 1) * GAP
	for i, it in items do
		local target = UDim2.fromScale(0.5, ((i - 1) * slot + TH / 2) / total)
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
	if held then
		table.insert(pending, { kind, data })
		if #pending > MAX then
			table.remove(pending, 1)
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

	local style = STYLE[kind] or STYLE.Info
	local total = MAX * TH + (MAX - 1) * GAP
	local g = Instance.new("CanvasGroup")
	g.Name = "Toast"
	g.AnchorPoint = Vector2.new(0.5, 0.5)
	g.Size = UDim2.fromScale(1, TH / total)
	g.Position = UDim2.fromScale(0.5, (TH / 2) / total)
	g.BackgroundTransparency = 1
	g.BorderSizePixel = 0
	g.ZIndex = 5
	g.Parent = stack

	local pill = UITheme.frame(g, { Name = "Pill", Size = UDim2.fromScale(0.985, 0.9), ZIndex = 1 })
	if kind == "RareDrop" and PetsConfig.Rarities[data.Rarity] then
		local c = PetsConfig.Rarities[data.Rarity].Color
		UITheme.gradient(pill, { c, c }, 90).Color = UITheme.candySeq({ UITheme.shade(c, 0.25), UITheme.shade(c, -0.25) })
	else
		local pair = UITheme.Gradients[style.Kind] or UITheme.Gradients.Sky
		UITheme.gradient(pill, pair, 90).Color = UITheme.candySeq(pair) -- Day 5: toasts are raised pills with a lip, like the buttons
	end
	UITheme.corner(pill, 0.5)
	UITheme.stroke(pill, 0.08, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(pill, 0.18)
	local iw = TH / TW
	UITheme.icon(pill, style.Icon, { Name = "Icon", Size = UDim2.fromScale(iw * 0.95, 0.95), Position = UDim2.fromScale(iw * 0.75, 0.5), ZIndex = 4, Fallback = style.Fallback })
	UITheme.label(pill, { Name = "Text", Text = text, Size = UDim2.fromScale(1 - iw * 2.1, 0.64), Position = UDim2.fromScale(0.5 + iw * 0.55, UITheme.LABEL_Y), ZIndex = 6, Stroke = 0.1, MaxText = 40 })

	local it = { Group = g, Kind = kind, Data = data }
	if TAPPABLE[kind] then -- sibling of the CanvasGroup (a CanvasGroup clips children to its own bounds)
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
	while #items > MAX do
		remove(items[#items])
	end
	relayout()
	UITheme.pop(pill, 0.75, 0.25)
	task.delay(math.clamp(tonumber(data.Life) or LIFE, 1, 10), function()
		remove(it)
	end)
end

-- HUDController holds toasts while the landing reveal runs so the stack never covers the revealed pet; visible
-- toasts go back to the queue and everything replays (oldest first) when the hold ends.
function Toasts.SetHeld(on)
	on = on == true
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
	local q = pending
	pending = {}
	for _, entry in q do
		local ok, text = pcall(describe, entry[1], entry[2])
		if ok then
			seen[text] = nil -- replays are not spam
		end
		Toasts.Push(entry[1], entry[2])
	end
end

local frameTop, frameMaxW = 0.115, 0.92 -- stack top (gui height scale) and max width (gui width scale)

local function place(mt)
	local k = mt.Soft
	local w = math.min(TW * k, frameMaxW * mt.W / mt.H)
	stack.Size = UDim2.fromScale(w, (MAX * TH + (MAX - 1) * GAP) * k)
	stack.Position = UDim2.fromScale(0.5, frameTop)
	hitH = math.max(HIT_H, 46 / (k * mt.H))
	local total = MAX * TH + (MAX - 1) * GAP
	for _, it in items do
		if it.Hit then
			it.Hit.Size = UDim2.fromScale(1, hitH / total)
		end
	end
end

-- HUDController keeps the stack clear of its clusters: top = gui height scale, maxW = gui width scale
function Toasts.SetFrame(top, maxW)
	frameTop, frameMaxW = top or frameTop, maxW or frameMaxW
	if gui and stack then
		place(UITheme.metrics(gui))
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
