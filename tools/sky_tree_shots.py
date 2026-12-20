"""Play captures of the Sky Tree (the upgrade hut beside the Wing Shop, src/client/UI/SkyTreeScreen.luau). Starts and
stops Play itself (refuses if Studio is already playing or qa/.play_lock is held, and holds the lock while it plays;
--wait polls every 20 s until both are free, so it can run in the background while other workers use Play).
A new save first flies the intro; once it is back in the hub the first player gets money (ServerStorage TestWing, the
same wings and Wing Power) and a few levels (HubAction BuyLevel straight through the remote), then:
  PC 16:9    the tree screen (opened by the hut's own prompt, so the arrival scene plays first); v4, with Studio's own
             mouse (user_mouse_input): a node hovered (its small card, its lift, its path lit gold), the wheel zooming
             about the cursor (how far the canvas point under it moves, px), a quick drag let go (the fling) and a long
             one past the edge (the rubber band), the fit button (every node and tile inside the view) and zoom in to
             the top; 300 frames of pan and zoom (fps); a far node glided to the middle; a buy with the world beat, a buy
             inside the window and the Pen Space crown; the made-up test tree of 100 levels (QASkyTreeTest) fitted whole
  phone 20:9 the tree screen as it opens (10 nodes in view), a node tapped (the card drawer), a tap on the bare tree
             (the drawer goes), v4: the fit button (the QAPress seam: the emulator's clicks miss), a tap zoomed out (it
             zooms in toward its spot), zoom in, and a buy with the world beat
UIValidate and the UI probe run on the open tree in each state (PC: open, hover, zoomed out, zoomed in, the test tree;
phone: closed, card open, zoomed out, zoomed in), the HUD toasts are counted round the PC beat (a Sky Tree buy shows
none), and the session's script errors are listed. Studio's capture tool lands about 3 s after it is called while
other workers share Studio, so the moments worth a picture are held (QASkyTreeBeatHold) and every capture's own time
is in the report.
    python tools/sky_tree_shots.py [--wait]   (writes qa/sky_tree/*.png and qa/sky_tree/report.json)
    python tools/sky_tree_shots.py --canvas   (no Play: copies them to qa/canvas/13-upgrade-hut as v4-* cards with
                                               their json, and prints the PETS branch contrast)"""
import json, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402



def _run_limited(code, dm="Edit", timeout=90):
    """studio.run with a time limit: an execute_luau call has hung for minutes (a device switch, Play changing hands
    between workers). A call that runs out returns "timeout"."""
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as t:
        t.write(code)
    out = ""
    try:
        for _ in range(3):
            try:
                r = subprocess.run([sys.executable, str(studio.LIVE), "execute_luau", "--file", t.name, "code",
                                    json.dumps({"datamodel_type": dm})], capture_output=True, text=True, encoding="utf-8", timeout=timeout)
                out = ((r.stdout or "") + (r.stderr or "")).strip()
            except subprocess.TimeoutExpired:
                out = "timeout"
            if "StudioMCP closed" not in out:
                break
            time.sleep(5)
    finally:
        os.unlink(t.name)
    return out


studio.run = _run_limited  # studio.playing() and ui_sweep.set_device go through it too

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "sky_tree"
LOCK = ROOT / "qa" / ".play_lock"
CANVAS = ROOT / "qa" / "canvas" / "13-upgrade-hut"
LP = "local p = game:GetService('Players').LocalPlayer "
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
KEYS = ("Space", "Income", "Training", "Luck", "Bag")
# the levels bought before the captures and the money they leave: 46,000 - 8,250 (these) - 6,000 (Income 3, the beat)
# - 9,000 (Training 4, in the window) - 20,000 (Pen Space, the crown) = 2,750 before the phone's Luck (5K: it is bought
# with the money the pen earns meanwhile, else it shows red and the phone films a refused press)
SETUP = ["Training", "Training", "Training", "Income", "Income", "Luck", "Bag"]
CASH = 52000
GRANT = LP + """local tier, power = p:GetAttribute('WingTier') or 1, math.floor(p:GetAttribute('WingPower') or 0)
return tostring(tier) .. ':' .. tostring(power)"""
BUY = "require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('BuyLevel', { Key = '%s' }) return 1"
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
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast", "overlaps", "smallTargets", "smallText")}}


