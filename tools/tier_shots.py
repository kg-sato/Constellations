"""One worker at a time (starts and stops Play): the pet-tier worlds on a test panel (tools/gates/tier_panel.luau) and
the pet-tier auras on a stage (tools/gates/aura_stage.luau).
    python tools/tier_shots.py <tag> [sheet] [cards] [load] [still] [aura] [fly] [pens] [moments] [real] [flight] [beside] [phone] [film] [only=<regex>] [run=<file.luau>:<seconds> ...] [probe=<file.luau>]     default: sheet load
aura = a pet of every rarity walking, resting and hopping, seen from 40 studs in four groups, with every flourish; fly = in the air;
pens = the auras on 80 real pets in the eight pens and what they cost, moments = the bonus places (tools/gates/pens_stage.luau);
real = the wired game itself: the Pets window and the Index with real clicks on their tiles, and three flights with a pet; flight = a flight with a pet of every rarity; beside = a pet of every rarity at the player's side in the hub, from his own camera: he stands, runs, stands;
sheet = the 13 tiles, cards = stat cards at their real size, load = 40 moving tiles and what a frame costs, still = the sheet under Reduced Motion, twice, and how much changed between, phone = the
same on a 20:9 phone, film = also an MP4 of each, only = take just the pictures and films whose whole name fits, run = that Luau in the playing client, then a picture named after it, probe = that Luau at the start of each flight's film; what it puts into the player's attribute QAProbe is printed. Writes qa/tiers/<tag>_*.png, .mp4 and <tag>.json (costs, errors)."""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_play, studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "tiers"
LOCK = ROOT / "qa" / ".play_lock"
PANEL = (ROOT / "tools" / "gates" / "tier_panel.luau").read_text(encoding="utf-8")
PENS = (ROOT / "tools" / "gates" / "pens_stage.luau").read_text(encoding="utf-8")
STAGE = (ROOT / "tools" / "gates" / "aura_stage.luau").read_text(encoding="utf-8")
LP = "local p = game:GetService('Players').LocalPlayer "
CARDS = ["Common,Uncommon,Rare,Epic", "Legendary,Mythic,Sacred,Divine", "Celestial,Eternal,Cosmic,Supreme,Secret"]
FRAMES = LP + """local RS = game:GetService('RunService') local n, t0, worst, last = 0, os.clock(), 0, os.clock()
while os.clock() - t0 < 4 do RS.RenderStepped:Wait() local now = os.clock() worst = math.max(worst, now - last) last = now n += 1 end
return string.format('FRAMES fps=%.1f worst=%.1fms tierUs=%s scenes=%s tileHz=%s', n / (os.clock() - t0), worst * 1000, tostring(p:GetAttribute('QATierCostUs')), tostring(p:GetAttribute('QATierScenes')), tostring(p:GetAttribute('QATierHz')))"""
VALID = LP + """local bad = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)(p.PlayerGui.QATiers)
return 'VALID problems=' .. #bad .. ' ' .. table.concat(bad, ' | ', 1, math.min(#bad, 4))"""
TAG = sys.argv[1] if len(sys.argv) > 1 else "run"
want = {a for a in sys.argv[2:] if not a.startswith("only=")} or {"sheet", "load"}
ONLY = next((a[5:] for a in sys.argv[2:] if a.startswith("only=")), ".*")
rep = {"tag": TAG}


def cli(code):
    return (studio.run(code, "Client").strip().splitlines() or [""])[-1]


def shot(name):
    if not re.fullmatch(ONLY, name):
        return
    os.environ["STUDIO_SHOT"] = str(OUT / f"{TAG}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def film(name, secs, act=None):
    """act = what starts the thing to film, once the camera runs"""
    if not re.fullmatch(ONLY, name):
        return
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    if act:
        act()
    time.sleep(secs)
    m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
    if m:
        shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"{TAG}_{name}.mp4")
    print("film", name, bool(m), flush=True)


def panel(mode, name, secs=8):
    print(cli(PANEL.replace("%MODE%", mode)), flush=True)
    time.sleep(5)  # the pictures load and the scenes are built a few a frame
    shot(name)
    if "film" in want and "phone" not in name:
        film(name, secs)
    rep[name] = cli(FRAMES) + " " + cli(VALID)
    print(name, rep[name], flush=True)


def hud(on):
    """the films of the stage and the pens show the world without the HUD"""
    cli(LP + """for _, g in p.PlayerGui:GetChildren() do
	if g:IsA('ScreenGui') and g.Name ~= 'QATiers' then
		if %s then g.Enabled = g:GetAttribute('QAWas') ~= false else g:SetAttribute('QAWas', g.Enabled) g.Enabled = false end
	end
end return 1""" % str(on).lower())


