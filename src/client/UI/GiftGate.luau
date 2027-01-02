--!nocheck
-- GiftGate (owner, 2026-12-30: "add it so that the playtime rewards require you to like the game and join our group"): the two
-- things a player does before his first playtime gift opens. PlaytimeScreen asks for it when a gift is tapped; when both are done
-- the card goes and that gift opens. Attributes LikedGame (saved) and InGroup (asked of Roblox at every visit), both set by
-- HubServer (HubAction "GiftGate"), which refuses ClaimPlaytime until both are true. The first gift of his life needs neither (2027-01-02,
-- attribute FirstGiftOut); on every later one stands what is still missing (Needs), before he taps it.
-- Roblox lets no game see who liked it and has no prompt for it, so that half is the player's word. Joining has Roblox's own prompt.
local GroupService = game:GetService("GroupService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local Fx = require(script.Parent:WaitForChild("RewardFx"))

local GiftGate = {}
local hex = Color3.fromHex
local GROUP = EventsConfig.Group
local STEPS = {
	{ Key = "LikedGame", Name = "Like", Title = "LIKE THE GAME", Line = "Thumbs up on its page!", Press = "I LIKED IT!", Icon = "icon_like", Pair = { hex("#5FE3FF"), hex("#2450F0") } },
	{ Key = "InGroup", Name = "Join", Title = "JOIN THE GROUP", Line = GROUP.Name, Press = "JOIN", Group = true, Pair = { hex("#FF7AC8"), hex("#B51FD0") } },
}

function GiftGate.Done()
	return Kit.Attr("LikedGame") == true and Kit.Attr("InGroup") == true
end

-- the first gift of his life is still to come
function GiftGate.Free()
	return Kit.Attr("FirstGiftOut") ~= true
end

-- what a gift still needs, as its button says it
function GiftGate.Needs()
	return if Kit.Attr("LikedGame") == true then "JOIN FIRST!" elseif Kit.Attr("InGroup") == true then "LIKE FIRST!" else "LIKE + JOIN!"
end

-- body, d = the window's body and dims; onDone runs once, when both are done. Returns the card's close.
function GiftGate.Ask(body, d, onDone)
	local phone = d.Phone == true -- a phone's step is wide and low: the picture stands beside the words, not over them
	local W, H = if phone then 0.86 else 0.7, if phone then 0.98 else 0.84
	local L = if phone then { Size = 0.5, X = 0.2, Y = 0.31, Title = { 0.665, 0.2, 0.6, 0.22 }, Line = { 0.665, 0.42, 0.6, 0.17 } } else { Size = 0.46, X = 0.5, Y = 0.29, Title = { 0.5, 0.61, 0.92, 0.12 }, Line = { 0.5, 0.715, 0.92, 0.08 } }
	local card, close, dim = Kit.overlay(body, { Name = "GiftGate", W = W, H = H, TapOutside = true })
	local bag = Kit.bag()
	dim.Destroying:Once(bag.clear)
	UITheme.gradText(Kit.text(card, { Name = "Title", Text = "DO BOTH TO OPEN YOUR GIFTS!", Rect = { 0.5, 0.1, 0.92, 0.12 }, Stroke = 0.13 }), "Gold")
	local ratio = (d.H * H * 0.76) / (d.W * W * 0.455) -- a step's height by its width, for the square pictures
	local steps = {}
	local joining = 0 -- how often JOIN was pressed: an old wait ends by itself
	local function join(b)
		joining += 1
		local mine = joining
		Kit.setButton(b, "...", "Slate", true)
		local S = Enum.GroupMembershipStatus
		local ok, status = pcall(function() -- who is in it already sees no prompt
			return if Players.LocalPlayer:IsInGroupAsync(GROUP.Id) then S.AlreadyMember else GroupService:PromptJoinAsync(GROUP.Id)
		end)
		local wait = 0
		if ok and (status == S.Joined or status == S.AlreadyMember) then
			Kit.HubAction("GiftGate", { Joined = true })
			wait = 60 -- the server can hear "not in it" for up to a minute after he joined
		elseif ok and status == S.JoinRequestPending then
			Kit.Toast("Info", { Text = "Almost! The group still has to let you in." })
		elseif not ok then
			warn("[GiftGate] the group's prompt failed: " .. tostring(status))
			Kit.Toast("Error", { Text = "That didn't work. Try again!" })
		end
		task.delay(wait, function()
			if mine == joining and b.Parent and not steps.Join.Is then
				Kit.setButton(b, "JOIN", "Lime", false)
			end
		end)
	end
	for i, def in STEPS do
		local slab, rays = Kit.slab(card, { Name = def.Name, Rect = { 0.2575 + (i - 1) * 0.485, 0.575, 0.455, 0.76 }, Pair = def.Pair, Corner = 0.06, Rays = 0.25, RaysAt = { L.X, L.Y } })
		local z = slab.ZIndex
		local size, rest = L.Size, UDim2.fromScale(L.X, L.Y)
		local pic
		if def.Group then
			pic = UITheme.frame(slab, { Name = "Pic", ZIndex = z + 3, Size = UDim2.fromScale(size * 0.88 * ratio, size * 0.88), Position = rest })
			UITheme.corner(pic, 0.16)
			local im = Instance.new("ImageLabel")
			im.Name, im.BackgroundTransparency, im.ZIndex, im.AnchorPoint = "Emblem", 1, z + 4, Kit.CENTER
			Kit.place(im, 0.5, 0.5, 1, 1)
			im.Image = "rbxthumb://type=GroupIcon&id=" .. GROUP.Id .. "&w=150&h=150"
			UITheme.corner(im, 0.16)
			im.Parent = pic
			UITheme.outline(pic, { LightAlpha = 0.8, Bevel = false })
		else
			pic = UITheme.icon(slab, def.Icon, { Name = "Pic", Size = UDim2.fromScale(size * ratio, size), Position = rest, ZIndex = z + 3 })
		end
		local bob = Kit.loop(pic, 0.7, { Position = rest - UDim2.fromScale(0, 0.025) })
		Kit.text(slab, { Name = "Title", Text = def.Title, Rect = L.Title, ZIndex = z + 5, Stroke = 0.13 })
		Kit.text(slab, { Name = "Line", Text = def.Line, Rect = L.Line, ZIndex = z + 5, Stroke = 0.12 })
		local bh = Kit.tap(d, 0.17, H * 0.76)
		local b, holder
		b, holder = Kit.button(slab, { Name = def.Name .. "Button", Text = def.Press, Kind = "Lime", TSR = true, Corner = 0.3, Rect = { 0.5, 0.955 - bh / 2, 0.74, bh }, ZIndex = z + 6, OnActivated = function()
			if steps[def.Name].Is then
				return
			elseif def.Group then
				join(b)
			else
				Kit.HubAction("GiftGate", { Liked = true })
			end
		end })
		UITheme.shine(b, { Alpha = 0.4, Every = 2.8 + i * 0.5 })
		local tick = UITheme.icon(slab, "icon_check", { Name = "Tick", Size = UDim2.fromScale(0.3 * ratio, 0.3), Position = UDim2.fromScale(0.5, 0.865), ZIndex = z + 8 })
		tick.Visible = false
		steps[def.Name] = { Is = false, Set = function(pop)
			steps[def.Name].Is = true
			holder.Visible, tick.Visible = false, true
			if rays then
				rays.Visible = false
			end
			if bob then
				bob:Cancel()
				pic.Position = rest
			end
			if pop then
				UITheme.pop(tick, 0.2, 0.45)
				Fx.flash(slab, 0.06, z + 20)
			end
		end }
	end
	local over = false
	local function look(first)
		for _, def in STEPS do
			if Kit.Attr(def.Key) == true and not steps[def.Name].Is then
				steps[def.Name].Set(first ~= true)
			end
		end
		if GiftGate.Done() and not over then
			over = true
			task.delay(0.7, function() -- both ticks are seen before it goes
				if dim.Parent then
					close()
					onDone()
				end
			end)
		end
	end
	Kit.watch(bag, nil, { "LikedGame", "InGroup" }, look)
	look(true)
	if not Fx.reduced() then
		local s = Instance.new("UIScale")
		s.Scale = 0.8
		s.Parent = card
		TweenService:Create(s, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	return close
end

return GiftGate
