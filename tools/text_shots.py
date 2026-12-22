"""Play captures of the game's words in the title's letters (UI/Sculpt), PC and phone: the HUD, every window, the hub's signs.
Prints per view how many letters are drawn and what they cost, and the session's script errors. Starts and stops Play itself.
    python tools/studio_lock.py <name> -- python tools/text_shots.py <out folder> [views, e.g. hud,Pets] [pc,phone] [sync filters]
CALM=1 plays with Reduced Motion on and says how much of each window still changes within 1.5 s.
SEED='{"TutorialDone": false, "FtueStep": 3, "WingTier": 1}' changes the save it starts on (here: the tutorial's bar)."""
import contextlib, json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402
CALM = os.environ.get("CALM") == "1"
if CALM:
    import numpy as np
    from PIL import Image

OUT = pathlib.Path(sys.argv[1])
VIEWS = (sys.argv[2] if len(sys.argv) > 2 else "hud,Pets,Shop,Daily,Playtime,Index,Settings").split(",")
DEV = {"pc": "hd_1080", "phone": "samsung_galaxy_s25_ultra"}
WANT = (sys.argv[3] if len(sys.argv) > 3 else "pc,phone").split(",")
SECTIONS = [int(v) for v in os.environ.get("SECTIONS", "2,6,10").split(",")]
LP = "local p = game:GetService('Players').LocalPlayer "
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
COUNT = LP + """local n, on, off, small = 0, 0, 0, {}
for _, l in p.PlayerGui:GetDescendants() do
  if l:IsA('TextLabel') and l.Text ~= '' then
    local s = l:FindFirstChild('Sculpt')
    if s and s.Visible then on += 1 n += #s:GetDescendants() elseif l.Font == Enum.Font.FredokaOne then off += 1 end
  end
end
local w = 0
for _, s in workspace:GetDescendants() do if s.Name == 'Sculpt' and s:IsA('Frame') then w += #s:GetDescendants() end end
local k = p.PlayerGui:FindFirstChild('SculptSheets')
return string.format('gui: %d words sculpted (%d sprites), %d plain Fredoka; world: %d sprites; laid out %d words in %.1f ms; fps %.0f', on, n, off, w,
  k and k:GetAttribute('Words') or -1, k and k:GetAttribute('Ms') or -1, 1 / game:GetService('RunService').RenderStepped:Wait())"""


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


@contextlib.contextmanager
def filmed(clip):  # what happens inside the block, as a video (at most 30 s)
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    try:
        yield
    finally:
        m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if m:
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)


def cold(dev, window):  # a window from the moment it opens, for the first time in this session (view "cold:Pets")
    with filmed(OUT / f"{dev}_cold_{window}.mp4"):
        time.sleep(0.5)
        studio.run(LP + f"p:SetAttribute('QAOpenScreen', '{window}') return 1", "Client")
        time.sleep(1.5)
    studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
    time.sleep(0.5)


def world(event, more=""):  # what EventServer sends: the sky event that is on, or "nil"
    return studio.run(f"""local now = workspace:GetServerTimeNow()
for _, d in game.ReplicatedStorage:GetDescendants() do
  if d.Name == 'WorldEventUpdate' and d:IsA('RemoteEvent') then d:FireAllClients({{ activeEvent = {event}, endsAtUnix = now + 180, {more or 'surgeEndsAtUnix = 0'} }}) end
end return 'on: ' .. tostring({event})""", "Server")[-40:].strip()


