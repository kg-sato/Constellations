"""The player's own effects in the top pill of the running game (owner, 2027-01-01: "Make it so that clicking on a effect pauses it, only works for non event consumables"):
what runs at the join stands in it, real clicks pause and go on with each of the four that he owns, the server stops counting a paused one, a click on
Daily Luck does nothing, and Save All 3 leaves the bar before his eyes after the landing that used it. Starts and stops Play itself, about two minutes.
    python tools/studio_lock.py <name> -- python tools/effects_test.py [pc_16x9 | phone_20x9 | phone_16x9] [noland]      pictures: qa/effects/"""
import json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = next((a for a in sys.argv[1:] if a != "noland"), "pc_16x9")
LAND = "noland" not in sys.argv
sys.argv = [sys.argv[0], "qa/effects"]  # egg_test and cine_clip read their folder from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402
from save3_test import LISTEN, attr, quiet, say, shot, until  # noqa: E402
import save3_test as S  # noqa: E402

S.OUT, S.WHERE = ROOT / "qa" / "effects", WHERE
TOLD = LISTEN.replace("if type(s) == 'table' and s.Snowflakes", "if type(s) == 'table' and s.PausedBoosts then p:SetAttribute('T3Paused', game:GetService('HttpService'):JSONEncode(s.PausedBoosts)) end if type(s) == 'table' and s.Snowflakes")
CELL = """local h = p.PlayerGui.HUD local c = h.Events:FindFirstChild('%s', true) or h.RestOfEffects:FindFirstChild('%s')
return c and c.Visible and string.format('AT %%d %%d %%s', c.AbsolutePosition.X + c.AbsoluteSize.X / 2, c.AbsolutePosition.Y + c.AbsoluteSize.Y * 0.5, string.gsub(c.When.Text, '%%s', '_') .. (c:FindFirstChild('Pause', true).Visible and '_PAUSED' or '')) or 'none'"""


MORE = """local h = p.PlayerGui.HUD local m = h.Events:FindFirstChild('More', true)
return m and m.Visible and not h.RestOfEffects.Visible and string.format('AT %d %d %s', m.AbsolutePosition.X + m.AbsoluteSize.X / 2, m.AbsolutePosition.Y + m.AbsoluteSize.Y / 2, m.Count.Text) or 'none'"""


def cell(name):
    said = client(CELL % (name, name)).split()
    more = client(MORE).split() if said[-1] == "none" else ["none"]
    if more[-1] != "none":  # a phone: it waits behind the "+2"
        C.tap(int(more[-3]), int(more[-2]))
        time.sleep(0.5)
        said = client(CELL % (name, name)).split()
    return said[-1] if said[-1] == "none" else (int(said[-3]), int(said[-2]), said[-1])


def click(name):
    x, y, _ = cell(name)
    C.tap(x, y)


def away():
    """the pointer on the grass: over an effect the pause sign shows what a click does"""
    w, h = map(float, client("local v = workspace.CurrentCamera.ViewportSize return v.X .. ' ' .. v.Y").split()[-2:])
    C.tap(w * 0.5, h * 0.5)


def paused():
    return json.loads(attr("T3Paused").replace("nil", "{}") or "{}") or {}


def main():
    S.OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    now = int(time.time())
    boosts = ("PotionLuckExpiresUnix", "TrainBoostExpiresUnix", "MoneyBoostExpiresUnix")
    C.SAVE.update(BestZone=4, WingTier=4, EquippedWingTier=4, DailyStreak=5, LastDailyClaimUnix=now - 3600, SaveAllCredits=1, DailyLuckExpiresUnix=now + 1500, DailyLuckAdd=0.2,
                  **{k: now + 900 for k in boosts})
    try:
        C.seed(True)
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(40):
            if "|true|Hub|nil|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen')) .. '|'"):
                break
            time.sleep(1)
        dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
        ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
        client(TOLD)
        quiet()
        C.aim()
        here = {n: cell(n) for n in ("SaveAll", "Luck", "Training", "Money", "Daily")}
        say("they stand in the pill at the join", "none" not in here.values(), str(here))
        row = {v[1] for v in here.values() if v != "none"}
        say("in one row", len(row) == 1 or "phone" in WHERE, str(row))
        time.sleep(1)
        shot("running")
        luck = float(attr("EffectiveLuck"))
        for name, key in (("SaveAll", "SaveAllCredits"), ("Luck", "PotionLuckExpiresUnix"), ("Training", "TrainBoostExpiresUnix"), ("Money", "MoneyBoostExpiresUnix")):
            click(name)
            time.sleep(0.6)
            if name == "Luck":
                shot("paused_tip")
            time.sleep(0.4)
            say(f"{name}: a click pauses it", key in paused() and "PAUSED" in str(cell(name)), f"{paused()} {cell(name)}")
        say("paused luck does not count", float(attr("EffectiveLuck")) < luck, f"{luck} -> {attr('EffectiveLuck')}")
        before = cell("Luck")[2]
        away()
        time.sleep(3)
        say("its time stands still", cell("Luck")[2] == before, before)
        shot("paused")
        click("Daily")
        time.sleep(0.8)
        say("Daily Luck cannot be paused", len(paused()) == 4 and "PAUSED" not in str(cell("Daily")), str(cell("Daily")))
        for name in ("SaveAll", "Luck", "Training", "Money"):
            click(name)
            time.sleep(0.9)
        away()
        time.sleep(0.4)
        say("a second click lets each run on", paused() == {} and "PAUSED" not in "".join(str(cell(n)) for n in here), str(paused()))
        say("and the luck counts again", float(attr("EffectiveLuck")) == luck, attr("EffectiveLuck"))
        if LAND:
            server("game:GetService('ServerStorage'):SetAttribute('TestRun', '2001:150:6') return 1")
            t0 = time.time()
            while attr("T3Saved") == "nil" and time.time() - t0 < 80:
                time.sleep(0.6)
            say("the landing saves all three and uses it", attr("T3Saved") == "3" and until("T3Credits", "0", 5), f"saved {attr('T3Saved')}, left {attr('T3Credits')}")
            # in the hub again: it is still there for a moment, then it goes
            client("""task.spawn(function() local hud, c = p.PlayerGui.HUD, nil local seen = 0
while not (hud.Enabled and p:GetAttribute('ActiveState') == 'Hub' and hud.Events.Visible) do task.wait() end
local t0 = os.clock() c = hud.Events:FindFirstChild('SaveAll', true)
while c.Visible and os.clock() - t0 < 20 do task.wait() end
p:SetAttribute('T3Left', string.format('%.1f', os.clock() - t0)) end) return 1""")
            t0, n = time.time(), 0
            while attr("T3Left") == "nil" and time.time() - t0 < 60:
                if "true" in client("return tostring(p.PlayerGui.HUD.Enabled and p:GetAttribute('ActiveState') == 'Hub')") and n < 6:
                    shot(f"leaves_{n}")
                    n += 1
            left = attr("T3Left")
            say("it stands in the bar when he is back, then leaves it", left != "nil" and 0.3 < float(left) < 15, left + " s, a new section's card before it")
            time.sleep(1)
            shot("after")
        errors = client("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError then table.insert(n, string.sub(m.message, 1, 160)) end end return 'ERRORS ' .. #n .. ' ' .. table.concat(n, ' | ')")
        say("no errors", "ERRORS 0" in errors, errors.strip()[-500:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
    print("EFFECTS", "PASS" if not S.bad else f"FAIL {S.bad}")
    return 1 if S.bad else 0


if __name__ == "__main__":
    sys.exit(main())
