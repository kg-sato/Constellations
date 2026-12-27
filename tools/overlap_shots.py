"""What lies on what when several things are up at the same time (owner, 2026-12-27: "parts of the UI that cause overlap when there are
popups"). tools/gates/ui_probe.luau looks at one quiet state; this raises the combinations a player really meets and compares the drawn
pieces of every group with every other group, with the thumbstick, the jump button and Roblox's own top bar buttons.
    python tools/studio_lock.py <name> -- python tools/overlap_shots.py <folder under qa/overlap> [device ...] [part ...]
Devices: labels of tools/ui_sweep.py (default phone_20x9 phone_16x9). Parts, each on every device (default all):
  join     the first seconds in the hub: boost pill with every boost, welcome card, away card
  hub      pill, two notices, offer card, luck banner, event banner, grown levels, CALL THEM BACK, by themselves and together
  tips     the boost pill's open card with notices and an offer
  windows  every window with two notices over it
  launch   the launch screen with two notices     train   the wind tunnel with two notices     cards   a section's first-time card, the rewards
  back     CALL THEM BACK!, its card with the three pets opened, bought from and closed with real clicks
  odds     the ODDS lists of the shop, the Sky Tree's charm and CALL THEM BACK, opened with real clicks
  flight   one whole flight, its landing and the way home, watched all the time (first device only)
One Play. A picture of each state, report.json and one line a state: the pairs that touch (group x group, px wide x px high), pieces off
the screen. `now` = as the picture shows it, `ever` = longer than 0.6 s at any time since the state began. Refuses while Studio is in Play."""
import json, os, pathlib, re, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOCK = ROOT / "qa" / ".play_lock"
PARTS = ["join", "hub", "tips", "windows", "launch", "train", "cards", "back", "odds", "flight", "buyback"]
DEVICES = {d[0]: d for d in ui_sweep.DEVICES}
LP = "local p = game:GetService('Players').LocalPlayer "
PETS = ("StarHamster", "OrbitDrone", "ThunderOwl", "RadarBat")

