"""Do the pets of a pen wander about as in other games? The game's own PetsConfig.PenScales and Pets/PenWalk on this PC, without Studio.
    python tools/pen_check.py [plan=<png>]
Packs pens of real creatures (every section, the ten largest, mixed ones, pens of a few), lets them wander for twenty minutes and looks four times a
second. Prints one line a pen: the drawing factor, how much of the pen they cover, how many walk at once on average, how often each sets out, how far it
goes, how much of the pen it has seen (of 16 fields), how long the longest stood still, how often two boxes lie in each other. Exit code 1 when one stands
for more than a minute, sees less than a quarter of the pen, or leaves it. plan = the places as a picture.
Then the same pens for ten minutes with what the game does to the plan (posePen's turns and crowd of PetVisualController, cut out of the script): everybody
turns to the player at the gate, who walks through the pen once a minute. Two boxes may brush for a moment; exit code 1 when they stay in each other."""
import json
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import creature_bones  # noqa: E402
import econ_local as E  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
BODIES = (ROOT / "src/client/Pets/Bodies.luau").read_text(encoding="utf-8")


def creatures():
    """Id -> width, length, height at size Normal, whether it walks (as PetGait.New decides it), and where it is at home (ground, air, both, hover)"""
    got = {}
    for f in creature_bones.GAME.glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        if "parts" not in d:
            continue
        k, box = d["game_height"] / d["height"], []
        for i in range(3):
            lo = min(p["bbox_center_roblox"][i] - p["bbox_size_roblox"][i] / 2 for p in d["parts"])
            hi = max(p["bbox_center_roblox"][i] + p["bbox_size_roblox"][i] / 2 for p in d["parts"])
            box.append((hi - lo) * k)
        names = {p["name"] for p in d["parts"]}
        home = re.search(r'(?m)^\t%s = \{ "\w+", "(\w+)"' % d["id"], BODIES)
        legs = any(n.startswith("Leg") for n in names)
        ground = home and home[1] == "ground" or legs and not {"WingL", "WingFL"} & names
        got[d["id"]] = (box[0], box[2], box[1], bool(ground), "ground" if ground else home[1] if home else "both")
    return got


def pens(dims):
    got = {}
    for m in re.finditer(r'Id = "(\w+)", Name = "[^"]+", Rarity = "(\w+)", Section = (\d+)', CONFIG):
        if m[1] in dims:
            got.setdefault("section " + m[3], []).append(m[1])
    got = {n: v[:10] for n, v in got.items()}
    walkers = sorted((i for i in dims if dims[i][3]), key=lambda i: -dims[i][0] * dims[i][1])
    big = sorted(dims, key=lambda i: -dims[i][0] * dims[i][1])
    got.update({"ten largest": big[:10], "ten largest walkers": walkers[:10], "one": ["CosmicLion"], "three": ["NebulaDragon", "SkyChick", "MagmaHound"], "four": ["SkyChick", "CloudSlime", "PrismFox", "CoilSnail"],
                "the top ones": ["SunScarab", "SirenManatee", "RadiantLlama", "NebulaDragon", "LunarWolf", "MagmaHound", "CosmicLion", "StarHamster", "GoldenRobin", "PrismFox"],
                "both dragons": ["MarbleCerberus", "SaucerSquid", "NebulaDragon", "LunarWolf", "StormDragon", "SkyUnicorn"]})       # 28 December: they stayed in each other for a minute
    random.seed(4)
    for i in range(8):
        got["mixed %d" % i] = random.sample(sorted(dims), 10)
    return got


