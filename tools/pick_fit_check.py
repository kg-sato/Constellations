"""How large every pet stands in the pick (Pets/PickStage fit), measured from its model in the open Studio (Edit): its shape's part of the picture's width and height
on a PC, a long phone and a tablet. FAIL = one that is under 0.17 of the width and 0.4 of the height, or higher than 0.62 (it would touch "Pick a pet!").
    python tools/studio_lock.py <name> -- python tools/pick_fit_check.py [species ...]"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio

SRC = (studio.ROOT / "src/client/Pets/PickStage.luau").read_text(encoding="utf-8")
FIT = SRC[SRC.index("local function fit("):SRC.index("function M.New(o)")].replace("local function fit(", "function fit(", 1)
CONST = "\n".join(re.search(rf"^local {n}.*$", SRC, re.M).group(0) for n in ("V, CF", "FOV, FAR", "T =", "GAP, TALL", "LEAST"))
TALL = "TALL * high"
CODE = """local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WingFolds = (loadstring or function() end)("") and nil
""" + CONST + """
local WingFolds = require(game:GetService("StarterPlayer").StarterPlayerScripts.Pets.WingFolds)
local fit
""" + FIT + """
local out = {}
for _, m in ReplicatedStorage.Assets.Pets:GetChildren() do
	local row = { m.Name }
	for _, aspect in { 16 / 9, 2.22, 4 / 3 } do
		local high = 2 * FAR * T
		local wide = high * aspect
		local tall = """ + TALL + """
		local turn, k, foot, open, w, h = fit(m.Name, wide, tall)
		table.insert(row, string.format("%d %.2f %.2f %s", turn, k * w / wide, k * h / high, if open then "wings" else "-"))
	end
	table.insert(out, table.concat(row, "|"))
end
return table.concat(out, "\\n")"""
CODE = CODE.replace('local WingFolds = (loadstring or function() end)("") and nil\n', "")


def main():
    only = set(sys.argv[1:])
    bad = 0
    text = studio.run(CODE)
    for line in sorted(text.splitlines()):
        name, *cells = line.split("|")
        if len(cells) != 3 or (only and name not in only):
            if len(cells) != 3 and line.strip():
                print(line[:200])
            continue
        fail = any((float(c.split()[1]) < 0.17 and float(c.split()[2]) < 0.4) or float(c.split()[2]) > 0.62 for c in cells)
        bad += fail
        print(f"{'FAIL' if fail else 'ok  '} {name:24}", "   ".join(f"{c:22}" for c in cells))
    print("PASS" if not bad else f"FAIL {bad}")


if __name__ == "__main__":
    main()
