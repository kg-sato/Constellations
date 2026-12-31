"""Play captures and checks of the Sky Tree (the upgrade hut beside the Wing Shop, src/client/UI/SkyTreeScreen.luau):
a skill tree that stands in the window as a tree: every level bought fills the leaves round it. Starts and stops Play itself
(refuses if Studio is already playing or qa/.play_lock is held, and holds the lock while it plays; --wait polls every 20 s
until both are free). Play starts on a known save (ServerStorage TestOldSave): past the intro, with money. Parts, all of
them or the named:
  pc     16:9: the window opened by the hut's own prompt (the arrival film plays first) with one level owned, then with
         seven; with Studio's own mouse (user_mouse_input) a node hovered (its small card, its lift, the bough lit gold from
         the heart), the wheel zooming about the cursor (how far the canvas point under it moves, px), a drag let go (the
         fling) and one past the edge (the rubber band), zoom in to the top and the fit button (every node and medallion
         inside the view); 300 frames of pan and zoom (fps); the tree of a player with no money, and how wide the money pill
         stands round "$5", "$1.23K" and "$954M"
  open   16:9: the window opened six times: its longest frame, the time in frames over 25 ms and when those came (s after the call)
  clicks 16:9, Studio's own mouse, films off: how many BuyLevel reach the server and how many levels the tree shows after one
         click on the next level, on its price and on BUY, two quick ones, three in a row (one buy is shown for 0.9 s: the rest
         buy nothing), three with time between them, three on another upgrade, a drag, the wheel, and with no money
  taps   the same with taps on the 20:9 phone
  path   the open window steps through all 49 levels (QASkyTreeTest: nothing is bought), on 16:9 and on the 20:9 phone: one
         price on the tree, the next level whole in the view, at least 44 px and clear of the medallions, "Then" in the order
         the upgrades really come; then twelve real buys: the card and the pen's sign say the same at each
  sign   the pen's sign from close by, and the offer card, on 16:9 and on the phone
  looks  16:9, its own Play from no levels at all: the tree with 0, 7, 14 .. 49 levels bought (QASkyTreeTest)
         (tools/tree_film.py can run the parts from here on after its films, in the same Play)
  buy    16:9, that Play: the one-level upgrade's crown (Bigger Pen), and a buy, filmed (buy_raw.mp4): one real click on the
         next level, then one on BUY; then the window's opening, filmed (open_raw.mp4)
  phone  20:9, after those buys: the tree as it opens (whole, the card beside it), the view's button close by and back (the
         QAPress seam: the emulator's clicks miss), a tap on the bare tree (it leads and buys nothing), a buy while it is shown
         and after
  calm   16:9 with Reduced Motion on: the tree as it opens and a buy
UIValidate and the UI probe run on the open tree in each state, the HUD toasts are counted round the PC buy (a Sky Tree
buy shows none), and the session's script errors are listed.
Remade 2026-12-31 with the tree's clearer look (qa/detail/ideas/IDEAS.md).
    python tools/sky_tree_shots.py [part ...] [--wait]   (writes qa/sky_tree/*.png and report.json)"""
import json, os, pathlib, queue, re, shutil, subprocess, sys, threading, time, traceback
os.environ.setdefault("STUDIO_KEEP", "1")  # one open session: 0.1 s a call instead of 0.5 s
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402


class Lane:
    """Runs studio.py's calls on one thread (its open session) with a time limit: an execute_luau call has hung for
    minutes (a device switch, Play changing hands between workers). One that runs out returns "timeout" and its thread,
    with that session, is left behind for a new one."""

    def __init__(self):
        self.asks, self.answers = queue.Queue(), queue.Queue()
        threading.Thread(target=self.work, args=(self.asks, self.answers), daemon=True).start()

    @staticmethod
    def work(asks, answers):
        while True:
            fn, a = asks.get()
            try:
                answers.put(fn(*a))
            except BaseException as e:  # (studio.call exits the process when Studio is already in Play)
                answers.put(e)

    def do(self, fn, *a):
        if threading.current_thread() is not threading.main_thread():
            return fn(*a)  # studio.call asks studio.run itself
        self.asks.put((fn, a))
        try:
            out = self.answers.get(timeout=90)
        except queue.Empty:
            self.__init__()
            return "timeout"
        if isinstance(out, BaseException):
            raise out
        return out


LANE, _run, _call = Lane(), studio.run, studio.call
studio.run = lambda code, dm="Edit": LANE.do(_run, code, dm)  # studio.playing() and ui_sweep.set_device go through it too
studio.call = lambda tool, args: LANE.do(_call, tool, args)

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "sky_tree"
REPORT = OUT / "report.json"
LOCK = ROOT / "qa" / ".play_lock"
LP = "local p = game:GetService('Players').LocalPlayer "
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
PARTS = ("pc", "open", "clicks", "taps", "path", "sign", "looks", "buy", "phone", "calm")
# the save Play starts on (ProfileManager's Studio seam)
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 20_100, "TotalFlights": 12, "TutorialDone": True,
        "IntroDone": True, "FtueStep": 6, "Levels": {"Training": 1}}
# levels bought straight through the remote (the server spaces them) until the tree owns that many
UPTO = """local r = require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction')
local tree = game:GetService('Players').LocalPlayer.PlayerGui.Screens:FindFirstChild('Tree', true)
local function all() return tree:GetAttribute('Bought') or 0 end
local t0 = os.clock()
while all() < %d and os.clock() - t0 < 60 do
	local key = string.match(tree:GetAttribute('Next') or '', '^(%%a+):')
	if not key then break end
	local was, t1 = all(), os.clock()
	r:FireServer('BuyLevel', { Key = key })
	while all() == was and os.clock() - t1 < 3 do task.wait() end
	task.wait(0.4)
end
return 'LEVELS ' .. all()"""
# the player at the hut's prompt, off the line to the trunk (the server checks the distance of a prompt's use)
TO_HUT = LP + """local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local cf = WC.StationCFrame('SkyTree')
p.Character:PivotTo(CFrame.lookAt((cf * CFrame.new(6, 3.4, -6)).Position, (cf * CFrame.new(0, 3.4, 4)).Position))
task.wait(1.2)
return 'ok'"""
# Reduced Motion through the game's own setting
REDUCED = "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = %s }) task.wait(1.5) return 1"
CAM_FREE = ("game:GetService('RunService'):UnbindFromRenderStep('QASkyTreeShot') "
            "workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1")
