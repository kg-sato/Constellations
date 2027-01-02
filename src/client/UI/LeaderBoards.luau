--!nocheck
-- LeaderBoards (owner, 2027-01-02: "add a physical leaderboard to incite competition on the main map", "Make the leaderboard look like our good UI"): the
-- writing on the monument over the Wing Shop (WorldBuilder/Hub buildLeaderboard: workspace.HubIsland.Leaderboard with the plates Board_Cash, Board_Rarest,
-- Board_Power and Board_Head), made like the Shop's cards: a bright face with its own sign strewn over it, slabs lit from above, numbers in painted letters.
-- Close by a board has its best players in rows, 1 to 3 on gold, silver and bronze. From farther than NEAR, as from the spawn, nobody could read that
-- on a phone: there the first one fills a gold card, his name and number in the strip between the phone's buttons and the Wing Shop's name, and 2 and 3
-- stand under him. At the foot, always, the player's own line in his pen's colour.
-- It only shows what LeaderboardServer says: ReplicatedStorage.Boards (Cash, Rarest, Power) and his own attribute BoardOwn. Nothing here
-- moves and only what has changed is written, because Roblox draws a whole board again when anything on it changes; from beyond FAR it draws none.
--   LeaderBoards.Init()
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local BoardRules = require(Shared:WaitForChild("BoardRules"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local LeaderBoards = {}

local FAR = 240 -- studs: every pen sees it
local NEAR = 66 -- studs from the camera: the spawn's is 107 away, the pad's 75
local PIXELS = 26 -- a stud
local EDGE = 4 -- pixels: a card's dark edge
local hex = Color3.fromHex
local WHITE = Color3.new(1, 1, 1)
local MEDALS = { { hex("#FFE65C"), hex("#FF9F1C") }, { hex("#F6FAFF"), hex("#93A6D0") }, { hex("#FFBE85"), hex("#C9652A") } }
local SKY = { hex("#EAF8FF"), hex("#8CCBFF") } -- behind a face
local LOOKS = { -- the title's icon, the board's face (the Shop's own colours), its sign and the paint of its numbers
	Cash = { Icon = "icon_cash_hoard", Face = { hex("#A4FF6E"), hex("#10AE5A") }, Sign = "pat_money", Paint = "Cash" },
	Rarest = { Icon = "icon_crown", Face = { hex("#D9A6FF"), hex("#6A2BF0") }, Sign = "pat_star", Paint = "Gold" },
	Power = { Icon = "icon_wingpower", Face = { hex("#8AE8FF"), hex("#2C68F5") }, Sign = "pat_wing", Paint = "Cyan" },
}
-- heights, shares of a board. Near: title, three medals, the rest, his own. Far: title, the first one's card, two medals, his own
local TITLE, BIG, SMALL, OWN, CHAMP, SECOND, GAP = 0.122, 0.118, 0.0665, 0.122, 0.552, 0.078, 0.007

local lp = Players.LocalPlayer
local boards = {} -- key -> { Rows = { row }, Own = row, Top = { row }, Near = Frame, Far = Frame }

local function put(label, text)
	if label.Text ~= text then
		label.Text = text
	end
end

local function value(key, v)
	if key ~= "Rarest" then
		return (if key == "Cash" then "$" else "") .. UITheme.fmtShort(BoardRules.Unpack(v))
	end
	local n, pet = BoardRules.UnpackPet(v)
	return "1 in " .. LuckMath.FormatOneIn(n), pet
end

local function picture(parent, name, size, x, y, z)
	local im = Instance.new("ImageLabel")
	im.Name, im.AnchorPoint, im.BackgroundTransparency, im.ZIndex = name, Vector2.new(0.5, 0.5), 1, z
	im.SizeConstraint, im.Size, im.Position = Enum.SizeConstraint.RelativeYY, UDim2.fromScale(size, size), UDim2.fromScale(x, y)
	im.Parent = parent
	return im
end

-- a card as in the Shop: blends from top to bottom, a light along its top edge, a dark edge of its own hue
local function slab(parent, name, x, y, w, h, pair, corner, z)
	local f = UITheme.frame(parent, { Name = name, Size = UDim2.fromScale(w, h), Position = UDim2.fromScale(x, y), ZIndex = z })
	UITheme.gradient(f, pair, 90).Color = Kit.slabSeq(pair)
	UITheme.corner(f, corner)
	UITheme.outline(f, { Min = EDGE, LightAlpha = 0.75 })
	Kit.ownEdge(f, pair)
	return f
end

-- a player's head in its clean frame
local function head(parent, size, x, y, z)
	local f = slab(parent, "Head", x, y, size, size, SKY, 0.24, z)
	f.SizeConstraint = Enum.SizeConstraint.RelativeYY
	local im = picture(f, "Face", 1, 0.5, 0.5, z + 1)
	UITheme.corner(im, 0.24)
	return im
end

local function words(parent, name, x0, x1, y, h, align, z, more)
	local o = { Name = name, Size = UDim2.fromScale(x1 - x0, h), Position = UDim2.fromScale((x0 + x1) / 2, y), XAlign = align, ZIndex = z, Stroke = 0.1 }
	for k, v in more or {} do
		o[k] = v
	end
	return UITheme.label(parent, o)
end
local L, R, M = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right, Enum.TextXAlignment.Center

-- a large line: his head, on it his place, beside it his name over his number; on the board of pets the pet at the end
local function bigLine(parent, key, i, y, h, pair)
	local r = { Frame = slab(parent, if i then "Row" else "Own", 0.5, y + h / 2, 0.945, h, pair, 0.2, 3) }
	local pets = key == "Rarest"
	r.Face = head(r.Frame, 0.8, 0.135, 0.5, 5)
	if i then
		words(r.Frame, "Place", 0.005, 0.115, 0.7, 0.62, M, 8, { Text = tostring(i), Glow = true })
	end
	local to = if pets then 0.74 else 0.975
	r.Name = words(r.Frame, "Name", 0.255, to, 0.27, 0.38, L, 6, { Glow = true })
	r.Value = words(r.Frame, "Value", 0.255, to, 0.71, 0.44, L, 6, { Glow = true })
	if pets then
		r.Picture = picture(r.Frame, "Picture", 1.02, 0.865, 0.5, 5)
	end
	return r
end

-- a small one: place, head, name, the pet, his number
local function smallLine(parent, key, i, y, h, pair)
	local r = {}
	if pair then
		r.Frame = slab(parent, "Row", 0.5, y + h / 2, 0.945, h, pair, 0.24, 3)
	else
		r.Frame = UITheme.frame(parent, { Name = "Row", Size = UDim2.fromScale(0.945, h), Position = UDim2.fromScale(0.5, y + h / 2), Color = Kit.deep(LOOKS[key].Face[2]), Transparency = 0.55, ZIndex = 3 })
		UITheme.corner(r.Frame, 0.3)
	end
	local pets = key == "Rarest"
	words(r.Frame, "Place", 0.012, 0.105, 0.5, 0.78, M, 6, { Text = tostring(i), Glow = pair ~= nil })
	r.Face = head(r.Frame, 0.8, 0.175, 0.5, 5)
	r.Name = words(r.Frame, "Name", 0.25, if pets then 0.57 else 0.64, 0.5, 0.74, L, 6)
	r.Value = words(r.Frame, "Value", if pets then 0.7 else 0.66, 0.98, 0.5, 0.74, R, 6)
	if pets then
		r.Picture = picture(r.Frame, "Picture", 0.98, 0.635, 0.5, 5)
	end
	return r
end

-- the first one as he is seen from afar: his head, on the board of pets the pet and he beside it, and under it, light on dark, his name and his number
local function champion(parent, key, y, h)
	local r = { Frame = slab(parent, "First", 0.5, y + h / 2, 0.945, h, MEDALS[1], 0.07, 3) }
	UITheme.rays(r.Frame, { Alpha = 0.6, Size = 0.98, By = "X", Position = UDim2.fromScale(0.5, 0.46), ZIndex = 4 })
	local pets = key == "Rarest"
	if pets then
		r.Picture = picture(r.Frame, "Picture", 0.5, 0.57, 0.27, 6)
	end
	r.Face = if pets then head(r.Frame, 0.22, 0.165, 0.36, 7) else head(r.Frame, 0.43, 0.5, 0.255, 5)
	words(r.Frame, "Place", 0.03, 0.2, 0.13, 0.2, M, 8, { Text = "1", Glow = true })
	local deep = UITheme.frame(r.Frame, { Name = "Deep", Size = UDim2.fromScale(0.96, 0.46), Position = UDim2.fromScale(0.5, 0.745), Color = Kit.deep(LOOKS[key].Face[2]), Transparency = 0.08, ZIndex = 6 })
	UITheme.corner(deep, 0.16)
	r.Name = words(deep, "Name", 0.015, 0.985, 0.25, 0.38, M, 8)
	r.Value = words(deep, "Value", 0.015, 0.985, 0.7, 0.54, M, 8, { Glow = true })
	return r
end

local function fill(key, r, id, name, v)
	if r.Id ~= id then
		r.Id = id
		r.Face.Image = string.format("rbxthumb://type=AvatarHeadShot&id=%d&w=150&h=150", math.max(id, 1)) -- (a test player in Studio has an id below 0)
		UITheme.gradText(r.Value, LOOKS[key].Paint)
	end
	local text, pet = value(key, v)
	put(r.Name, name)
	put(r.Value, if v > 0 then text else "")
	if r.Picture and r.Species ~= (pet or "") then
		r.Species = pet or ""
		r.Picture.Image = if pet then UITheme.image("pet_" .. pet) or "" else ""
	end
end

-- a face in the two colours of a card with rows of a sign over it; still, as everything here
local function face(gui, pair, sign, size)
	local f = UITheme.frame(gui, { Name = "Face", ZIndex = 1 })
	UITheme.gradient(f, pair, 90).Color = Kit.slabSeq(pair)
	UITheme.tile(f, UITheme.image(sign), 0.24, size, 1)
	return f
end

local function make(gui, key, title)
	local look = LOOKS[key]
	local f = face(gui, look.Face, look.Sign, 0.2)
	UITheme.icon(f, look.Icon, { Name = "Icon", Size = UDim2.fromScale(0.25, TITLE), Position = UDim2.fromScale(0.135, TITLE / 2 + 0.004), ZIndex = 5 })
	words(f, "Title", 0.25, 0.975, TITLE / 2 + 0.004, TITLE * 0.8, L, 6, { Text = title, Glow = true })
	local b = { Rows = {}, Top = {} }
	b.Near, b.Far = UITheme.frame(f, { Name = "Near", Transparency = 1, ZIndex = 3, Visible = false }), UITheme.frame(f, { Name = "Far", Transparency = 1, ZIndex = 3 })
	b.Top[1] = champion(b.Far, key, TITLE + GAP, CHAMP)
	for i = 2, 3 do
		b.Top[i] = smallLine(b.Far, key, i, TITLE + 2 * GAP + CHAMP + (i - 2) * (SECOND + GAP), SECOND, MEDALS[i])
	end
	local y = TITLE + GAP
	for i = 1, BoardRules.Shown do
		local h = if i <= 3 then BIG else SMALL
		b.Rows[i] = (if i <= 3 then bigLine else smallLine)(b.Near, key, i, y, h, MEDALS[i])
		y += h + (if i <= 3 then GAP else 0.004)
	end
	for _, list in { b.Rows, b.Top } do
		for _, r in list do
			r.Frame.Visible = false
		end
	end
	b.Own = bigLine(f, key, nil, 1 - OWN - 0.01, OWN, { WHITE, hex("#B9B9B9") })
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
	local n = string.split(lp:GetAttribute("BoardOwn") or "0,0,0,0,0,0", ",")
	for i, b in BoardRules.Boards do
		local v, at = tonumber(n[2 * i - 1]) or 0, tonumber(n[2 * i]) or 0
		fill(b.Key, boards[b.Key].Own, lp.UserId, if at > 0 then "You  #" .. at elseif at == 0 and v > 0 then "You  #100+" else "You", v)
	end
end

local function colour() -- his own: that of his pen
	local plots = workspace:FindFirstChild("Plots")
	local plot = plots and plots:FindFirstChild("Plot_" .. tostring(lp:GetAttribute("AssignedPlotIndex")))
	local sign = plot and plot:FindFirstChild("PenSign")
	for _, d in if sign then sign:GetDescendants() else {} do
		if d:IsA("BasePart") and d:GetAttribute("Kind") == "tint" then
			for _, b in boards do
				local pair = { UITheme.shade(d.Color, 0.25), UITheme.shade(d.Color, -0.2) }
				b.Own.Frame.UIGradient.Color = Kit.slabSeq(pair)
				Kit.ownEdge(b.Own.Frame, pair)
			end
			return
		end
	end
end

function LeaderBoards.Init()
	task.spawn(function()
		local from = ReplicatedStorage:WaitForChild("Boards")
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
		words(face(h, { hex("#8AE8FF"), hex("#2C68F5") }, "pat_star", 0.1), "Title", 0.03, 0.97, 0.5, 0.94, M, 3, { Text = "Top Players", Glow = true })
		for _, b in BoardRules.Boards do
			boards[b.Key] = make(canvas("Board_" .. b.Key), b.Key, b.Title)
			drawBoard(from, b.Key)
			from:GetAttributeChangedSignal(b.Key):Connect(function()
				drawBoard(from, b.Key)
			end)
		end
		drawOwn()
		colour()
		lp:GetAttributeChangedSignal("BoardOwn"):Connect(drawOwn)
		lp:GetAttributeChangedSignal("AssignedPlotIndex"):Connect(colour)
		local near, at = false, stand.Board_Rarest.Position
		while true do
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