SIM = r"""
local P, K, out = PetsConfig, W.TIGHT, {}
local function hit(a, b) -- two turned boxes
	local dx, dz = b.x - a.x, b.z - a.z
	for _, y in { a.y, b.y } do
		local c, s = math.cos(y), math.sin(y)
		for _, v in { { c, -s }, { s, c } } do
			local r = 0
			for _, q in { a, b } do
				local qc, qs = math.cos(q.y), math.sin(q.y)
				r += K * q.w * math.abs(v[1] * qc - v[2] * qs) + K * q.l * math.abs(v[1] * qs + v[2] * qc)
			end
			if math.abs(dx * v[1] + dz * v[2]) >= r - 0.02 then return false end
		end
	end
	return true
end
for _, pen in pens do
	local pets, sky = {}, 0
	for i, p in pen do if type(i) == "number" then pets[i] = p end end
	local drawn, places = P.PenScales(pets)
	for i, p in pets do sky = math.max(sky, p.H * drawn[i] + 1) end
	local ws = {}
	for i, p in ipairs(pets) do
		ws[i] = W.New(1, i, p.Species, math.max(places[i].W, places[i].L) / 2, p.Speed, 14, 0)
		ws[i].top = if p.Top then 0 else nil
		W.Seat(ws[i], places[i], if p.Ground then 0 else sky, "x")
	end
	local all = W.Pen(1, ws)
	local walking, trips, far, touch, out_, still, seen, was, area, slow, glory = 0, 0, 0, 0, 0, 0, {}, {}, 0, 0, 0
	for i, w in ws do seen[i], was[i], area = {}, { w.x, w.z, false, 0 }, area + 4 * w.hw * w.hl end
	for tick = 0, 4800 do
		local t, own = 5e8 + tick * 0.25, 0
		for i, w in ws do
			local c = os.clock()
			W.At(w, t)
			slow = math.max(slow, os.clock() - c)
			own += if W.Glory(w) then 1 else 0
			local go, q = w.moving, was[i]
			walking += if go then 1 else 0
			if go and not q[3] then trips += 1 far += w.dist end
			q[3], q[4] = go, if go then 0 else q[4] + 0.25
			still = math.max(still, q[4])
			seen[i][math.clamp(math.floor((w.x + 16) / 8), 0, 3) * 4 + math.clamp(math.floor((w.z + 16) / 8), 0, 3)] = true
			if math.abs(w.x) > 16.6 or math.abs(w.z) > 16.6 then out_ += 1 end
			for j = i + 1, #ws do
				local o = ws[j]
				if (w.lift > 0.5 * sky) == (o.lift > 0.5 * sky) and hit({ x = w.x, z = w.z, y = w.yaw, w = w.hw, l = w.hl }, { x = o.x, z = o.z, y = o.yaw, w = o.hw, l = o.hl }) then touch += 1 end
			end
		end
		glory = math.max(glory, own)
	end
	local least = 16
	for _, f in seen do local n = 0 for _ in f do n += 1 end least = math.min(least, n) end
	local row = {}
	for i, p in ipairs(pets) do local q = places[i] table.insert(row, string.format("%s;%.2f;%.2f;%.2f;%.2f;%.1f", p.Species, q.X, q.Z, q.W, q.L, 0)) end
	local pairs_ = math.max(1, #ws * (#ws - 1) / 2)
	table.insert(out, string.format("%s: factor %.2f, covers %.0f%%, %.1f of %d walk at once, each every %.0f s and %.0f studs far, sees at least %d of 16 fields, stands %.0f s at most, in each other %.1f%% of the time, own shows %d at once, slowest plan %.1f ms, outside %d%s|%s",
		pen.name, drawn[1], 100 * area / 1156, walking / 4801, #pets, 1200 * #pets / math.max(1, trips), far / math.max(1, trips), least, still, 100 * touch / 4801 / pairs_, glory, slow * 1000, out_,
		if (still > 60 or least < 4 or out_ > 0) and #ws > 1 then " FAULT" else "", table.concat(row, ",")))
end
return "SIM\n" .. table.concat(out, "\n")"""

# what PetVisualController makes of the plan; PIECES = its crowd and posePen up to where the pet stands
LIVE = r"""
type Display = any
local PenWalk, plotPets, penCtx, MAN = W, {}, { mates = {} }, nil
local PetGait = { Stride = function() return 3 end }
local FRAME = setmetatable({ PointToObjectSpace = function(_, q) return q end }, { __mul = function(_, v) return v end })
local function nearPlayer(at, range)
	return if MAN and (MAN - at).Magnitude < range then { Position = MAN } else nil
end
local PetPenLife = { Step = function(d) -- a rest shows its front, about to the player at the gate
	local w = d.walk
	if w.moving and w.walked < w.dist - 0.01 then
		d.out = nil
		return 0, 0, nil
	end
	d.out = d.out or math.atan2(d.x - 5, d.z + 21) + (W.Rnd(w.seed, w.n, 13) - 0.5) * 1.5
	return 0, 0, d.out
end }
PIECES
local function deep(a, b) -- how far two turned boxes are in each other
	local least = math.huge
	for _, yaw in { a.yaw, b.yaw } do
		local c, s = math.cos(yaw), math.sin(yaw)
		for _, v in { { c, -s }, { s, c } } do
			least = math.min(least, W.TIGHT * (reach(a, v[1], v[2]) + reach(b, v[1], v[2])) - math.abs((a.x - b.x) * v[1] + (a.z - b.z) * v[2]))
		end
	end
	return least
end
local out, DT = {}, 1 / 30
for _, pen in pens do
	local pets, sky, ds, ws = {}, 0, {}, {}
	for i, p in pen do if type(i) == "number" then pets[i] = p end end
	local drawn, places = PetsConfig.PenScales(pets)
	for i, p in pets do sky = math.max(sky, p.H * drawn[i] + 1) end
	for i, p in ipairs(pets) do
		local w, at = W.New(1, i, p.Species, math.max(places[i].W, places[i].L) / 2, p.Speed, 14, 0), places[i]
		W.Seat(w, at, if p.Ground then 0 else sky, "x")
		ws[i] = w
		ds[i] = { rig = { h = p.H * drawn[i], gait = { home = p.Home, air = if p.Home == "air" or p.Home == "hover" then 1 else 0 } }, plot = 1, walk = w, species = p.Species, life = { d = { y = 0 }, k = 1 }, place = true, frame = FRAME,
			alt = (2.2 + 2.3 * W.Rnd(w.seed, 0, 8)) * math.sqrt(drawn[i]), n = -1, walked = 0, x = at.X, z = at.Z, gx = 0, gz = 0, px = 0, pz = 0, over = 0, yaw = 0, up = 0, sp = 0, away = 0, near = true, lifeOn = true,
			pl = { travel = 0, side = false, held = false } }
		ground(ds[i])
	end
	local all = W.Pen(1, ws)
	plotPets[1] = ds
	local since, worst, longest, who = {}, 0, 0, ""
	for f = 1, 30 * 600 do
		local t = f * DT
		local v = t % 60
		MAN = if v < 12 then Vector3.new(14 * math.sin(0.9 * v), 2, -14 + 28 * math.abs(math.sin(0.35 * v))) else nil
		for _, d in ds do step(d, t, 5e8 + t, DT, false, true, true) end
		for i, a in ds do
			for j = i + 1, #ds do
				local b, key = ds[j], i * 100 + j
				local q = if v > 20 and a.up < b.up + 0.9 * b.rig.h and b.up < a.up + 0.9 * a.rig.h then deep(a, b) else 0
				since[key] = if q > 0.6 then since[key] or t else nil
				worst = math.max(worst, q)
				if since[key] and t - since[key] > longest then
					longest, who = t - since[key], a.species .. "-" .. b.species
				end
			end
		end
	end
	table.insert(out, string.format("%s: in the game two stay in each other (deeper than 0.6 studs) for %.1f s at most, up to %.1f studs %s", pen.name, longest, worst, who))
end
return "SIM\n" .. table.concat(out, "\n")"""


