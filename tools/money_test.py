"""The running money of the HUD without Studio (owner, 2027-01-01: "our money is to be incremented per second", "only make the animation where the background of
the money hud changes for like new digits / exponential 0s"): the real HUD runs in tools/ui_paint.py's stand-in engine, a pretended server banks the pen once a
second. The number has to grow every second, never go back but for a purchase, never be over a second ahead, and say "a digit more" once per digit.
    python tools/money_test.py"""
import re
import sys

import shop_preview
import ui_paint

LUA = shop_preview.HUD + """
local Currency = require(LP.PlayerScripts.UI.Currency)
local label = PLAYERGUI.HUD.Currency.Stardust.Value
local grew = 0
Currency.Grew:Connect(function() grew += 1 end)
local UNIT = { K = 1e3, M = 1e6, B = 1e9, T = 1e12 }
local function read()
	local n, u = string.match((string.gsub(label.Text, "[$,]", "")), "^([%d%.]+)(%a*)$")
	return (tonumber(n) or 0) * (UNIT[u] or 1)
end
local function run(name, from, pen, seconds, spend)
	LP:SetAttribute("ActiveState", "Hub") LP:SetAttribute("PenPerSec", pen) LP:SetAttribute("DataLoaded", false) LP:SetAttribute("Stardust", from + 1) LP:SetAttribute("Stardust", from) LP:SetAttribute("DataLoaded", true)
	RUN(0.3)
	local has, last, back, ahead, still, first = from, read(), 0, 0, 0, grew
	for s = 1, seconds do
		has += pen
		if s == spend then has = math.floor(has / 4) end
		LP:SetAttribute("Stardust", has)
		local at = read()
		for _ = 1, 20 do
			RUN(0.05)
			local v = read()
			if v < last and s ~= spend then back += 1 end
			ahead, last = if s == spend then ahead else math.max(ahead, (v - has) / pen), v
		end
		if last <= at and s ~= spend then still += 1 end
	end
	print(string.format("RUN %s | %s | back %d still %d ahead %.2f off %.3f grew %d", name, label.Text, back, still, ahead, math.abs(last - has - pen) / has, grew - first))
end
run("hundreds", 20, 7, 20) run("thousands", 9800, 45, 8) run("with a purchase", 50000, 300, 12, 6) run("millions", 2.1e6, 9000, 8) run("a new unit", 995e6, 1.5e6, 8) run("much", 145.2e12, 4e10, 8)
run("resting", 5000, 0.0001, 3)
LP:SetAttribute("Stardust", 9e6) RUN(3) print("RUN gift | " .. label.Text .. " | back 0 still 0 ahead 0 off 0 grew 0")
"""
WANT = {"hundreds": 1, "thousands": 1, "with a purchase": 0, "millions": 0, "a new unit": 1, "much": 0}


def main():
    _, rest = ui_paint.run(LUA, *shop_preview.PC)
    bad = 0
    for line in rest:
        m = re.match(r"RUN (.*?) \| (.*?) \| back (\d+) still (\d+) ahead (-?[\d.]+) off ([\d.]+) grew (\d+)", line)
        if not m:
            print(line)
            continue
        name = m[1]
        ok = m[3] == "0" and float(m[5]) <= 1.05 and (name in ("resting", "gift") or m[4] == "0" and int(m[7]) == WANT[name])
        ok = ok and (name != "resting" or m[2] == "$5,000") and (name != "gift" or m[2] == "$9.000M")
        bad += not ok
        print("PASS" if ok else "FAIL", line)
    print("MONEY", "PASS" if not bad and len(rest) >= 8 else "FAIL")
    return 1 if bad or len(rest) < 8 else 0


if __name__ == "__main__":
    sys.exit(main())