# stays in the running game (a tool's own require gives a second, empty copy of every module). QADo = "<n>:<Luau>" runs that code with
# UI, State and the modules at hand and answers in QADid; the watcher compares the groups three times a second and keeps QASeen
EYES = r"""local Players, Http, Gs, UIS = game:GetService('Players'), game:GetService('HttpService'), game:GetService('GuiService'), game:GetService('UserInputService')
local p = Players.LocalPlayer
local pg, ps = p.PlayerGui, p.PlayerScripts
local ENV = { p = p, UI = require(ps.HUDController).UI, State = require(ps.ClientState), Rescue = require(ps.UI.RescueUI), Tunnel = require(ps.UI.TunnelUI), Events = require(game.ReplicatedStorage.Config.EventsConfig) }
local ENGINE = { Chat = true, TouchGui = true, Freecam = true, BubbleChat = true, ProximityPrompts = true, QAOverlap = true, QteUI = true, FilmSpeed = true, CloudCover = true, FlightEdge = true, RevealBars = true } -- the last five draw over the whole screen on purpose
local LIGHT = { Glow = true, Halo = true, Rays = true, Shadow = true, Paper = true, Shine = true, Veil = true, Dim = true, Tint = true, Ring = true, Wash = true, Flash = true, Drift = true, Backdrop = true }
local function box(g) local a, s = g.AbsolutePosition, g.AbsoluteSize return { a.X, a.Y, a.X + s.X, a.Y + s.Y } end
local function cut(a, b) return { math.max(a[1], b[1]), math.max(a[2], b[2]), math.min(a[3], b[3]), math.min(a[4], b[4]) } end
local function drawn(g)
	if LIGHT[g.Name] or g:GetAttribute('Bleed') then return nil end
	if (g:IsA('TextLabel') or g:IsA('TextButton')) and g.Text ~= '' and g.TextTransparency < 0.7 then
		local r, t = box(g), g.TextBounds
		if g.BackgroundTransparency < 0.7 then return r end
		local w = math.min(t.X, r[3] - r[1]) local h = math.min(t.Y, r[4] - r[2])
		local x = if g.TextXAlignment == Enum.TextXAlignment.Left then r[1] elseif g.TextXAlignment == Enum.TextXAlignment.Right then r[3] - w else (r[1] + r[3] - w) / 2
		local y = (r[2] + r[4] - h) / 2
		return { x, y, x + w, y + h }
	end
	if g:IsA('GuiButton') and g.Active or g:IsA('ViewportFrame') and g.ImageTransparency < 0.7 or g.BackgroundTransparency < 0.7 then return box(g) end
	if (g:IsA('ImageLabel') or g:IsA('ImageButton')) and g.Image ~= '' and g.ImageTransparency < 0.7 then return box(g) end
	return nil
end
local function gather(g, clip, whole, out)
	if not g.Visible or g:IsA('CanvasGroup') and g.GroupTransparency > 0.7 then return end
	if g.ClipsDescendants or g:IsA('CanvasGroup') then clip = cut(clip, box(g)) end
	local r = drawn(g)
	if r then
		r = cut(r, clip)
		local w, h = r[3] - r[1], r[4] - r[2]
		if w > 2 and h > 2 and not (w > 0.985 * whole.X and h > 0.9 * whole.Y) and not (w > 0.985 * whole.X and h < 0.2 * whole.Y) then
			r.N = g.Name
			table.insert(out, r)
		end
	end
	for _, c in g:GetChildren() do if c:IsA('GuiObject') then gather(c, clip, whole, out) end end
end
local function groups()
	local out, off = {}, {}
	local whole, inset = workspace.CurrentCamera.ViewportSize, Gs:GetGuiInset()
	local all = { -1e5, -1e5, 1e5, 1e5 }
	for _, sg in pg:GetChildren() do
		if sg:IsA('ScreenGui') and sg.Enabled and not ENGINE[sg.Name] then
			for _, c in sg:GetChildren() do
				if c:IsA('GuiObject') then
					local parts = if sg.Name == 'Toasts' then c:GetChildren() else { c }
					for i, part in parts do
						local list = {}
						if part:IsA('GuiObject') then gather(part, all, whole, list) end
						if #list > 0 then
							local name = sg.Name .. '.' .. part.Name .. (if #parts > 1 then tostring(i) else '')
							while out[name] do name ..= "'" end
							out[name] = list
							local o = box(sg)
							for _, r in list do
								if r[1] < o[1] - 3 or r[2] < o[2] - 3 or r[3] > o[3] + 3 or r[4] > o[4] + 3 then
									table.insert(off, string.format('%s/%s %d,%d %dx%d', name, r.N, r[1], r[2], r[3] - r[1], r[4] - r[2]))
									break
								end
							end
						end
					end
				end
			end
		end
	end
	if UIS.TouchEnabled then
		local tg = pg:FindFirstChild('TouchGui')
		if tg and tg.Enabled and Gs.TouchControlsEnabled then
			for name, names in { JUMP = { 'JumpButton' }, STICK = { 'ThumbstickStart', 'ThumbstickFrame' } } do
				for _, n in names do
					local g = tg:FindFirstChild(n, true)
					if g and g.AbsoluteSize.X > 0 then
						local up, o = true, g
						while o and o ~= tg do up = up and o.Visible o = o.Parent end
						if up then local r = box(g) r.N = n out[name] = { r } break end
					end
				end
			end
		end
	end
	local bar = Gs.TopbarInset
	if bar.Min.X > 0 then out.TOPBAR = { { 0, -inset.Y, bar.Min.X, bar.Max.Y - inset.Y - 4, N = 'Roblox' } } end
	return out, off
end
local function pairsOf(g)
	local names, out = {}, {}
	for n in g do table.insert(names, n) end
	table.sort(names)
	for i, a in names do
		for j = i + 1, #names do
			local b, best = names[j], nil
			if string.find(a, '^Toasts') and string.find(b, '^Toasts') then continue end -- a notice's tap box is taller than the notice
			for _, x in g[a] do
				for _, y in g[b] do
					local w, h = math.min(x[3], y[3]) - math.max(x[1], y[1]), math.min(x[4], y[4]) - math.max(x[2], y[2])
					if w > 3 and h > 3 and (not best or w * h > best.w * best.h) then best = { w = math.floor(w), h = math.floor(h), on = x.N .. ' x ' .. y.N } end
				end
			end
			if best then out[a .. ' x ' .. b] = best end
		end
	end
	return out
end
local seen, since, last = {}, os.clock(), {}
p:GetAttributeChangedSignal('QAFrom'):Connect(function() seen, since = {}, os.clock() end)
task.spawn(function()
	while script.Parent do
		local ok, err = pcall(function()
			local g, off = groups()
			local now = pairsOf(g)
			for k, v in now do
				local s = seen[k] or { n = 0, w = 0, h = 0, at = math.floor((os.clock() - since) * 10) / 10, state = p:GetAttribute('ActiveState') }
				s.n += 1
				if v.w * v.h >= s.w * s.h then s.w, s.h, s.on = v.w, v.h, v.on end
				seen[k] = s
			end
			local rects = {}
			for n, list in g do
				local u = { 1e5, 1e5, -1e5, -1e5 }
				for _, r in list do u = { math.min(u[1], r[1]), math.min(u[2], r[2]), math.max(u[3], r[3]), math.max(u[4], r[4]) } end
				rects[n] = string.format('%d,%d %dx%d', u[1], u[2], u[3] - u[1], u[4] - u[2])
			end
			local hud = pg:FindFirstChild('HUD')
			last = { now = now, off = off, rects = rects, state = p:GetAttribute('ActiveState'), gui = hud and string.format('%dx%d', hud.AbsoluteSize.X, hud.AbsoluteSize.Y) }
		end)
		if not ok then last = { error = tostring(err) } end
		task.wait(0.3)
	end
end)
p:GetAttributeChangedSignal('QAAsk'):Connect(function()
	local ever = {}
	for k, s in seen do if s.n >= 3 then ever[k] = s end end
	last.ever = ever
	p:SetAttribute('QASeen', Http:JSONEncode(last))
end)
p:SetAttribute('QAEyes', 'open')
_G.QAEnv = ENV
"""
# one command inside the game: a LocalScript of its own, which shares the modules of the running game. It stays: every timer that the
# command starts in a module dies with it
DO = """local p = game:GetService('Players').LocalPlayer
p:SetAttribute('QADid', nil)
local s = Instance.new('LocalScript')
s.Name = 'QADo'
s.Source = [==[local p = game:GetService('Players').LocalPlayer
local ok, out = pcall(function()
local E = _G.QAEnv
local UI, State, Rescue, Tunnel, Events = E.UI, E.State, E.Rescue, E.Tunnel, E.Events
%s
end)
p:SetAttribute('QADid', tostring(ok) .. ' ' .. tostring(out))]==]
s.Parent = p.PlayerGui
for _ = 1, 240 do if p:GetAttribute('QADid') then break end task.wait() end
return p:GetAttribute('QADid') or 'no answer from inside'"""
TWO = "UI.Toasts.Push('ClosestUpgrade', { Name = 'Storm Thunder Wings', Affordable = true, Life = 9, Tier = 4 }) task.wait(0.1) UI.Toasts.Push('Reward', { Text = 'Called back! +3 pets saved ' .. math.random(100), Life = 9 })"
OWN = "UI.LuckBanner.Drop({ UserId = p.UserId, OneIn = 150000, SpeciesId = 'NebulaDragon', SizeTier = 'Colossal', MutMod = 'Rainbow' })"
GROWN = "UI.OfflineScreen.Claimed({ Id = 'qa' .. os.clock(), Grown = { { Key = 'Training', Level = 7 }, { Key = 'Luck', Level = 5 } } })"
BACK = """Rescue.ShowCallBack(40, { Zone = %d, Until = os.clock() + 60, Buy = function() p:SetAttribute('QABought', (p:GetAttribute('QABought') or 0) + 1) end, Pets = { %s } }, Vector2.new(0.7, 0.46))"""


