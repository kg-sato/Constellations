--!nocheck
-- EggScreen (S5, Wave 2): Stardust Egg of one section (args.ZoneId from the egg stand prompt; otherwise the best
-- section reached), < > to browse. Left: the egg (Assets.Eggs.Egg_<z> or a tinted egg icon). Right: section name,
-- price, odds preview from GetDropRates("Egg<n>") (rarest first, LuckMath.FormatChance), amber BUY (HubAction BuyEgg
-- { ZoneId }) and a blue VIEW ODDS link; locked "Reach <SECTION> first" until ClaimedMilestones has the section.
-- Hatch (EggScreen.OnHatch, called by HUDController for every BuyEgg success): HatchCutscene (3D egg rocks, cracks,
-- each pet pops out over its rarity sunburst) with the RevealUI pet card (rarity ribbon, NEW!, size / mutation tags)
-- for ~2.4 s each; the old in-card shake and flash stay as the fallback if HatchCutscene fails to load.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local EggScreen = {}

local C = UITheme.Colors
local SHOW_SECONDS = 2.4
local REVEAL_SFX = { Legendary = "RevealLegendary", Mythic = "RevealMythic", Secret = "RevealSecret" }

local open = nil -- { Egg = Frame, Flash = Frame } while the screen is open
local hatchToken = 0

local function eggDef(zoneId)
	for _, e in ShopConfig.Eggs do
		if e.ZoneId == zoneId then
			return e
		end
	end
	return nil
end

local function reached(zoneId)
	local m = Kit.Profile().ClaimedMilestones
	return type(m) == "table" and m[tostring(zoneId)] ~= nil and m[tostring(zoneId)] ~= false
end

