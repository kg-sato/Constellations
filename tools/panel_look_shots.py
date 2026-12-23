"""Coordinator only (starts and stops Play; Studio must be in Edit): the window-chrome looks of UITheme.Looks side by side.
Grants test pets, then for each look sets the client's QAPanelLook attribute (UITheme.setLook) and captures Shop, Pets
(Prism Fox picked) and Daily on PC 16:9; probes every screen (UIValidate + tools/gates/ui_probe.luau) in the "before"
look and the default one on PC and phone 20:9, captures the default on the phone and the other windows and the section
popup on PC, and lists the session's script errors. Holds qa/.play_lock while it plays.
    python tools/panel_look_shots.py            (writes qa/panel_look/*.png and qa/panel_look/report.json)
    python tools/panel_look_shots.py --canvas   (no Play: copies them to qa/canvas/14-panel-look as v1-<variant>-* cards
                                                 with their json and a before-after jpg)
Day 25, the slab look (v3): every window, the section popup and the HUD in "slab" on PC 16:9 and phone 20:9, probes of
"glass" too (the hits it already had), glass captures of Shop / Pets / Daily on PC, the Settings list scrolled by the
wheel, a drag and CanvasPosition, and each window's rect (the world round it is measured against TSR-02's dimmed world).
    python tools/panel_look_shots.py --v3            (writes qa/panel_look/v3/*.png and report.json)
    python tools/panel_look_shots.py --v3 --canvas   (no Play: v3-<screen>-pc / -phone, v3-<screen>-vs-glass (Pets, Shop,
                                                      Daily) and v3-<screen>-vs-tsr02 (Shop, Pets) cards in 14-panel-look)
v4 (2026-12-19): the stat card's depth, the Index card on it and the rarity halo (Kit.halo), with a bag full of
Legendary-and-up pets; the frame time of that Pets grid with the halos moving and held still (QAHaloCap 0).
    python tools/panel_look_shots.py --v4 [--only Pets,Index,...,Perf] [--ship ScreenKit,PetsScreen,...]
    python tools/panel_look_shots.py --v4 --canvas   (no Play: 14-panel-look v4-*, 5-index v5-*, 3-pets-screen v6-*)"""
import json, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "panel_look"
LOCK = ROOT / "qa" / ".play_lock"
LOOKS = ["tsr", "glass", "sky", "dusk"]  # tsr = the before
DEFAULT = "glass"  # = UITheme.PANEL_LOOK
CANVAS = ROOT / "qa" / "canvas" / "14-panel-look"
VARIANT = {"glass": "a", "sky": "b", "dusk": "c"}
NOTE = {"glass": "frosted sky glass, 30 % see-through", "sky": "bright sky blue, opaque", "dusk": "royal blue, 10 % see-through"}
SCREENS = ["Shop", "Pets", "Daily", "Index", "Gifts", "Wings", "Settings"]
PETS = ["SkyChick:Normal", "SkyChick:Normal:Golden", "PrismFox:Massive", "StormDragon:Normal:Rainbow", "ThunderOwl:Colossal",
        "SkyChick:Massive:Diamond", "RainbowPegasus:Normal:Cosmic", "SparkWolf:Normal", "LightningGriffin:Colossal:Golden", "BalloonPiglet:Massive:Ruby"]
LP = "local p = game:GetService('Players').LocalPlayer "
GRANT = """local SS = game:GetService('ServerStorage')
for _, id in game:GetService('HttpService'):JSONDecode('%s') do
  SS:SetAttribute('TestPet', '') task.wait(0.05)
  SS:SetAttribute('TestPet', id) task.wait(0.15)
end
SS:SetAttribute('TestPet', '')
return 'GRANTED'"""
VALIDATE = LP + """local V = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)
local out = {}
for _, n in { 'Screens', 'RevealUI', 'HUD' } do
  local g = p.PlayerGui:FindFirstChild(n)
  if g then local bad = V(g) table.insert(out, n .. ' ' .. #bad .. (bad[1] and (' first: ' .. bad[1]) or '')) end
end
return 'VALIDATE ' .. table.concat(out, ' | ')"""
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)


def attr(name, value):
    v = f"'{value}'" if isinstance(value, str) else str(value)
    studio.run(LP + f"p:SetAttribute('{name}', {v}) return 1", "Client")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def probe():
    pr = studio.run(ui_sweep.PROBE, "Client")
    full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-200:]}
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast", "validateSample", "overlaps", "smallTargets")}}


def open_screen(scr, wait=2.2):
    attr("QAOpenScreen", "")
    time.sleep(0.4)
    attr("QAOpenScreen", scr)
    time.sleep(wait)
    if scr == "Pets":
        attr("QAPetSelect", "")
        attr("QAPetSelect", "PrismFox")
        time.sleep(1.8)
    if scr == "SkyTree":  # its card turns in at the end of the tree's grow-in (about 3 s on a phone)
        time.sleep(2.5)