def trio(zone, *pets):
    """CALL THEM BACK! for a landing of three: (species, rarity, size, mutation, 1 in N, saved, new)"""
    one = "{ SpeciesId = '%s', Rarity = '%s', SizeTier = '%s', MutMod = '%s', OneIn = %d, Saved = %s, IsNew = %s }"
    return BACK % (zone, ", ".join(one % (*q[:5], str(q[5]).lower(), str(q[6]).lower()) for q in pets))


FIRST = trio(1, ("CloudPuppy", "Rare", "Normal", "None", 64, True, False), ("BalloonPiglet", "Legendary", "Big", "None", 2150, False, True), ("WindBunny", "Uncommon", "Normal", "Golden", 48, False, False))
TRIOS = {"first": FIRST,
         "rare": trio(8, ("NebulaDragon", "Mythic", "Colossal", "Rainbow", 184000000, False, True), ("CrystalWhale", "Legendary", "Normal", "None", 52000, True, False), ("SingularitySerpent", "Epic", "Huge", "Diamond", 910000, False, True))}
rep = {}


def run(code, dm="Client"):
    return (studio.run(code, dm).strip().splitlines() or [""])[-1]


def do(code):
    out = run(DO % code)
    if not out.startswith("true"):
        print("   inside:", out[-300:], flush=True)
    return out


