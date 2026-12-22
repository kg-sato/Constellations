"""Play captures and checks of the Sky Tree (the upgrade hut beside the Wing Shop, src/client/UI/SkyTreeScreen.luau),
v5: the upgrades as a pair of spread wings. Starts and stops Play itself (refuses if Studio is already playing or
qa/.play_lock is held, and holds the lock while it plays; --wait polls every 20 s until both are free). Play starts on a
known save (ServerStorage TestOldSave): past the intro, with money and one level owned. Parts, all of them or the named:
  pc     16:9: the window opened by the hut's own prompt (the arrival scene plays first) with one level owned, then with
         seven; with Studio's own mouse (user_mouse_input) a node hovered (its small card, its lift, the studs lit gold on
         the arm), the wheel zooming about the cursor (how far the canvas point under it moves, px), a drag let go (the
         fling) and one past the edge (the rubber band), zoom in to the top and the fit button (every node and medallion
         inside the view); 300 frames of pan and zoom (fps)
  buy    16:9: real clicks on a level's node and on BUY, filmed (qa/sky_tree/buy_pc.mp4): one buy with the world beat at
         the hut, one inside the window; the Pen Space crown; then the wings of a mid-game player, fitted whole
  big    16:9: the made-up test tree of 100 levels (QASkyTreeTest) fitted whole
  phone  20:9: the tree as it opens, a node picked (the card drawer), a tap on the bare tree (the drawer goes), the fit
         button (the QAPress seam: the emulator's clicks miss), a tap zoomed out (it zooms in toward its spot), zoom in,
         and a buy with the world beat
  calm   16:9 on a save with Reduced Motion on (its own Play): the tree as it opens and a buy
UIValidate and the UI probe run on the open tree in each state, the HUD toasts are counted round the PC buy (a Sky Tree
buy shows none), and the session's script errors are listed.
    python tools/sky_tree_shots.py [part ...] [--wait]   (writes qa/sky_tree/*.png and report.json)
    python tools/sky_tree_shots.py --canvas   (no Play: copies them to qa/canvas/13-upgrade-hut as v5-* cards with their json)"""
import json, os, pathlib, queue, re, shutil, subprocess, sys, threading, time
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
LOCK = ROOT / "qa" / ".play_lock"
CANVAS = ROOT / "qa" / "canvas" / "13-upgrade-hut"
FFMPEG = shutil.which("ffmpeg") or str(pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe")
LP = "local p = game:GetService('Players').LocalPlayer "
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
PARTS = ("pc", "buy", "big", "phone", "calm")
# the save Play starts on (ProfileManager's Studio seam), and the levels bought after the first picture and for the
# wings of a mid-game player
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 20_100, "TotalFlights": 12, "TutorialDone": True,
        "IntroDone": True, "FtueStep": 6, "Levels": {"Training": 1}}
