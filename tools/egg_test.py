"""The Winter Egg in Play (docs/WINTER_EGG.md): real receipts through ServerStorage's TestReceipt (one egg, the same receipt again, three, ten into a
full bag), then pictures of the Shop's first page, the ODDS list and Frostfall's window on PC and phone. Refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/egg_test.py <out folder> [pictures]        pictures = without the receipts"""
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
        film = client("return '<' .. tostring(p:GetAttribute('FilmName')) .. '>'")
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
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
        if "pictures" not in sys.argv:
            one = receipt("WinterEgg1", "qa1")
            time.sleep(7)
            print("  he stands again:", client("local h = p.Character:FindFirstChildOfClass('Humanoid') return tostring(not h.PlatformStand) .. ' camera ' .. workspace.CurrentCamera.CameraType.Name"))
            again = receipt("WinterEgg1", "qa1")
            time.sleep(1)
            three = receipt("WinterEgg3", "qa3")
            time.sleep(9)
            full = server("local s, p = game:GetService('ServerStorage'), game:GetService('Players'):GetPlayers()[1] local cap = tonumber(p:GetAttribute('BagCapacity')) or 50 "
                          "for _ = 1, 200 do if (p:GetAttribute('PetCount') or 0) >= cap then break end s:SetAttribute('TestPet', '') task.wait() s:SetAttribute('TestPet', 'CloudPuppy:Normal') task.wait() end "
                          "return 'full: ' .. tostring(p:GetAttribute('PetCount')) .. ' of ' .. cap")
            print(full, flush=True)
            ten = receipt("WinterEgg10", "qa10")
            time.sleep(10)
            good = one == (1, True) and again == (0, False) and three == (3, True) and ten == (10, True)
            print("RECEIPTS", "PASS" if good else "FAIL", one, again, three, ten, flush=True)
        for label, dev in DEV.items():
            ui_sweep.set_device(dev, 0, 0, "Client")
            time.sleep(2)
            C.aim()
            client("p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', 'Shop') return 1")
            time.sleep(4)
            shot(f"{label}_shop")
            click("Screens/WinterEgg/Odds/Hit")
            time.sleep(2.5)
            shot(f"{label}_odds")
            click("OddsUI/Close")
            time.sleep(0.6)
            print(label, "odds closed:", client("return tostring(p.PlayerGui:FindFirstChild('OddsUI') == nil)"), flush=True)
            click("Screens/WinterEgg/WinterEgg3")
            time.sleep(1)
            shot(f"{label}_buy")
            client("p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', 'Frost') return 1")
            time.sleep(4)
            shot(f"{label}_frost")
            probe = studio.run(ui_sweep.PROBE, "Client")
            print(label, "probe", probe.split("UIPROBE ", 1)[-1][:900], flush=True)
            client("p:SetAttribute('QAOpenScreen', '') return 1")
    finally:
        for line in studio.call("get_console_output", {}).splitlines():
            if re.search(r"error|attempt to|Stack Begin|\[(EggFilm|FlightFilm|Cinematics|MonetizationServer|EggCard)", line, re.I):
                print("LOG", line[:240])
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        C.seed(False)


if __name__ == "__main__":
    main()
