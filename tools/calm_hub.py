"""Coordinator only (starts and stops Play). Reduced Motion in the hub and in every window: what still moves there?
    python tools/studio_lock.py <name> -- python tools/calm_hub.py [pc_16x9|phone_20x9 ...] [low]
The save has the switch on, as with a player who comes back. In the hub and in each window every piece of the screen is read twelve times in
two seconds; what changed is listed (name, property, by how much). A countdown's text is not read. Then the switch goes off through the
server, as in the Settings window, the Shop opens with all its loops, and the switch goes on again over it: the loops have to stand still.
low = the same with Performance Mode in place of Reduced Motion: only the pictures and the errors count.
Pictures: qa/calm/<device>_<window>.png and one sheet a device, sheet_<device>.jpg; a clip of the hub, hub_<device>.mp4."""
import json, os, pathlib, re, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402
from flight_feel_lib import FILL, LP, ready  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

LOW = "low" in sys.argv
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / ("calm_low" if LOW else "calm")
WINDOWS = ["Wings", "Index", "Pets", "AutoDelete", "Daily", "Gifts", "Offline", "Shop", "SkyTree", "Frost", "Airship", "Settings"]
SWITCH = "LowEffects" if LOW else "ReducedMotion"
SAVE = {"WingPower": 42000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 6,
        "PetUidCounter": 20, "Settings": {SWITCH: True, **({"PerfBy": "Player"} if LOW else {})},
        "OwnedPets": {f"p{i}": {"SpeciesId": s, "Rarity": r, "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1765000000, "Locked": False}
                      for i, (s, r) in enumerate([("SkyChick", "Common"), ("WindBunny", "Uncommon"), ("CloudPuppy", "Rare"), ("GoldenRobin", "Epic"), ("CosmicLion", "Sacred"), ("NebulaDragon", "Celestial")], 1)}}
MOVES = LP + """local was, seen = {}, {}
local function read(g)
	local t = { g.Position.X.Scale, g.Position.Y.Scale, g.Position.X.Offset, g.Position.Y.Offset, g.Size.X.Scale, g.Size.Y.Scale, g.Rotation }
	if g:IsA('ImageLabel') then t[8], t[9], t[10] = g.ImageTransparency, g.ImageRectOffset.X, g.ImageRectOffset.Y end
	return t
end
local NAMES = { 'moves', 'moves', 'moves', 'moves', 'grows', 'grows', 'turns', 'fades', 'slides', 'slides' }
local function shown(g)
	while g and g:IsA('GuiObject') do if not g.Visible then return false end g = g.Parent end
	return g ~= nil and (not g:IsA('ScreenGui') or g.Enabled)
end
for n = 1, 12 do
	for _, gui in p.PlayerGui:GetChildren() do if gui:IsA('ScreenGui') and gui.Enabled then for _, g in gui:GetDescendants() do
		local t = nil
		if g:IsA('GuiObject') then t = read(g) elseif g:IsA('UIGradient') then t = { [9] = g.Offset.X, [10] = g.Offset.Y, [7] = g.Rotation } elseif g:IsA('UIScale') then t = { [5] = g.Scale } end
		local o = t and was[g]
		if o then for k, v in t do local d = math.abs(v - (o[k] or v)) if d > 1e-4 then
			local id = (if g:IsA('GuiObject') then g else g.Parent) if id:IsA('GuiObject') and shown(id) then
				local name = NAMES[k] .. ' ' .. id.Parent.Name .. '.' .. id.Name
				local s = seen[name] or { 0, 0 } seen[name] = s s[1] += 1 s[2] = math.max(s[2], d) end end end end
		if t then was[g] = t end
	end end end
	task.wait(0.17)
end
local out = {}
for name, s in seen do if s[1] >= 5 then table.insert(out, { name, s[1], s[2] }) end end -- (less = one short answer, no loop)
table.sort(out, function(a, b) return a[2] > b[2] end)
local say = {}
for i, o in out do if i <= 14 then table.insert(say, string.format('%s %.3g', o[1], o[3])) end end
return 'MOVES ' .. #out .. ': ' .. table.concat(say, ', ')"""


def moves(what):
    r = studio.run(MOVES, "Client")
    m = re.search(r"MOVES .*", r)
    print(f"{what:<12}", m[0] if m else "NOT READ " + r[-300:], flush=True)


def shot(dev, what):
    f = OUT / f"{dev}_{what}.png"
    os.environ["STUDIO_SHOT"] = str(f)
    studio.call("screen_capture", {"capture_id": f.stem})
    return f


def ask(on):
    studio.run(f"game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', {{ {SWITCH} = {'true' if on else 'false'} }}) task.wait(2) return 1", "Client")


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    want = [d for d in ui_sweep.DEVICES if d[0] in (sys.argv[1:] or ["pc_16x9"])] or [ui_sweep.DEVICES[0]]
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1")
        studio.call("start_stop_play", {"is_start": True})
        ready()
        time.sleep(5)
        studio.run(FILL.replace("SIZES", "false"), "Server")
        studio.run("local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('EquippedPetSpecies', 'NebulaDragon') p:SetAttribute('EquippedPetScale', 1) p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(4)
        for label, dev, w, h in want:
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(2)
            print("==", label, flush=True)
            files = [shot(label, "hub")]
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            time.sleep(8)
            m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
            if m:
                shutil.copyfile(m[1].replace("\\\\", "\\"), OUT / f"hub_{label}.mp4")
            moves("hub")
            for name in WINDOWS:
                studio.run(LP + f"p:SetAttribute('QAOpenScreen', '') task.wait(0.4) p:SetAttribute('QAOpenScreen', '{name}') task.wait(2.2) return 1", "Client")
                files.append(shot(label, name))
                moves(name)
            studio.run(LP + "p:SetAttribute('QAOpenScreen', '') task.wait(0.6) return 1", "Client")
            ask(False)
            studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Shop') task.wait(2.2) return 1", "Client")
            moves("switched off")
            files.append(shot(label, "off"))
            ask(True)                            # with the window open: its loops have to stand still at once
            moves("on again")
            files.append(shot(label, "on_again"))
            files = [f for f in files if f.exists()]
            size = Image.open(files[0]).size
            tw, th = 500, int(500 * size[1] / size[0])
            sheet = Image.new("RGB", (tw * 4, (th + 18) * -(-len(files) // 4)), (20, 20, 30))
            for i, f in enumerate(files):
                x, y = i % 4 * tw, i // 4 * (th + 18)
                sheet.paste(Image.open(f).convert("RGB").resize((tw, th)), (x, y + 18))
                ImageDraw.Draw(sheet).text((x + 4, y + 3), f.stem, fill=(255, 255, 255))
            sheet.save(OUT / f"sheet_{label}.jpg", quality=88)
        log = studio.call("get_console_output", {})
        for line in dict.fromkeys(x for x in log.splitlines() if re.search(r"Stack Begin|attempt to|infinite yield|Players\..*:\d+:", x)):
            print("CONSOLE", line[:230], flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1")
    print("CALM HUB DONE", flush=True)


if __name__ == "__main__":
    main()
