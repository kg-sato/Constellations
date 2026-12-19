"""Play captures of the Sky Tree (the upgrade hut beside the Wing Shop, src/client/UI/SkyTreeScreen.luau). Starts and
stops Play itself (refuses if Studio is already playing or qa/.play_lock is held, and holds the lock while it plays;
--wait polls every 20 s until both are free, so it can run in the background while other workers use Play).
A new save first flies the intro; once it is back in the hub the first player gets money (ServerStorage TestWing, the
same wings and Wing Power) and a few levels (HubAction BuyLevel straight through the remote), then:
  PC 16:9    the hut in the hub (its sign, its leaf canopies and the Upgrade prompt), the tree screen (opened by the hut's
             own prompt, so the arrival scene plays first), v3: the whole tree zoomed out and a far branch (QASkyTreeFocus),
             a buy with the world beat (Part E: the window slides aside, the bough flashes on the hut, held so the capture
             lands on it; the window comes back with the bloom), a buy inside the window (under 25 s after the beat: no
             second beat) and the Pen Space crown
  phone 20:9 the tree screen, v3b: a node tapped (QASkyTreeFocus) so the card drawer slides in, and a buy with the
             world beat
v3b also reads where the PETS (violet) branches are drawn on PC and measures them in the PC capture against the panel
beside them (WCAG contrast of the limb's fill and its rim; --canvas prints it).
UIValidate and the UI probe run on the open tree on both, the HUD toasts are counted round each buy (a Sky Tree buy
shows none), and the session's script errors are listed. Studio's capture tool lands about 3 s after it is called while
other workers share Studio, so the moments worth a picture are held (QASkyTreeBeatHold) and every capture's own time
is in the report.
    python tools/sky_tree_shots.py [--wait]   (writes qa/sky_tree/*.png and qa/sky_tree/report.json)
    python tools/sky_tree_shots.py --canvas   (no Play: copies them to qa/canvas/13-upgrade-hut as v3b-* cards with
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
# the hut from the plaza's east side, the player at its prompt but off the camera's line to the trunk (the hub camera
# is held after everything else)
HUT_CAM = LP + """local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig)
local cf = WC.StationCFrame('SkyTree')
p.Character:PivotTo(CFrame.lookAt((cf * CFrame.new(6, 3.4, -6)).Position, (cf * CFrame.new(0, 3.4, 4)).Position))
task.wait(1.2)
local cam = workspace.CurrentCamera
local shot = CFrame.lookAt((cf * CFrame.new(-13, 9, -27)).Position, (cf * CFrame.new(0, 7.5, 3)).Position)
local rs = game:GetService('RunService')
pcall(function() rs:UnbindFromRenderStep('QASkyTreeShot') end)
rs:BindToRenderStep('QASkyTreeShot', Enum.RenderPriority.Last.Value + 10, function()
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = shot
end)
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
        # the setup's cash raises OfferCard's "NEW WINGS!" card over the hut's sign (run 4); it closes itself in 7.5 s
        print("hut", last(OFFER_GONE), "|", last(HUT_CAM), flush=True)
        time.sleep(1.4)
        shot("hut_pc")
        studio.run(CAM_FREE, "Client")
        time.sleep(0.8)
        attr("QACineFresh", True)
        rep["prompt"] = last(PROMPT)
        print("prompt", rep["prompt"], flush=True)
        wait_tree(40)
        time.sleep(3.0)  # the arrival (Part A, unchanged since v1) and the tree's own opening play out
        rep["arrive marks"] = last(MARKS)
        print("arrive", rep["arrive marks"], flush=True)
        shot("tree_pc")
        rep["tree pc"] = last(STATE)
        rep["limbs pc"] = last(LIMBS)
        print("tree pc", rep["tree pc"], flush=True)
        checks(rep, "pc_16x9")
        # v3: the whole tree zoomed out, then a far branch (Income's top level) glided into view
        attr("QASkyTreeFocus", "")
        attr("QASkyTreeFocus", "all")
        time.sleep(0.6)
        shot("overview_pc")
        rep["overview pc"] = last(STATE)
        print("overview pc", rep["overview pc"], flush=True)
        attr("QASkyTreeFocus", "Income:15")
        time.sleep(0.8)
        shot("panned_pc")
        rep["panned pc"] = last(STATE) + " | " + last(CENTRED % "IncomeNode15")
        print("panned pc", rep["panned pc"], flush=True)
        attr("QASkyTreeFocus", "")

        # Part E: a buy with the world beat (QACineFresh: the full form; the flash held 6 s so the capture lands on it)
        attr("QASkyTreeBeatHold", 6)
        before = last(TOASTS)
        press("Income", 1.2)
        shot("beat_pc")
        # From here to the quick second buy is one call and one capture: MCP calls took 3-5 s each in runs 4 and 5, and
        # the dozen calls in between put the second press 34 s after the beat, past the 25 s rule (a scene, correctly).
        # This call clears the beat's flags (the beat read them when it started) and waits in Studio for the window
        back = last(LP + "p:SetAttribute('QACineFresh', false) p:SetAttribute('QASkyTreeBeatHold', 0) "
                         "local function open() local g = p.PlayerGui:FindFirstChild('Screens') return g ~= nil and g:FindFirstChild('Tree', true) ~= nil end "
                         "local t0 = os.clock() repeat task.wait(0.1) until open() or os.clock() - t0 > 40 "
                         "return tostring(open()) .. ' fresh ' .. tostring(p:GetAttribute('QACineFresh')) .. ' | ' .. tostring(p:GetAttribute('QACineMarks'))")
        shot("return_pc")
        # the quick second buy, pressed inside one call that reports the client's own gap since the beat ended
        gap = last(LP + "local m = tostring(p:GetAttribute('QACineMarks')) p:SetAttribute('QASkyTreeBuy', '') task.wait(0.1) "
                        "p:SetAttribute('QASkyTreeBuy', 'Training') "
                        "return string.format('%.1f', os.clock() - (p:GetAttribute('QASkyTreeBeatEnd') or -1e3)) .. ' | ' .. m")
        marks0 = gap.split(" | ", 1)[1] if " | " in gap else ""
        time.sleep(0.3)
        state1 = last(LP + "return tostring(p:GetAttribute('CineState'))")
        shot("buy_a_pc")
        marks1 = last(MARKS).split(" | cine", 1)[0]
        rep["beat marks"] = back.split(" | ", 1)[1] if " | " in back else back
        rep["beat"] = f"back {back.split(' | ', 1)[0]} | toasts before {before} after {last(TOASTS)}"
        print("beat", rep["beat marks"], rep["beat"], flush=True)
        rep["in-window"] = (f"pressed {gap.split(' | ', 1)[0]} s after the beat ended | cine just after {state1!r} | "
                            f"new scene {marks1 != marks0} | tree open {last(TREE_OPEN)} | {last(TOASTS)} | {marks1}")
        print("in-window", rep["in-window"], flush=True)
        time.sleep(2.2)
        press("Space", 1.3)
        shot("crown_pc")
        time.sleep(2.5)
        shot("after_pc")
        rep["after pc"] = last(STATE) + " | " + last(OVERLAP)
        print("after pc", rep["after pc"], flush=True)

        attr("QAOpenScreen", "")
        time.sleep(0.8)
        ui_sweep.set_device("samsung_galaxy_s25_ultra", 0, 0, "Client")
        time.sleep(1.5)
        attr("QAOpenScreen", "SkyTree")
        time.sleep(3.2)
        shot("tree_phone")
        rep["tree phone"] = last(STATE)
        print("tree phone", rep["tree phone"], flush=True)
        checks(rep, "phone_20x9")
        # v3b: a tap on a node (Pen Income's next level) slides the card drawer in beside the narrowed tree
        attr("QASkyTreeFocus", "")
        attr("QASkyTreeFocus", "Income:4")
        time.sleep(1.0)
        shot("node_phone")
        rep["node phone"] = last(STATE)
        print("node phone", rep["node phone"], flush=True)
        checks(rep, "phone_card")
        attr("QASkyTreeFocus", "")
        attr("QACineFresh", True)
        attr("QASkyTreeBeatHold", 5)
        press("Luck", 1.2)
        shot("beat_phone")
        back = wait_tree(80)
        time.sleep(0.45)
        shot("buy_phone")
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
    ("tree_pc", "v3b-tree-pc", "v3b \u00b7 the Sky Tree on PC 16:9 as it opens: the tree fills the whole panel and fades softly into it at the edges, PETS branches lilac with a dark rim, the 3D card beside the panel"),
    ("tree_phone", "v3b-tree-phone", "v3b \u00b7 the Sky Tree on a 20:9 phone as it opens: no card beside the panel, the tree fills the window (44 px taps), opened where it shows the most levels round the next one"),
    ("node_phone", "v3b-node-phone", "v3b \u00b7 a node tapped on a 20:9 phone: the card drawer slides in beside the tree (Pen Income level 4 with its price); a tap on the bare tree slides it away"),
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