RECT = LP + """local s = p.PlayerGui:FindFirstChild('Screens') local w = s and s:FindFirstChild('Window', true)
local v = workspace.CurrentCamera.ViewportSize local i = game:GetService('GuiService'):GetGuiInset()
if not w then return 'RECT none' end
local f = math.floor
return string.format('RECT %d %d %d %d %d %d %d', f(w.AbsolutePosition.X), f(w.AbsolutePosition.Y + i.Y), f(w.AbsoluteSize.X), f(w.AbsoluteSize.Y), f(v.X), f(v.Y), f(i.Y))"""
# Day 25 (owner: "The TSR text have a subtle glow"): the text blocks of the three biggest words in the open window (not its
# title, which sits on the dark world), for the halo crops beside TSR-02's
LABELS = LP + """local s = p.PlayerGui:FindFirstChild('Screens') local i = game:GetService('GuiService'):GetGuiInset()
local v = workspace.CurrentCamera.ViewportSize local f = math.floor local list = {}
local function shown(g) while g and g:IsA('GuiObject') do if not g.Visible then return false end g = g.Parent end return true end
for _, d in (s and s:GetDescendants() or {}) do
	if d:IsA('TextLabel') and #d.ContentText >= 3 and d.TextTransparency < 1 and not d:GetAttribute('TextGlow') and d.Name ~= 'Fill' and d.Name ~= 'Title' and not d.Name:find('Shadow') and shown(d) then
		local tb, a, z = d.TextBounds, d.AbsolutePosition, d.AbsoluteSize
		local x = if d.TextXAlignment == Enum.TextXAlignment.Left then a.X elseif d.TextXAlignment == Enum.TextXAlignment.Right then a.X + z.X - tb.X else a.X + (z.X - tb.X) / 2
		local y = a.Y + (z.Y - tb.Y) / 2 + i.Y
		if x > 0 and y > 0 and x + tb.X < v.X and y + tb.Y < v.Y + i.Y then
			table.insert(list, { math.sqrt(tb.X * tb.Y / (0.66 * math.max(#d.ContentText, 1))), string.format('%d,%d,%d,%d', f(x), f(y), f(tb.X), f(tb.Y)) })
		end
	end
end
table.sort(list, function(a, b) return a[1] > b[1] end)
local out = {}
for k = 1, math.min(3, #list) do table.insert(out, list[k][2]) end
return 'LABELS ' .. f(v.X) .. ' ' .. table.concat(out, ' ')"""
# Day 25 (owner: "The shadows and buttons for the layout of the 3D menu arent aligned. This was a issue witht the pets
# menu too"). AbsolutePosition includes the turn of a turned ancestor (measured: a side 27.6 px under a card turned
# 3.7 degrees read 1.8 px to one side), so every offset is turned back into the face's own frame first. LAYERS: every
# face with a side or a shadow beside it (attribute SlabFace / SlabLayer: the stat card, the window slab) has the same
# turn, width, height and centre as them, only lower ("down", px). SOFT: blurred shadows (UITheme.shadow) share their
# box's turn and centre. POKE: on the stat card everything but the pet (and the light behind it, "decor") stays inside
# the face's bevel, outlines included; margin L / R = the gap left and right of all of it.
# v4 (owner: "our pets menu no longer really looks 3D it just looks tilted?"): the side is a stack of copies, each
# declaring its step (attribute SlabStep, the turned frame's Scale): cx and dy are then the error against that step,
# "steps" counts them and "back" is the back copy's drop in px; the soft shadow under the back copy declares its step
# too. Images in a "Decor" frame (Kit.halo, the light behind a pet) may cross the bevel: their worst is "halo".
CARDCHECK = LP + """local s = p.PlayerGui:FindFirstChild('Screens') local i = game:GetService('GuiService'):GetGuiInset()
local v = workspace.CurrentCamera.ViewportSize local out = {}
local function r1(x) return math.floor(x * 10 + 0.5) / 10 end
local function shown(g) while g and g:IsA('GuiObject') do if not g.Visible then return false end g = g.Parent end return true end
local function px(st, g) if st.StrokeSizingMode == Enum.StrokeSizingMode.FixedSize then return st.Thickness end return st.Thickness * math.min(g.AbsoluteSize.X, g.AbsoluteSize.Y) end
local function ctr(g) return g.AbsolutePosition + g.AbsoluteSize / 2 end
local function rot(q, deg) local r = math.rad(deg) local cs, sn = math.cos(r), math.sin(r) return Vector2.new(q.X * cs - q.Y * sn, q.X * sn + q.Y * cs) end
local function short(g) local t = {} while g and g ~= s and #t < 3 do table.insert(t, 1, g.Name) g = g.Parent end return table.concat(t, '.') end
local soft = { 0, 0, 0, 0 }
for _, d in (s and s:GetDescendants() or {}) do
	if d:IsA('GuiObject') and shown(d) then
		if d:GetAttribute('SlabFace') then
			local w, down, steps, back = { 0, 0, 0, 0, 0 }, {}, 0, 0
			local T = d.Parent.AbsoluteSize
			for _, b in d.Parent:GetChildren() do
				if b:IsA('GuiObject') and b:GetAttribute('SlabLayer') then
					local dl = rot(ctr(b) - ctr(d), -d.AbsoluteRotation)
					local st = b:GetAttribute('SlabStep')
					w[1] = math.max(w[1], math.abs(b.AbsoluteRotation - d.AbsoluteRotation))
					w[2] = math.max(w[2], math.abs(b.AbsoluteSize.X - d.AbsoluteSize.X))
					w[3] = math.max(w[3], math.abs(b.AbsoluteSize.Y - d.AbsoluteSize.Y))
					if typeof(st) == 'Vector2' then
						steps += 1
						w[4] = math.max(w[4], math.abs(dl.X - st.X * T.X))
						w[5] = math.max(w[5], math.abs(dl.Y - st.Y * T.Y))
						back = math.max(back, dl.Y)
					else
						w[4] = math.max(w[4], math.abs(dl.X))
						table.insert(down, b:GetAttribute('SlabLayer') .. ' ' .. r1(dl.Y))
					end
				end
			end
			table.insert(out, 'LAYERS ' .. short(d) .. ' turn ' .. r1(d.AbsoluteRotation) .. ' rot ' .. r1(w[1]) .. ' w ' .. r1(w[2]) .. ' h ' .. r1(w[3]) .. ' cx ' .. r1(w[4]) .. ' dy ' .. r1(w[5]) .. ' steps ' .. steps .. ' back ' .. r1(back) .. ' down ' .. table.concat(down, ' '))
		end
		local sh = d.Parent:FindFirstChild(d.Name .. 'Shadow')
		if sh and (sh:IsA('ImageLabel') or sh:GetAttribute('SlabStep')) and sh.Visible and not d:IsA('ViewportFrame') then
			local dl, st, T = rot(ctr(sh) - ctr(d), -d.AbsoluteRotation), sh:GetAttribute('SlabStep'), sh.Parent.AbsoluteSize
			soft[1] += 1
			soft[2] = math.max(soft[2], math.abs(sh.AbsoluteRotation - d.AbsoluteRotation))
			if typeof(st) == 'Vector2' then
				soft[3] = math.max(soft[3], math.abs(dl.X - st.X * T.X))
				soft[4] = math.max(soft[4], math.abs(dl.Y - st.Y * T.Y))
			else
				soft[3] = math.max(soft[3], math.abs(dl.X))
			end
		end
	end
end
table.insert(out, 'SOFT ' .. soft[1] .. ' rot ' .. r1(soft[2]) .. ' cx ' .. r1(soft[3]) .. ' dy ' .. r1(soft[4]))
for _, face in (s and s:GetDescendants() or {}) do
	local fill = face.Name == 'Face' and face.Parent and face.Parent:FindFirstChild('Fill')
	if fill and fill:GetAttribute('SlabFace') and shown(face) then
		local light = fill:FindFirstChild('OutlineLight')
		local inset = if light then px(light, fill) else 0
		local cf, tf = ctr(face), face.AbsoluteRotation
		local W2, H2 = face.AbsoluteSize.X / 2 - inset, face.AbsoluteSize.Y / 2 - inset
		local bad, decor, worst, ux0, ux1, haloOver = {}, {}, -math.huge, math.huge, -math.huge, -math.huge
		for _, o in face:GetDescendants() do
			local pet = o:IsA('ViewportFrame') or o:FindFirstAncestorWhichIsA('ViewportFrame') ~= nil
				or (o.Name:sub(-6) == 'Shadow' and o.Parent:FindFirstChild(o.Name:sub(1, -7)) ~= nil and o.Parent:FindFirstChild(o.Name:sub(1, -7)):IsA('ViewportFrame'))
			if o:IsA('GuiObject') and shown(o) and not pet then
				local isText = (o:IsA('TextLabel') or o:IsA('TextButton')) and o.ContentText ~= '' and o.TextTransparency < 1
				local isImg = (o:IsA('ImageLabel') or o:IsA('ImageButton')) and o.Image ~= '' and o.ImageTransparency < 1
				local bg = o.BackgroundTransparency < 1
				if isText or isImg or bg then
					local size = o.AbsoluteSize
					local half, off = size / 2, Vector2.zero
					if isText and not bg and not isImg then
						local tb = o.TextBounds
						local ox = if o.TextXAlignment == Enum.TextXAlignment.Left then (tb.X - size.X) / 2 elseif o.TextXAlignment == Enum.TextXAlignment.Right then (size.X - tb.X) / 2 else 0
						local oy = if o.TextYAlignment == Enum.TextYAlignment.Top then (tb.Y - size.Y) / 2 elseif o.TextYAlignment == Enum.TextYAlignment.Bottom then (size.Y - tb.Y) / 2 else 0
						half, off = tb / 2, Vector2.new(ox, oy)
					end
					local e = 0
					for _, st in o:GetChildren() do
						if st:IsA('UIStroke') and st.Enabled and st.Transparency < 1 and not st:GetAttribute('TextGlow') then
							if st.ApplyStrokeMode == Enum.ApplyStrokeMode.Contextual then
								if isText then e = math.max(e, px(st, o)) end
							elseif bg or isImg then
								local ok, bp = pcall(function() return st.BorderStrokePosition end)
								e = math.max(e, if ok and bp == Enum.BorderStrokePosition.Inner then 0 elseif ok and bp == Enum.BorderStrokePosition.Center then px(st, o) / 2 else px(st, o))
							end
						end
					end
					half += Vector2.new(e, e)
					local rel = o.AbsoluteRotation - tf
					local lc = rot(ctr(o) - cf, -tf) + rot(off, rel)
					local over, x0, x1 = -math.huge, math.huge, -math.huge
					for _, sx in { -1, 1 } do
						for _, sy in { -1, 1 } do
							local q = lc + rot(Vector2.new(sx * half.X, sy * half.Y), rel)
							over = math.max(over, math.abs(q.X) - W2, math.abs(q.Y) - H2)
							x0, x1 = math.min(x0, q.X), math.max(x1, q.X)
						end
					end
					if o.Parent and o.Parent:GetAttribute('Decor') then
						haloOver = math.max(haloOver, over)
					elseif o.Name == 'Rays' or o.Name == 'Glow' then
						table.insert(decor, short(o) .. ' ' .. r1(over))
					else
						worst, ux0, ux1 = math.max(worst, over), math.min(ux0, x0), math.max(ux1, x1)
						if over > 0.5 then table.insert(bad, { over, short(o) }) end
					end
				end
			end
		end
		table.sort(bad, function(x, y) return x[1] > y[1] end)
		local names = {}
		for k = 1, math.min(6, #bad) do table.insert(names, bad[k][2] .. ' ' .. r1(bad[k][1])) end
		local h = face.Parent.Parent.Parent
		table.insert(out, string.format('POKE %s turn %s inset %s n %d worst %s margin L %s R %s [%s] decor [%s] halo %s HOLDER %d %d %d %d %d', h.Name, r1(tf), r1(inset), #bad, r1(worst), r1(ux0 + W2), r1(W2 - ux1), table.concat(names, ', '), table.concat(decor, ', '), if haloOver > -math.huge then r1(haloOver) else 'none',
			math.floor(h.AbsolutePosition.X), math.floor(h.AbsolutePosition.Y + i.Y), math.floor(h.AbsoluteSize.X), math.floor(h.AbsoluteSize.Y), math.floor(v.X)))
	end
end
return 'CARD ' .. table.concat(out, ' ; ')"""
# Day 25 (owner: "You cant scroll in setitngs"): the Settings list, scrolled by Studio's own mouse input (the wheel over
# the list, then a press-drag-release, which the phone emulator turns into a touch swipe); each number is CanvasPosition.Y.
# VirtualInputManager is not allowed here (RobloxScript capability), so user_mouse_input does the input.
LIST = LP + """local mode = '%s' local s = p.PlayerGui:FindFirstChild('Screens') local list
for _, d in (s and s:GetDescendants() or {}) do if d:IsA('ScrollingFrame') and d.Name == 'List' then list = d break end end
if not list then return 'LIST none' end
if mode == 'reset' then list.CanvasPosition = Vector2.new(0, 0) task.wait(0.3) end
if mode == 'max' then list.CanvasPosition = Vector2.new(0, 99999) task.wait(0.3) local y = list.CanvasPosition.Y list.CanvasPosition = Vector2.new(0, 0) return 'LIST ' .. y end
local i = game:GetService('GuiService'):GetGuiInset() local c = list.AbsolutePosition + list.AbsoluteSize / 2
local f = math.floor
return string.format('LIST %%s|%%d|%%d|%%d|%%d|%%d', list:GetFullName(), f(c.X), f(c.Y + i.Y), f(list.AbsoluteCanvasSize.Y), f(list.AbsoluteWindowSize.Y), f(list.CanvasPosition.Y))"""


