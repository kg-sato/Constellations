"""One next upgrade everywhere (owner, 2026-12-29: "players no matter the age could immediatly understand what to buy and where to go ... give players
less options to diverge"): a new player's upgrades in the running game, bought by real clicks, also by wrong ones. Starts and stops Play (about a minute).
    python tools/studio_lock.py main -- python tools/one_path_test.py [pc_16x9 | phone_20x9]      pictures: qa/one_path/"""
import json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = (sys.argv[1:] or ["pc_16x9"])[0]
sys.argv = [sys.argv[0], "qa/one_path"]                      # egg_test and cine_clip read their folder from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402
from tunnel_shots import STEP_IN  # noqa: E402

OUT = ROOT / "qa" / "one_path"
OUT.mkdir(parents=True, exist_ok=True)
bad = 0
FIND = """local b for _, d in p.PlayerGui:GetDescendants() do if d:IsA('GuiObject') and d.Name == '%s' and d.AbsoluteSize.X > 4 then b = d end end
return b and string.format('AT %%d %%d', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2) or 'none'"""
# what the server last told the client: the upgrades bought
STATE = "return 'S ' .. (p:GetAttribute('QALevels') or '{}') .. ' | ' .. tostring(p:GetAttribute('Stardust')) .. ' | ' .. tostring(p:GetAttribute('Workshop')) .. ' | ' .. tostring(p:GetAttribute('WingPower'))"
BOARD = """local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
local f = p.PlayerGui:FindFirstChild('PenBoard' .. p:GetAttribute('AssignedPlotIndex')):FindFirstChild('Face')
return 'BOARD ' .. f.Title.Text .. ' | ' .. string.gsub(f.Value.Text, '<.->', '') .. ' | ' .. f.Price.Label.Text"""
SIGN = """for _, g in workspace:GetDescendants() do if g:IsA('BillboardGui') then for _, t in g:GetDescendants() do if t:IsA('TextLabel') and string.upper(t.Text) == 'SKY TREE' then
 local o = {} for _, l in g:GetDescendants() do if l:IsA('TextLabel') and l.Text ~= '' and not table.find(o, l.Text) then table.insert(o, l.Text) end end return 'SIGN ' .. table.concat(o, ' | ') end end end end return 'no sign'"""


