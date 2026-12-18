--!nocheck
-- ObjectiveBanner (Day 19, owner: "a more immersive / cinematic first playthrough / tutorial"): the tutorial's objective
-- as Throw Food For Animals' top banner (References/H_Lobby_UI_Lock/TFA-19: a rounded blue gradient bar, bold white
-- outlined text), with the step's icon on its left and a small "1/4" counter on its right. A ModuleScript required by
-- TutorialClient only (ClientBootstrap starts the names in its ORDER, never this folder). It lives in TutorialClient's
-- own ScreenGui, below the windows, and is never interactive.
--   Mount(gui, env)   env = { State = ClientState, HudGui = () -> the HUD ScreenGui or nil }
--   Update(show, step, done, text, icon, count)   once a tick. show = it may be on screen now (hub, no window, no
--       training, no scene); step = FtueStep; done = this step's goal is met; text / icon = the objective (nil text =
--       nothing to say); count = "1/4" or nil
--   Bottom()          its bottom edge as a share of the gui height, 0 while hidden (for a HUD that wants to stack under it)
--   Destroy()
-- A finished step is checked off the next time the banner can show (every step ends under a window or in the air, where
-- the banner is hidden): green flash, a tick in place of the icon and a chime, then the next objective slides in.
-- Place: top centre, under the HUD's boost capsule when that shows (read from the HUD gui; a fixed place without it),
-- between the HUD's left block and right column where they share its rows (phones). It makes way for the HUD's offer
-- card, which takes the same place for its few seconds. A text too long for the room takes two lines. Scale-only
-- (layout units = shares of the gui height). Reduced Motion: no slide, no pop, no fade.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local Banner = {}

local BLUE = { Color3.fromRGB(35, 164, 254), Color3.fromRGB(10, 106, 235) } -- TFA-19's bar, top and bottom (measured)
local COUNT_BLUE = Color3.fromRGB(9, 58, 150)
local TOP, GAP = 0.025, 0.012 -- the HUD's top margin and the gap between its top-centre pieces
local SIDE_BLOCKS = { "Sidebar", "Currency", "Right" } -- HUD clusters that can stand beside the banner on a phone
local CHECK_SECONDS, FADE = 0.8, 0.18
local CHIME = "PickupChime"

local gui, env = nil, {}
local el = nil -- Group, Bar, BarStroke, Flash, Text, TextStroke, IconHolder, Icon, IconName, Check, Count, CountLabel
local cur = nil -- the objective on the banner: { step, text, icon, count }
local on, busy = false, false -- may show; a check-off is playing
local seq = 0 -- token: a newer sequence or a hide ends the delayed steps of an older one
local lastMt = nil
local box = { W = -1, H = 0, Top = 0 } -- the bar's last placement

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function hudGui()
	local ok, g = pcall(function()
		return env.HudGui and env.HudGui()
	end)
	return if ok and typeof(g) == "Instance" and g:IsA("ScreenGui") and g.Enabled then g else nil
end

-- the HUD's teleport offer card ("NEW WINGS!") has the top centre while it shows, as it had over the coach line
local function offerUp()
	local hg = hudGui()
	local card = hg and hg:FindFirstChild("OfferCard")
	return card ~= nil and card:IsA("GuiObject") and card.Visible
end

-- the bar's top: under the HUD's boost capsule while that shows, else at the HUD's top margin
local function topY()
	local hg = hudGui()
	local ev = hg and hg:FindFirstChild("Events")
	local cap = ev and ev:IsA("GuiObject") and ev.Visible and ev:FindFirstChild("Capsule")
	local a, p = gui.AbsoluteSize, gui.AbsolutePosition
	if cap and cap:IsA("GuiObject") and cap.Visible and a.Y > 0 then
		return math.max(TOP, (ev.AbsolutePosition.Y + ev.AbsoluteSize.Y - p.Y) / a.Y + GAP)
	end
	return TOP
end