def attr(name, value):
    v = "nil" if value is None else json.dumps(value) if not isinstance(value, bool) else str(value).lower()
    run(LP + f"p:SetAttribute('{name}', {v}) return 1")


def fresh():
    attr("QAFrom", str(time.time()))


def look(key, picture=True):
    """a picture, then what the watcher has"""
    if picture:
        os.environ["STUDIO_SHOT"] = str(OUT / f"{key}.png")
        studio.call("screen_capture", {"capture_id": key, "datamodel_type": "Client"})
    raw = run(LP + "p:SetAttribute('QAAsk', os.clock()) task.wait() return 'SEEN ' .. tostring(p:GetAttribute('QASeen'))")
    j = json.loads(raw[5:]) if raw.startswith("SEEN {") else {"error": raw[-200:]}
    rep[key] = j
    now, ever = j.get("now") or {}, j.get("ever") or {}
    line = [f"{k} {v['w']}x{v['h']} ({v['on']})" for k, v in now.items()] if now else []
    line += [f"[ever {v['n'] * .3:.0f}s from {v['at']}s] {k} {v['w']}x{v['h']} ({v['on']})" for k, v in ever.items() if k not in now] if ever else []
    print(f"{key} | {j.get('state')} {j.get('gui')} | touching {len(line)}" + "".join("\n    " + x for x in line)
          + ("\n    OFF " + " | ".join(j["off"][:6]) if j.get("off") else "") + (" ERROR " + j["error"] if "error" in j else ""), flush=True)


def point(dev, name):
    """the pointer on a piece of the HUD. A touch shape takes no pointer: it is moved on the PC's shape, and the screen then changes under it"""
    me = run(LP + "return p.Name")
    device("pc_16x9")
    time.sleep(1)
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "instance_path": f"game.Players.{me}.PlayerGui.HUD.{name}"}]})
    time.sleep(0.6)
    device(dev)
    time.sleep(1.5)
    attr("CallBack", False)  # the HUD measures the card again: it was open before the shape changed, which no player does
    attr("CallBack", None)
    print("   tip open", run(LP + "return tostring(p.PlayerGui.HUD.EventTip.Visible)"), flush=True)


def calm_hub():
    """nothing raised by this tool stands any more"""
    attr("QAOffer", "")
    attr("QAOpenScreen", "")
    do("Rescue.HideCallBack(true) UI.OfferCard.Hide(999)")  # the game's own offers sleep as well
    time.sleep(0.5)


def hub(dev):
    calm_hub()
    fresh()
    time.sleep(1)
    look(f"{dev}_hub")
    fresh()
    do(TWO)
    time.sleep(0.8)
    look(f"{dev}_toasts")
    time.sleep(8)
    for kind in ("Wing", "Level", "Train"):
        attr("QAOffer", kind)
        time.sleep(1.2)
        fresh()
        time.sleep(0.8)
        look(f"{dev}_offer_{kind}")
    fresh()
    do(TWO)
    time.sleep(0.8)
    look(f"{dev}_offer_toasts")
    calm_hub()
    do("UI.OfferCard.Hide(0) " + GROWN + " " + FIRST + " " + TWO)  # the game's own offer wants to come as well
    time.sleep(1.2)
    fresh()
    time.sleep(1)
    look(f"{dev}_grown_back_toasts")
    do("Rescue.DockCallBack()")
    time.sleep(0.6)
    fresh()
    time.sleep(0.8)
    look(f"{dev}_grown_docked_toasts")
    calm_hub()
    time.sleep(1.2)
    fresh()
    time.sleep(0.8)
    look(f"{dev}_grown_toasts")
    time.sleep(8)
    do(OWN)
    time.sleep(1.6)
    fresh()
    do(TWO)
    time.sleep(1)
    look(f"{dev}_banner_toasts")
    time.sleep(8)
    do("for _, e in Events.Major do if e.Id ~= 'Frost' then UI.LuckBanner.Event(e) break end end")
    time.sleep(1.6)
    fresh()
    time.sleep(0.8)
    look(f"{dev}_event_banner")
    time.sleep(5)


