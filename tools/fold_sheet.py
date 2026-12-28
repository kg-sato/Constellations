"""One contact sheet for each folding pair of wings in the game: standing, walking, running, take-off, flight from behind, a turn to each side, a dive and the stall, flight from the front.
Also its card in the Wings window and on the offer card. Starts and stops Play.
    python tools/studio_lock.py <name> -- python tools/fold_sheet.py <folder> <tier,tier ...> [parts: sheet,card,low,calm,sound,crowd,opening,icons,tucked]
low, calm = a short flight in Performance Mode, under Reduced Motion; sound = how often the pair's own beat is heard in a flight; crowd = six pairs in the air, five of them as Performance Mode draws them;
tucked = <folder>_tucked.jpg, every pair from behind, standing and walking; icons = each pair in the New Wings popup and the Wings window, on a PC and a phone, and <folder>_icons.jpg, the popup's pictures side by side;
opening = a new player's first film with the first of these pairs on his back. The clips stay beside the sheets."""
import json, os, pathlib, re, subprocess, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
a = sys.argv[1:]
sys.argv = sys.argv[:1]                             # fold_clips reads the same argv
import studio, clip_recorder as C, flight_feel_lib as fl, fold_clips as fc  # noqa: E401,E402

OUT = pathlib.Path(a[0]).resolve()
TIERS = [int(t) for t in a[1].split(",")]
PARTS = (a[2] if len(a) > 2 else "sheet,card").split(",")
SS, LP, ROOT = fc.SS, fl.LP, fc.ROOT
SAVE = dict(fc.SAVE, WingTier=16, EquippedWingTier=TIERS[0], BestZone=16)
LATE = 2.3                                          # seconds the film runs before its file has a size (measured on the first six sheets)
NOW = "DateTime.now().UnixTimestampMillis / 1000"    # the same clock as time.time() here
GROUND = "{2.6, 'stand'}, {2.2, 'walk', 0.5, 0}, {1.3, 'run', -1, 0}, {0.9, 'stand'}, {0.05, 'jump'}, {1.6, 'stand'}"
LOOKS = LP + """local RS, cam = game:GetService('RunService'), workspace.CurrentCamera
RS:UnbindFromRenderStep('FoldLens')
local t0 = os.clock()
RS:BindToRenderStep('FoldLens', 3000, function()
  local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
  if not r then return end
  local cf, t = CFrame.new(r.Position) * r.CFrame.Rotation, os.clock() - t0
  local eye = if t < 0.8 then Vector3.new(0, 2.5, 13) elseif t < 1.6 then Vector3.new(13, 2, 2) elseif t < 2.4 then Vector3.new(-5, 2, -12) else Vector3.new(0, 4, 14)
  cam.CFrame = CFrame.lookAt(cf * eye, r.Position + Vector3.new(0, 0.6, 0))
end) return 1"""
# flies with a stick of its own and writes down when what began
FLY = LP + f"""local t = os.clock()
while (p:GetAttribute('ActiveState') ~= 'Flying' or p:GetAttribute('FilmName')) and os.clock() - t < 30 do task.wait() end
local up, s, out = {NOW}, os.clock(), {{}}
local plan = {{ {{ 0, 'straight', 0, 0 }}, {{ 2.6, 'right', 1, 0 }}, {{ 4.6, 'left', -1, 0 }}, {{ 6.8, 'level', 0, 0 }}, {{ 7, 'front', 0, 0 }}, {{ 8, 'dive', 0, -1 }}, {{ 9.6, 'climb', 0, 1 }}, {{ 10.6, 'on', 0, 0 }} }}
local n, RS, cam = 0, game:GetService('RunService'), workspace.CurrentCamera
local function front(on) -- a second from in front of him
  RS:UnbindFromRenderStep('FoldFront')
  if on then RS:BindToRenderStep('FoldFront', 3000, function()
    local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
    if r then local v = (r.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit cam.CFrame = CFrame.lookAt(r.Position + v * 15 + Vector3.new(0, 3, 0), r.Position) end
  end) end
end
while p:GetAttribute('ActiveState') == 'Flying' and os.clock() - s < SECONDS do
  local x = plan[n + 1]
  if x and os.clock() - s >= x[1] then n += 1 p:SetAttribute('QASteerX', x[3]) p:SetAttribute('QASteerY', x[4]) front(x[2] == 'front') table.insert(out, x[2] .. ' ' .. tostring({NOW})) end
  task.wait()
end
front(false) p:SetAttribute('QASteerX', nil) p:SetAttribute('QASteerY', nil)
table.insert(out, 'end ' .. tostring({NOW}))
task.wait(1.2)
return 'FLY up ' .. tostring(up) .. ' ' .. table.concat(out, ' ')"""


