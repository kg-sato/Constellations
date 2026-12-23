"""One Play of the "Welcome Back!" window (2026-12-23, qa/canvas/11-rewards) on one device: a save whose player was away joins and the
window must open by itself in the lobby; then 12 minutes, 3 hours and 30 hours, each with pets in the pen and with an empty one.
Claim is a real click (PC) or tap (phone). Pictures of the window, of the winnings on their way and of the card after them, and the
server's own record before and after each claim, so that what the window promised can be held against what was paid.
Uses rewards_shots.py's helpers; refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/offline_shots.py <out folder> <pc|phone> [film] [double] [afk] [only=180,1800n]
film: also a video of the case with 3 hours and pets. double: at the end the 2x button stands beside Claim (its product gets an id
for this Play only) and the server doubles that claim as the receipt would. afk: at the end the player stands still in the lobby
(EventsConfig.Rested.AfkSeconds is 12 for this Play) and then presses a key. calm: at the end once with Reduced Motion. only: these
cases (minutes, n = no pets; the first one joins, with pets). After the first claim the key on the grown levels' card is pressed.
again: the first window is closed with its X instead, must stay closed, and the Rested card's own button must bring it back."""
import json, subprocess, sys, time

import rewards_shots as W  # reads the same <out folder> from argv
from rewards_shots import D, LP, ROOT, studio

