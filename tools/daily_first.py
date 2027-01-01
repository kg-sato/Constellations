"""A returning player joins on a new day (26 hours after the last visit: day 2 of the calendar is ready, money waits from the time away): what
opens, and in which order (HUDController.Start, `today`). Starts and stops Play:
    python tools/studio_lock.py <you> -- python tools/daily_first.py [first] [phone]
Prints every change of the loading screen, the running film, the open window and the offer card with its second, says whether the calendar's
film came before all else, and leaves the clip qa/lab/daily_first.mp4. first = a very first visit instead (owner, 2027-01-01: "day 1 reward should be
given instantly"): the calendar opens by itself when he is back from his first flight, and one real click on day 1 claims it; pictures in qa/daily_first/."""
import json, os, pathlib, re, shutil, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
FIRST, PHONE = "first" in sys.argv, "phone" in sys.argv
sys.argv = [sys.argv[0], "qa/daily_first"]
import review_play, studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402

src, ns = (ROOT / "tools" / "offline_shots.py").read_text(encoding="utf-8"), {}
exec(src[src.index("LEVELS, FUND"):src.index("# a script put into")], ns)  # its save: pets in the pen, so that the time away pays
AGO = int(time.time()) - 26 * 3600
SAVE = {**ns["SAVE"], "LastLogoutUnix": AGO, "LastDailyClaimUnix": AGO, "DailyStreak": 1}
LOG = """local p = game:GetService('Players').LocalPlayer
if p:GetAttribute('QAOrder') then return 'logging' end
p:SetAttribute('QAOrder', '')
task.spawn(function()
  local last, out, t0 = '', {}, os.clock()
  while os.clock() - t0 < 150 do
    local g = p.PlayerGui
    local name, scr, offer = 'none', g:FindFirstChild('Screens'), g:FindFirstChild('OfferCard', true)
    if scr and p:GetAttribute('UIModalOpen') == true then
      name = '?'
      for _, d in scr:GetDescendants() do if d:IsA('TextLabel') then local t = string.upper(d.Text) if t == 'DAILY REWARDS' or t == 'WELCOME BACK!' then name = t break end end end
    end
    local s = string.format('loading %s, cine %s, film %s, window %s, offer %s', tostring(g:FindFirstChild('LoadingScreen') ~= nil), tostring(p:GetAttribute('CineState')), tostring(p:GetAttribute('FilmName')), name, tostring(offer ~= nil and offer.Visible))
    if s ~= last then last = s table.insert(out, string.format('%.1f s: %s', os.clock() - t0, s)) p:SetAttribute('QAOrder', table.concat(out, ' | ')) end
    task.wait(0.1)
  end
end)
return 'logging'"""
if studio.playing():
    raise SystemExit("Studio is in Play: someone may be playtesting. Try again later.")
ui_sweep.set_device(*[d for d in ui_sweep.DEVICES if d[0] == "pc_16x9"][0][1:], "Edit")


def claim_first():
    """the first visit: on through the landing's pictures with clicks, then day 1 with one"""
    out, t0 = ROOT / "qa" / "daily_first", time.time()
    out.mkdir(parents=True, exist_ok=True)
    lp = "local p = game:GetService('Players').LocalPlayer "

    def shot(name):
        os.environ["STUDIO_SHOT"] = str(out / f"{'phone' if PHONE else 'pc'}_{name}.png")
        studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})
    aimed = False
    while time.time() - t0 < 150:
        st = C.last(lp + "return 'IS ' .. tostring(p:GetAttribute('ActiveState')) .. ' ' .. tostring(p:GetAttribute('UIModalOpen')) .. ' ' .. tostring(p:GetAttribute('FilmName'))")
        if "IS Revealing" in st or "IS Landing" in st:
            if not aimed:
                C.aim()
                aimed = True
            C.go_on()
        elif "IS Hub true" in st:
            break
        time.sleep(0.5)
    time.sleep(1)
    shot("opened")
    at = re.search(r"AT (\d+) (\d+)", C.last(lp + "local d = p.PlayerGui.Screens:FindFirstChild('Day1', true) local h = d and d:FindFirstChild('Hit', true) return h and string.format('AT %d %d', h.AbsolutePosition.X + h.AbsoluteSize.X / 2, h.AbsolutePosition.Y + h.AbsoluteSize.Y / 2) or 'none'"))
    had = C.last(lp + "return 'HAS ' .. tostring(p:GetAttribute('Stardust'))")
    if at:
        C.tap(int(at[1]), int(at[2]))
    time.sleep(1.2)
    shot("claimed")
    time.sleep(3)
    shot("after")
    got = C.last(lp + "local s = p.PlayerGui.Screens:FindFirstChild('Day1', true) return 'HAS ' .. tostring(p:GetAttribute('Stardust')) .. ' training boost ' .. tostring(p.PlayerGui.HUD.Events:FindFirstChild('Training', true).Value.Text)")
    return bool(at), had, got
studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {'nil' if FIRST else studio.lstr(json.dumps(SAVE))}) workspace:SetAttribute('QADaily', true) return 1", "Edit")
rows, films = [], False
try:
    print(studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
    for _ in range(60):
        if "logging" in studio.run(LOG, "Client"):
            break
        time.sleep(1)
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    films, t0, closed = True, time.time(), False
    if FIRST:
        if PHONE:
            ui_sweep.set_device(*[d for d in ui_sweep.DEVICES if d[0] == "phone_20x9"][0][1:], "Client")
        claimed = claim_first()
        print(claimed, flush=True)
        rows = studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('QAOrder'))", "Client").strip().split(" | ")
    while not FIRST and time.time() - t0 < 80:
        rows = studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('QAOrder'))", "Client").strip().split(" | ")
        if not closed and "window DAILY" in rows[-1]:
            time.sleep(3)
            closed = True
            studio.run("game:GetService('Players').LocalPlayer:SetAttribute('QAOpenScreen', '') return 1", "Client")  # he closes it
        if closed and any("window WELCOME" in r for r in rows):
            time.sleep(2)
            break
        time.sleep(0.5)
finally:
    if films:
        m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if m:
            shutil.copyfile(m[1].replace("\\\\", "\\"), ROOT / "qa" / "lab" / f"daily_first{'_visit' if FIRST else ''}.mp4")
    print(studio.call("start_stop_play", {"is_start": False})[-20:])
    time.sleep(2)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) workspace:SetAttribute('QADaily', nil) return 1", "Edit")
print("\n".join(rows))
opened = [r for r in rows if re.search(r"cine [A-Z]|film (?!nil)|window (?!none)|offer true", r)]
present = [r for r in rows if re.search(r"cine (Unbox|Pop|Grand)", r)]
money = lambda t: float(re.search(r"HAS ([\d.e+]+)", t)[1])
good = claimed[0] and money(claimed[2]) >= money(claimed[1]) + 100 if FIRST else bool(opened) and opened[0] in present and any("window WELCOME" in r for r in rows)
print("OK" if good else "WRONG", "| the first thing that opened:", opened[0] if opened else "nothing")
