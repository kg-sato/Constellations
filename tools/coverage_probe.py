"""Coordinator only (starts and stops Play). Measure how much of the flight view is section scenery, per section.
For two points in every section the client camera is put where the flight chase camera sits (21 studs behind and 6.25
above the flight line, looking 30 studs ahead, FOV 86), with the section's own lighting and sky on and every gui off.
Two captures per point: the scene, and the same view direction from 40,000 studs higher (the sky alone: nothing else is
in range). Pixels that differ between the two are scenery; the rest of the frame is sky.
    python tools/coverage_probe.py <tag> [dev=pc_16x9] [zones=13,14]     (a label from tools/ui_sweep.py DEVICES)
    ... before=300     instead: one point a section, so many studs before the gate to the next (z<zone>_g)
Writes qa/day4_coverage/<tag>_<dev>/z<zone>_<a|b>_scene.png, _sky.png, sheet.jpg (scene | scenery mask) and report.json."""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402
ARGS, sys.argv = sys.argv[1:], sys.argv[:1]  # film_sheet reads its own arguments at import
from film_sheet import SAVE, seed  # noqa: E402
from PIL import Image, ImageChops

ROOT = pathlib.Path(__file__).resolve().parents[1]
args = ARGS
TAG = args[0] if args else "run"
opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
DEV = opts.get("dev", "pc_16x9")
OUT = ROOT / "qa" / "day4_coverage" / f"{TAG}_{DEV}"
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "
THRESH = 14  # largest channel difference (of 255) that counts as scenery

PREP = LP + """
local RS = game:GetService('ReplicatedStorage')
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end
pcall(function() game:GetService('StarterGui'):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
pcall(function() game:GetService('GuiService').TouchControlsEnabled = false end)
if p.Character and p.Character.PrimaryPart then p.Character:PivotTo(CFrame.new(0, 7, -26)) end
return 'gui off'"""

VIEW = LP + """
local RS = game:GetService('ReplicatedStorage')
local CM = require(RS.Shared.CorridorMath)
local Z = require(RS.Config.ZonesConfig)
-- the game's own modules put the section on (Studio-only QASection seam in CorridorVFXClient): a command gets its own
-- copy of every module, so it cannot call them
workspace:SetAttribute('QASection', 0)
workspace:SetAttribute('QASection', __ZONE__)
local cf = CFrame.lookAt(CM.worldPos(__S__ - 21, 0, 6.25), CM.worldPos(__S__ + 30, 0, 0))
-- the Studio MCP resets a camera changed during its own call, and the game's camera runs every frame: a render step
-- bound once keeps the probe view (read from a workspace attribute) on top of both
workspace:SetAttribute('QACamCF', if __SKY__ then cf.Rotation + cf.Position + Vector3.new(0, 40000, 0) else cf)
if not workspace:GetAttribute('QACamBound') then
	workspace:SetAttribute('QACamBound', true)
	game:GetService('RunService'):BindToRenderStep('QACam', Enum.RenderPriority.Last.Value, function()
		local c, v = workspace.CurrentCamera, workspace:GetAttribute('QACamCF')
		if c and typeof(v) == 'CFrame' then
			c.CameraType = Enum.CameraType.Scriptable
			c.CFrame = v
			c.FieldOfView = 86
		end
	end)
end
return 'view set'"""

FOCUS = SP + """
local CM = require(game:GetService('ReplicatedStorage').Shared.CorridorMath)
local at = CM.worldPos(__S__, 0, 0)
local f = workspace:FindFirstChild('QAFocus') or Instance.new('Part')
f.Name = 'QAFocus' f.Anchored = true f.CanCollide = false f.CanQuery = false f.Transparency = 1 f.Size = Vector3.new(1, 1, 1)
f.Position = at f.Parent = workspace
p.ReplicationFocus = f
pcall(function() p:RequestStreamAroundAsync(at, 6) end)
return 'focus'"""

