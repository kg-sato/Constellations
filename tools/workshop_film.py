"""Films the Workshop's upgrade films (src/client/Cine/WorkshopFilm.luau) in Play and cuts them into contact sheets with every shot
at its first, middle and last tenth (docs/FILM_PLAN.md section 5). One Play on a seeded save; refuses while Studio is in Play,
starts and stops it itself.
    python tools/workshop_film.py [case ...] [out=<folder>] [nocut]     (default: every case, qa/workshop_film)
    python tools/workshop_film.py cut [case ...] [out=<folder>]         the sheets of the last run: no Studio, so outside the lock
  size speed glide          a stat's first level, bought with a real click on the window's UPGRADE: plays whole
  size_s speed_s glide_s    its next level: the short cut
  skip                      a whole one with a real click on the picture after a second
  grow2 grow3               the buy that turns the Workshop Halfway (tier 6, the 18th level) and Maxed (tier 12, the 36th)
  p_...                     the same on the phone (20:9); p_grow3 through the seam below, as there is only one 36th level
  calm_size calm_speed calm_glide calm_grow   under Reduced Motion, through the Studio seam QAWorkshopFilm (no buy)
  look2_speed look3_size_s look3_glide   other looks and wings, through the same seam
  bare                      one without the recorder, for its frame times
Prints per case the runner's own line (FilmLog: length and every shot), frame times, the most particles emitted in a second, draw
calls and triangles, what the film did not give back (light, effects, camera, HUD, music groups, player), and the session's script
errors; everything goes to <out>/report.json, the window before its first film to <out>/window_<device>.png. A magenta patch in the corner before and after each film ties the clip's clock to the
game's; the kept clips are cut to the film."""
import io, json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
ARGS = sys.argv[1:]
OUT = pathlib.Path(next((a[4:] for a in ARGS if a.startswith("out=")), ROOT / "qa" / "workshop_film"))
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
W, S, G = "WingSize", "TopSpeed", "Glide"
PC, PHONE = "pc_16x9", "phone_20x9"
CASES = {  # device, wing tier, what: Buy = a real click on that stat's UPGRADE (Whole = the seam QACineFresh; Raise = levels bought first
    # without a window), Play = the seam QAWorkshopFilm
    "t1_size": (PC, 1, {"Buy": W, "Whole": True}),  # white wings: does the light bleach them? First of all: tier 1 may buy few levels
    "size": (PC, 3, {"Buy": W, "Whole": True}),
    "speed": (PC, 3, {"Buy": S, "Whole": True}),
    "glide": (PC, 3, {"Buy": G, "Whole": True}),
    "size_s": (PC, 3, {"Buy": W}),
    "speed_s": (PC, 3, {"Buy": S}),
    "glide_s": (PC, 3, {"Buy": G}),
    "skip": (PC, 3, {"Buy": W, "Whole": True, "Tap": True}),
    "p_size": (PHONE, 6, {"Buy": W, "Whole": True}),
    "p_speed": (PHONE, 6, {"Buy": S, "Whole": True}),
    "p_glide": (PHONE, 6, {"Buy": G, "Whole": True}),
    "p_size_s": (PHONE, 6, {"Buy": W}),
    "p_speed_s": (PHONE, 6, {"Buy": S}),
    "p_glide_s": (PHONE, 6, {"Buy": G}),
    "grow2": (PC, 6, {"Raise": (6, 6, 5), "Buy": G}),
    "look2_speed": (PC, 9, {"Play": {"Stat": S, "Level": 7, "Look": 2}}),
    "grow3": (PC, 12, {"Raise": (12, 12, 11), "Buy": G}),
    "look3_size_s": (PC, 12, {"Play": {"Stat": W, "Level": 12, "Look": 3, "Short": True}}),
    "look3_glide": (PC, 12, {"Play": {"Stat": G, "Level": 12, "Look": 3}}),
    "calm_size": (PC, 12, {"Play": {"Stat": W, "Level": 1, "Look": 1}, "Calm": True}),
    "calm_speed": (PC, 12, {"Play": {"Stat": S, "Level": 1, "Look": 1}, "Calm": True}),
    "calm_glide": (PC, 12, {"Play": {"Stat": G, "Level": 1, "Look": 1}, "Calm": True}),
    "calm_grow": (PC, 12, {"Play": {"Stat": W, "Level": 6, "Look": 1, "Grow": 2}, "Calm": True}),
    "p_grow3": (PHONE, 12, {"Play": {"Stat": S, "Level": 12, "Look": 2, "Grow": 3}}),
    "bare": (PC, 12, {"Play": {"Stat": W, "Level": 12, "Look": 3}, "Bare": True}),
}
WANT = [a for a in ARGS if a in CASES] or list(CASES)
SAVE = {"WingPower": 4e8, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 0, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6}
KINDS = (W, S, G)

