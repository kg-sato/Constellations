"""Do the pets of a pen go about without touching each other? The game's own PetsConfig.PenScales and Pets/PenWalk on this PC, without Studio.
    python tools/pen_check.py [plan=<png>]
Packs pens of real creatures (every section, the ten largest, mixed ones, pens of a few), lets them roam for twenty minutes and looks four times a
second: does a box (PenWalk.TIGHT of it) touch another one or the fence, also when a resting one turns as far as it may, do more than three move at
once, do two fly through each other. Prints one line a pen: the drawing factor, how many pets have a way, how far it is, how much of the time somebody
moves, how often each goes. Exit code 1 when something touches. plan = the places as a picture."""
import json
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import econ_local as E  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
BODIES = (ROOT / "src/client/Pets/Bodies.luau").read_text(encoding="utf-8")


def creatures():
    """Id -> width, length, height at size Normal, and whether it walks (as PetGait.New decides it)"""
    got = {}
    for f in (ROOT / "assets/models/Beasts").glob("*.json"):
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
        got[d["id"]] = (box[0], box[2], box[1], bool(ground))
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
                "the top ones": ["SunScarab", "SirenManatee", "RadiantLlama", "NebulaDragon", "LunarWolf", "MagmaHound", "CosmicLion", "StarHamster", "GoldenRobin", "PrismFox"]})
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
		W.Seat(ws[i], places[i], places, if p.Ground then 0 else sky, "x")
	end
	local all = W.Pen(1, ws)
	local t0, longest = os.clock(), 0
	while true do local t = os.clock() local done = W.Ready(all) longest = math.max(longest, os.clock() - t) if done then break end end
	local touch, most, some, trips, fast, glory, glories, who = 0, 0, 0, 0, 0, 0, 0, ""
	local was, far, first = {}, 0, 5e8
	for tick = 0, 4800 do
		local t = first + tick * 0.25
		local moving, own, boxes = 0, 0, {}
		for i, w in ws do
			W.At(w, t)
			local go = w.moving and w.walked > 0.01 and w.walked < w.dist - 0.01
			moving += if go then 1 else 0
			own += if W.Glory(w) then 1 else 0
			if was[i] then
				local d = math.sqrt((w.x - was[i][1]) ^ 2 + (w.z - was[i][2]) ^ 2)
				fast = math.max(fast, d * 4)
				if go and not was[i][3] then trips += 1 end
			end
			was[i] = { w.x, w.z, go }
			far = math.max(far, math.sqrt((w.x - w.homeX) ^ 2 + (w.z - w.homeZ) ^ 2))
			for _, e in if go or w.turn < 0.01 or w.moving then { 0 } else { 0, w.turn, -w.turn } do
				local y = w.base + e
				if w.lift > 0 then y = w.face or 0 end
				table.insert(boxes, { i = i, x = w.x, z = w.z, y = y, w = w.hw, l = w.hl, up = w.lift > 0.5 * sky, turned = e ~= 0, still = w.lift > 0 and w.lift <= 0.5 * sky })
			end
		end
		most, some = math.max(most, moving), some + if moving > 0 then 1 else 0
		glory, glories = math.max(glory, own), glories + own
		for x, a in boxes do
			for y = x + 1, #boxes do
				local b = boxes[y]
				if a.i ~= b.i and a.up == b.up and hit(a, b) then
					touch += 1
					if #who < 200 then who ..= string.format(" %s-%s@%.1f", pets[a.i].Species, pets[b.i].Species, t - first) end
				end
			end
		end
	end
	local can, sum = 0, 0
	for _, w in ws do can += if #w.trips > 0 then 1 else 0 if w.trips[1] and not w.trips[1].fly then sum = math.max(sum, w.trips[1].far) end end
	local row = {}
	for i, p in ipairs(pets) do local q = places[i] table.insert(row, string.format("%s;%.2f;%.2f;%.2f;%.2f;%.1f", p.Species, q.X, q.Z, q.W, q.L, if ws[i].trips[1] then ws[i].trips[1].far else 0)) end
	table.insert(out, string.format("%s: factor %.2f, %d of %d have a way, farthest walk %.1f, somebody moves %.0f%%, at most %d at once, each one every %.0f s, top speed %.1f, own shows %d at once every %.0f s, slowest search %.1f ms, touching %d%s|%s",
		pen.name, drawn[1], can, #pets, sum, 100 * some / 4801, most, 1200 * #pets / math.max(1, trips), fast, glory, 1200 / math.max(0.001, glories / 24), longest * 1000, touch, who, table.concat(row, ",")))
end
return "SIM\n" .. table.concat(out, "\n")"""


def main():
    dims = creatures()
    tops = {"SunScarab", "RadiantLlama", "SirenManatee"}
    lua = "local pens={" + ",".join("{name=%r,%s}" % (n, ",".join('{Species=%r,Scale=1,Slot=%d,W=%.3f,L=%.3f,H=%.3f,Ground=%s,Top=%s,Speed=%.2f}' % (
        p, i + 1, *dims[p][:3], str(dims[p][3]).lower(), str(p in tops).lower(), 3 + 0.3 * dims[p][2]) for i, p in enumerate(v))) for n, v in pens(dims).items()) + "}\n"
    walk = re.sub(r"(?m)^export type ", "type ", (ROOT / "src/client/Pets/PenWalk.luau").read_text(encoding="utf-8").replace("--!strict", ""))
    said = E.run('local PetsConfig=require(game:GetService("ReplicatedStorage").Config.PetsConfig)\n' + lua + "local W=(function()\n" + walk + "\nend)()\n" + SIM)
    rows = [x.split("|") for x in said.strip().splitlines() if "|" in x]
    for head, _ in rows:
        print(head)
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
    sys.exit(1 if any(not h.split(", touching ")[1].startswith("0") for h, _ in rows) else 0)


if __name__ == "__main__":
    main()
