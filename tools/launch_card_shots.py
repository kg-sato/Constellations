"""The launch power card and the launch bar in one Play a device: a real drag of the slider over all the sections his wings reach and back
(slowly, then fast), a still of the card on every section, and the bar's marker held at both ends of the tube.
    python tools/studio_lock.py <name> -- python tools/launch_card_shots.py <tag> [pc_16x9] [phone_20x9] [tier=12] [calm] [brief] [dry]
In qa/scenes/shots/: <tag>_<device>.mp4, <tag>_<device>_drag.jpg (5 pictures a second), <tag>_<device>_cards.jpg (the card on every
section), <tag>_<device>_ends.jpg (the marker at the foot and at the top, enlarged). tier = the wings he wears: 12 reach
sections 3 to 12, 2 the first two. brief = no stills of the sections. calm = Reduced Motion. dry = no Play: only cut the sheets
again. Prints which sections the card showed on the way, how many scenes were seen at once, the frame rate and the session's
script errors."""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_play, studio, studio_win, ui_sweep  # noqa: E402
from PIL import Image  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "scenes" / "shots"
FF = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
A = sys.argv[1:]
TAG = A[0]
DEVS = [d for d in A[1:] if d in {x[0] for x in ui_sweep.DEVICES}] or ["pc_16x9"]
LP = "local p = game:GetService('Players').LocalPlayer "
TIER = next((int(a[5:]) for a in A if a.startswith("tier=")), 12)
SAVE = {"WingPower": 900000, "WingTier": TIER, "EquippedWingTier": TIER, "Stardust": 88000, "TotalFlights": 40, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 12, "Workshop": {k: TIER for k in ("WingSize", "TopSpeed", "Glide")}, "ClaimedMilestones": {str(z): True for z in range(1, 13)}, "Settings": {"ReducedMotion": "calm" in A}}
# where the slider, the card and the bar are, and the share of the slider's way at which each section begins
WHERE = LP + """local g = p.PlayerGui.LaunchUI
local W = require(game:GetService('ReplicatedStorage').Config.WingsConfig).List[tonumber(p:GetAttribute('EquippedWingTier')) or tonumber(p:GetAttribute('WingTier')) or 12]
local t, h, c, b = g.PowerCard:FindFirstChild('Track', true), g.PowerCard.Body.SliderHit, g.PowerCard.Body, g:FindFirstChild('Marker', true).Parent
local function r(f) return string.format('%.1f,%.1f,%.1f,%.1f', f.AbsolutePosition.X, f.AbsolutePosition.Y, f.AbsoluteSize.X, f.AbsoluteSize.Y) end
local e = g:FindFirstAncestorWhichIsA('PlayerGui') local probe = Instance.new('ScreenGui') probe.ScreenInsets = Enum.ScreenInsets.None probe.Parent = e
local f = Instance.new('Frame') f.Size = UDim2.fromScale(1, 1) f.Parent = probe task.wait() local whole = r(f) probe:Destroy()
return 'AT ' .. table.concat({ r(t), r(h), r(c), r(b), whole, tostring(require(game:GetService('ReplicatedStorage').Shared.LuckMath).Flies(W.Tier, W.Tier)) }, '|')"""
WATCH = LP + """local g = p.PlayerGui.LaunchUI
local log, most, n, t0 = {}, 0, 0, os.clock()
_G.QACard = game:GetService('RunService').Heartbeat:Connect(function()
  local s = g:FindFirstChild('Sky', true) if not s then return end
  n += 1
  local seen = 0
  for _, f in s:GetChildren() do if f:IsA('CanvasGroup') and f.Visible and f.GroupTransparency < 0.999 then seen += 1 end end
  most = math.max(most, seen)
  local d = string.match(g.PowerCard.Body.Destination.ContentText, 'in: (.+)$')
  if log[#log] ~= d then table.insert(log, d) end
  p:SetAttribute('QACard', string.format('%d scenes at most, %d fps | %s', most, n / (os.clock() - t0), table.concat(log, ' > ')))
end) return 1"""
FINGER = LP + """local UIS = game:GetService('UserInputService')
local vi = UIS:CreateVirtualInput() vi.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
local x, w, y, S = %f, %f, %f, Enum.UserInputState
vi:SendTouch(3, S.Begin, Vector2.new(x + w * %f, y))
for _, k in { %s } do vi:SendTouch(3, S.Change, Vector2.new(x + w * k, y)) task.wait(%f) end
vi:SendTouch(3, S.End, Vector2.new(x + w * %f, y)) return 1"""
# the marker is held where it is lowest and where it is highest: a copy of the bar as it stands at that moment, over the hidden one
HOLD = LP + """local g, RS = p.PlayerGui.LaunchUI, game:GetService('RunService')
local m = g:FindFirstChild('Marker', true) local bar = m.Parent
local t0, top = os.clock(), %s
local lo, hi = math.huge, -math.huge
while os.clock() - t0 < 5 do RS.RenderStepped:Wait() local y = m.Position.Y.Scale lo, hi = math.min(lo, y), math.max(hi, y) end
t0 = os.clock()
while os.clock() - t0 < 6 do RS.RenderStepped:Wait() local y = m.Position.Y.Scale if (top and y < lo + 0.004) or (not top and y > hi - 0.004) then break end end
local c = bar:Clone() c.Name = 'QAHeld' c.Parent = bar.Parent
bar.Visible = false
task.delay(4, function() c:Destroy() bar.Visible = true end)
return string.format('held at %%.3f of the way down (%%.3f .. %%.3f)', m.Position.Y.Scale, lo, hi)"""


