"""Coordinator only (starts and stops Play itself; refuses while Studio is in Play: the owner may be playtesting). The offer
cards (UI/OfferCard), the TeleportTo action and the Workshop in front of the own pen (owner, 2026-12-21: board
qa/canvas/9-training/v4-workshop-simple; WorldConfig.Train). Every position comes from WorldConfig in the running game.
  python tools/offer_probe.py          the wing offer and its TELEPORT (a real click) to the shop, a fast second call and a
                                       bad station refused, the TRAIN offer (its tile shows the own Workshop's shown look
                                       and pad only) and its TELEPORT (a real click) into the own ring with training on;
                                       the Upgrade prompt over the Workshop's pad (owner only, off while training),
                                       training refused away from the own ring, auto-stop, stepping into the ring starts it
                                       with the camera on its shot; E (a real key press) at the pad opens the Workshop;
                                       real upgrades (36 clicks on the Workshop's UPGRADE buttons, tier 12 from the
                                       TestWing seam) grow the own Workshop from its first look to Halfway at 18 levels and
                                       Maxed at 36, the pad and the prompt moving with it, and at each look the trainee
                                       hangs from the bar by both hands and the wings clear its posts while flapping (tier 3
                                       and tier 12 at the first look, tier 12 after); BUY away from the shop teleports and
                                       buys
  python tools/offer_probe.py shots    plus the own Workshop at each look in the training shot (QATrain flaps) on PC 16:9
                                       and phone 20:9 -> qa/offer/<device>_<look>.png, and both cards and the Wings
                                       screen per device -> qa/offer/
Run it as: python tools/studio_lock.py <worker> -- python tools/offer_probe.py"""
import json, os, re, sys, time, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E401

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "offer"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "
WC = "local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig) local TR = WC.Train "
POS = "local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart') return r and string.format('%.2f,%.2f', r.Position.X, r.Position.Z) or '?'"
CARD = (LP + "local g = p.PlayerGui.HUD:FindFirstChild('OfferCard') return g and g.Visible and (g.Body.Title.Text .. ' | ' .. g.Body.Line.Text) or 'hidden'")
# where things are, from WorldConfig: the own plot, its spot, ring and training camera, another plot's spot, the shop's
# teleport point, a park point on the spawn (no ring, no shop near) and each look's pad
INFO = LP + WC + """
local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0
if not WC.Plots[i] then return 'INFO {}' end
local j = i % #WC.Plots + 1
local s, o, cam = WC.TrainSpot(i).Position, WC.TrainSpot(j).Position, WC.TrainShot(i, 1)
local shop = WC.StationCFrame('WingShop') * Vector3.new(0, 3, -9)
local pads = {}
for k, st in TR.Stages do
	local a = WC.PlotCFrame(i) * Vector3.new(TR.Rig.X - st.Pad, WC.PLOT_TOP_Y, TR.Rig.Z - TR.PadFront)
	pads[k] = { a.X, a.Z }
end
local front = WC.PlotCFrame(i) * Vector3.new(TR.Rig.X - TR.Stages[1].Pad, WC.PLOT_TOP_Y, TR.Rig.Z - TR.PadFront - 2.2)
return 'INFO ' .. game:GetService('HttpService'):JSONEncode({ plot = i, other = j, spot = { s.X, s.Y, s.Z }, ring = TR.Ring, cam = { cam.X, cam.Y, cam.Z },
	ospot = { o.X, o.Z }, shop = { shop.X, shop.Z }, park = { WC.Hub.Spawn.X, WC.Hub.Spawn.Z }, pads = pads, front = { front.X, front.Z } })
"""
# the Upgrade prompts: the own plot's and the other plot's (Enabled), whether TrainRoot has one, and where the own one is
PROMPTS = """
local f = workspace.Plots
local function e(i) local m = f:FindFirstChild('Plot_' .. i) local x = m and m:FindFirstChild('TrainPrompt') local pr = x and x:FindFirstChild('Prompt') return tostring(pr and pr.Enabled) end
local own = f:FindFirstChild('Plot___I__') and f['Plot___I__']:FindFirstChild('TrainPrompt')
return e(__I__) .. ' ' .. e(__J__) .. ' ' .. tostring(f['Plot___I__'].TrainRoot:FindFirstChild('Prompt') ~= nil) .. ' ' .. (own and string.format('%.2f,%.2f', own.Position.X, own.Position.Z) or '?')
"""
# the own Workshop: the shown look(s), the pad's place, the prompt's place, and the TRAIN tile's parts when it shows
LOOK = LP + """
local rig = workspace.Plots['Plot___I__'].TrainRig
local shown = {}
for _, m in rig:GetChildren() do
	if m:IsA('Model') and m.Name ~= 'TrainPad' then
		local vis = 0
		for _, d in m:GetDescendants() do if d:IsA('BasePart') and d.Transparency < 1 then vis += 1 end end
		if vis > 0 then table.insert(shown, m.Name .. ':' .. vis) end
	end
end
local pad, pr = rig.TrainPad:GetPivot().Position, workspace.Plots['Plot___I__'].TrainPrompt.Position
table.sort(shown)
return 'LOOK ' .. game:GetService('HttpService'):JSONEncode({ ws = p:GetAttribute('Workshop'), tier = p:GetAttribute('EquippedWingTier'), shown = shown,
	pad = { pad.X, pad.Z }, prompt = { pr.X, pr.Z } })
"""
TILE = LP + """
local g = p.PlayerGui.HUD:FindFirstChild('OfferCard')
local all = {}
for _, vf in (if g then g:GetDescendants() else {}) do
	if vf:IsA('ViewportFrame') and vf.Visible then
		local names = {}
		for _, d in vf:GetDescendants() do if d:IsA('BasePart') then table.insert(names, d.Name) end end
		table.sort(names)
		table.insert(all, vf.Name .. '=' .. table.concat(names, ','))
	end
end
table.sort(all)
return 'TILE ' .. table.concat(all, ' ')
"""


