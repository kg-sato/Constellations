"""Play captures of the Sky Tree (the upgrade hut beside the Wing Shop, src/client/UI/SkyTreeScreen.luau). Starts and
stops Play itself (refuses if Studio is already playing or qa/.play_lock is held, and holds the lock while it plays).
A new save first flies the intro; once it is back in the hub the first player gets money (ServerStorage TestWing, the
same wings and Wing Power) and a few levels (HubAction BuyLevel straight through the remote), then:
  PC 16:9    the hut in the hub (its sign and prompt), the arrival scene (the hut's own prompt), the tree screen, a
             node's tip, one buy (the light run and the bloom) and the Pen Space crown
  phone 20:9 the tree screen and one buy
UIValidate and the UI probe run on the open tree on both, and the session's script errors are listed.
    python tools/sky_tree_shots.py            (writes qa/sky_tree/*.png and qa/sky_tree/report.json)
    python tools/sky_tree_shots.py --canvas   (no Play: copies them to qa/canvas/13-upgrade-hut as v1-* cards with
                                               their json, plus the hub blueprint and the prop's views)"""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "sky_tree"
LOCK = ROOT / "qa" / ".play_lock"
CANVAS = ROOT / "qa" / "canvas" / "13-upgrade-hut"
LP = "local p = game:GetService('Players').LocalPlayer "
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
# the levels bought before the captures and the money they leave: 46,000 - 8,250 (these) - 6,000 (Income 3, filmed)
# - 20,000 (Pen Space, filmed) = 11,750, so the next Training (9K) and Luck (5K) show lime prices, Income (22K) and
# Bag (15K) red ones
SETUP = ["Training", "Training", "Training", "Income", "Income", "Luck", "Bag"]
CASH = 46000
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
local shot = CFrame.lookAt((cf * CFrame.new(-13, 8.5, -27)).Position, (cf * CFrame.new(0, 7, 3)).Position)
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
# what the tree shows (this runs in its own Lua state: the client's modules are not shared, its GUI is)
STATE = LP + """local out = { 'money ' .. tostring(p:GetAttribute('Stardust')), 'pens ' .. tostring(p:GetAttribute('MaxPedestals')) }
local g = p.PlayerGui:FindFirstChild('Screens')
if g and g:FindFirstChild('Tree', true) then
	for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
		local b = g:FindFirstChild('Price' .. k, true)
		local l = b and b:FindFirstChild('Label')
		table.insert(out, k .. ' ' .. (if b and b.Visible and l then l.Text else '-'))
	end
	for _, n in { 'LadderName', 'Level', 'Change', 'Buy' } do
		local t = g:FindFirstChild(n, true)
		t = t and (t:IsA('TextLabel') and t or t:FindFirstChild('Label'))
		if t then table.insert(out, n .. ' ' .. t.Text) end
	end
end
return table.concat(out, ' | ')"""

# the price bubbles as drawn: any two that overlap on screen (tools check for SkyTreeScreen's placePrices)
OVERLAP = LP + """local g = p.PlayerGui:FindFirstChild('Screens')
local boxes, hits = {}, {}
for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do
	local b = g and g:FindFirstChild('Price' .. k, true)
	if b and b.Visible then table.insert(boxes, { k, b.AbsolutePosition, b.AbsoluteSize }) end
end
for i = 1, #boxes do
	for j = i + 1, #boxes do
		local a, c = boxes[i], boxes[j]
		if a[2].X < c[2].X + c[3].X and c[2].X < a[2].X + a[3].X and a[2].Y < c[2].Y + c[3].Y and c[2].Y < a[2].Y + a[3].Y then
			table.insert(hits, a[1] .. '/' .. c[1])
		end
	end
end
local tree = g and g:FindFirstChild('Tree', true)
return 'PRICE_OVERLAP ' .. #hits .. ' of ' .. #boxes .. ' ' .. table.concat(hits, ',') .. ' | nudged ' .. tostring(tree and tree:GetAttribute('PriceNudged'))"""


def attr(name, value):
    v = f"'{value}'" if isinstance(value, str) else str(value)
    studio.run(LP + f"p:SetAttribute('{name}', {v}) return 1", "Client")


def last(code, dm="Client"):
    lines = studio.run(code, dm).strip().splitlines()
    return lines[-1] if lines else ""


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def probe():
    pr = studio.run(ui_sweep.PROBE, "Client")
    full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-200:]}
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast")}}


def press(key, wait):
    attr("QASkyTreeBuy", "")
    attr("QASkyTreeBuy", key)
    time.sleep(wait)