# the hut's prompt, pressed the way the game's own prompt UI does (HoldDuration 0)
PROMPT = """local island = workspace:FindFirstChild('HubIsland')
for _, d in (island and island:GetDescendants() or {}) do
	if d:IsA('ProximityPrompt') and d:GetAttribute('Station') == 'SkyTree' then
		d:InputHoldBegin() task.wait(0.1) d:InputHoldEnd()
		return 'pressed'
	end
end
return 'no prompt'"""
TREE_OPEN = LP + "local g = p.PlayerGui:FindFirstChild('Screens') return tostring(g ~= nil and g:FindFirstChild('Tree', true) ~= nil)"
VALIDATE = LP + """local V = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)
local out = {}
for _, n in { 'Screens', 'HUD' } do
  local g = p.PlayerGui:FindFirstChild(n)
  if g then local bad = V(g) table.insert(out, n .. ' ' .. #bad .. (bad[1] and (' first: ' .. bad[1]) or '')) end
end
return 'VALIDATE ' .. table.concat(out, ' | ')"""
# what the tree shows (this runs in its own Lua state: the client's modules are not shared, its GUI is): the levels drawn by
# state, what each medallion says, the next level and its price, the leaves, the layout, the view and the card's words
STATE = LP + """local out = { 'money ' .. tostring(p:GetAttribute('Stardust')), 'pens ' .. tostring(p:GetAttribute('MaxPedestals')) }
local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local canvas = tree and tree:FindFirstChild('Canvas')
if canvas then
	local prices = {}
	for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
		local states = {}
		for _, c in canvas:GetChildren() do
			if string.match(c.Name, '^' .. k .. 'Node%d+$') then
				local st = tostring(c:GetAttribute('State'))
				states[st] = (states[st] or 0) + 1
			end
		end
		local b = canvas:FindFirstChild('Price' .. k)
		if b and b.Visible then table.insert(prices, k .. ' ' .. b.Label.Text) end
		local list = {}
		for st, n in states do table.insert(list, st .. ' ' .. n) end
		table.sort(list)
		table.insert(out, k .. ' says ' .. canvas['Head' .. k].Chip.Have.Text .. ' (' .. table.concat(list, ', ') .. ')')
	end
	table.insert(out, 'prices ' .. #prices .. ': ' .. table.concat(prices, ', '))
	for _, n in { 'Next', 'Then', 'Bought', 'Held' } do table.insert(out, n .. ' ' .. tostring(tree:GetAttribute(n))) end
	local leaves, wide = 0, 0
	for _, f in canvas.Wood:GetChildren() do
		if f.Visible and string.find(f.Name, 'Leaves') then leaves += 1 wide += f.AbsoluteSize.X end
	end
	table.insert(out, leaves .. ' heaps of leaves, ' .. math.floor(wide / math.max(leaves, 1)) .. ' px wide on average')
	table.insert(out, 'layout ' .. tostring(tree:GetAttribute('Layout')))
	table.insert(out, string.format('view %s, panel drawn %dx%d px', tostring(tree:GetAttribute('View')), math.floor(tree.AbsoluteSize.X), math.floor(tree.AbsoluteSize.Y)))
	for _, n in { 'LadderName', 'Now', 'After', 'Line', 'Buy', 'Total' } do
		local t = g:FindFirstChild(n, true)
		t = t and (t:IsA('TextLabel') and t or t:FindFirstChild('Label'))
		if t then table.insert(out, n .. ' ' .. t.Text) end
	end
end
return table.concat(out, ' | ')"""
# the next level's tile, its price and the medallions with their plates: any two that overlap on the screen; and how much of the tile
# and its price lies in the view
NEXT = """local function look(tree)
	local canvas = tree.Canvas
	local a, s = tree.AbsolutePosition, tree.AbsoluteSize
	local mine, others, hits, prices = {}, {}, {}, 0
	for _, c in canvas:GetChildren() do
		if c:IsA('GuiObject') and c.Visible then
			if string.match(c.Name, '^Price%a+$') and c.Name ~= 'PriceHit' then prices += 1 table.insert(mine, { c.Name, c.AbsolutePosition, c.AbsoluteSize })
			elseif c.Name == 'Next' then table.insert(mine, { 'Next', c.Body.Ring.AbsolutePosition, c.Body.Ring.AbsoluteSize })
			elseif string.match(c.Name, '^Plate') or string.match(c.Name, '^Head%u') or c.Name == 'Hub' then
				local k = if c.Name == 'Hub' then 0.12 else 0
				table.insert(others, { c.Name, c.AbsolutePosition + c.AbsoluteSize * k, c.AbsoluteSize * (1 - 2 * k) })
			end
		end
	end
	local least = 9999
	for i, m in mine do
		if m[2].X < a.X - 1 or m[2].Y < a.Y - 1 or m[2].X + m[3].X > a.X + s.X + 1 or m[2].Y + m[3].Y > a.Y + s.Y + 1 then table.insert(hits, m[1] .. ' out of view') end
		if m[1] == 'Next' then least = math.min(m[3].X, m[3].Y) end
		for j, o in others do
			if m[2].X + 1 < o[2].X + o[3].X and o[2].X + 1 < m[2].X + m[3].X and m[2].Y + 1 < o[2].Y + o[3].Y and o[2].Y + 1 < m[2].Y + m[3].Y then table.insert(hits, m[1] .. '/' .. o[1]) end
		end
	end
	return prices, least, hits
end
"""
OVERLAP = LP + NEXT + """local prices, least, hits = look(p.PlayerGui.Screens:FindFirstChild('Tree', true))
return string.format('TAG_OVERLAP %d, prices %d, tile %d px %s', #hits, prices, least, table.concat(hits, ','))"""
TOASTS = LP + """local n = 0
local g = p.PlayerGui:FindFirstChild('Toasts')
for _, c in (g and g:GetDescendants() or {}) do if c.Name == 'Toast' and c:IsA('GuiObject') and c.Visible then n += 1 end end
return 'TOASTS ' .. n"""
FRAMES = """local t, worst, n = 0, 0, 0
while n < 150 do local dt = game:GetService('RunService').RenderStepped:Wait() t += dt worst = math.max(worst, dt) n += 1 end
return string.format('%d frames, %.1f fps mean, %.1f fps worst', n, n / t, 1 / worst)"""
OPENING = LP + """local out = {}
for i = 1, 6 do
	p:SetAttribute('QAOpenScreen', '') task.wait(1.2)
	local t0, worst, slow, n, long = os.clock(), 0, 0, 0, {}
	p:SetAttribute('QAOpenScreen', 'SkyTree')
	while os.clock() - t0 < 1.5 do
		local dt = game:GetService('RunService').RenderStepped:Wait() * 1000
		worst, n = math.max(worst, dt), n + 1
		if dt > 25 then slow += dt table.insert(long, string.format('%d@%.2f', dt, os.clock() - t0)) end
	end
	table.insert(out, string.format('%d/%d/%d (%s)', worst, slow, n, table.concat(long, ' ')))
end
p:SetAttribute('QAOpenScreen', '')
return 'worst ms / ms in frames over 25 / frames: ' .. table.concat(out, '  ')"""
FILMLOG = LP + "return tostring(p:GetAttribute('FilmLog'))"
OFFER_GONE = LP + """local function up()
	for _, d in p.PlayerGui:GetDescendants() do
		if d.Name == 'OfferCard' and d:IsA('GuiObject') then
			local a, shown = d, true
			while a and a ~= p.PlayerGui do
				if (a:IsA('GuiObject') and not a.Visible) or (a:IsA('ScreenGui') and not a.Enabled) then shown = false break end
				a = a.Parent
			end
			if shown then return true end
		end
	end
	return false
end
local t0 = os.clock()
while up() and os.clock() - t0 < 10 do task.wait(0.25) end
return string.format('offer card %s after %.1f s', if up() then 'still up' else 'gone', os.clock() - t0)"""


