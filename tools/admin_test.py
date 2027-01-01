"""The maker's admin panel (UI/AdminScreen, Systems/AdminServer) in Play: a real click on its row in the Settings opens it, every number is set through its
box and button, pets, events, rewards and passes too; pictures of the whole window. START OVER is not pressed (tools/gates/admin.luau covers it).
Starts and stops Play itself, about two minutes.
    python tools/studio_lock.py <name> -- python tools/admin_test.py [pc_16x9 | phone_20x9]      pictures: qa/admin/"""
import json, pathlib, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = sys.argv[1] if len(sys.argv) > 1 else "pc_16x9"
sys.argv = [sys.argv[0], "qa/admin"]
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client  # noqa: E402
import save3_test as S  # noqa: E402
from save3_test import attr, quiet, say, shot  # noqa: E402

S.OUT, S.WHERE = ROOT / "qa" / "admin", WHERE
S.OUT.mkdir(parents=True, exist_ok=True)
SAVE = {"WingPower": 10, "WingTier": 2, "EquippedWingTier": 2, "Stardust": 50, "TotalFlights": 5, "Landings": 5, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "BestZone": 2, "SeenZone": 2}
LIST = "local L = p.PlayerGui.Screens:FindFirstChild('List', true) "


def put(row, text, button="Set"):
    """types into a row's box and presses its button, as HUDController's QAPress does"""
    client(LIST + f"local b = L['{row}'].Face:FindFirstChild('Box') if b then b.Text = '{text}' end "
           f"local path = {{}} local x = L['{row}'].Face:FindFirstChild('{button}') while x ~= p.PlayerGui do table.insert(path, 1, x.Name) x = x.Parent end "
           "p:SetAttribute('QAPress', '') task.wait(0.05) p:SetAttribute('QAPress', table.concat(path, '.')) return 1")
    time.sleep(1.3)


def now(row):
    return client(LIST + f"return '<' .. L['{row}'].Face.Now.Text .. '>'").split("<")[-1].split(">")[0]


if studio.playing():
    sys.exit("Studio is in Play")
studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
try:
    print(studio.call("start_stop_play", {"is_start": True})[-20:])
    t0 = time.time()
    while "true" not in attr("DataLoaded") and time.time() - t0 < 60:
        time.sleep(1)
    dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
    ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
    time.sleep(6)
    quiet()
    client("""RS = game:GetService('ReplicatedStorage').Remotes
RS.ProfileSnapshot.OnClientEvent:Connect(function(s) for _, q in s.OwnedPets or {} do if q.SpeciesId == 'StormDragon' then p:SetAttribute('ATPet', q.SpeciesId .. ' ' .. q.SizeTier .. ' ' .. q.MutMod) end end end)
RS.WorldEventUpdate.OnClientEvent:Connect(function(s) p:SetAttribute('ATEvent', s.activeEvent) end) return 1""")
    client("p:SetAttribute('QAOpenScreen', 'Settings') return 1")
    time.sleep(2)
    shot("settings")
    C.aim()
    x, y = (int(v) for v in client(LIST + "local b = L.Admin.Face.Open return math.floor(b.AbsolutePosition.X + b.AbsoluteSize.X / 2) .. ' ' .. math.floor(b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2)").split())
    C.tap(x, y)
    time.sleep(2)
    say("the row in his Settings opens the panel", "true" in client("return tostring(p.PlayerGui.Screens:FindFirstChild('Stardust', true) ~= nil)"))
    shot("top")
    for row, text, name, want in (("Stardust", "2.5M", "Stardust", 2.5e6), ("Section", "5", "BestZone", 5), ("Wings", "4", "WingTier", 4)):
        put(row, text)
        say(f"{row}: {text}", float(attr(name)) == want, f"{attr(name)}, the row says {now(row)}")
    put("Training", "4")
    say("Training: 4", attr("Workshop").startswith("4,4,4"), f"{attr('Workshop')}, {now('Training')}")
    put("WingPower", "500")
    say("WingPower: 500 (with every level of his wings there, none of it is spent at once)", attr("WingPower") == "500", f"{attr('WingPower')}, {now('WingPower')}")
    for row, text, want in (("Snowflakes", "1,200", "1.2K"), ("SaveAll", "3", "3"), ("Pen", "3", "3 of 8"), ("Tree", "2", "2 of 16")):
        put(row, text)
        say(f"{row}: {text}", now(row) == want, now(row))
    was = float(attr("EffectiveLuck"))
    put("Luck", "2")
    say("Extra Luck raises the luck", float(attr("EffectiveLuck")) > was, f"{was} -> {attr('EffectiveLuck')}")
    put("Stardust", "many")
    say("a word is no number: nothing changes", float(attr("Stardust")) >= 2.5e6, attr("Stardust"))
    pets = int(attr("PetCount"))
    put("Pet", "storm dragon, huge, golden", "Give")
    say("a pet by its name, size and look", int(attr("PetCount")) == pets + 1 and attr("ATPet") == "StormDragon Huge Golden", attr("ATPet"))
    put("Passes", "", "On")
    say("all passes on", "Training16" in attr("PassesOwned"), attr("PassesOwned"))
    put("Passes", "", "Off")
    say("and off", attr("PassesOwned") == "", attr("PassesOwned"))
    put("Gifts", "", "All Rewards")
    put("Gifts", "", "15 Min Boosts")
    client(LIST + "L.CanvasPosition = Vector2.new(0, 9999) return 1")
    time.sleep(0.5)
    shot("foot")
    put("Events", "", "ZEUS STORM")
    say("an event starts", attr("ATEvent") == "Storm", attr("ATEvent"))
    client("p:SetAttribute('QAOpenScreen', '') return 1")
    time.sleep(3)
    shot("after")
    errs = [x for x in studio.call("get_console_output", {}).splitlines() if "Admin" in x and ("rror" in x or "attempt" in x)]
    say("no errors", not errs, "; ".join(errs[:3]))
finally:
    print(studio.call("start_stop_play", {"is_start": False})[-20:])
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) pcall(function() game:GetService('StudioDeviceSimulatorService'):SetDeviceAsync('hd_1080') end) return 1", "Edit")
print("ADMIN", "PASS" if S.bad == 0 else f"FAIL {S.bad}")
