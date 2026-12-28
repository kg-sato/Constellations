"""Films how the creatures walk, turn, stand and fly, on this PC, without Studio: the game's own pose code (src/client/Pets, the poseRig of
PetVisualController) moves the models of assets/models/Beasts, Blender draws them.
    python tools/gait_film.py <Id ...|all> [as=<name>] [rev=<git revision>] [side|front] [still] [secs=<from>,<to>] [frames=<n>]
rev = the code as it was then (to see before beside after). Each creature stands, sets out, walks, turns, stops; one that flies takes off, flies a bend
and lands. Writes qa/gait/<name>_<Id>_<view>.mp4 and <name>_<Id>.jpg (twelve moments of each view); still = no films, only the pictures.
Without Ids but with check: every creature, no pictures: does a foot slide or go into the ground, is a number broken, how long does a step of the code take."""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import econ_local as E  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "gait"
PETS = "src/client/Pets/"
MODULES = ("Bodies", "WingFolds", "PetGait", "PetBody")          # in the order in which they need each other


def code(path, rev):
    if rev:
        r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, cwd=ROOT)
        return r.stdout.decode("utf-8") if r.returncode == 0 else None
    f = ROOT / path
    return f.read_text(encoding="utf-8") if f.exists() else None


def plain(text):
    return re.sub(r"(?m)^export type ", "type ", text.replace("--!strict", "").replace("\r\n", "\n"))


def engine(rev):
    """the modules and poseRig as one piece of Luau"""
    out = (ROOT / "tools" / "gait_mock.luau").read_text(encoding="utf-8") + "\n"
    for m in MODULES:
        t = code(PETS + m + ".luau", rev)
        if t:
            out += f"do local s=inst('ModuleScript','{m}') s.Parent=pets local script=s MODS.{m}=(function()\n{plain(t)}\nend)() end\n"
    pvc = plain(code("src/client/PetVisualController.luau", rev))
    a, z = pvc.index("local IDENT = CFrame.new()\n"), pvc.index("-- Day 21 (qa/canvas/15-pet-animations): the life layer's pose")
    pose = re.sub(r"PetGait\.Limb|\bRig\b", "any", pvc[a:z])
    return out + ("local PetGait, PetBody, ctx, PetStyles, moveParts, moveCFs = MODS.PetGait, MODS.PetBody, nil, nil, {}, {}\n" + pose)


