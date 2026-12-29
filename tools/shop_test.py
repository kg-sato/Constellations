"""The Shop in Play: pictures of the whole list, one window height after the other, and a real click on every card and egg button, compared with what
the server is then asked to sell (HubAction PromptPurchase). Refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/shop_test.py <out folder> [pictures | egg] [device ...]     pictures = no clicks
egg = only the Winter Egg's card: a clip of 16 s with its frames a second, a real click on each of its three offers, and whether its creatures move (they must not
under Reduced Motion and in Performance Mode).
Devices as in tools/ui_sweep.py; default: pc_16x9 ipad_4x3 phone_16x9 phone_20x9, clicks on the first and the last."""
import json, os, pathlib, re, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402  a grown save (seed) and real clicks (aim, tap)
from egg_test import client, server  # noqa: E402

OUT = pathlib.Path(sys.argv[1])
FIND = "local list for _, s in p.PlayerGui.Screens:GetDescendants() do if s:IsA('ScrollingFrame') and s.Name == 'List' then list = s end end "
# every place a finger can buy at, and the lowest of them
LOOK = FIND + """
local hits, low = {}, 999
for _, l in list:GetDescendants() do
	if l:IsA('GuiButton') and (l.Name == 'Hit' or string.find(l.Name, 'WinterEgg')) then
		table.insert(hits, l.Name == 'Hit' and l.Parent.Name or l.Name)
		low = math.min(low, l.AbsoluteSize.Y)
	end
end
return string.format('window %d x %d, list %d | lowest button %d | ', list.AbsoluteWindowSize.X, list.AbsoluteWindowSize.Y, list.AbsoluteCanvasSize.Y, low) .. table.concat(hits, ',')"""
AT = FIND + """
local b = nil
for _, d in list:GetDescendants() do
	if d:IsA('GuiButton') and (d.Name == 'Hit' and d.Parent.Name == '%s' or d.Name == '%s') then n = (n or 0) + 1 if n == %d then b = d end end
end
local y = b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2 - list.AbsolutePosition.Y - list.AbsoluteWindowSize.Y / 2
list.CanvasPosition = Vector2.new(0, math.clamp(list.CanvasPosition.Y + y, 0, list.AbsoluteCanvasSize.Y - list.AbsoluteWindowSize.Y))
task.wait(0.35)
local m = b.AbsolutePosition + b.AbsoluteSize * Vector2.new(if b.Parent.Name == 'Page_ReleaseBundle' then 0.2 else 0.5, 0.5) -- in its middle stands the capybara: a tap there shows its stats
return string.format('AT %%d %%d', m.X, m.Y)"""


# how many of the egg card's six creatures move within a second
ALIVE = FIND + """
local parts, n, all = {}, 0, 0
for _, v in list:FindFirstChild('WinterEgg', true):GetDescendants() do
	if v:IsA('Model') and v:GetAttribute('SpeciesId') and v.Name ~= 'PetInk' and v.Parent.Name ~= 'PetInk' then
		local set = {}
		for _, d in v:GetDescendants() do if d:IsA('BasePart') then set[d] = d.CFrame end end
		table.insert(parts, set)
	end
end
task.wait(1)
for _, set in parts do
	local moved = false
	for d, at in set do moved = moved or d.CFrame ~= at end
	all += 1
	n += if moved then 1 else 0
end
return n .. ' of ' .. all .. ' move'"""


def egg(label):
    """the egg card alone on this device; -> what went wrong"""
    client(AT % ("WinterEgg3", "WinterEgg3", 1))
    time.sleep(2)
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    said = client("local n, t, worst = 0, os.clock(), 0 while os.clock() - t < 16 do worst = math.max(worst, game:GetService('RunService').RenderStepped:Wait()) n += 1 end "
                  "return string.format('%.1f frames a second, the longest %d ms', n / (os.clock() - t), worst * 1000)")
    r = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
    if r:
        shutil.copy(r[1].replace("\\\\", "/"), OUT / f"egg_{label}.mp4")
    shot(f"egg_{label}")
    live = client(ALIVE)
    print("==", label, said, "|", live, flush=True)
    bad = [] if live.startswith("6 of 6") else [f"{label}: {live}"]
    for key in ("WinterEgg1", "WinterEgg3", "WinterEgg10"):
        at = re.search(r"AT (-?\d+) (-?\d+)", client(AT % (key, key, 1)))
        server("game:GetService('ServerStorage'):SetAttribute('QASell', nil) return 1")
        C.tap(int(at[1]), int(at[2]))
        time.sleep(1.8)
        asked = server("return tostring(game:GetService('ServerStorage'):GetAttribute('QASell'))")
        print("   click", key, "->", asked, flush=True)
        bad += [] if asked.endswith("Product " + key) else [f"{label}: {key} asked for {asked}"]
    return bad