def events(dev):  # each sky event arriving, filmed
    sky = json.loads((pathlib.Path(__file__).resolve().parents[1] / "assets/sky_events/uploads.json").read_text())
    todo = os.environ.get("EVENTS", "Solar,Storm,Eclipse").split(",")
    for n in todo:
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        print(dev, "event", world(f"'{n}'"), flush=True)
        time.sleep(11.5)
        m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        clip = OUT / f"{dev}_event_{n}.mp4"
        if m:
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip), "-vf", "fps=2.5,scale=480:-1,tile=5x6", "-frames:v", "1", "-q:v", "3", str(clip.with_suffix(".jpg"))])
        time.sleep(1.5)  # the arrival's last embers and rain end 11.4 s after the event
        r = studio.run("return string.format('sky %s, fps %.0f, left over: %s, film: %s', game.Lighting:FindFirstChildOfClass('Sky').SkyboxFt, 1 / game:GetService('RunService').RenderStepped:Wait(), tostring(workspace:FindFirstChild('EventArrival') ~= nil), tostring(game:GetService('Players').LocalPlayer:GetAttribute('FilmLog')))", "Client").strip().splitlines()[-1]
        print(r, flush=True)
        if sky[f"{n}_Ft.png"]["id"] not in r and todo.count(n) < 3:
            print(dev, n, "was ended by the server's own message (a surge, a boost): once more", flush=True)
            todo.append(n)
        world("nil")
        time.sleep(3)


def fly(dev, n):  # one event breaking out over a flight (view "fly", the first of EVENTS), or a flight through all sections
    import flight_feel_lib as fl
    fl.wing(5 if n else 12)
    studio.run(fl.M1, "Server")
    studio.run(LP + "local t = os.clock() while (p:GetAttribute('ActiveState') ~= 'Flying' or p:GetAttribute('FilmName') or p:GetAttribute('FilmShot')) and os.clock() - t < 45 do task.wait(0.05) end return 1", "Client")
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    if n:
        print(dev, "fly", world(f"'{n}'"), flush=True)
    time.sleep(11 if n else 26)
    m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
    if m:
        shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"{dev}_fly_{n or 'all'}.mp4")
    print(studio.run("return string.format('sky %s, state %s, left over: %s', game.Lighting:FindFirstChildOfClass('Sky').SkyboxFt, tostring(game:GetService('Players').LocalPlayer:GetAttribute('ActiveState')), tostring(workspace:FindFirstChild('EventArrival') ~= nil))", "Client").strip().splitlines()[-1], flush=True)
    if n:
        world("nil")


def film(dev, window):  # a window for 9 s, its list scrolled to the end half way: what moves in it (view "film:Settings")
    clip = OUT / f"{dev}_film_{window}.mp4"
    studio.run(LP + f"p:SetAttribute('QAOpenScreen', '{window}') return 1", "Client")
    time.sleep(0.8)
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    time.sleep(4)
    print(dev, "film", window, studio.run(LP + """local best
for _, g in p.PlayerGui:GetDescendants() do if g:IsA('ScrollingFrame') and g.Name == 'List' then best = g end end
if best then game:GetService('TweenService'):Create(best, TweenInfo.new(1.6), { CanvasPosition = Vector2.new(0, best.AbsoluteCanvasSize.Y) }):Play() end
local dt = 0 for _ = 1, 60 do dt += game:GetService('RunService').RenderStepped:Wait() end
return string.format('scrolls: %s, fps %.0f', tostring(best ~= nil), 60 / dt)""", "Client")[-40:].strip(), flush=True)
    time.sleep(3)
    shot(f"{dev}_{window}_end")
    m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
    if m:
        shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)
    studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
    time.sleep(0.5)


def toasts(dev):  # the notices at the top of the screen, sent by the server as in play: every kind, then rare pets' news
    with filmed(OUT / f"{dev}_toasts.mp4"):
        for i, rows in enumerate((
                ("'Error', { Text = 'Not enough cash!' }", "'Info', { Text = 'No pet this time. Fly further to find pets!' }", "'Reward', { Text = 'Rested Bonus: +$12K!' }"),
                ("'ClosestUpgrade', { Tier = 6 }", "'Salute', { Text = 'Player2 saluted you!' }", "'WorkshopUpgrade', { Stat = 'TopSpeed', Level = 4 }"),
                ("'RareDrop', { PlayerName = 'Player2', SpeciesId = 'VoidKitsune', Rarity = 'Secret' }", "'RareDrop', { PlayerName = 'Player3', PetName = 'Chrono Tortoise', Rarity = 'Cosmic' }", "'RareDrop', { PlayerName = 'Player4', PetName = 'Zeus Eagle', Rarity = 'Divine' }"))):
            studio.run("for _, d in game.ReplicatedStorage:GetDescendants() do if d.Name == 'Notify' and d:IsA('RemoteEvent') then " + " ".join(f"d:FireAllClients({r})" for r in rows) + " end end return 1", "Server")
            time.sleep(1.2)
            shot(f"{dev}_toasts{i + 1}")
            time.sleep(3.6)


