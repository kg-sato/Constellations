"""Pictures of the loading screen without Studio: runs src/first/LoadingScreen.client.luau itself (tools/ui_paint.py) over a load of so many
seconds and paints it at the moments asked for; and says how long the first tip stood and when the clouds were shut.
    python tools/loading_preview.py <out folder> [phone] [calm] [load=6] [tap=1.5] [at=0.6,2.5,5] [art=<folder>]
at = s since the screen came up; art = where load_<name>.png lie that have no id in the script yet (rbxassetid://0).
The mascot is drawn here from its own model, flat lit; tools/loading_shot.py shows the real one, in Play."""
import json
import math
import pathlib
import re
import struct
import sys

import creature_bones
import numpy as np
import ui_paint
from PIL import Image, ImageDraw, ImageFilter

ROOT = ui_paint.ROOT
SRC = (ROOT / "src/first/LoadingScreen.client.luau").read_text(encoding="utf-8")


PET = creature_bones.GAME / "AngelCapybara"
K = (lambda j: j["game_height"] / j["height"])(json.loads(PET.with_suffix(".json").read_text(encoding="utf-8")))  # as large as it stands in the game
# real places for the mascot, for ui_engine's only survive being asked: r = the three axes, row by row
REAL = """
local mt = {} mt.__index = mt mt.T = "CFrame"
local function cf(p, r) return setmetatable({ Position = p, X = p.X, Y = p.Y, Z = p.Z, r = r, LookVector = -Vector3.new(r[3], r[6], r[9]), UpVector = Vector3.new(r[2], r[5], r[8]), RightVector = Vector3.new(r[1], r[4], r[7]) }, mt) end
local function turn(r, v) return Vector3.new(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z) end
local function mul(a, b) local o = {} for i = 0, 2 do for j = 1, 3 do o[i * 3 + j] = a[i * 3 + 1] * b[j] + a[i * 3 + 2] * b[3 + j] + a[i * 3 + 3] * b[6 + j] end end return o end
local function flip(r) return { r[1], r[4], r[7], r[2], r[5], r[8], r[3], r[6], r[9] } end
mt.__mul = function(a, b) if b.r then return cf(a.Position + turn(a.r, b.Position), mul(a.r, b.r)) end return a.Position + turn(a.r, b) end
mt.__add = function(a, v) return cf(a.Position + v, a.r) end
mt.__sub = function(a, v) return cf(a.Position - v, a.r) end
function mt.Inverse(a) local r = flip(a.r) return cf(-turn(r, a.Position), r) end
function mt.VectorToWorldSpace(a, v) return turn(a.r, v) end
function mt.VectorToObjectSpace(a, v) return turn(flip(a.r), v) end
local function axes(p, x, y, z) return cf(p, { x.X, y.X, z.X, x.Y, y.Y, z.Y, x.Z, y.Z, z.Z }) end
function mt.Lerp(a, b, k) -- near enough: its axes, mixed and set square again
	local z = -(a.LookVector:Lerp(b.LookVector, k)).Unit
	local x = a.UpVector:Lerp(b.UpVector, k):Cross(z).Unit
	return axes(a.Position:Lerp(b.Position, k), x, z:Cross(x), z)
end
local ONE = { 1, 0, 0, 0, 1, 0, 0, 0, 1 }
local CFrame = { identity = cf(Vector3.zero, ONE), fromMatrix = axes }
function CFrame.new(x, y, z) return cf(if type(x) == "number" then Vector3.new(x, y, z) else x, ONE) end
function CFrame.Angles(x, y, z)
	local c, s = math.cos, math.sin
	return cf(Vector3.zero, mul(mul({ 1, 0, 0, 0, c(x), -s(x), 0, s(x), c(x) }, { c(y), 0, s(y), 0, 1, 0, -s(y), 0, c(y) }), { c(z), -s(z), 0, s(z), c(z), 0, 0, 0, 1 }))
end
function CFrame.lookAt(p, at) local z = (p - at).Unit local x = Vector3.yAxis:Cross(z).Unit return axes(p, x, z:Cross(x), z) end
REALCF = CFrame
"""