-- free width each side of the centre (share of the gui width) on the rows top .. top + h
local function room(mt, top, h)
	local half = if mt.Touch then 0.31 else 0.4
	local hg = hudGui()
	local a, p = gui.AbsoluteSize, gui.AbsolutePosition
	if hg and a.X > 0 and a.Y > 0 then
		local y0, y1 = p.Y + top * a.Y, p.Y + (top + h) * a.Y
		local cx = p.X + a.X / 2
		for _, name in SIDE_BLOCKS do
			local g = hg:FindFirstChild(name)
			if g and g:IsA("GuiObject") and g.Visible then
				local gp, gs = g.AbsolutePosition, g.AbsoluteSize
				if gs.X > 0 and gp.Y < y1 and gp.Y + gs.Y > y0 then
					local free = if gp.X + gs.X / 2 < cx then cx - (gp.X + gs.X) else gp.X - cx
					half = math.min(half, free / a.X - 0.012)
				end
			end
		end
	end
	return math.max(half, 0.15)
end

local function layout(mt)
	lastMt = mt
	if not (el and cur) then
		return
	end
	local h = if mt.Touch then 0.062 * mt.Soft else 0.07 -- TFA-19's bar is 0.07 of the screen
	local m = 0.3 * h -- room round the bar inside the CanvasGroup (it clips): the icon stands taller than the bar
	local top = topY()
	local left = 1.6 * h -- the text starts past the icon
	local right = if cur.count then 2.2 * h else 0.55 * h -- the counter and its margin
	local maxW = math.min(2 * room(mt, top, h) * mt.W / mt.H, 1.7)
	local tw = TextService:GetTextSize(cur.text, math.max(1, 0.6 * h * mt.H), el.Text.Font, Vector2.new(1e5, 1e5)).X / mt.H
	-- up to 1.2x the room the line scales down (text at >= 83 %); past that it takes two lines at full size
	local two = tw > math.max(maxW - left - right, h) * 1.2
	local bh = if two then h * 1.72 else h
	local w = if two then maxW else math.clamp(tw + 0.3 * h + left + right, 7 * h, maxW)
	if math.abs(w - box.W) < 0.0005 and math.abs(bh - box.H) < 0.0005 and math.abs(top - box.Top) < 0.0005 then
		return
	end
	box.W, box.H, box.Top = w, bh, top
	local gw, gh = w + 2 * m, bh + 2 * m
	el.Group.Size = UDim2.fromScale(gw, gh)
	el.Group.Position = UDim2.fromScale(0.5, top - m)
	UITheme.placeU(el.Bar, gw, gh, gw / 2, gh / 2, w, bh)
	el.BarStroke.Thickness = if two then 0.036 else 0.06 -- a share of the bar's height: the same pixels on both
	UITheme.placeU(el.IconHolder, gw, gh, m + 0.82 * h, gh / 2, 1.25 * h, 1.25 * h)
	local x0, x1 = m + left, m + w - right
	UITheme.placeU(el.Text, gw, gh, (x0 + x1) / 2, gh / 2, x1 - x0, if two then bh * 0.8 else h * 0.64)
	if el.TextStroke then
		el.TextStroke.Thickness = if two then 0.065 else 0.14
	end
	UITheme.placeU(el.Count, gw, gh, m + w - 1.15 * h, gh / 2, 1.5 * h, 0.6 * h)
end

local function relayout()
	box.W = -1
	if lastMt then
		layout(lastMt)
	end
end

local function fill(o)
	el.Text.Text = o.text
	if el.IconName ~= o.icon then
		if el.Icon then
			el.Icon:Destroy()
		end
		el.Icon = if o.icon then UITheme.icon(el.IconHolder, o.icon, { Name = "Icon", ZIndex = 7 }) else nil
		el.IconName = o.icon
	end
	el.Count.Visible = o.count ~= nil
	el.CountLabel.Text = o.count or ""
end

-- back to the blue bar with the step's icon
local function plain()
	el.Flash.BackgroundTransparency = 1
	el.Check.Visible = false
	if el.Icon then
		el.Icon.Visible = true
	end
end

-- off at once (a window opened, the hub was left): never over a modal
local function hide()
	seq += 1
	busy = false
	if el then
		UITheme.fadeGroup(el.Group, false, 0)
		plain()
	end
end

local function appear(slide)
	relayout()
	local g = el.Group
	UITheme.fadeGroup(g, true, 0.2)
	g.Interactable = false
	if slide and not reduced() then
		local at = g.Position
		g.Position = at - UDim2.fromScale(0, 0.035)
		local tw = TweenService:Create(g, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = at })
		tw.Completed:Once(function()
			if el and el.Group == g then
				relayout() -- the HUD may have moved the slot while the bar slid in
			end
		end)
		tw:Play()
	end
end

