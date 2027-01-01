"""Play captures and checks of the two upgrades (2027-01-01: BETTER PEN at the pen's sign, more luck at the Sky Tree; src/client/UI/SkyTreeScreen.luau,
UI/PenBoard.luau, Flight/PenStations.luau, Flight/HubTree.luau). Starts and stops Play itself (refuses if Studio is already playing or
qa/.play_lock is held, and holds the lock while it plays; --wait polls every 20 s until both are free). Play starts on a known save
(ServerStorage TestOldSave): past the intro, with money, no level. Parts, all of them or the named:
  trip     a real click on each offer card: he lands at his pen, which is built, and at the tree, whose window opens
  looks    the tree's window with 0, 3, 8, 12 and 16 levels (QASkyTreeTest: nothing is bought) on 16:9 and on the 20:9 phone
  open     the window opened six times: its longest frame, the time in frames over 25 ms and when those came (s after the call)
  clicks   16:9, Studio's own mouse, films off: how many BuyLevel reach the server and how many levels the tree shows after clicks on a later star,
           the next one, its price and BUY, quick ones, and with no money
  taps     the same with taps on the 20:9 phone
  buy      a buy, one picture every half second; then the window shut and the tree in the hub that has grown
  sign     the pen's sign from close by, and both offer cards, on 16:9 and on the phone
  pen      eight levels of the pen bought at its sign with Studio's own mouse, one picture of every pen, and the building of levels 1 and 2 in steps
  hub      the tree in the hub at levels 1, 2, 4, 8, 12 and 16
UIValidate and the UI probe run on the open tree, and the session's script errors are listed.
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
PARTS = ("trip", "looks", "open", "buy", "clicks", "taps", "sign", "pen", "hub")
PC, PHONE = "hd_1080", "samsung_galaxy_s25_ultra"
RICH = 9_000_000_000_000_000
# the save Play starts on (ProfileManager's Studio seam)
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 20_100, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "Levels": {}}

# the player at the hut's prompt, off the line to the trunk (the server checks the distance of a prompt's use)
TO_HUT = LP + """local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local cf = WC.StationCFrame('SkyTree')
p.Character:PivotTo(CFrame.lookAt((cf * CFrame.new(6, 3.4, -6)).Position, (cf * CFrame.new(0, 3.4, 4)).Position))
task.wait(1.2)
return 'ok'"""
CAM_FREE = ("game:GetService('RunService'):UnbindFromRenderStep('QASkyTreeShot') "
            "workspace.CurrentCamera.CameraType = Enum.CameraType.Custom for _, n in { 'HUD', 'Toasts' } do local g = game:GetService('Players').LocalPlayer.PlayerGui:FindFirstChild(n) if g then g.Enabled = true end end return 1")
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
# what the tree and its card show (this runs in its own Lua state: the client's modules are not shared, its GUI is)
STATE = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
if not tree then return 'shut' end
local out, stars = { 'money ' .. tostring(p:GetAttribute('Stardust')) }, {}
for l = 1, 16 do stars[l] = tostring(tree['Star' .. l]:GetAttribute('State')) .. ' ' .. tree['Star' .. l].Body.Times.Text end
table.insert(out, table.concat(stars, ', '))
for _, n in { 'Next', 'Bought', 'Held' } do table.insert(out, n .. ' ' .. tostring(tree:GetAttribute(n))) end
for _, n in { 'LadderName', 'Now', 'After', 'Line', 'Buy', 'Total' } do
	local t = g:FindFirstChild(n, true)
	t = t and (t:IsA('TextLabel') and t or t:FindFirstChild('Label'))
	if t then table.insert(out, n .. ' ' .. t.Text) end
end
return table.concat(out, ' | ')"""
# every star and the price whole in the window, the smallest star and its number in px, and no star on another or on the price
FITS = LP + """local tree = p.PlayerGui.Screens:FindFirstChild('Tree', true)
local a, s = tree.AbsolutePosition, tree.AbsoluteSize
local all, bad, least, words = {}, {}, 9999, 9999
for l = 1, 16 do table.insert(all, tree['Star' .. l]) least = math.min(least, tree['Star' .. l].AbsoluteSize.X) words = math.min(words, tree['Star' .. l].Body.Times.AbsoluteSize.Y) end
if tree.Price.Visible then table.insert(all, tree.Price) end
for i, c in all do
	local p0, p1 = c.AbsolutePosition, c.AbsolutePosition + c.AbsoluteSize
	if p0.X < a.X - 1 or p0.Y < a.Y - 1 or p1.X > a.X + s.X + 1 or p1.Y > a.Y + s.Y + 1 then table.insert(bad, c.Name .. ' out of view') end
	for j = i + 1, #all do
		local o = all[j]
		local d = (p0 + p1) / 2 - (o.AbsolutePosition + o.AbsoluteSize / 2)
		local room = (c.AbsoluteSize + o.AbsoluteSize) / 2 - c.AbsoluteSize * 0.14 -- a star's own corners are empty
		if (if o.Name == 'Price' then math.abs(d.X) < room.X and math.abs(d.Y) < room.Y and c.ZIndex <= 62 else d.Magnitude < 0.43 * (c.AbsoluteSize.X + o.AbsoluteSize.X)) then table.insert(bad, c.Name .. '/' .. o.Name) end
	end
end
return string.format('FITS %s smallest star %d px, its number %d px high, window %dx%d %s', if #bad == 0 then 'PASS' else 'FAIL', least, words, s.X, s.Y, table.concat(bad, ', '))"""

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


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def probe():
    pr = studio.run(ui_sweep.PROBE, "Client")
    full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-200:]}
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast", "overlaps", "smallTargets", "smallText", "validateSample")}}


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
    rep[f"{label} tree"] = last(FITS)
    p = rep[f"{label} probe"]  # printed: the counts and what lies in this window; the report has all of it
    mine = [s for k, v in p.items() if isinstance(v, list) for s in v if ".Screens." in str(s)] if isinstance(p, dict) else [p]
    print(label, rep[f"{label} validate"], rep[f"{label} tree"], json.dumps(p.get("counts") if isinstance(p, dict) else None), mine, flush=True)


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
def mouse(acts):
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": acts})


