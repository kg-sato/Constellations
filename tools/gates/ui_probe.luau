--!nocheck
-- ui_probe (coordinator gate, CLIENT datamodel during Play): UIValidate on every enabled ScreenGui in PlayerGui plus
-- screen-geometry checks for the current viewport (run once per simulated device by tools/ui_sweep.py).
-- Returns "UIPROBE <json>" with: viewport, validate (count + first 25), offscreen, smallTargets, smallText, clipped,
-- overlaps, lowContrast (Day 10: text under 3:1 on its background with no outline to carry it) and sideTiles (the six
-- side menu buttons must be one size). Day 16: touchHits (touch only, with the Roblox touch controls on): no hub HUD
-- tap target (HUD, TopbarHUD) may cross the jump button and no HUD cluster may cross the thumbstick.
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local TextService = game:GetService("TextService")
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")

local lp = Players.LocalPlayer
local pg = lp:WaitForChild("PlayerGui", 10)
local cam = workspace.CurrentCamera
local vp = cam.ViewportSize
local inset = GuiService:GetGuiInset()
local touch = UserInputService.TouchEnabled

local okV, UIValidate = pcall(function()
	return require(RS:WaitForChild("Shared", 10):WaitForChild("UI", 10):WaitForChild("UIValidate", 10))
end)

local function shown(g)
	local o = g
	while o and o ~= pg do
		if o:IsA("GuiObject") and not o.Visible then
			return false
		end
		if o:IsA("LayerCollector") and not o.Enabled then
			return false
		end
		o = o.Parent
	end
	return true
end

local res = { viewport = { vp.X, vp.Y }, touch = touch, guis = {}, validate = 0, validateSample = {}, offscreen = {}, smallTargets = {}, smallText = {}, clipped = {}, overlaps = {}, lowContrast = {}, sideTiles = {}, touchHits = {} }
local buttons = {}

local function lum(c)
	local function ch(v)
		return if v <= 0.03928 then v / 12.92 else ((v + 0.055) / 1.055) ^ 2.4
	end
	return 0.2126 * ch(c.R) + 0.7152 * ch(c.G) + 0.0722 * ch(c.B)
end
local function ratio(a, b)
	local x, y = lum(a), lum(b)
	return (math.max(x, y) + 0.05) / (math.min(x, y) + 0.05)