def scroll_test():
    def lst(mode):
        return studio.run(LIST % mode, "Client").strip().splitlines()[-1]
    r = lst("reset")
    if not r.startswith("LIST ") or "none" in r:
        return "SCROLL " + r
    path, cx, cy, canvas, window, _ = r[5:].split("|")
    path, cx, cy = "game." + path, float(cx), float(cy)

    def mouse(acts):
        return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": acts})
    mouse([{"action": "moveTo", "instance_path": path}, {"action": "scrollDown"}, {"action": "wait", "wait_time_ms": 120},
           {"action": "scrollDown"}, {"action": "wait", "wait_time_ms": 120}, {"action": "scrollDown"}, {"action": "wait", "wait_time_ms": 600}])
    wheel = lst("read").split("|")[-1]
    lst("reset")
    acts = [{"action": "moveTo", "x": cx, "y": cy + 90}, {"action": "mouseButtonDown", "mouse_button": "left"}]
    acts += [{"action": "moveTo", "x": cx, "y": cy + 90 - k * 25} for k in range(1, 9)]
    acts += [{"action": "mouseButtonUp", "mouse_button": "left"}, {"action": "wait", "wait_time_ms": 800}]
    mouse(acts)
    drag = lst("read").split("|")[-1]
    top = lst("max").split()[-1]
    return f"SCROLL canvas {canvas} window {window} wheel {wheel} drag {drag} max {top}"


