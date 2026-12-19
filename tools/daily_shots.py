"""Play captures of the Daily window: PC ready, phone ready, then claim day 1 and the hourly chest, PC claimed and phone
claimed. ui_probe + UIValidate + tile and chest-card sizes per shot (Day 24: how far each chest floats out of its card),
console errors at the end, all in <out folder>/report.json. Holds qa/.play_lock; refuses while Studio is in Play.
    python tools/daily_shots.py <out folder>"""
import json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(r"C:\Users\kgsat\Documents\Roblox\Games\Constellation")
sys.path.insert(0, str(ROOT / "tools"))
import studio, ui_sweep  # noqa: E402

OUT = pathlib.Path(sys.argv[1])
LOCK = ROOT / "qa" / ".play_lock"
LP = "local p = game:GetService('Players').LocalPlayer "
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
DEV = {"pc": "hd_1080", "phone": "samsung_galaxy_s25_ultra"}
VALIDATE = LP + """local V = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)
local out = {}
for _, n in { 'Screens', 'RevealUI', 'HUD' } do
  local g = p.PlayerGui:FindFirstChild(n)
  if g then local bad = V(g) table.insert(out, n .. ' ' .. #bad .. (bad[1] and (' first: ' .. bad[1]) or '')) end
end
return 'VALIDATE ' .. table.concat(out, ' | ')"""
DIMS = LP + """local scr = p.PlayerGui:FindFirstChild('Screens')
local sky = scr and scr:FindFirstChild('Sky', true)
local out = {}
if sky then
  local body = sky.Parent
  table.insert(out, 'body ' .. tostring(body.AbsoluteSize) .. ' sky ' .. tostring(sky.AbsoluteSize))
  local function texts(c, tag)
    for _, l in c:GetDescendants() do
      if l:IsA('TextLabel') and l.Text ~= '' and l.Name ~= 'Fill' and l.Visible then
        table.insert(out, tag .. '.' .. l.Name .. ' ' .. l.Text .. ' h=' .. math.floor(l.AbsoluteSize.Y) .. ' tb=' .. math.floor(l.TextBounds.Y))
      end
    end
  end
  for _, n in { 'Day1', 'Day2', 'Day7' } do
    local c = sky:FindFirstChild(n)
    if c then table.insert(out, n .. ' ' .. tostring(c.AbsoluteSize)) texts(c, n) end
  end
  for _, n in { 'Streak', 'Clock', 'Chest1h', 'Chest6h', 'Chest24h' } do
    local c = body:FindFirstChild(n)
    if c then table.insert(out, n .. ' ' .. tostring(c.AbsoluteSize)) texts(c, n) end
    local icon = c and c:FindFirstChild('Icon')
    if icon then -- px the chest rises over its card's top, and the gap to the sky above it
      table.insert(out, n .. '.Icon ' .. tostring(icon.AbsoluteSize) .. ' over=' .. math.floor(c.AbsolutePosition.Y - icon.AbsolutePosition.Y)
        .. ' gap=' .. math.floor(c.AbsolutePosition.Y - sky.AbsolutePosition.Y - sky.AbsoluteSize.Y))
    end
  end
end
return 'DIMS ' .. table.concat(out, ' | ')"""


def attr(name, value):
    v = f"'{value}'" if isinstance(value, str) else str(value)
    studio.run(LP + f"p:SetAttribute('{name}', {v}) return 1", "Client")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def probe():
    pr = studio.run(ui_sweep.PROBE, "Client")
    full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-300:]}
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast", "smallText", "overlaps")}}


def open_daily(wait=2.8):
    attr("QAOpenScreen", "")
    time.sleep(0.5)
    attr("QAOpenScreen", "Daily")
    time.sleep(wait)


def device(label):
    ui_sweep.set_device(DEV[label], 0, 0, "Client")
    time.sleep(1.5)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    for _ in range(30):
        try:
            LOCK.mkdir()
            break
        except FileExistsError:
            print("lock held, waiting", flush=True)
            time.sleep(20)
    else:
        sys.exit("qa/.play_lock stayed held")
    rep = {}
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        for _ in range(60):  # a new save flies the intro and its first rescue first
            if studio.run(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        for label in ("pc", "phone"):
            device(label)
            open_daily()
            shot(f"{label}_ready")
            rep[f"{label} ready"] = probe()
            rep[f"{label} ready dims"] = studio.run(DIMS, "Client").strip().splitlines()[-1]
            print(label, "ready", json.dumps(rep[f"{label} ready"]["counts"]), flush=True)
        device("pc")
        open_daily()
        studio.run("local R = require(game:GetService('ReplicatedStorage').Shared.Remotes) R.Get('HubAction'):FireServer('ClaimDaily') return 1", "Client")
        time.sleep(0.35)
        shot("pc_claim_moment")
        time.sleep(1.2)
        studio.run("local R = require(game:GetService('ReplicatedStorage').Shared.Remotes) R.Get('HubAction'):FireServer('ClaimChest', { Chest = '1h' }) return 1", "Client")
        time.sleep(2.2)
        shot("pc_claimed")
        rep["pc claimed"] = probe()
        print("pc claimed", json.dumps(rep["pc claimed"]["counts"]), flush=True)
        device("phone")
        open_daily()
        shot("phone_claimed")
        rep["phone claimed"] = probe()
        rep["phone claimed dims"] = studio.run(DIMS, "Client").strip().splitlines()[-1]
        print("phone claimed", json.dumps(rep["phone claimed"]["counts"]), flush=True)
        rep["validate"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
        print(rep["validate"], flush=True)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:15], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
