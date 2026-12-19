"""Day 25 Play captures of the reworked reward screens (qa/canvas/11-rewards v4): Daily ready and claimed on PC and
phone, the playtime Gifts on PC and phone with the clock moved to 16.5 min and gifts 1-2 opened, then gift 3 (a pet)
opened, with the server's proof that the pet is owned: PetCount before and after, the pet the claim answered with,
and the OwnedPets the server pushed to the client's profile after it. ui_probe + UIValidate per shot, console errors
at the end, all in <out folder>/report.json. Holds qa/.play_lock (daily_shots.py's helpers, same folder); refuses
while Studio is in Play.
    python tools/rewards_shots.py <out folder> [--ship]  (the Play session; --ship syncs the reward scripts first)
    python tools/rewards_shots.py <out folder> canvas    (the review cards from its captures)"""
import json, os, subprocess, sys, tempfile, time

import daily_shots as D  # reads the same <out folder> from argv
from daily_shots import LP, ROOT, studio


def live(argv, timeout):
    """One studio_live call with a time limit: with several workers polling Studio, a call has gone unanswered for
    minutes (sky_tree_shots.py saw it too). One that runs out is asked again, three times in all."""
    out = "timeout"
    for _ in range(3):
        try:
            r = subprocess.run([sys.executable, str(studio.LIVE), *argv], capture_output=True, text=True, encoding="utf-8", timeout=timeout)
            out = ((r.stdout or "") + (r.stderr or "")).strip()
            if "StudioMCP closed" not in out:
                return out
        except subprocess.TimeoutExpired:
            print("  Studio gave no answer in", timeout, "s, asking again:", argv[0], flush=True)
        time.sleep(3)
    return out


def run(code, dm="Edit"):
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as t:
        t.write(code)
    try:
        return live(["execute_luau", "--file", t.name, "code", json.dumps({"datamodel_type": dm})], 60)
    finally:
        os.unlink(t.name)


def shot(name):
    os.environ["STUDIO_SHOT"] = str(D.OUT / f"{name}.png")
    live(["screen_capture", json.dumps({"capture_id": name, "datamodel_type": "Client"})], 45)


studio.run, D.shot = run, shot  # daily_shots' probe, attr and device, and ui_sweep, go through these