def checks(rep, label):
    rep[f"{label} validate"] = last(VALIDATE)
    rep[f"{label} probe"] = probe()
    rep[f"{label} prices"] = last(OVERLAP)
    print(label, rep[f"{label} validate"], rep[f"{label} prices"], json.dumps(rep[f"{label} probe"]), flush=True)


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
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
        print("hut", last(HUT_CAM), flush=True)
        time.sleep(1.4)
        shot("hut_pc")
        studio.run(CAM_FREE, "Client")
        time.sleep(0.8)
        attr("QACineFresh", True)
        rep["prompt"] = last(PROMPT)
        print("prompt", rep["prompt"], flush=True)
        shot("arrive_a_pc")  # a capture takes about 0.7 s: these land near A2 (the touch) and A3 (the climb)
        shot("arrive_b_pc")
        for _ in range(20):
            if last(TREE_OPEN).endswith("true"):
                break
            time.sleep(0.3)
        shot("intro_pc")
        rep["marks"] = last(LP + "return tostring(p:GetAttribute('QACineMarks'))")
        print("scene marks", rep["marks"], flush=True)
        time.sleep(2.0)
        shot("tree_pc")
        rep["tree pc"] = last(STATE)
        print("tree pc", rep["tree pc"], flush=True)
        checks(rep, "pc_16x9")
        attr("QASkyTreeTip", "")
        attr("QASkyTreeTip", "Training:6")
        time.sleep(0.4)
        shot("tip_pc")
        press("Income", 0.3)
        shot("buy_a_pc")
        time.sleep(0.25)
        shot("buy_b_pc")
        time.sleep(2.2)
        press("Space", 1.15)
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
        time.sleep(3.0)
        shot("tree_phone")
        checks(rep, "phone_20x9")
        press("Luck", 0.45)
        shot("buy_phone")
        time.sleep(2.2)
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
            (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


CARDS = [
    ("hut_pc", "v1-hut-hub-pc", "v1 \u00b7 the Sky Tree in the hub, beside the Wing Shop, with its sign and the Upgrade prompt (PC)"),
    ("arrive_a_pc", "v1-arrive-a-pc", "v1 \u00b7 Part A: arriving at the tree, the hand to the rune (PC, Play)"),
    ("arrive_b_pc", "v1-arrive-b-pc", "v1 \u00b7 Part A: arriving at the tree, the light climbs to the crown (PC, Play)"),
    ("intro_pc", "v1-intro-pc", "v1 \u00b7 Part B: the tree grows in, group by group (PC)"),
    ("tree_pc", "v1-tree-pc", "v1 \u00b7 the Sky Tree screen on PC 16:9 (glass look)"),
    ("tip_pc", "v1-tip-pc", "v1 \u00b7 a node's tip: that level's price and change (PC)"),
    ("buy_a_pc", "v1-buy-a-pc", "v1 \u00b7 Part C: a buy, the light runs up the twig (PC)"),
    ("buy_b_pc", "v1-buy-b-pc", "v1 \u00b7 Part C: a buy, the node blooms and its value counts up (PC)"),
    ("crown_pc", "v1-crown-pc", "v1 \u00b7 Part D: Pen Space bought, its twig crowned (PC)"),
    ("tree_phone", "v1-tree-phone", "v1 \u00b7 the Sky Tree screen on a 20:9 phone"),
    ("buy_phone", "v1-buy-phone", "v1 \u00b7 a buy on a 20:9 phone"),
]


def canvas():
    from PIL import Image
    CANVAS.mkdir(parents=True, exist_ok=True)

    def card(src, stem, title):
        im = Image.open(src).convert("RGB")
        im.save(CANVAS / f"{stem}.jpg", quality=88)
        (CANVAS / f"{stem}.json").write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/13-upgrade-hut/{stem}.jpg", "title": title}), encoding="utf-8")

    for src, stem, title in CARDS:
        if (OUT / f"{src}.png").exists():
            card(OUT / f"{src}.png", stem, title)
    views = ROOT / "qa" / "hub_props" / "HubSkyTree_views.png"
    if views.exists():
        card(views, "v1-prop-views", "v1 \u00b7 the HubSkyTree prop (Blender views: front, side, back, top)")
    blueprint = CANVAS / "hub_blueprint_after.png"
    if blueprint.exists():
        (CANVAS / "hub_blueprint_after.json").write_text(json.dumps(
            {"kind": "capture", "path": "qa/canvas/13-upgrade-hut/hub_blueprint_after.png",
             "title": "v1 \u00b7 hub blueprint with the Sky Tree (tools/hub_layout_check.py, all checks PASS)"}), encoding="utf-8")
    print("canvas cards in", CANVAS)


if __name__ == "__main__":
    canvas() if "--canvas" in sys.argv else main()