function EggScreen.Build(body, args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local S = { Zone = 1, Token = 0 }
	local best = math.clamp(Kit.Num("BestZone", 1), 1, #ShopConfig.Eggs)
	S.Zone = if type(args) == "table" and tonumber(args.ZoneId) then math.clamp(math.floor(tonumber(args.ZoneId)), 1, #ShopConfig.Eggs) else best

	-- left: egg card
	local eggCard = Kit.card(body, { Name = "EggCard", Rect = { 0.21, 0.5, 0.42, 1 }, Color = C.CharcoalDeep, Corner = 0.06, Stroke = 0.01 })
	local glow = UITheme.frame(eggCard, { Name = "Glow", Color = C.White, Transparency = 0.8, Size = UDim2.fromScale(0.8, 0.62), Position = UDim2.fromScale(0.5, 0.44), ZIndex = eggCard.ZIndex + 1 })
	UITheme.corner(glow, 0.5)
	local egg = Kit.box(eggCard, "Egg", { 0.5, 0.44, 0.9, 0.7 }, eggCard.ZIndex + 2)
	local flash = UITheme.frame(eggCard, { Name = "Flash", Color = C.White, Transparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = eggCard.ZIndex + 8 })
	UITheme.corner(flash, 0.06)
	local bh = Kit.tap(d, 0.13)
	local bw = bh / d.A / 0.42 -- square arrows in card fractions
	Kit.button(eggCard, { Name = "Prev", Text = "<", Kind = "Sky", Rect = { 0.06 + bw / 2, 1 - 0.03 - bh / 2, bw, bh }, OnActivated = function()
		S.Zone = (S.Zone - 2) % #ShopConfig.Eggs + 1
		S.Refresh()
	end })
	Kit.button(eggCard, { Name = "Next", Text = ">", Kind = "Sky", Rect = { 0.94 - bw / 2, 1 - 0.03 - bh / 2, bw, bh }, OnActivated = function()
		S.Zone = S.Zone % #ShopConfig.Eggs + 1
		S.Refresh()
	end })
	local zoneNum = Kit.text(eggCard, { Name = "Num", Text = "", Rect = { 0.5, 1 - 0.03 - bh / 2, 1 - 2 * bw - 0.16, bh * 0.6 } })

	-- right: info
	local rx, rw = 0.72, 0.56
	local title = Kit.text(body, { Name = "Title", Text = "", Rect = { rx, 0.07, rw, 0.12 } })
	local price, _, priceLabel = UITheme.iconLabel(body, "icon_stardust", { Name = "Price", Ratio = (0.3 * d.A) / 0.09, Text = "0", Color = C.Cash, Stroke = 0.12, ZIndex = body.ZIndex + 2 })
	Kit.place(price, rx, 0.18, 0.3, 0.09)
	local oddsBg = Kit.card(body, { Name = "Odds", Rect = { rx, 0.45, rw, 0.4 }, Color = C.CharcoalDeep, Corner = 0.08, Stroke = 0.01 })
	local oddsRows = {}
	for i = 1, 4 do
		local y = (i - 0.5) / 4
		local rarity = Kit.text(oddsBg, { Name = "Rarity" .. i, Text = "", XAlign = Enum.TextXAlignment.Left, Rect = { 0.2, y, 0.32, 0.18 }, Stroke = 0.12 })
		local name = Kit.text(oddsBg, { Name = "Name" .. i, Text = "", XAlign = Enum.TextXAlignment.Left, Rect = { 0.52, y, 0.34, 0.18 }, Stroke = 0.12 })
		local chance = Kit.text(oddsBg, { Name = "Chance" .. i, Text = "", Color = C.Cash, XAlign = Enum.TextXAlignment.Right, Rect = { 0.83, y, 0.28, 0.18 }, Stroke = 0.12 })
		oddsRows[i] = { Rarity = rarity, Name = name, Chance = chance }
	end
	local by = 1 - 0.03 - bh / 2
	local buy = Kit.button(body, { Name = "Buy", Text = "BUY", Kind = "Gold", Rect = { rx - rw / 4 - 0.005, by, rw / 2 - 0.02, bh }, OnActivated = function()
		local stands = Kit.Hub().EggStands
		if Kit.Attr("ActiveState") == "Hub" and Kit.near(type(stands) == "table" and stands[S.Zone] or nil) then
			Kit.HubAction("BuyEgg", { ZoneId = S.Zone })
		else
			local z = ZonesConfig.Get(S.Zone)
			Kit.Toast("Info", { Text = "Walk up to the " .. (if z then z.ShortName .. " " else "") .. "egg stand" })
		end
	end })
	Kit.button(body, { Name = "ViewOdds", Text = "VIEW ODDS", Kind = "Sky", Rect = { rx + rw / 4 + 0.005, by, rw / 2 - 0.02, bh }, OnActivated = function()
		Kit.Open("Odds", { Mode = "Egg", ZoneId = S.Zone })
	end })
	local lockNote = Kit.text(body, { Name = "Locked", Text = "", Color = C.Gold, Rect = { rx, by - bh / 2 - 0.06, rw, 0.08 } })

	local function drawEgg()
		egg:ClearAllChildren()
		local z = ZonesConfig.Get(S.Zone)
		local vf = Kit.viewport(egg, "View", { 0.5, 0.5, 1, 1 })
		if not Kit.assetPicture(vf, "Eggs", "Egg_" .. S.Zone) then
			vf:Destroy()
			local ic = UITheme.icon(egg, "icon_egg", { Name = "Icon", Size = UDim2.fromScale(0.8, 0.8), ZIndex = egg.ZIndex + 1 })
			local img = ic:FindFirstChild("Image")
			if img and z then
				img.ImageColor3 = UITheme.shade(z.Colors.Accent, 0.4)
			end
		end
		glow.BackgroundColor3 = if z then z.Colors.Accent else C.White
	end

	function S.Refresh()
		S.Token += 1
		local tok = S.Token
		local z = ZonesConfig.Get(S.Zone)
		local def = eggDef(S.Zone)
		title.Text = (if z then string.upper(z.Name) else "") .. " EGG"
		title.TextColor3 = if z then UITheme.shade(z.Colors.Accent, 0.35) else C.White
		zoneNum.Text = string.format("%d / %d", S.Zone, #ShopConfig.Eggs)
		priceLabel.Text = if def then UITheme.fmtShort(def.Cost) else "?"
		drawEgg()
		local ok = reached(S.Zone)
		local dust = Kit.Num("Stardust", 0)
		if not ok then
			Kit.setButton(buy, "LOCKED", "Slate", true)
			lockNote.Text = "Reach " .. (if z then z.ShortName else "that section") .. " first"
		elseif def and dust < def.Cost then
			Kit.setButton(buy, "NEED " .. UITheme.fmtShort(def.Cost - dust), "Slate", true)
			lockNote.Text = ""
		else
			Kit.setButton(buy, "BUY", "Gold", false)
			lockNote.Text = ""
		end
		for _, r in oddsRows do
			r.Rarity.Text, r.Name.Text, r.Chance.Text = "", "...", ""
		end
		local remote = Kit.Remote("GetDropRates")
		if not remote then
			return
		end
		local zone = S.Zone
		task.spawn(function()
			task.wait(0.35) -- arrow taps send one request (server limit: 4 GetDropRates per second)
			if S.Token ~= tok or not api.IsCurrent() then
				return
			end
			local okCall, res = pcall(function()
				return remote:InvokeServer("Egg" .. zone)
			end)
			if S.Token ~= tok or not api.IsCurrent() then
				return
			end
			local rates = if okCall and type(res) == "table" and type(res.rates) == "table" then table.clone(res.rates) else {}
			table.sort(rates, function(a, b)
				return Kit.rarityTier(a.rarity) > Kit.rarityTier(b.rarity)
			end)
			for i, r in oddsRows do
				local rate = rates[i]
				if rate then
					local pdef = PetsConfig.Get(tostring(rate.speciesId))
					r.Rarity.Text = string.upper(tostring(rate.rarity))
					r.Rarity.TextColor3 = Kit.rarityColor(rate.rarity)
					r.Name.Text = if pdef then pdef.Name else tostring(rate.speciesId)
					r.Chance.Text = LuckMath.FormatChance(tonumber(rate.chance) or 0)
				else
					r.Rarity.Text, r.Name.Text, r.Chance.Text = "", if i == 1 and not okCall then "Odds unavailable" else "", ""
				end
			end
		end)
	end

	open = { Egg = egg, Flash = flash }
	bag.add(function()
		open = nil
		S.Token += 1
	end)
	Kit.watch(bag, { "ClaimedMilestones" }, { "Stardust" }, function()
		-- price / lock only (the egg picture and odds keep)
		local def = eggDef(S.Zone)
		local dust = Kit.Num("Stardust", 0)
		if reached(S.Zone) then
			if def and dust < def.Cost then
				Kit.setButton(buy, "NEED " .. UITheme.fmtShort(def.Cost - dust), "Slate", true)
			else
				Kit.setButton(buy, "BUY", "Gold", false)
			end
			lockNote.Text = ""
		end
	end)
	S.Refresh()
	return bag.clear
end

-- info = HubActionResult("BuyEgg") info { Pets = { RolledPet }, NewIndexIds, ZoneId }
function EggScreen.OnHatch(info)
	if type(info) ~= "table" or type(info.Pets) ~= "table" or #info.Pets == 0 then
		return
	end
	hatchToken += 1
	local tok = hatchToken
	local okR, RevealUI = pcall(require, script.Parent:WaitForChild("RevealUI", 5))
	local okH, Hatch = pcall(require, script.Parent:WaitForChild("HatchCutscene", 5))
	task.spawn(function()
		local reduced = UITheme.Motion and UITheme.Motion.reduced == true
		if okH and type(Hatch) == "table" then
			-- 3D hatch: the section's egg rocks, cracks and each pet pops out over its rarity sunburst
			local zone = tonumber(info.ZoneId) or 1
			Hatch.Play(zone, info.Pets, {
				Seconds = SHOW_SECONDS,
				Reduced = reduced,
				Crack = function()
					Kit.Sfx("EggCrack")
				end,
				Card = function(pet, i, n)
					if hatchToken == tok and okR and type(RevealUI) == "table" then
						RevealUI.ShowPet(pet, i, n)
						Kit.Sfx(REVEAL_SFX[pet.Rarity] or "RevealPop")
					end
				end,
			})
			if hatchToken == tok and okR and type(RevealUI) == "table" then
				RevealUI.Hide()
			end
			return
		end
		local o = open
		if o and o.Egg.Parent and not reduced then
			if UITheme.shake then
				UITheme.shake(o.Egg)
			end
			task.wait(0.35)
			o.Flash.BackgroundTransparency = 0.1
			TweenService:Create(o.Flash, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
			UITheme.pop(o.Egg, 0.6, 0.3)
		end
		Kit.Sfx("EggCrack")
		if not (okR and type(RevealUI) == "table") then
			return
		end
		for i, pet in info.Pets do
			if hatchToken ~= tok then
				return
			end
			RevealUI.ShowPet(pet, i, #info.Pets)
			Kit.Sfx(REVEAL_SFX[pet.Rarity] or "RevealPop")
			task.wait(SHOW_SECONDS)
		end
		if hatchToken == tok then
			RevealUI.Hide()
		end
	end)
end

return EggScreen
