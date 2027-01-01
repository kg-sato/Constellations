"""The Winter Egg in Play (docs/WINTER_EGG.md): real receipts through ServerStorage's TestReceipt (one egg, the same receipt again, three, ten into a
full bag), then pictures of the egg's card in the Shop, of the Shop's first page, of Frostfall's window and of the pill with each event in it, on PC
and phone. Refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/egg_test.py <out folder> [pictures | pills]        pictures = without the receipts, pills = the pill alone"""
import os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402  a grown save (seed) and real clicks (aim, tap)

OUT = pathlib.Path(sys.argv[1])
LP = "local p = game:GetService('Players').LocalPlayer "
DEV = {"pc": "hd_1080", "phone": "samsung_galaxy_s25_ultra"}

def server(code):
    return studio.run(code, "Server").strip().splitlines()[-1]


def client(code):
    return studio.run(LP + code, "Client").strip().splitlines()[-1]


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def pets():
    """how many pets the server's save holds (attribute PetCount)"""
    return int(re.findall(r"\d+", server("return tostring(game:GetService('Players'):GetPlayers()[1]:GetAttribute('PetCount'))"))[-1])


def receipt(key, purchase):
    before = pets()
    said = server(f"local s = game:GetService('ServerStorage') s:SetAttribute('TestReceiptResult', nil) s:SetAttribute('TestReceipt', nil) task.wait() s:SetAttribute('TestReceipt', '{key}:{purchase}') "
                  "for _ = 1, 100 do if s:GetAttribute('TestReceiptResult') then break end task.wait(0.05) end return tostring(s:GetAttribute('TestReceiptResult'))")
    film = ""
    for _ in range(40):
        film = client("return '<' .. tostring(p:GetAttribute('CineState')) .. '>'")
        if "Eggs" in film:
            break
        time.sleep(0.1)
    after = pets()
    print("RECEIPT", key, purchase, said, f"pets {before} -> {after}", "film", film, flush=True)
    return after - before, "Eggs" in film


def click(path):
    """a real click on the middle of a button, by the names on its way down from PlayerGui"""
    at = client(f"local b = p.PlayerGui for n in string.gmatch('{path}', '[^/]+') do b = b and b:FindFirstChild(n, true) end if not b then return 'gone' end local m = b.AbsolutePosition + b.AbsoluteSize / 2 return string.format('AT %d %d', m.X, m.Y)")
    m = re.search(r"AT (-?\d+) (-?\d+)", at)
    if not m:
        print("NO BUTTON", path, flush=True)
        return
    C.tap(int(m[1]), int(m[2]))


