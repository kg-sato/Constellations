"""The box for codes, the first free playtime gift and Roblox's own two questions in Play, with real clicks and keys (owner, 2027-01-02). Starts and stops
Play itself; refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/codes_test.py <out folder> [pc | phone] [codes,gifts,ask,window]
codes  = a right code typed into the Settings, the same once more, a wrong one: the answer under the word, and what the save then holds
gifts  = a new player in no group: his first gift opens, every other one says what it needs, and a tap on it brings the card for that
ask    = after a pet that is rare for its section the favorite, after another one a minute later the notifications (QANoAsk keeps the windows away)
window = the favorite's real window of Roblox, for a picture (nobody presses it)
The rules themselves: tools/gates/codes.luau."""
import os, pathlib, re, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
if len(sys.argv) < 2:
    raise SystemExit(__doc__)
OUT, DEV = pathlib.Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "pc"
PARTS = (sys.argv[3] if len(sys.argv) > 3 else "codes,gifts,ask").split(",")
sys.argv = [sys.argv[0], str(OUT)]
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402  a grown save (seed) and real clicks (aim, tap)
ACT = "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer("
bad = []


def client(code):
    return C.last(C.LP + code)


def server(code):
    return C.last("local pl = game:GetService('Players'):GetPlayers()[1] " + code, "Server")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{DEV}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def check(name, ok, detail=""):
    print("PASS" if ok else "FAIL", name, "|", detail, flush=True)
    bad.extend([] if ok else [name])


def press(path):
    """a real click on the middle of what stands at the end of this path of names under the open window"""
    at = re.search(r"AT (-?\d+) (-?\d+)", client(f"local b = p.PlayerGui.Screens for n in string.gmatch('{path}', '[^/]+') do b = b and b:FindFirstChild(n, true) end "
                   "if not b then return 'gone' end local m = b.AbsolutePosition + b.AbsoluteSize / 2 return string.format('AT %d %d', m.X, m.Y)"))
    if not at:
        check("there is " + path, False)
        return
    C.tap(int(at[1]), int(at[2]))


def keys(word):
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "textInput", "text_inputs": word}]})


def window(name):
    client(f"p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', '{name}') return 1")
    time.sleep(3)


def codes():
    def enter(word, name):
        press("Codes/Box")
        time.sleep(0.4)
        keys(word)
        time.sleep(0.3)
        typed = client("local b = p.PlayerGui.Screens:FindFirstChild('Codes', true):FindFirstChild('Box', true) return '<' .. b.Text .. '>'")
        if name == "right":
            shot("typed")
        press("Codes/Claim")
        time.sleep(1)
        shot(name)
        return typed, client("return p.PlayerGui.Screens:FindFirstChild('Codes', true):FindFirstChild('Hint', true).Text")
    window("Settings")
    shot("settings")
    size = client("local b = p.PlayerGui.Screens:FindFirstChild('Codes', true) local function s(n) local g = b:FindFirstChild(n, true) return string.format('%s %d x %d ', n, g.AbsoluteSize.X, g.AbsoluteSize.Y) end return s('Box') .. s('Claim')")
    check("a thumb fits on both" if DEV == "phone" else "both are there", DEV != "phone" or min(int(n) for n in re.findall(r"x (\d+)", size)) >= 44, size)
    typed, said = enter("release", "right")
    check("RELEASE", said == "Done!" and typed == "<release>", typed + " " + said)
    typed, said = enter("RELEASE", "again")
    check("once more", said == "Already used", said)
    typed, said = enter("FROSTFALL", "frost")
    check("FROSTFALL", said == "Done!", said)
    typed, said = enter("PLEASE", "wrong")
    check("a wrong one", said == "Not a code", said)