def tile_is(look):
    """the TRAIN tile draws this look and its pad and nothing else, and so does the copy behind it that inks its outline
    (Kit.popOut); the wing offer's viewport is off"""
    parts = f"{look},{look}Glow,WorkshopPad"
    got = out(TILE)
    return got.endswith(f"TILE Station={parts} StationInk={parts}"), got[-160:]


# the BUY button of a wing's card in the Wings screen, as a path under PlayerGui
BUY_BUTTON = LP + "local c = p.PlayerGui.Screens:FindFirstChild('Wing3', true) local b = c and c:FindFirstChild('Action', true) return b and string.match(b:GetFullName(), 'PlayerGui%.(.*)') or '?'"
# what a real click or key press hit (pick_probe's listener)
LISTEN = LP + """local UIS = game:GetService('UserInputService')
local log = {}
_G.QAOfferListen = _G.QAOfferListen or UIS.InputBegan:Connect(function(i, processed)
  if i.UserInputType ~= Enum.UserInputType.MouseButton1 and i.KeyCode ~= Enum.KeyCode.E then return end
  local names = {}
  if i.UserInputType == Enum.UserInputType.MouseButton1 then
    for _, g in p.PlayerGui:GetGuiObjectsAtPosition(i.Position.X, i.Position.Y) do if g:IsA('GuiButton') then table.insert(names, g.Name) end end
  end
  table.insert(log, string.format('%s %d,%d processed=%s over=[%s]', tostring(i.KeyCode.Name), i.Position.X, i.Position.Y, tostring(processed), table.concat(names, ' ')))
  p:SetAttribute('QAOfferLog', table.concat(log, ' ;; '))
end)
return 'listening'"""
TRAIN_REPLY = ("local r = game:GetService('ReplicatedStorage').Remotes local got = 'none' local c = r.HubActionResult.OnClientEvent:Connect(function(a, ok) "
               "if a == 'Train' then got = tostring(ok) end end) r.HubAction:FireServer('Train', { On = true }) task.wait(1) c:Disconnect() return got")