def stage(mode, secs=0.0):
    out = cli(STAGE.replace("%MODE%", mode))
    print(out, flush=True)
    time.sleep(secs)
    return out


def auras():
    rep["aura_build"] = stage("build", 5)
    hud(False)
    if "aura" in want:
        stage("cam:0", 1)
        shot("aura0")
        rep["aura_all"] = cli(FRAMES) + " " + stage("cam:0")
        print(rep["aura_all"], flush=True)
        for g in "1234":
            stage("cam:" + g, 6)  # by then each has walked a while
            shot(f"aura{g}a")
            if "film" in want:
                film(f"aura{g}", 13, lambda: stage("show"))
            else:
                stage("show")
                for k in "bcd":
                    time.sleep(0.5)
                    shot(f"aura{g}{k}")
    if "fly" in want:
        for g in "1234":
            stage("fly:" + g, 2)
            if "film" in want:
                film(f"fly{g}", 8)
            shot(f"fly{g}")
    hud(True)
    stage("off")


# attributes only, no game data: every tier in pens 2 to 4 of the player's side, then the list over and over
FILL = """
local P = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
local lp = game:GetService('Players'):GetPlayers()[1]
local mine = lp:GetAttribute('AssignedPlotIndex') or 1
local SETS = { { 'SkyChick:Common', 'WindBunny:Uncommon', 'CloudPuppy:Rare', 'MechaDog:Epic', 'CosmicLion:Legendary', 'LaserPanther:Mythic' },
	{ 'PolarisBear:Sacred', 'CapricornSeagoat:Divine', 'AriesRam:Celestial', 'ZeusEagle:Divine' }, { 'SpiralNautilus:Eternal', 'HopliteBoar:Sacred', 'CosmicLion:Legendary' },
	{ 'NebulaDragon:Cosmic', 'BeamCow:Celestial' }, { 'AuroraStag:Supreme', 'WindBunny:Uncommon' }, { 'VoidKitsune:Secret', 'CloudPuppy:Rare' },
	{ 'WindBunny:Uncommon', 'CloudPuppy:Rare', 'MechaDog:Epic', 'CosmicLion:Legendary', 'StormDragon:Mythic', 'PolarisBear:Sacred', 'AriesRam:Celestial', 'SpiralNautilus:Eternal', 'AuroraStag:Supreme', 'VoidKitsune:Secret' } }
local n, list = 0, P.List
for j = 1, 8 do
	local pl = (mine + j - 1) % 8 + 1
	for k = 1, 10 do
		local d = workspace.Plots['Plot_' .. pl]['Pedestal_' .. k]
		local s = SETS[j]
		local id, r
		if s then
			if s[k] then id, r = string.match(s[k], '(%a+):(%a+)') end
		else
			local def = list[(n * 7) % #list + 1]
			id, r = def.Id, def.Rarity
		end
		if not id and %FULL% then local def = list[(n * 7) % #list + 1] id, r = def.Id, def.Rarity end
		n += 1
		d:SetAttribute('Unlocked', true) d:SetAttribute('PetScale', 1) d:SetAttribute('PetMut', 'None')
		d:SetAttribute('PetRarity', r or '') d:SetAttribute('IncomePerSec', 5) d:SetAttribute('PetSpecies', id or '')
	end
end
return 'filled, my pen ' .. mine"""
BAG = ["CosmicLion:Normal", "StormDragon:Normal", "PolarisBear:Normal", "ZeusEagle:Normal", "AriesRam:Normal", "VoidKitsune:Normal", "SkyChick:Normal", "CloudPuppy:Normal", "WindBunny:Normal",
       "GalaxyShark:Normal", "LaserPanther:Normal", "NebulaDragon:Normal"]


def srv(code):
    return (studio.run(code, "Server").strip().splitlines() or [""])[-1]


def pens(mode, secs=0.0):
    out = cli(PENS.replace("%MODE%", mode))
    print(out, flush=True)
    time.sleep(secs)
    return out


