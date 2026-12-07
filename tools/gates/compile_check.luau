-- Coordinator gate (Edit datamodel): compile every game script with loadstring and report syntax errors + sizes.
-- python tools/studio.py luau tools/gates/compile_check.luau
local roots = {
	game:GetService("ReplicatedStorage"),
	game:GetService("ServerScriptService"),
	game:GetService("ServerStorage"),
	game:GetService("StarterPlayer"),
	game:GetService("StarterGui"),
	game:GetService("ReplicatedFirst"),
}
local bad, n, biggest, biggestName = {}, 0, 0, ""
for _, root in roots do
	for _, d in root:GetDescendants() do
		if d:IsA("LuaSourceContainer") and not d:IsDescendantOf(game:GetService("StarterPlayer"):FindFirstChild("StarterCharacterScripts") or Instance.new("Folder")) then
			local src = d.Source
			-- skip Roblox default player scripts
			if not d:GetFullName():find("PlayerModule") then
				n += 1
				if #src > biggest then
					biggest, biggestName = #src, d:GetFullName()
				end
				local f, err = loadstring(src, "=" .. d:GetFullName())
				if not f then
					table.insert(bad, err)
				end
				if #src > 190000 then
					table.insert(bad, d:GetFullName() .. " is " .. #src .. " chars (limit 200000)")
				end
			end
		end
	end
end
return string.format("compiled %d scripts, %d errors, biggest %s (%d chars)\n%s", n, #bad, biggestName, biggest, table.concat(bad, "\n"))