# the Workshop window's UPGRADE button of a stat once the stat has __N__ levels and no film has played for 0.6 s (a buy's film
# starts a moment after its level, closes the window and opens it again), as a path under PlayerGui; and the levels
UPGRADE = LP + """
local k, t, path, since = ({ WingSize = 1, TopSpeed = 2, Glide = 3 }).__STAT__, os.clock(), '?', nil
local function levels() return string.split(tostring(p:GetAttribute('Workshop') or '0,0,0'), ',') end
while os.clock() - t < 12 do
	local c = p.PlayerGui.Screens:FindFirstChild('Card__STAT__', true)
	local b = c and c:FindFirstChild('Upgrade', true)
	if b and tonumber(levels()[k]) >= __N__ and p:GetAttribute('FilmName') == nil and p:GetAttribute('UIModalOpen') == true then
		since = since or os.clock()
		if os.clock() - since >= 0.6 then
			path = string.match(b:GetFullName(), 'PlayerGui%.(.*)')
			break
		end
	else
		since = nil
	end
	task.wait(0.05)
end
return 'UP ' .. table.concat(levels(), ',') .. ' ' .. path
"""
# a known save (ProfileManager's Studio seam TestOldSave, set in Edit before Play): past the intro, nothing affordable, tier 1
SAVE = {"WingPower": 0, "WingTier": 1, "EquippedWingTier": 1, "Stardust": 0, "TotalFlights": 12, "TutorialDone": True,
        "IntroDone": True, "FtueStep": 6}
fails = 0


def check(name, ok, got=""):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got, flush=True)


def out(src, ctx="Client"):
    return studio.run(src, ctx).strip()


def grab(tag, text):
    m = re.search(tag + r" (.*)$", text, re.S)
    return json.loads(m.group(1)) if m and m.group(1).startswith("{") else {}


def park(x, z, face=None):
    look = f"CFrame.lookAt(Vector3.new({x}, 6, {z}), Vector3.new({face[0]}, 6, {face[1]}))" if face else f"CFrame.new({x}, 6, {z})"
    out(SP + f"p.Character:PivotTo({look}) return 1", "Server")


def attr(name, value):
    out(LP + f"p:SetAttribute('{name}', {value}) return 1")


def flat(a, b):
    return ((a[0] - b[0]) ** 2 + (a[-1] - b[-1]) ** 2) ** 0.5


def at(text):
    return [float(v) for v in text.split(",")] if re.fullmatch(r"-?[\d.]+,-?[\d.]+", text) else [1e9, 1e9]


def scene_over(limit=60):
    """waits until no scene plays (a wing purchase has its film, which holds the player); the seconds it took"""
    t0 = time.time()
    while time.time() - t0 < limit and not out(LP + "return 'CINE ' .. tostring(p:GetAttribute('CineState') or '')").endswith("CINE"):
        time.sleep(0.5)
    return time.time() - t0


