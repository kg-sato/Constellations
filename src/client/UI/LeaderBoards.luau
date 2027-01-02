--!nocheck
-- LeaderBoards (owner, 2027-01-02: "add a physical leaderboard to incite competition on the main map"): the writing on the monument over the Wing Shop
-- (WorldBuilder/Hub buildLeaderboard: workspace.HubIsland.Leaderboard with the plates Board_Money, Board_Rarest, Board_Pets and Board_Head). Each board: its name,
-- the ten best of all servers (1 to 3 larger, on gold, silver and bronze), and at the foot the player's own line in his pen's colour. From farther than
-- NEAR, as from the spawn, a phone could read none of that: there only the first three stand on it, as large as they fit over the Wing Shop's name.
-- It only shows what LeaderboardServer says: ReplicatedStorage.WeekBoards (Money, Rarest, Pets, EndsAt) and his own attribute WeekOwn. Nothing here
-- moves and only what has changed is written, because Roblox draws a whole board again when anything on it changes; from beyond FAR it draws none.
--   LeaderBoards.Init()
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WeekBoard = require(Shared:WaitForChild("WeekBoard"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))

local LeaderBoards = {}

local FAR = 240 -- studs: every pen sees it
local NEAR = 92 -- studs from the camera: the spawn's is 107 away, the pad's 75
local PIXELS = 34 -- a stud
local hex = Color3.fromHex
local WHITE, PALE = Color3.new(1, 1, 1), hex("#D9ECFF")
local MEDALS = { { hex("#FFE680"), hex("#F2A516") }, { hex("#F4F8FF"), hex("#A3B2D6") }, { hex("#FFC08A"), hex("#BE6B34") } }
local LOOKS = { -- the title's icon, its plate, and the small sign that is strewn over the board
	Money = { Icon = "icon_cash_hoard", Pair = { hex("#7BEB62"), hex("#1F9A45") }, Sign = "pat_hoard" },
	Rarest = { Icon = "icon_crown", Pair = { hex("#C58BFF"), hex("#6A35D8") }, Sign = "pat_star" },
	Pets = { Icon = "icon_paw", Pair = { hex("#6FD6FF"), hex("#1C7BE6") }, Sign = "pat_paw" },
}
local TITLE, BIG, SMALL, OWN, HUGE = 0.116, 0.11, 0.0625, 0.096, 0.168 -- heights, shares of a board

local lp = Players.LocalPlayer
local boards = {} -- key -> { Rows = { row }, Own = row, Top = { row }, Near = Frame, Far = Frame }
local head = nil

local function put(label, text)
	if label.Text ~= text then
		label.Text = text
	end
end

local function value(key, v)
	if key == "Money" then
		return "$" .. UITheme.fmtShort(v)
	elseif key == "Pets" then
		return UITheme.fmtShort(v)
	end
	local n, pet = WeekBoard.UnpackPet(v)
	return "1 in " .. LuckMath.FormatOneIn(n), pet
end

local function picture(parent, name, size, x, y, z)
	local im = Instance.new("ImageLabel")
	im.Name, im.AnchorPoint, im.BackgroundTransparency, im.ZIndex = name, Vector2.new(0.5, 0.5), 1, z
	im.SizeConstraint, im.Size, im.Position = Enum.SizeConstraint.RelativeYY, UDim2.fromScale(size, size), UDim2.fromScale(x, y)
	im.Parent = parent
	return im
end

