"""The launch bar, filmed: onto the pad on a seasoned save, some rounds of the marker, one press, the hit and the take-off's start.
    python tools/studio_lock.py <name> -- python tools/flight_bar.py <tag> [pc_16x9] [phone_20x9] [Perfect|Good|Miss|click] [wing=3] [calm] [first] [dry]
Per device, in qa/flight/: <tag>_<device>.mp4, <tag>_<device>_aim.jpg (one round of the marker), <tag>_<device>_hit.jpg (from just before
the press, 30 pictures a second) and three stills. Perfect, Good and Miss let FlightClient's AutoTest press when the marker is there;
click is a real click on the LAUNCH button (on a phone a real finger), wherever the marker is. calm = Reduced Motion. first = a player who never flew (the hint,
no power card). dry = no Play: only cut the sheets again.
Prints the timing the game gave, the frame rate, the longest step of the camera round the press, the smallest touch target and the session's script errors."""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_play  # noqa: E402
import studio, studio_win, ui_sweep  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "flight"
FF = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
A = sys.argv[1:]
TAG = A[0]
DEVS = [d for d in A[1:] if d in {x[0] for x in ui_sweep.DEVICES}] or ["pc_16x9"]
HOW = next((a for a in A[1:] if a in ("Perfect", "Good", "Miss", "click")), "Perfect")
WING = next((a[5:] for a in A[1:] if a.startswith("wing=")), "3")
CALM = "calm" in A
LP = "local p = game:GetService('Players').LocalPlayer "
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 0 if "first" in A else 6, "Settings": {"ReducedMotion": CALM}}
# a second of frames is counted, then the press: AutoTest's, or the real click this waits for. The buttons go at the press
PRESS = LP + """local RS, g, how = game:GetService('RunService'), p.PlayerGui.LaunchUI, '%s'
local cam, last, jump = workspace.CurrentCamera, nil, 0
local see = RS.Heartbeat:Connect(function() local at = cam.CFrame.Position jump = math.max(jump, (at - (last or at)).Magnitude) last = at end)
local t0, n = os.clock(), 0
while os.clock() - t0 < 1 do n += 1 RS.RenderStepped:Wait() end
if how ~= 'click' then p:SetAttribute('AutoTest', '1:' .. how) end
t0 = os.clock()
while os.clock() - t0 < 8 and g.LaunchHolder.Visible do RS.RenderStepped:Wait() end
local at = os.clock()
task.wait(0.25)
see:Disconnect()
p:SetAttribute('AutoTest', nil)
return string.format('%%s %%s, %%d fps, the view (%%s) moves %%.1f studs a frame at most |%%.3f', g.Result.Text.Text, g.Result.Streak.Text, n, cam.CameraType.Name, jump, os.clock() - at)"""

SEEN = LP + """local b, UIS = p.PlayerGui.LaunchUI.LaunchHolder.Inner.Launch, game:GetService('UserInputService')
p:SetAttribute('QAFelt', nil)
b.InputBegan:Connect(function(i) if i.UserInputType.Name ~= 'MouseMovement' then p:SetAttribute('QAFelt', i.UserInputType.Name) end end)
"""
FINGER = """local vi = UIS:CreateVirtualInput()
vi.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
local at = b.AbsolutePosition + b.AbsoluteSize / 2
vi:SendTouch(3, Enum.UserInputState.Begin, at) task.wait(0.06) vi:SendTouch(3, Enum.UserInputState.End, at) return 1"""

def still(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})

def sheet(clip, start, fps, n, cols, out, w):
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{max(0, start):.3f}", "-i", str(clip), "-map", "0:v:0", "-vf",
                    f"fps={fps},scale={w}:-2,tile={cols}x{-(-n // cols)}", "-frames:v", "1", "-q:v", "3", str(out)], check=False)
    print("sheet", out, flush=True)

def one(dev):
    label, name, w, h = next(d for d in ui_sweep.DEVICES if d[0] == dev)
    base = f"{TAG}_{dev}"
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    note = {}
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1.5)
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{WING}:4200') return 1", "Server")
        ui_sweep.set_device(name, w, h, "Client")
        time.sleep(5)
        studio.run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1", "Client")
        time.sleep(1.6)
        for i in range(3):
            still(f"{base}_{i + 1}")
            time.sleep(0.13)
        print(dev, studio.run(LP + """local g, least, who = p.PlayerGui.LaunchUI, math.huge, ''
for _, b in g:GetDescendants() do
  if b:IsA('GuiButton') and b.Visible and b.Name ~= 'TapCatcher' and b.AbsoluteSize.X > 0 then
    local a, on = b, true
    while a and a ~= g do if a:IsA('GuiObject') and not a.Visible then on = false end a = a.Parent end
    local m = math.min(b.AbsoluteSize.X, b.AbsoluteSize.Y)
    if on and m < least then least, who = m, b.Name end
  end
end
return string.format('smallest button %s %.0f px, view %s, %d pieces', who, least, tostring(workspace.CurrentCamera.ViewportSize), #g:GetDescendants())""", "Client").splitlines()[-1], flush=True)
        review_play.front()
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        t0 = time.time()
        time.sleep(1.6)
        clicked = None
        if HOW == "click":
            time.sleep(1)
            me = studio.run(LP + "return p.Name", "Client").strip().splitlines()[-1]
            if dev.startswith("pc"):
                studio.run(SEEN, "Client")
                studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                    {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": f"game.Players.{me}.PlayerGui.LaunchUI.LaunchHolder.Inner.Launch"}]})
            else:
                studio.run(SEEN + FINGER, "Client")
            clicked = time.time() - t0 - 0.1
            print(dev, "the button felt", studio.run(LP + "return tostring(p:GetAttribute('QAFelt'))", "Client").splitlines()[-1], flush=True)
        r = studio.run(PRESS % HOW, "Client").splitlines()[-1]
        note["press"] = clicked or time.time() - t0 - float(r.split("|")[-1])
        time.sleep(4.2)
        print(dev, r, "| state", studio.run(LP + "return tostring(p:GetAttribute('ActiveState')) .. ' ' .. tostring(p:GetAttribute('FilmLog') or p:GetAttribute('FilmName'))", "Client").splitlines()[-1], flush=True)
        m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if m:
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"{base}.mp4")
        log = studio.call("get_console_output", {}).splitlines()
        bad = [i for i, x in enumerate(log) if re.search(r"error|Stack Begin|attempt to|infinite yield|failed", x, re.I) and "TeamCreate" not in x and "No asset content representation" not in x]
        print(dev, "errors", len(bad), *(re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for i in bad[:4] for x in log[max(0, i - 1):i + 4]), sep="\n   ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
    (OUT / f"{base}.json").write_text(json.dumps(note), encoding="utf-8")

def cut(dev):
    clip = OUT / f"{TAG}_{dev}.mp4"
    note = OUT / f"{TAG}_{dev}.json"
    if clip.exists() and note.exists():
        press = json.loads(note.read_text(encoding="utf-8")).get("press", 2)
        w = 380 if dev.startswith("pc") else 420
        sheet(clip, 0.3, 12, 12, 4, OUT / f"{TAG}_{dev}_aim.jpg", w)
        sheet(clip, press - 0.45, 30, 48, 6, OUT / f"{TAG}_{dev}_hit.jpg", w)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if "dry" not in A:
        if studio.playing():
            raise SystemExit("Studio is in Play: someone is playtesting")
        studio_win.run("show")
        for d in DEVS:
            one(d)
    for d in DEVS:
        cut(d)