# v3b: how far a node sits from the middle of the tree's viewport (px): a far node glided to must be centred
CENTRED = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local n = tree and tree:FindFirstChild('%s', true)
if not n then return 'centred ?' end
local d = (n.AbsolutePosition + n.AbsoluteSize / 2) - (tree.AbsolutePosition + tree.AbsoluteSize / 2)
return string.format('%%s %%d,%%d px off the middle', n.Name, math.floor(d.X + 0.5), math.floor(d.Y + 0.5))"""
# v3b: the PETS branches as drawn (screen px of the capture's viewport): centre, turn, thickness, rim and fill alpha
LIMBS = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local canvas = g and g:FindFirstChild('Canvas', true)
local off = if g and not g.IgnoreGuiInset then game:GetService('GuiService'):GetGuiInset() else Vector2.zero
local out = { tostring(workspace.CurrentCamera.ViewportSize.Y) }
if canvas then
	for _, n in { 'BoughPets', 'TwigLuck', 'LuckLimb5', 'LuckLimb10', 'TwigBag', 'BagLimb5' } do
		local f = canvas:FindFirstChild(n, true)
		local r = f and f.Parent:FindFirstChild(n .. 'Rim')
		if f and r and f.Visible then
			local c = f.AbsolutePosition + f.AbsoluteSize / 2 + off
			table.insert(out, string.format('%s %.1f %.1f %.2f %.2f %.2f %.2f', n, c.X, c.Y, f.Rotation, f.AbsoluteSize.Y, (r.AbsoluteSize.Y - f.AbsoluteSize.Y) / 2, f.BackgroundTransparency))
		end
	end
end
return table.concat(out, ';')"""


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
# v4: the node to hover: the highest level drawn in the middle 60 % of the viewport (its path from the hub is the longest)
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
local lift = node and node:FindFirstChildOfClass('UIScale')
local t = {}
for _, n in { 'TipName', 'TipCost', 'TipValue' } do local l = tip and tip:FindFirstChild(n) if l then table.insert(t, l.Text) end end
local lit, edge = 0, Color3.fromRGB(122, 61, 0)
for _, f in tree.Canvas:GetDescendants() do
	if f:IsA('Frame') and string.match(f.Name, 'Rim$') and f.Visible and f.BackgroundColor3 == edge then lit += 1 end