def say(what, ok, more=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", what, more, flush=True)


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{WHERE}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def click(name, n=1):
    at = re.search(r"AT (-?\d+) (-?\d+)", client(FIND % name))
    for _ in range(n if at else 0):
        C.tap(int(at[1]), int(at[2]))
    time.sleep(1)
    return bool(at)


def state():
    a, money, ws, power = (x.strip() for x in client(STATE)[2:].split(" | "))
    return {k: v for k, v in json.loads(a or "{}").items() if v}, float(money), ws, float(power)


def give(tier, power, money):
    server(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{tier}:{power}:{money}') return 1")
    time.sleep(1.2)


def opened(name, wait=2.5):
    client(f"p:SetAttribute('QAOpenScreen', '') task.wait(0.4) p:SetAttribute('QAOpenScreen', '{name}') return 1")
    time.sleep(wait)


dev = [d for d in ui_sweep.DEVICES if d[0] == WHERE][0]
if studio.playing():
    sys.exit("in Play")
C.SAVE.update(Stardust=5000, WingPower=2000, WingTier=1, EquippedWingTier=1, BestZone=12, Workshop={"WingSize": 0, "TopSpeed": 0, "Glide": 0}, Levels={})
try:
    C.seed(True)
    studio.call("start_stop_play", {"is_start": True})
    subprocess.run([sys.executable, str(ROOT / "tools/studio_win.py"), "wake"], capture_output=True)
    for _ in range(40):
        if "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"):
            break
        time.sleep(1)
    ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
    client("""p:SetAttribute('AutoTest', 'clip') local H, R = game:GetService('HttpService'), game:GetService('ReplicatedStorage').Remotes
R.ProfileSnapshot.OnClientEvent:Connect(function(s) if type(s) == 'table' and s.Levels then p:SetAttribute('QALevels', H:JSONEncode(s.Levels)) end end)
R.HubAction:FireServer('RequestSnapshot') return 1""")
    time.sleep(2)
    C.aim()

    sign = client(BOARD)
    say("the pen's sign offers the one next upgrade", "PET MONEY | " in sign.upper() and "\u2192" in sign and sign.strip().endswith("$150"), sign[-70:])
    say("the sign over the Sky Tree names the same", "PET MONEY" in client(SIGN).upper() and "$150" in client(SIGN), client(SIGN)[-90:])

    opened("SkyTree", 4.5)
    shot("tree")
    card = client("""local s = p.PlayerGui.Screens local function t(n) return s:FindFirstChild(n, true).Text end
return 'CARD ' .. t('LadderName') .. ' | ' .. t('Now') .. ' \u2192 ' .. t('After') .. ' | ' .. s:FindFirstChild('Buy', true).Label.Text""")
    same = lambda x: re.sub(r"^.*(CARD|BOARD) |Buy ", "", x.strip().splitlines()[-1])
    say("the tree's card says the same as the sign", same(card) == same(client(BOARD)), f"{same(card)} / {same(client(BOARD))}")
    one = client("""local out = {} for _, k in { 'Space', 'Income', 'Training', 'Luck', 'Bag' } do for _, d in p.PlayerGui:GetDescendants() do
 if d.Name == 'Price' .. k and d.Visible then table.insert(out, k) end end end return 'PRICES ' .. table.concat(out, ',')""")
    say("one price on the whole tree", one.strip().endswith("PRICES Income"), one[-60:])
    was = state()
    click("HeadLuck", 3)                                           # a wrong branch, three times
    now = state()
    say("clicks on a wrong branch buy nothing", now[:2] == was[:2], f"{was[:2]} -> {now[:2]}")
    click("PriceIncome")
    now = state()
    say("a click on the price buys that upgrade", now[0] == {"Income": 1} and now[1] == was[1] - 150, f"{was[:2]} -> {now[:2]}")  # (on a phone the wrong tap has brought in the card)
    before = now
    click("Buy")
    now = state()
    say("BUY buys the next one", sum(now[0].values()) == sum(before[0].values()) + 1, f"{before[0]} -> {now[0]}")
    shot("tree_after")
    time.sleep(1.2)
    client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('BuyLevel', { Key = 'Space' }) task.wait(0.8) return 1")
    say("the server refuses an upgrade that is not next", state()[0] == now[0] and state()[1] == now[1], str(state()[:2]))

    give(1, 2000, 2_000_000)
    opened("Wings")
    shot("wings")
    green = client("""local out = {} for _, d in p.PlayerGui:GetDescendants() do local t = string.match(d.Name, '^Wing(%d+)$') local b = t and d:FindFirstChild('Action', true)
 if b and b.Active and b:GetAttribute('Kind') == 'Lime' then table.insert(out, t) end end return 'GREEN ' .. table.concat(out, ',')""")
    say("one green button in the Wing Shop: the best pair he can pay for", green.strip().endswith("GREEN 3"), green[-40:])

    give(2, 9000, 5000)
    client("p:SetAttribute('QAOpenScreen', '') return 1")
    time.sleep(0.6)
    was = state()
    client(STEP_IN)
    for _ in range(30):
        if "true" in client("return tostring(p:GetAttribute('Training'))"):
            break
        time.sleep(0.3)
    time.sleep(3)
    shot("training")
    cards = client("local n = 0 for _, d in p.PlayerGui.TunnelUI.Road:GetDescendants() do if d:IsA('GuiButton') then n += 1 end end return 'CARDS ' .. n")
    say("one upgrade in the training", cards.strip().endswith("CARDS 1"), cards[-12:])
    click("WingsButton")
    time.sleep(1.5)
    shot("training_film")
    now = state()
    say("a press on it lifts size, speed and glide together", now[2] == "1,1,1" and now[3] < was[3], f"{was[2:]} -> {now[2:]}")
    time.sleep(6)
    shot("training_after")
    client("p:SetAttribute('QATrain', 'leave') return 1")
    time.sleep(3)

    give(12, 0, 30_000_000_000_000)
    opened("Airship")
    client("""for _, d in p.PlayerGui:GetDescendants() do if d:IsA('GuiButton') and d:FindFirstChild('Label') and string.upper(d.Label.Text) == 'UPGRADE' and d.AbsoluteSize.X > 4 then d.Name = 'ShipTab' end end return 1""")
    click("ShipTab")
    shot("ship")
    faces = client("""local out = {} for _, d in p.PlayerGui:GetDescendants() do if table.find({ 'Speed', 'Cargo', 'Cabin' }, d.Name) and d:IsA('GuiObject') and d.Visible and d:FindFirstChild('Buy', true) then table.insert(out, d.Name) end end return 'SHIP ' .. table.concat(out, ',')""")
    say("one upgrade for the ship, the cheapest", faces.strip().endswith("SHIP Cargo"), faces[-40:])
    opened("")
    time.sleep(5)
    shot("hub")
finally:
    log = studio.call("get_console_output", {}).splitlines()
    for i, line in enumerate(log):
        if "Stack Begin" in line:
            print("LOG", " / ".join(x.strip()[:200] for x in log[max(0, i - 1):i + 3]))
    studio.call("start_stop_play", {"is_start": False})
    C.seed(False)
print("ONE PATH", "PASS" if not bad else f"{bad} FAILED")
