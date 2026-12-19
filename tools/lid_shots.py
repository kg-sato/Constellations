"""lid_shots (Day 21): Studio Edit-mode close-ups of pets' eyes, open and with their eyelids shown, for the canvas.

    python tools/lid_shots.py [Id ...]        (default: nine pets from Common to Secret, of different body types)

Clones each ReplicatedStorage.Assets.Pets template four times into Workspace.QA_Lids, far from the world (the lineup
spot of tools/gates/lineup.luau): front and turned 35 degrees, each once as installed (lids hidden) and once with its
lids shown. Showing them is a test pose on these clones only (Transparency 0), never shipping code. Each pair is shot
from the front and the shots are composed into qa/canvas/15-pet-animations/v1-lids-front.jpg and v1-lids-turned.jpg,
each with its canvas card (.json). QA_Lids is removed and the editor camera's field of view put back afterwards, also
when a shot fails. Studio must not be in Play."""
import json, math, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "canvas" / "15-pet-animations"
TMP = ROOT / "qa" / "shots"
PICK = ["SkyChick", "CloudSlime", "OrbitDrone", "StarclawCrab", "PiscesTwins", "AstroCat", "LoomSpider", "StarhopKangaroo",
        "MarbleCerberus"]
TURN = 35
FOV = 24      # degrees, set on the editor camera for the shots and put back afterwards

STAGE = r"""
local ids = game:GetService("HttpService"):JSONDecode(__IDS__)
local old = workspace:FindFirstChild("QA_Lids")
if old then old:Destroy() end
-- a narrow lens from farther away, so both copies are seen from nearly the same angle; the editor's own comes back after
local cam = workspace.CurrentCamera
local fov = workspace:GetAttribute("QALidsFov")
if #ids == 0 then
	if fov then
		cam.FieldOfView = fov
		workspace:SetAttribute("QALidsFov", nil)
	end
	return "cleared"
end
if not fov then
	workspace:SetAttribute("QALidsFov", cam.FieldOfView)
end
cam.FieldOfView = __FOV__
local pets = game:GetService("ReplicatedStorage").Assets.Pets
local root = Instance.new("Model")
root.Name = "QA_Lids"
local function slab(size, cf)
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.CFrame, p.Material = true, size, cf, Enum.Material.SmoothPlastic
	p.Color = Color3.fromRGB(226, 232, 242)
	p.Parent = root
end
local out = {}
for i, id in ids do
	local src = assert(pets:FindFirstChild(id), "no template " .. id)
	local _, size = src:GetBoundingBox()
	local gap = math.max(size.X, size.Z) + 1.2
	local x0 = (i - 1) * 80
	slab(Vector3.new(70, 1, 30), CFrame.new(x0 + 15, 399.5, 600))
	slab(Vector3.new(70, 40, 1), CFrame.new(x0 + 15, 410, 600 + math.max(size.X, size.Z) + 3))
	local row = { id = id, views = {} }
	for v, turn in { 0, __TURN__ } do
		local box = { math.huge, math.huge, -math.huge, -math.huge, math.huge }
		for k, shown in { false, true } do
			local c = src:Clone()
			-- the camera looks along +Z, so screen right is -X: the open copy goes to +X to show on the left
			c:PivotTo(CFrame.new(x0 + (v - 1) * 30 + (1.5 - k) * gap, 400, 600) * CFrame.Angles(0, math.rad(turn), 0))
			for _, l in c:GetChildren() do
				if l:IsA("BasePart") and l:GetAttribute("Kind") == "lid" then
					if shown then l.Transparency = 0 end -- the test pose: lids closed on this clone only
					box[1], box[2] = math.min(box[1], l.Position.X - l.Size.X / 2), math.min(box[2], l.Position.Y - l.Size.Y / 2)
					box[3], box[4] = math.max(box[3], l.Position.X + l.Size.X / 2), math.max(box[4], l.Position.Y + l.Size.Y / 2)
					box[5] = math.min(box[5], l.Position.Z - l.Size.Z / 2)
				end
			end
			c.Parent = root
		end
		table.insert(row.views, box)
	end
	table.insert(out, row)
end
root.Parent = workspace
return game:GetService("HttpService"):JSONEncode(out)
"""


def stage(ids):
    return studio.run(STAGE.replace("__IDS__", studio.lstr(json.dumps(ids))).replace("__TURN__", str(TURN)).replace("__FOV__", str(FOV)))


def font(px):
    for f in ("segoeuib.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(shots, path, title):
    """3 columns of shots 640 wide, each under its pet's name and over an open / lids shown legend, under a title line"""
    W, cols, top, name_h, leg_h = 640, 3, 70, 34, 30
    w0, h0 = Image.open(shots[0][1]).size
    ih = round(W * h0 / w0)
    H = name_h + ih + leg_h
    rows = (len(shots) + cols - 1) // cols
    im = Image.new("RGB", (W * cols, top + H * rows), (24, 26, 34))
    d = ImageDraw.Draw(im)
    d.text((16, 18), title, fill=(240, 240, 248), font=font(30))
    for n, (label, f) in enumerate(shots):
        x, y = (n % cols) * W, top + (n // cols) * H
        im.paste(Image.open(f).convert("RGB").resize((W, ih)), (x, y + name_h))
        d.text((x + 10, y + 5), label, fill=(240, 240, 248), font=font(20))
        d.text((x + W * 0.2, y + name_h + ih + 4), "open", fill=(240, 240, 248), font=font(18))
        d.text((x + W * 0.62, y + name_h + ih + 4), "lids shown", fill=(240, 240, 248), font=font(18))
    im.save(path, quality=90)


def main():
    if studio.playing():
        sys.exit("Studio is in Play: stop it first (lid_shots needs the Edit view)")
    ids = sys.argv[1:] or PICK
    rar = {i: json.loads((ROOT / "assets" / "models" / "SculptPets" / f"{i}.json").read_text())["rarity"] for i in ids}
    TMP.mkdir(parents=True, exist_ok=True)
    try:
        res = stage(ids)
        rows = json.loads(res[res.index("["):res.rindex("]") + 1])
        shots = {0: [], 1: []}
        for row in rows:
            for v, box in enumerate(row["views"]):
                cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                d = max(3.2, (box[2] - box[0]) * 0.62) * math.tan(math.radians(35)) / math.tan(math.radians(FOV / 2))
                f = TMP / f"lids_{row['id']}_{v}.png"
                os.environ["STUDIO_SHOT"] = str(f)
                r = studio.call("screen_capture", {"capture_id": f"lids_{row['id']}_{v}",
                                                   "camera_position": [cx, cy + d * 0.12, box[4] - d],
                                                   "look_at_position": [cx, cy, box[4]]})
                print(row["id"], v, r[-60:])
                shots[v].append((f"{row['id']} · {rar[row['id']]}", f))
    finally:
        print(stage([]).strip()[-40:])
    for v, name, what in ((0, "v1-lids-front", "from the front"), (1, "v1-lids-turned", f"turned {TURN} degrees")):
        sheet(shots[v], OUT / f"{name}.jpg", f"v1 eyelids {what}: each pet as installed (open) and with its lids shown "
                                             "(test pose)")
        (OUT / f"{name}.json").write_text(json.dumps({
            "kind": "capture", "path": f"qa/canvas/15-pet-animations/{name}.jpg",
            "title": f"v1 · eyelids {what}: open, and the lids shown as a closed blink (Studio, test pose)"}),
            encoding="utf-8")
        print("wrote", OUT / f"{name}.jpg")


if __name__ == "__main__":
    main()