def tips(dev):
    calm_hub()
    point(dev, "Events.Capsule.Disc2")
    fresh()
    time.sleep(0.8)
    look(f"{dev}_tip")
    do(TWO)
    time.sleep(0.8)
    look(f"{dev}_tip_toasts")
    attr("QAOffer", "Wing")
    time.sleep(1.2)
    look(f"{dev}_tip_offer_toasts")
    point(dev, "Currency.WingPower")
    fresh()
    time.sleep(0.8)
    look(f"{dev}_tip_gone")


def windows(dev):
    for name in ("Shop", "Pets", "Index", "Settings", "Daily", "Gifts", "SkyTree", "Wings", "Airship", "Frost", "Offline"):
        attr("QAOpenScreen", "")
        time.sleep(0.4)
        attr("QAOpenScreen", name)
        time.sleep(1.4)
        fresh()
        do(TWO)
        time.sleep(0.8)
        look(f"{dev}_win_{name}")
    attr("QAOpenScreen", "")
    time.sleep(1)
    look(f"{dev}_win_closed")
    time.sleep(6)


def launch(dev):
    run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1")
    time.sleep(3)
    fresh()
    time.sleep(1)
    look(f"{dev}_launch")
    do(TWO)
    time.sleep(0.8)
    look(f"{dev}_launch_toasts")
    run(LP + "p.Character:PivotTo(CFrame.new(0, 6, -26)) return 1")
    time.sleep(3)


def train(dev):
    import tunnel_shots
    print("  ", run(tunnel_shots.STEP_IN))
    for _ in range(20):
        if run(LP + "return tostring(p:GetAttribute('Training'))").endswith("true"):
            break
        time.sleep(1)
    time.sleep(7)
    fresh()
    time.sleep(1)
    look(f"{dev}_train")
    do(TWO)
    time.sleep(0.8)
    look(f"{dev}_train_toasts")
    run("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('Train', { On = false }) return 1")
    time.sleep(3)
    run(LP + "p.Character:PivotTo(CFrame.new(0, 6, -26)) return 1")
    time.sleep(3)
    calm_hub()
    do("task.spawn(Tunnel.Offer, '+8/s > +16/s POWER', 'BUY $9K', 'Lime', 'THERMAL') " + TWO)
    time.sleep(3)
    fresh()
    time.sleep(0.8)
    look(f"{dev}_tunnel_card")
    time.sleep(8)


def cards(dev):
    attr("QAMilestone", 3)
    time.sleep(2.5)
    fresh()
    time.sleep(0.8)
    look(f"{dev}_section")
    attr("QAMilestone", 0)
    time.sleep(1)
    attr("QASummary", "boosts")
    time.sleep(2.5)
    fresh()
    time.sleep(0.8)
    look(f"{dev}_summary")
    attr("QASummary", "")
    time.sleep(1.5)


WIDE = [0]


def device(dev):
    """on this screen; its whole width counts for the clicks (press)"""
    m = re.search(r"(\d+), \d+\s*$", ui_sweep.set_device(*DEVICES[dev][1:], "Client").strip())
    WIDE[0] = int(m.group(1)) if m else 0


