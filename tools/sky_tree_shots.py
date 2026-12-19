"""Play captures of the Sky Tree (the upgrade hut beside the Wing Shop, src/client/UI/SkyTreeScreen.luau). Starts and
stops Play itself (refuses if Studio is already playing or qa/.play_lock is held, and holds the lock while it plays;
--wait polls every 20 s until both are free, so it can run in the background while other workers use Play).
A new save first flies the intro; once it is back in the hub the first player gets money (ServerStorage TestWing, the
same wings and Wing Power) and a few levels (HubAction BuyLevel straight through the remote), then:
  PC 16:9    the hut in the hub (its sign, its leaf canopies and the Upgrade prompt), the tree screen (opened by the hut's
             own prompt, so the arrival scene plays first), a node's tip, a buy with the world beat (Part E: the window
             slides aside, the bough flashes on the hut, held so the capture lands on it; the window comes back with the
             bloom), a buy inside the window (under 25 s after the beat: no second beat) and the Pen Space crown
  phone 20:9 the tree screen and a buy with the world beat
UIValidate and the UI probe run on the open tree on both, the HUD toasts are counted round each buy (a Sky Tree buy
shows none), and the session's script errors are listed. Studio's capture tool lands about 3 s after it is called while
other workers share Studio, so the moments worth a picture are held (QASkyTreeBeatHold) and every capture's own time
is in the report.
    python tools/sky_tree_shots.py [--wait]   (writes qa/sky_tree/*.png and qa/sky_tree/report.json)
    python tools/sky_tree_shots.py --canvas   (no Play: copies them to qa/canvas/13-upgrade-hut as v2-* cards with
                                               their json, plus the prop's views)"""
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
# what the tree shows (this runs in its own Lua state: the client's modules are not shared, its GUI is): each twig's
# price, cap and visible node count, and the card
STATE = LP + """local out = { 'money ' .. tostring(p:GetAttribute('Stardust')), 'pens ' .. tostring(p:GetAttribute('MaxPedestals')) }
local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
if tree then
	for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
		local function txt(name)
			local b = tree:FindFirstChild(name .. k)
			local l = b and b:FindFirstChild('Label')
			return if b and b.Visible and l then l.Text else '-'
		end
		local nodes = 0
		for _, c in tree:GetChildren() do
			if c.Visible and string.match(c.Name, '^' .. k .. 'Node%d$') then nodes += 1 end
		end
		table.insert(out, k .. ' ' .. txt('Price') .. ' ' .. txt('Cap') .. ' n' .. nodes)
	end
	table.insert(out, 'layout ' .. tostring(tree:GetAttribute('Layout')))
	for _, n in { 'LadderName', 'Level', 'Change', 'Buy' } do
		local t = g:FindFirstChild(n, true)
		t = t and (t:IsA('TextLabel') and t or t:FindFirstChild('Label'))
		if t then table.insert(out, n .. ' ' .. t.Text) end
	end
end
return table.concat(out, ' | ')"""
# the twigs' plates, prices and caps as drawn: any two of different twigs that overlap on screen
OVERLAP = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local tree = g and g:FindFirstChild('Tree', true)
local boxes, hits = {}, {}
for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
	for _, n in { 'Plate', 'Price', 'Cap' } do
		local b = tree and tree:FindFirstChild(n .. k)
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
        print("tree pc", rep["tree pc"], flush=True)
        checks(rep, "pc_16x9")
        attr("QASkyTreeTip", "")
        attr("QASkyTreeTip", "Training:5")
        time.sleep(0.4)
        shot("tip_pc")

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
    ("hut_pc", "v2-hut-hub-pc", "v2 \u00b7 the Sky Tree in the hub with leaf canopies on its boughs (PC)"),
    ("tree_pc", "v2-tree-pc", "v2 \u00b7 the radial Sky Tree on PC 16:9: a hub, three boughs that fork into five upgrade tiles, each with a short chain of levels (owned, next with its price, locked, +N), and the tilted 3D stat card"),
    ("tip_pc", "v2-tip-pc", "v2 \u00b7 a node's tip: that level's price and change (PC)"),
    ("beat_pc", "v2-beat-pc", "v2 \u00b7 Part E: the world beat, the window aside and the bought bough flashing on the hut (PC, held)"),
    ("return_pc", "v2-return-pc", "v2 \u00b7 Part E: the window back after the beat, the bought upgrade selected at its new level (PC)"),
    ("buy_a_pc", "v2-buy-a-pc", "v2 \u00b7 a quick second buy inside the window (no second beat): Training steps on (PC)"),
    ("crown_pc", "v2-crown-pc", "v2 \u00b7 Part D: Pen Space bought, its twig crowned (PC)"),
    ("after_pc", "v2-after-pc", "v2 \u00b7 the tree after the buys (PC)"),
    ("tree_phone", "v2-tree-phone", "v2 \u00b7 the Sky Tree screen on a 20:9 phone"),
    ("beat_phone", "v2-beat-phone", "v2 \u00b7 Part E on a 20:9 phone: the bough flash (held)"),
    ("buy_phone", "v2-buy-phone", "v2 \u00b7 Part E on a 20:9 phone: back in the window after the beat, at the new level"),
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
        if src == "buy_a_pc" and "new scene False" not in str(report.get("in-window", "")):
            print("skipped", stem, "- that run's second buy did not stay in the window:", report.get("in-window"))
            continue
        if (OUT / f"{src}.png").exists():
            card(OUT / f"{src}.png", stem, title)
    views = ROOT / "qa" / "hub_props" / "HubSkyTree_views.png"
    if views.exists():
        card(views, "v2-prop-views", "v2 \u00b7 the HubSkyTree prop with leaf canopies (Blender views: front, side, back, top)")
    print("canvas cards in", CANVAS)


if __name__ == "__main__":
    canvas() if "--canvas" in sys.argv else main("--wait" in sys.argv)