def screens(label):
    client("p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', 'Shop') return 1")
    time.sleep(4)
    shot(f"{label}_shop")
    print(label, client("local r = p.PlayerGui.Screens:FindFirstChild('WinterEgg', true) local s = r:FindFirstAncestorWhichIsA('ScrollingFrame') "
                        "s.CanvasPosition += Vector2.new(0, r.AbsolutePosition.Y - s.AbsolutePosition.Y) return 'card at ' .. tostring(r.AbsolutePosition - s.AbsolutePosition)"), flush=True)
    time.sleep(1.5)
    shot(f"{label}_egg")
    if label == "phone":  # a tap on a small one says its name
        click("Screens/WinterEgg/KrampusRam/Hit")
        time.sleep(0.5)
        shot("phone_name")
        print("tapped:", client("return tostring(p.PlayerGui.Screens:FindFirstChild('WinterEgg', true):FindFirstChild('Line', true).Text)"), flush=True)
    click("Screens/WinterEgg/WinterEgg3/Hit")
    time.sleep(1)
    shot(f"{label}_buy")
    client("p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', 'Frost') return 1")
    time.sleep(1.5)
    at = re.search(r"AT (-?\d+) (-?\d+)", client("local b = p.PlayerGui.Screens:FindFirstChild('Tab_Rewards', true) return string.format('AT %d %d', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2)"))
    C.tap(int(at[1]), int(at[2]))
    time.sleep(3)
    shot(f"{label}_frost")
    probe = studio.run(ui_sweep.PROBE, "Client")
    print(label, "probe", probe.split("UIPROBE ", 1)[-1][:900], flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    pills = "pills" in sys.argv  # only the pill
    try:
        C.seed(True)
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(40):
            if "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"):
                break
            time.sleep(1.5)
        time.sleep(3)
        server("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(60, 6, -60)) return 1")
        time.sleep(3)
        print("restricted:", client("return tostring(p:GetAttribute('RandomItemsRestricted'))"), "bag:", client("return tostring(p:GetAttribute('BagCapacity'))"), flush=True)
        if "pictures" not in sys.argv and not pills:
            one = receipt("WinterEgg1", "qa1")
            time.sleep(12)
            print("  he stands again:", client("local h = p.Character:FindFirstChildOfClass('Humanoid') return tostring(not h.PlatformStand) .. ' camera ' .. workspace.CurrentCamera.CameraType.Name"))
            time.sleep(14)  # the egg's last picture waits for its button, ten seconds at most
            again = receipt("WinterEgg1", "qa1")
            time.sleep(1)
            three = receipt("WinterEgg3", "qa3")
            time.sleep(26)
            full = server("local s, p = game:GetService('ServerStorage'), game:GetService('Players'):GetPlayers()[1] local cap = tonumber(p:GetAttribute('BagCapacity')) or 50 "
                          "for _ = 1, 200 do if (p:GetAttribute('PetCount') or 0) >= cap then break end s:SetAttribute('TestPet', '') task.wait() s:SetAttribute('TestPet', 'CloudPuppy:Normal') task.wait() end "
                          "return 'full: ' .. tostring(p:GetAttribute('PetCount')) .. ' of ' .. cap")
            print(full, flush=True)
            ten = receipt("WinterEgg10", "qa10")
            time.sleep(28)
            good = one == (1, True) and again == (0, False) and three == (3, True) and ten == (10, True)
            print("RECEIPTS", "PASS" if good else "FAIL", one, again, three, ten, flush=True)
        for label, dev in DEV.items():
            ui_sweep.set_device(dev, 0, 0, "Client")
            time.sleep(2)
            C.aim()
            if not pills:
                screens(label)
            client("p:SetAttribute('QAOpenScreen', '') p:SetAttribute('QASkyEvent', 'none') return 1")  # none: the events' own films stay away
            server("local s = game:GetService('ServerStorage') s:SetAttribute('TestReceipt', nil) task.wait(0.1) s:SetAttribute('TestReceipt', 'MoneyBoost15:qaboost' .. math.floor(os.clock())) return 1")
            for event in ("Solar", "Storm", "Eclipse", "Frost"):
                server(f"local e = '{event}' workspace:SetAttribute('FrostShift', if e == 'Frost' then 60 - os.time() % 1800 else 700 - os.time() % 1800) "
                       "task.spawn(function() for _ = 1, 25 do game:GetService('ReplicatedStorage'):FindFirstChild('WorldEventUpdate', true):FireAllClients({ activeEvent = e, endsAtUnix = workspace:GetServerTimeNow() + 287 }) task.wait(0.2) end end) return 1")
                time.sleep(2.5)  # said again and again: the server's own events speak in between
                shot(f"{label}_pill_{event}")
                print(label, event, client("local o = {} for _, d in p.PlayerGui:GetDescendants() do if d.Name:match('^Disc%d') and d.Visible then table.insert(o, d.Name .. '@' .. math.floor(d.AbsolutePosition.X)) end end return 'pill: ' .. table.concat(o, ' ')"), flush=True)
            client("p:SetAttribute('QASkyEvent', '') return 1")
    finally:
        for line in studio.call("get_console_output", {}).splitlines():
            if re.search(r"error|attempt to|Stack Begin|\[(Sets|Film|Cinematics|MonetizationServer|EggCard)", line, re.I):
                print("LOG", line[:240])
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        C.seed(False)


if __name__ == "__main__":
    main()
