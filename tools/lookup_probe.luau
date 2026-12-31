-- Every pet from Legendary up as the giant of Pets/RevealWorlds/LookUp, on an empty floor: one picture a beat, and numbers (tools/film_lab.py, case giants<n>).
-- Runs as a LocalScript in PlayerScripts of a Play session, with the game's own modules. Attribute LookProbe = JSON { From, To, Beats, N, Tier? } -> "done"
-- One line a pet: how large, which way it comes, where its body stands in the hero picture (shares of the picture), and how near it ever comes to the lens
-- (studs from the lens to the nearest of its parts, through all beats: under 1.5 = it cuts through)
local HttpService, Lighting, Players, RunService = game:GetService("HttpService"), game:GetService("Lighting"), game:GetService("Players"), game:GetService("RunService")
local Config = game:GetService("ReplicatedStorage"):WaitForChild("Config")
local Client = script.Parent
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local pvc = require(Client:WaitForChild("PetVisualController"))
local camera = require(Client:WaitForChild("CameraController"))
local State = require(Client:WaitForChild("ClientState"))
local Cut = require(Client:WaitForChild("CutsceneClient"))
local RevealUI = require(Client:WaitForChild("UI"):WaitForChild("RevealUI"))
local Worlds = Client:WaitForChild("Pets"):WaitForChild("RevealWorlds")
local Kit = require(Worlds:WaitForChild("RareWorldKit"))
local lp = Players.LocalPlayer
local V, SPACE, FRONT = Vector3.new, CFrame.new(-9000, 3000, 6000), CFrame.Angles(0, math.pi, 0)
local AT, LEN = { shade = 0, come = 10, bend = 20, roar = 30, hero = 40, two = 50 }, { shade = 1.4, come = 1.5, bend = 1.4, roar = 1.3, hero = 1.9 }
local SEEN = { shade = 1.35, come = 1.2, bend = 1.0, roar = 0.6, hero = 1.8 } -- the second of the beat that is photographed

