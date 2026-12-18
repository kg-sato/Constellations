"""Coordinator only (Edit, also works while a Play session runs): a top-down picture of the hub as it is BUILT, drawn
from the parts in the place (position, size, rotation, colour), highest part last. It shows the real layout and colours
without a Studio capture; meshes (fences, the island, the chest) are left out.
    python tools/hub_topdown.py [out.png]      (default: qa/d19_hub/built_topdown.png)"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "qa" / "d19_hub" / "built_topdown.png"
LUAU = r'''
local out = {}
for _, rootName in { "HubIsland", "Plots" } do
	local root = workspace:FindFirstChild(rootName)
	for _, d in (if root then root:GetDescendants() else {}) do
		if (d:IsA("Part") or d:IsA("WedgePart")) and d.Transparency < 0.9 and d.Name ~= "Guard" then
			local cf, s = d.CFrame, d.Size / 2
			local pts, top = {}, -math.huge
			for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
				local p = cf * Vector3.new(sx * s.X, sy * s.Y, sz * s.Z)
				top = math.max(top, p.Y)
				table.insert(pts, string.format("%.2f,%.2f", p.X, p.Z))
			end end end
			local c = d.Color
			local round = d:IsA("Part") and d.Shape == Enum.PartType.Cylinder and math.abs(cf.RightVector.Y) > 0.9
			table.insert(out, string.format("%.2f|%d,%d,%d|%s|%s|%.2f,%.2f,%.2f", top, c.R * 255, c.G * 255, c.B * 255, if round then "c" else "p", table.concat(pts, ";"), cf.X, cf.Z, s.Y))
		end
	end
end
return table.concat(out, "\n")
'''


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return half(pts) + half(pts[::-1])


def main():
    rows = [r for r in studio.run(LUAU).splitlines() if r.count("|") == 4]
    k, pad = 6, 20  # px per stud; floor x -100..100, z -110..90
    img = Image.new("RGB", (200 * k + 2 * pad, 200 * k + 2 * pad), (126, 182, 232))
    dr = ImageDraw.Draw(img)
    px = lambda x, z: (pad + (x + 100) * k, pad + (z + 110) * k)
    parts = []
    for r in rows:
        top, col, kind, pts, mid = r.split("|")
        parts.append((float(top), tuple(int(v) for v in col.split(",")), kind, [tuple(float(v) for v in p.split(",")) for p in pts.split(";")], [float(v) for v in mid.split(",")]))
    for top, col, kind, pts, mid in sorted(parts, key=lambda p: p[0]):
        edge = tuple(int(c * 0.72) for c in col)
        if kind == "c":  # an upright cylinder: its footprint is a disc (half the hull's X span)
            rad = (max(p[0] for p in pts) - min(p[0] for p in pts)) / 2
            x, z = px(mid[0], mid[1])
            dr.ellipse([x - rad * k, z - rad * k, x + rad * k, z + rad * k], fill=col, outline=edge)
        else:
            dr.polygon([px(*p) for p in hull(pts)], fill=col, outline=edge)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT)
    print(f"{len(parts)} parts -> {OUT}")


if __name__ == "__main__":
    main()