V3 = OUT / "v3"
V3_SCREENS = SCREENS + ["SkyTree"]


def take_lock():
    """the shared lock: wait (up to an hour) for another worker's run, never break it; then Play must be off"""
    for _ in range(360):
        try:
            LOCK.mkdir()
        except FileExistsError:
            time.sleep(10)
            continue
        if studio.playing():  # the owner may be playtesting: give the lock back and wait
            LOCK.rmdir()
            time.sleep(20)
            continue
        return
    sys.exit("qa/.play_lock stayed held (or Studio stayed in Play) for an hour: try again later")


def ship_under_lock(rep):
    """--ship a,b,c: sync these scripts under the lock (Studio must be in Edit), so no other Play comes between"""
    if "--ship" not in sys.argv:
        return
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "ship.py"), *sys.argv[sys.argv.index("--ship") + 1].split(","), "--no-smoke"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("ship", r.stdout.strip().splitlines(), flush=True)
    rep["ship"] = r.stdout.strip().splitlines()[-12:]
    # the sync and the compile must pass; a gate0 row of another worker's unfinished change is reported, not fatal
    if not (re.search(r"^ok\s+sync", r.stdout, re.M) and re.search(r"^ok\s+compile", r.stdout, re.M)):
        LOCK.rmdir()
        sys.exit("ship failed:\n" + r.stdout[-1500:])


def main_v3(only=None):
    """The slab look on every window, PC and phone, against the glass (probes, and captures of Shop / Pets / Daily).
    only: a list of windows to shoot again; the last full run's numbers for the others stay in report.json."""
    global OUT
    take_lock()
    OUT = V3
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads((OUT / "report.json").read_text(encoding="utf-8")) if only and (OUT / "report.json").exists() else {}
    ship_under_lock(rep)
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        for _ in range(60):
            if studio.run(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        print(studio.run(GRANT % json.dumps(PETS), "Server").strip().splitlines()[-1], flush=True)
        time.sleep(1.5)
        studio.run("require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('PlaceBest') return 1", "Client")
        time.sleep(1.5)
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in ("pc_16x9", "phone_20x9"):
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            for look in ("glass", "slab"):
                attr("QAPanelLook", look)
                time.sleep(0.3)
                for scr in V3_SCREENS:
                    if (look == "glass" and scr == "SkyTree") or (only and scr not in only):
                        continue
                    open_screen(scr)
                    if scr == "SkyTree" and label == "phone_20x9":  # a phone shows the card as a drawer after a tap
                        attr("QASkyTreeFocus", "")
                        attr("QASkyTreeFocus", "Income:4")
                        time.sleep(1.2)
                    if look == "slab" or (label == "pc_16x9" and scr in ("Shop", "Pets", "Daily")):
                        shot(f"{look}_{scr.lower()}_{label}")
                        rep[f"rect {label} {look} {scr}"] = studio.run(RECT, "Client").strip().splitlines()[-1]
                        if label == "pc_16x9" and look == "slab" and scr in ("Shop", "Pets"):
                            rep[f"labels {scr}"] = studio.run(LABELS, "Client").strip().splitlines()[-1]
                        if look == "slab" and scr in ("Pets", "SkyTree"):
                            rep[f"card {label} {scr}"] = studio.run(CARDCHECK, "Client").strip().splitlines()[-1]
                            print(label, scr, rep[f"card {label} {scr}"], flush=True)
                    rep[f"{label} {look} {scr}"] = probe()
                    print(label, look, scr, json.dumps(rep[f"{label} {look} {scr}"]["counts"]), flush=True)
                    if scr == "SkyTree":
                        attr("QASkyTreeFocus", "")
                    if scr == "Settings" and look == "slab":
                        rep[f"{label} scroll"] = scroll_test()
                        print(label, rep[f"{label} scroll"], flush=True)
                attr("QAOpenScreen", "")
                time.sleep(0.8)
                rep[f"{label} {look} validate"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
                print(label, look, rep[f"{label} {look} validate"], flush=True)
            if only:
                continue
            # RevealUI and the HUD build at mount: the default look (slab)
            attr("QAMilestone", 3)
            time.sleep(2.1)
            shot(f"slab_section_{label}")
            attr("QAMilestone", 0)
            time.sleep(0.8)
            shot(f"slab_hud_{label}")
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:14], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def halo(im, box):
    """TSR's text halo, measured: above each column's top outline pixel (L under 45 with fill over 170 just below), the
    light at 2 / 5 / 10 / 15 / 20 px out as a share of the light 28 px out, averaged over the columns of box"""
    px, (x0, y0, x1, y1) = im.convert("RGB").load(), box
    lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    rows = []
    for x in range(x0, x1):
        for y in range(y0 + 30, y1 - 8):
            if lum(px[x, y]) < 45 and any(lum(px[x, y + k]) > 170 for k in range(1, 8)):
                ref = lum(px[x, y - 28])
                if ref > 50:
                    rows.append([lum(px[x, y - d]) / ref for d in (2, 5, 10, 15, 20)])
                break
    return [round(sum(r[i] for r in rows) / len(rows), 2) for i in range(5)] if rows else None, len(rows)


def glow_card(rep):
    """v3-text-glow-vs-tsr02: TSR-02's two titles (left) beside our biggest Shop and Pets words (right), zoomed, with the
    halo falloff of each (light at 2/5/10/15/20 px from the outline as a share of the backdrop's)"""
    from PIL import Image
    tsr = Image.open(ROOT / "References" / "H_Lobby_UI_Lock" / "TSR-02_Shop_Featured_Layout.png").convert("RGB")
    left = [("TSR-02 banner title", tsr, (440, 615, 940, 735)), ("TSR-02 offer title", tsr, (1430, 225, 1750, 305))]
    right = []
    for scr in ("Shop", "Pets"):
        src, r = V3 / f"slab_{scr.lower()}_pc_16x9.png", rep.get(f"labels {scr}", "")
        if not src.exists() or not r.startswith("LABELS "):
            continue
        im = Image.open(src).convert("RGB")
        k = im.width / int(r.split()[1])
        for blk in r.split()[2:4]:
            x, y, w, h = (int(v) for v in blk.split(","))
            right.append((f"ours: {scr}", im, (int(x * k) - 34, int(y * k) - 34, int((x + w) * k) + 34, int((y + h) * k) + 34)))
    print("text halo: light at 2 / 5 / 10 / 15 / 20 px outside the outline, share of the backdrop 28 px out (TSR-02's banner title: about 0.34 / 0.35 / 0.40 / 0.47 / 0.67):")
    for name, im, box in left + right:
        print(f"  {name:22} {box}  {halo(im, box)}")
    rep["halo"] = {f"{n} {b}": halo(im, b) for n, im, b in left + right}
    card = Image.new("RGB", (1920, 160 * max(len(left), len(right), 1)), (20, 24, 34))
    for col, items in ((0, left), (960, right)):
        for j, (name, im, box) in enumerate(items):
            c = im.crop(box)
            c = c.resize((min(940, round(c.width * 150 / c.height)), 150))
            card.paste(c, (col + 10, j * 160 + 5))
    card.save(CANVAS / "v3-text-glow-vs-tsr02.jpg", quality=90)
    (CANVAS / "v3-text-glow-vs-tsr02.json").write_text(json.dumps({"kind": "capture", "path": "qa/canvas/14-panel-look/v3-text-glow-vs-tsr02.jpg",
        "title": "v3 · text glow: TSR-02's titles (left) and our biggest Shop and Pets words in the slab look (right), zoomed"}), encoding="utf-8")


def card_closeups(rep):
    """v3-card3d-<pets|tree>-<pc|phone>: the stat card close up, before (left: Day 22's perspective picture under rows
    turned one by one, qa/panel_look/v3_pre_card3d) and now (right: one turned slab), cropped round the card's holder"""
    from PIL import Image
    for scr, key, tag in (("pets", "Pets", "pets"), ("skytree", "SkyTree", "tree")):
        for label, dev in (("pc_16x9", "pc"), ("phone_20x9", "phone")):
            m = re.search(r"HOLDER (\d+) (\d+) (\d+) (\d+) (\d+)", rep.get(f"card {label} {key}", ""))
            a, b = V3.parent / "v3_pre_card3d" / f"slab_{scr}_{label}.png", V3 / f"slab_{scr}_{label}.png"
            if not m or not a.exists() or not b.exists():
                continue
            new = tuple(int(v) for v in m.groups())
            # the phone's Sky Tree card was a side card in the slot the Pets card uses; it is a drawer since v3b
            o = re.search(r"HOLDER (\d+) (\d+) (\d+) (\d+) (\d+)", rep.get(f"card {label} Pets", "")) if dev == "phone" and key == "SkyTree" else None
            old = tuple(int(v) for v in o.groups()) if o else new
            tiles = []
            for src, (x, y, w, h, vw) in ((a, old), (b, new)):
                im = Image.open(src).convert("RGB")
                # a phone capture sits up to ~30 px off the GUI's own coordinates (the emulator's frame): a wider margin
                k, pad = im.width / vw, (0.15 if dev == "phone" else 0.05) * h
                c = im.crop((int((x - pad) * k), int((y - pad) * k), int((x + w + pad) * k), int((y + h + pad) * k)))
                tiles.append(c.resize((round(c.width * 900 / c.height), 900), Image.LANCZOS))
            pair = Image.new("RGB", (tiles[0].width + tiles[1].width + 24, 900), (20, 24, 34))
            pair.paste(tiles[0], (0, 0))
            pair.paste(tiles[1], (tiles[0].width + 24, 0))
            name = f"v3-card3d-{tag}-{dev}.jpg"
            pair.save(CANVAS / name, quality=90)
            (CANVAS / (pathlib.Path(name).stem + ".json")).write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/14-panel-look/{name}",
                "title": f"v3 · {'Pets' if tag == 'pets' else 'Sky Tree'} stat card on {'PC' if dev == 'pc' else 'a 20:9 phone'}, close up: before (left, a perspective picture under rows turned one by one) and now (right, one turned slab, its side and shadow exact copies under the face)"}), encoding="utf-8")