RUN = r"""
local function rigOf(id, high, list)
	local parts, offsets, byName, jointOf, at = {}, {}, {}, {}, { SpeciesId = id }
	for i, p in list do
		parts[i] = { Name = p[1], Size = Vector3.new(table.unpack(p[4])), Transparency = 0, Kind = p[3], GetAttribute = function(s, k) return ({ Kind = p[3], Motion = p[2], JointParent = p[6] })[k] end }
		offsets[i] = CFrame.new(table.unpack(p[5])) byName[p[1]] = i
	end
	local joints, depth = {}, {}
	for i, p in list do
		local at = Vector3.new(table.unpack(p[7]))
		jointOf[i] = { i = i, p = at, q = CFrame.new(-at), motion = p[2], side = if at.X >= 0 then 1 else -1, k = i, role = 0, lag = 0 }
	end
	for i, j in jointOf do
		local up = byName[list[i][6]]
		j.parent = if up and up ~= i then up else nil
		table.insert(joints, j)
	end
	for _, j in joints do
		local n, cur = 0, j
		while cur.parent and n < 16 do n += 1 cur = jointOf[cur.parent] end
		depth[j] = n j.lag = 0.35 * math.max(0, n - 1)
		j.flat = j.motion == "slither" and (not j.parent or jointOf[j.parent].motion ~= "slither")
	end
	table.sort(joints, function(a, b) return if depth[a] ~= depth[b] then depth[a] < depth[b] else a.i < b.i end)
	local gait = PetGait.New(id, high, jointOf, parts, offsets)
	local rig = { model = at, parts = parts, offsets = offsets, moving = {}, phase = 3, joints = joints, deltas = {}, h = high, gait = gait, root = 0 }
	if gait.legs == 0 and gait.home == "ground" then rig.sizes = {} for i, p in parts do rig.sizes[i] = p.Size end end
	if PetBody then rig.body, rig.bodyAt = PetBody.New(id, rig, 7), 0 end
	return rig
end
local function ramp(t, x, y) return math.clamp((t - x) / (y - x), 0, 1) end
local function film(id, high, list, each)
	local rig = rigOf(id, high, list)
	local a = rig.gait
	local ground, hover = a.home == "ground", a.home == "hover"
	local flies = not ground and not hover
	local long, v = if flies then 15 else 9, PetGait.Speed(a, false)
	local dt, cf, air = 1 / 60, CFrame.new(), if hover then 1 else 0
	local wings = false for _, p in list do wings = wings or p[1] == "WingL" end
	if ground and wings then flies = false end
	for f = 1, math.floor(long * 60) do
		local t = f * dt CLOCK = t
		local go = ramp(t, 1.6, 2) - ramp(t, 6.8, 7.2)
		local turn = -(ramp(t, 4.6, 4.9) - ramp(t, 6, 6.3)) * math.rad(62) * dt
		if flies then
			air = ramp(t, 8.8, 9.6) - ramp(t, 13, 13.8)
			go += (ramp(t, 9.4, 10.2) - ramp(t, 12.4, 13.2)) * 1.6
			turn += (ramp(t, 10.6, 11) - ramp(t, 11.8, 12.2)) * math.rad(60) * dt
		end
		cf = cf * CFrame.Angles(0, turn, 0) * CFrame.new(0, 0, -go * v * dt)
		a.ds, a.dyaw, a.fast, a.air = go * v * dt, turn, false, air
		table.clear(moveParts) table.clear(moveCFs)
		local lift = CFrame.new(0, if flies then 0.6 * high * a.air * a.air * (3 - 2 * a.air) elseif hover then 0.25 * high else 0, 0)
		poseRig(rig, lift * cf, PetGait.Step(a, dt, t, nil))
		each(f, t, rig, lift * cf, go * v)
	end
end
"""
SHOOT = RUN + r"""
local n = function(x) return string.format("%.4g", x) end
for _, c in LIST do
	film(c[1], c[2], c[3], function(f, t, rig, cf)
		if f % 4 ~= 0 then return end
		local row = { "F", c[1], n(cf.p.X), n(cf.p.Y), n(cf.p.Z) }
		for i, p in rig.parts do
			local d = moveCFs[i] * rig.offsets[i]:Inverse()
			local s = if rig.sizes then p.Size.Y / rig.sizes[i].Y else 1
			table.insert(row, table.concat({ n(d.p.X), n(d.p.Y), n(d.p.Z), n(d.r[1]), n(d.r[2]), n(d.r[3]), n(d.r[4]), n(d.r[5]), n(d.r[6]), n(d.r[7]), n(d.r[8]), n(d.r[9]), n(s) }, ","))
		end
		print(table.concat(row, " "))
	end)
end"""


CHECK = RUN + r"""
local real = REALCLOCK
for _, c in LIST do
	local last, slip, low, high, bad, most, steps = {}, 0, 0, 0, false, 0, 0
	local spent = real()
	film(c[1], c[2], c[3], function(f, t, rig, cf, v)
		local a = rig.gait
		for i in rig.parts do
			local p = moveCFs[i].p
			if p.X ~= p.X or p.Magnitude > 1e4 then bad = true end
			most = math.max(most, (moveCFs[i].p - (cf * rig.offsets[i]).p).Magnitude / c[2])
		end
		for _, l in a.limbs do
			local i = l.lo or l.up
			local p = moveCFs[i] * rig.offsets[i]:Inverse() * Vector3.new(l.fx, l.fy, l.fz)
			local down = a.air == 0 and a.w >= 1 and v > 0 and math.abs(a.turn) < 0.05 and l.q < a.g.duty and not a.g.hop
			if down and last[l] then
				local s = Vector3.new(p.X - last[l].X, 0, p.Z - last[l].Z).Magnitude * 60 / v
				slip += s steps += 1
				low, high = math.min(low, (p.Y - l.wy) / c[2]), math.max(high, (p.Y - l.wy) / c[2])
			end
			last[l] = if down then p else nil
		end
	end)
	print(string.format("R %s %.3f %.3f %.3f %s %.2f %.1f", c[1], slip / math.max(steps, 1), low, high, tostring(bad), most, (real() - spent) * 1e6 / (if c.long then 1 else 1)))
end"""