def press(path):
    """a real click on the first visible piece of PlayerGui whose full name ends so"""
    found = run(LP + f"""local best
for _, g in p.PlayerGui:GetDescendants() do
	if g:IsA('GuiButton') and string.sub(g:GetFullName(), -#'{path}') == '{path}' and g.AbsoluteSize.X > 0 then
		local up, seen = g, true
		while up and up:IsA('GuiObject') do seen = seen and up.Visible up = up.Parent end
		if seen and (not up or not up:IsA('LayerCollector') or up.Enabled) then
			local c, v = g.AbsolutePosition + g.AbsoluteSize / 2, workspace.CurrentCamera.ViewportSize
			if c.X > 0 and c.Y > 0 and c.X < v.X and c.Y < v.Y - 60 then g:SetAttribute('QAPress', true) best = best or g end
		end
	end
end
if not best then return 'nothing' end
local h = p.PlayerGui.QAOverlap
h:SetAttribute('QAHits', 0)
best.Activated:Once(function() h:SetAttribute('QAHits', 1) end)
return 'AT ' .. (best.AbsolutePosition.X + best.AbsoluteSize.X / 2) .. ' ' .. (best.AbsolutePosition.Y + best.AbsoluteSize.Y / 2) .. ' size ' .. math.round(best.AbsoluteSize.X) .. 'x' .. math.round(best.AbsoluteSize.Y)""")
    if not found.startswith("AT"):
        print("   no", path, found[-80:], flush=True)
        return False
    x, y = map(float, found.split()[1:3])
    vp = float(run(LP + "return tostring(workspace.CurrentCamera.ViewportSize.X)").split()[-1])
    x += max(WIDE[0] - vp, 0) / 2  # a click counts from the screen's edge, a gui from its notch
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": round(x), "y": round(y)}, {"action": "wait", "wait_time_ms": 120}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
    time.sleep(0.3)
    print("  ", path, found, "| hit", run(LP + "return tostring(p.PlayerGui.QAOverlap:GetAttribute('QAHits'))"), flush=True)
    return True


def odds(dev):
    end = LP + "local n = 0 for _, g in p.PlayerGui:GetDescendants() do if g.Name == 'List' and g:IsA('ScrollingFrame') and g:FindFirstAncestor('OddsList') then g.CanvasPosition = Vector2.new(0, 1e5) n += 1 end end return n"
    attr("QAOpenScreen", "Shop")
    time.sleep(2)
    for tab in ("Featured", "Boosts", "Passes"):
        press(tab)
        time.sleep(1.5)
        look(f"{dev}_odds_shop_{tab}")
        if press("Odds.Hit"):
            time.sleep(2.5)
            look(f"{dev}_odds_{tab}")
            run(end)
            time.sleep(0.6)
            look(f"{dev}_odds_{tab}_end")
            press("OddsList.Card.NextHolder.Next") or press("OddsList.Card.Next")
            time.sleep(1.5)
            look(f"{dev}_odds_{tab}_next")
            press("OddsList.Card.CloseHolder.Close") or press("OddsList.Card.Close")
            time.sleep(0.8)
    attr("QAOpenScreen", "SkyTree")
    time.sleep(2)
    attr("QASkyTreeFocus", "Luck:5")
    time.sleep(1.5)
    look(f"{dev}_odds_tree")
    if press("Odds.Hit"):
        time.sleep(2.5)
        look(f"{dev}_odds_tree_list")
        press("OddsList.Card.CloseHolder.Close") or press("OddsList.Card.Close")
    attr("QASkyTreeFocus", None)
    attr("QAOpenScreen", "")
    time.sleep(1)
    do(FIRST)
    time.sleep(1.5)
    look(f"{dev}_odds_back")
    if press("Odds.Hit"):
        time.sleep(2.5)
        look(f"{dev}_odds_back_list")
        press("OddsList.Card.CloseHolder.Close") or press("OddsList.Card.Close")
    do("Rescue.DockCallBack()")
    time.sleep(1.2)
    look(f"{dev}_odds_back_dock")
    do("Rescue.HideCallBack(true)")