READY = """if p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub' and p:GetAttribute('IntroPending') ~= true and not p.PlayerGui:FindFirstChild('LoadingScreen')
	and (tonumber(p:GetAttribute('AssignedPlotIndex')) or 0) > 0 then return 'ready' end return 'not yet'"""
# in front of the own Workshop's pad, facing it (offer_probe's spot), and the window opened by a real E there
SPOT = """local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig) local TR, i = WC.Train, tonumber(p:GetAttribute('AssignedPlotIndex'))
local rig = workspace.Plots['Plot_' .. i].TrainRig.TrainPad:GetPivot().Position
local a = WC.PlotCFrame(i) * CFrame.new(WC.PlotCFrame(i):PointToObjectSpace(rig) + Vector3.new(0, 3.4, -2.4))
return string.format('SPOT %.2f %.2f %.2f %.2f %.2f %.2f %.2f', a.X, a.Y, a.Z, rig.X, rig.Z, TR.Rig.Z, WC.PlotCFrame(i):PointToObjectSpace(rig).Z)"""
# the levels bought one after another without the window
RAISE = """local want, stats = { %d, %d, %d }, { 'WingSize', 'TopSpeed', 'Glide' }
local r, t = game:GetService('ReplicatedStorage').Remotes.HubAction, os.clock()
while os.clock() - t < 45 do
	local lv, next = string.split(tostring(p:GetAttribute('Workshop') or '0,0,0'), ','), nil
	for k, n in want do if not next and (tonumber(lv[k]) or 0) < n then next = k end end
	if not next then break end
	r:FireServer('WorkshopBuy', { Stat = stats[next] })
	task.wait(0.3)
end
return 'LEVELS ' .. tostring(p:GetAttribute('Workshop'))"""
# a card's UPGRADE once it stands still and no film has played for 0.6 s, as a path under PlayerGui
BUTTON = """local t, last, since = os.clock(), nil, nil
while os.clock() - t < 12 do
	local scr = p.PlayerGui:FindFirstChild('Screens')
	local c = scr and scr:FindFirstChild('Card%s', true)
	local b = c and c:FindFirstChild('Upgrade', true)
	if b and b.AbsoluteSize.X > 4 and p:GetAttribute('FilmName') == nil and p:GetAttribute('UIModalOpen') == true and last and (b.AbsolutePosition - last).Magnitude < 0.5 then
		since = since or os.clock()
		if os.clock() - since > 0.6 then return 'PATH ' .. string.match(b:GetFullName(), 'PlayerGui%%.(.*)') .. ' ' .. p.Name end
	else
		since = nil
	end
	last = b and b.AbsolutePosition
	task.wait(0.1)
end
return 'PATH none ' .. p.Name"""
# in the background: a magenta patch, the film's shots on the client's clock, frame times, draw calls; the patch again 1.2 s after it
WATCH = """p:SetAttribute('QAWatch', nil) p:SetAttribute('FilmLog', nil)
task.spawn(function()
	local RS, St = game:GetService('RunService'), game:GetService('Stats')
	local gui, f = Instance.new('ScreenGui'), Instance.new('Frame')
	gui.Name, gui.DisplayOrder, gui.IgnoreGuiInset = 'QAFlash', 1000000, true
	f.Size, f.BorderSizePixel, f.BackgroundColor3, f.Visible, f.Parent = UDim2.fromScale(0.2, 0.2), 0, Color3.new(1, 0, 1), false, gui
	gui.Parent = p.PlayerGui
	local function flash()
		RS.RenderStepped:Wait()
		f.Visible = true
		local t = os.clock()
		while os.clock() - t < 0.2 do RS.RenderStepped:Wait() end
		f.Visible = false
		return t
	end
	local r = { a = flash(), shots = {} }
	local list, last, tris, draws, n0, d0 = {}, nil, 0, 0, 0, 0
	local parts, emitters, away = 0, 0, {}
	while os.clock() - r.a < 40 do
		local dt = RS.RenderStepped:Wait()
		local on, n = p:GetAttribute('FilmName'), p:GetAttribute('FilmShot')
		if on and not r.began then
			r.began, r.name, d0 = os.clock(), on, St.SceneDrawcallCount
		end
		if on then
			table.insert(list, dt)
			if n and n ~= last then table.insert(r.shots, { n, os.clock() }) last = n end
			local head = p.Character and p.Character:FindFirstChild('Head')
			if n and head then -- how much of each shot has his head outside the picture
				local a = away[tostring(n)] or { 0, 0 }
				local _, seen = workspace.CurrentCamera:WorldToViewportPoint(head.Position)
				a[1] += 1 a[2] += if seen then 0 else 1
				away[tostring(n)] = a
			end
			if #list % 12 == 0 then draws, tris = math.max(draws, St.SceneDrawcallCount), math.max(tris, St.SceneTriangleCount) end
			if #list == 90 then
				local set = workspace:FindFirstChild('ClientFlightFilm')
				for _, d in (if set then set:GetDescendants() else {}) do
					if d:IsA('BasePart') then parts += 1 elseif d:IsA('ParticleEmitter') then emitters += 1 end
				end
			end
		elseif r.began then
			break
		end
	end
	r.ended = os.clock()
	table.sort(list)
	local sum = 0 for _, d in list do sum += d end
	r.frames, r.mean = #list, sum / math.max(#list, 1) * 1000
	r.p95, r.worst = (list[math.max(1, math.ceil(#list * 0.95))] or 0) * 1000, (list[#list] or 0) * 1000
	r.draws0, r.draws, r.tris, r.parts, r.emitters = d0, draws, tris, parts, emitters
	r.log, r.fx, r.away = p:GetAttribute('FilmLog'), p:GetAttribute('QAFxPeak'), away
	task.wait(1.2)
	r.b = flash()
	p:SetAttribute('QAWatch', game:GetService('HttpService'):JSONEncode(r))
	task.wait(0.3)
	gui:Destroy()
end)
return 'watching'"""
# what a film must give back
STATE = """local L, c, H = game:GetService('Lighting'), workspace.CurrentCamera, game:GetService('HttpService')
local h, r = p.Character:FindFirstChildOfClass('Humanoid'), p.Character.HumanoidRootPart
local o = { clock = string.format('%.2f', L.ClockTime), bright = string.format('%.2f', L.Brightness), ambient = L.Ambient:ToHex(), outdoor = L.OutdoorAmbient:ToHex(),
	exposure = string.format('%.2f', L.ExposureCompensation), fov = math.floor(c.FieldOfView + 0.5), subject = tostring(c.CameraSubject), walk = h.WalkSpeed, jump = h.JumpHeight + h.JumpPower,
	stand = h.PlatformStand, humanoid = h:GetState().Name, anchored = r.Anchored, wings = p.Character:FindFirstChild('ConstellationWings') ~= nil, modal = p:GetAttribute('UIModalOpen') == true,
	film = tostring(p:GetAttribute('FilmName')), shot = tostring(p:GetAttribute('FilmShot')), prompts = game:GetService('ProximityPromptService').Enabled,
	x = math.floor(r.Position.X + 0.5), y = math.floor(r.Position.Y + 0.5), z = math.floor(r.Position.Z + 0.5) }
local A = L:FindFirstChildOfClass('Atmosphere') o.air = A and string.format('%.3f %s %s', A.Density, A.Color:ToHex(), A.Decay:ToHex())
local sky = L:FindFirstChildOfClass('Sky') o.sky = sky and string.match(sky.SkyboxBk, '%d+$')
local fx = {} for _, e in L:GetChildren() do if e:IsA('ColorCorrectionEffect') and e.Enabled then
	table.insert(fx, string.format('%s %.2f %.2f %.2f %s', e.Name, e.Brightness, e.Contrast, e.Saturation, e.TintColor:ToHex())) elseif e:IsA('BlurEffect') or e:IsA('DepthOfFieldEffect') then
	table.insert(fx, e.Name .. ' ' .. tostring(e.Enabled) .. (if e:IsA('BlurEffect') then string.format(' %.0f', e.Size) else '')) end end
table.sort(fx) o.effects = table.concat(fx, ', ')
local g = {} for _, d in game:GetService('SoundService'):GetDescendants() do if d:IsA('SoundGroup') then table.insert(g, string.format('%s %.2f', d.Name, d.Volume)) end end table.sort(g) o.sound = table.concat(g, ', ')
local on = {} for _, d in p.PlayerGui:GetChildren() do if d:IsA('ScreenGui') and d.Enabled and d.Name ~= 'QAFlash' then table.insert(on, d.Name) end end table.sort(on) o.guis = table.concat(on, ' ')
local kids = {} for _, d in workspace:GetChildren() do if d:IsA('Folder') or d:IsA('Model') then table.insert(kids, d.Name .. (if d.Name == 'World' or d:IsA('Model') then '' else ':' .. #d:GetChildren())) end end table.sort(kids) o.world = table.concat(kids, ' ')
local rig, mod, seen = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')].TrainRig, 0, {}
for _, d in rig:GetDescendants() do if d:IsA('BasePart') then mod += d.LocalTransparencyModifier if d.Transparency < 1 and d.Parent.Name ~= 'TrainPad' and not table.find(seen, d.Parent.Name) then table.insert(seen, d.Parent.Name) end end end
o.pen, o.penHidden = table.concat(seen, ' '), mod
return 'STATE ' .. H:JSONEncode(o)"""
REDUCED = "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = %s }) task.wait(1.5) return 1"
ERRORS = r"error|Stack Begin|attempt to|unknown sound|FlightFilm\]|WorkshopFilm|WorkshopBeat|infinite yield"