SHIP = ["DailyScreen", "PlaytimeScreen", "EventsConfig", "HubServer", "Cinematics", "HUDController", "Scenes"]  # --ship syncs these first
FIRE = "local R = require(game:GetService('ReplicatedStorage').Shared.Remotes) R.Get('HubAction'):FireServer(%s) return 1"
# the server's own record: PetCount and the profile's OwnedPets (uid=species)
PETS = """local pm = require(game:GetService('ServerScriptService').Core.ProfileManager)
local p = game:GetService('Players'):GetPlayers()[1]
local d = p and pm.GetData(p)
local list = {}
if d and type(d.OwnedPets) == 'table' then
  for uid, pet in d.OwnedPets do table.insert(list, tostring(uid) .. '=' .. tostring(pet.SpeciesId)) end
end
table.sort(list)
return 'PETS count=' .. tostring(p and p:GetAttribute('PetCount')) .. ' data=' .. tostring(d ~= nil) .. ' owned=' .. #list .. ' ' .. table.concat(list, ',')"""
# the claim's answer, kept on an attribute by a listener set up before the claim
HOOK = LP + """local H = game:GetService('HttpService')
local R = require(game:GetService('ReplicatedStorage').Shared.Remotes)
p:SetAttribute('QAGiftResult', '')
local c c = R.Get('HubActionResult').OnClientEvent:Connect(function(a, ok, info)
  if a == 'ClaimPlaytime' then
    c:Disconnect()
    p:SetAttribute('QAGiftResult', H:JSONEncode({ ok = ok, info = info }))
  end
end)
p:SetAttribute('QAOwnedPets', '')
local s s = R.Get('ProfileSnapshot').OnClientEvent:Connect(function(snap)
  if type(snap) == 'table' and type(snap.OwnedPets) == 'table' then
    s:Disconnect()
    local list = {}
    for uid, pet in snap.OwnedPets do table.insert(list, tostring(uid) .. '=' .. tostring(type(pet) == 'table' and pet.SpeciesId)) end
    table.sort(list)
    p:SetAttribute('QAOwnedPets', table.concat(list, ','))
  end
end)
return 1"""
# where the day stops sit (centre x,y and size in px): the climb
DAYS = LP + """local sky = p.PlayerGui.Screens:FindFirstChild('Sky', true)
local out = {}
for i = 1, 7 do
  local c = sky and sky:FindFirstChild('Day' .. i)
  if c then table.insert(out, i .. '@' .. math.floor(c.AbsolutePosition.X + c.AbsoluteSize.X / 2) .. ',' .. math.floor(c.AbsolutePosition.Y + c.AbsoluteSize.Y / 2) .. ' ' .. math.floor(c.AbsoluteSize.X) .. 'x' .. math.floor(c.AbsoluteSize.Y)) end
end
return 'DAYS ' .. table.concat(out, ' | ')"""
# the gift cards: size, how far each pet rises over its card, whether it reaches another card or the bar, text heights
GIFTS = LP + """local scr = p.PlayerGui.Screens
local g1 = scr:FindFirstChild('Gift1', true)
local out = {}
if g1 then
  local body = g1.Parent
  local cards = {}
  for i = 1, 12 do cards[i] = body:FindFirstChild('Gift' .. i) end
  local bar = body:FindFirstChild('Bar')
  local function hits(a, b)
    return a.AbsolutePosition.X < b.AbsolutePosition.X + b.AbsoluteSize.X and b.AbsolutePosition.X < a.AbsolutePosition.X + a.AbsoluteSize.X
      and a.AbsolutePosition.Y < b.AbsolutePosition.Y + b.AbsoluteSize.Y and b.AbsolutePosition.Y < a.AbsolutePosition.Y + a.AbsoluteSize.Y
  end
  table.insert(out, 'card ' .. tostring(g1.AbsoluteSize))
  for i, c in cards do
    local pet = c:FindFirstChild('Pet')
    local view = pet and pet:FindFirstChild('View')
    if view then
      local over = {}
      for j, o in cards do if j ~= i and hits(view, o) then table.insert(over, 'Gift' .. j) end end
      if bar and hits(view, bar) then table.insert(over, 'Bar') end
      table.insert(out, 'Gift' .. i .. '.pet ' .. math.floor(view.AbsoluteSize.X) .. 'x' .. math.floor(view.AbsoluteSize.Y) .. ' rises=' .. math.floor(c.AbsolutePosition.Y - view.AbsolutePosition.Y)
        .. ' model=' .. tostring(view:FindFirstChildOfClass('Model') ~= nil) .. ' ink=' .. tostring(pet:FindFirstChild('ViewInk') ~= nil) .. ' over=' .. (if #over > 0 then table.concat(over, ',') else 'none'))
    end
  end
  for _, i in { 1, 3, 7, 12 } do
    for _, l in cards[i]:GetDescendants() do
      if l:IsA('TextLabel') and l.Text ~= '' and l.Name ~= 'Fill' and l.Visible then
        local v, a = true, l.Parent
        while a and a ~= cards[i] do if a:IsA('GuiObject') and not a.Visible then v = false end a = a.Parent end
        if v then table.insert(out, 'Gift' .. i .. '.' .. l.Name .. ' ' .. l.Text .. ' h=' .. math.floor(l.AbsoluteSize.Y) .. ' tb=' .. math.floor(l.TextBounds.Y)) end
      end
    end
  end
end
return 'GIFTS ' .. table.concat(out, ' | ')"""


def last(code, dm="Client"):
    return studio.run(code, dm).strip().splitlines()[-1]


def screen(name, wait=2.8):
    D.attr("QAOpenScreen", "")
    time.sleep(0.5)
    D.attr("QAOpenScreen", name)
    time.sleep(wait)


def take(rep, key, extra=None):
    D.shot(key)
    rep[key] = D.probe()
    if extra:
        rep[key + " dims"] = [last(x) for x in extra]
    print(key, json.dumps(rep[key]["counts"]), flush=True)