def pet_parts():
    """the mascot as Studio has it in ReplicatedFirst"""
    out = ['local pet = MAKE("Model", { Name = "LoadingMascot" }) MAKE("Part", { Name = "Root", CFrame = REALCF.identity, Position = Vector3.zero, Size = Vector3.one }, pet)']
    for p in json.loads(PET.with_suffix(".json").read_text(encoding="utf-8"))["parts"]:
        if not p["name"].startswith("Bird"):
            at, joint, size = (",".join(str(v * K) for v in p[k]) for k in ("bbox_center_roblox", "pivot_roblox", "bbox_size_roblox"))
            out.append(f'do local p = MAKE("Part", {{ Name = "{p["name"]}", CFrame = REALCF.new({at}), Position = Vector3.new({at}), Size = Vector3.new({size}), Transparency = {1 if p["kind"] == "lid" else 0} }}, pet) '
                       f'p:SetAttribute("JointParent", {json.dumps(p["parent"]) if p["parent"] else "nil"}) MAKE("Attachment", {{ Name = "Joint", WorldPosition = Vector3.new({joint}) }}, p) end')
    return "\n".join(out) + '\npet.Parent = game:GetService("ReplicatedFirst")\n'


def drive(at, load, tap):
    """the load as the server and the client scripts make it known, in even steps up to load s"""
    return f"""
local LOAD, TAP = {load}, {tap}
LP.Character = nil
local ready, first, gone, shut = false, nil, nil, nil
game.IsLoaded = nil
methods.IsLoaded = function() return ready end
local marks = {{ {",".join(map(str, at))} }}
local seen = nil
methods.BulkMoveTo = function(o, parts, cfs) if o.Parent.Name == "Flyer" and parts[1].Size.X < 2 then -- not its ink copies
	seen = {{ parts, cfs, o.Parent }} end end
local function numbers(c) return string.format("[%.4f,%.4f,%.4f,%s]", c.X, c.Y, c.Z, table.concat(c.r, ",")) end
local function pose(name)
	local out = {{}}
	for i, p in seen[1] do if (p.Transparency or 1) < 1 then table.insert(out, string.format("%q:%s", p.Name, numbers(seen[2][i]))) end end
	print("POSE " .. name .. " {{" .. table.concat(out, ",") .. ',"cam":' .. numbers(seen[3].CurrentCamera.CFrame) .. ',"fov":' .. seen[3].CurrentCamera.FieldOfView .. "}}")
end
task.spawn(function()
	task.wait(LOAD * 0.3) ready = true
	task.wait(LOAD * 0.1) local c = MAKE("Model", {{ Name = "Me" }}) MAKE("Part", {{ Name = "HumanoidRootPart", Transparency = 0, Size = Vector3.new(4, 5, 2), CFrame = CFrame.new() }}, c) MAKE("Folder", {{ Name = "ConstellationWings" }}, c) LP.Character = c c.Parent = workspace
	task.wait(LOAD * 0.2) LP:SetAttribute("DataLoaded", true)
	task.wait(LOAD * 0.2) LP:SetAttribute("ClientModules", 60)
end)
LP:SetAttribute("ActiveState", "Hub")
local T0 = CLOCK()
task.spawn(function() SCREEN_SCRIPT() end)
local k = 1
for i = 1, 60 * 40 do
	STEP(1 / 60)
	local t = CLOCK() - T0
	local gui = PLAYERGUI:FindFirstChild("LoadingScreen")
	local root = gui and gui:FindFirstChild("Root")
	if TAP and t >= TAP and root then TAP = nil root.InputBegan:Fire({{ UserInputType = Enum.UserInputType.MouseButton1 }}) end
	local tip = root and root.TipCard:FindFirstChild("Tip")
	if tip and not first and (tip.TextTransparency or 0) < 0.1 then first = t end
	if first and not gone and (not tip or root.TipCard.Position.Y.Scale > 0.8 or (tip.TextTransparency or 0) > 0.5) then gone = t end
	if marks[k] and t >= marks[k] and gui then DUMP(string.format("%.2f", marks[k])) if seen then pose(string.format("%.2f", marks[k])) end k += 1 end
	if not shut and LP:GetAttribute("LoadingReady") then shut = t end
	if not root then print(string.format("first tip from %.2f to %.2f s, LoadingReady at %.2f, screen gone at %.2f", first or -1, gone or t, shut or -1, t)) break end
end
"""


def shots(size, touch, at, load=6, tap="nil", calm=False):
    source = f"do {REAL} end\n{pet_parts()}\nSCREEN_SCRIPT = function()\nlocal CFrame = REALCF\n" + SRC.replace("--!strict", "", 1) + "\nend\n"
    return ui_paint.run(source + drive(at, load, tap), size, touch, calm)