EARLY = {"Training": 2, "Income": 2, "Luck": 1, "Bag": 1}
MID = {"Training": 5, "Income": 6, "Luck": 6, "Bag": 4}
# levels bought straight through the remote (the server spaces them), one after another
BUY = """local r = require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction')
for _, key in { %s } do r:FireServer('BuyLevel', { Key = key }) task.wait(0.45) end
return 'bought'"""
# the player at the hut's prompt, off the line to the trunk (the server checks the distance of a prompt's use)
TO_HUT = LP + """local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local cf = WC.StationCFrame('SkyTree')
p.Character:PivotTo(CFrame.lookAt((cf * CFrame.new(6, 3.4, -6)).Position, (cf * CFrame.new(0, 3.4, 4)).Position))
task.wait(1.2)
return 'ok'"""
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
# what the tree shows (this runs in its own Lua state: the client's modules are not shared, its GUI is): v3, per upgrade
# its price, its level nodes drawn (by state) and how many of them sit inside the panel's view; the layout, the view and
# the card
STATE = LP + """local out = { 'money ' .. tostring(p:GetAttribute('Stardust')), 'pens ' .. tostring(p:GetAttribute('MaxPedestals')) }
local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local canvas = tree and tree:FindFirstChild('Canvas')
if canvas then
	local a, s = tree.AbsolutePosition, tree.AbsoluteSize
	local all, seen = 0, 0
	for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
		local b = canvas:FindFirstChild('Price' .. k)
		local l = b and b:FindFirstChild('Label')
		local states, nodes = {}, 0
		for _, c in canvas:GetChildren() do
			if c.Visible and string.match(c.Name, '^' .. k .. 'Node%d+$') then
				nodes += 1
				local st = tostring(c:GetAttribute('State'))
				states[st] = (states[st] or 0) + 1
				local m = c.AbsolutePosition + c.AbsoluteSize / 2
				if m.X >= a.X and m.Y >= a.Y and m.X <= a.X + s.X and m.Y <= a.Y + s.Y then seen += 1 end
			end
		end
		all += nodes
		local list = {}
		for st, n in states do table.insert(list, st .. ' ' .. n) end
		table.sort(list)
		table.insert(out, k .. ' ' .. (if b and b.Visible and l then l.Text else '-') .. ' n' .. nodes .. ' (' .. table.concat(list, ', ') .. ')')
	end
	table.insert(out, 'nodes ' .. all .. ', in view ' .. seen)
	local full, frost = 0, 0
	for _, f in canvas.Plumes:GetChildren() do
		if string.match(f.Name, 'Feather%d+$') then
			if f:FindFirstChild('Fill') and f.Fill.Visible then full += 1 elseif f.Frost.Visible then frost += 1 end
		end
	end
	table.insert(out, 'feathers ' .. full .. ' filled, ' .. frost .. ' frosted')
	table.insert(out, 'layout ' .. tostring(tree:GetAttribute('Layout')))
	table.insert(out, string.format('view %s, panel drawn %dx%d px', tostring(tree:GetAttribute('View')), math.floor(s.X), math.floor(s.Y)))
	for _, n in { 'LadderName', 'Level', 'Change', 'Buy' } do
		local t = g:FindFirstChild(n, true)
		t = t and (t:IsA('TextLabel') and t or t:FindFirstChild('Label'))
		if t then table.insert(out, n .. ' ' .. t.Text) end
	end
end
return table.concat(out, ' | ')"""
# the upgrades' plates and prices as drawn: any two of different upgrades that overlap on screen
OVERLAP = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local boxes, hits = {}, {}
for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
	for _, n in { 'Plate', 'Price' } do
		local b = tree and tree:FindFirstChild(n .. k, true)
		if b and b.Visible then table.insert(boxes, { k, n .. k, b.AbsolutePosition, b.AbsoluteSize }) end
	end
end
for i = 1, #boxes do
	for j = i + 1, #boxes do
		local a, c = boxes[i], boxes[j]
		if a[1] ~= c[1] and a[3].X < c[3].X + c[4].X and c[3].X < a[3].X + a[4].X and a[3].Y < c[3].Y + c[4].Y and c[3].Y < a[3].Y + a[4].Y then
			table.insert(hits, a[2] .. '/' .. c[2])
		end
	end
end
return 'TAG_OVERLAP ' .. #hits .. ' of ' .. #boxes .. ' ' .. table.concat(hits, ',')"""
TOASTS = LP + """local n = 0
local g = p.PlayerGui:FindFirstChild('Toasts')
for _, c in (g and g:GetDescendants() or {}) do if c.Name == 'Toast' and c:IsA('GuiObject') and c.Visible then n += 1 end end
return 'TOASTS ' .. n"""
FRAMES = """local t, worst, n = 0, 0, 0
while n < 150 do local dt = game:GetService('RunService').RenderStepped:Wait() t += dt worst = math.max(worst, dt) n += 1 end
return string.format('%d frames, %.1f fps mean, %.1f fps worst', n, n / t, 1 / worst)"""
MARKS = LP + "return tostring(p:GetAttribute('QACineMarks')) .. ' | cine ' .. tostring(p:GetAttribute('CineState'))"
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