def attr(name, value):
    """Set a LocalPlayer attribute and read it back (a dropped MCP call once left QACineFresh on)."""
    v = f"'{value}'" if isinstance(value, str) else ("true" if value is True else "false" if value is False else str(value))
    got = None
    for _ in range(4):
        got = last(LP + f"p:SetAttribute('{name}', {v}) return tostring(p:GetAttribute('{name}'))")
        if got == (value if isinstance(value, str) else v):
            return
        time.sleep(0.5)
    raise SystemExit(f"could not set {name} to {v} (last read {got!r})")


def last(code, dm="Client"):
    lines = studio.run(code, dm).strip().splitlines()
    return lines[-1] if lines else ""


SHOT_SECS = {}


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    t0 = time.time()
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})
    SHOT_SECS[name] = round(time.time() - t0, 2)


def probe():
    pr = studio.run(ui_sweep.PROBE, "Client")
    full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-200:]}
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast", "overlaps", "smallTargets", "smallText", "validateSample")}}


# v3b: how far a node sits from the middle of the tree's viewport (px): a far node glided to must be centred
CENTRED = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local n = tree and tree:FindFirstChild('%s', true)
if not n then return 'centred ?' end
local d = (n.AbsolutePosition + n.AbsoluteSize / 2) - (tree.AbsolutePosition + tree.AbsoluteSize / 2)
return string.format('%%s %%d,%%d px off the middle', n.Name, math.floor(d.X + 0.5), math.floor(d.Y + 0.5))"""


def press(wait):
    attr("QASkyTreeBuy", "")
    attr("QASkyTreeBuy", "now")
    time.sleep(wait)


def wait_tree(tries=40):
    for _ in range(tries):
        if last(TREE_OPEN).endswith("true"):
            return True
        time.sleep(0.25)
    return False


def checks(rep, label):
    rep[f"{label} validate"] = last(VALIDATE)
    rep[f"{label} probe"] = probe()
    rep[f"{label} tags"] = last(OVERLAP)
    p = rep[f"{label} probe"]  # printed: the counts and what lies in this window; the report has all of it
    mine = [s for k, v in p.items() if isinstance(v, list) for s in v if ".Screens." in str(s)] if isinstance(p, dict) else [p]
    print(label, rep[f"{label} validate"], rep[f"{label} tags"], json.dumps(p.get("counts") if isinstance(p, dict) else None), mine, flush=True)


def take_lock(wait):
    while True:
        if not studio.playing():
            try:
                LOCK.mkdir()
                if not studio.playing():
                    return
                LOCK.rmdir()  # someone pressed Play between the two checks
            except FileExistsError:
                pass
        if not wait:
            sys.exit("Studio is in Play or qa/.play_lock is held by another worker: try again later (or pass --wait)")
        time.sleep(20)


# v4: every node and tile drawn whole inside the tree's viewport (what the fit button promises)
FITALL = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local canvas = tree and tree:FindFirstChild('Canvas')
if not canvas then return 'FIT ?' end
local a, s = tree.AbsolutePosition, tree.AbsoluteSize
local n, ok, out = 0, 0, {}
for _, c in canvas:GetChildren() do
	if c:IsA('GuiObject') and c:GetAttribute('State') ~= 'next' and (string.match(c.Name, '^%w+Node%d+$') or string.match(c.Name, '^Head%w+$')) then
		n += 1
		local p0, p1 = c.AbsolutePosition, c.AbsolutePosition + c.AbsoluteSize
		if c.Visible and p0.X >= a.X - 1 and p0.Y >= a.Y - 1 and p1.X <= a.X + s.X + 1 and p1.Y <= a.Y + s.Y + 1 then ok += 1 else table.insert(out, c.Name) end
	end
end
return string.format('FIT %d of %d nodes and tiles inside the view%s | view %s', ok, n, if #out > 0 then ' (out: ' .. table.concat(out, ',', 1, math.min(#out, 6)) .. ')' else '', tostring(tree:GetAttribute('View')))"""
# v4: GUI px (the space the tree is drawn in) of a share of the tree's viewport; the share of the canvas under a GUI
# point; and after a wheel zoom, how far that canvas point is drawn from it
SPOT = LP + """local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local pt = tree.AbsolutePosition + tree.AbsoluteSize * Vector2.new(%s, %s)
return string.format('SPOT %%.2f %%.2f', pt.X, pt.Y)"""
FRAC = LP + """local c = p.PlayerGui.Screens:FindFirstChild('Tree', true).Canvas
local f = (Vector2.new(%s, %s) - c.AbsolutePosition) / c.AbsoluteSize
return string.format('FRAC %%.7f %%.7f', f.X, f.Y)"""
ANCHOR = LP + """local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local c = tree.Canvas
local q = c.AbsolutePosition + c.AbsoluteSize * Vector2.new(%s, %s)
return string.format('ANCHOR %%.2f px | %%s | %%s', (q - Vector2.new(%s, %s)).Magnitude, tostring(tree:GetAttribute('Anchor')), tostring(tree:GetAttribute('View')))"""
# v4: where the client's mouse is: its last mouse-move event's Position (what the tree's input code reads), the mouse's
# screen location and the GUI inset (the first call hooks the events)
MOUSE = LP + """local uis = game:GetService('UserInputService')
if not p:GetAttribute('QAMouseHook') then
	p:SetAttribute('QAMouseHook', true)
	uis.InputChanged:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseMovement then p:SetAttribute('QAMouseAt', Vector2.new(i.Position.X, i.Position.Y)) end
	end)
end
local e = p:GetAttribute('QAMouseAt') or Vector2.new(-1, -1)
local m = uis:GetMouseLocation()
return string.format('MOUSE %.2f %.2f %.2f %.2f %.2f', e.X, e.Y, m.X, m.Y, game:GetService('GuiService'):GetGuiInset().Y)"""
# v4: the node to hover: the highest level drawn in the middle 60 % of the viewport (its path from the heart is the longest)
HOVER_PICK = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g:FindFirstChild('Tree', true)
local a, s = tree.AbsolutePosition, tree.AbsoluteSize
local best, bl, at = nil, -1, nil
for _, c in tree.Canvas:GetChildren() do
	local key, lvl = string.match(c.Name, '^(%a+)Node(%d+)$')
	if key and c.Visible then
		local m = c.AbsolutePosition + c.AbsoluteSize / 2
		local u = (m - a) / s
		if u.X > 0.2 and u.X < 0.8 and u.Y > 0.2 and u.Y < 0.8 and tonumber(lvl) > bl then best, bl, at = c.Name, tonumber(lvl), m end
	end