def yard():
    """the eight pens"""
    srv("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -20)) return 1")
    rep["pens"] = pens("watch", 1)
    print(srv(FILL.replace("%FULL%", "false")), flush=True)
    time.sleep(7)
    mine = int(re.search(r"pen (\d+)", rep["pens"]).group(1))
    hud(False)
    if "pens" in want:
        for j in range(1, 7):
            pl = (mine + j - 1) % 8 + 1
            pens(f"cam:{pl}:near", 2.5)
            shot(f"pen{j}")
            if "film" in want:
                film(f"pen{j}", 9)
            pens(f"cam:{pl}:far", 1)
            shot(f"pen{j}far")
        for v in ("above", "eye"):  # a full pen, every tier from Uncommon up
            pens(f"cam:{(mine + 6) % 8 + 1}:{v}", 4)
            shot("full_" + v)
            if "film" in want:
                film("full_" + v, 12)
            if v == "above":  # the same pets without their auras: how much of the white is the pets' own
                cli("workspace.TierAuraFX.Parent = game:GetService('ReplicatedStorage') return 1")
                shot("full_above_bare")
                cli("game:GetService('ReplicatedStorage').TierAuraFX.Parent = workspace return 1")
        print(srv(FILL.replace("%FULL%", "true")), flush=True)
        time.sleep(5)
        pens(f"cam:{(mine + 1) % 8 + 1}:hub", 3)
        rep["pens80"] = cli(FRAMES) + " " + pens(f"cam:{(mine + 1) % 8 + 1}:hub")
        shot("pens80")
        print(rep["pens80"], flush=True)
    if "moments" in want:
        pens("names:on", 3)
        shot("names")
        if "film" in want:
            film("names", 10)
        pens("names:off")
        for j, r in ((4, "Cosmic"), (5, "Supreme"), (6, "Secret")):  # the pen that pet lives in: its world goes into it
            pl = (mine + j - 1) % 8 + 1
            pens(f"cam:{pl}:hub", 1)
            if "film" in want:
                film(f"arrive_{r}", 8, lambda: pens(f"arrive:{r}"))
            else:
                pens(f"arrive:{r}")
                for k in "abcd":
                    shot(f"arrive_{r}_{k}")
                    time.sleep(0.4)
            pens(f"cam:{pl}:near", 1)
            pens(f"arrive:{r}", 2.8)
            if "film" in want:
                film(f"land_{r}", 3)
            shot(f"land_{r}")
        pens("cam:0:off", 1)
        hud(True)
        paid = [f"income:{r}:{s}" for r, s in (("Legendary", "CosmicLion"), ("Mythic", "StormDragon"), ("Celestial", "AriesRam"), ("Secret", "VoidKitsune"))]
        for m in paid:
            pens(m, 0.9)
            shot("_".join(m.split(":")[:2]))
            time.sleep(2.2)
        if "film" in want:
            film("income", 0.2, lambda: [pens(m, 2.9) for m in paid])
        grant()
        attr("QAOpenScreen", "Pets")
        time.sleep(3)
        for r, s in (("Legendary", "CosmicLion"), ("Mythic", "StormDragon"), ("Divine", "ZeusEagle"), ("Celestial", "AriesRam"), ("Secret", "VoidKitsune")):
            if "film" in want:  # the first pick alone changes the window: the same pet again would not
                film(f"window_{r}", 3.4, lambda: pens(f"window:{r}:{s}"))
            else:
                pens(f"window:{r}:{s}", 0.1)
                shot(f"window_{r}_a")
                time.sleep(0.7)
                shot(f"window_{r}_b")
            time.sleep(1.5)
        attr("QAOpenScreen", "")
    else:
        hud(True)
    pens("cam:0:off")


# where the tile of a species is on screen: "TILE x y" (the Pets window's tile or the Index's cell); none = scrolled away
TILE = LP + """local sp = '%s' local i = game:GetService('GuiService'):GetGuiInset()
for _, v in p.PlayerGui.Screens:GetDescendants() do
	local b = if v.Name == 'Pet_' .. sp then v elseif v.Name == 'View' and v:IsA('ViewportFrame') and v:FindFirstChild(sp) then v.Parent.Parent:FindFirstChild('Tile') else nil
	if b and b:IsA('GuiObject') and b.AbsoluteSize.X > 0 then
		local c, s = b.AbsolutePosition + b.AbsoluteSize / 2, b:FindFirstAncestorWhichIsA('ScrollingFrame')
		if not s or (c.Y > s.AbsolutePosition.Y and c.Y < s.AbsolutePosition.Y + s.AbsoluteSize.Y) then
			return string.format('TILE %%d %%d', c.X + i.X, c.Y + i.Y)
		end
	end
end
return 'TILE none'"""
VALID_REAL = LP + """local bad = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)(p.PlayerGui.Screens)
return 'VALID problems=' .. #bad .. ' ' .. table.concat(bad, ' | ', 1, math.min(#bad, 4))"""