def click(path):
    """a real left click (user_mouse_input, as screens_sweep does) on a GuiButton; returns what it hit (QAOfferLog)"""
    name = out(LP + "return p.Name").splitlines()[-1]
    attr("QAOfferLog", "''")
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
        {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": f"game.Players.{name}.PlayerGui.{path}"}]})
    time.sleep(0.3)
    return out(LP + "return tostring(p:GetAttribute('QAOfferLog'))")


def buy_to(want):
    """real purchases, by real input: E at the pad opens the Workshop, then a click on a card's UPGRADE buys each level
    until the stats have `want`, its film four times as fast; returns (clicks, levels bought, the levels)"""
    attr("QAFilmSpeed", 4)
    park(*info["front"], face=info["pads"][0])
    time.sleep(1.2)
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "E"}]})
    time.sleep(2)
    name = out(LP + "return p.Name").splitlines()[-1]
    clicks, first, lv = 0, None, [0, 0, 0]
    for k, stat in enumerate(("WingSize", "TopSpeed", "Glide")):
        n = 0
        while True:
            m = re.search(r"UP ([\d,]+) (\S+)$", out(UPGRADE.replace("__STAT__", stat).replace("__N__", str(n))))
            lv = [int(v) for v in m.group(1).split(",")]
            first = first or list(lv)
            if lv[k] >= want[k] or lv[k] < n or m.group(2) == "?":  # there, or the last click bought nothing
                break
            studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": f"game.Players.{name}.PlayerGui.{m.group(2)}"}]})
            clicks, n = clicks + 1, lv[k] + 1
    attr("QAOpenScreen", "'Workshop'")  # closes it
    attr("QAOpenScreen", "''")
    attr("QAFilmSpeed", "nil")
    time.sleep(1.2)
    return clicks, sum(lv) - sum(first), lv


def look_of(info):
    return grab("LOOK", out(LOOK.replace("__I__", str(info["plot"]))))


def grow(info, stage, look):
    lk = look_of(info)
    pad = info["pads"][stage - 1]
    check(f"the own Workshop shows {look} only, the pad and the prompt beside it ({lk.get('ws')}, tier {lk.get('tier')})",
          lk.get("shown") == [f"{look}:2"] and flat(lk.get("pad", [1e9, 1e9]), pad) < 0.05 and flat(lk.get("prompt", [1e9, 1e9]), pad) < 0.05,
          json.dumps(lk))


# the trainee under the shown look for 4 s of flapping: the worn wings against its posts (every visible wing part's corners,
# edge middles and centre against each post's plinth, shaft and cap; negative = inside, and by which part) and how far a
# hand gets from the middle of the bar. Sizes as tools/art/hub_workshop.py LOOKS (w, t, h).
CLEAR = LP + WC + """
local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0
local L = ({ Workshop = { 6, 1, 7.2 }, WorkshopHalfway = { 7.4, 1.15, 9.2 }, WorkshopMaxed = { 9, 1.35, 11.6 } })['__LOOK__']
local w, t, h, bar = L[1], L[2], L[3], 0
for _, st in TR.Stages do if st.Look == '__LOOK__' then bar = st.Bar end end
local rig = WC.PlotCFrame(i) * CFrame.new(TR.Rig.X, WC.PLOT_TOP_Y, TR.Rig.Z)
local posts = { rig * CFrame.new(w / 2, 0, 0), rig * CFrame.new(-w / 2, 0, 0) }
local SHAPE = { { 0, 0.7, 0.95 * t }, { 0.7, h, 0.6 * t }, { h - 0.3, h + 0.3, 0.75 * t } } -- from, to, half width: plinth, post with its bolts, cap
local box, by, hands, n, t0 = math.huge, '', -1, 0, os.clock()
while os.clock() - t0 < 4 do
	local char = p.Character
	for _, side in { 'LeftHand', 'RightHand' } do
		local hand = char and char:FindFirstChild(side)
		local q = hand and rig:PointToObjectSpace(hand.Position)
		hands = math.max(hands, if q then math.sqrt((q.Y - bar) ^ 2 + q.Z ^ 2) else 99)
	end
	local wings = char and char:FindFirstChild('ConstellationWings')
	for _, d in (if wings then wings:GetDescendants() else {}) do
		if d:IsA('BasePart') and d.Transparency < 0.9 then
			n += 1
			for _, u in { -1, -0.5, 0, 0.5, 1 } do for _, v in { -1, 0, 1 } do for _, z in { -1, 0, 1 } do
				local wp = d.CFrame * (d.Size / 2 * Vector3.new(u, v, z))
				for _, post in posts do
					local q = post:PointToObjectSpace(wp)
					for _, s in SHAPE do
						local gap = math.max(math.abs(q.X) - s[3], math.abs(q.Z) - s[3], s[1] - q.Y, q.Y - s[2])
						if gap < box then
							box, by = gap, string.format('%s at %.1f, %.1f, %.1f', d.Name, q.X, q.Y, q.Z)
						end
					end
				end
			end end end
		end
	end
	task.wait(0.05)
end
return string.format('CLEAR box %.2f hands %.2f samples %d training %s by %s tier %s ws %s', box, hands, n, tostring(p:GetAttribute('Training')), by,
	tostring(p:GetAttribute('EquippedWingTier')), tostring(p:GetAttribute('Workshop')))
"""