# counts the wing sounds that begin (by their recording) from now on
HEAR = """local A, ids, on, n = require(game:GetService('ReplicatedStorage'):FindFirstChild('AudioConfig', true)).Sounds, {}, {}, {}
for _, k in { 'WingLeather', 'WingGlass', 'WingPaper', 'WingMetal', 'WingSoft' } do ids[A[k].Id] = k n[k] = 0 end
local list = {}
for _, d in game:GetDescendants() do local ok, s = pcall(function() return d:IsA('Sound') and ids[d.SoundId] and d end) if ok and s then table.insert(list, s) end end
game:GetService('SoundService').DescendantAdded:Connect(function(d) if d:IsA('Sound') then table.insert(list, d) end end)
game:GetService('RunService').Heartbeat:Connect(function()
  for _, s in list do
    local k = ids[s.SoundId]
    if k then
      if s.IsPlaying and not on[s] then n[k] += 1 end
      on[s] = s.IsPlaying
    end
  end
  local out = {} for k, c in n do if c > 0 then table.insert(out, k .. ' ' .. c) end end
  p:SetAttribute('QAHeard', table.concat(out, ', '))
end) return 1"""


def last(code, dm="Client"):
    return studio.run(code, dm).strip().splitlines()[-1].strip('"')


def again():
    studio.run("game:GetService('Players'):GetPlayers()[1]:LoadCharacter() return 1", "Server")
    time.sleep(3.5)


def flight(seconds):
    studio.run(fl.M1, "Server")
    w = last(FLY.replace("SECONDS", str(seconds))).split()
    w = w[w.index("FLY") + 1:]
    again()
    return {k: float(v) for k, v in zip(w[::2], w[1::2])}


def settings(**kw):
    studio.run("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { %s }) task.wait(1.2) return 1" % ", ".join(f"{k} = {str(v).lower()}" for k, v in kw.items()), "Client")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name})


RECT = LP + """local best = nil
for _, d in p.PlayerGui:GetDescendants() do
  if d:IsA('ViewportFrame') and d.Name == 'Wing' and d.CurrentCamera and d.Parent:IsA('GuiObject') and d.AbsoluteSize.X > 20 then
    local on, q = true, d while q and q:IsA('GuiObject') do on = on and q.Visible q = q.Parent end
    if on then best = d.Parent end
  end
end
if not best then return 'none' end
local g, v = best:FindFirstAncestorWhichIsA('ScreenGui'), workspace.CurrentCamera.ViewportSize
local top = if g.IgnoreGuiInset then 0 else game:GetService('GuiService'):GetGuiInset().Y
return string.format('RECT %.4f %.4f %.4f %.4f', best.AbsolutePosition.X / v.X, (best.AbsolutePosition.Y + top) / v.Y, best.AbsoluteSize.X / v.X, best.AbsoluteSize.Y / v.Y)"""


