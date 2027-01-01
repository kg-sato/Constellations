--!nocheck
-- Flight/PenGate (out of Cine/WorkshopFilm, 2027-01-01): the training's gate at a pen in its pieces, for the way into the training (Flight/PenStations): its wings
-- beat and the string of wind across its ring swings as he is flung through. In the hub the gate stands there as one model. The pieces: Assets.Props.<Look>Film
-- (tools/art/hub_portal.py).
--   PenGate.Load(k)                fetches look k (WorldConfig.Train.Stages) and the next one before they are needed
--   PenGate.New(k, S, into) -> m?  the gate of look k at S (the middle of its mat on the floor, -Z = the plaza), its parts in `into`; nil until it is loaded.
--                                  m.Beat (radians its feathers lean toward the plaza), m.Bend (how far the string's middle is pulled), m.Whirl (0 .. 1: how
--                                  wide the wind fills the ring), m.Turn (radians the whirl has turned), then m.Draw()
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TR = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig")).Train

local PenGate = {}

local V = Vector3.new
local SPIN = { SpinA = 0.4, SpinB = -0.3 } -- how fast the rings of cloud run against the whirl (as in Flight/PenStations)
local BAR = 14 -- the string's pieces while it bends
local SAG, THICK = 0.3, 0.5 -- as it hangs in the model: its middle under its ends, studs, and how thick it is

local function propOf(k)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("Props")
	return props and props:FindFirstChild(TR.Stages[k].Look .. "Film")
end

local loaded = {}
function PenGate.Load(k)
	for _, i in { k, k + 1 } do
		local src = TR.Stages[i] and loaded[i] == nil and propOf(i)
		if src then
			loaded[i] = false
			task.spawn(function()
				ContentProvider:PreloadAsync({ src })
				loaded[i] = true
			end)
		end
	end
end

function PenGate.New(k, S, into)
	if not loaded[k] then
		return nil
	end
	local src, stage = propOf(k), TR.Stages[k]
	local prefix = #stage.Look + 5
	local ring, joint = src:GetAttribute("Ring"), src:GetAttribute("Hinge")
	local mid = CFrame.new(0, ring.X, 0)
	local m = { Beat = 0, Bend = Vector3.zero, Whirl = 0, Turn = 0 }
	local parts, now, kit, whirl = {}, {}, {}, nil
	local function add(p, piece)
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.Parent = into
		table.insert(parts, p)
		piece.N = #parts
		now[#parts] = S * (piece.Rest or CFrame.identity)
		return piece
	end
	for _, p in src:GetChildren() do
		if p:IsA("BasePart") then
			local name = string.sub(p.Name, prefix)
			local left, kind = string.match(name, "^([LR])(%u%a+)")
			local piece = add(p:Clone(), { Rest = p.CFrame })
			if kind == "Quill" then
				local side, up = if left == "R" then 1 else -1, math.rad(p:GetAttribute("Turn"))
				piece.Root = V(side * (joint.X + p:GetAttribute("RootX")), joint.Y + p:GetAttribute("RootY"), 0)
				piece.Rest = CFrame.new(-piece.Root) * p.CFrame
				piece.Axis = V(-math.sin(up), side * math.cos(up), 0) -- round this its tip comes toward the plaza
				table.insert(kit, piece)
			elseif string.match(name, "^Swirl") then
				whirl, piece.Size = piece, p.Size
			elseif SPIN[string.match(name, "^%a+")] then
				piece.Speed, piece.Rest = SPIN[string.match(name, "^%a+")], mid:Inverse() * p.CFrame
				table.insert(kit, piece)
			end -- everything else stands still
		end
	end
	local glow, tie = src[stage.Look .. "FilmGlow"].Color, math.sqrt(ring.Y ^ 2 - (stage.Bar - ring.X) ^ 2) - 0.1 -- from the string's middle to its ends on the ring
	local bar = {}
	for i = 1, BAR do
		local p = Instance.new("Part")
		p.Name, p.Size, p.Color, p.Material, p.CastShadow, p.Shape = "String", V(1, THICK, THICK), glow, Enum.Material.Neon, false, Enum.PartType.Cylinder
		bar[i] = add(p, {})
	end

	function m.Draw()
		for _, q in kit do
			now[q.N] = S * (if q.Root then CFrame.new(q.Root) * CFrame.fromAxisAngle(q.Axis, m.Beat) * q.Rest else mid * CFrame.Angles(0, 0, q.Speed * m.Turn) * q.Rest)
		end
		now[whirl.N] = S * whirl.Rest * CFrame.Angles(0, 0, m.Turn)
		parts[whirl.N].Transparency = if m.Whirl <= 0.02 then 1 else 0
		if m.Whirl > 0.02 then
			parts[whirl.N].Size = whirl.Size * V(m.Whirl, m.Whirl, 1)
		end
		-- the string, across the ring through its pulled middle
		local function at(u)
			local w = math.abs(2 * u - 1)
			return V(tie * (2 * u - 1), stage.Bar, 0) + m.Bend * (1 - w ^ 1.5) - V(0, SAG * (1 - w * w), 0)
		end
		local p0 = at(0)
		for i, q in bar do
			local p1 = at(i / BAR)
			local x = (p1 - p0).Unit
			parts[q.N].Size = V((p1 - p0).Magnitude + 0.08, THICK, THICK)
			now[q.N] = S * CFrame.fromMatrix((p0 + p1) / 2, x, x:Cross(Vector3.zAxis).Unit:Cross(x) * -1)
			p0 = p1
		end
		workspace:BulkMoveTo(parts, now, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return m
end

return PenGate
