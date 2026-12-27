"""Looks at what goes on round the creatures (Pets/CreatureAura) together with the marks of their rarity (Pets/TierAura), close and three at a time, on
the stage of tools/beasts_look.py in the hub's daylight (starts and stops Play). They sway a step to and fro, so that dust and ribbons show too.
    python tools/studio_lock.py <name> -- python tools/aura_look.py <section ... | Id ...> [sync] [sky=<n>]     section = a number, or 17 for the sold and event ones
Writes qa/beasts/marks/look_<section>_<a|b|c>.jpg (Ids: look_ids_<a ...>.jpg). sync = first puts the aura scripts of the disk into Studio;
sky = under the sky and on the ground of that section, from low down: look_<section>_<a|b|c>_sky<n>.jpg"""
import json
import re
import string
import sys
import time

import beasts_look as B
import studio

OUT = B.ROOT / "qa" / "beasts" / "marks"
ROW = B.STAGE + r"""
local Styles, Tier, P = require(ps.Pets.PetStyles), require(ps.Pets.TierAura), require(game.ReplicatedStorage.Config.PetsConfig)
for _, a in _G.QAPets or {} do if a.st then a.st:Destroy() end end -- they give their share of the caps back
%s
local x, tall, pets, said = 0, 0, {}, {}
_G.QAPets = pets
for _, id in { %s } do
	if game.ReplicatedStorage.Assets.Pets:FindFirstChild(id) then
		local cf = base * CFrame.new(-x, 0, 0) * CFrame.Angles(0, -0.5, 0)
		local m, rig, walk = make(id, cf)
		local s = m:GetExtentsSize()
		local half = 0.38 * math.max(s.X, 0.8 * s.Z) + 0.8
		x += half
		m:Destroy()
		cf = base * CFrame.new(-x, 0, 0) * CFrame.Angles(0, -0.5, 0)
		m, rig, walk = make(id, cf)
		x += half
		tall = math.max(tall, s.Y)
		local st = Styles.Attach(m, id, 'Pedestal', 1)
		Tier.Add(m, P.Get(id).Rarity, { Floor = base.Y })
		table.insert(pets, { walk = walk, st = st })
		table.insert(said, id)
	else
		table.insert(said, id .. ' MISSING')
	end
end
p.Character:PivotTo(base * CFrame.new(-x / 2, 3, 60))
local mid = (base * CFrame.new(-x / 2, 0.40 * tall, 0)).Position
local far = math.max(0.5 * x / 0.62, 0.56 * tall / 0.364) * 1.02 + 2
look(mid + Vector3.new(0, (if NIGHT then 0.02 else 0.2) * far, -far), mid)
task.spawn(function()
	while f.Parent do
		local dt = RS.Heartbeat:Wait()
		for i, a in pets do
			a.walk(1.4 * dt * (if (os.clock() + i * 0.4) %% 3 < 1.5 then 1 else -1), dt, false)
			if a.st then a.st:Glow(os.clock()) end
		end
	end
end)
return table.concat(said, ' ')"""


def sky(n):
    """the client's sky and the stage's ground as in section n"""
    src = B.ROOT / "src"
    code = (src / "client/Flight/EventSky.luau").read_text(encoding="utf-8")
    faces = re.findall(r'"(\w\w)"', re.search(r"local FACES[^=]*= \{([^}]*)\}", code)[1])
    ids = re.findall(r'"(\d+)"', re.findall(r"Sky = \{([^}]*)\}", code[code.index("local SECTIONS"):])[n - 1])
    ground = re.findall(r"GroundTop = c\((\d+, \d+, \d+)\)", (src / "shared/Config/ZonesConfig.luau").read_text(encoding="utf-8"))[n - 1]
    return "local NIGHT, s = true, game.Lighting:FindFirstChildOfClass('Sky') s.CelestialBodiesShown = false floor.Color = Color3.fromRGB(%s) " % ground + " ".join(f"s.Skybox{f} = 'rbxassetid://{i}'" for f, i in zip(faces, ids))


def main():
    night = next((int(a[4:]) for a in sys.argv[1:] if a.startswith("sky=")), None)
    want = [a for a in sys.argv[1:] if a != "sync" and not a.startswith("sky=")]
    if not want:
        sys.exit(__doc__)
    by, n = {}, "0"
    for line in (B.ROOT / "docs" / "CREATURES.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            n = line[3:].split()[0] if line[3].isdigit() else "17"
        got = re.match(r"\| (\w+) \| (\w+) \| \w+ \|", line)
        if got and got[1] != "Id":
            by.setdefault(n, []).append(got[1])
    jobs = [(w, by[w]) for w in want if w in by] + ([("ids", [w for w in want if w not in by])] if any(w not in by for w in want) else [])
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    if "sync" in sys.argv:
        print(studio.sync(["TierAura", "UIAssetIds", "CreatureAura", "PetStyles", "Pets/Auras/"])[-300:], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    B.OUT = OUT
    save = {"WingPower": 42000, "WingTier": 3, "EquippedWingTier": 3, "TotalFlights": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 6}
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1")
        studio.call("start_stop_play", {"is_start": True})
        for _ in range(60):
            if B.cli(B.LP + "return tostring(p:GetAttribute('DataLoaded') and p:GetAttribute('ActiveState') == 'Hub')").strip().endswith("true"):
                break
            time.sleep(1)
        time.sleep(4)
        for name, ids in jobs:
            for i in range(0, len(ids), 3):
                print(name, B.cli(ROW % (sky(night) if night else "local NIGHT = false", ", ".join(f"'{k}'" for k in ids[i:i + 3]))).strip()[-300:], flush=True)
                time.sleep(4)
                B.shot(f"look_{name}_{string.ascii_lowercase[i // 3]}" + (f"_sky{night}" if night else ""))
        con = studio.call("get_console_output", {})
        for line in dict.fromkeys(x for x in con.splitlines() if re.search(r"CreatureAura|TierAura|Stack Begin|attempt to|infinite yield", x)):
            print("CONSOLE", line[:220], flush=True)
    finally:
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1")
    print("LOOK DONE", flush=True)


if __name__ == "__main__":
    main()