def stage_shots(look, shots="shots" in sys.argv):
    """train at the own Workshop at this look (QATrain flaps): the wings must clear its posts and the hands stay on its bar;
    with "shots", captures of the training shot on PC 16:9 and phone 20:9 -> qa/offer/<device>_<look>.png"""
    park(SPOT[0], SPOT[2])  # the ring starts training (TrainingClient) and the camera takes its shot
    time.sleep(2.5)
    attr("QATrain", "'auto'")
    time.sleep(2)
    r = out(CLEAR.replace("__LOOK__", look))
    m = re.search(r"CLEAR box (-?[\d.]+) hands ([\d.]+) samples (\d+) training (\w+)", r)
    check(f"flapping at the {look} look, the wings stay clear of its posts", bool(m) and float(m.group(1)) > 0
          and int(m.group(3)) > 0 and m.group(4) == "true", r.splitlines()[-1][-120:] if r else "")
    check(f"flapping at the {look} look, both hands stay on the bar", bool(m) and float(m.group(2)) < 0.25, m.group(2) if m else "")
    if shots:
        for label, dev, w, h in ui_sweep.DEVICES:
            if label in ("pc_16x9", "phone_20x9"):
                ui_sweep.set_device(dev, w, h, "Client")
                time.sleep(2)
                os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_{look}.png")
                studio.call("screen_capture", {"capture_id": f"workshop_{label}_{look}", "datamodel_type": "Client"})
        out("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1")
    attr("QATrain", "nil")
    out(LP + "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('Train', { On = false }) return 1")
    park(*PARK)
    time.sleep(1.5)


if studio.playing():
    sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
