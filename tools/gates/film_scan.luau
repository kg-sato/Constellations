-- film_scan's ear (tools/film_scan.py, 1 January 2027): runs beside a film in the Play client and writes down where everything stands that the lens may see:
-- pets and the player ten times a second, the set twice. One line each:
--   N i|owner|path|class|mesh|texture|material|colour|shadow|size|transparency     a part seen for the first time; owner: P:<species> a pet, A the player, W his wings, S the set
--   C t|shot|camera|fov     M i x y z rx ry rz     X i transparency size     D i  (out of sight again)
-- It ends with QAPerf (cine_clip's PERF, which is started right after it) and leaves the text in StringValues QAScan1.. under the player.
do
	local RS, cam = game:GetService("RunService"), workspace.CurrentCamera
	local OLD = {}
	for _, n in { "HubIsland", "SkyCorridor", "Terrain", "Camera", "Plots", "HubPlots", "Islands" } do
		OLD[n] = true
	end
	for _, c in p:GetChildren() do
		if string.sub(c.Name, 1, 6) == "QAScan" then
			c:Destroy()
		end
	end
	local old = {} -- big things of the hub that were there before the film; scan=world: they are its set (take-off, way home, training, opening)
	for _, c in if p:GetAttribute("QAScanWorld") then {} else workspace:GetChildren() do
		if OLD[c.Name] or (c:IsA("Model") and game:GetService("Players"):GetPlayerFromCharacter(c) == nil and #c:GetDescendants() > 1500) then
			old[c] = true
		end
	end
	task.spawn(function()
		task.wait(0.15)
		local out, index, info, n = {}, {}, {}, 0
		local fast, slow, t0, lastFast, lastSlow = {}, {}, os.clock(), -1, -1
		local function owner(d: Instance): string
			local q, who = d.Parent, "S"
			while q and q ~= workspace do
				if q:IsA("Model") then
					local s = q:GetAttribute("SpeciesId")
					if s then
						return "P:" .. tostring(s) .. ":" .. tostring(math.round((tonumber(q:GetAttribute("RevealScale")) or 1) * 100) / 100)
					elseif q.Name == "ConstellationWings" then
						who = "W"
					elseif q:FindFirstChildOfClass("Humanoid") then
						return if who == "W" then "W" else "A"
					end
				end
				q = q.Parent
			end
			return who
		end
		local function meet(d: BasePart)
			n += 1
			index[d] = n
			local mesh, tex = "", ""
			if d:IsA("MeshPart") then
				mesh, tex = string.match(d.MeshId, "%d+$") or "", if d:FindFirstChildOfClass("SurfaceAppearance") then "SA" elseif d.TextureID ~= "" then string.match(d.TextureID, "%d+$") or "?" else ""
			elseif d:FindFirstChildOfClass("SpecialMesh") then
				mesh = "special"
			end
			for _, c in d:GetChildren() do
				if (c:IsA("Decal") or c:IsA("SurfaceGui")) and tex == "" then
					tex = c.ClassName
				end
			end
			local o = owner(d)
			info[n] = { part = d, o = o, t = -1, s = Vector3.zero, cf = CFrame.new(0, 1e9, 0), on = false }
			table.insert(out, string.format("N%d|%s|%s|%s|%s|%s|%s|%s|%d|%.3f,%.3f,%.3f|%.2f", n, o, (string.gsub(d:GetFullName(), "^Workspace%.", "")), if d:IsA("Part") then d.Shape.Name else d.ClassName, mesh, tex,
				d.Material.Name, d.Color:ToHex(), if d.CastShadow then 1 else 0, d.Size.X, d.Size.Y, d.Size.Z, d.Transparency))
			table.insert(if o == "S" then slow else fast, n)
		end
		local function list()
			for _, c in workspace:GetChildren() do
				if not old[c] then
					for _, d in c:GetDescendants() do
						if d:IsA("BasePart") and not index[d] and d.Transparency < 0.97 then
							meet(d)
						end
					end
					if c:IsA("BasePart") and not index[c] and c.Transparency < 0.97 then
						meet(c)
					end
				end
			end
		end
		local function put(group, eye)
			for _, i in group do
				local r = info[i]
				local d = r.part
				local cf = d.CFrame
				local on = d.Transparency < 0.97 and d.LocalTransparencyModifier < 0.97 and d:IsDescendantOf(workspace) and (cf.Position - eye).Magnitude < 2500
				if on ~= r.on then
					r.on = on
					if not on then
						table.insert(out, "D" .. i)
					end
				end
				if on then
					if math.abs(r.t - d.Transparency) > 0.02 or (r.s - d.Size).Magnitude > 0.005 * r.s.Magnitude then
						r.t, r.s = d.Transparency, d.Size
						table.insert(out, string.format("X%d %.2f %.3f %.3f %.3f", i, r.t, r.s.X, r.s.Y, r.s.Z))
					end
					if not r.cf:FuzzyEq(cf, 1e-5) then
						r.cf = cf
						local x, y, z = cf:ToEulerAnglesXYZ()
						table.insert(out, string.format("M%d %.3f %.3f %.3f %.5f %.5f %.5f", i, cf.X, cf.Y, cf.Z, x, y, z))
					end
				end
			end
		end
		while p:GetAttribute("QAPerf") == nil and os.clock() - t0 < 150 do
			RS.Heartbeat:Wait()
			local t = os.clock() - t0
			if t - lastFast >= 0.1 then
				lastFast = t
				local c = cam.CFrame
				local x, y, z = c:ToEulerAnglesXYZ()
				local shot = p:GetAttribute("RevealFilmShot") or p:GetAttribute("FilmShot") or p:GetAttribute("FilmName") or p:GetAttribute("CineState") or ""
				if shot ~= "" or string.find(tostring(p:GetAttribute("RevealFilmState") or ""), "play") then
					table.insert(out, string.format("C%.2f|%s|%.3f %.3f %.3f %.5f %.5f %.5f|%.2f %.3f", t, tostring(shot), c.X, c.Y, c.Z, x, y, z, cam.FieldOfView, cam.ViewportSize.X / math.max(cam.ViewportSize.Y, 1)))
					if t - lastSlow >= 0.5 then
						lastSlow = t
						list()
						put(slow, c.Position)
						table.insert(out, "S")
					end
					put(fast, c.Position)
				end
			end
		end
		local all, k = table.concat(out, "\n"), 0
		for i = 1, #all, 40000 do -- (an answer longer than about 50,000 is cut off)
			k += 1
			local v = Instance.new("StringValue")
			v.Name, v.Value = "QAScan" .. k, string.sub(all, i, i + 39999)
			v.Parent = p
		end
		p:SetAttribute("QAScanN", k)
	end)
end
