"""Play captures of the game's words in the title's letters (UI/Sculpt), PC and phone: the HUD, every window, the hub's signs.
Prints per view how many letters are drawn and what they cost, and the session's script errors. Starts and stops Play itself.
    python tools/studio_lock.py <name> -- python tools/text_shots.py <out folder> [views, e.g. hud,Pets] [pc,phone] [sync filters]"""
import os, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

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


def tips(dev):
    me = studio.run(LP + "return p.Name", "Client").strip().splitlines()[-1]
    print(studio.run("""local now = workspace:GetServerTimeNow()
local E = require(game.ReplicatedStorage.Config.EventsConfig)
local r
for _, d in game.ReplicatedStorage:GetDescendants() do if d.Name == 'WorldEventUpdate' and d:IsA('RemoteEvent') then r = d end end
r:FireAllClients({ activeEvent = E.Major[1].Id, endsAtUnix = now + 220, surgeZoneId = 2, surgeEndsAtUnix = now + 95,
  personalBoost = { Name = 'Lucky Gust', LuckAdd = 0.25, EndsAtUnix = now + 42 } })
return 'boosts on: ' .. E.Major[1].Name""", "Server")[-60:])
    time.sleep(8)  # the event's own banner passes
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 4:
        more = OUT / "sync.txt"  # more filters, for files that changed while this run waited in line for Studio
        studio.sync(sys.argv[4].split(",") + (more.read_text().split() if more.exists() else []))
    if not studio.playing():  # a seasoned save, so Play starts in the hub and not in the first flight
        studio.run("""game:GetService('ServerStorage'):SetAttribute('TestOldSave', '{"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": true, "IntroDone": true, "FtueStep": 6}') return 1""", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    try:
        for _ in range(25):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1.5)
        S = "game:GetService('ServerStorage')"
        studio.run(f"{S}:SetAttribute('TestWing', '3:4200') {S}:SetAttribute('TestPet', 'SkyUnicorn:Giant') return 1", "Server")
        time.sleep(6)
        studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -26)) return 1", "Server")
        time.sleep(2)
        for dev in WANT:
            ui_sweep.set_device(DEV[dev], 0, 0, "Client")
            time.sleep(1)
            for v in VIEWS:
                if v == "tip":  # the boost pill's hover card: every kind of boost on, the mouse over one after another
                    tips(dev)
                    continue
                if v in ("section", "pet"):
                    cards(dev, v)
                    continue
                if v != "hud":
                    studio.run(LP + f"p:SetAttribute('QAOpenScreen', '{v}') return 1", "Client")
                    time.sleep(1.6)
                shot(f"{dev}_{v}")
                print(dev, v, studio.run(COUNT, "Client")[-210:], flush=True)
                if v != "hud":
                    studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
                    time.sleep(0.5)
        log = studio.call("get_console_output", {})
        bad = [x for x in log.splitlines() if ERR.search(x)]
        print("console errors:", len(bad), *bad[:8], sep="\n  ")
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")


if __name__ == "__main__":
    main()