def tree_attr(name):
    return last(LP + f"local t = p.PlayerGui.Screens:FindFirstChild('Tree', true) return tostring(t and t:GetAttribute('{name}'))")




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
			for _, s in tree:GetDescendants() do
				if s.Name == 'PopScale' and s.Scale < 0.97 then popped = true note('answered after %.0f ms', (os.clock() - t0) * 1000) break end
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
# a piece of the tree in GUI px
WHERE = LP + """local n = p.PlayerGui.Screens:FindFirstChild('Tree', true):FindFirstChild('%s') or p.PlayerGui.Screens:FindFirstChild('%s', true)
local c = n.AbsolutePosition + n.AbsoluteSize / 2
return string.format('WHERE %%.1f %%.1f', c.X, c.Y)"""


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
    time.sleep(2.4)  # the last buy has been shown
    now, calls, card, presses = heard()
    good = calls == want and now - was == want
    say(rep, label, f"{'PASS' if good else 'FAIL'} {calls} BuyLevel (wanted {want}), {now - was} levels more | {target}| {card} | {presses}")
    return good


def click(n, gap=0):
    return [a for i in range(n) for a in ([{"action": "wait", "wait_time_ms": gap}] if i else []) + [{"action": "mouseButtonClick", "mouse_button": "left"}]]



def series(name, n, gap):
    """n pictures, gap seconds from one to the next"""
    t0 = time.time()
    for k in range(n):
        time.sleep(max(0, t0 + k * gap - time.time()))
        shot(f"{name}_{k}")


def looks(rep):
    for dev, name, levels in ((PC, "pc", (0, 3, 8, 12, 16)), (PHONE, "phone", (0, 3, 8, 12, 16))):
        tree_open(dev, 2.0)
        for n in levels:
            attr("QASkyTreeTest", str(n))
            time.sleep(1.0)
            shot(f"look_{n}_{name}")
            say(rep, f"look {n} {name}", last(STATE))
            checks(rep, f"look {n} {name}")
        say(rep, f"first star {name}", last(LP + """local s = p.PlayerGui.Screens:FindFirstChild('Star1', true)
local at = (s.AbsolutePosition + s.AbsoluteSize / 2 + game:GetService('GuiService'):GetGuiInset()) / workspace.CurrentCamera.ViewportSize
return string.format('MARK %.3f %.3f (SkyTreeScreen play(): where the film of the first visit ends)', at.X, at.Y)"""))
        attr("QASkyTreeTest", "")


def opening(rep):
    ui_sweep.set_device(PC, 0, 0, "Client")
    say(rep, "opening", last(OPENING))


def buy(rep):
    cash(RICH)
    attr("AutoTest", "clip")  # no film comes in between
    tree_open(PC, 2.5)
    press(0)
    series("buy", 5, 0.5)
    time.sleep(1)
    say(rep, "buy", last(STATE))
    shot("bought_pc")
    last(AT_TREE)
    attr("QAOpenScreen", "")
    series("grow", 4, 0.5)
    last(CAM_FREE)
    attr("AutoTest", "")


