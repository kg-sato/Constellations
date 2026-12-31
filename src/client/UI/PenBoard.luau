--!nocheck
-- PenBoard (owner, 2026-12-26: "I dont like the pet income upgrade next to the teleporter ... can we instead just have it like have a sign on
-- the pen like normal"): the writing on the sign beside the way into every pen (WorldBuilder/Plots: Plot_<i>.PenSign.Board, its prompt at
-- Plot_<i>.PenSignPrompt). The pen's owner reads the one next upgrade there is (ShopConfig.NextUpgrade, the same as in the Sky Tree; owner,
-- 2026-12-29: "give players less options to diverge"), its picture, what it is now and what it becomes (since 2026-12-31 in Kit.Upgrade's words, as on
-- the tree's card: "$10/s" to "$12/s"), and the price on a button, green when he can pay; the
-- whole board is a button too, and the prompt buys the same. Everybody else reads what that pen's pets earn, without a price (the plot attribute
-- PenLevel). The server checks the buy (HubAction "BuyLevel"), and Flight/PenStations answers it.
--   PenBoard.Init(hubAction)    PenBoard.Buy()    PenBoard.Tick(profile) (UI/WorldBillboards, twice a second)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Config = ReplicatedStorage:WaitForChild("Config")
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local PenBoard = {}