def calm():
    """the two settings under which the creatures stand still"""
    bad = []
    for name in ("ReducedMotion", "LowEffects"):
        client(f"p:SetAttribute('QAOpenScreen', 'x') p:SetAttribute('QAOpenScreen', '') game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', {{ {name} = true }}) task.wait(1.5) p:SetAttribute('QAOpenScreen', 'Shop') task.wait(4) return 1")
        live = client(ALIVE)
        print("==", name, live, flush=True)
        bad += [] if live.startswith("0 of 6") else [f"{name}: {live}"]
        shot(f"egg_{name}")
        client(f"game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', {{ {name} = false }}) task.wait(1) return 1")
    return bad


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    want = [a for a in sys.argv[2:] if a not in ("pictures", "egg")] or ["pc_16x9", "ipad_4x3", "phone_16x9", "phone_20x9"]
    bad = 0
    try:
        C.seed(True)
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(40):
            if "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"):
                break
            time.sleep(1.5)
        time.sleep(3)
        server("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(60, 6, -60)) return 1")
        server("local s = game:GetService('ServerStorage') s:SetAttribute('QANoPrompt', true) game:GetService('ReplicatedStorage'):FindFirstChild('HubAction', true).OnServerEvent:Connect(function(_, a, b) if a == 'PromptPurchase' then s:SetAttribute('QASell', tostring(b.Kind) .. ' ' .. tostring(b.Key)) end end) return 1")
        kinds = {k: ("Pass" if part == "Passes" else "Product") for part, body in re.findall(r"ShopConfig\.(Passes|Products) = \{(.*?)\n\}", (ROOT / "src/shared/Config/ShopConfig.luau").read_text(encoding="utf-8"), re.S) for k in re.findall(r'\{ Key = "(\w+)"', body)}
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in want:
                continue
            if "egg" in sys.argv and label == "pc_16x9":
                dev, w, h = None, 1280, 720                     # the recorder writes 20 pictures a second of a full HD screen: every movement looked jerky in the clip
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(2)
            C.aim()
            client("p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', 'Shop') return 1")
            time.sleep(4)
            if "egg" in sys.argv:
                wrong = egg(label)
                bad += len(wrong)
                print("  ", "; ".join(wrong) or "right", flush=True)
                continue
            said = client(LOOK)
            print("==", label, said.rsplit("|", 1)[0], flush=True)
            n = int(client(FIND + "return 'N ' .. math.ceil(list.AbsoluteCanvasSize.Y / list.AbsoluteWindowSize.Y - 0.05)").split()[-1])
            for i in range(n):
                client(FIND + f"list.CanvasPosition = Vector2.new(0, math.min({i} * list.AbsoluteWindowSize.Y, list.AbsoluteCanvasSize.Y - list.AbsoluteWindowSize.Y)) return 1")
                time.sleep(1.6)
                shot(f"{label}_{i}")
            probe = json.loads(studio.run(ui_sweep.PROBE, "Client").split("UIPROBE ", 1)[-1])
            print("   probe", {k: v for k, v in probe.get("counts", {}).items() if v}, flush=True)
            if "pictures" in sys.argv or label not in (want[0], want[-1]):
                continue
            seen, right = {}, []
            for name in said.rsplit("|", 1)[1].strip().split(","):
                key = name.replace("Page_", "")
                if key not in kinds:  # a small egg creature: a tap says its name
                    continue
                seen[name] = seen.get(name, 0) + 1
                at = re.search(r"AT (-?\d+) (-?\d+)", client(AT % (name, name, seen[name])))
                server("game:GetService('ServerStorage'):SetAttribute('QASell', nil) return 1")
                C.tap(int(at[1]), int(at[2]))
                time.sleep(1.3)
                asked = server("return tostring(game:GetService('ServerStorage'):GetAttribute('QASell'))")
                if asked.endswith(f"{kinds[key]} {key}"):
                    right.append(key)
                else:
                    bad += 1
                    print("   WRONG", name, "asked for", asked, flush=True)
            print("   clicks right:", len(right), ",".join(right), flush=True)
            client("p:SetAttribute('QAOpenScreen', '') return 1")
        if "egg" in sys.argv:
            wrong = calm()
            bad += len(wrong)
        print("SHOP CLICKS", "PASS" if not bad else f"FAIL {bad}", flush=True)
    finally:
        for line in studio.call("get_console_output", {}).splitlines():
            if re.search(r"ShopScreen|EggCard|PetVisual|CreatureMoves|attempt to|Stack Begin", line):
                print("LOG", line[:240])
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        C.seed(False)


if __name__ == "__main__":
    main()