end
if not best then return 'PICK none' end
return string.format('PICK %s %.1f %.1f', best, at.X, at.Y)"""
HOVER = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g:FindFirstChild('Tree', true)
local tip = tree:FindFirstChild('Tip', true)
local node = tree.Canvas:FindFirstChild('%s')
local t = {}
for _, n in { 'TipName', 'TipCost', 'TipValue' } do local l = tip and tip:FindFirstChild(n) if l then table.insert(t, l.Text) end end
local lit = 0
for _, f in tree.Canvas.Boughs:GetChildren() do
	if f.Name == 'Path' and f.Visible then lit += 1 end
end
return string.format('HOVER tip %%s [%%s] | lifted %%s | %%d gold lights along the bough', tostring(tip and tip.Visible), table.concat(t, ' / '),
	tostring(node and node.Body.Position.Y.Scale < 0.5), lit)"""
# v4: the view, sampled every frame for a few seconds in the client (a drag's fling and rubber band, read afterwards)
RECORD = LP + """local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
p:SetAttribute('QAViewTrace', 'recording')
task.spawn(function()
	local t0, out, last = os.clock(), {}, nil
	while os.clock() - t0 < %s and tree.Parent do
		local v = tree:GetAttribute('View')
		if v ~= last then table.insert(out, string.format('%%.2f %%s', os.clock() - t0, v)) last = v end
		task.wait()
	end
	p:SetAttribute('QAViewTrace', table.concat(out, ';'))
end)
return 'rec'"""
# v4: a button of the window by name: its full path (user_mouse_input) and its path under PlayerGui (the QAPress seam)
BUTTON = LP + """local b = p.PlayerGui.Screens:FindFirstChild('%s', true)
if not b then return 'BTN none' end
return 'BTN ' .. b:GetFullName() .. ' ' .. string.sub(b:GetFullName(), #p.PlayerGui:GetFullName() + 2) .. ' ' .. tostring(b.Interactable) .. ' ' .. string.format('%%dx%%d', math.floor(b.AbsoluteSize.X), math.floor(b.AbsoluteSize.Y))"""


def mouse(acts):
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": acts})


def tree_attr(name):
    return last(LP + f"local t = p.PlayerGui.Screens:FindFirstChild('Tree', true) return tostring(t and t:GetAttribute('{name}'))")


def button(name):
    r = last(BUTTON % name).split()
    return (r[1], r[2], r[3], r[4]) if len(r) == 5 else None


def qa_press(rel):
    attr("QAPress", "")
    attr("QAPress", rel)


OFFSET = [0.0, 0.0]  # Studio's mouse px minus the client's GUI px, as mouse_to last found it
AT = [0.0, 0.0]  # Studio's mouse px of mouse_to's last move (each user_mouse_input call starts from its own spot)


def mouse_to(gx, gy):
    """Put Studio's mouse where the client's own mouse events report GUI px (gx, gy). user_mouse_input's px are not
    certainly the GUI's (the inset, the emulator's view), so it moves, reads where the client saw it and corrects
    (offset and scale). Returns the client's last MOUSE reading."""
    x, y, sx, sy, prev, r = gx + OFFSET[0], gy + OFFSET[1], 1.0, 1.0, None, None
    for _ in range(4):
        AT[0], AT[1] = round(x, 2), round(y, 2)
        mouse([{"action": "moveTo", "x": AT[0], "y": AT[1]}, {"action": "wait", "wait_time_ms": 150}])
        r = last(MOUSE).split()
        if len(r) < 6:
            return None
        ex, ey = float(r[1]), float(r[2])
        OFFSET[0], OFFSET[1] = x - ex, y - ey
        if abs(ex - gx) <= 0.5 and abs(ey - gy) <= 0.5:
            break
        if prev:
            if abs(x - prev[0]) > 2 and abs(ex - prev[2]) > 0.5:
                sx = (ex - prev[2]) / (x - prev[0])
            if abs(y - prev[1]) > 2 and abs(ey - prev[3]) > 0.5:
                sy = (ey - prev[3]) / (y - prev[1])
        prev = (x, y, ex, ey)
        x, y = x + (gx - ex) / sx, y + (gy - ey) / sy
    return r


def wheel_anchor(rep, fx, fy, acts, label):
    """Real mouse wheel over a share of the viewport: how far the canvas point under the cursor ends from the cursor
    (both read in the client: its own mouse position before and after, and the canvas as drawn)."""
    sp = last(SPOT % (fx, fy)).split()
    r = mouse_to(float(sp[1]), float(sp[2]))
    ex, ey = float(r[1]), float(r[2])
    f = last(FRAC % (ex, ey)).split()
    mouse([{"action": "moveTo", "x": AT[0], "y": AT[1]}] + acts + [{"action": "wait", "wait_time_ms": 1200}])
    r2 = last(MOUSE).split()
    rep[label] = last(ANCHOR % (f[1], f[2], r2[1], r2[2])) + f" | cursor {ex:.1f},{ey:.1f} then {float(r2[1]):.1f},{float(r2[2]):.1f}"
    print(label, rep[label], flush=True)


def trace_of():
    """The client's view samples (RECORD) as (seconds, x, y, zoom)."""
    out = []
    for e in last(LP + "return tostring(p:GetAttribute('QAViewTrace'))").split(";"):
        m = re.match(r"\s*([\d.]+) (-?\d+),(-?\d+) zoom ([\d.]+)", e)
        if m:
            out.append((float(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4))))
    return out


