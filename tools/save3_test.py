"""Save All 3 as a gift, in the running game (owner, 2026-12-30: "Make sure all of those features are all built", "have it give 1 per day and remove the free choose
all from hourly 6 hour and daily from the bottom"): day 6 is claimed with a real click and gives one, the bar of effects shows it, the three chests give none,
the winter shop sells one for snowflakes, and the next landing saves all three pets and uses it up. Starts and stops Play itself, about a minute and a half.
    python tools/studio_lock.py main -- python tools/save3_test.py [pc_16x9 | phone_20x9]      pictures: qa/save3/"""
import json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = (sys.argv[1:] or ["pc_16x9"])[0]
sys.argv = [sys.argv[0], "qa/save3"]                          # egg_test and cine_clip read their folder from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402

OUT = ROOT / "qa" / "save3"
# what the server tells him: the save's number of them, and how a landing's pets were saved
LISTEN = """local R = game:GetService('ReplicatedStorage').Remotes
R.ProfileSnapshot.OnClientEvent:Connect(function(s) if type(s) == 'table' and s.SaveAllCredits then p:SetAttribute('T3Credits', s.SaveAllCredits) end if type(s) == 'table' and s.Snowflakes then p:SetAttribute('T3Flakes', s.Snowflakes) end end)
for _, r in R:GetChildren() do if r:IsA('RemoteEvent') then r.OnClientEvent:Connect(function(a) if type(a) == 'table' and a.Phase then
 if a.Phase == 'Result' then p:SetAttribute('T3Saved', #(a.Saved or {})) end end end) end end
R.HubAction:FireServer('RequestSnapshot', nil) return 1"""
FIND = """local b for _, d in p.PlayerGui.Screens:GetDescendants() do if d.Name == '%s' and d:IsA('GuiObject') and d.AbsoluteSize.X > 4 then b = d end end
return b and string.format('AT %%d %%d', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2) or 'none'"""
bad = 0


def say(what, ok, more=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", what, more, flush=True)


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{WHERE}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def attr(name):
    return client(f"return '<' .. tostring(p:GetAttribute('{name}')) .. '>'").split("<")[-1].split(">")[0]


def until(name, want, seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        if attr(name) == want:
            return True
        time.sleep(0.4)
    return False


def quiet(limit=25):
    """no film and no window"""
    t0 = time.time()
    while time.time() - t0 < limit:
        if "FREE" in client("return (p:GetAttribute('CineState') == nil or p:GetAttribute('CineState') == '') and p:GetAttribute('ActiveState') == 'Hub' and 'FREE' or 'BUSY'"):
            return True
        time.sleep(0.6)
    return False


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    now = int(time.time())
    C.SAVE.update(BestZone=4, WingTier=4, EquippedWingTier=4, DailyStreak=5, LastDailyClaimUnix=now - 25 * 3600, IslandChestClaims={}, SaveAllCredits=0, Snowflakes=260)
    try:
        C.seed(True)
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(40):
            if "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"):
                break
            time.sleep(1)
        dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
        ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
        client(LISTEN)
        quiet()
        C.aim()
        client("p:SetAttribute('QAOpenScreen', 'Daily') return 1")
        time.sleep(2.5)
        shot("daily")
        at = re.search(r"AT (-?\d+) (-?\d+)", client(FIND % "Day6"))
        C.tap(int(at[1]), int(at[2]))
        say("day 6, clicked: one Save All 3", until("T3Credits", "1", 6), attr("T3Credits"))
        time.sleep(1.2)
        shot("claimed")
        client("p:SetAttribute('QAOpenScreen', '') return 1")
        quiet()
        time.sleep(1)
        said = client("""local d = p.PlayerGui.HUD.Events:FindFirstChild('SaveAll', true) return 'PILL ' .. tostring(d and d.Visible) .. ' ' .. tostring(d and d.Value.Text)""")
        say("the bar of effects shows it", "PILL true All 3" in said, said.strip()[-20:])
        shot("pill")
        for key in ("1h", "6h", "24h"):
            client(f"game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('ClaimChest', {{ Chest = '{key}' }}) return 1")
            time.sleep(1.5)
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('RequestSnapshot', nil) return 1")
        time.sleep(3.2)
        quiet()
        say("the hourly, 6 hour and daily chest give none", attr("T3Credits") == "1", attr("T3Credits"))
        # Boreas comes, his shop sells it
        server("local now = os.time() workspace:SetAttribute('FrostShift', (tonumber(workspace:GetAttribute('FrostShift')) or 0) + 5) return 1")
        client("p:SetAttribute('QAOpenScreen', 'Frost') return 1")
        time.sleep(2.5)
        at = re.search(r"AT (-?\d+) (-?\d+)", client(FIND % "Tab_Rewards"))
        C.tap(int(at[1]), int(at[2]))
        time.sleep(1.5)
        client("""for _, s in p.PlayerGui.Screens:GetDescendants() do if s:IsA('ScrollingFrame') then local c = s:FindFirstChild('SaveAll', true) if c then s.CanvasPosition += Vector2.new(0, c.AbsolutePosition.Y - s.AbsolutePosition.Y - 0.2 * s.AbsoluteSize.Y) end end end return 1""")
        time.sleep(1.2)
        shot("winter_shop")
        client("p:SetAttribute('QAOpenScreen', '') return 1")
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('FrostBuy', { Id = 'SaveAll' }) return 1")
        got = until("T3Credits", "2", 6)
        flakes = attr("T3Flakes")
        say("the winter shop sells one for 250 snowflakes", got and flakes == "10", f"{attr('T3Credits')} of them, {flakes} snowflakes left")
        quiet()
        # a landing
        have = attr("T3Credits")
        server("game:GetService('ServerStorage'):SetAttribute('TestRun', '2001:150:6') return 1")
        said, t0 = "", time.time()
        while "ALL 3" not in said and time.time() - t0 < 40:
            said = client("local t = '' for _, d in p.PlayerGui:GetDescendants() do if d:IsA('TextLabel') and string.find(string.upper(d.Text), 'ALL 3 ARE YOURS', 1, true) then t = d.Text end end return 'SAID ' .. string.upper(t)")
            time.sleep(0.4)
        say("the next landing says that all three are his", "ALL 3" in said, said.strip()[-40:])
        time.sleep(1)
        shot("landing")
        t0 = time.time()
        while attr("T3Saved") == "nil" and time.time() - t0 < 45:
            C.go_on()  # a pet is tapped, then the green button
            time.sleep(1)
        want = str(int(float(have)) - 1) if have != "nil" else "?"
        say("and saves all three, one Save All 3 is used up", attr("T3Saved") == "3" and until("T3Credits", want, 5), f"saved {attr('T3Saved')}, left {attr('T3Credits')}")
        errors = client("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError then table.insert(n, string.sub(m.message, 1, 160)) end end return 'ERRORS ' .. #n .. ' ' .. table.concat(n, ' | ')")
        say("no errors", "ERRORS 0" in errors, errors.strip()[-300:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
    print("SAVE3", "PASS" if not bad else f"FAIL {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