-- one line of a board: place, face, name (over the pet's name on the board of pets), its picture, number. y, h = shares of the board
local function line(face, key, y, h, pair, own)
	local r = {}
	r.Frame = UITheme.frame(face, { Name = if own then "Own" else "Row", Size = UDim2.fromScale(0.955, h * 0.92), Position = UDim2.fromScale(0.5, y + h / 2), ZIndex = 3 })
	UITheme.corner(r.Frame, 0.2)
	r.Paint = UITheme.gradient(r.Frame, pair, 90)
	local pets, big = key == "Rarest", pair == MEDALS[1] or pair == MEDALS[2] or pair == MEDALS[3]
	r.Face = picture(r.Frame, "Face", 0.86, if own then 0.075 else 0.19, 0.5, 5)
	r.Face.BackgroundTransparency, r.Face.BackgroundColor3 = 0, hex("#BFE0FF")
	UITheme.corner(r.Face, 0.5)
	local x0, x1 = if own then 0.15 else 0.265, if pets then 0.6 else 0.66
	local function text(name, t, from, to, mid, tall, align)
		return UITheme.label(r.Frame, { Name = name, Text = t, Size = UDim2.fromScale(to - from, tall), Position = UDim2.fromScale((from + to) / 2, mid), XAlign = align, ZIndex = 6, Glow = big or own, Stroke = 0.1 })
	end
	if not own then
		r.Place = text("Place", "", 0.012, 0.125, 0.5, if big then 0.8 else 0.74, Enum.TextXAlignment.Center)
	end
	r.Name = text("Name", "", x0, x1, if pets then 0.33 else 0.5, if pets then 0.54 else 0.66, Enum.TextXAlignment.Left)
	if pets then
		r.Pet = text("Pet", "", x0, x1, 0.77, 0.4, Enum.TextXAlignment.Left)
		r.Pet.TextColor3 = PALE
		r.Picture = picture(r.Frame, "Picture", 1, 0.655, 0.5, 5)
	end
	r.Value = text("Value", "", if pets then 0.715 else 0.68, 0.98, 0.5, if pets then (if big then 0.84 else 0.5) elseif big then 0.7 else 0.66, Enum.TextXAlignment.Right)
	r.Lines = pets and big -- "1 in" over its number
	return r
end

-- one of the first three as he is seen from afar: his face (on the board of pets the pet), his name over his number
local function podium(face, key, i)
	local r = { Lines = false }
	r.Frame = UITheme.frame(face, { Name = "Row", Size = UDim2.fromScale(0.955, HUGE * 0.95), Position = UDim2.fromScale(0.5, TITLE + 0.012 + HUGE * (i - 0.5)), ZIndex = 3 })
	UITheme.corner(r.Frame, 0.14)
	UITheme.gradient(r.Frame, MEDALS[i], 90)
	r.Face = picture(r.Frame, "Face", 0.88, 0.165, 0.5, 5)
	if key == "Rarest" then
		r.Picture = r.Face
	else
		r.Face.BackgroundTransparency, r.Face.BackgroundColor3 = 0, hex("#BFE0FF")
		UITheme.corner(r.Face, 0.5)
	end
	UITheme.label(r.Frame, { Name = "Place", Text = tostring(i), Size = UDim2.fromScale(0.12, 0.5), Position = UDim2.fromScale(0.055, 0.73), ZIndex = 7, Glow = true })
	r.Name = UITheme.label(r.Frame, { Name = "Name", Size = UDim2.fromScale(0.655, 0.46), Position = UDim2.fromScale(0.655, 0.26), ZIndex = 6, Glow = true })
	r.Value = UITheme.label(r.Frame, { Name = "Value", Size = UDim2.fromScale(0.655, 0.5), Position = UDim2.fromScale(0.655, 0.72), ZIndex = 6, Glow = true })
	return r
end

local function fill(key, r, id, name, v)
	if r.Id ~= id and r.Face ~= r.Picture then
		r.Id = id
		r.Face.Image = string.format("rbxthumb://type=AvatarHeadShot&id=%d&w=150&h=150", math.max(id, 1)) -- (a test player in Studio has an id below 0)
	end
	local text, pet = value(key, v)
	put(r.Name, name)
	put(r.Value, if v <= 0 then "" elseif r.Lines then (string.gsub(text, "1 in ", "1 in\n")) else text)
	if r.Picture and r.Species ~= (pet or "") then
		r.Species = pet or ""
		local def = pet and PetsConfig.Get(pet)
		if r.Pet then
			put(r.Pet, if def then def.Name else "")
		end
		r.Picture.Image = if def then UITheme.image("pet_" .. pet) or "" else ""
	end
end

local function make(gui, key, title)
	local look = LOOKS[key]
	local face = UITheme.frame(gui, { Name = "Face", ZIndex = 1 })
	UITheme.gradient(face, { hex("#2C6FD6"), hex("#14296F") }, 90)
	local sign = UITheme.image(look.Sign)
	if sign then
		local im = Instance.new("ImageLabel")
		im.Name, im.BackgroundTransparency, im.Size, im.ZIndex, im.Image, im.ImageTransparency = "Signs", 1, UDim2.fromScale(1, 1), 2, sign, 0.84
		im.ScaleType, im.TileSize = Enum.ScaleType.Tile, UDim2.fromScale(0.3, 0.3 * gui.Parent.Size.X / gui.Parent.Size.Y)
		im.Parent = face
	end
	local top = UITheme.frame(face, { Name = "Top", Size = UDim2.fromScale(1, TITLE), Position = UDim2.fromScale(0.5, TITLE / 2), ZIndex = 3 })
	UITheme.gradient(top, look.Pair, 90)
	UITheme.icon(top, look.Icon, { Name = "Icon", Size = UDim2.fromScale(0.9, 0.9), Position = UDim2.fromScale(0.105, 0.5), ZIndex = 5 })
	UITheme.label(top, { Name = "Title", Text = title, Size = UDim2.fromScale(0.79, 0.84), Position = UDim2.fromScale(0.595, 0.5), ZIndex = 6, Glow = true })
	local b, y = { Rows = {}, Top = {} }, TITLE + 0.01
	b.Near, b.Far = UITheme.frame(face, { Name = "Near", Transparency = 1, ZIndex = 3, Visible = false }), UITheme.frame(face, { Name = "Far", Transparency = 1, ZIndex = 3 })
	for i in MEDALS do
		b.Top[i] = podium(b.Far, key, i)
	end
	for i = 1, WeekBoard.Shown do
		local h = if i <= 3 then BIG else SMALL
		local r = line(b.Near, key, y, h, MEDALS[i] or { hex("#3F86E8"), hex("#2A5FC4") }, false)
		if i > 3 then
			r.Frame.BackgroundTransparency = if i % 2 == 0 then 0.45 else 0.7
		end
		put(r.Place, tostring(i))
		r.Frame.Visible = false
		b.Rows[i] = r
		y += h
	end
	b.Own = line(b.Near, key, 1 - OWN - 0.006, OWN, { WHITE, hex("#B9B9B9") }, true)
	return b
end

local function drawBoard(from, key)
	local ok, rows = pcall(HttpService.JSONDecode, HttpService, from:GetAttribute(key) or "[]")
	for _, list in { boards[key].Rows, boards[key].Top } do
		for i, r in list do
			local e = if ok then rows[i] else nil
			if r.Frame.Visible ~= (e ~= nil) then
				r.Frame.Visible = e ~= nil
			end
			if e then
				fill(key, r, e.Id, tostring(e.Name), e.V)
			end
		end
	end
end

local function drawOwn()
	local n = string.split(lp:GetAttribute("WeekOwn") or "0,0,0,0,0,0", ",")
	for i, b in WeekBoard.Boards do
		local v, at = tonumber(n[2 * i - 1]) or 0, tonumber(n[2 * i]) or 0
		fill(b.Key, boards[b.Key].Own, lp.UserId, if at > 0 then "You  #" .. at else "You\nnot placed yet", v)
	end
end

local function colour() -- his own: that of his pen
	local plots = workspace:FindFirstChild("Plots")
	local plot = plots and plots:FindFirstChild("Plot_" .. tostring(lp:GetAttribute("AssignedPlotIndex")))
	local sign = plot and plot:FindFirstChild("PenSign")
	for _, d in if sign then sign:GetDescendants() else {} do
		if d:IsA("BasePart") and d:GetAttribute("Kind") == "tint" then
			for _, b in boards do
				b.Own.Paint.Color = ColorSequence.new(UITheme.shade(d.Color, 0.25), UITheme.shade(d.Color, -0.25))
			end
			return
		end
	end
end

local function left(s) -- "3d 4h", "4h 12m", "12m"
	local d, h, m = s // 86400, s % 86400 // 3600, math.max(s % 3600 // 60, 1)
	return if d > 0 then d .. "d " .. h .. "h" elseif h > 0 then h .. "h " .. m .. "m" else m .. "m"
end

function LeaderBoards.Init()
	task.spawn(function()
		local from = ReplicatedStorage:WaitForChild("WeekBoards")
		local stand = workspace:WaitForChild("HubIsland"):WaitForChild("Leaderboard", 60)
		if not stand then
			return
		end
		local function canvas(name)
			local gui = Instance.new("SurfaceGui")
			gui.Name, gui.Face, gui.SizingMode, gui.PixelsPerStud = "Writing", Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, PIXELS
			gui.LightInfluence, gui.MaxDistance, gui.ZIndexBehavior, gui.Active = 0, FAR, Enum.ZIndexBehavior.Sibling, false
			gui.Parent = stand:WaitForChild(name)
			return gui
		end
		local h = canvas("Board_Head")
		local sky = UITheme.frame(h, { Name = "Face" })
		UITheme.gradient(sky, { hex("#59B7FF"), hex("#1E63DC") }, 90)
		UITheme.label(sky, { Name = "Title", Text = "This Week", Size = UDim2.fromScale(0.64, 0.9), Position = UDim2.fromScale(0.34, 0.5), ZIndex = 3, Glow = true })
		head = UITheme.label(sky, { Name = "Left", Size = UDim2.fromScale(0.29, 0.8), Position = UDim2.fromScale(0.835, 0.5), ZIndex = 3 })
		head.TextColor3 = hex("#FFE680")
		for _, b in WeekBoard.Boards do
			boards[b.Key] = make(canvas("Board_" .. b.Key), b.Key, b.Title)
			drawBoard(from, b.Key)
			from:GetAttributeChangedSignal(b.Key):Connect(function()
				drawBoard(from, b.Key)
			end)
		end
		drawOwn()
		colour()
		lp:GetAttributeChangedSignal("WeekOwn"):Connect(drawOwn)
		lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(colour)
		local near, at = false, stand.Board_Rarest.Position
		while true do
			put(head, "New week\nin " .. left(math.max((from:GetAttribute("EndsAt") or 0) - workspace:GetServerTimeNow(), 0)))
			local off = (workspace.CurrentCamera.CFrame.Position - at).Magnitude
			if (off < NEAR) ~= near and math.abs(off - NEAR) > 3 then -- (not to and fro at the border)
				near = not near
				for _, b in boards do
					b.Near.Visible, b.Far.Visible = near, not near
				end
			end
			task.wait(0.4)
		end
	end)
end

return LeaderBoards