def client(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or ["?"])[-1]


def grab(tag, text):
    m = re.search(tag + r" (\{.*\})", text)
    return json.loads(m.group(1)) if m else {}


def attr(name, value):
    client(f"p:SetAttribute('{name}', {value}) return 1")


def film(on):
    r = studio.call("video_capture", {"is_start": on, "datamodel_type": "Client"})
    v = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    return pathlib.Path(v.group(1).replace("\\\\", "\\")) if v else None


def mouse(**kw):
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", **kw}, {"action": "wait", "wait_time_ms": 120}, {"action": "mouseButtonClick", "mouse_button": "left", **kw}]})


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def at_pad():
    s = [float(x) for x in client(SPOT).split()[1:]]
    studio.run(f"local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.lookAt(Vector3.new({s[0]}, {s[1]}, {s[2]}), Vector3.new({s[3]}, {s[1]}, {s[4]}))) return 1", "Server")
    time.sleep(1.2)
    return s


def window():
    """the Workshop's window, opened by a real E at the pad when it is not open"""
    if client("return tostring(p:GetAttribute('UIModalOpen'))").endswith("true"):
        return "already open"
    at_pad()
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "E"}]})
    time.sleep(1.5)
    if client("return tostring(p:GetAttribute('UIModalOpen'))").endswith("true"):
        return "E at the pad"
    attr("QAOpenScreen", "''")
    attr("QAOpenScreen", "'Workshop'")
    time.sleep(1.5)
    return "seam QAOpenScreen (the key press did not open it)"