end
-- the colour behind a label: the nearest filled ancestor (a gradient counts as the mean of its ends)
local function behind(g)
	local o = g
	while o and o:IsA("GuiObject") do
		if o.BackgroundTransparency < 0.6 then
			local gr = o:FindFirstChildOfClass("UIGradient")
			local k = gr and gr.Color.Keypoints
			return if k then k[1].Value:Lerp(k[#k].Value, 0.5) else o.BackgroundColor3
		end
		o = o.Parent
	end
	return nil -- over the 3D world: the outline rule below still applies
end
local function lowContrast(g)
	-- gradient text (UITheme.gradText): an ink label carries the outline and its child "Fill" the colour, so the fill is
	-- judged against its parent's outline and the ink label not at all
	if g:FindFirstChild("Fill") then
		return nil
	end
	local st = (if g.Name == "Fill" and g.Parent:IsA("TextLabel") then g.Parent else g):FindFirstChildOfClass("UIStroke")
	if st and st.Enabled and st.Transparency < 0.3 and st.Thickness >= 0.07 and ratio(st.Color, g.TextColor3) >= 4.5 then
		return nil
	end
	local bg = behind(g)
	if bg == nil then
		return "no outline over the world"
	end
	local r = ratio(g.TextColor3, bg)
	return if r < 3 then string.format("%.1f", r) else nil
end
-- Roblox-owned GUIs (legacy chat, touch controls, freecam) are not ours to validate
-- ProximityPrompts = Roblox's default prompt UI (prompts use Style Default), drawn by the engine, not by our code
local ENGINE_GUIS = { Chat = true, TouchGui = true, Freecam = true, BubbleChat = true, ProximityPrompts = true }
for _, sg in pg:GetChildren() do
	if sg:IsA("ScreenGui") and sg.Enabled and not ENGINE_GUIS[sg.Name] then
		table.insert(res.guis, sg.Name)
		if okV then
			local problems = UIValidate(sg)
			res.validate += #problems
			for i = 1, #problems do
				if #res.validateSample < 25 then
					table.insert(res.validateSample, problems[i])
				end
			end
		end
		for _, g in sg:GetDescendants() do
			if g:IsA("GuiObject") and shown(g) and g.AbsoluteSize.X > 1 and g.AbsoluteSize.Y > 1 then
				local p, s = g.AbsolutePosition, g.AbsoluteSize
				-- compare with the element's own ScreenGui rect: AbsolutePosition shares its origin, and that rect is the
				-- visible area (safe area for CoreUISafeInsets guis, the whole screen for edge-to-edge ones)
				local o, os = sg.AbsolutePosition, sg.AbsoluteSize
				local top = p.Y + inset.Y -- report in screen space
				local slack = 2
				-- content inside a ScrollingFrame may extend past the screen by design (the scroller itself is checked)
				local scrolled = g:FindFirstAncestorWhichIsA("ScrollingFrame") ~= nil
				-- Day 6: a soft shadow's blur may fade past the screen edge (UITheme.shadow marks it Bleed); nothing a
				-- player reads or taps is lost there
				if g:GetAttribute("Bleed") == true then
					scrolled = true
				end
				if not scrolled and (p.X < o.X - slack or p.Y < o.Y - slack or p.X + s.X > o.X + os.X + slack or p.Y + s.Y > o.Y + os.Y + slack) then
					if #res.offscreen < 30 then
						table.insert(res.offscreen, string.format("%s pos=(%d,%d) size=(%d,%d)", g:GetFullName(), p.X, top, s.X, s.Y))
					end
				end
				if g:IsA("TextLabel") and g.Text ~= "" and g.TextTransparency < 0.3 and #res.lowContrast < 30 then
					local why = lowContrast(g)
					if why then
						table.insert(res.lowContrast, string.format("%s %q %s", g:GetFullName(), string.sub(g.Text, 1, 20), why))
					end
				end
				if g:IsA("GuiButton") and g.Parent and string.match(g.Parent.Name, "^%u%l+Cell$") and g:FindFirstAncestor("Sidebar") then
					table.insert(res.sideTiles, { s.X, s.Y })
				end
				if g:IsA("GuiButton") and g.Active ~= false then
					-- the part a player can see and tap: clipped by every ClipsDescendants ancestor (a scrolled grid's
					-- off-view tiles sit under the buttons below it in AbsolutePosition only)
					local x0, y0, x1, y1 = p.X, p.Y, p.X + s.X, p.Y + s.Y
					local a = g.Parent
					while a and a ~= sg do
						if a:IsA("GuiObject") and a.ClipsDescendants then
							local ap, as = a.AbsolutePosition, a.AbsoluteSize
							x0, y0, x1, y1 = math.max(x0, ap.X), math.max(y0, ap.Y), math.min(x1, ap.X + as.X), math.min(y1, ap.Y + as.Y)
						end
						a = a.Parent
					end
					-- a modal backdrop is a cover, not a tap target: what pokes out above it keeps its taps
					if x1 - x0 > 1 and y1 - y0 > 1 and g:GetAttribute("ModalBackdrop") ~= true then
						table.insert(buttons, { g = g, r = { x0, y0, x1, y1 } })
					end
					local minDim = math.min(s.X, s.Y)
					if touch and minDim < 44 then
						table.insert(res.smallTargets, string.format("%s %dx%d", g:GetFullName(), s.X, s.Y))
					end
				end
				if (g:IsA("TextLabel") or g:IsA("TextButton")) and g.Text ~= "" and g.TextBounds.Y > 0 and g.TextBounds.Y < 11 then
					table.insert(res.smallText, string.format("%s textH=%d", g:GetFullName(), g.TextBounds.Y))
				end
				-- TextScaled text that cannot fit at its UITextSizeConstraint minimum wraps and loses lines (or a long word
				-- is cut); a single line a few px taller than its box still draws whole, so it is not counted
				if (g:IsA("TextLabel") or g:IsA("TextButton")) and g.TextScaled and g.Text ~= "" and not g.TextFits then
					local line = TextService:GetTextSize("Ag", 12, g.Font, Vector2.new(1e4, 1e4)).Y
					local wrapped = g.TextBounds.Y > line * 1.5 and g.TextBounds.Y > g.AbsoluteSize.Y + 2
					-- not fitting while the drawn line is no taller than the box = a word cut sideways ("UNCOMMON" drawn "UNCOM")
					local cutSideways = g.TextBounds.Y <= g.AbsoluteSize.Y
					-- one word wider than its box even at the label's minimum size breaks mid-word ("COLOSSAL" drawn "COLOS")
					-- while its bounds stay one line tall, so measure the word itself
					local c = g:FindFirstChildOfClass("UITextSizeConstraint")
					if not string.find(g.ContentText, "%s") then
						local need = TextService:GetTextSize(g.ContentText, if c then c.MinTextSize else 1, g.Font, Vector2.new(1e4, 1e4)).X
						cutSideways = cutSideways or need > g.AbsoluteSize.X + 2
					end
					if (wrapped or cutSideways or g.TextBounds.X > g.AbsoluteSize.X + 2) and #res.clipped < 30 then
						table.insert(res.clipped, string.format("%s %q", g:GetFullName(), g.Text))
					end
				end
			end
		end
	end
end

-- buttons hidden under an opaque Active panel drawn above them (the phone pet card over the grid) cannot be tapped
-- or seen, so they are no tap conflict; Sibling ZIndex: the order of the two branches under their common ancestor
local covers = {}
for _, sg in pg:GetChildren() do
	if sg:IsA("ScreenGui") and sg.Enabled and not ENGINE_GUIS[sg.Name] then
		for _, c in sg:GetDescendants() do
			-- a tap-outside-to-close backdrop is a button by design (Kit.overlay marks it ModalBackdrop)
			local panel = not c:IsA("GuiButton") or c:GetAttribute("ModalBackdrop") == true
			if c:IsA("GuiObject") and panel and c.Active and c.BackgroundTransparency < 0.5 and shown(c) then
				table.insert(covers, c)
			end
		end
	end
end
local function coveredBy(c, b)
	local g = b.g
	if c:IsAncestorOf(g) or c:FindFirstAncestorOfClass("ScreenGui") ~= g:FindFirstAncestorOfClass("ScreenGui") then
		return false
	end
	local cp, cs = c.AbsolutePosition, c.AbsoluteSize
	if b.r[1] < cp.X - 2 or b.r[2] < cp.Y - 2 or b.r[3] > cp.X + cs.X + 2 or b.r[4] > cp.Y + cs.Y + 2 then
		return false
	end
	local anc = c.Parent
	while anc and not anc:IsAncestorOf(g) do
		anc = anc.Parent
	end
	local bc, bg = c, g
	while bc.Parent ~= anc do
		bc = bc.Parent
	end
	while bg.Parent ~= anc do
		bg = bg.Parent
	end
	return bc:IsA("GuiObject") and bg:IsA("GuiObject") and bc.ZIndex > bg.ZIndex
end
local open = {}
for _, b in buttons do
	local hidden = false
	for _, c in covers do
		if coveredBy(c, b) then
			hidden = true
			break
		end
	end
	if not hidden then
		table.insert(open, b)
	end
end
buttons = open

-- overlapping buttons (different parents, same ScreenGui level) = tap conflicts
for i = 1, #buttons do
	local a, ar = buttons[i].g, buttons[i].r
	for j = i + 1, #buttons do
		local b, br = buttons[j].g, buttons[j].r
		if not a:IsAncestorOf(b) and not b:IsAncestorOf(a) and a:FindFirstAncestorOfClass("ScreenGui") == b:FindFirstAncestorOfClass("ScreenGui") then
			local ox = math.min(ar[3], br[3]) - math.max(ar[1], br[1])
			local oy = math.min(ar[4], br[4]) - math.max(ar[2], br[2])
			if ox > 4 and oy > 4 and #res.overlaps < 20 then
				table.insert(res.overlaps, a:GetFullName() .. " x " .. b:GetFullName())
			end
		end
	end
end
-- Day 16 touchHits (the phone block sits beside the left column, Snipe for Baddies' layout): rects in AbsolutePosition
-- space, which every ScreenGui shares. Without a TouchGui the phone capture's measured spots stand in (qa/compare/
-- d15_ui/phone_20x9_hub.png: thumbstick x 0.097..0.193, jump x 0.816..0.911, both y 0.682..0.890 of the screen).
-- Windows (gui Screens) are left out: an open window covers the jump button by design.
local function rectOf(g)
	local p, s = g.AbsolutePosition, g.AbsoluteSize
	return { p.X, p.Y, p.X + s.X, p.Y + s.Y }
end
local function crosses(a, b)
	return math.min(a[3], b[3]) - math.max(a[1], b[1]) > 2 and math.min(a[4], b[4]) - math.max(a[2], b[2]) > 2
end
if touch and GuiService.TouchControlsEnabled then
	local tg = pg:FindFirstChild("TouchGui")
	-- a control's rect: nil while the controls are hidden, the measured spot when the TouchGui is not built
	local function control(names, x0, x1)
		for _, n in names do
			local g = tg and tg:FindFirstChild(n, true)
			if g and g:IsA("GuiObject") and g.AbsoluteSize.X > 0 then
				return if shown(g) then rectOf(g) else nil
			end
		end
		return { x0 * vp.X, 0.682 * vp.Y - inset.Y, x1 * vp.X, 0.89 * vp.Y - inset.Y }
	end
	local jump = control({ "JumpButton" }, 0.816, 0.911)
	local stick = control({ "ThumbstickStart", "ThumbstickFrame" }, 0.097, 0.193) -- dynamic thumbstick ring, classic stick
	local HUB = { HUD = true, TopbarHUD = true }
	if jump then
		for _, b in buttons do
			local sg = b.g:FindFirstAncestorOfClass("ScreenGui")
			if sg and HUB[sg.Name] and crosses(b.r, jump) and #res.touchHits < 20 then
				table.insert(res.touchHits, b.g:GetFullName() .. " x JumpButton")
			end
		end
	end
	local hudGui = pg:FindFirstChild("HUD")
	if stick and hudGui then
		for _, c in hudGui:GetChildren() do
			if c:IsA("GuiObject") and shown(c) and c.AbsoluteSize.X > 1 and crosses(rectOf(c), stick) and #res.touchHits < 20 then
				table.insert(res.touchHits, c:GetFullName() .. " x thumbstick")
			end
		end
	end
end

local uneven = 0
for _, t in res.sideTiles do
	if math.abs(t[1] - res.sideTiles[1][1]) > 1 or math.abs(t[2] - t[1]) > 1 then
		uneven += 1
	end
end
res.counts = { lowContrast = #res.lowContrast, unevenTiles = uneven, validate = res.validate, offscreen = #res.offscreen, smallTargets = #res.smallTargets, smallText = #res.smallText, clipped = #res.clipped, overlaps = #res.overlaps, touchHits = #res.touchHits }
return "UIPROBE " .. HttpService:JSONEncode(res)