def canvas_v3():
    """v3 cards, the side-by-sides, and the world round each window measured against TSR-02's (mean and max RGB)."""
    from PIL import Image, ImageDraw
    rep = json.loads((V3 / "report.json").read_text(encoding="utf-8"))
    CANVAS.mkdir(parents=True, exist_ok=True)

    def save(im, name, title):
        im.convert("RGB").save(CANVAS / name, quality=88)
        (CANVAS / (pathlib.Path(name).stem + ".json")).write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/14-panel-look/{name}", "title": title}), encoding="utf-8")

    def margins(im, rect):
        """mean, max and 99th-percentile RGB of the picture outside the window's rect (rect in the client's px, scaled to
        the picture); the max can still catch a HUD button under the dim, the 99th percentile is the world"""
        x, y, w, h, vw, vh = (int(v) for v in rect.split()[1:7])
        k = im.width / vw
        # the slab's depth wall hangs ~0.02 of the height under the rect, and titles and tabs break its sides
        box = (int(x * k - 0.02 * im.width), int(y * k) - 8, int((x + w) * k + 0.02 * im.width), int((y + h) * k + 0.04 * im.height))
        px = im.convert("RGB")
        mask = Image.new("L", px.size, 255)
        ImageDraw.Draw(mask).rectangle(box, fill=0)
        from PIL import ImageStat
        st = ImageStat.Stat(px, mask)
        ext = [b.getextrema()[1] for b in Image.composite(px, Image.new("RGB", px.size), mask).split()]
        hist, p99 = px.histogram(mask), []
        for c in range(3):
            n, run = sum(hist[c * 256:(c + 1) * 256]), 0
            for v in range(256):
                run += hist[c * 256 + v]
                if run >= 0.99 * n:
                    p99.append(v)
                    break
        return [round(m) for m in st.mean], ext, p99

    names = {"skytree": "Sky Tree", "gifts": "Gifts (playtime)", "hud": "HUD, no window open", "section": "section unlocked popup"}
    measured = {}
    for label, dev in (("pc_16x9", "pc"), ("phone_20x9", "phone")):
        for scr in [x.lower() for x in V3_SCREENS] + ["section", "hud"]:
            src = V3 / f"slab_{scr}_{label}.png"
            if not src.exists():
                continue
            im = Image.open(src)
            if im.width > 1920:
                im = im.resize((1920, round(im.height * 1920 / im.width)))
            title = f"v3 · the 3D slab look: {names.get(scr, scr.title())} on {'PC 16:9' if dev == 'pc' else 'a 20:9 phone'}"
            save(im, f"v3-{scr}-{dev}.jpg", title)
            r = rep.get(f"rect {label} slab {scr.title() if scr != 'skytree' else 'SkyTree'}")
            if r and r.startswith("RECT ") and "none" not in r:
                try:
                    measured[f"{scr} {dev}"] = margins(Image.open(src), r)
                except ZeroDivisionError:  # the window covers the whole picture (the Shop): no world to measure
                    pass
    for scr in ("pets", "shop", "daily"):
        a, b = V3 / f"glass_{scr}_pc_16x9.png", V3 / f"slab_{scr}_pc_16x9.png"
        if a.exists() and b.exists():
            pair = Image.new("RGB", (1920, 540))
            pair.paste(Image.open(a).convert("RGB").resize((960, 540)), (0, 0))
            pair.paste(Image.open(b).convert("RGB").resize((960, 540)), (960, 0))
            save(pair, f"v3-{scr}-vs-glass.jpg", f"v3 · {scr.title()} on PC: the glass (left) and the 3D slab look (right)")
    tsr = ROOT / "References" / "H_Lobby_UI_Lock" / "TSR-02_Shop_Featured_Layout.png"
    for scr in ("shop", "pets"):
        b = V3 / f"slab_{scr}_pc_16x9.png"
        if b.exists():
            pair = Image.new("RGB", (1920, 540))
            pair.paste(Image.open(tsr).convert("RGB").resize((960, 540)), (0, 0))
            pair.paste(Image.open(b).convert("RGB").resize((960, 540)), (960, 0))
            save(pair, f"v3-{scr}-vs-tsr02.jpg", f"v3 · TSR-02 (left: pets pop out of the card, dark world) and our {scr.title()} in the slab look (right)")
    glow_card(rep)
    card_closeups(rep)
    print("world round the window, mean / max / 99th-percentile RGB (TSR-02: mean about 21-40, 41-47, 50-62; max 63):")
    for k, (mean, mx, p99) in measured.items():
        print(f"  {k:16} mean {mean}  max {mx}  p99 {p99}")
    rep["margins"] = measured
    (V3 / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("canvas cards in", CANVAS)

V4 = OUT / "v4"
CANVAS_PETS, CANVAS_INDEX = ROOT / "qa" / "canvas" / "3-pets-screen", ROOT / "qa" / "canvas" / "5-index"
# the Legendary-and-up species, rarest first and one of each rarity in turn, so a full bag shows every halo
RARE = """local PC = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
local by, names, order = {}, {}, {}
for _, d in PC.List do
  local r = PC.Rarities[d.Rarity]
  if r and r.Tier >= PC.Rarities.Legendary.Tier then
    if not by[d.Rarity] then by[d.Rarity] = {} table.insert(names, d.Rarity) end
    table.insert(by[d.Rarity], d.Id)
  end
end
table.sort(names, function(a, b) return PC.Rarities[a].Tier > PC.Rarities[b].Tier end)
for i = 1, 20 do for _, n in names do if by[n][i] then table.insert(order, by[n][i] .. ':Normal') end end end -- TestPet wants Id:Size
return 'RARE ' .. game:GetService('HttpService'):JSONEncode(order)"""
PICK = {"pc_16x9": ("CosmicLion", "ZeusEagle"), "phone_20x9": ("NebulaDragon", "OracleDolphin")}  # (Pets card, Index card)
FRAMES = LP + """local n, sum, worst = 0, 0, 0
local c = game:GetService('RunService').Heartbeat:Connect(function(dt) n += 1 sum += dt worst = math.max(worst, dt) end)
task.wait(%s) c:Disconnect()
return string.format('FRAMES avg %%.2f ms worst %%.1f ms frames %%d halos %%s halo update %%s us', sum / math.max(n, 1) * 1000, worst * 1000, n, tostring(p:GetAttribute('QAHalos')), tostring(p:GetAttribute('QAHaloCostUs')) .. ' us, scan ' .. tostring(p:GetAttribute('QAHaloScanUs')))"""
HALOS = LP + "return 'HALOS ' .. tostring(p:GetAttribute('QAHalos'))"


def last(out):
    return out.strip().splitlines()[-1] if out.strip() else ""


def main_v4(only=None):
    """v4: the 3D card's depth (Pets, Index, Sky Tree), the Index card, the rarity halo on Pets, Index, Shop and Wings,
    every window probed in the slab look on PC and phone, and the frame time of the Pets grid with a bag full of
    Legendary-and-up pets (halos moving, then held still with QAHaloCap 0). QAHalos = alive/built/on screen/moving."""
    global OUT
    take_lock()
    OUT = V4
    OUT.mkdir(parents=True, exist_ok=True)
    rep = json.loads((OUT / "report.json").read_text(encoding="utf-8")) if only and (OUT / "report.json").exists() else {}
    ship_under_lock(rep)
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        for _ in range(60):
            if studio.run(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        rare = json.loads(last(studio.run(RARE, "Server")).split("RARE ", 1)[1])
        print(last(studio.run(GRANT % json.dumps(PETS + rare), "Server")), len(rare), "rare", flush=True)
        time.sleep(1.5)
        rep["bag"] = last(studio.run(LP + "return 'BAG ' .. tostring(p:GetAttribute('PetCount')) .. '/' .. tostring(p:GetAttribute('BagCapacity'))", "Client"))
        print(rep["bag"], flush=True)
        studio.run("require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('PlaceBest') return 1", "Client")
        time.sleep(1.5)
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in ("pc_16x9", "phone_20x9"):
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            attr("QAPanelLook", "slab")
            time.sleep(0.3)
            for scr in V3_SCREENS:
                if only and scr not in only:
                    continue
                open_screen(scr)
                if scr == "SkyTree" and label == "phone_20x9":  # a phone shows the card as a drawer after a tap
                    attr("QASkyTreeFocus", "")
                    attr("QASkyTreeFocus", "Income:4")
                    time.sleep(1.2)
                if scr == "Index":
                    attr("QAIndexSelect", "")
                    attr("QAIndexSelect", PICK[label][1])
                    time.sleep(1.8)
                if scr in ("Pets", "Index", "SkyTree", "Shop", "Wings"):
                    shot(f"slab_{scr.lower()}_{label}")
                if scr in ("Pets", "Index", "SkyTree"):
                    rep[f"card {label} {scr}"] = last(studio.run(CARDCHECK, "Client"))
                    print(label, scr, rep[f"card {label} {scr}"], flush=True)
                rep[f"{label} slab {scr}"] = probe()
                rep[f"halos {label} {scr}"] = last(studio.run(HALOS, "Client"))
                print(label, scr, json.dumps(rep[f"{label} slab {scr}"]["counts"]), rep[f"halos {label} {scr}"], flush=True)
                if scr == "Pets":  # the card again with a Legendary-and-up pet: its halo
                    attr("QAPetSelect", "")
                    attr("QAPetSelect", PICK[label][0])
                    time.sleep(2)
                    shot(f"slab_petshalo_{label}")
                    rep[f"card {label} PetsHalo"] = last(studio.run(CARDCHECK, "Client"))
                    rep[f"{label} slab PetsHalo"] = probe()
                    rep[f"halos {label} PetsHalo"] = last(studio.run(HALOS, "Client"))
                    print(label, "PetsHalo", json.dumps(rep[f"{label} slab PetsHalo"]["counts"]), rep[f"halos {label} PetsHalo"], flush=True)
                if scr == "SkyTree":
                    attr("QASkyTreeFocus", "")
            attr("QAOpenScreen", "")
            time.sleep(0.8)
            rep[f"{label} slab validate"] = last(studio.run(VALIDATE, "Client"))
            print(label, rep[f"{label} slab validate"], flush=True)
            if not only or "Perf" in only:  # the hub with no window, then the Pets grid full of halos, moving and held still
                rep[f"perf {label} hub"] = last(studio.run(FRAMES % 3, "Client"))
                open_screen("Pets")
                time.sleep(1.5)
                rep[f"perf {label} pets"] = last(studio.run(FRAMES % 4, "Client"))
                attr("QAHaloCap", 0)
                time.sleep(0.5)
                rep[f"perf {label} pets cap0"] = last(studio.run(FRAMES % 4, "Client"))
                studio.run(LP + "p:SetAttribute('QAHaloCap', nil) return 1", "Client")
                attr("QAOpenScreen", "")
                time.sleep(0.8)
                for k in ("hub", "pets", "pets cap0"):
                    print(label, "perf", k, rep[f"perf {label} {k}"], flush=True)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:14], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def canvas_v4():
    """v4 cards: the card's depth before (v3) and after, beside TSR-05's stat card (14-panel-look, v4-*); the Index card
    (5-index, v5-*: that folder's v4 is Day 24's); the halos on Pets, Shop and Wings (3-pets-screen, v6-*: its v4 and v5
    are taken). Each folder's own next version, so no earlier card is overwritten and the canvas files them in order."""
    from PIL import Image
    rep = json.loads((V4 / "report.json").read_text(encoding="utf-8"))
    old = json.loads((V3 / "report.json").read_text(encoding="utf-8")) if (V3 / "report.json").exists() else {}

    def save(im, folder, name, title):
        folder.mkdir(parents=True, exist_ok=True)
        im.convert("RGB").save(folder / name, quality=88)
        (folder / (pathlib.Path(name).stem + ".json")).write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/{folder.name}/{name}", "title": title}), encoding="utf-8")

    def box(r, key):
        m = re.search(r"HOLDER (\d+) (\d+) (\d+) (\d+) (\d+)", r.get(key, ""))
        return tuple(int(v) for v in m.groups()) if m else None

    def crop(src, b, dev, height=900):
        im = Image.open(src).convert("RGB")
        x, y, w, h, vw = b
        # a phone capture sits up to ~30 px off the GUI's own coordinates (the emulator's frame): a wider margin
        k, pad = im.width / vw, (0.15 if dev == "phone" else 0.06) * h
        c = im.crop((int((x - pad) * k), int((y - pad) * k), int((x + w + pad) * k), int((y + h + pad) * k)))
        return c.resize((round(c.width * height / c.height), height), Image.LANCZOS)

    def pair(tiles, gap=24):
        out = Image.new("RGB", (sum(t.width for t in tiles) + gap * (len(tiles) - 1), max(t.height for t in tiles)), (20, 24, 34))
        x = 0
        for t in tiles:
            out.paste(t, (x, 0))
            x += t.width + gap
        return out

    def full(src):
        im = Image.open(src)
        return im.resize((1920, round(im.height * 1920 / im.width))) if im.width > 1920 else im

    devs = (("pc_16x9", "pc", "PC 16:9"), ("phone_20x9", "phone", "a 20:9 phone"))
    for label, dev, words in devs:
        # 14-panel-look: the Pets card (Prism Fox, as in v3) and the Sky Tree card, v3 (left) and v4 (right)
        for scr, key, name in (("pets", "Pets", "Pets"), ("skytree", "SkyTree", "Sky Tree")):
            a, b = V3 / f"slab_{scr}_{label}.png", V4 / f"slab_{scr}_{label}.png"
            nb = box(rep, f"card {label} {key}")
            ob = box(old, f"card {label} {key}") or nb
            if dev == "phone" and key == "SkyTree":
                ob = nb  # v3's phone tree card was already the drawer at this place
            if a.exists() and b.exists() and nb:
                save(pair([crop(a, ob, dev), crop(b, nb, dev)]), CANVAS, f"v4-card3d-{'tree' if scr == 'skytree' else 'pets'}-{dev}.jpg",
                     f"v4 · the {name} stat card on {words}, close up: v3 (left, a flat turned card) and v4 (right, a 9-step side in the card's colour, darker toward the back, a contact shadow, a top-left bevel and light)")
        # 3-pets-screen: the grid full of Legendary-and-up pets, the card on one of them; the Shop's and Wings' halos
        src = V4 / f"slab_petshalo_{label}.png"
        if src.exists():
            save(full(src), CANVAS_PETS, f"v6-halos-pets-{dev}.jpg", f"v6 · Pets on {words}: a bag of Legendary-and-up pets, each in its rarity's halo (Kit.halo), and the card on {PICK[label][0]}")
            nb = box(rep, f"card {label} PetsHalo")
            if nb:
                save(crop(src, nb, dev), CANVAS_PETS, f"v6-halos-card-{dev}.jpg", f"v6 · the Pets card on {words} with {PICK[label][0]}'s halo, close up")
        for scr, name in (("shop", "Shop"), ("wings", "Wings")):
            src = V4 / f"slab_{scr}_{label}.png"
            if src.exists():
                save(full(src), CANVAS_PETS, f"v6-halos-{scr}-{dev}.jpg", f"v6 · {name} on {words}: the same halo kit behind the {'medals' if scr == 'shop' else 'wings'} (ring, ripples, drifting feathers{'' if scr == 'shop' else ', rays'})")
        # 5-index: the window, and the card close up, v3 (left) and v4 (right), cropped at v4's card
        a, b = V3 / f"slab_index_{label}.png", V4 / f"slab_index_{label}.png"
        if b.exists():
            save(full(b), CANVAS_INDEX, f"v5-index-card3d-{dev}.jpg", f"v5 · the Index on {words}: the side card on Kit.card3D in {PICK[label][1]}'s rarity, Legendary-and-up tiles in their halos")
            nb = box(rep, f"card {label} Index")
            if nb and a.exists():
                save(pair([crop(a, nb, dev), crop(b, nb, dev)]), CANVAS_INDEX, f"v5-index-card-{dev}.jpg",
                     f"v5 · the Index card on {words}, close up: v3 (left, a flat slab box with a tile) and v4 (right, the Pets screen's 3D card in the rarity's colours)")
    # TSR-05's stat card (left) and ours (right), the same height
    tsr = Image.open(ROOT / "References" / "H_Lobby_UI_Lock" / "TSR-05_Pets_Inventory_Layout.png").convert("RGB").crop((1264, 56, 1917, 1060))
    tsr = tsr.resize((round(tsr.width * 900 / tsr.height), 900), Image.LANCZOS)
    tiles = [tsr]
    for key, src in (("card pc_16x9 Pets", V4 / "slab_pets_pc_16x9.png"), ("card pc_16x9 PetsHalo", V4 / "slab_petshalo_pc_16x9.png")):
        nb = box(rep, key)
        if nb and src.exists():
            tiles.append(crop(src, nb, "pc"))
    save(pair(tiles), CANVAS, "v4-card3d-vs-tsr05.jpg", "v4 · TSR-05's stat card (left) and ours on PC (Prism Fox, then a Legendary in its halo)")
    print("canvas cards in", CANVAS, CANVAS_PETS, CANVAS_INDEX)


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
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        # a new save flies the intro and gets its first rescue: wait until it is back in the hub with no rescue on screen
        for _ in range(60):
            if studio.run(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        print(studio.run(GRANT % json.dumps(PETS), "Server").strip().splitlines()[-1], flush=True)
        time.sleep(1.5)
        studio.run("require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('PlaceBest') return 1", "Client")
        time.sleep(1.5)
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in ("pc_16x9", "phone_20x9"):
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            for look in LOOKS:
                if label != "pc_16x9" and look not in ("tsr", DEFAULT):
                    continue
                attr("QAPanelLook", look)
                time.sleep(0.3)
                for scr in SCREENS:
                    open_screen(scr)
                    if scr in ("Shop", "Pets", "Daily") and (label == "pc_16x9" or look == DEFAULT):
                        shot(f"{look}_{scr.lower()}_{label}")
                    elif look == DEFAULT and label == "pc_16x9":
                        shot(f"{look}_{scr.lower()}_{label}")
                    if label == "pc_16x9" or look in ("tsr", DEFAULT):
                        rep[f"{label} {look} {scr}"] = probe()
                        print(label, look, scr, json.dumps(rep[f"{label} {look} {scr}"]["counts"]), flush=True)
                attr("QAOpenScreen", "")
                time.sleep(0.8)
                if label == "pc_16x9" or look in ("tsr", DEFAULT):
                    rep[f"{label} {look} validate"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
                    print(label, look, rep[f"{label} {look} validate"], flush=True)
            if label == "pc_16x9":
                attr("QAOpenScreen", "")
                attr("QAPanelLook", DEFAULT)
                attr("QAMilestone", 3)
                time.sleep(2.1)
                shot(f"{DEFAULT}_section_{label}")  # RevealUI builds at mount: the default look
                attr("QAMilestone", 0)
                time.sleep(0.6)
                shot(f"{DEFAULT}_hud_{label}")
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:20]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def canvas():
    """The review cards: each variant's Shop / Pets / Daily on PC, the default's phone Pets and the other windows, and
    a before (tsr) / after (default) picture of Pets and Daily."""
    from PIL import Image
    CANVAS.mkdir(parents=True, exist_ok=True)

    def card(src, name, title):
        im = Image.open(OUT / src).convert("RGB")
        im.save(CANVAS / name, optimize=True)
        (CANVAS / (pathlib.Path(name).stem + ".json")).write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/14-panel-look/{name}", "title": title}), encoding="utf-8")

    for look, v in VARIANT.items():
        tag = " (the default)" if look == DEFAULT else ""
        for scr in ("shop", "pets", "daily"):
            card(f"{look}_{scr}_pc_16x9.png", f"v1-{v}-{look}-{scr}-pc.png", f"v1 {v} \u00b7 {look}: {NOTE[look]}{tag}, {scr.title()} on PC")
    v = VARIANT[DEFAULT]
    card(f"{DEFAULT}_pets_phone_20x9.png", f"v1-{v}-{DEFAULT}-pets-phone.png", f"v1 {v} \u00b7 {DEFAULT} (the default), Pets on a 20:9 phone")
    for scr in ("index", "gifts", "wings", "settings", "section", "hud"):
        if (OUT / f"{DEFAULT}_{scr}_pc_16x9.png").exists():
            card(f"{DEFAULT}_{scr}_pc_16x9.png", f"v1-{v}-{DEFAULT}-{scr}-pc.png", f"v1 {v} \u00b7 {DEFAULT} (the default), {scr.title()} on PC")
    pairs = [Image.open(OUT / f"{lk}_{scr}_pc_16x9.png").convert("RGB").resize((960, 540)) for scr in ("pets", "daily") for lk in ("tsr", DEFAULT)]
    ba = Image.new("RGB", (1920, 1080))
    for i, im in enumerate(pairs):
        ba.paste(im, ((i % 2) * 960, (i // 2) * 540))
    ba.save(CANVAS / "v1-before-after.jpg", quality=88)
    (CANVAS / "v1-before-after.json").write_text(json.dumps({"kind": "capture", "path": "qa/canvas/14-panel-look/v1-before-after.jpg",
        "title": f"v1 \u00b7 before (left, Day 22 navy on a black-shaded world) and after (right, {DEFAULT}): Pets and Daily on PC"}), encoding="utf-8")
    print("canvas cards in", CANVAS)


if __name__ == "__main__":
    if "--v4" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
        canvas_v4() if "--canvas" in sys.argv else main_v4(only)
    elif "--v3" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
        canvas_v3() if "--canvas" in sys.argv else main_v3(only)
    else:
        canvas() if "--canvas" in sys.argv else main()