def back(dev):
    calm_hub()
    for name, code in TRIOS.items():
        do(code)
        time.sleep(1.2)
        look(f"{dev}_back_{name}_0")
        if not press("CallBack"):
            continue
        for i, wait in enumerate((0.2, 0.7, 1.2, 2.5)):
            time.sleep(wait)
            look(f"{dev}_back_{name}_{i + 1}")
        attr("QABought", 0)
        press("BuyHolder.Buy")
        time.sleep(0.5)
        print("   bought", run(LP + "return tostring(p:GetAttribute('QABought'))"), flush=True)
        if name == "first" and press("Odds.Hit"):
            time.sleep(2)
            look(f"{dev}_back_{name}_odds")
            press("OddsList.Card.CloseHolder.Close")
            time.sleep(0.6)
        press("CallBackCard.Card.CloseHolder.Close")
        time.sleep(0.8)
        print("   closed", run(LP + "return tostring(p.PlayerGui:FindFirstChild('CallBackUI') == nil) .. ' modal ' .. tostring(p:GetAttribute('UIModalOpen'))"), flush=True)
        look(f"{dev}_back_{name}_after")
        do("Rescue.HideCallBack(true)")
        time.sleep(0.6)


def flight(dev):
    """every group from the press to half a minute after he is home"""
    start = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
    print("  ", studio.run(start, "Server").strip()[-60:])
    fresh()
    t0, home, i, was = time.time(), None, 0, ""
    while time.time() - t0 < 150 and not (home and time.time() - home > 25):
        state = run(LP + "return tostring(p:GetAttribute('ActiveState')) .. ' ' .. tostring(p:GetAttribute('AutoTestState'))")
        if state != was:
            look(f"{dev}_flight_{i:02d}_{was.split(' ')[0] or 'Start'}", False)  # what the state before it showed
            fresh()
            was = state
        if state.startswith("Flying"):
            do(TWO)
        if state.startswith("Hub") and i > 6:
            home = home or time.time()
        time.sleep(1.5)
        look(f"{dev}_flight_{i:02d}_{state.split(' ')[0]}")
        i += 1
    studio.run("game:GetService('Players'):GetPlayers()[1]:SetAttribute('AutoTest', nil) return 1", "Server")


def buyback(dev):
    """the whole way with the server's own offer: a flight, its pick, home, the button, the card, Buy, the receipt, the film, two pets more.
    CALM=1: with Reduced Motion. The film's clip: qa/overlap/<tag>/<dev>_buyback.mp4"""
    calm = os.environ.get("CALM") == "1"
    run(LP + f"game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', {{ ReducedMotion = {str(calm).lower()} }}) return 1")
    start = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
    pets = lambda: int(run(LP + "return tostring(p:GetAttribute('PetCount'))"))  # noqa: E731
    n0 = pets()
    print("  ", studio.run(start, "Server").strip()[-60:])
    shown = LP + ("local g = p.PlayerGui:FindFirstChild('RescueUI') return tostring(p:GetAttribute('ActiveState') == 'Hub' and g ~= nil and g:FindFirstChild('CallBack', true) ~= nil) "
                  ".. ' ' .. tostring(p:GetAttribute('ActiveState'))")
    t0, up = time.time(), ""
    while time.time() - t0 < 170 and not up.startswith("true"):
        time.sleep(1)
        up = run(shown)
    studio.run("game:GetService('Players'):GetPlayers()[1]:SetAttribute('AutoTest', nil) return 1", "Server")
    n1 = pets()
    print("   button", up, f"after {time.time() - t0:.0f} s, pets {n0} -> {n1}", flush=True)
    time.sleep(1.5)
    look(f"{dev}_buyback_button")
    time.sleep(3)  # it moves to its place at the edge
    opened = press("CallBack")
    time.sleep(3)
    look(f"{dev}_buyback_card")
    bought = press("BuyHolder.Buy")
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    time.sleep(1)
    studio.run(f"local s = game:GetService('ServerStorage') s:SetAttribute('TestReceipt', '') s:SetAttribute('TestReceipt', 'SaveAllThree:qa_{dev}_{int(t0)}') return 1", "Server")
    seen, t1 = set(), time.time()
    while time.time() - t1 < 16:
        seen.add(run(LP + "return tostring(p:GetAttribute('CineState')) .. ' ' .. tostring(p:GetAttribute('FilmName'))"))
        time.sleep(0.4)
    v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
    if v:
        shutil.copyfile(v.group(1).replace("\\\\", "\\"), OUT / f"{dev}_buyback{'_calm' if calm else ''}.mp4")
    look(f"{dev}_buyback_after")
    n2 = pets()
    left = run(LP + "local r, c = p.PlayerGui:FindFirstChild('RescueUI'), p.PlayerGui:FindFirstChild('CallBackUI') return tostring(r ~= nil and r:FindFirstChild('CallBack', true) ~= nil) .. ' ' .. tostring(c ~= nil) "
                    ".. ' ' .. tostring(p:GetAttribute('UIModalOpen')) .. ' ' .. tostring(p:GetAttribute('ActiveState')) .. ' ' .. workspace.CurrentCamera.CameraType.Name")
    print("   receipt", studio.run("return tostring(game:GetService('ServerStorage'):GetAttribute('TestReceiptResult'))", "Server").strip()[-60:], "| films", sorted(seen))
    ok = opened and bought and n1 == n0 + 1 and n2 == n1 + 2 and any("CallBack" in s for s in seen) and left == "false false false Hub Custom"
    print(f"   {'PASS' if ok else 'FAIL'} {dev} the pets are called back: {n0} -> {n1} -> {n2}, left (button, card, window, state, camera) {left}", flush=True)