local function one(def, q, i, label)
	pvc.SpawnRevealPets({}, SPACE)
	local folder = Instance.new("Folder")
	folder.Name, folder.Parent = "LookProbe", workspace
	local floor = Instance.new("Part")
	floor.Anchored, floor.Size, floor.CFrame, floor.Color, floor.Material, floor.Parent = true, V(900, 2, 900), SPACE * CFrame.new(0, -1, 0), Color3.fromRGB(150, 150, 170), Enum.Material.SmoothPlastic, folder
	local data = { Uid = "qa", SpeciesId = def.Id, Rarity = def.Rarity, SizeTier = "Normal", Scale = 1, MutMod = "None", OneIn = 1000 }
	local pets = {}
	local function build(k)
		local d = table.clone(data)
		d.Scale = k
		local m = pvc.SpawnAerialPet(d, SPACE * FRONT, 0, { Walk = true, GroundY = SPACE.Y, MinSpan = 3.6 })
		pets[m] = { home = m.Parent, at = FRONT, air = false }
		m.Parent = nil
		return m
	end
	local env = { Space = SPACE, Folder = folder, Calm = q.Calm == true, Short = false, Phone = q.Phone == true, SpeciesId = def.Id, Rarity = def.Rarity, Tier = q.Tier or PetsConfig.Rarities[def.Rarity].Tier or 14, Color = PetsConfig.Rarities[def.Rarity].Color, Data = data,
		Take = { N = (q.N or 0) + (if q.Mix then i else 0) }, Rate = 1, Marks = { Pet = V(), Avatar = V(-8, 0, 1.5), Cloud = V(0, 2, 0) }, Cloud = { Hide = function() end } }
	env.Pet = build(1)
	local _, size = env.Pet:GetBoundingBox()
	env.PetSize = size
	function env.At(v) return SPACE * v end
	function env.AtCF(cf) return SPACE * cf end
	function env.Light(values)
		local air = Lighting:FindFirstChildOfClass("Atmosphere")
		for k, v in values do
			if k:find("^Atmosphere") then
				if air then air[k:sub(11)] = v end
			elseif k == "Haze" or k == "Glare" then
				if air then air[k] = v end
			else
				Lighting[k] = v
			end
		end
	end
	function env.AvatarAt() end
	function env.PetBlack() end
	function env.PetShow(on, m) m = m or env.Pet m.Parent = if on then pets[m].home else nil end
	function env.PetAt(cf, m)
		m = m or env.Pet
		pets[m].at = cf
		pvc.MoveRevealPet(m, SPACE * (if pets[m].air then cf * CFrame.new(0, -1.2, 0) else cf), true)
	end
	function env.PetAir(on, m) m = m or env.Pet pets[m].air = on == true pvc.SetRevealAir(m, on == true) env.PetAt(pets[m].at, m) end
	function env.PetPose(n, s, m) pvc.SetRevealPose(m or env.Pet, n, s) end
	function env.PetLook(p, m) pvc.SetRevealLook(m or env.Pet, if p then SPACE * p else nil) end
	function env.PetMove(on, m) pvc.PlayPetMove(m or env.Pet, on) end
	function env.Twin(k, black)
		local m = build(k)
		if black then
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					d.Color = Color3.new()
					if d:IsA("MeshPart") then d.TextureID = "" end
				elseif d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("Highlight") then
					d.Enabled = false
				end
			end
		end
		env.PetAir(true, m)
		return m
	end
	local set = Kit.Set(env, "Legendary")
	local PLAN = { At = AT, AtShort = {}, Len = LEN }
	local up = require(Worlds:FindFirstChild("LookUp")).New(env, set, PLAN, { Shots = { shade = "shade", come = "come", bend = "bend", roar = "roar", hero = "hero" }, Rim = env.Color:Lerp(Color3.new(1, 1, 1), 0.3) })
	env.Light({ ClockTime = 12, Brightness = 1.5, Ambient = Color3.fromRGB(100, 100, 120), OutdoorAmbient = Color3.fromRGB(130, 130, 150), AtmosphereDensity = 0.1, ExposureCompensation = 0 })
	local film = { Shots = {}, Cues = {} }
	up.Dress(film)
	local view = { cf = SPACE, fov = 40 }
	camera.SetMode("Cutscene")
	camera.SetCutsceneShot({ Focus = SPACE.Position, Yaw = 0, Distance = 10, Height = 4, Drive = function() return view.cf, view.fov end })
	local lens = RunService.PreRender:Connect(function() workspace.CurrentCamera.FieldOfView = view.fov end)
	label.Text = ""
	up.Step(-1, "none", 0) -- both wait under the floor, on their way into memory
	view.cf = SPACE * CFrame.lookAt(V(0, 40, 90), V(0, -120, 0))
	task.wait(0.4)
	local near, where = math.huge, ""
	local box = ""
	for _, beat in q.Beats do
		local shot = film.Shots[beat]
		local function step(t, dt)
			up.Step(AT[beat] + t, beat, dt)
			set:Flush()
			pvc.StepReveal(dt)
			view.cf, view.fov = CFrame.lookAt(shot.Cam(), shot.Look()) * CFrame.Angles(0, 0, math.rad(shot.Roll[1])), 2 * math.deg(math.atan(12 / shot.Mm[1]))
		end
		local n = if beat == "come" then 36 else 14
		for k = 1, n do
			local t = SEEN[beat] * k / n
			step(t, if beat == "come" then t / k else 0.07)
			if beat ~= "shade" then
				for m in pets do
					if m.Parent and m ~= env.Pet then
						for _, d in m:GetDescendants() do
							if d:IsA("BasePart") and d.Transparency < 1 then
								local p = d.CFrame:PointToObjectSpace(view.cf.Position)
								local gap = (p:Abs() - d.Size / 2):Max(V()).Magnitude
								if gap < near then
									near, where = gap, beat .. " " .. d.Name
								end
							end
						end
					end
				end
			end
		end
		if beat == "hero" then
			pcall(RevealUI.ShowPet, data, 1, 1)
			local x0, x1, y0, h = 9, -9, 9, math.tan(math.rad(view.fov / 2))
			local wide = workspace.CurrentCamera.ViewportSize.X / workspace.CurrentCamera.ViewportSize.Y
			for m in pets do
				if m.Parent then
					for _, d in m:GetDescendants() do
						if d:IsA("BasePart") and d.Transparency < 1 and not d.Name:find("^Wing") then
							for a = -0.5, 0.5 do for b = -0.5, 0.5 do for c = -0.5, 0.5 do
								local p = view.cf:PointToObjectSpace(d.CFrame * (d.Size * V(a, b, c)))
								if p.Z < -1 then
									x0, x1, y0 = math.min(x0, 0.5 - p.X / p.Z / h / wide / 2), math.max(x1, 0.5 - p.X / p.Z / h / wide / 2), math.min(y0, 0.5 + p.Y / p.Z / h / 2)
								end
							end end end
						end
					end
				end
			end
			box = string.format("body %.2f..%.2f crown %.2f", x0, x1, y0)
		end
		label.Text = string.format("%s  %s %s", def.Id, beat, if beat == "come" then up.Way else up.Kind)
		if i == q.From then
			print("[LookProbe] the sun in", beat, Lighting:GetSunDirection())
		end
		local from = os.clock()
		while os.clock() - from < (q.Hold or 0.3) do
			pvc.StepReveal(0.001)
			RunService.RenderStepped:Wait()
		end
	end
	print(string.format("[LookProbe] %s %s %s x%.1f tall %.0f %s | face %.0f | nearest %.1f %s%s", def.Id, up.Kind, up.Way, up.K, up.High, box, up.Face or 0, near, where, if near < 1.5 then " TOO NEAR" else ""))
	pcall(RevealUI.ClearFilm)
	Kit.Clean(env)
	lens:Disconnect()
	pvc.SpawnRevealPets({}, SPACE)
	folder:Destroy()
end

local q = HttpService:JSONDecode(lp:GetAttribute("LookProbe"))
local list = {}
for _, def in PetsConfig.List do
	local r = PetsConfig.Rarities[def.Rarity]
	if r and (r.Tier or 14) >= 5 and (not q.Only or table.find(q.Only, def.Id)) then
		table.insert(list, def)
	end
end
State.SetFlightState("Revealing")
Cut.SetHud(false)
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx"))
local light = LightingFx.Capture()
local gui, label = Instance.new("ScreenGui"), Instance.new("TextLabel")
gui.Name, gui.IgnoreGuiInset, gui.DisplayOrder = "LookProbe", true, 100
label.Size, label.Position, label.BackgroundTransparency, label.TextColor3, label.TextScaled, label.Parent = UDim2.fromScale(0.6, 0.05), UDim2.fromScale(0.02, 0.02), 0.4, Color3.new(1, 1, 0), true, gui
label.BackgroundColor3 = Color3.new()
gui.Parent = lp:WaitForChild("PlayerGui")
for i = q.From, math.min(q.To, #list) do
	local ok, err = pcall(one, list[i], q, i, label)
	if not ok then
		warn("[LookProbe] " .. list[i].Id .. ": " .. tostring(err))
	end
end
gui:Destroy()
LightingFx.Restore(light, 0)
camera.SetMode("Default")
Cut.SetHud(true)
State.SetFlightState("Hub")
lp:SetAttribute("LookProbe", "done " .. #list)