def luck(dev):  # the lucky-find banner: its four looks one after another, the rarest first
    rows = (("CosmicLion", "Colossal", "Rainbow", 250000), ("SkyUnicorn", "Giant", "Diamond", 24000), ("StormDragon", "Large", "Golden", 4100), ("SkyChick", "Large", "Emerald", 9000 // 12))
    with filmed(OUT / f"{dev}_luck.mp4"):
        studio.run("local id = game:GetService('Players'):GetPlayers()[1].UserId for _, d in game.ReplicatedStorage:GetDescendants() do if d.Name == 'Notify' and d:IsA('RemoteEvent') then "
                   + " ".join(f"d:FireAllClients('RareDrop', {{ UserId = id, SpeciesId = '{s}', SizeTier = '{z}', MutMod = '{m}', OneIn = {n} }})" for s, z, m, n in rows) + " end end return 1", "Server")
        for i, wait in enumerate((2.4, 8, 7.3, 6.8)):
            time.sleep(wait)
            shot(f"{dev}_luck{i + 1}")
    time.sleep(4)


def tips(dev):
    me = studio.run(LP + "return p.Name", "Client").strip().splitlines()[-1]
    print(world("'Solar'", "surgeZoneId = 2, surgeEndsAtUnix = now + 95, personalBoost = { Name = 'Lucky Gust', LuckAdd = 0.25, EndsAtUnix = now + 62 }"))
    time.sleep(19)  # the sky event arrives (9 s) and its banner passes
    for name in ("Luck", "Disc1", "Disc3", "Disc4"):
        r = studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
            {"action": "moveTo", "instance_path": f"game.Players.{me}.PlayerGui.HUD.Events.Capsule.{name}"}]})
        time.sleep(0.6)
        shot(f"{dev}_tip_{name}")
        print(dev, "tip", name, r[-80:], flush=True)


def cards(dev, v):  # the unlock popups: "section" = the cards of SECTIONS, "pet" = one rescued pet and three at once
    for name, value, wait in [("QAMilestone", z, 3.6) for z in SECTIONS] if v == "section" else (("QAPet", "'one'", 3.2), ("QAPet", "'three'", 3.2)):
        studio.run(LP + f"p:SetAttribute('{name}', {value}) return 1", "Client")
        time.sleep(wait)
        shot(f"{dev}_{v}_{str(value).strip(chr(39))}")
        studio.run(LP + f"p:SetAttribute('{name}', {0 if v == 'section' else repr('')}) return 1", "Client")
        time.sleep(0.6)
    print(dev, v, "captured", flush=True)


def train(dev):  # the training screen, flapping at the own Workshop (step onto the spot as train_shots.py does)
    argv, sys.argv = sys.argv, sys.argv[:1]  # train_shots reads its own arguments while it loads
    from train_shots import STEP_IN
    sys.argv = argv
    print(dev, "train", studio.run(STEP_IN, "Client")[-40:].strip(), flush=True)
    time.sleep(2.5)
    studio.run(LP + "p:SetAttribute('QATrain', 'auto') return 1", "Client")
    time.sleep(2)
    shot(f"{dev}_train")
    studio.run(LP + "p:SetAttribute('QATrain', nil) return 1", "Client")
    studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -26)) return 1", "Server")
    time.sleep(2)


