"""Offline (no Studio): plays the rule of src/client/Flight/AirshipDock.luau in Vendor/luau, one ship through its trips, and checks its ways.
    python tools/airship_dock_test.py"""
import pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
STUBS = """
local any: any = setmetatable({}, { __index = function(s) return s end, __call = function(s) return s end })
local game, script, require, CFrame = any, any, function(): any return any end, { identity = any }
"""
PLAY = """
local M = Module()
local bad = 0
local function check(name, ok, text)
	print((if ok then "PASS " else "FAIL ") .. name .. "  " .. tostring(text))
	bad += if ok then 0 else 1
end
-- { second, crates that came in all, away }: every act in its order, with the second it began
local function play(first, still, events, last)
	local act, t, lying, crates, away, out = first, 0, 0, 0, first == "Away", { first }
	for i = 0, last * 60 do
		for _, e in events do
			if math.floor(e[1] * 60) == i then crates, away = e[2], e[3] end
		end
		t += 1 / 60
		local new = M.Next(act, t, crates > lying, away, still, 0.7)
		if new ~= act then
			if act == "Drop" then lying = crates end
			act, t = new, 0
			table.insert(out, string.format("%s %.0f", new, i / 60))
		end
	end
	return table.concat(out, ", "), lying
end
local function same(name, want, ...)
	local got = play(...)
	check(name, got == want, got)
end
same("no crew: it stays", "Home", "Home", false, {}, 20)
same("a crew goes aboard", "Home, Out 5, Away 9", "Home", false, { { 5, 0, true } }, 20)
same("a crate comes, it leaves again", "Away, In 5, Drop 8, Home 9, Out 10, Away 14", "Away", false, { { 5, 1, true } }, 30)
same("the hold is full: it stays", "Away, In 5, Drop 8, Home 9", "Away", false, { { 5, 1, false } }, 30)
same("the crew goes off: it comes back empty", "Away, In 5, Home 8", "Away", false, { { 5, 0, false } }, 30)
same("a crate while it still leaves", "Home, Out 5, Away 9, In 9, Drop 12, Home 13, Out 14, Away 18", "Home", false, { { 5, 0, true }, { 6, 1, true } }, 30)
same("reduced motion", "Away, In 5, Drop 6, Home 6, Out 7, Away 8", "Away", true, { { 5, 1, true } }, 30)
local function at(act, u) return string.format("%.1f %.1f %.1f", M.Way(act, u)) end
check("it leaves from the berth", at("Out", 0) == "0.0 0.0 -0.0", at("Out", 0))
check("it arrives in the berth", at("In", 1) == "-0.0 0.0 0.0", at("In", 1))
local low, last = 1e9, -1
for i = 1, 100 do
	local _, y = M.Way("Out", i / 100)
	low, last = math.min(low, y - last), y
end
check("it only climbs", low > 0, low)
if bad > 0 then error("failed: " .. bad) end
"""


def main():
    src = (ROOT / "src/client/Flight/AirshipDock.luau").read_text(encoding="utf-8").replace("--!strict", "", 1)
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "play.luau"
        f.write_text("--!nocheck\n" + STUBS + "local function Module()\n" + src + "\nend\n" + PLAY, encoding="utf-8")
        run = subprocess.run([str(ROOT.parents[1] / "Vendor/luau/luau.exe"), str(f)], capture_output=True, text=True)
    print(run.stdout + run.stderr[-600:])
    return run.returncode


if __name__ == "__main__":
    sys.exit(main())
