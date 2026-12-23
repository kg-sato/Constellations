--!nocheck
-- SaluteUI (S5, Wave 3; GDD 6C Zero-Voice Hub Co-Op): Sky Salute / Wing Clink controls on the HUD ScreenGui.
--   Inputs: [G] key, gamepad ButtonY (both skipped when the game already used the input) and a round gold button
--   (>= 46 px): touch = right side just above the jump button (left of it when the right column reaches that low),
--   desktop / console = right edge above the event chips. The button shows only in the hub (FlightState "Hub", no modal
--   open) while another player stands within 25 studs (SaluteServer RANGE) or a salute to us is waiting; a small key
--   tag says G or Y (none on touch).
--   Sends HubAction "TriggerSalute" ({ Target = UserId } when answering). A success starts the local cooldown
--   (EventsConfig.Salute.CooldownSeconds); "Salute ready in Ns" sets it from info.Seconds. While cooling the button
--   turns slate with the seconds left. Failures show as Info toasts (HUDController routes TriggerSalute results here
--   and never shows them as red errors).
--   Incoming Signals.Saluted(source, false): a tappable gold toast "<name> saluted you! [G] Clink" for WindowSeconds;
--   [G] / Y / the button / the toast answer it. Saluted(other, true): Reward toast; the buff chip next to the Luck pill
--   belongs to HUDController (attribute SaluteBuffEndsUnix). The SaluteClink sound is AudioController's (not here).
--   No per-frame work: a 4 Hz check (PerfStats "SaluteUI") places and shows the button.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local UIText = require(script.Parent:WaitForChild("UIText"))

local SaluteUI = {}

local RANGE = 25 -- studs (SaluteServer)
local SAL = EventsConfig.Salute
local GAP_PX = 12 -- clear space between the button and the jump button / right column

local o = {} -- { HubAction, Toast, State, RightRect = fn() -> { x0, y0, x1, y1 } | nil }
local gui, holder, btn, keyTag, keyText, cdLabel, grad = nil, nil, nil, nil, nil, nil, nil
local mtRef = nil
local cdUntil, pressLock = 0, 0
local incoming = nil -- { UserId, Until } while a salute to us can be answered
local shown, cooling = false, nil
local started = false
local SEQ_GOLD, SEQ_SLATE = nil, nil

local function root(p)
	local c = p.Character
	local h = c and c:FindFirstChild("HumanoidRootPart")
	return if h and h:IsA("BasePart") then h else nil
end

local function someoneNear()
	local me = root(Players.LocalPlayer)
	if not me then
		return false
	end
	for _, p in Players:GetPlayers() do
		if p ~= Players.LocalPlayer then
			local h = root(p)
			if h and (h.Position - me.Position).Magnitude <= RANGE then
				return true
			end
		end
	end
	return false
end

local function canUse()
	return o.State ~= nil and o.State.FlightState == "Hub" and Players.LocalPlayer:GetAttribute("UIModalOpen") ~= true
end

local function answering()
	return incoming ~= nil and os.clock() <= incoming.Until
end

-- "G" (keyboard), "Y" (gamepad) or nil (touch)
local function keyName()
	local t = UserInputService:GetLastInputType()
	if string.match(t.Name, "^Gamepad") then
		return "Y"
	elseif t == Enum.UserInputType.Touch then
		return nil
	end
	return "G"
end

local function toast(kind, data)
	if o.Toast then
		o.Toast(kind, data)
	end
end

local function trigger(target)
	if not canUse() then
		return
	end
	local now = os.clock()
	if now < pressLock then
		return
	end
	local reply = answering()
	if reply then
		target = target or incoming.UserId
	elseif now < cdUntil then
		toast("Info", { Text = string.format("Salute ready in %ds", math.ceil(cdUntil - now)) })
		return
	end
	pressLock = now + 0.4
	if o.HubAction then
		o.HubAction("TriggerSalute", if target then { Target = target } else nil)
	end
end