def shut():
    attr("QAOpenScreen", "'Workshop'")
    attr("QAOpenScreen", "''")
    time.sleep(0.8)


def differ(a, b):
    return {k: [a.get(k), b.get(k)] for k in {**a, **b} if a.get(k) != b.get(k)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is playtesting")
    studio_win.run("big")
    dev, tier, calm = PC, 3, False
    label = {d[0]: d for d in ui_sweep.DEVICES}
    print("device", ui_sweep.set_device(*label[dev][1:], "Edit").strip()[-14:])
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    report = {}
    try:
        for _ in range(60):
            if client(READY).endswith("ready"):
                break
            time.sleep(2)
        time.sleep(2)
        print("at the pad", at_pad(), flush=True)
        report["hub before"] = grab("STATE", client(STATE))
        for name in WANT:
            d, t, how = CASES[name]
            rec, t0 = {}, time.time()
            if d != dev:
                shut()
                print("device", ui_sweep.set_device(*label[d][1:], "Client").strip()[-14:])
                dev = d
                time.sleep(1.5)
            if t != tier:
                shut()
                studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{t}:400000000') return 1", "Server")
                tier = t
                time.sleep(2)
            if how.get("Raise"):
                shut()
                print("  ", client(RAISE % how["Raise"]))
                time.sleep(1)
            if (how.get("Calm") is True) != calm:
                calm = not calm
                shut()
                client(REDUCED % ("true" if calm else "false"))
            attr("QACineFresh", "true" if how.get("Whole") else "nil")
            if how.get("Buy"):
                rec["window"] = window()
                if name in ("size", "p_size"):  # the window itself, its cards landed
                    time.sleep(1.5)
                    shot(f"window_{d}")
                path, who = client(BUTTON % how["Buy"])[5:].rsplit(" ", 1)
            else:
                shut()
                at_pad()
            before = grab("STATE", client(STATE))
            if not how.get("Bare"):
                review_play.front()
                film(True)
            client(WATCH)
            time.sleep(0.4)
            if how.get("Buy"):
                mouse(instance_path=f"game.Players.{who}.PlayerGui.{path}")
                time.sleep(1)
                if client("return tostring(p:GetAttribute('FilmName'))").endswith("nil"):  # a click can miss under device emulation
                    time.sleep(1)
                    if client("return tostring(p:GetAttribute('FilmName'))").endswith("nil"):
                        rec["press"] = "the real click did not start it: pressed through the seam QAPress"
                        client(f"p:SetAttribute('QAPress', '') task.wait(0.05) p:SetAttribute('QAPress', '{path}') return 1")
            else:
                attr("QAWorkshopFilm", "nil")
                attr("QAWorkshopFilm", studio.lstr(json.dumps(how["Play"])))
            for _ in range(4 if how.get("Tap") else 0):
                time.sleep(0.6)
                if client("return tostring(p:GetAttribute('FilmName'))").endswith("nil"):
                    break  # the window is back: a click would land on it
                mouse(x=700, y=420)
            for _ in range(40):
                raw = client("return 'WATCH ' .. tostring(p:GetAttribute('QAWatch'))")
                if "{" in raw:
                    break
                time.sleep(1)
            clip = None if how.get("Bare") else film(False)
            rec["watch"] = grab("WATCH", raw)
            after = grab("STATE", client(STATE))
            rec["left"] = differ(before, after)
            if clip:
                shutil.copyfile(clip, OUT / f"{name}_raw.mp4")
            w = rec["watch"]
            report[name] = rec
            away = ", ".join(f"shot {k} {100 * b / a:.0f} %" for k, (a, b) in sorted((w.get("away") or {}).items(), key=lambda x: float(x[0])) if b)
            print(f"{name}: {w.get('log')}\n   mean {w.get('mean', 0):.1f} ms, p95 {w.get('p95', 0):.1f}, worst {w.get('worst', 0):.1f} over {w.get('frames')} frames | fx peak {w.get('fx')} a second | "
                  f"draws {w.get('draws0')} -> {w.get('draws')}, tris {w.get('tris')}, parts {w.get('parts')}, emitters {w.get('emitters')} | {rec.get('window', '')} {rec.get('press', '')} | {time.time() - t0:.0f} s\n"
                  f"   his head outside the picture: {away or 'never'}\n   not as before: {json.dumps(rec['left'])}", flush=True)
            if not w.get("began"):
                print("   it did not play; console:", errors()[-6:], flush=True)
                if name == WANT[0]:
                    break  # nothing will: give Studio back
        shut()
        time.sleep(2)
        report["hub after"] = grab("STATE", client(STATE))
        print("the hub with the window shut, not as before:", json.dumps(differ(report["hub before"], report["hub after"])))
        report["errors"] = errors()
        print("errors", len(report["errors"]))
        for x in report["errors"][-14:]:
            print("   ", x)
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        (OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        time.sleep(2)
        studio.run('local S = game:GetService("ServerStorage") S:SetAttribute("TestOldSave", nil) S:SetAttribute("TestWing", nil) '
                   'local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") task.wait(1) return 1', "Edit")


def errors():
    con = studio.call("get_console_output", {})
    return [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x)[:300] for x in con.splitlines() if re.search(ERRORS, x, re.I) and "TeamCreate" not in x and "DataStore" not in x][-40:]


# ---------------------------------------------------------------------------------------------- the sheets

def flashes(clip):
    """the clip's seconds at which the magenta patch comes on (on a phone it starts beside the notch)"""
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(clip), "-vf", "fps=60,crop=iw*0.07:ih*0.1:iw*0.09:ih*0.02,scale=4:4:flags=area,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8)
    f = f[: len(f) // 48 * 48].reshape(-1, 16, 3).astype(float).mean(axis=1)
    on = (f[:, 0] > 170) & (f[:, 2] > 170) & (f[:, 1] < 110)
    return [i / 60 for i in range(len(on)) if on[i] and (i == 0 or not on[i - 1])]


def cut(name, rec):
    clip, w = OUT / f"{name}_raw.mp4", rec.get("watch") or {}
    if not clip.exists() or not w.get("began"):
        return
    seen = flashes(clip)
    if not seen:
        print(name, "no flash in the clip")
        return
    off = seen[-1] - w["b"]  # the last patch is always in the clip; the first one only if the recorder was already running
    drift = min((abs(x - off - w["a"]) for x in seen[:-1]), default=None)
    marks = w["shots"] + [[None, w["ended"]]]
    font, cells = ImageFont.load_default(20), []
    for (n, a), (_, b) in zip(marks, marks[1:]):
        for u in (0.05, 0.5, 0.9):
            raw = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{max(0, a + (b - a) * u + off):.3f}", "-i", str(clip), "-frames:v", "1", "-vf", "scale=640:-2", "-f", "image2pipe", "-c:v", "png", "-"],
                                 capture_output=True).stdout
            im = Image.open(io.BytesIO(raw)).convert("RGB") if raw else Image.new("RGB", (640, 360))
            ImageDraw.Draw(im).text((8, 4), f"{name} {n}  {a - w['began'] + (b - a) * u:.2f} s", fill=(255, 240, 60), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
            cells.append(im)
    wide, high = cells[0].size
    for page in range(0, len(cells), 12):  # four shots a page
        part = cells[page:page + 12]
        big = Image.new("RGB", (wide * 3, high * -(-len(part) // 3)))
        for i, im in enumerate(part):
            big.paste(im.resize((wide, high)), (i % 3 * wide, i // 3 * high))
        big.save(OUT / f"{name}_{page // 12 + 1}.jpg", quality=88)
    a, b = w["began"] + off - 0.3, w["ended"] + off + 0.25
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{max(0, a):.3f}", "-to", f"{b:.3f}", "-i", str(clip), "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(OUT / f"{name}.mp4")], capture_output=True)
    print(f"{name}: sheet and clip, first patch off by {drift if drift is None else round(drift, 3)} s", flush=True)


if __name__ == "__main__":
    if "cut" not in ARGS:
        main()
    if "nocut" not in ARGS:
        data = json.loads((OUT / "report.json").read_text(encoding="utf-8"))
        for key in WANT:
            if key in data:
                cut(key, data[key])
