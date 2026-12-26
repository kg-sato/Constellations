"""Pictures of the loading screen without Studio: runs src/first/LoadingScreen.client.luau itself (tools/ui_paint.py) over a load of so many
seconds and paints it at the moments asked for; and says how long the first tip stood and when the clouds were shut.
    python tools/loading_preview.py <out folder> [phone] [calm] [load=6] [tap=1.5] [at=0.6,2.5,5] [art=<folder>]
at = s since the screen came up; art = where load_<name>.png lie that have no id in the script yet (rbxassetid://0).
The avatar is one cut out of a Studio shot (qa/loading_1226/flier.png), at his place and size but always in that one pose;
tools/loading_shot.py shows the real one, in Play."""
import pathlib
import re
import sys

import ui_paint
from PIL import Image

ROOT = ui_paint.ROOT
SRC = (ROOT / "src/first/LoadingScreen.client.luau").read_text(encoding="utf-8")


def drive(at, load, tap):
    """the load as the server and the client scripts make it known, in even steps up to load s"""
    return f"""
local LOAD, TAP = {load}, {tap}
LP.Character = nil
local ready, first, gone, shut = false, nil, nil, nil
game.IsLoaded = nil
methods.IsLoaded = function() return ready end
local marks = {{ {",".join(map(str, at))} }}
task.spawn(function()
	task.wait(LOAD * 0.3) ready = true
	task.wait(LOAD * 0.1) local c = MAKE("Model", {{ Name = "Me" }}) MAKE("Part", {{ Name = "HumanoidRootPart", Transparency = 0, Size = Vector3.new(4, 5, 2), CFrame = CFrame.new() }}, c) MAKE("Folder", {{ Name = "ConstellationWings" }}, c) LP.Character = c c.Parent = workspace
	task.wait(LOAD * 0.2) LP:SetAttribute("DataLoaded", true)
	task.wait(LOAD * 0.2) LP:SetAttribute("ClientModules", 60)
end)
LP:SetAttribute("ActiveState", "Hub")
local T0 = CLOCK()
task.spawn(function() SCREEN_SCRIPT() end)
local k = 1
for i = 1, 60 * 40 do
	STEP(1 / 60)
	local t = CLOCK() - T0
	local gui = PLAYERGUI:FindFirstChild("LoadingScreen")
	local root = gui and gui:FindFirstChild("Root")
	if TAP and t >= TAP and root then TAP = nil root.InputBegan:Fire({{ UserInputType = Enum.UserInputType.MouseButton1 }}) end
	local tip = root and root.TipCard:FindFirstChild("Tip")
	if tip and not first and tip.TextTransparency < 0.1 then first = t end
	if first and not gone and (not tip or root.TipCard.Position.Y.Scale > 0.8 or tip.TextTransparency > 0.5) then gone = t end
	if marks[k] and t >= marks[k] and gui then DUMP(string.format("%.2f", marks[k])) k += 1 end
	if not shut and LP:GetAttribute("LoadingReady") then shut = t end
	if not root then print(string.format("first tip from %.2f to %.2f s, LoadingReady at %.2f, screen gone at %.2f", first or -1, gone or t, shut or -1, t)) break end
end
"""


def shots(size, touch, at, load=6, tap="nil", calm=False):
    source = "SCREEN_SCRIPT = function()\n" + SRC.replace("--!strict", "", 1) + "\nend\n"
    return ui_paint.run(source + drive(at, load, tap), size, touch, calm)


HIM = ROOT / "qa/loading_1226/flier.png"  # qa pictures are not in git: without it his place stays empty


def him(nodes, size):
    """his 3D view, whose size here is that of a stand-in with one part, as large as he is"""
    for n in nodes:
        if n["n"] == "Flyer":
            big = 0.3 * size[1] * n["h"] / max(n["h"], 1)
            n["x"], n["y"], n["w"], n["h"] = n["x"] + n["w"] / 2 - big / 2, n["y"] + n["h"] / 2 - big / 2, big, big
        him(n["kids"], size)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(x.split("=", 1) for x in a if "=" in x)
    phone, calm = "phone" in a, "calm" in a
    more = {}

    def lend(m):
        more[str(2 * 10 ** 9 + len(more))] = pathlib.Path(opt["art"]) / f"load_{m[1]}.png"
        return f'{{ "{m[1]}", "rbxassetid://{list(more)[-1]}" }}'
    if "art" in opt:
        SRC = re.sub(r'\{ "(\w+)", "rbxassetid://0" \}', lend, SRC)
    out = pathlib.Path(a[0])
    out.mkdir(parents=True, exist_ok=True)
    size = (915, 412) if phone else (1920, 1080)
    dumps, rest = shots(size, phone, [float(v) for v in opt.get("at", "0.6,2.5,5").split(",")], float(opt.get("load", 6)), opt.get("tap", "nil"), calm)
    print("\n".join(rest[:12]))
    for name, tree in dumps.items():
        him(tree, size)
        im = ui_paint.Painter(size, {"Flyer": Image.open(HIM)} if HIM.exists() else None, more).paint(tree)
        im = im.resize((size[0] * 2, size[1] * 2), Image.LANCZOS) if phone else im
        im.save(out / f"{'phone' if phone else 'pc'}{'_calm' if calm else ''}_{name}s.png")