---------------------------------------------------------------------------------------------------------- placement
-- jump button rect in absolute px (Roblox TouchGui), or its default spot when it is not built yet
local function jumpRect()
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local tg = pg and pg:FindFirstChild("TouchGui")
	local jb = tg and tg:FindFirstChild("JumpButton", true)
	if jb and jb:IsA("GuiObject") and jb.AbsoluteSize.X > 0 then
		return jb.AbsolutePosition, jb.AbsoluteSize
	end
	local gp, gs = gui.AbsolutePosition, gui.AbsoluteSize
	local small = math.min(gs.X, gs.Y) <= 500
	local size = if small then 70 else 120
	return gp + gs - Vector2.new(if small then 95 else 170, if small then 90 else 210), Vector2.new(size, size)
end

local function place()
	if not (gui and holder and mtRef) then
		return
	end
	local mt = mtRef
	local gp, gs = gui.AbsolutePosition, gui.AbsoluteSize
	if gs.X <= 0 or gs.Y <= 0 then
		return
	end
	local s = if mt.Touch then 0.085 * mt.M else 0.07 -- layout units (>= 46 px on touch through M)
	local spx = s * gs.Y
	local cx, cy
	if mt.Touch then
		local jp, js = jumpRect()
		cx = (jp.X + js.X / 2 - gp.X) / gs.X
		cy = (jp.Y - GAP_PX - spx / 2 - gp.Y) / gs.Y
		local r = o.RightRect and o.RightRect()
		local hw, hh = spx / 2 / gs.X, spx / 2 / gs.Y
		local hitsRight = r and cx + hw > r[1] and cx - hw < r[3] and cy + hh + GAP_PX / gs.Y > r[2] and cy - hh < r[4]
		if hitsRight or cy - hh < 0 then -- the right column reaches down here: sit left of the jump button instead
			cx = (jp.X - GAP_PX - spx / 2 - gp.X) / gs.X
			cy = (jp.Y + js.Y / 2 - gp.Y) / gs.Y
		end
	else
		local events = 0.975 - (2 * 0.042 + 0.01) -- HUD event chips top (bottom-right cluster)
		cx = 1 - UITheme.ux(mt, 0.0185 + s / 2) -- the side margin of every HUD piece (HUDController's EDGE)
		cy = events - 0.02 - s / 2
	end
	local size, pos = UDim2.fromScale(s, s), UDim2.fromScale(cx, cy)
	if holder.Size ~= size then
		holder.Size = size
	end
	if holder.Position ~= pos then
		holder.Position = pos
	end
end

-- 4 Hz: visibility, cooldown look, key tag
local function refresh()
	if not holder then
		return
	end
	local want = canUse() and (answering() or someoneNear())
	if want ~= shown then
		shown = want
		holder.Visible = want
		if want then
			place()
			UITheme.pop(btn, 0.6, 0.25)
		end
	elseif want then
		place()
	end
	if not want then
		return
	end
	local left = cdUntil - os.clock()
	local cool = left > 0 and not answering()
	if cool ~= cooling then
		cooling = cool
		if grad then
			grad.Color = if cool then SEQ_SLATE else SEQ_GOLD
		end
		cdLabel.Visible = cool
	end
	if cool then
		local t = tostring(math.ceil(left))
		if cdLabel.Text ~= t then
			cdLabel.Text = t
		end
	end
	local k = keyName()
	keyTag.Visible = k ~= nil
	if k and keyText.Text ~= k then
		keyText.Text = k
	end
end

---------------------------------------------------------------------------------------------------------- events
local function onSaluted(source, boosted)
	if typeof(source) ~= "Instance" or not source:IsA("Player") then
		return
	end
	if boosted then
		incoming = nil
		toast("Reward", { Text = string.format("Wing Clink with %s! +%d%% Luck & Speed", source.DisplayName, math.floor(SAL.LuckAdd * 100 + 0.5)) })
	else
		incoming = { UserId = source.UserId, Until = os.clock() + SAL.WindowSeconds }
		local k = keyName()
		toast("Salute", { Text = source.DisplayName .. " saluted you! " .. (if k then "[" .. k .. "] Clink" else "Tap to Clink"), Life = SAL.WindowSeconds, UserId = source.UserId })
		if shown and btn then
			UITheme.pop(btn, 0.7, 0.25)
		end
	end
	refresh()
end

-- HUDController: every TriggerSalute HubActionResult
function SaluteUI.OnResult(ok, info)
	info = if type(info) == "table" then info else {}
	if ok then
		cdUntil = os.clock() + SAL.CooldownSeconds -- a reply starts the cooldown too (SaluteServer)
		incoming = nil
		if info.Boosted ~= true then
			local p = Players:GetPlayerByUserId(tonumber(info.Target) or 0)
			toast("Info", { Text = "You saluted " .. (if p then p.DisplayName else "a flyer") .. "!" })
		end
	else
		local secs = tonumber(info.Seconds)
		if secs and secs > 0 then
			cdUntil = os.clock() + secs
		end
		toast("Info", { Text = UIText.reason(info) or "Salute didn't work. Try again!" })
	end
	refresh()
end

-- Toasts.OnTap for the incoming Salute toast
function SaluteUI.Answer(data)
	trigger(if type(data) == "table" then tonumber(data.UserId) else nil)
end

-- HUDController layout pass
function SaluteUI.Layout(mt)
	mtRef = mt
	if shown then
		place()
	end
end

-- parent = HUD ScreenGui; opts = { HubAction, Toast, State, RightRect }
function SaluteUI.Mount(parent, opts)
	if holder and holder.Parent then
		return
	end
	o = opts or {}
	gui = parent
	SEQ_GOLD = ColorSequence.new(UITheme.Gradients.Gold[1], UITheme.Gradients.Gold[2])
	SEQ_SLATE = ColorSequence.new(UITheme.Gradients.Slate[1], UITheme.Gradients.Slate[2])
	holder = UITheme.frame(parent, { Name = "SaluteHolder", Transparency = 1, ZIndex = 6, Visible = false })
	holder.SizeConstraint = Enum.SizeConstraint.RelativeYY
	btn = UITheme.candyButton(holder, { Name = "Salute", Text = "", Kind = "Gold", Size = UDim2.fromScale(1, 1), Corner = 0.5, Stroke = 0.07, TextStroke = 0.1, ZIndex = 7, OnActivated = function()
		trigger(nil)
	end })
	grad = btn:FindFirstChildOfClass("UIGradient")
	UITheme.icon(btn, "glyph_salute", { Name = "Icon", Size = UDim2.fromScale(0.64, 0.64), Position = UDim2.fromScale(0.5, 0.47), ZIndex = btn.ZIndex + 3 })
	cdLabel = UITheme.label(btn, { Name = "Cooldown", Text = "", Size = UDim2.fromScale(0.7, 0.5), ZIndex = btn.ZIndex + 6, Glow = true })
	cdLabel.Visible = false
	keyTag = UITheme.pill(btn, { Name = "Key", Kind = "Slate", Text = "G", Size = UDim2.fromScale(0.4, 0.4), Position = UDim2.fromScale(0.86, 0.86), Corner = 0.5, Stroke = 0.12, ZIndex = btn.ZIndex + 7, LabelSize = UDim2.fromScale(0.7, 0.72) })
	keyText = keyTag:FindFirstChild("Label")

	UserInputService.InputBegan:Connect(function(input, gameProcessed)
		if gameProcessed then
			return
		end
		if input.KeyCode == Enum.KeyCode.G or input.KeyCode == Enum.KeyCode.ButtonY then
			trigger(nil)
		end
	end)
	if o.State then
		o.State.Signals.Saluted:Connect(onSaluted)
		o.State.Signals.FlightStateChanged:Connect(refresh)
	end
	Players.LocalPlayer:GetAttributeChangedSignal("UIModalOpen"):Connect(refresh)
end

-- 4 Hz loop (HUDController.Start spawns it; it yields)
function SaluteUI.Run(wrap)
	if started then
		return
	end
	started = true
	local step = if wrap then wrap("SaluteUI", refresh) else refresh
	while true do
		local ok, err = pcall(step)
		if not ok then
			warn("[SaluteUI] tick failed: " .. tostring(err))
		end
		task.wait(0.25)
	end
end

return SaluteUI