def gifts():
    window("Gifts")
    shot("gifts")
    words = "local s = p.PlayerGui.Screens local t = {} for i = 1, 6 do local h = s:FindFirstChild('Gift' .. i, true):FindFirstChild('OpenHolder', true) table.insert(t, if h.Visible then h:FindFirstChild('Label', true).Text else '-') end return table.concat(t, ' / ') .. ' = ' .. s:FindFirstChild('Next', true).Text"
    said = client(words)
    check("only the first one says OPEN", said.startswith("Open! / Like + Join! / Like + Join!"), said)
    press("Gift1/Hit")
    time.sleep(1.5)
    shot("first_open")
    got = client("return tostring(p:GetAttribute('GiftsClaimed')) .. ' ' .. tostring(p:GetAttribute('FirstGiftOut'))")
    check("the first gift opens without anything", got == "1 true", got)
    for _ in range(20):  # its picture stands over the window until he goes on
        if client("return '<' .. tostring(p:GetAttribute('CineState')) .. '>'") in ("<>", "<nil>"):
            break
        C.go_on()
        time.sleep(1)
    window("Gifts")
    shot("gifts_after")
    said = client(words)
    check("every other one says what it needs", said.startswith("- / Like + Join! / Like + Join!") and "Ready" not in said, said)
    press("Gift2/Hit")
    time.sleep(1.2)
    shot("gate")
    there = client("return tostring(p.PlayerGui.Screens:FindFirstChild('GiftGate', true) ~= nil) .. ' ' .. tostring(p:GetAttribute('GiftsClaimed'))")
    check("a tap on it brings the card", there == "true 1", there)
    client("p:SetAttribute('QAOpenScreen', '') return 1")


def give(pet):
    client(ACT + f"'Admin', {{ Do = 'Pet', Id = '{pet}', Size = 'Normal', Mut = 'None' }}) return 1")


def asked(seconds):
    for _ in range(seconds):
        said = client("return '<' .. tostring(p:GetAttribute('QAAsked')) .. '>'")
        if said != "<nil>":
            break
        time.sleep(1)
    return said


def ask():
    client("p:SetAttribute('QANoAsk', true) return 1")
    give("SkyChick")
    check("a common pet: nothing", asked(8) == "<nil>")
    give("ZephyrDragonfly")
    window("Shop")
    check("not over an open window", asked(8) == "<nil>")
    client("p:SetAttribute('QAOpenScreen', '') return 1")
    check("a rare one, back in the hub: the favorite", asked(12) == "<Favorite>")
    can = client("local ok, yes = pcall(function() return game:GetService('ExperienceNotificationService'):CanPromptOptInAsync() end) return tostring(ok) .. ' ' .. tostring(yes)")
    client("p:SetAttribute('QAAsked', nil) return 1")
    give("ZephyrDragonfly")
    check("another one within the minute: nothing", asked(10) == "<nil>")
    time.sleep(50)
    give("ZephyrDragonfly")
    said = asked(12)
    check("one after it: the notifications, where Roblox would show them", said == ("<Notify>" if can == "true true" else "<nil>"), f"{said}, CanPromptOptInAsync: {can}")
    client("p:SetAttribute('QAAsked', nil) return 1")
    give("ZephyrDragonfly")
    check("never the favorite again", asked(8) != "<Favorite>")


def real():
    give("ZephyrDragonfly")
    print("asked", asked(15), flush=True)
    time.sleep(2)
    shot("favorite_window")
    print("what Roblox shows:", client("local t = {} for _, d in game:GetService('CoreGui'):GetDescendants() do if d:IsA('TextLabel') and string.find(string.lower(d.Text), 'favorite') then table.insert(t, d.Text) end end return '<' .. table.concat(t, ' | ') .. '>'"), flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    C.SAVE["PlaytimeSeconds"] = 2000
    try:
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestNoGroup', true) return 1", "Edit")
        C.seed(True)
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(60):
            if client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. tostring(p:GetAttribute('ActiveState')) .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen') == nil)") == "|trueHubtrue":
                break
            time.sleep(1.5)
        time.sleep(3)
        label = {"pc": "pc_16x9", "phone": "phone_20x9"}[DEV]
        ui_sweep.set_device(*next(d for d in ui_sweep.DEVICES if d[0] == label)[1:], "Client")
        time.sleep(2)
        C.aim()
        for part in PARTS:
            {"codes": codes, "gifts": gifts, "ask": ask, "window": real}[part]()
    finally:
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestNoGroup', nil) return 1", "Edit")
    errors = [l for l in studio.call("get_console_output", {})[-8000:].splitlines() if re.search(r"\[AskOnce\]|Stack Begin|attempt to|rror:", l)]
    print("errors:", *errors[:10], sep="\n  ")
    print("FAILED: " + ", ".join(bad) if bad else "CODES TEST PASS", flush=True)


if __name__ == "__main__":
    main()