def main():
    D.OUT.mkdir(parents=True, exist_ok=True)
    for _ in range(60):
        try:
            D.LOCK.mkdir()
        except FileExistsError:
            print("lock held, waiting", flush=True)
            time.sleep(15)
            continue
        if not studio.playing():
            break
        D.LOCK.rmdir()  # the owner may be playtesting: give the lock back and wait
        print("Studio is in Play, waiting", flush=True)
        time.sleep(15)
    else:
        sys.exit("qa/.play_lock stayed held (or Studio stayed in Play) for 15 minutes")
    rep = {}
    try:
        if "--ship" in sys.argv:  # sync the reward scripts while holding the lock, so no other worker's Play comes between
            out = subprocess.run([sys.executable, str(ROOT / "tools" / "ship.py"), *SHIP, "--no-smoke"], capture_output=True, text=True, encoding="utf-8")
            print((out.stdout or "")[-400:], (out.stderr or "")[-400:], flush=True)
            if "all ok" not in (out.stdout or ""):
                sys.exit("ship.py did not pass")
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(30):
            if last(LP + "return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
                break
            time.sleep(2)
        for _ in range(60):  # a new save flies the intro and its first rescue first
            if last(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)").endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        # Daily: ready on both, then day 1 claimed on both
        for label in ("pc", "phone"):
            D.device(label)
            screen("Daily")
            take(rep, f"daily_{label}_ready", [D.DIMS, DAYS])
        D.device("pc")
        screen("Daily")
        studio.run(FIRE % "'ClaimDaily'", "Client")
        time.sleep(0.3)
        D.shot("daily_pc_claim_moment")
        time.sleep(2.5)
        take(rep, "daily_pc_claimed")
        D.device("phone")
        screen("Daily")
        take(rep, "daily_phone_claimed")
        # Gifts at 16.5 min: 1-6 ready, 7 next; open 1 (cash) and 2 (2x luck)
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestSessionSeconds', 990) return 1", "Server")
        time.sleep(1)
        for i in (1, 2):
            studio.run(FIRE % f"'ClaimPlaytime', {{ Index = {i} }}", "Client")
            time.sleep(0.8)
        for label in ("pc", "phone"):
            D.device(label)
            screen("Gifts")
            take(rep, f"gifts_{label}", [GIFTS])
        # gift 3 is a pet: open it and read the server's record before and after
        D.device("pc")
        screen("Gifts")
        rep["pets before"] = last(PETS, "Server")
        studio.run(HOOK, "Client")
        studio.run(FIRE % "'ClaimPlaytime', { Index = 3 }", "Client")
        time.sleep(0.45)
        D.shot("gift_pet_claim_moment")
        time.sleep(1.2)
        D.shot("gift_pet_claim_reveal")
        time.sleep(5)
        rep["pets after"] = last(PETS, "Server")
        rep["claim answer"] = last(LP + "return 'ANSWER ' .. tostring(p:GetAttribute('QAGiftResult'))")
        rep["profile pushed"] = last(LP + "return 'OWNED ' .. tostring(p:GetAttribute('QAOwnedPets'))")
        print(rep["pets before"], rep["pets after"], rep["claim answer"][:400], rep["profile pushed"], sep="\n", flush=True)
        screen("Gifts")
        take(rep, "gift_pet_claimed", [GIFTS])
        rep["validate"] = last(D.VALIDATE)
        print(rep["validate"], flush=True)
        con = live(["get_console_output", "{}"], 60)
        errs = [x for x in con.splitlines() if D.ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:15], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        D.LOCK.rmdir()
        (D.OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def canvas():
    """The v4 review cards in qa/canvas/11-rewards: each capture as a jpg with its json, the pet gift's claim (the
    moment, the reveal and the opened card), and our gifts next to TSR-02."""
    from PIL import Image
    cv = ROOT / "qa" / "canvas" / "11-rewards"

    def card(im, name, title):
        im.convert("RGB").save(cv / f"{name}.jpg", quality=88, optimize=True)
        (cv / f"{name}.json").write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/11-rewards/{name}.jpg", "title": title}), encoding="utf-8")

    def png(n):
        return Image.open(D.OUT / f"{n}.png")

    def row(ims, h):
        ims = [i.convert("RGB").resize((round(i.width * h / i.height), h)) for i in ims]
        out = Image.new("RGB", (sum(i.width for i in ims) + 8 * (len(ims) - 1), h), (20, 20, 28))
        x = 0
        for i in ims:
            out.paste(i, (x, 0))
            x += i.width + 8
        return out

    card(png("daily_pc_ready"), "v4-daily-pc", "v4 \u00b7 Daily on PC: the streak climbs a winding trail, today lifted and pulsing, day 7's robin popping out of its card")
    card(png("daily_pc_claimed"), "v4-daily-claimed-pc", "v4 \u00b7 Daily on PC after claiming day 1: the stamp, the gold rope, day 2's countdown")
    card(row([png("daily_phone_ready"), png("daily_phone_claimed")], 720), "v4-daily-phone", "v4 \u00b7 Daily on a phone: ready (left) and day 1 claimed (right)")
    card(png("gifts_pc"), "v4-gifts-pc", "v4 \u00b7 Playtime gifts on PC at 16.5 min: real turning pets on gifts 3, 6, 9 and the hero 12, 2x boosts, bigger cash")
    card(png("gifts_phone"), "v4-gifts-phone", "v4 \u00b7 Playtime gifts on a phone at 16.5 min")
    card(row([png("gift_pet_claim_moment"), png("gift_pet_claimed")], 720), "v4-gift-pet-claimed",
         "v4 \u00b7 Gift 3 opened in Play: its Wind Bunny lands beside the player (left) and the card shows OPENED (right); the server's record is in report.json")
    tsr = Image.open(ROOT / "References" / "H_Lobby_UI_Lock" / "TSR-02_Shop_Featured_Layout.png")
    card(row([png("gifts_pc"), tsr], 720), "v4-gifts-vs-tsr02", "v4 \u00b7 our playtime gifts (left) next to TSR-02's shop (right): pets standing on the card art, outlined, breaking out over the card edge")
    print("canvas cards in", cv)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "canvas":
        canvas()
    else:
        main()