def still(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def last(code):
    return (studio.run(code, "Client").strip().splitlines() or [""])[-1]


def where():
    r = last(WHERE)
    if not r.startswith("AT "):
        raise SystemExit("no launch card: " + r[-300:])
    *boxes, reach = r[3:].split("|")
    return [[float(v) for v in b.split(",")] for b in boxes], float(reach)


def drag(dev, at, ks, wait):
    """a real mouse (on a phone a real finger) from the first of the slider's shares over all the others"""
    (x, _, w, _), (_, hy, _, hh) = at[0], at[1]
    y = hy + hh * .75
    if dev.startswith("phone"):
        return studio.run(FINGER % (x, w, y, ks[0], ", ".join(f"{k:.4f}" for k in ks), wait, ks[-1]), "Client")
    acts = [{"action": "moveTo", "x": round(x + w * ks[0]), "y": round(y)}, {"action": "mouseButtonDown", "mouse_button": "left"}]
    for k in ks:
        acts += [{"action": "moveTo", "x": round(x + w * k), "y": round(y)}, {"action": "wait", "wait_time_ms": round(wait * 1000)}]
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": acts + [{"action": "mouseButtonUp", "mouse_button": "left"}]})


def one(dev):
    label, name, w, h = next(d for d in ui_sweep.DEVICES if d[0] == dev)
    base = f"{TAG}_{dev}"
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    note = {"cards": []}
    try:
        for _ in range(30):
            if last(LP + "return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
                break
            time.sleep(1.5)
        ui_sweep.set_device(name, w, h, "Client")
        time.sleep(4)
        studio.run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1", "Client")
        time.sleep(2)
        at, reach = where()
        note["at"] = at
        print(dev, "wings reach", round(reach), "| power", last(LP + "return p.PlayerGui.LaunchUI.PowerCard.Body.Value.Text"), flush=True)
        review_play.front()
        studio.run(WATCH, "Client")
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        slow = [i / 18 for i in range(19)]  # a clip holds 30 s, and the mouse takes 0.3 s from place to place
        drag(dev, at, slow, .09)
        drag(dev, at, slow[::-1], .09)
        time.sleep(.6)
        for _ in range(2):  # over all of them in a quarter of a second, and back
            drag(dev, at, [0, .15, .3, .45, .6, .75, .9, 1, .85, .7, .55, .4, .25, .1, 0] if dev.startswith("phone") else [0, 1, 0], .016)
        time.sleep(1.2)
        m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if m:
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"{base}.mp4")
        print(dev, last(LP + "return tostring(p:GetAttribute('QACard'))"), flush=True)
        if "brief" not in A:
            z = [0, 900, 1950, 3100, 4300, 5450, 6350, 7400, 8550, 9800, 11150, 12600, 14150]
            for n in range(1, 13):
                k = ((z[n - 1] + z[n]) / 2 / reach - .1) / .9
                if 0 <= k <= 1:
                    drag(dev, at, [k, k], .03)
                    time.sleep(.75)
                    still(f"{base}_card{n:02d}")
                    note["cards"].append(n)
        for i, top in enumerate(("false", "true")):
            print(dev, last(HOLD % top), flush=True)
            time.sleep(.3)
            still(f"{base}_end{i}")
            time.sleep(3.6)
        print(dev, "scenes, cost of a frame:", last(LP + "return tostring(p:GetAttribute('QATierScenes')) .. ', ' .. tostring(p:GetAttribute('QATierCostUs')) .. ' us'"), flush=True)
        log = studio.call("get_console_output", {}).splitlines()
        bad = [i for i, x in enumerate(log) if re.search(r"error|Stack Begin|attempt to|infinite yield|failed", x, re.I) and "TeamCreate" not in x and "No asset content representation" not in x]
        print(dev, "errors", len(bad), *(re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for i in bad[:4] for x in log[max(0, i - 1):i + 4]), sep="\n   ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
    (OUT / f"{base}.json").write_text(json.dumps(note), encoding="utf-8")


def cut(dev):
    base = OUT / f"{TAG}_{dev}"
    note = json.loads(base.with_suffix(".json").read_text(encoding="utf-8"))
    _, _, card, bar, whole = note["at"]

    def crop(im, box, grow):
        """a rectangle of the interface out of a picture of the whole screen"""
        k = im.width / whole[2]
        x, y, w, h = box
        x, y = x - whole[0], y - whole[1]
        return im.crop([round(v * k) for v in (x - grow * w, y - grow * h, x + w + grow * w, y + h + grow * h)])
    clip = base.with_suffix(".mp4")
    if clip.exists():
        x, y, w, h = card[0] - whole[0], card[1] - whole[1], card[2], card[3]
        f = f"crop=iw*{w / whole[2]:.5f}:ih*{h / whole[3]:.5f}:iw*{x / whole[2]:.5f}:ih*{y / whole[3]:.5f},fps=5,scale=240:-2,tile=8x19"
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(clip), "-vf", f, "-frames:v", "1", "-q:v", "3", str(base) + "_drag.jpg"], check=False)
    for kind, names, box, grow, cols, wide in (("cards", [f"card{n:02d}" for n in note["cards"]], card, .03, 3, 620), ("ends", ["end0", "end1"], bar, .35, 2, 520)):
        ims = [crop(Image.open(f"{base}_{n}.png").convert("RGB"), box, grow) for n in names if pathlib.Path(f"{base}_{n}.png").exists()]
        if ims:
            ims = [i.resize((wide, round(i.height * wide / i.width)), Image.LANCZOS) for i in ims]
            hh = ims[0].height
            sheet = Image.new("RGB", (cols * wide, -(-len(ims) // cols) * hh))
            for i, im in enumerate(ims):
                sheet.paste(im, (i % cols * wide, i // cols * hh))
            sheet.save(f"{base}_{kind}.jpg", quality=88)
            print("sheet", f"{base}_{kind}.jpg", sheet.size, flush=True)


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