def view(dev, v):
    if studio.run(LP + "return p:GetAttribute('ActiveState')", "Client").strip().endswith(("Landing", "Flying")):  # after a flight: back in the hub first
        studio.run(LP + "local t = os.clock() while (p:GetAttribute('ActiveState') ~= 'Hub' or p:GetAttribute('FilmName') or p:GetAttribute('FilmShot')) and os.clock() - t < 90 do task.wait(0.5) end return 1", "Client")
        time.sleep(3)
    if v == "tip":  # the boost pill's hover card: every kind of boost on, the mouse over one after another
        tips(dev)
        return
    if v in ("section", "pet"):
        cards(dev, v)
        return
    if v.startswith("cold:"):
        cold(dev, v[5:])
        return
    if v.startswith("film:"):
        film(dev, v[5:])
        return
    if v.startswith("lua:"):  # a file of Luau run in the client, filmed, and what it returns
        f = pathlib.Path(v[4:])
        with filmed(OUT / f"{dev}_{f.stem}.mp4"):
            print(dev, f.stem, studio.run(f.read_text(encoding="utf-8"), "Client").strip(), flush=True)
        return
    if v in ("train", "event", "toasts", "luck"):
        {"train": train, "event": events, "toasts": toasts, "luck": luck}[v](dev)
        return
    if v in ("fly", "flight"):
        fly(dev, os.environ.get("EVENTS", "Storm").split(",")[0] if v == "fly" else None)
        return
    if v == "launch":  # the power card: onto the launch pad, and off again with its X
        me = studio.run(LP + "return p.Name", "Client").strip().splitlines()[-1]
        studio.run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1", "Client")
        time.sleep(1.4)
        shot(f"{dev}_launch")
        studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
            {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": f"game.Players.{me}.PlayerGui.LaunchUI.PowerCard.Body.CloseHolder.Close"}]})
        time.sleep(0.5)
        studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -26)) return 1", "Server")
        time.sleep(2)
        return
    if v == "offer":  # the popups that offer new wings and training
        for kind in ("Wing", "Train"):
            studio.run(LP + f"p:SetAttribute('QAOffer', '{kind}') return 1", "Client")
            time.sleep(2)
            shot(f"{dev}_offer_{kind}")
        studio.run(LP + "p:SetAttribute('QAOffer', nil) return 1", "Client")
        time.sleep(0.6)
        return
    if v != "hud":
        studio.run(LP + f"p:SetAttribute('QAOpenScreen', '{v}') return 1", "Client")
        time.sleep(1.6)
    shot(f"{dev}_{v}")
    print(dev, v, studio.run(COUNT, "Client")[-210:], flush=True)
    if CALM:
        time.sleep(1.5)
        shot(f"{dev}_{v}_later")
        a, b = (np.asarray(Image.open(OUT / f"{dev}_{v}{s}.png").convert("RGB")).astype(int) for s in ("", "_later"))
        moved = np.abs(a - b).max(2) > 14
        print(f"    calm: {100 * moved.mean():.2f} % of the picture changed", f"in rows {np.where(moved.any(1))[0][[0, -1]]}, columns {np.where(moved.any(0))[0][[0, -1]]} of {moved.shape}" if moved.any() else "", flush=True)
    if v != "hud":
        studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(0.5)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 4:
        more = OUT / "sync.txt"  # more filters, for files that changed while this run waited in line for Studio
        studio.sync(sys.argv[4].split(",") + (more.read_text().split() if more.exists() else []))
    if not studio.playing():  # a seasoned save, so Play starts in the hub and not in the first flight
        save = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "BestZone": 6}
        save.update({"Settings": {"ReducedMotion": True}} if CALM else {}, **json.loads(os.environ.get("SEED", "{}")))
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    try:
        for _ in range(25):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1.5)
        S = "game:GetService('ServerStorage')"
        if "SEED" not in os.environ:
            studio.run(f"{S}:SetAttribute('TestWing', '3:4200') {S}:SetAttribute('TestPet', 'SkyUnicorn:Giant') return 1", "Server")
        time.sleep(6)
        studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -26)) return 1", "Server")
        time.sleep(2)
        for dev in WANT:
            ui_sweep.set_device(DEV[dev], 0, 0, "Client")
            time.sleep(1)
            for v in VIEWS:
                try:
                    view(dev, v)
                except Exception as e:  # one view that breaks does not cost the others their turn
                    print(dev, v, "FAILED", repr(e)[:300], flush=True)
        log = studio.call("get_console_output", {})
        lines = log.splitlines()
        bad = [i for i, x in enumerate(lines) if ERR.search(x)]
        print("console errors:", len(bad), *("\n    ".join(lines[max(0, i - 2):i + 5]) for i in bad[:8]), sep="\n  ")  # an error's text stands before its stack
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")


if __name__ == "__main__":
    main()