def drag(gx, gy, dx, steps, hold_ms):
    """A press at GUI (gx, gy), steps moves of dx px, a hold, the release; the client samples the view meanwhile."""
    last(RECORD % 5)
    x, y = gx + OFFSET[0], gy + OFFSET[1]
    acts = [{"action": "moveTo", "x": x, "y": y}, {"action": "mouseButtonDown", "mouse_button": "left"}]
    acts += [{"action": "moveTo", "x": x + dx * k, "y": y} for k in range(1, steps + 1)]
    if hold_ms:
        acts.append({"action": "wait", "wait_time_ms": hold_ms})
    acts += [{"action": "mouseButtonUp", "mouse_button": "left"}]
    mouse(acts)
    time.sleep(5.2)
    return trace_of()


def seed(save):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save)) if save else 'nil'}) return 1", "Edit")


def play(save):
    """Start Play on a save and wait until the player stands in the hub."""
    seed(save)
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    except SystemExit:  # someone pressed Play meanwhile: their session is left alone
        seed(None)
        raise
    for _ in range(45):
        if last(LP + "return tostring(p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub')").endswith("true"):
            break
        time.sleep(1)
    time.sleep(2)


def stop(rep, label):
    """The session's script errors, then Play off and the test save out of the place."""
    try:
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep[label] = errs[:20]
        print(label, len(errs), *errs[:12], sep="\n  ", flush=True)
        studio.run(CAM_FREE, "Client")
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        seed(None)


def upto(n):
    """Levels bought through the remote until the open tree owns n."""
    got = last(UPTO % n)
    time.sleep(1.2)
    for _ in range(24):  # the HUD's toasts of these buys (the tree's own buys show none) are off the next picture
        if last(TOASTS) == "TOASTS 0":
            break
        time.sleep(0.5)
    return got


def cash(n):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{SAVE['WingTier']}:{SAVE['WingPower']}:{n}') return 1", "Server")
    time.sleep(0.6)


def tree_open(dev, wait=3.2):
    """The tree's window on a device, opened again from new; wait lets its opening play out."""
    ui_sweep.set_device(dev, 0, 0, "Client")
    attr("QAOpenScreen", "")
    time.sleep(0.8)
    attr("QAOpenScreen", "SkyTree")
    wait_tree(20)
    time.sleep(wait)


def say(rep, key, text):
    rep[key] = text
    print(key, text, flush=True)


def wake():
    """A background Studio draws slower."""
    subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)


# what the sculpted letters (shared/UI/Sculpt) have cost so far: ms, and how many times a label was laid out
LETTERS = LP + "local s = p.PlayerGui:FindFirstChild('SculptSheets') return string.format('%.1f %d', s and s:GetAttribute('Ms') or 0, s and s:GetAttribute('Words') or 0)"


def bench(rep, key):
    """300 frames of pan and zoom, and what the letters cost of them."""
    wake()
    was = [float(x) for x in last(LETTERS).split()]
    attr("QASkyTreeBench", f"run{int(time.time())}")
    for _ in range(10):
        time.sleep(1.5)
        if tree_attr("Bench") != "nil":
            break
    now = [float(x) for x in last(LETTERS).split()]
    say(rep, key, f"{tree_attr('Bench')} | the letters: {now[1] - was[1]:.0f} layouts, {now[0] - was[0]:.0f} ms")


MONEY = LP + """local g = p.PlayerGui.Screens
local pill, text = g:FindFirstChild('SkyTreeMoney', true), g:FindFirstChild('SkyTreeCash', true).Amount
local words = text:GetAttribute('Words')
return string.format('%s: pill %d px of a bar of %d, its words %d', text.Text, pill.AbsoluteSize.X, pill.Parent.AbsoluteSize.X, if words then text.AbsoluteSize.X * words.X else text.TextBounds.X)"""


def pill(rep, dev):
    for n in (5, 1_234, 954_200_000):
        cash(n)
        time.sleep(0.8)
        shot(f"money_{n}_{dev}")
        say(rep, f"money {n} {dev}", last(MONEY))