def grant():
    srv("local SS = game:GetService('ServerStorage') for _, id in game:GetService('HttpService'):JSONDecode('" + json.dumps(BAG) + "') do SS:SetAttribute('TestPet', '') task.wait(0.05) SS:SetAttribute('TestPet', id) task.wait(0.15) end SS:SetAttribute('TestPet', '') return 'GRANTED'")


def attr(name, value):
    cli(LP + f"p:SetAttribute('{name}', '{value}') return 1")


def pick(species, seam, touch):
    """a real left click on the tile; the QA seam picks it on an emulated phone, where clicks miss, and when it is scrolled away"""
    at = None if touch else re.search(r"TILE (\d+) (\d+)", cli(TILE % species))
    print("click" if at else "seam", species, at and at.groups(), flush=True)
    if at:
        studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(at[1]), "y": int(at[2])}, {"action": "wait", "wait_time_ms": 150}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
    else:
        attr(seam, "")
        attr(seam, species)


def real(label):
    touch = label != "pc_16x9"
    for scr, seam, list_ in (("Pets", "QAPetSelect", ("SkyChick", "CosmicLion", "AriesRam", "VoidKitsune")), ("Index", "QAIndexSelect", ("SkyChick", "AriesRam", "PolarisBear"))):  # the ram's section scrolls into view with it, so the bear beside it is a real click
        attr("QAOpenScreen", scr)
        time.sleep(3.5)
        shot(f"real_{scr}_{label}")
        rep[f"real_{scr}_{label}"] = cli(FRAMES) + " " + cli(VALID_REAL)
        print(scr, label, rep[f"real_{scr}_{label}"], flush=True)
        for sp in list_:
            pick(sp, seam, touch)
            time.sleep(0.5)
            shot(f"real_{scr}_{label}_{sp}_a")
            time.sleep(2.5)
            shot(f"real_{scr}_{label}_{sp}_b")
        if "film" in want and not touch:
            for sp in list_[1:]:
                pick(sp, seam, touch)
                film(f"real_{scr}_{sp}", 4)
        if scr == "Pets":  # no pet picked: the card shows the window's own scene
            attr(seam, "none")
            attr(seam, "")
            time.sleep(1.5)
            shot(f"real_{scr}_{label}_empty")
        attr("QAOpenScreen", "")
        time.sleep(1.2)


def flights():
    """the pet beside a flying player: a real launch for each (every tier with `flight`, three of them with `real`)"""
    m1 = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
    stand_ins()
    for tier, sp in BESIDE.items():
        if not re.fullmatch(ONLY, f"flight_{sp}") or "flight" not in want and tier not in ("Legendary", "Celestial", "Secret"):
            continue
        cli(LP + f"p:SetAttribute('QAAs', '{tier}') p:SetAttribute('QATierGame', 'off') return 1")
        srv(f"local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('EquippedPetSpecies', '{sp}') p:SetAttribute('EquippedPetScale', 1) return 1")
        time.sleep(2)
        for _ in range(3):  # a launch right after a landing may be refused
            srv(m1)
            time.sleep(7)
            if "Hub" not in str(cli(LP + "return p:GetAttribute('ActiveState')")):
                break
        if "film" in want:
            probe = next((pathlib.Path(a[6:]).read_text(encoding="utf-8") for a in sys.argv[2:] if a.startswith("probe=")), "")
            film(f"flight_{sp}", 9, lambda: cli(LP + "task.delay(3, function() p:SetAttribute('QATierGame', 'show') end) " + (f"task.spawn(function() {probe} end) " if probe else "") + "return 1"))  # its flourish, too
            if probe:
                print(studio.run(LP + "return tostring(p:GetAttribute('QAProbe'))", "Client"), flush=True)
        else:
            shot(f"flight_{sp}")
        cli(LP + "local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Hub' and os.clock() - t < 80 do task.wait(0.25) end return 1")
        time.sleep(3)


BESIDE = dict(Common="SkyChick", Uncommon="WindBunny", Rare="CloudPuppy", Epic="MechaDog", Legendary="CosmicLion", Mythic="StormDragon", Sacred="PolarisBear", Divine="ZeusEagle",
              Celestial="AriesRam", Eternal="SpiralNautilus", Cosmic="NebulaDragon", Supreme="AuroraStag", Secret="VoidKitsune")