end
return string.format('HOVER tip %%s [%%s] | lift %%s | %%d links lit gold', tostring(tip and tip.Visible), table.concat(t, ' / '), lift and string.format('%%.2f', lift.Scale) or '?', lit)"""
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


def view_xy():
    v = tree_attr("View")  # "x,y zoom z"
    m = re.match(r"(-?\d+),(-?\d+) zoom ([\d.]+)", v)
    return (int(m.group(1)), int(m.group(2)), float(m.group(3))) if m else None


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
    last(RECORD % 12)
    x, y = gx + OFFSET[0], gy + OFFSET[1]
    acts = [{"action": "moveTo", "x": x, "y": y}, {"action": "mouseButtonDown", "mouse_button": "left"}]
    acts += [{"action": "moveTo", "x": x + dx * k, "y": y} for k in range(1, steps + 1)]
    if hold_ms:
        acts.append({"action": "wait", "wait_time_ms": hold_ms})
    acts += [{"action": "mouseButtonUp", "mouse_button": "left"}]
    mouse(acts)
    time.sleep(12.5)
    return trace_of()


def main(wait):
    take_lock(wait)
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {}
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(30):
            if last(LP + "return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
                break
            time.sleep(2)
        # a new save flies the intro and gets its first rescue: wait until it is back in the hub with no rescue on screen
        for _ in range(60):
            if last(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)").endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        wings = last(GRANT)
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{wings}:{CASH}') return 1", "Server")
        time.sleep(1.2)
        for key in SETUP:
            studio.run(BUY % key, "Client")
            time.sleep(0.45)
        time.sleep(1)
        rep["setup"] = last(STATE)
        print("setup", rep["setup"], flush=True)

        ui_sweep.set_device("hd_1080", 0, 0, "Client")
        time.sleep(1.5)
        # the setup's cash raises OfferCard's "NEW WINGS!" card; it closes itself in 7.5 s
        print("offer", last(OFFER_GONE), flush=True)
        print("to hut", last(TO_HUT), flush=True)
        attr("QACineFresh", True)
        rep["prompt"] = last(PROMPT)
        if not wait_tree(40):  # the prompt did not open it: open it straight (the arrival is not part of v4)
            rep["prompt"] += " | not opened: QAOpenScreen"
            attr("QAOpenScreen", "SkyTree")
            wait_tree(20)
        print("prompt", rep["prompt"], flush=True)
        time.sleep(3.0)  # the arrival (Part A) and the tree's own opening play out
        rep["arrive marks"] = last(MARKS)
        attr("QACineFresh", False)
        shot("tree_pc")
        rep["tree pc"] = last(STATE)
        rep["limbs pc"] = last(LIMBS)
        print("tree pc", rep["tree pc"], flush=True)
        checks(rep, "pc_open")

        # v4 hover (the real mouse): the node under it lifts, the small card shows, the path from the hub lights up
        last(MOUSE)  # hooks the client's mouse events
        pick = last(HOVER_PICK).split()
        if len(pick) == 4:
            r = mouse_to(float(pick[2]), float(pick[3]))
            # which px the client's mouse events are in: GUI px (the screen less the inset) or the screen's
            rep["mouse space"] = (f"event {r[1]},{r[2]} | screen {r[3]},{r[4]} | inset {r[5]} | Studio's mouse px - event px "
                                  f"{OFFSET[0]:.1f},{OFFSET[1]:.1f}") if r else "?"
            time.sleep(0.4)
            rep["hover pc"] = pick[1] + " " + last(HOVER % pick[1])
            if "tip true" not in rep["hover pc"]:  # the mouse did not reach the client: the seam does what it would
                attr("QASkyTreeHover", pick[1].replace("Node", ":"))
                time.sleep(0.5)
                rep["hover pc"] += " | (seam) " + last(HOVER % pick[1])
            shot("hover_pc")
            print("hover pc", rep["hover pc"], flush=True)
            checks(rep, "pc_hover")
        # v4 wheel (the real mouse): two notches in, then one out, about a point left of the middle
        wheel_anchor(rep, 0.42, 0.55, [{"action": "scrollUp"}, {"action": "wait", "wait_time_ms": 90}, {"action": "scrollUp"}], "wheel in pc")
        wheel_anchor(rep, 0.42, 0.55, [{"action": "scrollDown"}], "wheel out pc")
        # v4 drag (the real mouse): a quick drag 360 px left and let go: the tree flies on (the fling)
        sp = last(SPOT % (0.65, 0.5)).split()
        tr = drag(float(sp[1]), float(sp[2]), -180, 2, 0)
        if tr:
            x0, x1 = tr[0][1], tr[-1][1]
            t_drag = next((t for t, x, _, _ in tr if x <= x0 - 355), None)
            v = [(x - tr[k - 1][1]) / max(t - tr[k - 1][0], 1e-3) for k, (t, x, _, _) in enumerate(tr) if 1 < k < len(tr)]
            rep["drag fling pc"] = (f"view x {x0} to {x1}: {x1 - x0} px for a 360 px drag (top pace {-min(v or [0]):.0f} px/s); " +
                                    (f"still moving {tr[-1][0] - t_drag:.2f} s after the drag's own 360 px, {len(tr)} samples" if t_drag is not None else f"{len(tr)} samples") +
                                    " | " + ";".join(f"{t:.2f}:{x}" for t, x, _, _ in tr[:40]))
        else:
            rep["drag fling pc"] = "no trace"
        print("drag fling pc", rep["drag fling pc"][:500], flush=True)

        # v4 buttons (the real mouse): the whole tree, then zoom in to the top
        fit = button("ZoomFit")
        rep["buttons pc"] = " | ".join(" ".join(button(n)[2:]) if button(n) else n + " none" for n in ("ZoomOut", "ZoomIn", "ZoomFit"))
        print("buttons pc", rep["buttons pc"], flush=True)
        if fit:
            mouse([{"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + fit[0]}, {"action": "wait", "wait_time_ms": 900}])
        time.sleep(0.5)
        shot("zoomed_out_pc")
        rep["zoomed out pc"] = last(STATE) + " | " + last(FITALL)
        print("zoomed out pc", rep["zoomed out pc"], flush=True)
        checks(rep, "pc_zoomed_out")
        # v4 rubber band (the real mouse): all the way out the tree's range is its middle, so a 600 px drag right runs
        # past the edge at once: it follows less and less, and springs back to the middle when let go
        sp = last(SPOT % (0.3, 0.5)).split()
        tr = drag(float(sp[1]), float(sp[2]), 100, 6, 300)
        if tr:
            rep["drag band pc"] = (f"view x {tr[0][1]} -> furthest {max(x for _, x, _, _ in tr)} for a 600 px drag -> "
                                   f"back to {tr[-1][1]} ({len(tr)} samples) | " + ";".join(f"{t:.2f}:{x}" for t, x, _, _ in tr[:40]))
        else:
            rep["drag band pc"] = "no trace"
        print("drag band pc", rep["drag band pc"][:500], flush=True)
        zin = button("ZoomIn")
        if zin:
            for _ in range(4):
                mouse([{"action": "mouseButtonClick", "mouse_button": "left", "instance_path": "game." + zin[0]}, {"action": "wait", "wait_time_ms": 700}])
        rep["zoomed in pc"] = f"view {tree_attr('View')} | zoom in on {button('ZoomIn')[2] if button('ZoomIn') else '?'} | " + last(STATE)
        print("zoomed in pc", rep["zoomed in pc"], flush=True)
        checks(rep, "pc_zoomed_in")
        # v4: 300 frames of pan and zoom at zoom 1 (Studio woken first: a background Studio draws slower)
        attr("QASkyTreeFocus", "")
        attr("QASkyTreeFocus", "Training:3")
        time.sleep(0.8)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        attr("QASkyTreeBench", f"run{int(time.time())}")
        time.sleep(7.5)
        rep["bench pc"] = tree_attr("Bench")
        print("bench pc", rep["bench pc"], flush=True)
        attr("QASkyTreeFocus", "Income:15")
        time.sleep(0.8)
        rep["panned pc"] = last(CENTRED % "IncomeNode15")
        print("panned pc", rep["panned pc"], flush=True)
        attr("QASkyTreeFocus", "")

        # Part E: a buy with the world beat (QACineFresh: the full form; the flash held 6 s so the capture lands on it)
        attr("QACineFresh", True)
        attr("QASkyTreeBeatHold", 6)
        before = last(TOASTS)
        press("Income", 1.2)
        shot("beat_pc")
        # one call from the beat to the window's return, then the quick second buy in one call (MCP calls take 3-5 s;
        # the second press must land under 25 s after the beat)
        back = last(LP + "p:SetAttribute('QACineFresh', false) p:SetAttribute('QASkyTreeBeatHold', 0) "
                         "local function open() local g = p.PlayerGui:FindFirstChild('Screens') return g ~= nil and g:FindFirstChild('Tree', true) ~= nil end "
                         "local t0 = os.clock() repeat task.wait(0.1) until open() or os.clock() - t0 > 40 "
                         "return tostring(open()) .. ' fresh ' .. tostring(p:GetAttribute('QACineFresh')) .. ' | ' .. tostring(p:GetAttribute('QACineMarks'))")
        gap = last(LP + "local m = tostring(p:GetAttribute('QACineMarks')) p:SetAttribute('QASkyTreeBuy', '') task.wait(0.1) "
                        "p:SetAttribute('QASkyTreeBuy', 'Training') "
                        "return string.format('%.1f', os.clock() - (p:GetAttribute('QASkyTreeBeatEnd') or -1e3)) .. ' | ' .. m")
        marks0 = gap.split(" | ", 1)[1] if " | " in gap else ""
        time.sleep(0.3)
        state1 = last(LP + "return tostring(p:GetAttribute('CineState'))")
        time.sleep(1.5)
        marks1 = last(MARKS).split(" | cine", 1)[0]
        rep["beat marks"] = back.split(" | ", 1)[1] if " | " in back else back
        rep["beat"] = f"back {back.split(' | ', 1)[0]} | toasts before {before} after {last(TOASTS)}"
        print("beat", rep["beat marks"], rep["beat"], flush=True)
        rep["in-window"] = (f"pressed {gap.split(' | ', 1)[0]} s after the beat ended | cine just after {state1!r} | "
                            f"new scene {marks1 != marks0} | tree open {last(TREE_OPEN)} | {last(TOASTS)} | {marks1}")
        print("in-window", rep["in-window"], flush=True)
        time.sleep(1.5)
        press("Space", 1.3)
        shot("crown_pc")
        time.sleep(2.0)
        rep["after pc"] = last(STATE) + " | " + last(OVERLAP)
        print("after pc", rep["after pc"], flush=True)

        # v4 room for more: a made-up tree of 100 levels on eight branches (QASkyTreeTest), all of it in view
        attr("QAOpenScreen", "")
        time.sleep(0.8)
        attr("QASkyTreeTest", "big")
        attr("QAOpenScreen", "SkyTree")
        time.sleep(4.5)  # its opening grows 100 levels
        attr("QASkyTreeFocus", "all")
        time.sleep(0.9)
        shot("big_tree_pc")
        rep["big tree pc"] = tree_attr("Layout") + " | " + last(FITALL)
        print("big tree pc", rep["big tree pc"], flush=True)
        checks(rep, "pc_big_tree")
        attr("QASkyTreeFocus", "")
        attr("QAOpenScreen", "")
        time.sleep(0.8)
        attr("QASkyTreeTest", "")

        ui_sweep.set_device("samsung_galaxy_s25_ultra", 0, 0, "Client")
        time.sleep(1.5)
        attr("QAOpenScreen", "SkyTree")
        time.sleep(3.2)
        shot("tree_phone")
        rep["tree phone"] = last(STATE)
        print("tree phone", rep["tree phone"], flush=True)
        checks(rep, "phone_closed")
        # a tap on a node (Pen Income's level 4) slides the card drawer in beside the narrowed tree
        attr("QASkyTreeFocus", "Income:4")
        time.sleep(1.0)
        shot("node_phone")
        rep["node phone"] = last(STATE) + " | " + last(DRAWER)
        print("node phone", rep["node phone"], flush=True)
        checks(rep, "phone_card")
        attr("QASkyTreeFocus", "")
        attr("QASkyTreeTap", "8,8")  # a tap on the bare tree puts the drawer away
        time.sleep(0.8)
        rep["drawer away phone"] = last(DRAWER)
        # v4 buttons on the phone (the QAPress seam: the emulator's clicks miss): the whole tree, then a tap on it
        fit = button("ZoomFit")
        rep["buttons phone"] = " | ".join(" ".join(button(n)[2:]) if button(n) else n + " none" for n in ("ZoomOut", "ZoomIn", "ZoomFit"))
        print("buttons phone", rep["buttons phone"], rep["drawer away phone"], flush=True)
        if fit:
            qa_press(fit[1])
        time.sleep(1.0)
        shot("zoomed_out_phone")
        rep["zoomed out phone"] = last(STATE) + " | " + last(FITALL)
        print("zoomed out phone", rep["zoomed out phone"], flush=True)
        checks(rep, "phone_zoomed_out")
        spot = last(NODE_LOCAL % "TrainingNode6").split()[-1]
        attr("QASkyTreeTap", spot)  # zoomed out, a tap (on Training 6's spot) zooms in toward it
        time.sleep(1.0)
        rep["tap zoom phone"] = tree_attr("View")
        print("tap zoom phone", rep["tap zoom phone"], flush=True)
        zin = button("ZoomIn")
        if zin:
            for _ in range(2):
                qa_press(zin[1])
                time.sleep(0.8)
        rep["zoomed in phone"] = f"view {tree_attr('View')} | " + last(STATE)
        print("zoomed in phone", rep["zoomed in phone"], flush=True)
        checks(rep, "phone_zoomed_in")
        # the phone's buy with the world beat, from the tree as it opens
        attr("QAOpenScreen", "")
        time.sleep(0.8)
        attr("QAOpenScreen", "SkyTree")
        time.sleep(3.0)
        attr("QACineFresh", True)
        attr("QASkyTreeBeatHold", 5)
        press("Luck", 1.2)
        shot("beat_phone")
        back = wait_tree(80)
        time.sleep(0.45)
        rep["beat phone"] = f"back {back} | {last(MARKS)}"
        print("beat phone", rep["beat phone"], flush=True)
        time.sleep(2.2)
        attr("QACineFresh", False)
        attr("QASkyTreeBeatHold", 0)
        attr("QAOpenScreen", "")
        time.sleep(0.6)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:20]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
    finally:
        try:
            studio.run(CAM_FREE, "Client")
            studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        finally:
            print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
            LOCK.rmdir()
            rep["capture seconds"] = SHOT_SECS
            (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


CARDS = [
    ("tree_pc", "v4-tree-pc", "v4 \u00b7 the Sky Tree on PC 16:9 as it opens: a map now: the wheel zooms about the cursor, a drag pans (a fling, a rubber band at the edges), zoom out / in / whole tree buttons in the top bar beside the X"),
    ("hover_pc", "v4-hover-pc", "v4 \u00b7 hover on PC: the node under the mouse lifts off a shadow, a small card beside it shows its name, level, price and change, and its path from the hub lights up gold; a click still puts it on the 3D card"),
    ("zoomed_out_pc", "v4-zoomed-out-pc", "v4 \u00b7 the whole tree (the fit button) on PC: every node in view; zoomed out the small words go and each upgrade's name stands big over its branch"),
    ("big_tree_pc", "v4-big-tree-test", "v4 \u00b7 room for more: a Studio-only test tree of 100 levels on eight made-up branches (twice the real one), laid out by the automatic layout from data alone (0 overlaps, 0 faults), fitted whole"),
    ("tree_phone", "v4-tree-phone", "v4 \u00b7 the Sky Tree on a 20:9 phone as it opens (10 nodes in view, as chosen): pinch zooms, a drag pans, the zoom buttons sit in the top bar; zoomed out, a tap zooms in toward its spot"),
]


def canvas():
    from PIL import Image
    CANVAS.mkdir(parents=True, exist_ok=True)

    def card(src, stem, title):
        im = Image.open(src).convert("RGB")
        im.save(CANVAS / f"{stem}.jpg", quality=88)
        (CANVAS / f"{stem}.json").write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/13-upgrade-hut/{stem}.jpg", "title": title}), encoding="utf-8")

    report = json.loads((OUT / "report.json").read_text(encoding="utf-8")) if (OUT / "report.json").exists() else {}
    for src, stem, title in CARDS:
        if src == "buy_a_pc" and "new scene False" not in str(report.get("in-window", "")):  # (v3: not a v3b card)
            print("skipped", stem, "- that run's second buy did not stay in the window:", report.get("in-window"))
            continue
        if (OUT / f"{src}.png").exists():
            card(OUT / f"{src}.png", stem, title)
    print("canvas cards in", CANVAS)
    if report.get("limbs pc") and (OUT / "tree_pc.png").exists():
        limb_contrast(OUT / "tree_pc.png", report["limbs pc"])


def _lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def _ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def limb_contrast(png, limbs):
    """WCAG contrast of each PETS branch against the panel beside it, read off the capture: the fill at the branch's
    centre line, the rim as the darkest pixel across its edge, the panel a few px past the rim (both sides; the lower
    ratio of the two is printed, a node or a pill beside the branch only raises it)."""
    import math
    from PIL import Image
    im = Image.open(png).convert("RGB")
    rows = limbs.split(";")
    k = im.height / float(rows[0])
    px = lambda x, y: im.getpixel((min(max(int(round(x)), 0), im.width - 1), min(max(int(round(y)), 0), im.height - 1)))
    for row in rows[1:]:
        name, cx, cy, rot, th, rim, alpha = row.split()
        cx, cy, th, rim = float(cx) * k, float(cy) * k, float(th) * k, float(rim) * k
        a = math.radians(float(rot) + 90)
        ux, uy = math.cos(a), math.sin(a)
        fill = px(cx, cy)
        out = []
        for sgn in (1, -1):
            edge = [px(cx + sgn * ux * t, cy + sgn * uy * t) for t in [th / 2 + i * 0.5 for i in range(int(2 * rim) + 4)]]
            dark = min(edge, key=_lum)
            panel = px(cx + sgn * ux * (th / 2 + rim + 5), cy + sgn * uy * (th / 2 + rim + 5))
            out.append((_ratio(fill, panel), _ratio(dark, panel), panel))
        f, _, panel = min(out, key=lambda o: o[0])
        print(f"{name:12s} fill vs panel {f:.2f}, rim vs panel {min(o[1] for o in out):.2f} (fill {fill}, panel {panel}, fill alpha {alpha})")


if __name__ == "__main__":
    canvas() if "--canvas" in sys.argv else main("--wait" in sys.argv)