def icons():
    import ui_sweep
    from PIL import Image
    pics = {}
    for label, dev, w, h in [d for d in ui_sweep.DEVICES if d[0] in ("pc_16x9", "phone_20x9")]:
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(2)
        for t in TIERS:
            fl.POWER.setdefault(max(t - 1, 1), 900000)
            fl.wing(max(t - 1, 1))
            if t > 1:
                studio.run(LP + "p:SetAttribute('QAOffer', 'Wing') return 1", "Client")
                time.sleep(1.8)
                r = last(RECT)
                shot(f"{label}_T{t:02d}_popup")
                studio.run(LP + "p:SetAttribute('QAOffer', nil) return 1", "Client")
                if r.startswith("RECT"):
                    im = Image.open(OUT / f"{label}_T{t:02d}_popup.png").convert("RGB")
                    x, y, a_, b_ = (float(v) for v in r.split()[1:])
                    pics[label, t] = im.crop((int(x * im.width), int(y * im.height), int((x + a_) * im.width), int((y + b_) * im.height))).resize((240, 240))
                else:
                    print(label, t, "no popup picture", r, flush=True)
            if t % 3 == 1:                          # the window shows three pairs side by side
                fl.wing(t)
                studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Wings') return 1", "Client")
                time.sleep(1.8)
                shot(f"{label}_T{t:02d}_window")
                studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
                time.sleep(0.5)
        studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Shop') return 1", "Client")
        time.sleep(1.8)
        shot(f"{label}_shop")
        studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
    page = Image.new("RGB", (8 * 246, 4 * 246), (20, 20, 40))
    for (label, t), im in pics.items():
        page.paste(im, (((t - 1) % 8) * 246, ((t - 1) // 8 + 2 * (label != "pc_16x9")) * 246))
    page.save(OUT.with_name(OUT.name + "_icons.jpg"), quality=92)
    print("PICTURE", OUT.with_name(OUT.name + "_icons.jpg"), flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is playtesting")
    first = "opening" in PARTS
    save = dict(SAVE, IntroDone=False, TutorialDone=False, TotalFlights=0, FtueStep=0, BestZone=1) if first else SAVE
    studio.run(f"{SS}:SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
    studio.run(C.DEVICE, "Edit")
    studio.call("start_stop_play", {"is_start": True})
    rec, wanted, marks = C.Recorder(OUT / "raw.mkv"), [], {}
    try:
        if first:
            t0 = rec.start()
            print("film", last(LP + "local t, seen = os.clock(), {} while os.clock() - t < 75 do local n = p:GetAttribute('FilmName') if n and not table.find(seen, n) then table.insert(seen, n) end "
                               "if #seen > 0 and not n then break end task.wait(0.1) end return table.concat(seen, ' ')"), flush=True)
            wanted.append((0, time.time() - t0, f"T{TIERS[0]:02d} opening"))
            return
        fl.ready()
        time.sleep(6)
        t0 = rec.start()

        if "icons" in PARTS:
            return icons()

        def clip(title, act):
            t1 = time.time() - t0
            got = act()
            wanted.append((t1, time.time() - t0, title))
            marks[title] = got
            print(title, "%.1f s" % (time.time() - t0 - t1), flush=True)
        for t in TIERS:
            fl.POWER.setdefault(t, 900000)
            fl.wing(t)
            n = f"T{t:02d}"
            if "sheet" in PARTS:
                studio.run(fc.HERE % (-21, 6), "Server")
                time.sleep(1.2)

                def ground():
                    studio.run(LOOKS, "Client")
                    w = time.time()
                    studio.run(fc.PLAN % GROUND, "Client")
                    studio.run(fc.LENS % "game", "Client")
                    return dict(at=time.time() - 8.65, began=w)
                clip(n + " ground", ground)
                clip(n + " flight", lambda: flight(45))
            if "tucked" in PARTS:
                studio.run(fc.HERE % (-21, 6), "Server")
                studio.run(fc.LENS % "behind", "Client")
                time.sleep(1.6)

                def still():
                    w = time.time()
                    studio.run(fc.PLAN % "{1.4, 'stand'}, {1.8, 'walk', 0.5, 0}, {0.3, 'stand'}", "Client")
                    return dict(at=time.time() - 3.5, began=w)
                clip(n + " tucked", still)
            if "card" in PARTS:
                studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Wings') return 1", "Client")
                time.sleep(1.8)
                shot(n + "_card")
                studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
                time.sleep(0.5)
                if t > 1:
                    fl.POWER.setdefault(t - 1, 900000)
                    fl.wing(t - 1)
                    studio.run(LP + "p:SetAttribute('QAOffer', 'Wing') return 1", "Client")
                    time.sleep(2)
                    shot(n + "_offer")
                    studio.run(LP + "p:SetAttribute('QAOffer', nil) return 1", "Client")
                    fl.wing(t)
            for part, key in (("low", "LowEffects"), ("calm", "ReducedMotion")):
                if part in PARTS:
                    settings(**{key: True})
                    clip(f"{n} {part}", lambda: flight(7))
                    settings(**{key: False})
            if "sound" in PARTS:
                studio.run(LP + HEAR, "Client")
                w = flight(8)
                print(n, "beats heard in %.0f s of flight:" % (w["end"] - w["up"]), last(LP + "return tostring(p:GetAttribute('QAHeard'))"), flush=True)
        if "crowd" in PARTS:
            studio.run(fc.HERE % (-21, 6), "Server")
            time.sleep(1)
            studio.run(LP + "local r, cam = p.Character.HumanoidRootPart, workspace.CurrentCamera local at = r.CFrame * CFrame.new(8, 10, -40) "
                       "game:GetService('RunService'):BindToRenderStep('FoldLens', 3000, function() cam.CFrame = CFrame.lookAt((at * CFrame.new(0, 8, 46)).Position, at.Position) end) return 1", "Client")
            clip("crowd", lambda: print("cost", studio.run((ROOT / "tools" / "gates" / "wing_cost.luau").read_text(encoding="utf-8"), "Client")[-900:], flush=True))
        print("errors", [x[:220] for x in studio.call("get_console_output", {}).splitlines() if re.search(r"error|attempt to|Infinite yield", x)][:10], flush=True)
    finally:
        rec.stop()
        studio.call("start_stop_play", {"is_start": False})
        studio.run(f"{SS}:SetAttribute('TestOldSave', nil) game:GetService('StudioDeviceSimulatorService'):SetDeviceAsync('hd_1080') return 1", "Edit")
        (OUT / "marks.json").write_text(json.dumps(dict(t0=t0, clips=wanted, marks=marks), indent=1), encoding="utf-8")
        C.cut(rec.raw, LATE, wanted, OUT)
    sheets(t0 - LATE, marks)


def sheets(t0, marks):
    k = 0
    for t in TIERS:                                 # tucked: standing, walking; four pairs a row
        b = marks.get(f"T{t:02d} tucked")
        for x in (1.0, 2.7) if b else ():
            subprocess.run([C.FF, "-y", "-v", "error", "-ss", f"{b['at'] + x - t0:.2f}", "-i", str(OUT / "raw.mkv"), "-frames:v", "1", "-vf", "crop=ih*0.62:ih*0.62:(iw-ih*0.62)/2:ih*0.22,scale=300:300", str(OUT / f"_k{k:02d}.png")], check=True)
            k += 1
    if k:
        subprocess.run([C.FF, "-y", "-v", "error", "-i", str(OUT / "_k%02d.png"), "-vf", "tile=8x4", "-frames:v", "1", "-q:v", "2", str(OUT.with_name(OUT.name + "_tucked.jpg"))], check=True)
        for p in OUT.glob("_k*.png"):
            p.unlink()
        print("PICTURE", OUT.with_name(OUT.name + "_tucked.jpg"), flush=True)
    for t in TIERS:
        n = f"T{t:02d}"
        g, f = marks.get(n + " ground"), marks.get(n + " flight")
        if not (g and f):
            continue
        b, up = g["began"], f["up"]
        end = f["end"]
        some = lambda k, xs: [f[k] + x for x in xs] if k in f else []                      # noqa: E731
        rows = [[b + x for x in (0.9, 1.7, 2.5)] + [b + x for x in (3.6, 4.3, 5.6)],
                [up + x for x in (-0.7, -0.45, -0.2, 0.05, 0.3, 0.6)], some("straight", (1.2, 1.4, 1.6, 1.8, 2.0, 2.2)),
                some("right", (0.8, 1.2, 1.6)) + some("left", (0.9, 1.4, 1.9)), some("dive", (0.6, 1.0, 1.4)) + [end + x for x in (-0.3, 0.1, 0.5)], some("front", (0.1, 0.25, 0.4, 0.55, 0.7, 0.85))]
        files = []
        for i, x in enumerate(x for r in rows for x in r):
            p = OUT / f"_{n}_{i:02d}.png"
            subprocess.run([C.FF, "-y", "-v", "error", "-ss", f"{max(x - t0, 0):.2f}", "-i", str(OUT / "raw.mkv"), "-frames:v", "1", "-vf", "crop=iw*0.5:ih*0.66:iw*0.25:ih*0.2,scale=360:-2", str(p)], check=True)
            files.append(p)
        subprocess.run([C.FF, "-y", "-v", "error", "-i", str(OUT / f"_{n}_%02d.png"), "-vf", "tile=6x6", "-frames:v", "1", "-q:v", "3", str(OUT / f"{n}.jpg")], check=True)
        for p in files:
            p.unlink()
        print("PICTURE", OUT / f"{n}.jpg", flush=True)


if __name__ == "__main__":
    if "again" in PARTS:                            # python tools/fold_sheet.py <folder> <tiers> again [seconds]: the sheets once more from what was filmed
        m = json.loads((OUT / "marks.json").read_text(encoding="utf-8"))
        sheets(m["t0"] - (float(a[3]) if len(a) > 3 else LATE), m["marks"])
        C.cut(OUT / "raw.mkv", LATE, m["clips"], OUT)
    else:
        main()