RUN = LP + """task.spawn(function()
	local h = p.Character.Humanoid
	local c = workspace.CurrentCamera -- it follows him as the player's own does, so what stays in the air comes past it
	c.CameraType = Enum.CameraType.Scriptable
	local follow = game:GetService('RunService').RenderStepped:Connect(function()
		local now = p.Character.HumanoidRootPart.Position
		c.CFrame = CFrame.lookAt(now + Vector3.new(0, 4.4, 12), now + Vector3.new(0, 1.5, 0))
	end)
	p:SetAttribute('QATierGame', 'off') task.wait(1.2) p:SetAttribute('QATierGame', 'show') task.wait(3)
	local t0, to = os.clock(), p.Character.HumanoidRootPart.Position + Vector3.new(0, 0, -34)
	while os.clock() - t0 < 1.2 do h:MoveTo(to) task.wait() end
	h:MoveTo(p.Character.HumanoidRootPart.Position)
	task.wait(2.6) follow:Disconnect() c.CameraType = Enum.CameraType.Custom
end) return 1"""


def stand_ins():
    """Eternal, Cosmic and Supreme have no species yet: the pet that stands in for one gets its rarity by the attribute QAAs"""
    cli(LP + "if not p:GetAttribute('QAFollow') then p:SetAttribute('QAFollow', true) workspace:FindFirstChild('Followers', true).ChildAdded:Connect(function(m) m:SetAttribute('TierAura', p:GetAttribute('QAAs')) end) end return 1")


def beside():
    stand_ins()
    for tier, sp in BESIDE.items():
        if not re.fullmatch(ONLY, f"beside_{tier}"):
            continue
        cli(LP + f"p:SetAttribute('QAAs', '{tier}') return 1")
        srv(f"local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(0, 5, -22)) p:SetAttribute('EquippedPetSpecies', '{sp}') p:SetAttribute('EquippedPetScale', 1) return 1")
        time.sleep(2)
        film(f"beside_{tier}", 8, lambda: cli(RUN))
    cli(LP + "p:SetAttribute('QAAs', nil) return 1")


def seed(save):
    """ProfileManager's Studio seam TestOldSave: a save that has seen every section, so neither the opening film nor a
    section's first-visit film takes the camera"""
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save)) if save else 'nil'}) return 1", "Edit")


def main():
    if studio.playing():
        sys.exit("Studio is in Play (someone may be playtesting): try again later")
    LOCK.mkdir()
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        seed({"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6,
              "BestZone": 6, "ClaimedMilestones": {str(z): True for z in range(2, 7)}})
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        review_play.front()
        for _ in range(60):
            if cli(LP + "return tostring(p:GetAttribute('DataLoaded') and p:GetAttribute('ActiveState') == 'Hub')").endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        cli(PANEL.replace("%MODE%", "off"))
        rep["empty"] = cli(FRAMES)
        print("empty", rep["empty"], flush=True)
        if "real" in want:
            grant()
            cli("require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('PlaceBest') return 1")
        for label, dev, w, h in ui_sweep.DEVICES:
            if label != "pc_16x9" and not (label == "phone_20x9" and "phone" in want):
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            if "sheet" in want:
                panel("sheet", f"sheet_{label}", 10)
            if "cards" in want:
                for i, c in enumerate(CARDS):
                    panel("cards:" + c, f"cards{i + 1}_{label}", 7)
            if "load" in want:
                panel("load", f"load_{label}", 5)
            if "still" in want and label == "pc_16x9":
                cli(PANEL.replace("%MODE%", "still"))
                time.sleep(5)
                for k in "ab":
                    shot("still_" + k)
                    time.sleep(1.5)
                from PIL import Image, ImageChops, ImageStat
                a, b = (Image.open(OUT / f"{TAG}_still_{k}.png").convert("L") for k in "ab")
                rep["still"] = "mean change %.3f of 255 (0 = nothing moves)" % ImageStat.Stat(ImageChops.difference(a, b)).mean[0]
                print("still", rep["still"], flush=True)
            if "real" in want:
                cli(PANEL.replace("%MODE%", "off"))
                real(label)
        ui_sweep.set_device("hd_1080", 0, 0, "Client")
        cli(PANEL.replace("%MODE%", "off"))
        if want & {"aura", "fly"}:
            auras()
        if want & {"pens", "moments"}:
            yard()
        for w in [w for w in sys.argv[2:] if w.startswith("run=")]:
            f, _, secs = w[4:].rpartition(":")
            print(cli(pathlib.Path(f).read_text(encoding="utf-8")), flush=True)
            time.sleep(float(secs))
            shot(pathlib.Path(f).stem)
            if "film" in want:
                film(pathlib.Path(f).stem, 10)
        if "beside" in want:
            beside()
        if want & {"real", "flight"}:  # last: a flight's own films and the money it pays hold the screen after it
            flights()
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to|infinite yield|Failed to load", x, re.I) and "TeamCreate" not in x]
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        seed(None)
        LOCK.rmdir()
        (OUT / f"{TAG}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