ARGS = sys.argv[2:]
DEV = "phone" if "phone" in ARGS else "pc"
CASES = ["12", "180", "1800", "12n", "180n", "1800n"] if DEV == "phone" else ["1800", "180", "12", "1800n", "180n", "12n"]  # the first one joins
CASES = next((a[5:].split(",") for a in ARGS if a.startswith("only=")), CASES)
LEVELS, FUND, CAP = {"Training": 6, "Income": 5, "Luck": 4, "Bag": 2, "Space": 1}, 40000, 24 * 3600
PETS = ("StarHamster", "OrbitDrone", "ThunderOwl", "RadarBat")
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 4, "Levels": LEVELS, "TreeFund": FUND,
        "OwnedPets": {f"u{i}": {"SpeciesId": s, "Rarity": "Common", "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False} for i, s in enumerate(PETS)},
        "PlotSlots": [{"PetUid": f"u{i}", "PendingStardust": 0, "LastTickUnix": 0} for i in range(len(PETS))]}
# a script put into the running game: a ProfileManager or a config that a tool's own command requires is a second, empty one
INSIDE = """local p = game:GetService('Players').LocalPlayer or game:GetService('Players'):GetPlayers()[1]
p:SetAttribute('QAInside', nil)
local s = Instance.new('%s')
s.Source = [[local p = game:GetService('Players').LocalPlayer or game:GetService('Players'):GetPlayers()[1]
local ok, out = pcall(function() %s end)
p:SetAttribute('QAInside', tostring(out))
script:Destroy()]]
s.Parent = %s
for _ = 1, 240 do if p:GetAttribute('QAInside') then break end task.wait() end
return p:GetAttribute('QAInside') or 'no answer from inside'"""
SERVER = """local pm = require(game:GetService('ServerScriptService').Core.ProfileManager)
local d = pm.GetData(p)
"""
STATE = SERVER + """local L = d.Levels
return string.format('SERVER money %d power %d tree T%d I%d L%d B%d S%d fund %d rested %d away %d doubles %d', d.Stardust, d.WingPower, L.Training, L.Income, L.Luck, L.Bag, L.Space, d.TreeFund, d.RestedSeconds, d.AwaySeconds, d.OfflineDoubles)"""
BANK = SERVER + """d.RestedSeconds, d.AwaySeconds, d.TreeFund = %d, %d, %d
d.Levels = game:GetService('HttpService'):JSONDecode('%s')
for i = 1, %d do d.PlotSlots[i].PetUid = if %s then 'u' .. (i - 1) else '' end
pm.SyncAttributes(p)
pm.PushSnapshot(p, { 'Offline', 'Levels', 'PlotSlots' })
return 'banked'"""
DOUBLE = "for _, q in require(game:GetService('ReplicatedStorage').Config.ShopConfig).Products do if q.Key == 'DoubleOffline' then q.Id = 1 end end return 'the 2x has an id'"
STAND = "require(game:GetService('ReplicatedStorage').Config.EventsConfig).Rested.AfkSeconds = 12 return 'standing still counts after 12 s'"
OPEN = LP + """local t, scr = os.clock(), p.PlayerGui:WaitForChild('Screens')
while os.clock() - t < 45 do
  if p:GetAttribute('UIModalOpen') == true and scr:FindFirstChild('Claim', true) then return string.format('OPEN by itself after %.1f s', os.clock() - t) end
  task.wait(0.05)
end
return 'OPEN never: modal ' .. tostring(p:GetAttribute('UIModalOpen')) .. ' state ' .. tostring(p:GetAttribute('ActiveState')) .. ' loading ' .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen') ~= nil)"""
# every text of the window and of the grown levels' card: what it says and how high its box stands, px
TEXTS = LP + """local out = {}
for _, root in { p.PlayerGui:FindFirstChild('Screens'), p.PlayerGui:FindFirstChild('Grown', true) } do
  for _, l in root:GetDescendants() do
    local seen, up = l:IsA('TextLabel') and l.Text ~= '' and l.Name ~= 'Fill' and l.Name ~= 'Glow' and l.AbsoluteSize.Y > 0, l
    while seen and up:IsA('GuiObject') do seen, up = up.Visible, up.Parent end
    if seen then
      table.insert(out, string.format('%s "%s" %d', l.Name, l.Text, l.AbsoluteSize.Y))
    end
  end
end
return table.concat(out, ' | ')"""
rep = {}


def press(card, name):
    """a real press on a button of a card at the right"""
    spot, W.SPOT = W.SPOT, W.SPOT.replace("p.PlayerGui.Screens", f"p.PlayerGui:FindFirstChild('{card}', true)")
    try:
        return W.tap(name, "", touch=DEV == "phone")
    finally:
        W.SPOT = spot


def again(key):
    modal = LP + "return 'modal ' .. tostring(p:GetAttribute('UIModalOpen'))"
    hit = W.tap("Close", "", touch=DEV == "phone")
    time.sleep(5)
    D.shot(key + "_closed")
    say(key + " X", hit + " | after 5 s " + W.last(modal) + " | " + server(STATE))
    probe(key + " closed")
    hit = press("Rested", "Claim")
    time.sleep(1.5)
    say(key + " card again", hit + " | " + W.last(modal))
    look(key + "_again")


def press_card(key):
    """the Sky Tree must open"""
    hit = press("Grown", "Tree")
    time.sleep(1.2)
    D.shot(key + "_tree")
    say(key + " card key", hit + " | " + W.last(TEXTS)[:160])


def probe(key):
    full = json.loads(studio.run(D.ui_sweep.PROBE, "Client").split("UIPROBE ", 1)[1].strip().splitlines()[0])
    say(key + " probe", json.dumps({k: v for k, v in full.items() if v}))


def server(code):
    return W.last(INSIDE % ("Script", code, "game:GetService('ServerScriptService')"), "Server")


def client(code):
    return W.last(INSIDE % ("LocalScript", code, "p.PlayerGui"), "Client")


def say(key, text):
    rep[key] = text
    print(key, "|", text[-600:], flush=True)


def show(case):
    """bank the time and open the window as the card on the right does"""
    secs = min(int(case.strip("n")) * 60, CAP)
    server(BANK % (secs, secs, FUND, json.dumps(LEVELS), len(PETS), "false" if case.endswith("n") else "true"))
    D.attr("QAOpenScreen", "")  # the seam answers to a change only
    time.sleep(0.3)
    D.attr("QAOpenScreen", "Offline")


def look(key):
    time.sleep(4.6)  # the numbers have run and the levels stand on the tree
    D.shot(key)
    say(key + " texts", W.last(TEXTS))


def claim(key):
    say(key + " before", server(STATE))
    D.attr("QAAnswers", "")
    hit = W.tap("Claim", "", touch=DEV == "phone")
    D.shot(key + "_fly")
    say(key + " click", hit)
    time.sleep(0.8)
    D.shot(key + "_after")
    say(key + " after", server(STATE) + " | " + W.last(LP + "return tostring(p:GetAttribute('QAAnswers'))"))
    say(key + " card", W.last(TEXTS))


def main():
    D.OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    try:
        D.LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    try:
        save = {**SAVE, "LastLogoutUnix": int(time.time()) - int(CASES[0].strip("n")) * 60}
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        D.device(DEV)
        W.last(W.LISTEN)
        say("join", W.last(OPEN))
        for i, case in enumerate(CASES):
            key = f"{DEV}_{case}"

            def one():
                if i:
                    show(case)
                look(key)
                if i == 0:
                    probe(key + " window")
                    say(key + " cost", W.last(W.COST))
                    if "again" in ARGS:
                        again(key)
                claim(key)
                if i == 0:
                    probe(key + " card")
                    press_card(key)
            if case == "180" and "film" in ARGS:
                W.film(key, 0, one)
            else:
                one()
        if "double" in ARGS:
            print(client(DOUBLE), flush=True)
            show("180")
            look(DEV + "_double")
            claim(DEV + "_double")
            say("doubled", server("require(game:GetService('ServerScriptService').Systems.OfflineServer).Double(p) return 'doubled'") + " " + server(STATE))
            D.shot(DEV + "_doubled")
        if "afk" in ARGS:
            print(server(STAND), "|", client(STAND), "|", server(BANK % (0, 0, FUND, json.dumps(LEVELS), len(PETS), "true")), flush=True)
            for _ in range(6):
                time.sleep(4)
                print("standing", server(STATE)[-60:], flush=True)
            say("afk", server(STATE) + " modal " + W.last(LP + "return tostring(p:GetAttribute('UIModalOpen'))"))
            W.live(["user_keyboard_input", json.dumps({"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Q"}]})], 45)
            say("afk key", W.last(OPEN))
            look(DEV + "_afk")
            claim(DEV + "_afk")
        if "calm" in ARGS:
            studio.run(W.FIRE % "'SetSettings', { ReducedMotion = true }", "Client")
            time.sleep(1)
            show("180")
            time.sleep(1.2)
            D.shot(DEV + "_calm")
            claim(DEV + "_calm")
        rep["validate"] = W.last(D.VALIDATE)
        print(rep["validate"], flush=True)
    finally:
        con = W.live(["get_console_output", "{}"], 60).splitlines()
        errs = [" | ".join(con[max(i - 1, 0):i + 2]) for i, x in enumerate(con) if D.ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        time.sleep(1.5)
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
        D.LOCK.rmdir()
        (D.OUT / f"report_{DEV}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