# until the section's things have streamed in: their number stands still for a second (15 s at most)
LOADED = LP + """
local s, n, at = os.clock(), -1, os.clock()
while os.clock() - s < 15 and os.clock() - at < 1 do
	local k = #workspace.SkyCorridor:GetDescendants()
	if k ~= n or k < 50 then n, at = k, os.clock() end
	task.wait(0.1)
end
return string.format('%d things after %.1f s', n, os.clock() - s)"""


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    zones = json.loads(studio.run("local Z = require(game:GetService('ReplicatedStorage').Config.ZonesConfig) local o = {} "
                                  "for _, z in Z.List do table.insert(o, {z.Id, z.StartS, z.EndS}) end "
                                  "return game:GetService('HttpService'):JSONEncode(o)", "Edit").strip().splitlines()[-1])
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    print("device", ui_sweep.set_device(dev, w, h, "Edit").strip()[-14:])
    seed(SAVE)  # an old save: a new player's opening film would fly through the pictures
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    rep = {}
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        print(studio.run(PREP, "Client").strip()[-20:])
        time.sleep(1.5)
        studio.run(PREP, "Client")  # the hub HUD comes back when the Launchpad scene closes: switch it off again
        for zid, s0, s1 in zones:
            if "zones" in opts and str(zid) not in opts["zones"].split(","):
                continue
            lo = max(s0, 120)
            if "before" in opts and zid == zones[-1][0]:
                continue
            for tag, s in [("g", s1 - int(opts["before"]))] if "before" in opts else [("a", round(lo + (s1 - lo) * 0.3)), ("b", round(lo + (s1 - lo) * 0.72))]:
                studio.run(FOCUS.replace("__S__", str(s)), "Server")
                studio.run(VIEW.replace("__ZONE__", str(zid)).replace("__S__", str(s)).replace("__SKY__", "false"), "Client")
                print(studio.run(LOADED, "Client").strip()[-40:], flush=True)
                for sky in (False, True):
                    studio.run(VIEW.replace("__ZONE__", str(zid)).replace("__S__", str(s)).replace("__SKY__", "true" if sky else "false"), "Client")
                    time.sleep(0.8)
                    shot(f"z{zid}_{tag}_{'sky' if sky else 'scene'}")
                a = Image.open(OUT / f"z{zid}_{tag}_scene.png").convert("RGB")
                b = Image.open(OUT / f"z{zid}_{tag}_sky.png").convert("RGB")
                if a.size != b.size:
                    b = b.resize(a.size)
                d = ImageChops.difference(a, b)
                r, g, bl = d.split()
                mx = ImageChops.lighter(ImageChops.lighter(r, g), bl)
                mask = mx.point(lambda v: 255 if v > THRESH else 0)
                cover = sum(1 for v in mask.getdata() if v) / (mask.width * mask.height)
                mask.save(OUT / f"z{zid}_{tag}_mask.png")
                rep[f"z{zid}_{tag}"] = {"s": s, "scenery": round(cover, 4)}
                print(f"zone {zid} {tag} s={s} scenery {cover * 100:.1f}%", flush=True)
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        seed(None)
        time.sleep(2)
        print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                                   'task.wait(1) return tostring(s:GetResolutionAsync())', "Edit").strip()[-12:])
    per = {}
    for k, v in rep.items():
        per.setdefault(k.split("_")[0], []).append(v["scenery"])
    summary = {z: round(sum(v) / len(v), 4) for z, v in per.items()}
    allv = [v["scenery"] for v in rep.values()]
    summary["all"] = round(sum(allv) / max(1, len(allv)), 4)
    (OUT / "report.json").write_text(json.dumps({"points": rep, "zones": summary, "threshold": THRESH}, indent=1), encoding="utf-8")
    print("summary", json.dumps(summary))
    keys = sorted(rep)
    tiles = []
    for k in keys:
        a = Image.open(OUT / f"{k}_scene.png").convert("RGB").resize((480, 270 if DEV.startswith(("pc", "mac", "ultra")) else 222))
        m = Image.open(OUT / f"{k}_mask.png").convert("RGB").resize(a.size)
        tiles.append((a, m))
    if tiles:
        tw, th = tiles[0][0].size
        sheet = Image.new("RGB", (tw * 4, th * ((len(tiles) + 1) // 2)))
        for i, (a, m) in enumerate(tiles):
            x, y = (i % 2) * 2 * tw, (i // 2) * th
            sheet.paste(a, (x, y))
            sheet.paste(m, (x + tw, y))
        sheet.save(OUT / "sheet.jpg", quality=85)


if __name__ == "__main__":
    main()