def press(key, wait):
    attr("QASkyTreeBuy", "")
    attr("QASkyTreeBuy", key)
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
    print(label, rep[f"{label} validate"], rep[f"{label} tags"], json.dumps(rep[f"{label} probe"]), flush=True)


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
	if c:IsA('GuiObject') and (string.match(c.Name, '^%w+Node%d+$') or string.match(c.Name, '^Head%w+$')) then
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
# v4: a node's centre in the tree's viewport px (the QASkyTreeTap seam's space)
NODE_LOCAL = LP + """local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local n = tree.Canvas:FindFirstChild('%s')
local c = n.AbsolutePosition + n.AbsoluteSize / 2 - tree.AbsolutePosition
return string.format('LOCAL %%.0f,%%.0f', c.X, c.Y)"""
# v4: the node to hover: the highest level drawn in the middle 60 % of the viewport (its path from the heart is the
# longest); on a wing, whose arm shows that path
HOVER_PICK = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g:FindFirstChild('Tree', true)
local a, s = tree.AbsolutePosition, tree.AbsoluteSize
local best, bl, at = nil, -1, nil
for _, c in tree.Canvas:GetChildren() do
	local key, lvl = string.match(c.Name, '^(%a+)Node(%d+)$')
	if key and key ~= 'Training' and c.Visible then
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
local lit, gold = 0, Color3.fromRGB(255, 250, 190)
for _, f in tree.Canvas.Arms:GetDescendants() do
	if f:IsA('ImageLabel') and string.match(f.Name, 'Stud%%d+$') and f.Visible and f.ImageColor3 == gold then lit += 1 end
end
return string.format('HOVER tip %%s [%%s] | lifted %%s | glow %%s | %%d studs lit gold', tostring(tip and tip.Visible), table.concat(t, ' / '),
	tostring(node and node.Body.Position.Y.Scale < 0.5), tostring(tree.Canvas.Plumes.HoverGlow.Visible), lit)"""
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
DRAWER = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local dr = g and g:FindFirstChild('CardDrawer', true)
local tree = g and g:FindFirstChild('Tree', true)
return string.format('drawer %s, tree %dx%d', tostring(dr and dr.Visible), tree and math.floor(tree.AbsoluteSize.X) or -1, tree and math.floor(tree.AbsoluteSize.Y) or -1)"""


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


def levels(n):
    """Buy n[key] levels of each upgrade through the remote, turn by turn."""
    keys = [k for i in range(max(n.values())) for k in n if i < n[k]]
    last(BUY % ", ".join(f"'{k}'" for k in keys))
    time.sleep(0.6)
    for _ in range(24):  # the HUD's toasts of these buys (the tree's own buys show none) are off the next picture
        if last(TOASTS) == "TOASTS 0":
            break
        time.sleep(0.5)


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


