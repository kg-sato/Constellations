"""One next upgrade at every place (owner, 2026-12-29: "players no matter the age could immediatly understand what to buy and where to go ... give players
less options to diverge"), and the numbers they show since his second playtest (2027-01-01: no lock, every number is what would happen now). In the running
game, real clicks. Starts and stops Play (about a minute and a half).
    python tools/studio_lock.py <name> -- python tools/one_path_test.py [pc_16x9 | phone_20x9]      pictures: qa/one_path/
The Sky Tree and the pen's sign have their own (tools/sky_tree_shots.py clicks, sign), the training too (tools/tunnel_shots.py winds, level)."""
import os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = (sys.argv[1:] or ["pc_16x9"])[0]
sys.argv = [sys.argv[0], "qa/one_path"]                      # egg_test and cine_clip read their folder from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402

OUT = ROOT / "qa" / "one_path"
OUT.mkdir(parents=True, exist_ok=True)
bad = 0


def say(what, ok, more=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", what, more, flush=True)


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{WHERE}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def last(code):
    return client(code).strip().splitlines()[-1]


def give(tier, power, money):
    server(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{tier}:{power}:{money}') return 1")
    time.sleep(1.5)


def opened(name, wait=2.5):
    client(f"p:SetAttribute('QAOpenScreen', '') task.wait(0.5) p:SetAttribute('QAOpenScreen', '{name}') return 1")
    time.sleep(wait)


CARDS = """local RS = game:GetService('ReplicatedStorage') local LM, WC = require(RS.Shared.LuckMath), require(RS.Config.WorkshopConfig)
local trained = LM.Trained(WC.Levels(p:GetAttribute('Workshop')).Wings, p:GetAttribute('WingPower'))
local green, wrong, all = {}, {}, {}
for _, d in p.PlayerGui:GetDescendants() do
  local t = tonumber(string.match(d.Name, '^Wing(%d+)$') or '') local b = t and d:FindFirstChild('Action', true)
  if b then
    if b.Active and b:GetAttribute('Kind') == 'Lime' then table.insert(green, t) end
    local say, want = d.Sub.Text, math.floor((select(2, LM.FlightBudget(t, 1, trained, p:GetAttribute('SpeedPctBonus') or 0))) + 0.5)
    if (string.gsub(say, '%D', '')) ~= tostring(want) then table.insert(wrong, t .. ' says ' .. say .. ', flies ' .. want) end
    all[t] = say
  end
end
return 'WINGS ' .. table.concat(green, ',') .. ' | ' .. table.concat(wrong, '; ') .. ' | ' .. tostring(all[1]) .. ' ' .. tostring(all[2]) .. ' ' .. tostring(all[3])"""
OFFER = """local g for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'OfferCard' and d:IsA('GuiObject') then g = d end end
return 'OFFER ' .. tostring(g.Visible) .. ' | ' .. g.Body.Title.Text .. ' | ' .. g.Body.Line.Text .. ' | ' .. g.Body.Price.Text .. ' | ' .. g.Body.Teleport.Label.Text"""

dev = [d for d in ui_sweep.DEVICES if d[0] == WHERE][0]
if studio.playing():
    sys.exit("in Play")
C.SAVE.update(Stardust=5000, WingPower=200, WingTier=2, EquippedWingTier=2, BestZone=12, Workshop={"WingSize": 2, "TopSpeed": 2, "Glide": 2}, Levels={}, TotalFlights=9)
try:
    C.seed(True)
    studio.call("start_stop_play", {"is_start": True})
    subprocess.run([sys.executable, str(ROOT / "tools/studio_win.py"), "wake"], capture_output=True)
    for _ in range(60):
        if "|true|Hub|nil|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen')) .. '|'"):
            break
        time.sleep(1)
    ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
    client("p:SetAttribute('AutoTest', 'clip') return 1")
    time.sleep(2)
    C.aim()

    give(2, 200, 3_000_000)
    opened("Wings", 4)
    shot("wings")
    seen = last(CARDS).split(" | ")
    say("one green button in the Wing Shop", re.fullmatch(r"WINGS \d+", seen[0]), seen[0])
    say("every pair says how far he would fly with it now, trained as he is", seen[1] == "", f"{seen[1]} ({seen[2]})")
    opened("")
    time.sleep(1)

    for kind in ("Train", "Wing", "Luck"):
        client(f"p:SetAttribute('QAOffer', '{kind}') return 1")
        time.sleep(2)
        shot(f"offer_{kind}")
        card = last(OFFER)
        want = {"Train": r"FLY FARTHER! \| NEXT: .+ \| FREE! \| TRAIN", "Wing": r"NEW WINGS! \| .+ \| \$.+ \| SHOP", "Luck": r"MORE LUCK! \| RARE PETS X1\.5 LUCK \| \$.+ \| SKY TREE"}[kind]
        say(f"the card {kind} says one thing, one number, one button", re.fullmatch(r"OFFER TRUE \| " + want, card.upper()), card)
    client("p:SetAttribute('QAOffer', nil) return 1")

    give(12, 0, 30_000_000_000_000)
    opened("Airship", 3)
    client("""for _, d in p.PlayerGui:GetDescendants() do if d:IsA('GuiButton') and d:FindFirstChild('Label') and string.upper(d.Label.Text) == 'UPGRADE' and d.AbsoluteSize.X > 4 then d.Name = 'ShipTab' end end return 1""")
    at = re.search(r"AT (-?\d+) (-?\d+)", client("""local b for _, d in p.PlayerGui:GetDescendants() do if d.Name == 'ShipTab' then b = d end end
return b and string.format('AT %d %d', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2) or 'none'"""))
    C.tap(int(at[1]), int(at[2]))
    time.sleep(1.2)
    shot("ship")
    faces = last("""local out = {} for _, d in p.PlayerGui:GetDescendants() do if table.find({ 'Speed', 'Cargo', 'Cabin' }, d.Name) and d:IsA('GuiObject') and d.Visible and d:FindFirstChild('Buy', true) then table.insert(out, d.Name) end end return 'SHIP ' .. table.concat(out, ',')""")
    say("one upgrade for the ship, the cheapest", faces.endswith("SHIP Cargo"), faces)
    words = last("""local out = {} for _, d in p.PlayerGui.Screens:GetDescendants() do if d:IsA('TextLabel') and string.find(string.lower(d.Text), 'money') then table.insert(out, d.Text) end end return 'MONEY ' .. table.concat(out, ', ')""")
    say("no word of money in the ship's window", words.strip() == "MONEY", words)
finally:
    log = studio.call("get_console_output", {}).splitlines()
    for i, line in enumerate(log):
        if "Stack Begin" in line:
            print("LOG", " / ".join(x.strip()[:200] for x in log[max(0, i - 1):i + 3]))
    studio.call("start_stop_play", {"is_start": False})
    C.seed(False)
print("ONE PATH", "PASS" if not bad else f"{bad} FAILED")