try:
    out(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
    for _ in range(30):
        if out(LP + "return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    info = grab("INFO", out(INFO))
    if not info:
        raise SystemExit("no plot assigned")
    print("info", json.dumps(info), flush=True)
    I, J, SPOT, PARK = info["plot"], info["other"], info["spot"], info["park"]
    prompts = lambda: out(PROMPTS.replace("__I__", str(I)).replace("__J__", str(J)))  # noqa: E731
    out(LISTEN)
    park(*PARK)
    time.sleep(1)
    check("no offer while nothing is affordable", "hidden" in out(CARD), out(CARD)[-60:])
    out("game:GetService('ServerStorage'):SetAttribute('TestWing', '2:500:99999999') return 1", "Server")
    time.sleep(2.5)
    c = out(CARD)
    check("offer for the next wing", c.endswith("New Wings! | Thunderbolt Wings"), c[-80:])
    hit = click("HUD.OfferCard.Body.Teleport")
    time.sleep(2)
    check("a real click on TELEPORT lands at the shop", flat(at(out(LP + POS)), info["shop"]) < 3, f"{out(LP + POS)[-20:]} | {hit[-160:]}")
    s = out(LP + "local d = p.PlayerGui.Screens:FindFirstChild('Dim') return tostring(d and d.Visible)")
    check("Wings screen open", s.endswith("true"), s[-20:])
    attr("QAOpenScreen", "'Wings'")
    attr("QAOpenScreen", "''")
    time.sleep(2.2)
    check("no offer at the shop", "hidden" in out(CARD), out(CARD)[-60:])
    # two requests in one go: the second is inside the cooldown; a made-up station is refused
    r = out(LP + "local r = game:GetService('ReplicatedStorage').Remotes local got = {} local c = r.HubActionResult.OnClientEvent:Connect(function(a, ok, i) "
            "if a == 'TeleportTo' then table.insert(got, tostring(ok) .. ':' .. tostring(type(i) == 'table' and (i.Reason or i.Station) or i)) end end) "
            "r.HubAction:FireServer('TeleportTo', { Station = 'Train' }) r.HubAction:FireServer('TeleportTo', { Station = 'WingShop' }) r.HubAction:FireServer('TeleportTo', { Station = 'Moon' }) "
            "task.wait(1) c:Disconnect() return table.concat(got, ' ')")
    check("cooldown and bad station refused", r.count("true:") == 1 and r.count("false:") == 2, r[-120:])
    check("in the own training ring", flat(at(out(LP + POS)), SPOT) < info["ring"], out(LP + POS)[-20:])
    park(*PARK)
    time.sleep(2.2)
    attr("QAOffer", "'Train'")
    time.sleep(1)
    c = out(CARD)
    check("train offer", bool(re.search(r"Train Your Wings! \| \+[\d.]+ Power/s$", c)), c[-80:])
    check("the TRAIN tile shows the own Workshop's first look and its pad, no hidden look", *tile_is("Workshop"))
    hit = click("HUD.OfferCard.Body.Teleport")
    attr("QAOffer", "nil")
    time.sleep(2)
    t = out(LP + "return tostring(p:GetAttribute('Training'))")
    check("a real click on the TRAIN card's TELEPORT starts training in the own ring", t.endswith("true") and flat(at(out(LP + POS)), SPOT) < info["ring"],
          f"{t[-8:]} at {out(LP + POS)[-20:]} | {hit[-160:]}")
    pr = prompts()
    check("own pad prompt off while training, plot 2's off, no Train prompt", " ".join(pr.split()[-4:-1]) == "false false false", pr[-60:])
    # auto-stop out on the spawn, then the own prompt comes back over the pad
    park(*PARK)
    time.sleep(2.5)
    t = out(LP + "return tostring(p:GetAttribute('Training'))")
    check("training stops away from the ring", t.endswith("false"), t[-20:])
    pr = prompts()
    check("own pad prompt on over the first look's pad, the other plot's off", " ".join(pr.split()[-4:-1]) == "true false false"
          and flat(at(pr.split()[-1]), info["pads"][0]) < 0.05, pr[-60:])
    for label, x, z in (("away from every ring", *PARK), ("in another plot's ring", *info["ospot"])):
        park(x, z)
        time.sleep(0.5)
        r = out(LP + TRAIN_REPLY)
        check("train refused " + label, r.endswith("false"), r[-60:])
    # the ring path: walk into the own ring (the refusals above left it armed); the camera's place is the check
    # (CameraType reads Custom from this probe's VM even while the shot holds)
    park(SPOT[0], SPOT[2])
    time.sleep(2)
    t = out(LP + f"return tostring(p:GetAttribute('Training')) .. ' ' .. string.format('%.1f', (workspace.CurrentCamera.CFrame.Position - Vector3.new({info['cam'][0]}, {info['cam'][1]}, {info['cam'][2]})).Magnitude)")
    check("stepping into the ring starts training, camera on its shot", t.startswith("true") and float(t.split()[-1]) < 1.5, t[-30:])
    out(LP + "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('Train', { On = false }) return 1")
    time.sleep(1)
    # E at the pad: a real key press, 2.2 studs in front of the pad, facing it
    park(*info["front"], face=info["pads"][0])
    time.sleep(1.2)
    attr("QAOfferLog", "''")
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "E"}]})
    time.sleep(2)
    w = out(LP + "return tostring(p:GetAttribute('UIModalOpen')) .. ' ' .. tostring(p.PlayerGui:FindFirstChild('CardWingSize', true) ~= nil)")
    check("a real E at the pad opens the Workshop", w.endswith("true true"), w[-20:] + " | " + out(LP + "return tostring(p:GetAttribute('QAOfferLog'))")[-80:])
    attr("QAOpenScreen", "'Workshop'")
    attr("QAOpenScreen", "''")
    time.sleep(1.5)
    park(*PARK)
    attr("QAOpenScreen", "'Wings'")
    time.sleep(1.5)
    hit = click(out(BUY_BUTTON).splitlines()[-1])
    time.sleep(2.2)
    b = out(LP + POS.replace("return r and", "return tostring(p:GetAttribute('WingTier')) .. ' at ' .. (r and") + ")")
    check("a real click on BUY away from the shop teleports and buys", b.split(" at ")[0].endswith("3") and flat(at(b.split(" at ")[-1]), info["shop"]) < 3, f"{b[-40:]} | {hit[-120:]}")
    attr("QAOpenScreen", "''")
    print(f"the new wings' film over after {scene_over():.1f} s", flush=True)
    time.sleep(1)
    stage_shots("Workshop")  # the first look with a beginner's wings (tier 3)
    # the Workshop grows with real upgrades: tier 12 (cap 12) and Wing Power from the seam, then clicks on UPGRADE
    out("game:GetService('ServerStorage'):SetAttribute('TestWing', '12:400000000') return 1", "Server")
    time.sleep(3)
    grow(info, 1, "Workshop")
    clicks, got, lv = buy_to((12, 5, 0))  # Wing Size first: every look gets the largest wings it can have
    check("17 real clicks on UPGRADE buy 17 levels", clicks == got == 17, f"{clicks} clicks, {got} levels: {lv}")
    grow(info, 1, "Workshop")
    stage_shots("Workshop", shots=False)
    clicks, got, lv = buy_to((12, 6, 0))
    check("the 18th level is a real click too", clicks == got == 1, f"{clicks} clicks, {got} levels: {lv}")
    grow(info, 2, "WorkshopHalfway")
    stage_shots("WorkshopHalfway")
    clicks, got, lv = buy_to((12, 12, 12))
    check("18 real clicks on UPGRADE buy the last 18 levels", clicks == got == 18, f"{clicks} clicks, {got} levels: {lv}")
    grow(info, 3, "WorkshopMaxed")
    stage_shots("WorkshopMaxed")
    attr("QAOffer", "nil")
    attr("QAOffer", "'Train'")
    time.sleep(1)
    check("the TRAIN tile follows: Maxed and its pad", *tile_is("WorkshopMaxed"))
    attr("QAOffer", "nil")
    if "shots" in sys.argv:
        park(*PARK)
        time.sleep(1)
        for label, dev, w, h in ui_sweep.DEVICES:
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            for name, setup in (("wing", "'Wing'"), ("train", "'Train'")):
                attr("QAOffer", "nil")
                attr("QAOffer", setup)
                time.sleep(1.2)
                os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_{name}.png")
                studio.call("screen_capture", {"capture_id": f"offer_{label}_{name}"})
            attr("QAOffer", "nil")
            attr("QAOpenScreen", "'Wings'")
            time.sleep(1.2)
            os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_wings.png")
            studio.call("screen_capture", {"capture_id": f"offer_{label}_wings"})
            attr("QAOpenScreen", "''")
            time.sleep(0.5)
    con = studio.call("get_console_output", {})
    errs = [x for x in con.splitlines() if re.search(r"rror|attempt to|Stack Begin", x) and "TeamCreate" not in x and "DataStore" not in x]
    check("no script errors in the console", not errs, " || ".join(errs[:4])[:400])
finally:
    out("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1")
    out("local S = game:GetService('ServerStorage') S:SetAttribute('TestWing', nil) S:SetAttribute('TestOldSave', nil) return 1", "Edit")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
print("OFFER PROBE fails =", fails)
sys.exit(1 if fails else 0)