local function checkOff()
	seq += 1
	local tok = seq
	busy = true
	if reduced() then
		el.Flash.BackgroundTransparency = 0
	else
		TweenService:Create(el.Flash, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 0 }):Play()
	end
	if el.Icon then
		el.Icon.Visible = false
	end
	el.Check.Visible = true
	UITheme.pop(el.Check, 0.3, 0.34)
	local State = env.State
	if State and type(State.PlaySfx) == "function" then
		pcall(State.PlaySfx, CHIME, { Volume = 0.6 })
	end
	task.delay(CHECK_SECONDS, function()
		if seq ~= tok or not el then
			return
		end
		UITheme.fadeGroup(el.Group, false, FADE)
		task.delay(FADE + 0.04, function()
			if seq ~= tok or not el then
				return
			end
			busy = false
			cur = nil -- the next Update slides the next objective in
			plain()
		end)
	end)
end

function Banner.Update(show, step, done, text, icon, count)
	if not el then
		return
	end
	show = show == true and not offerUp()
	if show ~= on then
		on = show
		if not on then
			hide()
		end
	end
	if not on or busy then
		return
	end
	if cur and (cur.step < step or (cur.step == step and done)) then
		-- a finished step: it ended while the banner was hidden, so its tick plays now, on the objective the player last saw
		if not el.Group.Visible then
			appear(false)
		end
		checkOff()
	elseif not text then
		if cur then
			cur = nil
			UITheme.fadeGroup(el.Group, false, FADE)
		end
	elseif not cur or cur.step ~= step then
		cur = { step = step, text = text, icon = icon, count = count }
		fill(cur)
		plain()
		appear(true)
	else
		if cur.text ~= text or cur.icon ~= icon or cur.count ~= count then -- the same step, new words (Stardust still to earn)
			cur.text, cur.icon, cur.count = text, icon, count
			fill(cur)
			box.W = -1
		end
		if not el.Group.Visible then
			appear(false)
		elseif lastMt then
			layout(lastMt) -- 4 Hz: follows the HUD's capsule and side blocks, writes only on a change
		end
	end
end

function Banner.Bottom()
	return if el and on and el.Group.Visible then box.Top + box.H else 0
end

function Banner.Mount(parent, e)
	env = e or {}
	if el and gui == parent and el.Group.Parent then
		return
	end
	gui = parent
	cur, on, busy = nil, false, false
	seq += 1
	local g = UITheme.cluster(parent, "Objective", Vector2.new(0.5, 0), "pinned under the top edge (tutorial objective)", 4, true)
	g.Visible = false
	g.GroupTransparency = 1
	g.Interactable = false
	local bar = UITheme.frame(g, { Name = "Bar", ZIndex = 4 })
	UITheme.gradient(bar, BLUE, 90)
	UITheme.corner(bar, 0.2)
	local barStroke = UITheme.stroke(bar, 0.06, nil, Enum.ApplyStrokeMode.Border)
	UITheme.gloss(bar, 0.16)
	local flash = UITheme.frame(bar, { Name = "Flash", ZIndex = 4, Transparency = 1 }) -- the check-off's green, over the blue
	UITheme.gradient(flash, UITheme.Gradients.Lime, 90)
	UITheme.corner(flash, 0.2)
	local text = UITheme.label(g, { Name = "Text", Text = "", ZIndex = 6, Stroke = 0.14 })
	local holder = UITheme.frame(g, { Name = "IconHolder", Transparency = 1, ZIndex = 7 })
	local check = UITheme.icon(holder, "icon_check", { Name = "Check", ZIndex = 9 })
	check.Visible = false
	local count = UITheme.pill(g, { Name = "Count", Color = COUNT_BLUE, Corner = 0.5, Stroke = 0.09, Gloss = false, Text = "", ZIndex = 5, TextStroke = 0.1 })
	el = {
		Group = g, Bar = bar, BarStroke = barStroke, Flash = flash, Text = text, TextStroke = text:FindFirstChildOfClass("UIStroke"),
		IconHolder = holder, Check = check, Count = count, CountLabel = count:FindFirstChild("Label"),
	}
	box.W = -1
	UITheme.watchLayout(parent, function(mt)
		box.W = -1
		layout(mt)
	end)
end

function Banner.Destroy()
	seq += 1
	if el and el.Group then
		el.Group:Destroy()
	end
	el, cur, on, busy = nil, nil, false, false
end

return Banner
