--!nocheck
-- Cine/ArrivalsNear (2026-12-23, docs/FILM_VARIETY.md section 3): the first arrival in the sections 2 to 6, a film of its own for each: what
-- only this land can do to him. How such a film is written and what k holds: OWN in Cine/HorizonFilm. Sections 7 to 12: Cine/ArrivalsFar.
--   4 Starlight Orbit: weight goes. He floats before the station and scratches his head, because all of it stands on its head; the picture
--     goes round, and it is he who does; he rows with both arms, and down is down again.
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))

local Near = {}

local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local D = math.rad(1)

local function P(p) -- a pose in degrees
	for name, v in p do
		if name ~= "RootDrop" then
			p[name] = v * D
		end
	end
	return p
end

do -- poses and moves of these films
	local POSES, ACTS = BodyPose.POSES, BodyPose.REACTIONS
	-- swimming in nothing: one arm forward and down, the legs like a frog's
	POSES.orbitRowA = P({ Waist = V(-10, 14), Neck = V(14, -10), LArm = V(150, 0, -30), RArm = V(-20, 0, 60), LElbow = V(12), RElbow = V(30), LLeg = V(64, 0, -26), RLeg = V(-14, 0, 16), LKnee = V(-88), RKnee = V(-20) })
	POSES.orbitRowB = P({ Waist = V(-10, -14), Neck = V(14, 10), LArm = V(-20, 0, -60), RArm = V(150, 0, 30), LElbow = V(30), RElbow = V(12), LLeg = V(-14, 0, -16), RLeg = V(64, 0, 26), LKnee = V(-20), RKnee = V(-88) })
	ACTS.orbitRow = { Loop = 1, { "orbitRowA", 0.26 }, { "orbitRowB", 0.26 } }
end

------------------------------------------------------------------------------------------------ 4 Starlight Orbit

Near[4] = function(k)
	local him = k.him
	local FLOAT, FALL, SWAP, LENGTH = 0.7, 3.1, 4.05, 4.5
	local eye0 = k.View(0.8)
	local set = CFrame.lookAt(eye0, k.Look)
	local spot = set * V(1.6, -0.6, -15) -- where he floats
	local toLens = (eye0 - spot).Unit
	local into, back, look = k.Out("drop", FALL, SWAP, LENGTH, { Spin = 1 })
	-- what floats there with him: rounded blocks of the station's colours
	local bits = {}
	for i = 1, if k.Phone then 7 else 13 do
		local a, far = i * 2.4, 6 + (i * 37 % 11)
		local size = 0.5 + (i * 29 % 10) / 10 * 1.3
		local part = k.Part({ Name = "OrbitBit", Material = if i % 3 == 0 then Enum.Material.Neon else Enum.Material.SmoothPlastic, Color = ({ rgb(120, 210, 255), rgb(232, 238, 255), rgb(96, 104, 190) })[i % 3 + 1], Size = V(size, size, size), CFrame = CF(0, 5000, 0) })
		table.insert(bits, { part, V(math.cos(a) * far, math.sin(a) * far * 0.62, -15 - (i * 53 % 17)), i })
	end
	return {
		Swap = SWAP, Length = LENGTH, Pace = 1.2,
		Shots = {
			{ At = 0, Cam = function() return k.RaceEye(k.T()) end, Look = function() return (k.Race(k.T())) end, Mm = { 18, 26 }, Roll = { 0, -24 }, Hand = 0.15, Ease = "In" },
			-- upside down at first, so he looks upright and the land does not; then it goes round
			{ At = FLOAT, Cam = { set * V(0.4, 0.3, 1.5), set * V(0.8, 0, -0.6), set * V(0, -0.4, -2.4) }, Look = spot + V(0, 0.4, 0), Mm = { 27, 33 }, Roll = { 172, 0 }, Hand = 0.25, Ease = "InOut" },
			{ At = FALL, Cam = function() return back(k.T()) end, Look = function() return look(k.T()) end, Mm = 17.1, Ease = "Linear" },
		},
		Him = function(t)
			if t < FLOAT then
				local p, way, roll = k.Race(t)
				return k.Flyer(p, way, roll + 1.4 * k.smooth(t / FLOAT), 55)
			elseif t < FALL then
				local x = t - FLOAT
				local gone = math.max(0, t - (FALL - 0.22)) -- his weight is back
				local tip = math.sin(x * 1.7) * 0.22 + 0.9 * k.smoother((t - 2.2) / 0.9) -- the rowing begins to turn him
				return CFrame.lookAt(spot, spot + toLens) * CFrame.Angles(0, 0, math.pi) * CFrame.Angles(tip, 0.3 * math.sin(x * 1.1), 0.1 * math.sin(x * 2.3)) + V(0, 0.5 * math.sin(x * 1.9) - 190 * gone * gone, 0)
			end
			return into(t)
		end,
		Step = function(t)
			local x = t - FLOAT
			local gone = math.max(0, t - (FALL - 0.22))
			for _, b in bits do
				local at, i = b[2], b[3]
				b[1].CFrame = if x < 0 or t > FALL + 0.1 then CF(0, 5000, 0)
					else set * CF(at + V(math.sin(x * 0.7 + i) * 0.8, math.cos(x * 0.6 + i * 2) * 0.9, 0)) * CFrame.Angles(x * 0.8 + i, x * 0.6 + i * 2, i) - V(0, 120 * gone * gone, 0)
			end
		end,
		Slow = { { At = 0.16, Speed = 0.35, For = 0.25, In = 0.06, Out = 0.2 } },
		Cues = {
			{ At = 0.02, Sfx = "CueWonder", Opts = { FadeIn = 0.4 } },
			{ At = 0, Sfx = "WhooshBig" },
			{ At = 0, Do = function()
				him.Wings("open")
				him.Act("horizonAwe", 0.2)
			end },
			{ At = 0.45, Sfx = "WhooshLow", Opts = { Volume = 0.7 } },
			{ At = FLOAT - 0.05, Sfx = "Hush", Opts = { For = 1.6, To = 0.12 } },
			{ At = FLOAT, Do = function()
				him.Cut()
				him.Rim(0.7)
				him.Act("scratchHead", 0)
				him.Gaze(function() return workspace.CurrentCamera.CFrame.Position end)
			end },
			{ At = FLOAT + 0.35, Sfx = "SparkleRise", Opts = { Volume = 0.5 } },
			{ At = 1.75, Do = function() -- the picture has gone round: it is him
				him.Act("startleJump")
				him.Mark("shock")
				him.Face("awe")
			end },
			{ At = 1.75, Sfx = "HitMagic", Opts = { Volume = 0.6 } },
			{ At = 1.8, Do = function() k.Answer(1) end },
			{ At = 2.2, Do = function()
				him.Act("orbitRow")
				him.Mark("sweat")
			end },
			{ At = 2.25, Sfx = "FeatherFlutter", Opts = { Volume = 0.7 } },
			{ At = FALL - 0.24, Sfx = "DiveWhoosh" },
			{ At = FALL - 0.22, Do = function() him.Act("startled", 0.1) end },
			{ At = FALL, Do = function()
				him.Cut()
				him.Gaze(nil)
				him.Rim(0)
				him.Act("flight", 0.3)
				him.Wings("open")
			end },
			{ At = FALL + 0.5, Sfx = "WingFlapBig" },
			{ At = FALL + 0.5, Shake = { 0.6, 0.3 }, Do = function()
				him.Wings("beat")
				k.Lines(0.7, WHITE)
			end },
			{ At = FALL + 0.55, Sfx = "ChoirHit", Opts = { Volume = 0.7 } },
		},
	}
end

return Near
