--!nocheck
-- PenBoard (owner, 2026-12-26: "I dont like the pet income upgrade next to the teleporter ... can we instead just have it like have a sign on
-- the pen like normal"): the writing on the sign beside the way into every pen (WorldBuilder/Plots: Plot_<i>.PenSign.Board, its prompt at
-- Plot_<i>.PenSignPrompt). The pen's owner reads PEN INCOME, what it is now and what the next level makes of it, and the price on a button,
-- green when he can pay; the whole board is a button too, and the prompt buys the same. Everybody else reads what that pen has, without a
-- price. The level is the plot attribute PenLevel, the server checks the buy (HubAction "BuyLevel"), and Flight/PenStations answers it.
--   PenBoard.Init(hubAction)    PenBoard.Buy()    PenBoard.Tick() (UI/WorldBillboards, twice a second)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Config = ReplicatedStorage:WaitForChild("Config")
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))

local PenBoard = {}

local REACH = 45 -- studs from which a click on the board still buys
local lp = Players.LocalPlayer
local send = nil
local boards = {} -- plot Model -> the writing on its board, front and back
local asked, askedAt = nil, 0

local function mine(plot): boolean
	return plot:GetAttribute("PlotIndex") == tonumber(lp:GetAttribute("AssignedPlotIndex"))
end
local function ladder(plot)
	return ShopConfig.LadderValue("Income", { Income = plot:GetAttribute("PenLevel") })
end

-- one level at the price that stands there. The next press counts when that level is here, or a second later (it was refused)
function PenBoard.Buy()
	for plot in boards do
		if mine(plot) and lp:GetAttribute("Training") ~= true then
			local _, level, cost = ladder(plot)
			if cost and (level ~= asked or os.clock() - askedAt > 1) then
				asked, askedAt = level, os.clock()
				send("BuyLevel", { Key = "Income" })
			end
		end
	end
end

local function draw(plot, b)
	local own, now, level, cost, after = mine(plot), ladder(plot)
	local text = ShopConfig.LadderText("Income", now)
	if own and after then
		text ..= ' to <font color="#7DFF3C">' .. ShopConfig.LadderText("Income", after) .. "</font>"
	end
	if b.Value.Text ~= text then
		b.Value.Text = text
	end
	local kind = if not cost then "Gold" elseif (tonumber(lp:GetAttribute("Stardust")) or 0) >= cost then "Lime" else "Slate"
	local price = if cost then "$" .. UITheme.fmtShort(cost) else "Max"
	b.Price.Visible, b.Face.Active = own, own
	b.Value.Position = UDim2.fromScale(0.5, if own then 0.47 else 0.62)
	if b.Price:GetAttribute("Kind") ~= kind then
		UITheme.tsrPaint(b.Price, kind)
	end
	if b.Price.Label.Text ~= price then
		b.Price.Label.Text = price
	end
	b.Gui.Enabled = (tonumber(plot:GetAttribute("OwnerUserId")) or 0) ~= 0
	if own then
		b.Prompt.ActionText = "BUY " .. price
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
	UITheme.label(face, { Name = "Title", Text = "PEN INCOME", Size = UDim2.fromScale(0.8, 0.22), Position = UDim2.fromScale(0.5, 0.225), Glow = true })
	local value = UITheme.label(face, { Name = "Value", Size = UDim2.fromScale(0.8, 0.24), Position = UDim2.fromScale(0.5, 0.47), Glow = true })
	value.RichText = true
	local price = UITheme.candyButton(face, { Name = "Price", Kind = "Lime", TSR = true, Size = UDim2.fromScale(0.56, 0.25), Position = UDim2.fromScale(0.5, 0.75), OnActivated = press })
	gui.Parent = lp:WaitForChild("PlayerGui")
	local b = { Gui = gui, Face = face, Value = value, Price = price, Prompt = prompt }
	plot:GetAttributeChangedSignal("PenLevel"):Connect(function()
		draw(plot, b)
		UITheme.pop(value, 1.35, 0.4)
	end)
	return b
end

function PenBoard.Tick()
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