def meshes():
    """part -> its triangles, in studs about the middle of its box, and their colours"""
    b = PET.with_suffix(".glb").read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    g, body = json.loads(b[20:20 + n]), b[28 + n:]
    kinds, wide = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}, {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def read(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        k = np.dtype(kinds[a["componentType"]])
        w = wide[a["type"]]
        raw = np.frombuffer(body, k, a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
        return raw / np.iinfo(k).max if a.get("normalized") else raw
    rows = {p["name"]: p for p in json.loads(PET.with_suffix(".json").read_text(encoding="utf-8"))["parts"]}
    out = {}
    for node in g["nodes"]:
        if "mesh" not in node or node["name"] not in rows:
            continue
        m, row = g["meshes"][node["mesh"]]["primitives"][0], rows[node["name"]]
        v = (read(m["attributes"]["POSITION"]) + node.get("translation", [0, 0, 0])) * [-1, 1, -1] - row["bbox_center_roblox"]  # the files look the other way
        v = v * K
        i = read(m["indices"]).astype(int).reshape(-1, 3)
        c = np.array(row["glow_color"]) / 255 * np.ones((len(v), 3)) if row.get("glow_color") else read(m["attributes"]["COLOR_0"])[:, :3]
        out[node["name"]] = v[i], c[i].mean(1)
    return out


def mascot(pose, shape):
    """its picture in its 3D view, from the places its parts have there, with its dark edge"""
    def view(n):
        w, h = max(1, round(n["w"])), max(1, round(n["h"]))
        k = 2
        im = Image.new("RGBA", (w * k, h * k))
        d = ImageDraw.Draw(im)
        cam, far = pose["cam"], h * k / 2 / math.tan(math.radians(pose["fov"]) / 2)
        cr, tris = np.array(cam[3:]).reshape(3, 3), []
        for name, (v, c) in shape.items():
            if name in pose:
                q = pose[name]
                p = (v @ np.array(q[3:]).reshape(3, 3).T + q[:3] - cam[:3]) @ cr
                face = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
                face /= np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-9)
                lit = .72 + .34 * np.clip(face @ np.array([.5, .65, .55]), -.4, 1)
                ok = ((face * p[:, 0]).sum(1) < 0) & (p[:, :, 2].max(1) < -.3)
                xy = np.stack([w * k / 2 + p[..., 0] / -p[..., 2] * far, h * k / 2 - p[..., 1] / -p[..., 2] * far], -1)
                tris += [(z, t, col) for z, t, col in zip(p[ok][:, :, 2].mean(1), xy[ok], np.clip(c[ok] * lit[ok, None], 0, 1) * 255)]
        for _, t, col in sorted(tris, key=lambda x: x[0]):
            d.polygon([tuple(x) for x in t], fill=(*map(int, col), 255))
        edge = im.getchannel("A").filter(ImageFilter.MaxFilter(2 * round(1.5 * k) + 1))
        out = Image.new("RGBA", im.size, (14, 28, 96, 255))
        out.putalpha(edge)
        return Image.alpha_composite(out, im).resize((w, h), Image.LANCZOS)
    return view


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(x.split("=", 1) for x in a if "=" in x)
    phone, calm = "phone" in a, "calm" in a
    more = {}

    def lend(m):
        more[str(2 * 10 ** 9 + len(more))] = pathlib.Path(opt["art"]) / f"load_{m[1]}.png"
        return f'{{ "{m[1]}", "rbxassetid://{list(more)[-1]}" }}'
    if "art" in opt:
        SRC = re.sub(r'\{ "(\w+)", "rbxassetid://0" \}', lend, SRC)
    out = pathlib.Path(a[0])
    out.mkdir(parents=True, exist_ok=True)
    size = (915, 412) if phone else (1920, 1080)
    dumps, rest = shots(size, phone, [float(v) for v in opt.get("at", "0.6,2.5,5").split(",")], float(opt.get("load", 6)), opt.get("tap", "nil"), calm)
    poses = {x.split(" ", 2)[1]: json.loads(x.split(" ", 2)[2]) for x in rest if x.startswith("POSE ")}
    print("\n".join([x for x in rest if not x.startswith("POSE ")][:12]))
    shape = meshes()
    for name, tree in dumps.items():
        im = ui_paint.Painter(size, {"Flyer": mascot(poses[name], shape)} if name in poses else None, more).paint(tree)
        im = im.resize((size[0] * 2, size[1] * 2), Image.LANCZOS) if phone else im
        im.save(out / f"{'phone' if phone else 'pc'}{'_calm' if calm else ''}_{name}s.png")