def pc(rep):
    ui_sweep.set_device("hd_1080", 0, 0, "Client")
    print("offer", last(OFFER_GONE), flush=True)  # OfferCard's "NEW WINGS!" closes itself in 7.5 s
    wake()
    say(rep, "hub fps", last(FRAMES))  # what the PC gives without the tree, to read the bench against
    last(TO_HUT)
    attr("QACineFresh", True)
    how = last(PROMPT)
    if not wait_tree(40):  # the prompt did not open it: open it straight
        how += " | not opened: QAOpenScreen"
        attr("QAOpenScreen", "SkyTree")
        wait_tree(20)
    time.sleep(3.0)  # the tree's own opening plays out
    say(rep, "prompt", how + " | arrival " + last(FILMLOG))
    attr("QACineFresh", False)
    shot("first_pc")
    say(rep, "first pc", last(STATE))
    checks(rep, "pc_first")
    upto(7)
    shot("tree_pc")
    say(rep, "tree pc", last(STATE) + " | " + last(FITALL))
    checks(rep, "pc_open")
    cash(12)
    time.sleep(0.8)
    shot("poor_pc")
    say(rep, "poor pc", last(STATE))
    pill(rep, "pc")
    cash(SAVE["Stardust"])

    # hover (the real mouse): the node under it lifts, the small card shows, the way from the heart lights up
    last(MOUSE)  # hooks the client's mouse events
    pick = last(HOVER_PICK).split()
    if len(pick) == 4:
        mouse_to(float(pick[2]), float(pick[3]))
        time.sleep(0.4)
        got = pick[1] + " " + last(HOVER % pick[1])
        if "tip true" not in got:  # the mouse did not reach the client: the seam does what it would
            attr("QASkyTreeHover", pick[1].replace("Node", ":"))
            time.sleep(0.5)
            got += " | (seam) " + last(HOVER % pick[1])
        shot("hover_pc")
        say(rep, "hover pc", got)
        checks(rep, "pc_hover")
    # the wheel (the real mouse): two notches in, then one out, about a point left of the middle
    wheel_anchor(rep, 0.42, 0.55, [{"action": "scrollUp"}, {"action": "wait", "wait_time_ms": 90}, {"action": "scrollUp"}], "wheel in pc")
    shot("wheel_pc")
    wheel_anchor(rep, 0.42, 0.55, [{"action": "scrollDown"}], "wheel out pc")
    # a quick drag of 360 px let go: the tree flies on; a long one past the edge: it follows less and less and springs back
    for name, at, dx, steps, hold in (("drag fling pc", 0.65, -180, 2, 0), ("drag band pc", 0.3, 150, 8, 300)):
        sp = last(SPOT % (at, 0.5)).split()
        tr = drag(float(sp[1]), float(sp[2]), dx, steps, hold)
        xs = [x for _, x, _, _ in tr] or [0]
        say(rep, name, f"{dx * steps} px drag: view x {xs[0]}, between {min(xs)} and {max(xs)}, ends at {xs[-1]} ({len(tr)} samples)")
    for name, key in (("zoomed in pc", "zoomed_in_pc"), ("fit pc", None)):  # the view's button: close by, and the whole tree again
        b = button("ZoomFit")
        mouse([{"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + b[0]}, {"action": "wait", "wait_time_ms": 900}])
        if key:
            shot(key)
            checks(rep, "pc_zoomed_in")
        say(rep, name, f"button {b[3]} | {last(STATE)} | {last(FITALL)}")
    bench(rep, "bench pc")
    attr("QASkyTreeFocus", "Income:15")
    time.sleep(0.8)
    say(rep, "panned pc", last(CENTRED % "IncomeNode15"))
    attr("QASkyTreeFocus", "")


RECT = LP + """local t = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local v = workspace.CurrentCamera.ViewportSize
local a, s = t.AbsolutePosition + (if t:FindFirstAncestorOfClass('ScreenGui').IgnoreGuiInset then Vector2.zero else game:GetService('GuiService'):GetGuiInset()), t.AbsoluteSize
return string.format('%.4f %.4f %.4f %.4f', a.X / v.X, a.Y / v.Y, (a.X + s.X) / v.X, (a.Y + s.Y) / v.Y)"""


def looks(rep):
    cash(9_000_000_000)
    print("offer", last(OFFER_GONE), flush=True)
    for n in range(0, 50, 7):
        attr("QASkyTreeTest", str(n))
        tree_open("hd_1080", 4.0)
        shot(f"look_{n:02d}")
        say(rep, f"look {n}", last(STATE))
    rep["tree rect"] = last(RECT)
    checks(rep, "pc_look_49")
    attr("QASkyTreeTest", "")


def film(name, acts):
    """acts (real mouse) or the seconds after fn(), filmed by Studio into qa/sky_tree/<name>_raw.mp4."""
    wake()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    got = acts()
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if m:
        shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"{name}_raw.mp4")
    return f"{got} | video {bool(m)}"


def buy(rep):
    cash(9_000_000_000)
    tree_open("hd_1080", 4.0)
    upto(11)
    attr("AutoTest", "clip")  # no film comes in between
    press(1.0)  # the one-level upgrade's crown
    shot("crown_pc")
    say(rep, "crown pc", last(STATE))
    upto(20)
    time.sleep(1.0)
    last(MOUSE)
    at = last(WHERE % (("Next",) * 2)).split()
    mouse_to(float(at[1]), float(at[2]))
    press_, before, start = button("Buy"), last(TOASTS), last(STATE)
    pause = lambda ms: [{"action": "wait", "wait_time_ms": ms}]
    got = film("buy", lambda: mouse([{"action": "moveTo", "x": AT[0], "y": AT[1]}] + pause(600) + click(1) + pause(2600)
                                    + [{"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + press_[0]}] + pause(2200))[-60:])
    say(rep, "buy pc", f"real clicks, one on the next level, one on BUY: {got} | {start} -> {last(STATE)} | toasts {before} then {last(TOASTS)}")
    shot("tree_after_pc")
    attr("AutoTest", "")
    attr("QAOpenScreen", "")
    time.sleep(1.0)
    say(rep, "opening pc", film("open", lambda: (attr("QAOpenScreen", "SkyTree"), time.sleep(4.5))[1]))
    checks(rep, "pc_after")
    # a full bag with the bag's level next, and a pen that the sections have filled (both only in this client's eyes)
    attr("QASkyTreeTest", "5")
    last(LP + "p:SetAttribute('PetCount', p:GetAttribute('BagCapacity')) return 1")
    time.sleep(1.0)
    shot("full_bag_pc")
    said = last(STATE)
    say(rep, "full bag pc", f"{'PASS' if 'Bag says Full' in said and 'Your bag is full!' in said else 'FAIL'} {said}")
    attr("QASkyTreeTest", "48")
    last(LP + "p:SetAttribute('MaxPedestals', 10) return 1")
    attr("QASkyTreeTest", "11")  # all before Bigger Pen: it is left out now
    time.sleep(1.0)
    said = last(STATE)
    say(rep, "full pen pc", f"{'PASS' if 'Next Luck:3' in said and 'Bought 12' in said and 'Space says 10' in said else 'FAIL'} {said}")
    attr("QASkyTreeTest", "")


def opening(rep):
    ui_sweep.set_device("hd_1080", 0, 0, "Client")
    print("offer", last(OFFER_GONE), flush=True)
    wake()
    say(rep, "opening", last(OPENING))


# every press the client sees and where, how long after a release the tree answers it (the first frame with a pop on it) and shows
# a new level; and every BuyLevel that reaches the server
HEAR = LP + """p:SetAttribute('QAPresses', '')
if p:GetAttribute('QAHear') then return 'again' end
p:SetAttribute('QAHear', true)
local uis, rs = game:GetService('UserInputService'), game:GetService('RunService')
local function note(...) p:SetAttribute('QAPresses', p:GetAttribute('QAPresses') .. string.format(...) .. '; ') end
local function mine(i) return i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch end
local first, busy = nil, false
uis.InputBegan:Connect(function(i)
	if mine(i) then
		if p:GetAttribute('QAPresses') == '' then first = os.clock() end
		note('%s %.0f,%.0f at %.2f', i.UserInputType.Name, i.Position.X, i.Position.Y, os.clock() - (first or 0))
	end
end)
uis.InputEnded:Connect(function(i)
	local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
	if not mine(i) or busy or not tree then return end
	busy = true
	local t0, popped = os.clock(), false
	local function levels() return tree:GetAttribute('Held') == true end
	local was = levels()
	while os.clock() - t0 < 1 and tree.Parent do
		if not popped then
			for _, c in tree.Canvas:GetChildren() do
				local s = c:FindFirstChild('PopScale')
				if s and s.Scale < 0.97 then popped = true note('answered after %.0f ms', (os.clock() - t0) * 1000) break end
			end
		end
		if levels() and not was then note('a level after %.0f ms', (os.clock() - t0) * 1000) break end
		rs.RenderStepped:Wait()
	end
	busy = false
end)
return 'hearing'"""
COUNT = """for _, p in game:GetService('Players'):GetPlayers() do p:SetAttribute('QABuys', 0) end
local r = game:GetService('ReplicatedStorage').Remotes.HubAction
if not r:GetAttribute('QACount') then
	r:SetAttribute('QACount', true)
	r.OnServerEvent:Connect(function(p, action) if action == 'BuyLevel' then p:SetAttribute('QABuys', p:GetAttribute('QABuys') + 1) end end)
end
return 'counting'"""
HEARD = LP + """local s = p.PlayerGui.Screens
return s:FindFirstChild('Tree', true):GetAttribute('Bought') .. ' | ' .. (p:GetAttribute('QABuys') or 0) .. ' | card ' .. s:FindFirstChild('LadderName', true).Text .. ', ' .. s:FindFirstChild('Buy', true).Label.Text .. ' | ' .. p:GetAttribute('QAPresses')"""
# a piece of the tree in GUI px, and whether it lies in the view
WHERE = LP + """local t = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local n = t.Canvas:FindFirstChild('%s') or p.PlayerGui.Screens:FindFirstChild('%s', true)
local c, a, s = n.AbsolutePosition + n.AbsoluteSize / 2, t.AbsolutePosition, t.AbsoluteSize
return string.format('WHERE %%.1f %%.1f %%s', c.X, c.Y, tostring(n:IsDescendantOf(t) == false or (c.X > a.X + 6 and c.Y > a.Y + 6 and c.X < a.X + s.X - 6 and c.Y < a.Y + s.Y - 6)))"""


def heard():
    a = (last(HEARD) + " ").split(" | ", 3)  # (no press yet: the line ends in its bar)
    return int(a[0]), int(a[1]), a[2], a[3]


def real(rep, label, target, acts, want):
    """Real mouse actions on a piece of the tree (its middle is put before them): the BuyLevel calls they made, and the levels bought"""
    studio.run(COUNT, "Server")
    last(HEAR)
    was = heard()[0]
    at = last(WHERE % (target, target)).split()
    gx, gy = float(at[1]), float(at[2])
    if last(LP + "return tostring(game:GetService('UserInputService').TouchEnabled)").endswith("true"):
        x, y = gx + OFFSET[0], gy + OFFSET[1]
    else:
        mouse_to(gx, gy)
        x, y = AT
    mouse([{"action": "moveTo", "x": x, "y": y}, {"action": "wait", "wait_time_ms": 200}] + [{**a, **({"x": x + a["x"], "y": y + a["y"]} if "x" in a else {})} for a in acts])
    time.sleep(2)  # the last buy has been shown, its light is in the heart
    now, calls, card, presses = heard()
    good = calls == want and now - was == want
    say(rep, label, f"{'PASS' if good else 'FAIL'} {calls} BuyLevel (wanted {want}), {now - was} levels more | {target}{'' if at[3] == 'true' else ' OUT OF VIEW'} | {card} | {presses}")
    return good


def click(n, gap=0):
    return [a for i in range(n) for a in ([{"action": "wait", "wait_time_ms": gap}] if i else []) + [{"action": "mouseButtonClick", "mouse_button": "left"}]]


DOWN, UP = {"action": "mouseButtonDown", "mouse_button": "left"}, {"action": "mouseButtonUp", "mouse_button": "left"}
SWIPE = [DOWN] + [{"action": "moveTo", "x": 12 * k, "y": 3 * k} for k in range(1, 7)] + [UP]


def clicks(rep, dev="pc"):
    cash(9_000_000_000)
    attr("AutoTest", "clip")  # no film comes in between
    if dev == "pc":
        tree_open("hd_1080", 4.0)
        last(MOUSE)
    else:
        tree_open("samsung_galaxy_s25_ultra", 4.0)
        last(HEAR)
        sp = last(SPOT % (0.02, 0.05)).split()  # a tap on the bare tree says where the emulator's taps land
        OFFSET[:] = [0, 0]
        mouse([{"action": "moveTo", "x": float(sp[1]), "y": float(sp[2])}, {"action": "wait", "wait_time_ms": 200}] + click(1))
        time.sleep(0.6)
        m = re.search(r"[a-z1] (-?\d+),(-?\d+)", heard()[3])
        OFFSET[:] = [float(sp[1]) - int(m.group(1)), float(sp[2]) - int(m.group(2))]
    say(rep, f"{dev} clicks", "Studio's mouse stands %d,%d px off the client's" % tuple(OFFSET))
    other = "LuckNode13"  # far from the next one (a phone's first price covers the end of the money bough)
    real(rep, f"{dev} three clicks on another level", other, click(3, 120), 0)
    real(rep, f"{dev} one click on the next level", "Next", click(1), 1)
    real(rep, f"{dev} one click on its price", "PriceHit", click(1), 1)
    real(rep, f"{dev} two quick clicks on the next level", "Next", click(2, 120), 1)
    real(rep, f"{dev} three clicks in a row on BUY", "Buy", click(3), 1)  # (Studio's mouse needs a third of a second for one; a buy is shown for 0.9 s)
    real(rep, f"{dev} three clicks on BUY with time between them", "Buy", click(3, 1500), 3)
    real(rep, f"{dev} a drag from the next level", "Next", SWIPE, 0)
    if dev == "pc":
        real(rep, f"{dev} the wheel on the next level", "Next", [{"action": "scrollUp"}, {"action": "wait", "wait_time_ms": 100}, {"action": "scrollDown"}], 0)
    cash(10)
    real(rep, f"{dev} two clicks with no money", "Next", click(2, 120), 0)
    shot(f"short_{dev}")
    say(rep, f"{dev} short", last(STATE))
    cash(9_000_000_000)
    attr("AutoTest", "")


# all 49 levels in the open window, a third of a second each
STEPS = LP + NEXT + """local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local bad, nexts, thens, small = {}, {}, {}, 9999
for n = 0, 49 do
	p:SetAttribute('QASkyTreeTest', tostring(n))
	task.wait(0.45)
	local prices, least, hits = look(tree)
	nexts[n], thens[n] = string.match(tree:GetAttribute('Next') or '', '^(%a+)') or '', string.split(tree:GetAttribute('Then') or '', ',')
	if n < 49 then small = math.min(small, least) end
	if prices ~= (if n < 49 then 1 else 0) then table.insert(bad, n .. ': ' .. prices .. ' prices') end
	if tree:GetAttribute('Bought') ~= n then table.insert(bad, n .. ': says ' .. tostring(tree:GetAttribute('Bought'))) end
	for _, h in hits do table.insert(bad, n .. ': ' .. h) end
end
for n = 0, 48 do
	for i, k in thens[n] do
		if k ~= '' and nexts[n + i] ~= k then table.insert(bad, n .. ': Then ' .. i .. ' says ' .. k .. ', comes ' .. tostring(nexts[n + i])) end
	end
end
p:SetAttribute('QASkyTreeTest', '')
return string.format('STEPS %s, the smallest tile %d px %s', if #bad == 0 then 'PASS' else 'FAIL', small, table.concat(bad, '; ', 1, math.min(#bad, 12)))"""
SAME = LP + """local s, i = p.PlayerGui.Screens, p:GetAttribute('AssignedPlotIndex')
local function t(n) return s:FindFirstChild(n, true).Text end
local f = p.PlayerGui:FindFirstChild('PenBoard' .. i):FindFirstChild('Face')
local card = t('LadderName') .. ' | ' .. t('Now') .. ' \u2192 ' .. t('After') .. ' | ' .. string.gsub(s:FindFirstChild('Buy', true).Label.Text, '^Buy ', '')
local sign = f.Title.Text .. ' | ' .. string.gsub(f.Value.Text, '<.->', '') .. ' | ' .. f.Price.Label.Text
return 'SAME ' .. tostring(card == sign) .. ' ' .. card .. (if card == sign then '' else '  <>  ' .. sign)"""


# the camera before the pen's sign, held there
AT_SIGN = LP + """local b = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')].PenSign.Board
game:GetService('RunService'):BindToRenderStep('QASkyTreeShot', Enum.RenderPriority.Last.Value + 1, function()
	workspace.CurrentCamera.CameraType, workspace.CurrentCamera.CFrame = Enum.CameraType.Scriptable, CFrame.lookAt((b.CFrame * CFrame.new(1.5, 0.6, -11)).Position, b.Position + Vector3.new(0, 1.2, 0))
end)
return 'ok'"""


def path(rep):
    for dev, name in (("hd_1080", "pc"), ("samsung_galaxy_s25_ultra", "phone")):
        tree_open(dev, 4.0)
        say(rep, f"path {name}", last(STEPS))
    for pet in ("CloudPuppy:Big", "WindBunny:Normal"):  # money in the pen: the numbers are real ones then
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestPet', '{pet}') task.wait(0.5) return 1", "Server")
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestPet', nil) return 1", "Server")
    cash(9_000_000_000)
    attr("AutoTest", "clip")
    tree_open("hd_1080", 4.0)
    while last(STATE).find("Next Income") < 0:
        press(1.4)
    shot("money_pc")
    say(rep, "money pc", last(STATE))
    bad = []
    for n in range(12):
        time.sleep(0.8)  # the sign is written twice a second
        got = last(SAME)
        if not got.startswith("SAME true"):
            bad.append(got)
        press(1.4)
    say(rep, "path card and sign", f"{'FAIL' if bad else 'PASS'} twelve buys | last {got} {bad[:3]}")
    attr("AutoTest", "")


def sign(rep):
    attr("AutoTest", "clip")
    attr("QAOpenScreen", "")
    last(AT_SIGN)
    for dev, name in (("hd_1080", "pc"), ("samsung_galaxy_s25_ultra", "phone")):  # the sign and the offer card, of the same upgrade
        ui_sweep.set_device(dev, 0, 0, "Client")
        attr("QAOffer", "")
        time.sleep(1.2)
        shot(f"sign_{name}")
        attr("QAOffer", "Level")
        time.sleep(1.5)
        shot(f"offer_{name}")
        say(rep, f"offer {name}", last(LP + """for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'OfferCard' and d:IsA('GuiObject') then local b = d.Body
return b.Title.Text .. ' | ' .. string.gsub(b.Line.Text, '<.->', '') .. ' | ' .. b.Price.Text end end return 'no card'"""))
    attr("QAOffer", "")
    last(CAM_FREE)
    attr("AutoTest", "")


def phone(rep):
    tree_open("samsung_galaxy_s25_ultra", 3.8)
    shot("tree_phone")
    say(rep, "tree phone", last(STATE) + " | " + last(FITALL))
    checks(rep, "phone_open")
    fit = button("ZoomFit")
    for name in ("near_phone", "whole_phone"):
        qa_press(fit[1])
        time.sleep(1.0)
        shot(name)
        say(rep, name, last(STATE))
        checks(rep, name)
    was = tree_attr("Bought")
    attr("QASkyTreeTap", "8,8")  # a tap on the bare tree leads to the next level and buys nothing
    time.sleep(0.8)
    attr("QASkyTreeTap", "")
    say(rep, "bare tap phone", f"{'PASS' if tree_attr('Bought') == was else 'FAIL'} {was} levels before, {tree_attr('Bought')} after, view {tree_attr('View')}")
    attr("AutoTest", "clip")
    press(0)
    shot("buy_phone")
    say(rep, "buy phone", last(STATE))
    time.sleep(1.6)
    shot("bought_phone")
    say(rep, "bought phone", last(STATE))
    checks(rep, "phone_bought")
    attr("AutoTest", "")


def calm(rep):
    last(REDUCED % "true")
    tree_open("hd_1080", 1.0)
    shot("calm_pc")
    say(rep, "calm pc", last(STATE))
    cash(9_000_000_000)
    attr("AutoTest", "clip")
    press(0.3)
    shot("calm_buy_pc")
    time.sleep(1.2)
    say(rep, "calm buy pc", last(STATE))
    attr("AutoTest", "")
    last(REDUCED % "false")


RUN = {"pc": pc, "open": opening, "clicks": clicks, "taps": lambda r: clicks(r, "phone"), "path": path, "sign": sign, "looks": looks, "buy": buy, "phone": phone, "calm": calm}


def captures(rep, parts):
    """parts, in the Play that is on; one that breaks says why, and the others still have their turn. Returns the broken ones"""
    broke = []
    for p in parts:
        t0 = time.time()
        try:
            RUN[p](rep)
        except Exception:
            traceback.print_exc()
            broke.append(p)
        print(f"-- {p} {time.time() - t0:.0f} s", flush=True)
    return broke


def main(want, wait):
    take_lock(wait)
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads(REPORT.read_text(encoding="utf-8")) if REPORT.exists() and set(want) != set(PARTS) else {}  # a part keeps the others' lines
    sessions = ((SAVE, ("open", "pc", "clicks", "taps", "path", "sign"), "errors"), ({**SAVE, "Levels": {}}, ("looks", "buy", "phone", "calm"), "errors looks"))
    broke = []
    try:
        for save, parts, label in sessions:
            parts = [p for p in parts if p in want]
            if parts:
                play(save)
                try:
                    wake()
                    broke += captures(rep, parts)
                finally:
                    stop(rep, label)
    finally:
        LOCK.rmdir()
        rep["capture seconds"] = SHOT_SECS
        REPORT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if broke:
        sys.exit("broke off: " + ", ".join(broke))


if __name__ == "__main__":
    main([p for p in PARTS if p in sys.argv] or list(PARTS), "--wait" in sys.argv)