local REACH = 45 -- studs from which a click on the board still buys
local lp = Players.LocalPlayer
local send = nil
local levels, full = {}, false -- of the player himself: what is bought (the profile's Levels), and whether his pen has its last space
local boards = {} -- plot Model -> the writing on its board, front and back
local asked, askedAt = nil, 0

local function mine(plot): boolean
	return plot:GetAttribute("PlotIndex") == tonumber(lp:GetAttribute("AssignedPlotIndex"))
end
local function ladder(plot)
	return ShopConfig.LadderValue("Income", { Income = plot:GetAttribute("PenLevel") })
end

-- what a board says: an upgrade's key and name, what it is now and what it becomes, its price
local function offer(plot, own)
	if own then
		local key, _, cost, now, after = ShopConfig.NextUpgrade(levels, full)
		if key then
			local up = Kit.Upgrade(key, now, after)
			return key, string.upper(up.Name), up.Now .. ' \u{2192} <font color="#7DFF3C">' .. up.After .. "</font>", cost
		end
	end
	return "Income", string.upper(ShopConfig.LadderByKey.Income.Name), ShopConfig.LadderText("Income", (ladder(plot))), nil
end

-- one level at the price that stands there. The next press counts when that level is here, or a second later (it was refused)
function PenBoard.Buy()
	for plot in boards do
		if mine(plot) and lp:GetAttribute("Training") ~= true then
			local key, level, cost = ShopConfig.NextUpgrade(levels, full)
			if key and (key .. level ~= asked or os.clock() - askedAt > 1) then
				asked, askedAt = key .. level, os.clock()
				send("BuyLevel", { Key = key })
			end
		end
	end
end

local function draw(plot, b)
	local own = mine(plot)
	local key, name, text, cost = offer(plot, own)
	if b.Value.Text ~= text or b.Title.Text ~= name then
		b.Title.Text, b.Value.Text = name, text
	end
	local at = key .. (cost or text)
	if b.At ~= at then -- another level (the pen's money alone changes all the time)
		b.At = at
		UITheme.pop(b.Value, 1.35, 0.4)
	end
	if b.IconKey ~= key then
		b.IconKey = key
		if b.Icon then
			b.Icon:Destroy()
		end
		b.Icon = UITheme.icon(b.Face, ShopConfig.LadderByKey[key].Icon, { Name = "Icon", Size = UDim2.fromScale(0.26, 0.42), Position = UDim2.fromScale(0.17, 0.35) })
	end
	local kind = if not cost then "Gold" elseif (tonumber(lp:GetAttribute("Stardust")) or 0) >= cost then "Lime" else "Slate"
	local price = if cost then "$" .. UITheme.fmtShort(cost) else "Max"
	b.Price.Visible, b.Face.Active = own, own
	b.Value.Position = UDim2.fromScale(0.61, if own then 0.47 else 0.6)
	if b.Price:GetAttribute("Kind") ~= kind then
		UITheme.tsrPaint(b.Price, kind)
	end
	if b.Price.Label.Text ~= price then
		b.Price.Label.Text = price
	end
	b.Gui.Enabled = (tonumber(plot:GetAttribute("OwnerUserId")) or 0) ~= 0
	if own then
		b.Prompt.ActionText, b.Prompt.ObjectText = "BUY " .. price, name
		b.Prompt.MaxActivationDistance = if cost then WorldConfig.PenSign.Reach else 0.01 -- at the top it asks nobody
	end
end

local function make(plot, side)
	local sign, foot = plot:FindFirstChild("PenSign"), plot:FindFirstChild("PenSignPrompt")
	local board, prompt = sign and sign:FindFirstChild(side), foot and foot:FindFirstChild("Prompt")
	if not (board and prompt) then
		return nil
	end
	local gui = Instance.new("SurfaceGui") -- here and not on the board: a button in the world is pressed only from the PlayerGui
	gui.Name, gui.Adornee, gui.Face, gui.ResetOnSpawn = "Pen" .. side .. plot:GetAttribute("PlotIndex"), board, Enum.NormalId.Front, false
	gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence, gui.MaxDistance = Enum.SurfaceGuiSizingMode.PixelsPerStud, 80, 0, 160
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	local function press()
		local root = lp.Character and lp.Character.PrimaryPart
		if root and mine(plot) and (root.Position - board.Position).Magnitude < REACH then
			PenBoard.Buy()
		end
	end
	local face = Instance.new("TextButton")
	face.Name, face.Text, face.BackgroundTransparency, face.AutoButtonColor, face.Size = "Face", "", 1, false, UDim2.fromScale(1, 1)
	face.Activated:Connect(press)
	if side == "BoardBack" then -- its panel is plain white: the front's navy
		face.BackgroundColor3, face.BackgroundTransparency = Color3.fromRGB(28, 46, 114), 0
		UITheme.corner(face, 0.05)
	end
	face.Parent = gui
	local title = UITheme.label(face, { Name = "Title", Text = "", Size = UDim2.fromScale(0.58, 0.22), Position = UDim2.fromScale(0.61, 0.225), Glow = true })
	local value = UITheme.label(face, { Name = "Value", Size = UDim2.fromScale(0.58, 0.24), Position = UDim2.fromScale(0.61, 0.47), Glow = true })
	value.RichText = true
	local price = UITheme.candyButton(face, { Name = "Price", Kind = "Lime", TSR = true, Size = UDim2.fromScale(0.56, 0.25), Position = UDim2.fromScale(0.5, 0.75), OnActivated = press })
	gui.Parent = lp:WaitForChild("PlayerGui")
	local b = { Gui = gui, Face = face, Title = title, Value = value, Price = price, Prompt = prompt }
	plot:GetAttributeChangedSignal("PenLevel"):Connect(function()
		draw(plot, b)
	end)
	return b
end

function PenBoard.Tick(profile)
	levels = if type(profile) == "table" and type(profile.Levels) == "table" then profile.Levels else levels
	full = (tonumber(lp:GetAttribute("MaxPedestals")) or 0) >= WorldConfig.PEDESTALS_PER_PLOT
	local plots = workspace:FindFirstChild("Plots")
	for _, plot in if plots then plots:GetChildren() else {} do
		if plot:GetAttribute("PlotIndex") then
			if not boards[plot] then
				local front, back = make(plot, "Board"), make(plot, "BoardBack")
				boards[plot] = if front and back then { front, back } else nil
			end
			for _, b in boards[plot] or {} do
				draw(plot, b)
			end
		end
	end
end

function PenBoard.Init(hubAction)
	send = hubAction
end

return PenBoard