def pieces():
    """the crowd, and posePen from its walk to where the pet stands, as the function step"""
    t = (ROOT / "src/client/PetVisualController.luau").read_text(encoding="utf-8")
    crowd = t[t.index("local CROWD, EDGE, BIG"):]
    crowd = crowd[:crowd.index("\nend\n", crowd.index("local function crowd(")) + 5]
    pose = t[t.index("local function posePen("):]
    pose = pose[pose.index("\tlocal ox, oz = d.x, d.z\n"):pose.index("\tground(d)\n")]
    return crowd + "local function step(d, now, server, dt, reduced, live, seen)\n\tlocal rig, w = d.rig, d.walk\n\tlocal a, st = rig.gait, rig.style\n" + pose + "\tground(d)\nend\n"


def main():
    dims = creatures()
    tops = {"SunScarab", "RadiantLlama", "SirenManatee"}
    lua = "local pens={" + ",".join("{name=%r,%s}" % (n, ",".join('{Species=%r,Scale=1,Slot=%d,W=%.3f,L=%.3f,H=%.3f,Ground=%s,Home=%r,Top=%s,Speed=%.2f}' % (
        p, i + 1, *dims[p][:3], str(dims[p][3]).lower(), dims[p][4], str(p in tops).lower(), 3 + 0.3 * dims[p][2]) for i, p in enumerate(v))) for n, v in pens(dims).items()) + "}\n"
    walk = re.sub(r"(?m)^export type ", "type ", (ROOT / "src/client/Pets/PenWalk.luau").read_text(encoding="utf-8").replace("--!strict", ""))
    head = 'local PetsConfig=require(game:GetService("ReplicatedStorage").Config.PetsConfig)\n' + lua + "local W=(function()\n" + walk + "\nend)()\n"
    said, lived = E.many([head + SIM, head + LIVE.replace("PIECES", pieces())])
    rows = [x.split("|") for x in said.strip().splitlines() if "|" in x]
    for head, _ in rows:
        print(head)
    stay = re.findall(r"(?m)^(.*?: in the game .* (?:\(.*?\) )?for ([\d.]+) s .*)$", lived)
    for row, _ in stay:
        print(row)
    plan = [a[5:] for a in sys.argv[1:] if a.startswith("plan=")]
    if plan:
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (7 * 300, -(-len(rows) // 7) * 330), (90, 170, 80))
        dr = ImageDraw.Draw(im)
        for n, (head, body) in enumerate(rows):
            ox, oy = n % 7 * 300, n // 7 * 330
            dr.rectangle([ox + 14, oy + 20, ox + 286, oy + 292], outline=(200, 40, 40))
            dr.text((ox + 16, oy + 4), head[:44], fill=(255, 255, 255))
            for c in body.split(","):
                i, *v = c.split(";")
                x, z, w, q, far = map(float, v)
                x, y = ox + 150 + x * 8, oy + 156 - z * 8
                dr.rectangle([x - w * 4, y - q * 4, x + w * 4, y + q * 4], fill=(240, 230, 200), outline=(0, 0, 0))
                dr.text((x - w * 4 + 2, y - 6), "%s %.0f" % (i[:9], far), fill=(0, 0, 0))
        im.save(plan[0])
    sys.exit(1 if any(h.endswith("FAULT") for h, _ in rows) or not stay or any(float(s) > 1 for _, s in stay) else 0)


if __name__ == "__main__":
    main()