def main():
    devs = [a for a in sys.argv[2:] if a in DEVICES] or ["phone_20x9", "phone_16x9"]
    parts = [a for a in sys.argv[2:] if a in PARTS] or PARTS
    bad = [a for a in sys.argv[2:] if a not in DEVICES and a not in PARTS]
    if bad:
        sys.exit(f"unknown: {bad}")
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    now = int(time.time())
    save = {"WingPower": 42000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 123456789, "TotalFlights": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6,
            "BestZone": 4, "Levels": {"Training": 6, "Income": 5, "Luck": 4, "Bag": 2, "Space": 1}, "LastLogoutUnix": now - 8 * 60, "GodLuck": 1,
            "TrainBoostExpiresUnix": now + 5400, "MoneyBoostExpiresUnix": now + 5400, "PotionLuckExpiresUnix": now + 5400, "DailyLuckExpiresUnix": now + 5400, "DailyLuckAdd": 0.2,
            "ClaimedMilestones": {str(z): True for z in range(1, 13)},
            "OwnedPets": {f"u{i}": {"SpeciesId": s, "Rarity": "Common", "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False} for i, s in enumerate(PETS)},
            "PlotSlots": [{"PetUid": f"u{i}", "PendingStardust": 0, "LastTickUnix": 0} for i in range(len(PETS))]}
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        for _ in range(40):
            if run(LP + "return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
                break
            time.sleep(1)
        device(devs[0])
        print("eyes", run(LP + f"local s = Instance.new('LocalScript') s.Name = 'QAOverlap' local g = Instance.new('ScreenGui') g.Name, g.ResetOnSpawn, g.Parent = 'QAOverlap', false, p.PlayerGui "
                          f"s.Source = {studio.lstr(EYES)} s.Parent = g for _ = 1, 600 do if p:GetAttribute('QAEyes') then break end task.wait() end return tostring(p:GetAttribute('QAEyes'))"), flush=True)
        if "join" in parts:
            for _ in range(60):
                if run(LP + "return tostring(p.PlayerGui:FindFirstChild('LoadingScreen') == nil)").endswith("true"):
                    break
                time.sleep(0.5)
            fresh()
            for i in range(4):
                time.sleep(1)
                look(f"{devs[0]}_join{i}")
        time.sleep(4)
        for n, dev in enumerate(devs):
            if n:
                device(dev)
                time.sleep(2)
            for part in parts:
                if part == "join" or part == "flight" and n or part == "buyback" and "buyback" not in sys.argv:
                    continue
                try:
                    globals()[part](dev)
                except (ValueError, KeyError) as e:
                    print("  ", dev, part, "stopped:", repr(e)[:200], flush=True)
    finally:
        errs = [x for x in studio.call("get_console_output", {}).splitlines() if ("rror" in x or "attempt to" in x) and "TeamCreate" not in x]
        print("script errors", len(errs), *errs[:10], sep="\n  ", flush=True)
        rep["errors"] = errs[:30]
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        time.sleep(1.5)
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if len(sys.argv) < 2:
    sys.exit(__doc__)
OUT = ROOT / "qa" / "overlap" / sys.argv[1]
if __name__ == "__main__":
    main()