def clicks(rep, dev="pc"):
    cash(RICH)
    attr("AutoTest", "clip")
    tree_open(PC if dev == "pc" else PHONE, 3.0)
    last(MOUSE if dev == "pc" else HEAR)
    if dev != "pc":  # a tap on the bare tree says where the emulator's taps land
        at = last(LP + "local t = p.PlayerGui.Screens:FindFirstChild('Tree', true) return string.format('%d %d', t.AbsolutePosition.X + 8, t.AbsolutePosition.Y + 8)").split()
        mouse([{"action": "moveTo", "x": float(at[0]), "y": float(at[1])}, {"action": "wait", "wait_time_ms": 200}] + click(1))
        time.sleep(0.6)
        m = re.search(r"[a-z1] (-?\d+),(-?\d+)", heard()[3])
        OFFSET[:] = [float(at[0]) - int(m.group(1)), float(at[1]) - int(m.group(2))]
    real(rep, f"{dev} three clicks on a later star", "Star8", click(3, 120), 0)
    real(rep, f"{dev} one click on the next star", "NextHit", click(1), 1)
    real(rep, f"{dev} one click on its price", "Price", click(1), 1)
    real(rep, f"{dev} three clicks in a row on BUY", "Buy", click(3), 1)
    cash(10)
    real(rep, f"{dev} two clicks with no money", "NextHit", click(2, 120), 0)
    shot(f"short_{dev}")
    say(rep, f"{dev} short", last(STATE))
    attr("QAOpenScreen", "")
    attr("AutoTest", "")


HOLD = """local R = game:GetService('RunService') R:UnbindFromRenderStep('QASkyTreeShot')
R:BindToRenderStep('QASkyTreeShot', Enum.RenderPriority.Last.Value + 1, function()
	workspace.CurrentCamera.CameraType, workspace.CurrentCamera.CFrame, workspace.CurrentCamera.FieldOfView = Enum.CameraType.Scriptable, %s, 60
end)
return 'ok'"""
BARE = "for _, n in { 'HUD', 'Toasts' } do local g = p.PlayerGui:FindFirstChild(n) if g then g.Enabled = false g:GetPropertyChangedSignal('Enabled'):Connect(function() if workspace.CurrentCamera.CameraType == Enum.CameraType.Scriptable then g.Enabled = false end end) end end "
AT_SIGN = LP + "local b = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')].PenSign.Board " + HOLD % "CFrame.lookAt((b.CFrame * CFrame.new(1.5, 0.6, -11)).Position, b.Position + Vector3.new(0, 1.2, 0))"
AT_TREE = LP + BARE + "local S = require(game:GetService('ReplicatedStorage').Config.WorldConfig).StationCFrame('SkyTree') " + HOLD % "CFrame.lookAt(S * Vector3.new(3, 6.5, -20), S * Vector3.new(0, 7.5, 4))"
AT_PEN = LP + BARE + "local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) local S = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) " + HOLD % "CFrame.lookAt(S * Vector3.new(6, 17, -46), S * Vector3.new(0, 2, 0))"
TO_SIGN = LP + "local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) local S = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) p.Character:PivotTo(CFrame.lookAt(S * Vector3.new(2.5, 5, -29), S * Vector3.new(0, 5, 0))) return 'ok'"
OFFER = LP + """for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'OfferCard' and d:IsA('GuiObject') then local b = d.Body
return b.Title.Text .. ' | ' .. b.Line.Text .. ' | ' .. b.Price.Text .. ' | ' .. b.Teleport.Label.Text end end return 'no card'"""
SIGN = LP + "local f = p.PlayerGui:FindFirstChild('PenBoard' .. p:GetAttribute('AssignedPlotIndex')):FindFirstChild('Face') return f.Title.Text .. ' | ' .. f.Value.Text .. ' | ' .. f.Price.Label.Text"


def sign(rep):
    cash(20_100)
    attr("QAOpenScreen", "")
    last(TO_SIGN)
    last(AT_SIGN)
    for dev, name in ((PC, "pc"), (PHONE, "phone")):
        ui_sweep.set_device(dev, 0, 0, "Client")
        attr("QAOffer", "")
        time.sleep(1.2)
        shot(f"sign_{name}")
        say(rep, f"sign {name}", last(SIGN))
        for kind in ("Income", "Luck"):
            attr("QAOffer", kind)
            time.sleep(1.5)
            shot(f"offer_{kind}_{name}")
            say(rep, f"offer {kind} {name}", last(OFFER))
    attr("QAOffer", "")
    last(CAM_FREE)