def creature(pid):
    d = json.loads((ROOT / "assets/models/Beasts" / f"{pid}.json").read_text(encoding="utf-8"))
    k = d["game_height"] / d["height"]
    row = lambda v: "{" + ",".join("%.4f" % (x * k) for x in v) + "}"                    # noqa: E731
    parts = ",".join('{"%s","%s","%s",%s,%s,"%s",%s}' % (p["name"], p["motion"], p["kind"], row(p["bbox_size_roblox"]), row(p["bbox_center_roblox"]), p["parent"] or "", row(p["pivot_roblox"])) for p in d["parts"])
    return '{"%s",%g,{%s}}' % (pid, d["game_height"], parts), [p["name"] for p in d["parts"]]


def luau(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8", newline="\n")
    f.write(text)
    f.close()
    r = subprocess.run([str(E.LUAU), "-O2", f.name], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        line = re.search(r"\.luau:(\d+)", r.stderr)
        near = text.splitlines()[int(line[1]) - 2:int(line[1]) + 1] if line else []
        sys.exit("STOPPED " + r.stderr[-700:] + "\n" + "\n".join(near))
    pathlib.Path(f.name).unlink()
    return r.stdout


def shoot(pid, name, rev, views, flags):
    row, names = creature(pid)
    said = luau(engine(rev) + "local LIST = {" + row + "}\n" + SHOOT)
    data = pathlib.Path(tempfile.gettempdir()) / f"gait_{name}_{pid}.txt"
    data.write_text(" ".join(names) + "\n" + said, encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools/art/turn.py"), str(ROOT / "tools/art/gait_render.py"), pid, str(data), str(OUT), name, ",".join(views), *flags], capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = [x for x in r.stdout.splitlines() if x.startswith("STRIP")]
    print(ok[0] if ok else pid + " FAILED " + (r.stdout + r.stderr)[-900:], flush=True)
    data.unlink(missing_ok=True)


def main():
    args = sys.argv[1:]
    opt = dict(a.split("=", 1) for a in args if "=" in a)
    word = {a for a in args if a in ("side", "front", "still", "check", "all")}
    pets = [a for a in args if "=" not in a and a not in word]
    if "all" in word or "check" in word and not pets:
        pets = sorted(p.stem for p in (ROOT / "assets/models/Beasts").glob("*.json") if "parts" in json.loads(p.read_text(encoding="utf-8")) and not p.stem.startswith("WinterEgg"))
    if not pets:
        sys.exit(__doc__)
    if "check" in word:
        def one(p):
            return luau("REALCLOCK = os.clock\n" + engine(opt.get("rev")) + "local LIST = {" + creature(p)[0] + "}\n" + CHECK).split()[1:]
        with ThreadPoolExecutor(8) as pool:
            rows = list(pool.map(one, pets))
        print("creature, slide of a planted foot (share of its speed), lowest and highest it stands (heights), broken, farthest a part goes from its place (heights)")
        for r in sorted(rows, key=lambda r: -float(r[1])):
            wrong = float(r[1]) > .12 or float(r[2]) < -.02 or r[4] == "true" or float(r[5]) > 1.2
            if wrong or sys.argv[-1] == "all":
                print("LOOK AT" if wrong else "ok", *r[:6])
        print(sum(1 for r in rows if float(r[1]) <= .12), "of", len(rows), "stand firm")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    views = [v for v in ("side", "front") if v in word] or ["side", "front"]
    flags = (["still"] if "still" in word else []) + [f"{k}={v}" for k, v in opt.items() if k in ("secs", "frames")]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda p: shoot(p, opt.get("as", "now"), opt.get("rev"), views, flags), pets))


if __name__ == "__main__":
    main()