def bench(rep, key):
    """300 frames of pan and zoom."""
    wake()
    attr("QASkyTreeBench", f"run{int(time.time())}")
    for _ in range(10):
        time.sleep(1.5)
        if tree_attr("Bench") != "nil":
            break
    say(rep, key, tree_attr("Bench"))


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
    say(rep, "prompt", how + " | arrival " + last(MARKS))
    attr("QACineFresh", False)
    shot("first_pc")
    say(rep, "first pc", last(STATE))
    checks(rep, "pc_first")
    levels(EARLY)
    shot("tree_pc")
    say(rep, "tree pc", last(STATE) + " | " + last(FITALL))
    checks(rep, "pc_open")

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
    rep["buttons pc"] = " | ".join(" ".join(button(n)[2:]) if button(n) else n + " none" for n in ("ZoomOut", "ZoomIn", "ZoomFit"))
    zin = button("ZoomIn")
    if zin:
        mouse([a for _ in range(4) for a in ({"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + zin[0]},
                                             {"action": "wait", "wait_time_ms": 600})])
    shot("zoomed_in_pc")
    say(rep, "zoomed in pc", f"{rep['buttons pc']} | zoom in on {button('ZoomIn')[2] if button('ZoomIn') else '?'} | " + last(STATE))
    checks(rep, "pc_zoomed_in")
    fit = button("ZoomFit")
    if fit:
        mouse([{"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + fit[0]}, {"action": "wait", "wait_time_ms": 900}])
    say(rep, "fit pc", last(FITALL))
    bench(rep, "bench pc")
    attr("QASkyTreeFocus", "Income:15")
    time.sleep(0.8)
    say(rep, "panned pc", last(CENTRED % "IncomeNode15"))
    attr("QASkyTreeFocus", "")


def buy(rep):
    cash(130_000)
    tree_open("hd_1080")
    before, start = last(TOASTS), last(STATE)
    key = "Income"
    lvl = int(last(LP + f"for n = 1, 20 do local c = p.PlayerGui.Screens:FindFirstChild('{key}Node' .. n, true) if c and c:GetAttribute('State') == 'next' then return n end end return 0"))
    node, press_ = button(f"{key}Hit{lvl}"), button("Buy")
    wake()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    click = lambda b: {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + b[0]}
    pause = lambda ms: {"action": "wait", "wait_time_ms": ms}
    got = mouse([pause(500), click(node), pause(900), click(press_), pause(5200), click(press_), pause(2800)])
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if m:
        shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / "buy_raw.mp4")
    say(rep, "buy pc", f"real clicks on {key} {lvl} and twice on BUY: {got[-60:]} | {start} -> {last(STATE)} | toasts {before} then {last(TOASTS)} | "
                       f"{last(MARKS)} | video {bool(m)}")
    press("Space", 1.3)  # the crown of a one-level upgrade
    shot("crown_pc")
    time.sleep(1.5)
    cash(60_000_000)
    levels(MID)
    attr("QASkyTreeFocus", "all")
    time.sleep(0.9)
    shot("zoomed_out_pc")
    say(rep, "zoomed out pc", last(STATE) + " | " + last(FITALL) + " | " + last(OVERLAP))
    checks(rep, "pc_zoomed_out")
    attr("QASkyTreeFocus", "")


def big(rep):
    attr("QASkyTreeTest", "big")
    tree_open("hd_1080", 4.5)  # its opening wakes 100 levels
    attr("QASkyTreeFocus", "all")
    time.sleep(0.9)
    shot("big_tree_pc")
    say(rep, "big tree pc", tree_attr("Layout") + " | " + last(FITALL))
    checks(rep, "pc_big_tree")
    bench(rep, "bench big")
    attr("QASkyTreeFocus", "")
    attr("QASkyTreeTest", "")


def phone(rep):
    tree_open("samsung_galaxy_s25_ultra", 3.8)
    shot("tree_phone")
    say(rep, "tree phone", last(STATE))
    checks(rep, "phone_closed")
    attr("QASkyTreeFocus", "Income:4")  # as a tap on that node: the card's drawer slides in beside the narrowed tree
    time.sleep(1.0)
    shot("node_phone")
    say(rep, "node phone", last(STATE) + " | " + last(DRAWER))
    checks(rep, "phone_card")
    attr("QASkyTreeFocus", "")
    attr("QASkyTreeTap", "8,8")  # a tap on the bare tree puts the drawer away
    time.sleep(0.8)
    say(rep, "drawer away phone", last(DRAWER))
    fit = button("ZoomFit")
    rep["buttons phone"] = " | ".join(" ".join(button(n)[2:]) if button(n) else n + " none" for n in ("ZoomOut", "ZoomIn", "ZoomFit"))
    if fit:
        qa_press(fit[1])
    time.sleep(1.0)
    shot("zoomed_out_phone")
    say(rep, "zoomed out phone", rep["buttons phone"] + " | " + last(STATE) + " | " + last(FITALL))
    checks(rep, "phone_zoomed_out")
    attr("QASkyTreeTap", last(NODE_LOCAL % "TrainingNode6").split()[-1])  # zoomed out, a tap zooms in toward its spot
    time.sleep(1.0)
    say(rep, "tap zoom phone", tree_attr("View"))
    zin = button("ZoomIn")
    if zin:
        for _ in range(2):
            qa_press(zin[1])
            time.sleep(0.8)
    say(rep, "zoomed in phone", last(STATE))
    checks(rep, "phone_zoomed_in")
    # a buy with the world beat, from the tree as it opens
    tree_open("samsung_galaxy_s25_ultra", 3.0)
    attr("QACineFresh", True)
    press("Luck", 1.0)
    back = wait_tree(80)
    time.sleep(1.6)
    shot("buy_phone")
    say(rep, "buy phone", f"back {back} | {last(MARKS)} | {last(DRAWER)} | {last(STATE)}")
    attr("QACineFresh", False)


def calm(rep):
    tree_open("hd_1080", 1.0)
    shot("calm_pc")
    say(rep, "calm pc", last(STATE))
    cash(60_000)
    press("Income", 1.2)
    say(rep, "calm buy pc", last(STATE) + " | " + last(MARKS))


def main(want, wait):
    take_lock(wait)
    OUT.mkdir(parents=True, exist_ok=True)
    old = OUT / "report.json"
    rep = json.loads(old.read_text(encoding="utf-8")) if old.exists() and set(want) != set(PARTS) else {}  # a part keeps the others' lines
    try:
        for save, parts, label in ((SAVE, [p for p in want if p != "calm"], "errors"),
                                   ({**SAVE, "Levels": {"Training": 3, "Income": 2, "Luck": 1}, "Settings": {"ReducedMotion": True}}, [p for p in want if p == "calm"], "errors calm")):
            if parts:
                play(save)
                try:
                    wake()
                    for p in parts:
                        t0 = time.time()
                        {"pc": pc, "buy": buy, "big": big, "phone": phone, "calm": calm}[p](rep)
                        print(f"-- {p} {time.time() - t0:.0f} s", flush=True)
                finally:
                    stop(rep, label)
    finally:
        LOCK.rmdir()
        rep["capture seconds"] = SHOT_SECS
        old.write_text(json.dumps(rep, indent=1), encoding="utf-8")


CARDS = [
    ("tree_pc", "v5-tree-pc", "v5 \u00b7 the Sky Tree on PC 16:9 as it opens: a pair of spread wings round a glowing heart; PENS is the left wing, PETS the right, WINGS the tail; every level is a feather, filled in the wing's colour once owned"),
    ("zoomed_out_pc", "v5-zoomed-out-pc", "v5 \u00b7 the whole tree on PC with 31 levels owned: the wings fill in from the shoulder to the tip and the studs along the arm light up; a finished upgrade has a gold feather with a star"),
    ("tree_phone", "v5-tree-phone", "v5 \u00b7 the Sky Tree on a 20:9 phone: the wings spread, then the view glides in to the next levels"),
    ("zoomed_out_phone", "v5-zoomed-out-phone", "v5 \u00b7 the whole tree (the fit button) on a 20:9 phone: the names stand big beside their feathers and a tap zooms in"),
    ("big_tree_pc", "v5-big-tree-test", "v5 \u00b7 room for more: the Studio-only test tree of 100 levels on eight made-up branches; each new upgrade becomes one more row of feathers, laid out from data alone"),
]


def canvas():
    from PIL import Image
    CANVAS.mkdir(parents=True, exist_ok=True)

    def card(name, title):
        (CANVAS / name).with_suffix(".json").write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/13-upgrade-hut/{name}", "title": title}), encoding="utf-8")

    for src, stem, title in CARDS:
        if (OUT / f"{src}.png").exists():
            Image.open(OUT / f"{src}.png").convert("RGB").save(CANVAS / f"{stem}.jpg", quality=88)
            card(f"{stem}.jpg", title)
    if (OUT / "buy_raw.mp4").exists():
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(OUT / "buy_raw.mp4"), "-vf", "scale=1280:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "23", "-preset", "slow", "-movflags", "+faststart", str(CANVAS / "v5-buy-pc.mp4")], check=True)
        card("v5-buy-pc.mp4", "v5 \u00b7 two buys on PC with real clicks: the first with its short scene at the hut, the second inside the window: a light runs up the arm and the feather fills from its quill to its tip")
    print("canvas cards in", CANVAS)


if __name__ == "__main__":
    canvas() if "--canvas" in sys.argv else main([p for p in PARTS if p in sys.argv] or list(PARTS), "--wait" in sys.argv)