CARD_AT = LP + """for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'OfferCard' and d:IsA('GuiObject') then local b = d.Body.Teleport
return string.format('AT %.1f %.1f', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2) end end"""
WHERE_HE_IS = LP + """local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) local at = p.Character.PrimaryPart.Position
local g = p.PlayerGui:FindFirstChild('Screens')
return string.format('%.0f from his sign, %.0f from the tree, tree window %s', (at - W.PenSignAt(p:GetAttribute('AssignedPlotIndex')).Position).Magnitude, (at - W.Hub.SkyTree).Magnitude, tostring(g ~= nil and g:FindFirstChild('Tree', true) ~= nil))"""


def trip(rep):
    """a real click on each offer card: it takes him to his pen and the pen is built, or to the tree and its window opens"""
    cash(20_100)
    attr("AutoTest", "clip")
    attr("QAOpenScreen", "")
    last(LP + "p.Character:PivotTo(CFrame.new(0, 5, -50)) return 1")
    ui_sweep.set_device(PC, 0, 0, "Client")
    last(MOUSE)
    for kind in ("Income", "Luck"):
        attr("QAOffer", kind)
        time.sleep(1.5)
        was = last(PEN, "Server")
        at = last(CARD_AT).split()
        mouse_to(float(at[1]), float(at[2]))
        mouse([{"action": "moveTo", "x": AT[0], "y": AT[1]}, {"action": "wait", "wait_time_ms": 200}] + click(1))
        attr("QAOffer", "")
        if kind == "Income":
            series("trip", 6, 0.6)
        time.sleep(3)
        shot(f"trip_{kind}")
        say(rep, f"trip {kind}", f"pen {was} -> {last(PEN, 'Server')} | {last(WHERE_HE_IS)}")
    attr("QAOpenScreen", "SkyTree")  # (the card opened it, not this seam)
    attr("QAOpenScreen", "")
    attr("AutoTest", "")


PEN = """local p = game:GetService('Players'):GetPlayers()[1] return tostring(workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]:GetAttribute('PenLevel')) .. ' bag ' .. tostring(p:GetAttribute('BagCapacity')) .. ' spaces ' .. tostring(p:GetAttribute('MaxPedestals'))"""


def pen(rep):
    """every level of the pen, bought at its sign by a press of its prompt"""
    for pet in ("CloudPuppy:Big", "WindBunny:Normal", "MoonRabbit:Normal"):
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestPet', '{pet}') task.wait(0.5) return 1", "Server")
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestPet', nil) return 1", "Server")
    last(LP + "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('PlaceBest') return 1")
    cash(RICH)
    attr("QAOpenScreen", "")
    attr("AutoTest", "clip")
    ui_sweep.set_device(PC, 0, 0, "Client")
    last(TO_SIGN)
    last(AT_PEN)
    time.sleep(2)
    shot("pen_0")
    for n in range(1, 9):
        say(rep, f"pen {n} sign", last(SIGN))
        last(LP + """local d = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')].PenSignPrompt.Prompt d:InputHoldBegin() task.wait(0.1) d:InputHoldEnd() return 'pressed'""")
        if n <= 2:
            series(f"build_{n}", 6, 0.4)
        time.sleep(3)
        shot(f"pen_{n}")
        say(rep, f"pen {n}", last(PEN, "Server"))
    last(CAM_FREE)
    attr("AutoTest", "")


def hub(rep):
    cash(RICH)
    attr("QAOpenScreen", "")
    last(TO_HUT)
    last(AT_TREE)
    for n in range(1, 17):
        last(LP + "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('BuyLevel', { Key = 'Luck' }) task.wait(2.5) return 1")
        if n in (1, 2, 4, 8, 12, 16):
            shot(f"hub_{n}")
    last(CAM_FREE)


RUN = {"looks": looks, "open": opening, "buy": buy, "clicks": clicks, "taps": lambda r: clicks(r, "phone"), "sign": sign, "trip": trip, "pen": pen, "hub": hub}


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
    broke = []
    try:
        play(SAVE)
        try:
            wake()
            broke = captures(rep, [p for p in PARTS if p in want])
        finally:
            stop(rep, "errors")
    finally:
        LOCK.rmdir()
        REPORT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if broke:
        sys.exit("broke off: " + ", ".join(broke))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--wait"]
    bad = [a for a in args if a not in PARTS]
    if bad:
        sys.exit(f"no part {bad}: {' '.join(PARTS)}")
    main(args or list(PARTS), "--wait" in sys.argv)
