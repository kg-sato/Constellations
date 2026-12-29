"""The pets that are only sold, in the running game: what they earn beside a known best pet, the capybara's gift to the others, the event
perk while Boreas is there, and the card with their stats, opened by real clicks from the Shop. Starts and stops Play itself (about a minute).
    python tools/studio_lock.py main -- python tools/sold_pets_test.py [pc_16x9 | phone_20x9]      pictures: qa/sold_pets/"""
import copy, json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = (sys.argv[1:] or ["pc_16x9"])[0]
sys.argv = [sys.argv[0], "qa/sold_pets"]                      # egg_test and cine_clip read their folder from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402

OUT = ROOT / "qa" / "sold_pets"
PETS = {"p1": ("ZeusEagle", "Eternal", "Normal"), "p2": ("SkyChick", "Common", "Normal"), "p3": ("AngelCapybara", "Divine", "Normal"), "p4": ("FrostMammoth", "Divine", "Normal"), "p5": ("AuroraWyrm", "Secret", "Normal")}
WANT = {"AngelCapybara": (2.5, 1, 1), "FrostMammoth": (2, 1.25, 2), "AuroraWyrm": (3, 1.25, 3)}     # share, beside the capybara, while an event is on
READ = """local out, pen = {}, nil
for _, plot in workspace.Plots:GetChildren() do if plot:GetAttribute('OwnerUserId') == game:GetService('Players'):GetPlayers()[1].UserId then pen = plot end end
for _, d in pen:GetChildren() do if (d:GetAttribute('PetSpecies') or '') ~= '' then table.insert(out, d:GetAttribute('PetSpecies') .. '=' .. d:GetAttribute('IncomePerSec')) end end
return 'PEN ' .. table.concat(out, ' ')"""
FIND = """local b for _, d in p.PlayerGui:GetDescendants() do if d:IsA('GuiButton') and d.Name == '%s' and d.AbsoluteSize.X > 4 then b = d end end
return b and string.format('AT %%d %%d', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2) or 'none'"""
bad = 0


def say(what, ok, more=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", what, more, flush=True)


def visit(on):
    """Boreas comes now, or is long gone"""
    server(f"local now = os.time() + (tonumber(workspace:GetAttribute('FrostShift')) or 0) workspace:SetAttribute('FrostShift', (tonumber(workspace:GetAttribute('FrostShift')) or 0) + {5 if on else 900} - now % 1800) return 1")


def pen():
    return {a: float(b) for a, b in re.findall(r"(\w+)=([\d.e+]+)", server(READ))}


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{WHERE}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def click(name):
    at = re.search(r"AT (-?\d+) (-?\d+)", client(FIND % name))
    if at:
        print("   click", name, at[1], at[2], "landed", C.tap(int(at[1]), int(at[2])), flush=True)
        time.sleep(1.2)
    return bool(at)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    one = C.SAVE["OwnedPets"]["p1"]
    C.SAVE.update(BestZone=11, MaxPedestals=6, WingTier=11, EquippedWingTier=11, OwnedPets={k: {**copy.deepcopy(one), "SpeciesId": s, "Rarity": r, "SizeTier": z} for k, (s, r, z) in PETS.items()})
    try:
        C.seed(True)
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(40):
            if "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"):
                break
            time.sleep(1)
        visit(False)
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('PlaceBest') return 1")
        time.sleep(3)
        for event in (False, True):
            if event:
                visit(True)
                time.sleep(4)
            got = pen()
            base = got.get("ZeusEagle", 0) / 1.25
            say("the pen holds all five", len(got) == 5, got)
            for k, (share, friend, party) in WANT.items():
                want = base * share * friend * (party if event else 1)
                say(f"{k} earns {share:.0%} of the best other pet" + (", more in the event" if event else ""), abs(got.get(k, 0) - want) <= 1e-3 * want, f"{got.get(k)} for {want:.1f}")
        visit(False)
        dev = next(d for d in ui_sweep.DEVICES if d[0] == WHERE)
        ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
        time.sleep(1.5)
        C.aim()
        client("p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', 'Shop') return 1")
        time.sleep(4)
        shot("shop")
        server("local s = game:GetService('ServerStorage') game:GetService('ReplicatedStorage'):FindFirstChild('HubAction', true).OnServerEvent:Connect(function(_, a, b) if a == 'PromptPurchase' then s:SetAttribute('QASell', tostring(b.Kind) .. ' ' .. tostring(b.Key)) end end) return 1")                # what the Shop asks the server to sell
        say("a click on STATS", click("Stats") and "true" in client("return tostring(p.PlayerGui:FindFirstChild('PetInfoUI') ~= nil)"))
        time.sleep(1)
        shot("capybara")
        say("its X closes it", "true" in client("local g = p.PlayerGui.PetInfoUI:FindFirstChild('Close', true) g.Name = 'InfoClose' return 'true'") and click("InfoClose") and "nil" in client("return tostring(p.PlayerGui:FindFirstChild('PetInfoUI'))"))
        client("""for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'WinterEgg' then for _, h in d:GetDescendants() do local n = h.Name == 'Hit' and h.Parent:FindFirstChild('PetName') if n then h.Name = 'EggHit' .. string.gsub(n.Text, ' ', '') end end end end return 1""")
        client("""for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'WinterEgg' then local l = d:FindFirstAncestorOfClass('ScrollingFrame')
 if l then l.CanvasPosition += Vector2.new(0, d.AbsolutePosition.Y - l.AbsolutePosition.Y - 8) end break end end task.wait(0.6) return 1""")             # on a phone the egg's card lies further down
        say("a click on the Aurora Wyrm", click("EggHitAuroraWyrm") and "true" in client("return tostring(p.PlayerGui:FindFirstChild('PetInfoUI') ~= nil)"))
        shot("wyrm")
        sold = server("return 'SOLD ' .. tostring(game:GetService('ServerStorage'):GetAttribute('QASell'))")
        say("none of these clicks buys anything", "SOLD nil" in sold, sold)
    finally:
        for line in studio.call("get_console_output", {}).splitlines():
            if re.search(r"attempt to|Stack Begin|PetInfo|HubServer:|FrostServer:|CallBackCard|ShopScreen|rror|nvalid", line):
                print("LOG", line[:240])
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
    print("SOLD PETS", "PASS" if not bad else f"FAIL {bad}")


main()
